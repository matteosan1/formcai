import requests, urllib3, json, time, os

from copy import deepcopy
from datetime import datetime
from pathlib import Path
from pydantic import TypeAdapter

from models import TracksDataset

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://osm2cai.cai.it"
headers = {"Accept": "application/json"}
SDAs = [3, 4]
FILE_SETTORI = "settori.json"
FILE_SETTORI_DETTAGLIO = "settori_dettaglio.json"
FILE_PERCORSI_TDH = "percorsi_tdh.json"
FILE_PERCORSI_OSM = "percorsi_osm.json"
FILE_PERCORSI = "percorsi.json"

def get(endpoint, delay=1.1, max_retries=8, proxy_wait=15.0) -> dict:
    url = f"{BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"
    #print (url)
    proxy_attempts = 0
    while True:
        time.sleep(delay)
        try:
            response = requests.get(url, headers=headers, verify=False, timeout=30)
        except requests.exceptions.ProxyError as exc:
            proxy_attempts += 1
            if proxy_attempts > max_retries:
                print(f"[PROXY 407] Esauriti i tentativi su {url}: {exc}")
                return {}
            wait = min(proxy_wait * (2 ** (proxy_attempts - 1)), 120.0)
            print(
                f"[PROXY 407] Tentativo {proxy_attempts}/{max_retries}. "
                f"Attendo {wait:.1f}s prima di riprovare..."
            )
            time.sleep(wait)
            continue

        if response.status_code == 200:
            return response.json()
        if response.status_code == 429:
            wait_time = int(response.headers.get("Retry-After", 60))
            print(f"[RATE LIMIT] Troppe richieste. Attendo {wait_time} secondi...")
            time.sleep(wait_time)
        else:
            print(f"[ERRORE {response.status_code}] su {url}: {response.text[:100]}")
            return {}

def get_bbox_from_multipolygon(geojson_feature) -> str:
    lons = []
    lats = []
    for polygon in geojson_feature["geometry"]["coordinates"]:
        for ring in polygon:
            for lon, lat in ring:
                lons.append(lon)
                lats.append(lat)
    return f"{min(lons)},{min(lats)},{max(lons)},{max(lats)}"

def download_sectors(filter) -> None:
    data = get("/api/v3/sectors/list")
 
    settori = {}
    dettaglio = {}
    for item in data:    
        id, settore = item['id'], item['name']['it']    
        if filter in settore:
            settori[id] = item
            details = get(f"/api/v3/sectors/{id}")        
            dettaglio[id] = details
    
    with open(FILE_SETTORI, "w") as f:
        json.dump(settori, f)

    with open(FILE_SETTORI_DETTAGLIO, "w") as f:
        json.dump(dettaglio, f)

def load_sectors() -> tuple[list, list]:
    with open(FILE_SETTORI, "r") as f:
        settori = json.load(f)

    with open(FILE_SETTORI_DETTAGLIO, "r") as f:
        settori_dettaglio = json.load(f)

    return settori, settori_dettaglio

def load_percorsi(filename = FILE_PERCORSI) -> list:
    with open(filename, "r", encoding="utf-8") as f:
        percorsi = json.load(f)
    return percorsi

def load_tracks(path: Path = Path(FILE_PERCORSI)) -> TracksDataset:
    with path.open("r", encoding="utf-8") as f:
        raw_data = json.load(f)
    return TypeAdapter(TracksDataset).validate_python(raw_data)

def parse_date(date_str) -> datetime:
    if not date_str:
        return datetime.min
    clean_str = str(date_str).replace("T", " ").replace("Z", "").split("+")[0]
    return datetime.fromisoformat(clean_str)

def get_tdh_hiking_routes() -> None:
    if os.path.exists(FILE_PERCORSI_TDH):
        with open(FILE_PERCORSI_TDH, "r", encoding="utf-8") as f:
            percorsi = json.load(f)
        print(f"Caricati {len(percorsi)} percorsi dal file locale.")
    else:
        percorsi = {}
        print("Nessun file locale trovato. Creazione nuovo archivio.")

    _, settori_dettaglio = load_sectors()
    bboxes = {}
    for id, dettaglio in settori_dettaglio.items():    
        bboxes[id] = get_bbox_from_multipolygon(dettaglio)

    aggiornati = 0
    nuovi = 0
    ignorati = 0

    for _, bbox in bboxes.items():
        for sda in SDAs:
            data = get(f"/api/v2/hiking-routes/bb/{bbox}/{sda}")
            items = data.items() if isinstance(data, dict) else [(id_r, None) for id_r in data]

            for id_route, server_updated_str in items:
                id_key = str(id_route)

                if id_key in percorsi and server_updated_str:
                    local_updated_str = percorsi[id_key]["data"]["properties"].get("updated_at")
                    if parse_date(server_updated_str) <= parse_date(local_updated_str):
                        print (parse_date(server_updated_str), parse_date(local_updated_str))
                        ignorati += 1
                        continue

                route = get(f"/api/v2/hiking-route-tdh/{id_key}")
                if not route or "data" not in route:
                    continue

                props = route["data"].get("properties", {})
                ref_rei = props.get("ref_REI") or ""

                #if "LSI" in ref_rei:
                server_date = parse_date(props.get("updated_at"))
                
                if id_key not in percorsi:
                    percorsi[id_key] = route
                    nuovi += 1
                    print(f"[NUOVO] {ref_rei} (ID: {id_key})")
                else:
                    local_date = parse_date(percorsi[id_key]["data"]["properties"].get("updated_at"))
                    if server_date > local_date:                        
                        percorsi[id_key] = route
                        aggiornati += 1
                        print(f"[AGGIORNATO] {ref_rei} (ID: {id_key})")
                    else:
                        print ("2", server_date, local_date)
                        ignorati += 1

                with open(FILE_PERCORSI_TDH, "w", encoding="utf-8") as f:
                    json.dump(percorsi, f, indent=2, ensure_ascii=False)

    print(f"\nRiepilogo: {nuovi} nuovi, {aggiornati} aggiornati, {ignorati} già recenti.")

