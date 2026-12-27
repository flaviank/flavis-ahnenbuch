#!/usr/bin/env python3
"""Erzeugt die erfundene Beispielfamilie neu. Nur nötig, wenn sich das Beispiel ändern soll.

Aufruf: python3 beispiel/erzeugen.py [PFAD/ZU/helper.py]
Alle Personen, Quellen und Dokumente sind frei erfunden, nur die Orte gibt es wirklich.
"""
import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOK = HERE / "forschungsbuch"
HELPER = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / ".claude/skills/ancestor-helper/scripts/helper.py"
REG, CERT, FAM, LEAD = "Taufbuch (erfunden)", "Ahnenpass, amtlich beglaubigt (erfunden)", "told by family", "Fremder Stammbaum im Netz (erfunden)"
# Kekulé-Nummer: Name, Geburtsname, Geburt, Ort, Tod, Ort, Herkunft. Vater = 2n, Mutter = 2n+1
PEOPLE = {
    1: ("Mira Tannhuber", "Tannhuber", "1990-04-12", "Linz", None, None, FAM),
    2: ("Jonas Tannhuber", "Tannhuber", "1958-09-03", "Linz", None, None, FAM),
    3: ("Silke Wattjes", "Wattjes", "1961-02-17", "Husum", None, None, FAM),
    4: ("Alois Tannhuber", "Tannhuber", "1926-06-21", "Hallstatt", "1999-11-02", "Linz", "Geburtsurkunde (erfunden)"),
    5: ("Rosa Kipfelberger", "Kipfelberger", "1930-01-08", "Passau", "2011-05-30", "Linz", FAM),
    6: ("Hinnerk Wattjes", "Wattjes", "1929-10-14", "Husum", "1987-03-19", "Husum", "Geburtsurkunde (erfunden)"),
    7: ("Verena Zellwegli", "Zellwegli", "1934-07-25", "Appenzell", "2015-12-06", "Husum", FAM),
    8: ("Matthäus Tannhuber", "Tannhuber", "1894-09-20", "Hallstatt", "1963-02-11", "Hallstatt", REG),
    9: ("Theresia Salzwimmer", "Salzwimmer", "1899-03-15", "Hallstatt", "1978-08-24", "Hallstatt", REG),
    10: ("Xaver Kipfelberger", "Kipfelberger", "1896-12-01", "Passau", "1944", "Passau", CERT),
    11: ("Kreszenz Donaubauer", "Donaubauer", "1902-05-19", "Passau", "1981-01-07", "Passau", CERT),
    12: ("Momme Wattjes", "Wattjes", "1891-04-04", "Husum", "1960-10-28", "Husum", REG),
    13: ("Frauke Deichgräfin", "Deichgräfin", "1897-08-13", "Lübeck", "1972-06-16", "Husum", CERT),
    14: ("Jakob Zellwegli", "Zellwegli", "1901-11-23", "Appenzell", "1969-09-09", "Appenzell", FAM),
    15: ("Babette Sennhauserin", "Sennhauserin", "1906-02-02", "Appenzell", "1990-04-18", "Appenzell", FAM),
    16: ("Leopold Tannhuber", "Tannhuber", "1861-11-15", "Hallstatt", "1929-01-20", "Hallstatt", REG),
    17: ("Barbara Gosaumüllner", "Gosaumüllner", "1868-12-04", "Hallstatt", "1941-03-03", "Hallstatt", REG),
    18: ("Anton Salzwimmer", "Salzwimmer", "abt 1865", "Hallstatt", "1932", "Hallstatt", LEAD),
    20: ("Korbinian Kipfelberger", "Kipfelberger", "1859-07-08", "Passau", "1921-04-14", "Passau", CERT),
    21: ("Walburga Innzeller", "Innzeller", "1866-02-25", "Passau", "1938-10-10", "Passau", CERT),
    22: ("Georg Donaubauer", "Donaubauer", "1870", "Bamberg", None, None, LEAD),
    24: ("Harro Wattjes", "Wattjes", "1857-01-30", "Husum", "1917-12-12", "Husum", REG),
    25: ("Stine Priellsen", "Priellsen", "1863-09-09", "Husum", "1940-02-05", "Husum", REG),
    26: ("Detlef Deichgräfin", "Deichgräfin", "abt 1868", None, None, None, LEAD),
    28: ("Ueli Zellwegli", "Zellwegli", "1872", "Appenzell", "1950", "Appenzell", FAM),
    32: ("Ignaz Tannhuber", "Tannhuber", "1829-07-31", "Hallstatt", "1890-05-05", "Hallstatt", REG),
    33: ("Apollonia Seewimmer", "Seewimmer", "1834-02-09", "Hallstatt", "1899-12-24", "Hallstatt", REG),
    40: ("Kilian Kipfelberger", "Kipfelberger", "abt 1825", "Bamberg", "1888", "Passau", LEAD),
    48: ("Broder Wattjes", "Wattjes", "1822-06-06", "Husum", "1881-08-01", "Husum", REG),
    49: ("Wiebke Halligsen", "Halligsen", "1830-03-27", "Husum", "1895-11-11", "Husum", LEAD),
    80: ("Veit Kipfelberger", "Kipfelberger", "abt 1790", "Bamberg", "1851-03-02", "Bamberg", REG),
    64: ("Vinzenz Tannhuber", "Tannhuber", "abt 1795", "Hallstatt", "1858-01-17", "Hallstatt", LEAD),
}
# Nur vermutete Eltern: ab hier strichelt die Ansicht, auch wenn die Person selbst belegt ist
MAYBE = {40: "Vermutung: gleicher Name und Beruf, Herkunft aus Bamberg nicht belegt"}
WED = {2: ("1986-06-14", "Linz"), 4: ("1955-05-07", "Linz"), 6: ("1959-08-22", "Husum"), 8: ("1922-10-10", "Hallstatt"), 10: ("1925-02-03", "Passau"), 16: ("1890-04-22", "Hallstatt")}
PLACES = [("Hallstatt", "Oberösterreich", "Österreich", 47.5622, 13.6493), ("Linz", "Oberösterreich", "Österreich", 48.3064, 14.2861),
          ("Passau", "Bayern", "Deutschland", 48.5665, 13.4312), ("Bamberg", "Bayern", "Deutschland", 49.8988, 10.9028),
          ("Husum", "Schleswig-Holstein", "Deutschland", 54.4858, 9.0524), ("Lübeck", "Schleswig-Holstein", "Deutschland", 53.8689, 10.6873),
          ("Appenzell", "Appenzell Innerrhoden", "Schweiz", 47.3310, 9.4096)]


