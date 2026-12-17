import streamlit as st, gpxpy, pandas as pd, numpy as np, plotly.express as px
import streamlit.components.v1 as components

from services.gpx_service import load_gpx_from_url
from services.map_service import gpx_to_map
from utils.cloudinary_handler import find_gpx_url

st.title("Dettagli Percorso")

if "selected_path" not in st.session_state:
    st.warning("No path selected. Go back to the paths page.")
    st.stop()

path = st.session_state["selected_path"]
st.subheader(f"Percorso {path["ref"]}")

# id,source,cai_scale,from,to,ref,sda,issues_status,issues_description,issues_last_update,updated_at,
# ascent,ele_to,osm_id,descent,ele_max,ele_min,distance,ele_from,roundtrip,
# duration_forward,duration_backward,validation_date,ref_REI

st.write(f"""
**Lunghezza:** {path['distance']} km  
**Dislivello Posititivo:** {path['ascent']} m  
**Tempo:** {path['duration_forward']}
""")

gpx_url = find_gpx_url(path['id'])
#gpx_url = f"https://osm2cai.cai.it/api/v2/hiking-routes/{}.gpx"
gpx = load_gpx_from_url(gpx_url)
m = gpx_to_map(gpx)

components.html(m._repr_html_(), height=500)
points = []
distance = 0.0

for track in gpx.tracks:
    for segment in track.segments:
        prev = None
        for p in segment.points:
            if prev:
                distance += p.distance_2d(prev) / 1000  # km
            points.append({
                "distance_km": distance,
                "elevation_m": p.elevation
            })
            prev = p

df = pd.DataFrame(points)

fig = px.line(df, x="distance_km", y="elevation_m", title="Elevation Profile")
st.plotly_chart(fig, use_container_width=True)

# st.page_link("pages/3_Maintenance.py", label="➡ Maintenance form")

# reports = load_csv("data/maintenance.csv")
# path_reports = reports[reports["path_id"] == path["path_id"]]

# st.subheader("Maintenance history")
# st.dataframe(path_reports, use_container_width=True)


# import streamlit as st
# import requests
# import gpxpy
# import folium
# from streamlit_folium import folium_static

# def show_gpx_map(cloudinary_url):
#     try:
#         # 1. Scarica il file GPX da Cloudinary
#         response = requests.get(cloudinary_url)
#         response.raise_for_status()
        
#         # 2. Parsing del file GPX
#         gpx = gpxpy.parse(response.text)
        
#         points = []
#         for track in gpx.tracks:
#             for segment in track.segments:
#                 for point in segment.points:
#                     points.append((point.latitude, point.longitude))
        
#         if not points:
#             st.warning("Il file GPX non contiene punti validi.")
#             return

#         # 3. Creazione della mappa Folium
#         # Centriamo la mappa sulla media dei punti
#         ave_lat = sum(p[0] for p in points) / len(points)
#         ave_lon = sum(p[1] for p in points) / len(points)
        
#         m = folium.Map(location=[ave_lat, ave_lon], zoom_start=13)
        
#         # Aggiungiamo il percorso (PolyLine)
#         folium.PolyLine(points, color="red", weight=4, opacity=0.8).add_to(m)
        
#         # 4. Visualizzazione in Streamlit
#         folium_static(m)

#     except Exception as e:
#         st.error(f"Errore durante il caricamento della mappa: {e}")

# # Esempio di utilizzo nella tua pagina dettagli
# if "selected_path" in st.session_state:
#     path_data = st.session_state["selected_path"]
#     st.title(f"Dettagli Percorso: {path_data.get('ref', 'N/A')}")
    
#     # Assumendo che l'URL Cloudinary sia salvato in una colonna chiamata 'gpx_url'
#     url_gpx = path_data.get('gpx_url') 
    
#     if url_gpx:
#         show_gpx_map(url_gpx)
#     else:
#         st.info("Nessun file GPX disponibile per questo percorso.")