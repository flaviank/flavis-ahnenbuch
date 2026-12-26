#!/usr/bin/env python3
"""Hilft beim Schreiben der Lebensgeschichten für die Personenseiten. Ändert nichts. Regeln: LEBENSGESCHICHTEN.md

Aufruf: python3 werkzeuge/leben.py             Arbeitsliste: wer als Nächstes, was veraltet ist
        python3 werkzeuge/leben.py NUMMER      alles Material zu einer Person, mit fertigen Zielen für Fußnoten und Links
        python3 werkzeuge/leben.py --pruefen   Verweise, Quellen und Namen in allen Texten prüfen
        python3 werkzeuge/leben.py --netz      dazu die Internetadressen in den Texten aufrufen
"""
import argparse
import csv
import datetime
import re
import sqlite3
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ansicht"))
import bauen  # noqa: E402

QUESTION = "Leben: Was ist außer den Lebensdaten bekannt?"        # daran erkennt die Liste, für wen schon im Internet gesucht wurde
LEVELS = {"beleg": "Dokument vorhanden", "bekannt": "persönlich bekannt", "amtlich": "amtlich beglaubigt", "register": "im Register gefunden",
          "familie": "laut Familie", "hinweis": "UNSICHER"}


def load():
    book = ROOT / "forschungsbuch"
    if not (book / "research.db").is_file():
        sys.exit("Noch kein Forschungsbuch angelegt.")
    data, secrets, numbers = bauen.load(book / "research.db")
    bauen.read_known(book, data)
    data["places"], data["events"], _ = bauen.read_places(book, data)
    return book, data, bauen.read_lives(book, data, numbers, secrets)


def generations(data):
    """Person → Abstand von der Ausgangsperson, nur Vorfahren."""
    start = min((p["id"] for p in data["people"]), default=None)
    parents = {}
    for r in data["relations"]:
        if r["kind"] == "parent":
            parents.setdefault(r["b"], []).append(r["a"])
    far, queue = {start: 0}, [start]
    for k in queue:
        for p in parents.get(k, ()):
            if p not in far:
                far[p] = far[k] + 1
                queue.append(p)
    return far


def living(data):
    """Wer vielleicht noch lebt: kein Tod bekannt und weder selbst noch ein Kind vor mehr als 110 Jahren geboren."""
    limit = datetime.date.today().year - 110

    def old(p):
        year = re.search(r"\d{4}", p["birth"] or "")
        return bool(year) and int(year[0]) < limit
    past = {p["id"] for p in data["people"] if p["dead"] or old(p)}
    aged = {p["id"] for p in data["people"] if old(p)}
    past |= {r["a"] for r in data["relations"] if r["kind"] == "parent" and r["b"] in aged}
    return {p["id"] for p in data["people"]} - past


def changed(book):
    """Person → Tag der letzten Änderung im Forschungsbuch, und Person → Tag der letzten Suche nach ihrem Leben."""
    db = sqlite3.connect(f"file:{quote(str(book / 'research.db'))}?mode=ro", uri=True)
    last, asked = {}, {}
    for person, at in db.execute("SELECT q.person, max(s.at) FROM search s JOIN question q ON q.id=s.question GROUP BY q.person"):
        last[person] = at[:10]
    for person, at in db.execute("SELECT row, max(at) FROM history WHERE tbl='person' GROUP BY row"):
        last[person] = max(last.get(person, ""), at[:10])
    for person, at in db.execute("SELECT q.person, max(s.at) FROM question q LEFT JOIN search s ON s.question=q.id WHERE q.text=? GROUP BY q.person", (QUESTION,)):
        asked[person] = (at or "begonnen")[:10]
    db.close()
    return last, asked


def worklist(book, data, limit):
    far, (last, asked), alive = generations(data), changed(book), living(data)
    rows = []
    for p in data["people"]:
        n, i = str(p["id"]), p["id"]
        docs = sum(i in d["persons"] for d in data["documents"])
        events = sum(i in e["persons"] for e in data["events"])
        life = data["lives"].get(n) or {}
        written = bool(life.get("blocks"))
        old = written and last.get(i, "") > life.get("stand", "")
        rich = len(p["note"] or "") >= 200 and (docs or events >= 3)
        if written and not old or not written and not rich:
            continue
        rows.append((not old, i in alive, far.get(i, 99), -docs, i, p, "veraltet" if old else "fehlt", docs))
    rows.sort(key=lambda r: r[:5])
    print(f"{sum(bool(x.get('blocks')) for x in data['lives'].values())} Texte vorhanden, {len(rows)} zu tun. Reihenfolge: Veraltetes, dann von nah nach fern, vielleicht Lebende zuletzt.\n")
    print("Nr. | Name | Generation | Text | Dokumente | im Internet gesucht")
    for _, maybe, g, _, i, p, state, docs in rows[:limit]:
        print(f"{i} | {p['name']}{' (LEBT VIELLEICHT, nur nach Rückfrage)' if maybe else ''} | {g if g < 99 else 'Seitenlinie'} | {state} | {docs} | {asked.get(i, 'noch nie')}")
    if len(rows) > limit:
        print(f"… und {len(rows) - limit} weitere (--alle)")


