import json
from pathlib import Path
import folium
import streamlit as st
from streamlit_folium import st_folium

st.set_page_config(
    page_title="Esploratore Tracce CAI",
    page_icon="🥾",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "data" / "percorsi.json"


@st.cache_data
def load_tracks(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def extract_paths_and_center(geometry: dict) -> tuple[list[list[list[float]]], list[float]]:
    """Converte LineString o MultiLineString (GeoJSON [lon, lat, ele]) in percorsi [lat, lon] per Folium."""
    geom_type = geometry.get("type")
    coords = geometry.get("coordinates", [])

    paths: list[list[list[float]]] = []
    if geom_type == "LineString":
        line = [[pt[1], pt[0]] for pt in coords if len(pt) >= 2]
        if line:
            paths.append(line)
    elif geom_type == "MultiLineString":
        for segment in coords:
            line = [[pt[1], pt[0]] for pt in segment if len(pt) >= 2]
            if line:
                paths.append(line)

    all_points = [pt for path in paths for pt in path]
    if not all_points:
        return paths, [43.302, 11.052]

    avg_lat = sum(pt[0] for pt in all_points) / len(all_points)
    avg_lon = sum(pt[1] for pt in all_points) / len(all_points)
    return paths, [avg_lat, avg_lon]


def main() -> None:
    st.title("Esploratore Tracce")

    if not DATA_PATH.exists():
        st.error(f"File non trovato: `{DATA_PATH}`. Inserisci il tuo JSON in `data/percorsi.json`.")
        return

    tracks = load_tracks(DATA_PATH)
    if not tracks:
        st.warning("Il file JSON non contiene tracce.")
        return

    track_ids = list(tracks.keys())

    def format_label(track_id: str) -> str:
        props = tracks[track_id].get("properties", {})
        name_it = props.get("name", {}).get("it") if isinstance(props.get("name"), dict) else ""
        ref = props.get("ref", "")
        label_name = name_it or ref or "Senza nome"
        return f"{track_id} — {label_name}"

    selected_id = st.selectbox(
        "Seleziona una traccia",
        options=track_ids,
        format_func=format_label,
    )

    feature = tracks[selected_id]
    props = feature.get("properties", {})
    geometry = feature.get("geometry", {})

    # Riepilogo rapido in alto
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("ID", props.get("id", selected_id))
    col2.metric("Ref", props.get("ref") or "—")
    col3.metric("Ref REI", props.get("ref_REI") or "—")
    col4.metric("Scala CAI", props.get("cai_scale") or "—")

    st.divider()

    # Colonna sinistra: dettagli del record | Colonna destra: mappa
    left_col, right_col = st.columns([1, 1.4], gap="large")

    with left_col:
        st.subheader("Informazioni del record")
        clean_props = {
            k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v))
            for k, v in props.items()
            if v not in ("", None)
        }
        st.dataframe(
            [{"Campo": str(k), "Valore": v} for k, v in clean_props.items()],
            width="stretch",
            hide_index=True,
        )

        with st.expander("JSON grezzo della traccia"):
            st.json(feature)

    with right_col:
        st.subheader("Mappa del percorso")
        paths, center_lat_lon = extract_paths_and_center(geometry)

        if not paths:
            st.info("Nessuna geometria valida disponibile per questa traccia.")
            return

        label = format_label(selected_id)
        m = folium.Map(location=center_lat_lon, zoom_start=14, tiles=None)

        folium.TileLayer(
            tiles="https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png",
            attr="Map data: © OpenStreetMap contributors, SRTM | Map style: © OpenTopoMap (CC-BY-SA)",
            name="OpenTopoMap",
            max_zoom=17,
            control=True,
        ).add_to(m)

        folium.TileLayer(
            tiles="OpenStreetMap",
            name="OpenStreetMap",
            control=True,
        ).add_to(m)

        all_points = []
        for path in paths:
            all_points.extend(path)
            folium.PolyLine(
                locations=path,
                color="#dc2626",
                weight=4,
                opacity=0.9,
                tooltip=label,
            ).add_to(m)

        if all_points:
            m.fit_bounds(all_points)

        folium.LayerControl().add_to(m)

        st_folium(m, width="stretch", height=500, returned_objects=[])
        st.caption("© OpenStreetMap contributors, SRTM | Map style: © OpenTopoMap (CC-BY-SA)")


if __name__ == "__main__":
    main()