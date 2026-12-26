#!/usr/bin/env python3
"""Lädt die OpenStreetMap-Daten für die Grundkarte nach quellen/osm/ (rund 350 MB, nur für grundkarte.py nötig).

python3 -I ansicht/karte/osm_laden.py. Fragt immer ganz Mitteleuropa ab, nie einzelne Orte. Vorhandenes wird übersprungen.
"""
import gzip
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent / "quellen" / "osm"
COAST = "https://osmdata.openstreetmap.de/download/simplified-land-polygons-complete-3857.zip"
API = "https://overpass-api.de/api/interpreter"
WEST, SOUTH, EAST, NORTH = 2.5, 44.5, 19.5, 56.0


def fetch(url, data=None):
    request = urllib.request.Request(url, data, {"User-Agent": "grundkarte/1.0", "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(request, timeout=400) as r:
        body = r.read()
        return gzip.decompress(body) if r.headers.get("Content-Encoding") == "gzip" else body


def ask(name, query):
    target = OUT / f"{name}.json.gz"
    if target.exists():
        return
    for wait in (20, 60, 120, 240, 0):
        try:
            body = fetch(API, urllib.parse.urlencode({"data": f"[out:json][timeout:300][maxsize:1000000000];{query}"}).encode())
            answer = json.loads(body)
            if "remark" in answer:                       # abgebrochene Abfragen melden sich nur hier
                raise ValueError(answer["remark"])
            part = target.with_suffix(".part")
            part.write_bytes(gzip.compress(body))
            part.rename(target)
            print(f"{name}: {len(answer['elements'])} Teile, {len(body) / 1e6:.1f} MB", flush=True)
            time.sleep(4)
            return
        except (OSError, ValueError) as error:
            print(f"{name}: {error}", flush=True)
            if not wait:
                raise SystemExit(f"{name} nicht geladen, später noch einmal starten.")
            time.sleep(wait)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    coast = OUT / COAST.rsplit("/", 1)[1]
    if not coast.exists():
        coast.write_bytes(fetch(COAST))
        print("Küsten geladen", flush=True)
    box = f"({SOUTH},{WEST},{NORTH},{EAST})"
    ask("grenzen", f'way["boundary"="administrative"]["admin_level"="2"]{box};out tags geom;')
    ask("seen", f'(way["natural"="water"]["water"~"^(lake|reservoir|lagoon)$"]{box}(if:length()>4000);'
                f'relation["natural"="water"]["water"~"^(lake|reservoir|lagoon)$"]{box};);out geom;')
    lat = SOUTH
    while lat < NORTH:
        lon = WEST
        while lon < EAST:
            ask(f"fluesse_{lat}_{lon}", f'way["waterway"="river"]({lat},{lon},{min(lat + 2, NORTH)},{min(lon + 2, EAST)});out tags geom;')
            lon += 2
        lat += 2


if __name__ == "__main__":
    main()
