import requests, gpxpy

from io import StringIO

def load_gpx_from_url(url: str):
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    return gpxpy.parse(StringIO(r.text))
