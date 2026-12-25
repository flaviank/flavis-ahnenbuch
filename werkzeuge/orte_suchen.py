#!/usr/bin/env python3
"""Sucht einen Ort in den heruntergeladenen GeoNames-Listen, ganz ohne Internet.

Aufruf: python3 -I werkzeuge/orte_suchen.py NAME [LAND]    (LAND: DE, AT, CZ, NL, US ...)
Einmalig vorher die Listen laden: python3 werkzeuge/orte_laden.py
DE, AT, CH, LI, CZ, NL und IT enthalten jedes Dorf, alle anderen Länder nur Orte ab 500 Einwohnern.
Bei mehreren Treffern entscheidet die Gegend, im Zweifel den Ort in orte.csv auf „unklar“ lassen.
"""
import io
import sys
import unicodedata
import zipfile
from pathlib import Path

LISTS = Path(__file__).resolve().parent.parent / "ansicht" / "karte" / "quellen" / "geonames"


def key(text):
    text = unicodedata.normalize("NFKD", text.lower().replace("ß", "ss"))
    return "".join(c for c in text if c.isalnum())


def main():
    for stream in (sys.stdout, sys.stderr):                         # sonst scheitern manche Zeichen unter Windows
        stream.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if not any(LISTS.glob("*.zip")):
        sys.exit("Noch keine Ortslisten da. Einmalig laden: python3 werkzeuge/orte_laden.py")
    want, land, hits = key(sys.argv[1]), sys.argv[2].upper() if len(sys.argv) > 2 else "", set()
    for file in sorted(LISTS.glob("*.zip")):
        with zipfile.ZipFile(file) as z:
            for line in io.TextIOWrapper(z.open(file.stem + ".txt"), "utf-8"):
                r = line.split("\t")
                if r[6] in "PAS" and (not land or r[8] == land) and any(want in key(n) for n in (r[1], r[2], *r[3].split(","))):
                    exact = any(want == key(n) for n in (r[1], r[2], *r[3].split(",")))
                    hits.add((not exact, r[6] != "P", -int(r[14] or 0), r[1], r[8], r[4], r[5], r[7]))
    for exact, _, people, name, cc, lat, lon, kind in sorted(hits)[:25]:
        print(f"{'  ' if exact else '= '}{name} ({cc}, {kind})  lat {lat}  lon {lon}  Einwohner {-people or '?'}")
    print(f"{len(hits)} Treffer" + (", die ersten 25 gezeigt" if len(hits) > 25 else ""))


if __name__ == "__main__":
    main()
