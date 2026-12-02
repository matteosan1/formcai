import requests, urllib3, json

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://osm2cai.cai.it"

def get(cmd):
    headers = {"Accept": "application/json"}
    url = f"{BASE_URL}{cmd}"
    response = requests.get(url, headers=headers, verify=False)
    data = response.json()
    if "message" in data:
        print (data)
        return {}  
    return data

def get_bbox_from_multipolygon(geojson_feature):
    lons = []
    lats = []
    for polygon in geojson_feature["geometry"]["coordinates"]:
        for ring in polygon:
            for lon, lat in ring:
                lons.append(lon)
                lats.append(lat)
    return f"{min(lons)},{min(lats)},{max(lons)},{max(lats)}"

# data = get("/api/v3/sectors/list")
# filtro = "LSI"
# settori = {}
# dettaglio = {}
# for item in data:    
#     id, settore = item['id'], item['name']['it']    
#     if filtro in settore:
#         settori[id] = item
#         details = get(f"/api/v3/sectors/{id}")        
#         dettaglio[id] = details
# #        bboxes[id] = get_bbox_from_multipolygon(details)

# with open("settori.json", "w") as f:
#     json.dump(settori, f)

# with open("settori_dettaglio.json", "w") as f:
#     json.dump(dettaglio, f)

with open("settori.json", "r") as f:
    settori = json.load(f)

with open("settori_dettaglio.json", "r") as f:
    settori_dettaglio = json.load(f)

bboxes = {}
for id, dettaglio in settori_dettaglio.items():    
    bboxes[id] = get_bbox_from_multipolygon(dettaglio)

percorsi = {}
for id, bbox in bboxes.items():
    for sda in [3, 4]:
        data = get(f"/api/v2/hiking-routes/bb/{bbox}/{sda}")
        for id_route in data:
            route = get(f"/api/v2/hiking-route-tdh/{id_route}")            
            if route != {}:
                if "LSI" in route['data']['properties']['ref_REI']:
                    percorsi[id_route] = route

with open("percorsi.json", "w") as f:
    json.dump(percorsi, f) 