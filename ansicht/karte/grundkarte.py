#!/usr/bin/env python3
"""Macht aus den großen Kartendateien die kleine Grundkarte für die Ansicht.

Nur nötig, wenn sich die Quellen oder die Feinheit ändern. Vorher osm_laden.py, dann python3 -I ansicht/karte/grundkarte.py
Küsten, Flüsse, Seen und Grenzen in Mitteleuropa aus OpenStreetMap (quellen/osm/), Grenzen und Seen weiter weg aus
Natural Earth (quellen/naturalearth/), Orte aus quellen/geonames/cities500.zip. Schreibt grundkarte.json.
Mitteleuropa bleibt fein, je weiter weg, desto gröber. Koordinaten: Mercator, STEP Schritte je Grad.
"""
import gzip
import io
import json
import math
import struct
import zipfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
NE = HERE / "quellen" / "naturalearth"
OSM = HERE / "quellen" / "osm"
STEP = 4000
FINE = 0.0007                          # Abweichung in Grad, rund 50 m
CORE = (2.5, 44.5, 19.5, 56.0)        # Länge und Breite: hier liegen fast alle Orte
CITIES = """Hamburg Bremen Hannover Berlin Leipzig Dresden Erfurt Kassel Köln Frankfurt Stuttgart Nürnberg München
Freiburg Rostock Münster Wien Linz Graz Salzburg Innsbruck Prag Zürich Amsterdam Brüssel Straßburg Paris London
Kopenhagen Warschau Budapest Mailand Bern Breslau Rom Madrid Stockholm Oslo Dublin Bukarest Chicago Boston Washington""".split()
LOCAL = {"Köln": "Cologne", "Frankfurt": "Frankfurt am Main", "München": "Munich", "Nürnberg": "Nuremberg", "Freiburg": "Freiburg", "Hannover": "Hannover",
         "Wien": "Vienna", "Prag": "Prague", "Brüssel": "Brussels", "Straßburg": "Strasbourg", "Kopenhagen": "Copenhagen",
         "Warschau": "Warsaw", "Mailand": "Milan", "Breslau": "Wrocław", "Rom": "Rome", "Bukarest": "Bucharest"}
GERMAN = {"Antwerp": "Antwerpen", "Geneva": "Genf", "Lucerne": "Luzern", "The Hague": "Den Haag", "Venice": "Venedig", "Padova": "Padua"}
# Ab welcher Flusslänge (km) ein Fluss bei welcher Vergrößerung (Bildpunkte je Grad) erscheint
RIVERS = [(150, 24), (70, 90), (35, 220), (12, 450)]


def project(lon, lat):
    lat = max(-60.0, min(84.0, lat))
    return lon, -math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def tolerance(lon, lat):
    away = max(CORE[0] - lon, lon - CORE[2], CORE[1] - lat, lat - CORE[3], 0)
    return FINE if not away else min(0.16, 0.004 + away * 0.008)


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


def inside(q):
    return CORE[0] <= q[0] <= CORE[2] and CORE[1] <= q[1] <= CORE[3]


def clip(line, keep):
    """Zerlegt eine Linie in die Stücke, deren Punkte innerhalb (keep) oder außerhalb des feinen Gebiets liegen."""
    run, out = [], []
    for q in line:
        if inside(q) == keep:
            run.append(q)
        else:
            out.append(run)
            run = []
    return [r for r in out + [run] if len(r) > 1]


def osm(name):
    with gzip.open(OSM / f"{name}.json.gz") as f:
        return json.load(f)["elements"]


def points(geometry):
    return [(q["lon"], q["lat"]) for q in geometry if q]


def join(lines):
    """Hängt Linien aneinander, wo sich genau zwei Enden treffen."""
    ends = defaultdict(list)
    for i, line in enumerate(lines):
        ends[line[0]].append(i)
        ends[line[-1]].append(i)
    used, out = set(), []

    def follow(line):
        while line[0] != line[-1] and len(ends[line[-1]]) == 2:
            more = [i for i in ends[line[-1]] if i not in used]
            if not more:
                break
            used.add(more[0])
            nxt = lines[more[0]]
            line = line + (nxt if nxt[0] == line[-1] else nxt[::-1])[1:]
        return line
    for i, line in enumerate(lines):
        if i not in used:
            used.add(i)
            out.append(follow(follow(list(line))[::-1])[::-1])
    return out


def closed(ring):
    """Vereinfacht einen geschlossenen Ring in zwei Hälften, sonst fiele er zusammen."""
    half = len(ring) // 2
    return simplify(ring[:half + 1])[:-1] + simplify(ring[half:])


def turn(ring, left):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:]))
    return ring if (area > 0) == left else ring[::-1]