def call(*args):
    run = subprocess.run([sys.executable, "-I", "-B", str(HELPER), "--dir", str(BOOK), *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    out = json.loads(run.stdout) if run.stdout.strip() else {}
    if run.returncode:
        sys.exit(f"{args}\n{run.stdout}{run.stderr}")
    return out


def write(name, head, lines):
    with (BOOK / name).open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([head.split(","), *lines])


def main():
    if not HELPER.is_file():
        sys.exit(f"helper.py nicht gefunden: {HELPER}")
    shutil.rmtree(BOOK, ignore_errors=True)
    call("init")
    call("setup-standard", "--user-said-yes")
    ids = {}
    for n, (name, surname, born, where, died, there, origin) in PEOPLE.items():
        args = ["person-add", "--name", name, "--surname", surname, "--sex", "f" if n % 2 and n > 1 or n == 1 else "m",
                "--birth", born, "--origin", origin, "--note", "Erfundene Person."]
        if n > 3:
            args += ["--deceased", "--user-said-yes"]
        if where:                                                      # fehlt er, zeigt die Karte den Ort des Kindes als Vermutung
            args += ["--birth-place", where]
        if died:
            args += ["--death", died]
        if there:
            args += ["--death-place", there]
        ids[n] = call(*args)["id"]
    for n in PEOPLE:
        if n > 1:
            call("relate", "parent", ids[n], ids[n // 2], "--origin", MAYBE.get(n, PEOPLE[n][6]))
        if n % 2 == 0 and n + 1 in PEOPLE:
            call("relate", "spouse", ids[n], ids[n + 1], "--origin", PEOPLE[n][6], *(("--date", WED[n][0], "--place", WED[n][1]) if n in WED else ()))
    # Zwei mögliche Väter: der eingetragene Ehemann der Mutter und der leibliche Vater laut Familie
    other = call("person-add", "--name", "Nis Butenschön", "--surname", "Butenschön", "--sex", "m", "--birth", "abt 1826",
                 "--origin", FAM, "--note", "Erfundene Person.", "--deceased", "--user-said-yes")["id"]
    call("relate", "parent", other, ids[24], "--origin", FAM)
    q = call("question-add", "--person", ids[64], "--text", "Wer waren die Eltern von Vinzenz Tannhuber?")["id"]
    call("question-add", "--person", ids[22], "--text", "Stammt Georg Donaubauer wirklich aus Bamberg?")
    h = call("hypothesis-add", "--question", q, "--text", "Vinzenz ist ein Sohn des Salzarbeiters Urban Tannhuber.")["id"]
    call("hypothesis-evidence", h, "--side", "for", "--text", "Gleicher Hausname und passendes Alter.")
    call("hypothesis-evidence", h, "--side", "against", "--text", "Im Taufbuch fehlt das Jahr 1795.")

    # Im Register gefunden, das Bild des Kirchenbuchs fehlt noch
    q = call("question-add", "--person", ids[18], "--text", "Taufeintrag von Anton Salzwimmer?")["id"]
    found = call("log", "--question", q, "--source", 2, "--result", "found", "--seen", "index", "--index-kind", "register", "--years", "1865",
                 "--spellings", "Salzwimmer", "--link", "https://example.org/", "--note", "Erfunden: Taufe 1865 in Hallstatt, Name und Ort passen.")["id"]

    place = {p[0]: f"O{i:03}" for i, p in enumerate(PLACES, 1)}
    write("orte.csv", "id,name,heute,region,land,lat,lon,genauigkeit,schreibweisen,notiz", [(place[n], n, "", r, l, a, o, "ort", "", "") for n, r, l, a, o in PLACES])
    write("ereignisse.csv", "id,personen,art,von,bis,ort,folge,text,stand,quelle", [
        ("E001", ids[32], "Beruf", "1850", "1888", place["Hallstatt"], "", "Arbeiter im Salzbergwerk", "beleg", "Erfunden"),
        ("E002", ids[24], "Beruf", "1880", "1915", place["Husum"], "", "Krabbenfischer", "beleg", "Erfunden"),
        ("E003", ids[7], "Wohnort", "1955", "1959", place["Lübeck"], "", "Arbeitete in einer Marzipanfabrik", "familie", "Erfunden"),
        ("E004", ids[7], "Beruf", "", "", "", "", "Zuckerbäckerin", "familie", "Erfunden")])
    write("eltern.csv", "kind,elternteil,art,text", [
        (ids[24], ids[48], "rechtlich", "Steht im Taufbuch als Vater, Ehemann der Mutter."),
        (ids[24], other, "leiblich", "Erzählt die Familie, eine Urkunde gibt es nicht.")])
    write("register.csv", "suche,was,bild,wo,bejaht", [
        (found, "Taufe Anton Salzwimmer 1865", "Film 0000000, Bild 12 (erfunden)", "Lesesaal (erfunden)", "2026-12-26")])
    write("bekannt.csv", "person,zu,von,bejaht", [                     # wer hat wen selbst gekannt
        (ids[a], ids[b] if b else "", ids[by], "2026-12-26") for a, b, by in
        ((2, 1, 1), (3, 1, 1), (2, 0, 1), (3, 0, 1), (5, 2, 2), (5, 0, 1), (7, 3, 3), (7, 0, 1), (6, 3, 3), (1, 0, 3))])
    write("geschichten.csv", "id,linie,personen,titel,text,stand,quelle", [
        ("G001", "Zellwegli", f"{ids[7]}|{ids[6]}", "Vom Berg ans Meer", "Verena kam aus Appenzell nach Lübeck und blieb wegen eines Krabbenfischers im Norden.", "familie", "Erfunden")])
    (BOOK / "leben").mkdir()
    (BOOK / "leben" / f"{ids[8]}.md").write_text("""---
person: Matthäus Tannhuber
stand: 2026-12-26
satz: Salzarbeiter in Hallstatt, der sein ganzes Leben am See blieb
namen: in der Familie Hias genannt
---
Matthäus Tannhuber kam 1894 in [Hallstatt](ort:@ORT@) zur Welt. Der Vater [Leopold](person:@VATER@) war Salzarbeiter, Pate war Anton Salzwimmer.[^tannhuber/1894-09-20_taufeintrag_tannhuber-matthaeus.jpg]

## Am See

1922 heiratete er [Theresia Salzwimmer](person:@FRAU@). Die Familie erzählt, dass er jeden Sonntag über den See ruderte.[^Erzählt in der Familie, erfunden]

![Der Taufeintrag von 1894](tannhuber/1894-09-20_taufeintrag_tannhuber-matthaeus.jpg)
""".replace("@ORT@", place["Hallstatt"]).replace("@VATER@", str(ids[16])).replace("@FRAU@", str(ids[9])), encoding="utf-8")
    print(f"{len(ids) + 1} erfundene Personen angelegt in {BOOK}")


if __name__ == "__main__":
    main()
