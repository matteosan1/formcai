from collections.abc import Mapping, Sequence
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from pydantic import BaseModel
from pyproj import Transformer
from shapely.geometry import LineString, MultiLineString, MultiPolygon, Polygon, shape
from shapely.ops import transform

from utils import check_updates, load_tracks, load_sectors, FILE_PERCORSI_TDH, FILE_PERCORSI_OSM


def _to_geojson_dict(geom: dict | BaseModel) -> dict:
    if isinstance(geom, BaseModel):
        return geom.model_dump(mode="json")
    return geom


def _make_to_metric(epsg_metric: str = "EPSG:32632"):
    return Transformer.from_crs("EPSG:4326", epsg_metric, always_xy=True).transform


def _extract_lines(geom) -> list[LineString]:
    if geom is None or geom.is_empty:
        return []
    if isinstance(geom, LineString):
        return [geom]
    if isinstance(geom, MultiLineString):
        return list(geom.geoms)
    if hasattr(geom, "geoms"):
        out: list[LineString] = []
        for g in geom.geoms:
            out.extend(_extract_lines(g))
        return out
    return []


def pct_track_in_sector(
    track_geometry: dict | BaseModel,
    sector_geometry: dict | BaseModel,
    epsg_metric: str = "EPSG:32632",
    to_metric=None,
) -> float:
    track_geom = shape(_to_geojson_dict(track_geometry))
    sector_geom = shape(_to_geojson_dict(sector_geometry))

    if track_geom.is_empty or sector_geom.is_empty:
        return 0.0

    to_metric = to_metric or _make_to_metric(epsg_metric)
    track_m = transform(to_metric, track_geom)
    sector_m = transform(to_metric, sector_geom)

    total_len = track_m.length
    if total_len == 0:
        return 0.0

    inter = track_m.intersection(sector_m)
    return (inter.length / total_len) * 100.0


def plot_track_vs_sectors(
    track_geometry: dict | BaseModel,
    sectors: Mapping[str, dict | BaseModel] | Sequence[tuple[str, dict | BaseModel]],
    epsg_metric: str = "EPSG:32632",
    title: str | None = None,
    save_path: str | Path | None = None,
    show: bool = True,
    only_intersecting_sectors: bool = True,
) -> dict[str, float]:
    sector_items = list(sectors.items()) if isinstance(sectors, Mapping) else list(sectors)

    track_geom = shape(_to_geojson_dict(track_geometry))
    if track_geom.is_empty:
        return {name: 0.0 for name, _ in sector_items}

    to_metric = _make_to_metric(epsg_metric)
    track_m = transform(to_metric, track_geom)
    total_len = track_m.length
    if total_len == 0:
        return {name: 0.0 for name, _ in sector_items}

    # Pre-proiezione settori e calcolo percentuali
    prepared: list[tuple[str, object, float]] = []
    pcts: dict[str, float] = {}

    for name, sec_geom_raw in sector_items:
        sec_geom = shape(_to_geojson_dict(sec_geom_raw))
        if sec_geom.is_empty:
            pcts[name] = 0.0
            continue
        sec_m = transform(to_metric, sec_geom)
        inter_m = track_m.intersection(sec_m)
        pct = (inter_m.length / total_len) * 100.0
        pcts[name] = pct
        if not only_intersecting_sectors or inter_m.length > 0:
            prepared.append((name, sec_m, pct))

    fig, ax = plt.subplots(figsize=(9, 9))
    cmap = plt.get_cmap("tab20")
    legend_handles = []

    for idx, (name, sec_m, pct) in enumerate(prepared):
        color = cmap(idx % 20)

        polygons = (
            list(sec_m.geoms)
            if isinstance(sec_m, MultiPolygon)
            else [sec_m] if isinstance(sec_m, Polygon) else []
        )
        for poly in polygons:
            x, y = poly.exterior.xy
            ax.fill(x, y, alpha=0.16, facecolor=color, edgecolor=color, linewidth=1.6)
            for interior in poly.interiors:
                ix, iy = interior.xy
                ax.fill(ix, iy, alpha=1.0, facecolor="white")

        inter_m = track_m.intersection(sec_m)
        for line in _extract_lines(inter_m):
            lx, ly = line.xy
            ax.plot(lx, ly, color=color, linewidth=3.2, solid_capstyle="round")

        legend_handles.append(
            Patch(facecolor=color, edgecolor=color, alpha=0.35, label=f"{name}: {pct:.1f}%")
        )

    for line in _extract_lines(track_m):
        tx, ty = line.xy
        ax.plot(tx, ty, color="black", linestyle="--", linewidth=1.2, alpha=0.85)

    legend_handles.append(
        plt.Line2D([0], [0], color="black", lw=1.2, ls="--", label="Percorso (intero)")
    )

    ax.set_aspect("equal", adjustable="datalim")
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.set_xlabel(f"Est ({epsg_metric}) [m]")
    ax.set_ylabel(f"Nord ({epsg_metric}) [m]")
    ax.set_title(title or f"Percorso vs settori (L = {total_len:.0f} m)")
    if legend_handles:
        ax.legend(handles=legend_handles, loc="best", fontsize=8)

    plt.tight_layout()
    if save_path:
        if isinstance(save_path, Path):
            save_path = save_path.with_name(save_path.name.replace("?", "_"))
        else:
            save_path = save_path.replace("?", "_")
        plt.savefig(save_path, dpi=150)
    if show:
        plt.show()
    plt.close(fig)
    return pcts


if __name__ == "__main__":
    _, sect_dettaglio = load_sectors()
    percorsi = load_tracks()

    to_metric = _make_to_metric("EPSG:32632")
    out_dir = Path("debug_plots")
    out_dir.mkdir(exist_ok=True)

    # Opzione: salva PNG per i percorsi che intersecano almeno un settore (o limita per debug)
    for pid, percorso in percorsi.items():
        percorso_ref = (
            percorso.properties.ref
            if percorso.properties.ref_REI is None
            else percorso.properties.ref_REI
        )

        row_parts = []
        settori_plot: dict[str, dict | BaseModel] = {}
        has_hit = False

        for k, v in sect_dettaglio.items():
            pct_exact = pct_track_in_sector(
                percorso.geometry,
                v["geometry"],
                to_metric=to_metric,
            )
            perc = round(pct_exact)
            sec_name = v["properties"]["name"]["it"]
            row_parts.append(f"{sec_name}: {perc};")
            if pct_exact > 0:
                has_hit = True
                settori_plot[sec_name] = v["geometry"]

        print(f"{percorso_ref} " + " ".join(row_parts))

        #if has_hit:
        plot_track_vs_sectors(
            percorso.geometry,
            settori_plot,
            title=f"{percorso_ref} (id {pid})",
            save_path=out_dir / f"track_{pid}_{percorso_ref}.png",
            show=False,
            only_intersecting_sectors=True,
        )