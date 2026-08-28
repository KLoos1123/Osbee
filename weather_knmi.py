"""KNMI Open Data API - referentie-gewasverdamping (EV24, Makkink).

Status: GEDEELTELIJK geverifieerd. Wel bevestigd (via developer.dataplatform.knmi.nl):
- base URL en dat de auth-key als "Authorization"-header moet
- dataset "EV24" versie "2" bestaat op dit endpoint
- het 2-staps ophaalpatroon van de Open Data API (bestandslijst -> tijdelijke
  download-URL per bestand -> eigenlijke download)

NIET geverifieerd (vereist een API-key die ik niet heb om een echt bestand te
downloaden en te inspecteren): EV24 is een gridded NetCDF-bestand voor heel
Nederland (geen simpel per-station getal), en de exacte variabele-naam/projectie
om de waarde bij (lat, lon) uit te lezen. Vraag een gratis key aan, download
handmatig een bestand via laatste_bestand()/download_bestand() hieronder, inspecteer
het (bv. met `ncdump -h` of `xarray.open_dataset`), en maak et0_mm() af.
"""
import requests

API_BASE = "https://api.dataplatform.knmi.nl/open-data/v1"
DATASET = "EV24"
VERSION = "2"
TIMEOUT_S = 10


def _headers(api_key):
    return {"Authorization": api_key}


def laatste_bestand(api_key):
    url = f"{API_BASE}/datasets/{DATASET}/versions/{VERSION}/files"
    params = {"maxKeys": 1, "orderBy": "created", "sorting": "desc"}
    r = requests.get(url, headers=_headers(api_key), params=params, timeout=TIMEOUT_S)
    r.raise_for_status()
    return r.json()["files"][0]["filename"]


def download_bestand(api_key, filename):
    url = f"{API_BASE}/datasets/{DATASET}/versions/{VERSION}/files/{filename}/url"
    r = requests.get(url, headers=_headers(api_key), timeout=TIMEOUT_S)
    r.raise_for_status()
    temp_url = r.json()["temporaryDownloadUrl"]
    return requests.get(temp_url, timeout=30).content


def et0_mm(api_key, lat, lon):
    raise NotImplementedError(
        "Nog niet afgemaakt - zie de docstring bovenaan dit bestand. "
        "download_bestand() geeft al bruikbare ruwe NetCDF-bytes terug."
    )