def material(book, data, number):
    people = {p["id"]: p for p in data["people"]}
    p = people.get(number) or sys.exit(f"Person {number} gibt es nicht.")
    towns = {o["id"]: o["name"] for o in data["places"]}
    print(f"# {p['name']} (person:{number})")
    if number in living(data):
        print("ACHTUNG: lebt vielleicht noch. Nichts schreiben und nichts suchen, ohne den Nutzer zu fragen.")
    print(f"Geboren: {p['birth'] or '?'}, {p['birthPlace'] or '?'}\nGestorben: {p['death'] or '?'}, {p['deathPlace'] or '?'}\nStand: {LEVELS[p['level']]}\nNotiz: {p['note'] or '-'}")
    print("\n## Familie, Ziele für Links")
    for r in data["relations"]:
        if number in (r["a"], r["b"]):
            other = people[r["b"] if r["a"] == number else r["a"]]
            kind = "Partner" if r["kind"] == "spouse" else "Kind" if r["a"] == number else "Elternteil"
            wed = " ".join(filter(None, [r.get("married"), r.get("marriedPlace")]))
            print(f"- {kind}: [{other['name']}](person:{other['id']}), {LEVELS[r['level']]}{', Heirat ' + wed if wed else ''}")
    print("\n## Stationen")
    for e in sorted((e for e in data["events"] if number in e["persons"] and not e.get("assumed")), key=lambda e: e["date"] or "9999"):
        place = f" in [{towns[e['place']]}](ort:{e['place']})" if e["place"] in towns else ""
        print(f"- {e['date'] or 'ohne Datum'}: {e['kind']}{place}. {e.get('text') or ''} ({LEVELS.get(e['stand'], e['stand'])})")
    print("\n## Dokumente")
    for d in data["documents"]:
        for page in d["pages"]:
            if number in page["persons"]:
                print(f"- [^{page['file']}] {d['date']}, {page['title']}. {page['facts']}")
                if page["text"]:
                    print(f"  Abschrift lesen: unterlagen/{page['file']}")
    print("\n## Funde und Fragen")
    for q in data["questions"]:
        if q["person"] == number:
            print(f"- {'Offen' if q['open'] else 'Geklärt'}: {q['text']} {q['answer'] or ''}")
            for s in q["searches"]:
                if s["result"] == "found":
                    print(f"  - [^Suche {s['id']}] {'Original gelesen' if s['proof'] else 'nicht am Original bestätigt'}. {s['source'] or ''}: {s['note'] or ''} {s['link'] or ''}")
            for h in q["hypotheses"]:
                print(f"  - VERMUTUNG ({h['status']}): {h['text']}")
    stories = book / "geschichten.csv"
    if stories.is_file():
        with stories.open(encoding="utf-8", newline="") as f:
            for g in csv.DictReader(f):
                if str(number) in (g.get("personen") or "").split("|"):
                    print(f"- Geschichte ({LEVELS.get(g['stand'], g['stand'])}): {g['titel']}. {g['text']} Quelle: {g['quelle']}")
    if str(number) in data["lives"] and data["lives"][str(number)].get("blocks"):
        print(f"\nEs gibt schon einen Text: forschungsbuch/leben/{number}.md")


def web(book):
    """Ruft jede Internetadresse in den Texten einmal auf. Geschickt wird nur die Adresse selbst."""
    pages = {}
    for path in sorted((book / "leben").glob("*.md")):
        for m in bauen.LINK.finditer(path.read_text(encoding="utf-8")):
            if m[2].startswith("http"):
                pages.setdefault(m[2], []).append(path.name)
    dead = 0
    for url, where in pages.items():
        try:
            request = urllib.request.Request(quote(url, safe=":/?#[]@!$&'()*+,;=%"), headers={"User-Agent": "Mozilla/5.0 (link check)"})
            urllib.request.urlopen(request, timeout=15).close()
        except urllib.error.HTTPError as error:
            if error.code in (404, 410):
                dead += 1
                print(f"tot: {url} in {', '.join(where)}")
            else:
                print(f"nicht prüfbar ({error.code}): {url}")
        except OSError:
            print(f"nicht erreichbar: {url} in {', '.join(where)}")
    print(f"{len(pages)} Internetadressen geprüft, {dead} tot.")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Lebensgeschichten: Arbeitsliste und Material")
    ap.add_argument("nummer", nargs="?", type=int)
    ap.add_argument("--alle", action="store_true", help="ganze Arbeitsliste")
    ap.add_argument("--pruefen", action="store_true")
    ap.add_argument("--netz", action="store_true")
    a = ap.parse_args()
    book, data, wrong = load()
    if a.pruefen or a.netz:
        print("\n".join(wrong) or "Alle Verweise, Quellen und Namen passen.")
        if a.netz:
            web(book)
        sys.exit(bool(wrong))
    if a.nummer is not None:
        return material(book, data, a.nummer)
    worklist(book, data, 10 ** 6 if a.alle else 15)


if __name__ == "__main__":
    main()
