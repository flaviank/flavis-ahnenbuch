#!/usr/bin/env python3
"""Lädt einmalig die Ortslisten von GeoNames (CC BY 4.0) für orte_suchen.py, zusammen unter 100 MB.

Aufruf: python3 werkzeuge/orte_laden.py [LAND …]    (ohne Angabe: DE AT CH LI CZ NL IT und weltweit ab 500 Einwohnern)
Weitere Länder mit Kürzel, etwa PL für Schlesien, Pommern und Ostpreußen.
"""
import sys
import urllib.request
import zipfile
from pathlib import Path

LISTS = Path(__file__).resolve().parent.parent / "ansicht" / "karte" / "quellen" / "geonames"


def main():
    LISTS.mkdir(parents=True, exist_ok=True)
    for name in [a.upper() for a in sys.argv[1:]] or ["DE", "AT", "CH", "LI", "CZ", "NL", "IT", "cities500"]:
        target = LISTS / f"{name}.zip"
        if target.is_file():
            print(f"{name}: schon da")
            continue
        tmp = target.with_suffix(".teil")
        urllib.request.urlretrieve(f"https://download.geonames.org/export/dump/{name}.zip", tmp)
        with zipfile.ZipFile(tmp) as z:
            z.getinfo(f"{name}.txt")
        tmp.replace(target)
        print(f"{name}: geladen, {target.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