def coast():
    """Landflächen der ganzen Welt. Inseln und Ausbuchtungen, die man in der Ferne nie sieht, fallen vorher weg."""
    with zipfile.ZipFile(next(OSM.glob("simplified-land*.zip"))) as z:
        raw = z.read(next(n for n in z.namelist() if n.endswith(".shp")))
    radius, at, land = 6378137.0, 100, []
    while at < len(raw):
        words = struct.unpack(">i", raw[at + 4:at + 8])[0]
        body = at + 8
        at = body + 2 * words
        if struct.unpack("<i", raw[body:body + 4])[0] != 5:
            continue
        parts, total = struct.unpack("<2i", raw[body + 36:body + 44])
        starts = struct.unpack(f"<{parts}i", raw[body + 44:body + 44 + 4 * parts]) + (total,)
        first = body + 44 + 4 * parts
        flat = struct.unpack(f"<{2 * total}d", raw[first:first + 16 * total])
        for a, b in zip(starts, starts[1:]):
            ring = [(math.degrees(flat[2 * i] / radius), math.degrees(2 * math.atan(math.exp(flat[2 * i + 1] / radius)) - math.pi / 2)) for i in range(a, b)]
            if max(q[1] for q in ring) < -60 or size(ring) < 5 * tolerance(*ring[0]):
                continue
            thin = [ring[0]]
            for q in ring[1:-1]:
                if math.hypot(q[0] - thin[-1][0], q[1] - thin[-1][1]) > tolerance(*q) / 3:
                    thin.append(q)
            if len(thin) > 3:
                land.append(closed(thin + ring[:1]))
    return text(land, True)


def countries():
    """Ländernamen, dazu die Grenzen: in der Nähe aus OpenStreetMap, weiter weg die gemeinsamen Linien aus Natural Earth."""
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
                rings.append(ring[:-1] if ring[0] == ring[-1] else ring)
    near = defaultdict(set)
    for r in rings:
        for i, q in enumerate(r):
            near[q] |= {r[i - 1], r[(i + 1) % len(r)]}
    owners = defaultdict(int)
    for r in rings:
        cuts = [i for i, q in enumerate(r) if len(near[q]) > 2] or [r.index(min(r))]
        for a, b in zip(cuts, cuts[1:] + [cuts[0] + len(r)]):
            arc = tuple(r[i % len(r)] for i in range(a, b + 1))
            owners[min(arc, arc[::-1])] += 1
    lines = [simplify(part) for arc, n in owners.items() if n > 1 for part in clip(arc, False)]
    fine = {e["id"]: points(e["geometry"]) for e in osm("grenzen")
            if e["tags"].get("maritime") != "yes" and e["tags"].get("border_type") not in ("territorial", "contiguous", "eez") and e["tags"].get("natural") != "coastline"}
    lines += [simplify(part) for line in join([v for v in fine.values() if len(v) > 1]) for part in clip(line, True)]
    return text(lines), labels


def lakes():
    out = []
    for f in features("ne_10m_lakes"):
        for poly in polygons(f["geometry"]):
            ring = [tuple(q[:2]) for q in poly[0]]
            if not inside(ring[0]) and f["properties"]["scalerank"] <= 1 and size(ring) > 0.4:
                out.append(closed(turn(ring, True)))
    for e in osm("seen"):
        sides = {"outer": [], "inner": []}
        if e["type"] == "way":
            sides["outer"].append(points(e["geometry"]))
        for m in e.get("members", []):
            if m["type"] == "way" and m.get("geometry"):
                sides["inner" if m["role"] == "inner" else "outer"].append(points(m["geometry"]))
        for side, least in (("outer", 0.012), ("inner", 0.004)):
            for ring in join([v for v in sides[side] if len(v) > 1]):
                if ring[0] == ring[-1] and len(ring) > 3 and size(ring) > least and inside(ring[0]):
                    out.append(closed(turn(ring, side == "outer")))
    return text(out, True)


