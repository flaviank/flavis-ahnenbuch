#!/usr/bin/env python3
"""Macht aus den großen Natural-Earth-Dateien die kleine Grundkarte für die Ansicht.

Nur nötig, wenn sich die Quellen oder die Feinheit ändern: python3 -I ansicht/karte/grundkarte.py
Liest quellen/naturalearth/ und quellen/geonames/cities500.zip, schreibt grundkarte.json.
Mitteleuropa bleibt fein, je weiter weg, desto gröber. Koordinaten: Mercator, 1000 Schritte je Grad.
"""
import io
import json
import math
import zipfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
NE = HERE / "quellen" / "naturalearth"
STEP = 1000
CORE = (2.5, 44.5, 19.5, 56.0)        # Länge und Breite: hier liegen fast alle Orte
CITIES = """Hamburg Bremen Hannover Berlin Leipzig Dresden Erfurt Kassel Köln Frankfurt Stuttgart Nürnberg München
Freiburg Rostock Münster Wien Linz Graz Salzburg Innsbruck Prag Zürich Amsterdam Brüssel Straßburg Paris London
Kopenhagen Warschau Budapest Mailand Bern Breslau Rom Madrid Stockholm Oslo Dublin Bukarest Chicago Boston Washington""".split()
LOCAL = {"Köln": "Cologne", "Frankfurt": "Frankfurt am Main", "München": "Munich", "Nürnberg": "Nuremberg", "Freiburg": "Freiburg", "Hannover": "Hannover",
         "Wien": "Vienna", "Prag": "Prague", "Brüssel": "Brussels", "Straßburg": "Strasbourg", "Kopenhagen": "Copenhagen",
         "Warschau": "Warsaw", "Mailand": "Milan", "Breslau": "Wrocław", "Rom": "Rome", "Bukarest": "Bucharest"}


def project(lon, lat):
    lat = max(-60.0, min(84.0, lat))
    return lon, -math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def tolerance(lon, lat):
    away = max(CORE[0] - lon, lon - CORE[2], CORE[1] - lat, lat - CORE[3], 0)
    return 0.0015 if not away else min(0.16, 0.012 + away * 0.008)


def simplify(points):
    """Douglas-Peucker mit einer Toleranz, die vom Ort abhängt."""
    keep, stack = {0, len(points) - 1}, [(0, len(points) - 1)]
    while stack:
        a, b = stack.pop()
        (ax, ay), (bx, by) = points[a], points[b]
        dx, dy = bx - ax, by - ay
        size = dx * dx + dy * dy
        worst, at = 1.0, None
        for i in range(a + 1, b):
            x, y = points[i]
            t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / size)) if size else 0
            far = math.hypot(x - ax - t * dx, y - ay - t * dy) / tolerance(x, y)
            if far > worst:
                worst, at = far, i
        if at:
            keep.add(at)
            stack += [(a, at), (at, b)]
    return [points[i] for i in sorted(keep)]


def text(lines, close=False):
    out = []
    for line in lines:
        pts = [(round(x * STEP), round(y * STEP)) for x, y in (project(*p) for p in line)]
        pts = [p for i, p in enumerate(pts) if not i or p != pts[i - 1]]
        if len(pts) < (4 if close else 2):
            continue
        s, (x, y) = f"M{pts[0][0]} {pts[0][1]}l", pts[0]
        s += " ".join(f"{u - v[0]} {w - v[1]}" for v, (u, w) in zip(pts, pts[1:]))
        out.append(s.replace(" -", "-") + ("z" if close else ""))
    return "".join(out)


def features(name):
    return json.loads((NE / f"{name}.geojson").read_text(encoding="utf-8"))["features"]


def polygons(geometry):
    return geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]


def size(ring):
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    return max(max(xs) - min(xs), max(ys) - min(ys))


