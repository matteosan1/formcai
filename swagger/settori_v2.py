from pydantic import BaseModel
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform

from utils import check_updates, load_tracks, load_sectors, FILE_PERCORSI_TDH, FILE_PERCORSI_OSM

def _to_geojson_dict(geom: dict | BaseModel) -> dict:
    if isinstance(geom, BaseModel):
        return geom.model_dump(mode="json")
    return geom

def pct_track_in_sector(track_geometry: dict | BaseModel, sector_geometry: dict | BaseModel, epsg_metric: str = "EPSG:32632",) -> float:
    track_geom = shape(_to_geojson_dict(track_geometry))
    sector_geom = shape(_to_geojson_dict(sector_geometry))

    if track_geom.is_empty or sector_geom.is_empty:
        return 0.0

    to_metric = Transformer.from_crs("EPSG:4326", epsg_metric, always_xy=True).transform
    track_m = transform(to_metric, track_geom)
    sector_m = transform(to_metric, sector_geom)

    total_len = track_m.length
    if total_len == 0:
        return 0.0

    inter = track_m.intersection(sector_m)
    return (inter.length / total_len) * 100.0

_, sect_dettaglio = load_sectors()
percorsi = load_tracks()

for pid, percorso in percorsi.items():
    percorso_ref = percorso.properties.ref if percorso.properties.ref_REI is None else percorso.properties.ref_REI
    print (percorso_ref, end=" ")
    for k, v in sect_dettaglio.items():
        perc = round(pct_track_in_sector(percorso.geometry, v['geometry']))
        sec_name = v['properties']['name']['it']
        print (f"{sec_name}: {perc}; ", end="")
    print ("")