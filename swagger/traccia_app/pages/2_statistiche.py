import json
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Statistiche Dataset", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "percorsi.json"

st.title("Statistiche generali")

if not DATA_PATH.exists():
    st.error(f"File non trovato: `{DATA_PATH}`")
    st.stop()

with DATA_PATH.open("r", encoding="utf-8") as f:
    tracks = json.load(f)

rows = []
for track_id, feature in tracks.items():
    props = feature.get("properties", {})
    geom = feature.get("geometry", {})
    coords = geom.get("coordinates", [])
    n_segments = len(coords) if geom.get("type") == "MultiLineString" else (1 if coords else 0)
    rows.append(
            {
                "key": str(track_id),
                "ref": str(props.get("ref") or ""),
                "cai_scale": str(props.get("cai_scale") or ""),
                "osm2cai_status": str(props.get("osm2cai_status") or ""),
                "issues_status": str(props.get("issues_status") or ""),
                "geom_type": str(geom.get("type") or ""),
                "segmenti": int(n_segments),
            }
        )

df = pd.DataFrame(rows)
st.metric("Totale tracce nel JSON", len(df))
st.dataframe(df, width="stretch", hide_index=True)