def countries():
    """Land als Fläche, gemeinsame Grenzen als Linien. Nachbarn teilen sich jede vereinfachte Linie, daher keine Spalten."""
    rings, labels = [], []
    for f in features("ne_10m_admin_0_countries"):
        p = f["properties"]
        if p["ADMIN"] == "Antarctica":
            continue
        if p["scalerank"] <= 3 and p["LABELRANK"] <= 5:
            x, y = project(p["LABEL_X"], p["LABEL_Y"])
            labels.append([p["NAME_DE"], round(x, 2), round(y, 2), p["LABELRANK"]])
        for poly in polygons(f["geometry"]):
            for ring in poly:
                ring = [(round(q[0], 6), round(q[1], 6)) for q in ring]
                if size(ring) > 5 * tolerance(*ring[0]):
                    rings.append(ring[:-1] if ring[0] == ring[-1] else ring)
    near = defaultdict(set)
    for r in rings:
        for i, q in enumerate(r):
            near[q] |= {r[i - 1], r[(i + 1) % len(r)]}
    used, owners, land = {}, defaultdict(int), []
    for r in rings:
        cuts = [i for i, q in enumerate(r) if len(near[q]) > 2] or [r.index(min(r))]
        out = []
        for a, b in zip(cuts, cuts[1:] + [cuts[0] + len(r)]):
            arc = [r[i % len(r)] for i in range(a, b + 1)]
            back = (arc[-1], arc[-2]) < (arc[0], arc[1])
            key = tuple(reversed(arc)) if back else tuple(arc)
            if key not in used:
                mid = simplify(key[:len(key) // 2 + 1])[:-1] + simplify(key[len(key) // 2:]) if key[0] == key[-1] else simplify(key)
                used[key] = mid
            owners[key] += 1
            out += (used[key][::-1] if back else used[key])[:-1]
        land.append(out + out[:1])
    return text(land, True), text([used[k] for k, n in owners.items() if n > 1]), labels


def waters():
    lakes, rivers = [], []
    for f in features("ne_10m_lakes"):
        for poly in polygons(f["geometry"]):
            ring = poly[0]
            core = tolerance(*ring[0]) < 0.005
            if f["properties"]["scalerank"] <= (6 if core else 1) and size(ring) > (0.02 if core else 0.4):
                lakes.append(simplify(ring[:len(ring) // 2 + 1])[:-1] + simplify(ring[len(ring) // 2:]))
    for name, most in (("ne_10m_rivers_lake_centerlines", 7), ("ne_10m_rivers_europe", 12)):
        for f in features(name):
            g = f["geometry"]
            if not g or (f["properties"].get("scalerank") or 0) > most:
                continue
            for line in g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]:
                if any(tolerance(*q[:2]) < 0.005 for q in line):
                    rivers.append(simplify([tuple(q[:2]) for q in line]))
    return text(lakes, True), text(rivers)


def cities():
    """Städte zur Orientierung, jede mit der Vergrößerung (Bildpunkte je Grad), ab der ihr Name erscheint."""
    best, more = {}, []
    names = {LOCAL.get(c, c): c for c in CITIES}
    with zipfile.ZipFile(HERE / "quellen" / "geonames" / "cities500.zip") as z:
        for line in io.TextIOWrapper(z.open("cities500.txt"), "utf-8"):
            r = line.split("\t")
            people = int(r[14] or 0)
            if r[8] in ("DE", "AT", "CH") and people >= 25000 and r[7] != "PPLX":
                more.append((people, r[1], float(r[5]), float(r[4])))
            for n in {r[1], r[2]} & names.keys():
                if int(r[14] or 0) > best.get(names[n], (0,))[0]:
                    best[names[n]] = (int(r[14]), float(r[5]), float(r[4]))
    if len(best) < len(CITIES):
        print("Nicht gefunden:", sorted(set(CITIES) - best.keys()))
    out = [[n, *(round(v, 3) for v in project(lon, lat)), 38] for n, (_, lon, lat) in best.items()]
    for people, n, lon, lat in sorted(more, reverse=True):
        x, y = project(lon, lat)
        if all(math.hypot(x - o[1], y - o[2]) > 0.03 for o in out):
            out.append([n, round(x, 3), round(y, 3), 90 if people > 200000 else 160 if people > 90000 else 280])
    return out


def main():
    land, borders, labels = countries()
    lakes, rivers = waters()
    data = dict(step=STEP, land=land, borders=borders, lakes=lakes, rivers=rivers, countries=labels, cities=cities())
    target = HERE / "grundkarte.json"
    target.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print({k: len(v) for k, v in data.items() if k != "step"}, f"→ {target.stat().st_size / 1000:.0f} kB")


if __name__ == "__main__":
    main()
