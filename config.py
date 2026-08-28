import os
from dotenv import load_dotenv

load_dotenv()

OSBEE_HOST = os.environ["OSBEE_HOST"]
OSBEE_DKEY = os.environ["OSBEE_DKEY"]

KNMI_API_KEY = os.environ.get("KNMI_API_KEY", "")
KNMI_STATION = os.environ.get("KNMI_STATION", "260")

HOME_LAT = float(os.environ["HOME_LAT"])
HOME_LON = float(os.environ["HOME_LON"])

PROGRAM_NAME = "Weer-automatisch"
START_MINUTE = 6 * 60  # 06:00 - draai main.py hier ruim voor via cron

# Vul kc (gewascoëfficiënt, ruwe richtwaarde) en mm_per_minuut (apparaatspecifiek)
# zelf in. mm_per_minuut meet je met de "catch cup"-methode: zet een paar rechte
# bakjes onder de sproeier/druppelaars, laat de zone 10 minuten draaien, meet de
# waterdiepte in de bakjes in mm en deel door 10.
ZONES = {
    0: {"naam": "Gazon",   "kc": 0.80, "drempel_mm": 15.0, "mm_per_minuut": None},
    1: {"naam": "Planten", "kc": 0.60, "drempel_mm": 10.0, "mm_per_minuut": None},
}

for _idx, _zone in ZONES.items():
    if _zone["mm_per_minuut"] is None:
        raise ValueError(
            f"ZONES[{_idx}] ('{_zone['naam']}'): mm_per_minuut nog niet gemeten/ingevuld in config.py"
        )
