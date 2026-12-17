import json, os

from datetime import datetime
from utils import check_updates, load_tracks, FILE_PERCORSI_TDH, FILE_PERCORSI_OSM


# def esporta_mappa_leaflet(feature: dict, output_html: str = "percorso_11807.html") -> None:
#     geojson_str = json.dumps(feature)
#     nome_it = feature.get("properties", {}).get("name", {}).get("it", "Percorso")
#     ref = feature.get("properties", {}).get("ref", "")
#     titolo = f"{ref} - {nome_it}".strip(" -")

#     html = f"""<!DOCTYPE html>
# <html lang="it">
# <head>
#   <meta charset="utf-8" />
#   <title>{titolo}</title>
#   <meta name="viewport" content="width=device-width, initial-scale=1.0" />
#   <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
#   <style>
#     html, body, #map {{ height: 100%; margin: 0; padding: 0; }}
#   </style>
# </head>
# <body>
#   <div id="map"></div>
#   <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
#   <script>
#     const feature = {geojson_str};
#     const map = L.map('map');

#     const osm = L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
#       maxZoom: 19,
#       attribution: '&copy; OpenStreetMap contributors'
#     }}).addTo(map);

#     const topo = L.tileLayer('https://{{s}}.tile.opentopomap.org/{{z}}/{{x}}/{{y}}.png', {{
#       maxZoom: 17,
#       attribution: 'Map data: &copy; OpenStreetMap contributors, SRTM | Style: &copy; OpenTopoMap'
#     }});

#     const layer = L.geoJSON(feature, {{
#       style: {{ color: '#d92b2b', weight: 4, opacity: 0.9 }},
#       onEachFeature: (feat, lyr) => {{
#         const p = feat.properties || {{}};
#         const nome = (p.name && p.name.it) || 'Percorso';
#         lyr.bindPopup(`<b>${{p.ref || ''}} - ${{nome}}</b><br>ID: ${{p.id || ''}}<br>CAI scale: ${{p.cai_scale || ''}}`);
#       }}
#     }}).addTo(map);

#     map.fitBounds(layer.getBounds());
#     L.control.layers({{ "OpenStreetMap": osm, "OpenTopoMap": topo }}).addTo(map);
#   </script>
# </body>
# </html>
# """
#     with open(output_html, "w", encoding="utf-8") as f:
#         f.write(html)

if __name__ == "__main__":
    #check_updates()
    percorsi = load_tracks()
    # @st.cache_data
    # for p in percorsi:
    #     print (p)
    #print (percorsi['11181'])
    # feature_11807 = percorsi['11807']['geometry']
    # print (percorsi['11807']['properties'].keys())
    # esporta_mappa_leaflet(feature_11807)
    with open(FILE_PERCORSI_TDH, "r", encoding="utf-8") as f:
        p_tdh = json.load(f)
    
    with open(FILE_PERCORSI_OSM, "r", encoding="utf-8") as f:
        p_osm = json.load(f)

    print (p_tdh['11181'])
    print (p_osm['17064724'])
#id=11181, osm2cai_status=3, relation_id=17064724, ref='618', ref_REI='LGRS6180'