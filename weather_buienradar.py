"""Buienradar - actuele metingen incl. neerslag laatste 24 uur.

Live geverifieerd (data.buienradar.nl/2.0/feed/json, geen API-key nodig):
actual.stationmeasurements[].{lat,lon,rainFallLast24Hour} bestaan exact zo.
"""
import math
import requests

FEED_URL = "https://data.buienradar.nl/2.0/feed/json"
TIMEOUT_S = 10


def dichtstbijzijnd_station(lat, lon):
    data = requests.get(FEED_URL, timeout=TIMEOUT_S).json()
    stations = data["actual"]["stationmeasurements"]
    return min(stations, key=lambda s: math.hypot(s["lat"] - lat, s["lon"] - lon))


def regen_laatste_24u_mm(lat, lon):
    station = dichtstbijzijnd_station(lat, lon)
    return float(station.get("rainFallLast24Hour") or 0.0)