def get_osm_hiking_routes() -> None:        
    if os.path.exists(FILE_PERCORSI_OSM):
        with open(FILE_PERCORSI_OSM, "r", encoding="utf-8") as f:
            percorsi = json.load(f)
        print(f"Caricati {len(percorsi)} percorsi dal file locale.")
    else:
        percorsi = {}
        print("Nessun file locale trovato. Creazione nuovo archivio.")

    _, settori_dettaglio = load_sectors()
    bboxes = {}
    for id, dettaglio in settori_dettaglio.items():    
        bboxes[id] = get_bbox_from_multipolygon(dettaglio)

    aggiornati = 0
    nuovi = 0
    ignorati = 0

    for _, bbox in bboxes.items():
        for sda in SDAs:
            data = get(f"/api/v2/hiking-routes-osm/bb/{bbox}/{sda}")
            items = data.items() if isinstance(data, dict) else [(id_r, None) for id_r in data]
            for id_route, server_updated_str in items:
                id_key = str(id_route)            
                if id_key in percorsi and server_updated_str:
                    local_updated_str = percorsi[id_key]["properties"].get("updated_at")
                    if parse_date(server_updated_str) <= parse_date(local_updated_str):                    
                        ignorati += 1
                        continue

                route = get(f"/api/v2/hiking-route-osm/{id_key}")
                
                if not route:
                    continue            
                props = route.get("properties", {})
                server_date = parse_date(props.get("updated_at"))
                
                if id_key not in percorsi:
                    percorsi[id_key] = route
                    nuovi += 1
                    print(f"[NUOVO] (ID: {id_key})")
                else:
                    local_date = parse_date(percorsi[id_key]["data"]["properties"].get("updated_at"))
                    if server_date > local_date:
                        percorsi[id_key] = route
                        aggiornati += 1
                        print(f"[AGGIORNATO] (ID: {id_key})")
                    else:
                        ignorati += 1

                with open(FILE_PERCORSI_OSM, "w", encoding="utf-8") as f:
                    json.dump(percorsi, f, indent=2, ensure_ascii=False)

    print(f"\nRiepilogo: {nuovi} nuovi, {aggiornati} aggiornati, {ignorati} già recenti.")

# def merge_percorsi() -> None:
#     with open(FILE_PERCORSI_TDH, "r", encoding="utf-8") as f:
#         percorsi_tdh = json.load(f)
    
#     with open(FILE_PERCORSI_OSM, "r", encoding="utf-8") as f:
#         percorsi_osm = json.load(f)
    
#     unito = {}

#     for osm_val in percorsi_osm.values():
#         osm_copy = deepcopy(osm_val)
#         osm_copy.setdefault("properties", {})
#         pid = str(osm_copy["properties"]["id"])
#         unito[pid] = osm_copy

#     for k, val in percorsi_tdh.items():
#         base = deepcopy(val.get("data", val))
#         base.setdefault("properties", {})
#         pid = str(base["properties"].get("id", k))

#         if pid in unito:
#             unito[pid]["properties"] = {
#                 **unito[pid]["properties"],
#                 **base["properties"],
#             }
#             for campo, valore in base.items():
#                 if campo != "properties":
#                     unito[pid].setdefault(campo, valore)
#         else:
#             unito[pid] = base

#     with open(FILE_PERCORSI, "w") as f:
#         json.dump(unito, f)

def merge_percorsi() -> None:
    with open(FILE_PERCORSI_TDH, "r", encoding="utf-8") as f:
        percorsi_tdh = json.load(f)
        
    with open(FILE_PERCORSI_OSM, "r", encoding="utf-8") as f:
        percorsi_osm = json.load(f)

    unito = {}

    for pid, val in percorsi_tdh.items():
        base = deepcopy(val.get("data", val))
        base.setdefault("properties", {})
        unito[pid] = base

    for osm_val in percorsi_osm.values():
        osm_copy = deepcopy(osm_val)
        pid = osm_copy["properties"]["id"]
        if pid in unito:
            unito[pid]["properties"] = {
                **unito[pid].get("properties", {}),
                **osm_copy["properties"],
            }

    with open(FILE_PERCORSI, "w") as f:
        json.dump(unito, f)

def check_updates():
    download_sectors("LSI")
    #load_sectors()
    merge_percorsi()