def rivers():
    """Flüsse nach Wichtigkeit. Es zählt der längste Weg von der Quelle bis hierher oder die Länge unter demselben Namen.

    In OpenStreetMap zeigen Flusslinien immer flussabwärts, daher lässt sich der Weg aufaddieren.
    """
    ways, buried = {}, set()                             # Unterirdisches zählt für den Zusammenhang mit, gezeichnet werden nur kurze Stücke
    for file in sorted(OSM.glob("fluesse_*.json.gz")):
        for e in osm(file.name[:-8]):
            if e.get("geometry"):
                line = points(e["geometry"])
                if len(line) > 1:
                    ways[e["id"]] = (line, e["tags"].get("name", ""))
                    if e["tags"].get("tunnel") not in (None, "no", "culvert"):
                        buried.add(e["id"])

    def km(a, b):
        return math.hypot((a[0] - b[0]) * math.cos(math.radians(a[1])), a[1] - b[1]) * 111.2
    ending, length = defaultdict(list), {}
    for i, (line, _) in ways.items():
        ending[line[-1]].append(i)
        length[i] = sum(map(km, line, line[1:]))
    reach = {}
    for first in ways:                                   # Tiefe zuerst, ohne Rekursion. Ein Kreis im Netz zählt nicht doppelt
        stack = [(first, False)]
        while stack:
            i, ready = stack.pop()
            line = ways[i][0]
            if ready:
                far, before = 0, None
                for q in line:
                    far += km(before, q) if before else 0
                    far = max([far] + [reach[j] for j in ending.get(q, ()) if j != i and reach.get(j) is not None])
                    before = q
                reach[i] = far
            elif i not in reach:
                reach[i] = None
                stack.append((i, True))
                stack += [(j, False) for q in line for j in ending.get(q, ()) if j not in reach]
    parent = {i: i for i in ways}

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    seen = {}
    for i, (line, name) in ways.items():
        for q in (line[0], line[-1]):
            if name:
                parent[root(i)] = root(seen.setdefault((name, q), i))
    named = defaultdict(float)
    for i in ways:
        named[root(i)] += length[i]
    groups = defaultdict(list)
    for i, (line, name) in ways.items():
        value = max(reach[i], named[root(i)] if name else 0)
        level = next((zoom for least, zoom in RIVERS if value >= least), None)
        if level and not (i in buried and length[i] > 1):
            groups[level].append(line)
    far = []
    for name, most in (("ne_10m_rivers_lake_centerlines", 7), ("ne_10m_rivers_europe", 12)):
        for f in features(name):
            g = f["geometry"]
            if g and (f["properties"].get("scalerank") or 0) <= most:
                for line in g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]:
                    if any(inside(q) for q in line):
                        far += [simplify(part) for part in clip([tuple(q[:2]) for q in line], False)]
    out = []
    for _, zoom in RIVERS:
        fine = [simplify(part) for line in join(groups[zoom]) for part in clip(line, True)]
        out.append([zoom, text(fine + (far if zoom == RIVERS[0][1] else []))])
    return out


def cities():
    """Städte zur Orientierung, jede mit der Vergrößerung (Bildpunkte je Grad), ab der ihr Name erscheint."""
    best, more = {}, []
    names = {LOCAL.get(c, c): c for c in CITIES}
    home = [(200000, 90), (90000, 160), (25000, 280), (10000, 480), (5000, 750), (1500, 1200)]     # Deutschland, Österreich, Schweiz
    abroad = [(250000, 90), (100000, 160), (40000, 280), (15000, 480), (7000, 750), (2500, 1200)]
    with zipfile.ZipFile(HERE / "quellen" / "geonames" / "cities500.zip") as z:
        for line in io.TextIOWrapper(z.open("cities500.txt"), "utf-8"):
            r = line.split("\t")
            people, lon, lat = int(r[14] or 0), float(r[5]), float(r[4])
            if r[7] not in ("PPLX", "PPLH", "PPLQ", "PPLW") and "(Kreis" not in r[1] and (r[8] in ("DE", "AT", "CH") or inside((lon, lat))):
                zoom = next((k for least, k in (home if r[8] in ("DE", "AT", "CH") else abroad) if people >= least), None)
                if zoom:
                    more.append((zoom, -people, GERMAN.get(r[1], r[1]), lon, lat))
            for n in {r[1], r[2]} & names.keys():
                if people > best.get(names[n], (0,))[0]:
                    best[names[n]] = (people, lon, lat)
    if len(best) < len(CITIES):
        print("Nicht gefunden:", sorted(set(CITIES) - best.keys()))
    out, cells = [], defaultdict(list)

    def put(name, x, y, zoom):
        out.append([name, round(x, 3), round(y, 3), zoom])
        cells[int(x // .03), int(y // .03)].append((x, y))
    for n, (_, lon, lat) in best.items():
        put(n, *project(lon, lat), 38)
    for zoom, _, n, lon, lat in sorted(more):
        x, y = project(lon, lat)
        least, i, j = .03 if zoom < 480 else .012, int(x // .03), int(y // .03)
        if all(math.hypot(x - a, y - b) > least for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in cells.get((i + u, j + v), ())):
            put(n, x, y, zoom)
    return out


def main():
    borders, labels = countries()
    data = dict(step=STEP, land=coast(), borders=borders, lakes=lakes(), rivers=rivers(), countries=labels, cities=cities())
    target = HERE / "grundkarte.json"
    target.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    parts = {k: f"{len(json.dumps(v, ensure_ascii=False)) / 1000:.0f} kB" for k, v in data.items() if k != "step"}
    print(parts, [len(r[1]) for r in data["rivers"]], len(data["cities"]), f"→ {target.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
