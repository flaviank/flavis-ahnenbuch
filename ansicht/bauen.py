#!/usr/bin/env python3
"""Erzeugt aus dem Forschungsbuch die lokale Ansicht `stammbaum.html`.

Liest die Datenbank ausschließlich (mode=ro) und braucht nur die Standardbibliothek.
Vorschaubilder der Dokumente entstehen in ansicht/vorschau/ (privat, nicht in Git).
Aufruf: python3 ansicht/bauen.py [--beispiel] [--start PERSON_ID]
--beispiel zeigt die erfundene Beispielfamilie aus beispiel/ und lässt eigene Daten unberührt.
Private Zusätze liegen in eigenes/ (nicht in Git): links.json und nach_dem_bauen.py, siehe AGENTS.md.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import unicodedata
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "unterlagen"
PREVIEWS = ROOT / "ansicht" / "vorschau"
TOLD = re.compile(r"user|told by (the )?(user|family)( \([^)]*\))?", re.I)
# „ohne Urkunde“ ist kein Beleg
RECORD = re.compile(r"(?<!ohne )(?:urkunde|matrik|kirchenb[uü]ch|taufbuch|trauungsbuch|traubuch|heiratsbuch|sterbebuch|totenbuch|(?:tauf|trau|heirats|geburts|sterbe|begräbnis)eintrag|geburtenbuch|standesamt|zivilstand|pfarrbuch|stammbuch|certificate|register)", re.I)
# Steht die Vermutung schon in der Herkunft, hilft auch ein Kirchenbuch nicht
GUESS = re.compile(r"\b(vermut|wahrscheinlich|probably|possibly)", re.I)
# „Kirchenbuch, nur Index“: das Original hat niemand gesehen
INDEX = re.compile(r"\bindex\b", re.I)
# Ahnenpass: vom Amt oder Pfarramt gestempelt, also mit der Urkunde verglichen, aber nicht das Original
CERTIFIED = re.compile(r"(?<!nicht )beglaubigt", re.I)
# So heißt die Quelle für Familienpapiere im Forschungsbuch
FAMILY = "Family papers and relatives"
# Vom Amt gestrichene Elternschaft: der Elternteil bleibt unsicher, auch wenn seine eigenen Daten beglaubigt sind
STRUCK = re.compile(r"nicht amtlich", re.I)
# Arten der Elternschaft in eltern.csv, siehe AGENTS.md
PARENT_KINDS = {"leiblich", "rechtlich", "adoptiv", "stief", "pflege"}
# Fremde Stammbäume (tree) und Unklares (unknown) bleiben unsicher, auch wenn der Nutzer den Fund bejaht hat
INDEX_KINDS = {"register", "transcription"}
UNSURE = re.compile(r"\?|\b(unsicher|vermutlich|wahrscheinlich|unklar|fraglich|probably|possibly|perhaps|uncertain)\b", re.I)


def rows(db, table):
    """Alle Zeilen einer Tabelle; ältere Forschungsbücher haben manche Tabellen noch nicht."""
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone():
        return []
    return [dict(r) for r in db.execute(f"SELECT * FROM {table}")]


def origin_level(origin):
    origin = (origin or "").strip()
    if TOLD.fullmatch(origin):
        return "familie"
    if STRUCK.search(origin) or GUESS.search(origin) or "nicht beglaubigt" in origin.lower():
        return "hinweis"
    origin = ";".join(part for part in origin.split(";") if not INDEX.search(part))
    if RECORD.search(origin):
        return "beleg"
    return "amtlich" if CERTIFIED.search(origin) else "hinweis"


def read_register(book, t, usable):
    """Funde in Registern und Abschriften aus register.csv, deren Bild noch fehlt.

    Gibt die vom Nutzer bejahten Suchen, die Liste „Bilder nachholen“ und unpassende Zeilen zurück.
    Ist das Original inzwischen gelesen, fällt die Zeile von selbst weg.
    """
    seen = {p["id"]: p["seen"] for p in t["proof"]}
    kinds = {k["search"]: k["kind"] for k in t["index_kind"]}
    searches, persons = {s["id"]: s for s in t["search"]}, {q["id"]: q["person"] for q in t["question"]}
    agreed, pending, wrong = set(), [], []
    for e in table(book / "register.csv"):
        number = e.get("suche", "")
        s = searches.get(int(number)) if number.isdigit() else None
        if not s:
            wrong.append(f"Suche {number or '?'} gibt es nicht")
        elif seen.get(s["id"]) == "original":
            continue
        elif not usable(s) or seen.get(s["id"]) != "index" or kinds.get(s["id"]) not in INDEX_KINDS:
            wrong.append(f"Suche {number} ist kein Fund in einem Register oder einer Abschrift")
        else:
            if e.get("bejaht"):
                agreed.add(s["id"])
            if "vertraulich" not in " ".join(e.values()).lower():
                pending.append(dict(person=persons[s["question"]], what=e.get("was", ""), image=e.get("bild", ""),
                                    where=e.get("wo", ""), link=s["link"], agreed=bool(e.get("bejaht"))))
    return agreed, pending, wrong


def norm(text):
    return " ".join(unicodedata.normalize("NFC", text or "").casefold().split())


# Dateiname: datum_art_nachname-vornamen[_seite], alles ab hier zählt nur noch als Seite
PAGE = re.compile(r"\d+(-|$)|seite-|abschrift$|vergleich$")
# Vom Titel der ersten Seite bleibt der Titel des Dokuments
TAIL = re.compile(r",\s*(Seite \d|S\. \d|Foto \d|Blatt \d|Vorderseite|Umschlag|Titelseite|ganze Tafel).*$")
KINDS = [("Ahnentafeln und Ahnenpässe", r"ahnen|stammbuch"),
         ("Ämter und Ehrungen", r"medaille|orden|ehrenzeichen|ernennung|bestallung|glueckwunsch"),
         ("Briefe und Papiere", r"brief|auskunft|umschlag"),
         ("Geburt, Heirat und Tod", r"geburt|tauf|heirat|trau|verlobung|sterbe|tod"),
         ("Bilder", r"studie|entwurf|wandbild|zeichnung|gemaelde|portraet|foto")]


def read_documents(people):
    """Liest VERZEICHNIS.md, fasst die Seiten je Dokument zusammen und ordnet sie über den vollen Namen Personen zu.

    Gibt auch die vertraulichen Dokumente zurück, sie kommen nie in die Ansicht.
    """
    index, groups = DOCS / "VERZEICHNIS.md", {}
    if not index.is_file():
        return [], []
    # Ganzer Name, damit "Max Muster" nicht auch "Max Muster junior" trifft
    full = [(p["id"], re.compile(rf"(?<!\w){re.escape(norm(p['name']))}(?!\w)(?! (?:junior|jun\.|jr|senior|sen\.))")) for p in people]
    for line in index.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if len(cells) != 5 or cells[0] == "Datum" or set(cells[0]) <= set("-: "):
            continue
        date, title, names, facts, file = cells
        path = (DOCS / file.strip("` ")).resolve()
        inside = path.is_relative_to(DOCS.resolve()) and path.is_file()
        pretty = DOCS.resolve() / "zugeschnitten" / path.relative_to(DOCS.resolve()) if inside else None
        pretty = pretty if pretty and pretty.is_file() else None
        # Dasselbe Foto in voller Größe, falls die Datei im Familienordner nur verkleinert ist
        sharp = DOCS.resolve() / "volle-groesse" / path.relative_to(DOCS.resolve()) if inside else path
        photo = sharp if sharp.is_file() else path
        image = path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".gif"}
        parts = path.stem.split("_")
        cut = next((i for i, p in enumerate(parts) if i > 1 and PAGE.match(p)), len(parts))
        number = re.search(r"\d+", "_".join(parts[cut:]))
        found = [(*m.span(), i) for i, rx in full for m in rx.finditer(norm(names))]
        # „Anna Muster“ steckt in „Maria Anna Muster“: nur der längere Name zählt
        found = [(a, i) for a, b, i in found if not any(x <= a and b <= y and y - x > b - a for x, y, _ in found)]
        doc = groups.setdefault(f"{path.parent.name}.{'_'.join(parts[:cut])}", dict(date=date, art=parts[1] if len(parts) > 1 else "", pages=[]))
        doc["pages"].append(dict(
            file=file.strip("` "), order=(not image, int(number[0]) if number else 0), secret="vertraulich" in f"{title} {facts}".casefold(),
            title=title, facts=re.sub(r"\s*Ins Forschungsbuch übernommen \([\d.]+\)\.?", "", facts).strip(),
            persons=list(dict.fromkeys(i for _, i in sorted(found))), image=image,
            href=quote(photo.relative_to(ROOT).as_posix()) if inside else None,
            # Zugeschnittene Fassung, falls vorhanden (werkzeuge/mac/zuschneiden.sh)
            pretty=quote(pretty.relative_to(ROOT).as_posix()) if pretty else None,
            text=path.read_text(encoding="utf-8") if inside and path.suffix.lower() in {".md", ".txt"} else None,
            source=(pretty or photo) if inside and image else None))
    docs = []
    for key, doc in groups.items():
        pages = sorted(doc["pages"], key=lambda p: p.pop("order"))
        title = TAIL.sub("", pages[0]["title"])
        for p in pages:
            full, tail = p["title"], TAIL.search(p["title"])
            if full == title:
                p["label"] = "erstes Foto"
            elif full.split()[0].rstrip(",") != title.split()[0].rstrip(","):
                p["label"] = full
            elif tail:
                p["label"] = tail[0].lstrip(", ")
            else:                                                       # „Ahnentafel, linke Hälfte“ gehört zu „Ahnentafel von …“
                p["label"] = full[len(title) + 2:] if full.startswith(title + ", ") else full.partition(", ")[2] or full
        docs.append(dict(key=key, date=doc["date"], title=title, pages=pages, secret=any([p.pop("secret") for p in pages]),
                         kind=next((k for k, rx in KINDS if re.search(rx, doc["art"])), "Briefe und Papiere"),
                         persons=list(dict.fromkeys(i for p in pages for i in p["persons"]))))
    return [d for d in docs if not d["secret"]], [d for d in docs if d["secret"]]


def without_secrets(person, secrets):
    """Notiz ohne die Sätze, die auf ein vertrauliches Dokument dieser Person zurückgehen."""
    note = person["note"]
    for d in secrets:
        if note and person["id"] in d["persons"]:
            year, word = d["date"][:4], d["title"].split()[0]
            note = " ".join(s for s in re.split(r"(?<=\.)\s+(?=[A-ZÄÖÜ„])", note)
                            if year not in s and (word not in s or re.search(r"\d{4}", s)))
    return note


def add_previews(docs):
    """Kleine Vorschaubilder in ansicht/vorschau/ (mit sips, auf jedem Mac vorhanden). Ohne sips zeigt die Seite das große Bild."""
    base, sips, wanted = DOCS.resolve(), shutil.which("sips"), set()

    def make(page):
        source = page.pop("source")
        if not source or not sips:
            return
        target = (PREVIEWS / source.relative_to(base)).with_suffix(".jpg")
        wanted.add(target)
        if not target.is_file() or target.stat().st_mtime < source.stat().st_mtime:
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp = target.with_name(f".{os.getpid()}-{target.name}")     # eigener Name, falls zwei Läufe gleichzeitig arbeiten
            run = subprocess.run([sips, "-Z", "720", "-s", "format", "jpeg", "-s", "formatOptions", "72", str(source), "--out", str(tmp)],
                                 capture_output=True)
            if run.returncode or not tmp.is_file():
                tmp.unlink(missing_ok=True)
                return
            os.chmod(tmp, 0o600)
            os.replace(tmp, target)
        page["thumb"] = quote(target.relative_to(ROOT).as_posix())

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(make, [p for d in docs for p in d["pages"]]))
    for old in PREVIEWS.rglob("[!.]*.jpg") if wanted else ():             # selbst erzeugte Bilder, die niemand mehr braucht
        if old not in wanted:
            old.unlink(missing_ok=True)


def load(path):
    # Read-only und in einer Transaktion: ein gleichzeitig schreibender Helfer stört nicht
    db = sqlite3.connect(f"file:{quote(str(path))}?mode=ro", uri=True, timeout=30)
    db.row_factory = sqlite3.Row
    db.execute("BEGIN")
    try:
        t = {n: rows(db, n) for n in ("person", "relation", "question", "source", "search", "proof", "reader",
                                      "relproof", "hypothesis", "evidence", "index_kind")}
    finally:
        db.close()

    people = [p for p in t["person"] if not p["refuted"]]
    ids = {p["id"] for p in people}
    sources = {s["id"]: s["name"] for s in t["source"]}
    originals = {p["id"] for p in t["proof"] if p["seen"] == "original"}
    by_agent = {r["search"] for r in t["reader"] if r["by"] == "agent"}

    def is_family_record(s):
        """Amtliches Papier daheim, etwa Urkunde oder Stammbuch. Der Skill merkt sich dort nicht, dass es das Original ist."""
        return sources.get(s["source"]) == FAMILY and bool(s["image"]) and origin_level(s["pages"]) == "beleg"

    def is_usable(s):
        return s["result"] == "found" and not s["refuted"] and s["id"] not in by_agent and "[?]" not in (s["note"] or "")

    def is_proof(s):
        """Nur selbst gelesene Originale gelten als Beleg."""
        return is_usable(s) and (s["id"] in originals or is_family_record(s))

    proven = {s["id"] for s in t["search"] if is_proof(s)}
    agreed, pending, odd = read_register(path.parent, t, is_usable)
    questions = []
    for q in t["question"]:
        if q["person"] not in ids:
            continue
        questions.append(dict(
            id=q["id"], person=q["person"], text=q["text"], open=q["status"] == "open", answer=q["answer"],
            searches=[dict(id=s["id"], source=sources.get(s["source"]), result=s["result"], years=s["years"], pages=s["pages"],
                           note=s["note"], link=s["link"], at=s["at"][:10], proof=s["id"] in proven)
                      for s in t["search"] if s["question"] == q["id"] and not s["refuted"]],
            hypotheses=[dict(text=h["text"], status=h["status"],
                             evidence=[dict(side=e["side"], text=e["text"]) for e in t["evidence"] if e["hypothesis"] == h["id"]])
                        for h in t["hypothesis"] if h["question"] == q["id"]]))
    with_proof = {q["person"] for q in questions if any(s["proof"] for s in q["searches"])}
    rel_proof = {r["relation"] for r in t["relproof"] if r["search"] in proven}

    with_register = {q["person"] for q in t["question"] for s in t["search"] if s["question"] == q["id"] and s["id"] in agreed}
    rel_register = {r["relation"] for r in t["relproof"] if r["search"] in agreed}

    def lift(level, found):
        """Ein bejahter Registerfund hebt nur an, was bisher unsicher oder laut Familie ist."""
        return "register" if found and level in ("familie", "hinweis") else level

    struck = {r["a"] for r in t["relation"] if r["kind"] == "parent" and not r["refuted"] and STRUCK.search(r["origin"] or "")}

    documents, secrets = read_documents(people)
    numbers = {s["id"]: dict(text=" · ".join(filter(None, [sources.get(s["source"]), s["pages"]])), link=s["link"]) for s in t["search"] if not s["refuted"]}
    out = []
    for p in people:
        level = lift(origin_level(p["origin"]), p["id"] in with_register)
        if p["id"] in with_proof:
            level = "beleg"
        if p["id"] in struck or any(UNSURE.search(p[f] or "") for f in ("name", "birth", "birth_place", "death", "death_place")):
            level = "hinweis"
        out.append(dict({k: p[k] for k in ("id", "name", "sex", "birth", "death", "note", "origin")},
                        surname=p.get("surname"), birthPlace=p["birth_place"], deathPlace=p["death_place"],
                        dead=p["deceased"] > 0 or bool(p["death"]), level=level) | dict(note=without_secrets(p, secrets)))
    relations = [dict(kind=r["kind"], a=r["a"], b=r["b"], married=r.get("married"), marriedPlace=r.get("married_place"),
                      origin=r["origin"], level="beleg" if r["id"] in rel_proof else lift(origin_level(r["origin"]), r["id"] in rel_register and not STRUCK.search(r["origin"] or "")))
                 for r in t["relation"] if not r["refuted"] and r["a"] in ids and r["b"] in ids]
    for r in relations:                                                 # nur vermutet: die Ansicht strichelt alles, was daran hängt
        if r["level"] == "hinweis" and GUESS.search(r["origin"] or ""):
            r["guess"] = True
    return dict(people=out, relations=relations, questions=questions, documents=documents,
                pending=[e for e in pending if e["person"] in ids], registerOdd=odd), secrets, numbers


def table(path):
    if not path.is_file():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


def read_parents(book, data):
    """Art der Elternschaft aus eltern.csv an die Beziehungen hängen. Gibt Zeilen zurück, die zu keiner Beziehung passen."""
    known, wrong = {(r["b"], r["a"]): r for r in data["relations"] if r["kind"] == "parent"}, []
    for e in table(book / "eltern.csv"):
        child, parent, kind = e.get("kind", ""), e.get("elternteil", ""), e.get("art", "").lower()
        r = known.get((int(child), int(parent))) if child.isdigit() and parent.isdigit() else None
        if not r or kind not in PARENT_KINDS:
            wrong.append(f"Kind {child or '?'}, Elternteil {parent or '?'}, Art {kind or '?'}")
            continue
        text = e.get("text", "")
        r.update(role=kind, roleText=None if "vertraulich" in text.lower() else text)
    return wrong


def read_known(book, data):
    """Wissen aus erster Hand aus bekannt.csv: Wer hat die Person selbst gekannt? Hebt alles an, was kein Dokument hat.

    Zählt erst, wenn der Nutzer Ja gesagt hat. Vom Amt Gestrichenes und Unklares (?, vermutlich) bleibt unsicher.
    Gibt unpassende Zeilen und die Zahl der noch nicht bejahten zurück.
    """
    persons, pairs, wrong, waiting = {p["id"]: p for p in data["people"]}, {}, [], 0
    for r in data["relations"]:
        pairs[r["a"], r["b"]] = pairs[r["b"], r["a"]] = r
    struck = {r["a"] for r in data["relations"] if r["kind"] == "parent" and STRUCK.search(r["origin"] or "")}
    for e in table(book / "bekannt.csv"):
        one, two, by = e.get("person", ""), e.get("zu", ""), e.get("von", "")
        entry = persons.get(int(one)) if one.isdigit() else None
        if entry and two:
            entry = pairs.get((int(one), int(two))) if two.isdigit() else None
        if not entry or not by or (by.isdigit() and int(by) not in persons):
            wrong.append(f"Person {one or '?'}{f' zu {two}' if two else ''}, von {by or '?'}")
        elif not e.get("bejaht"):
            waiting += 1
        elif entry["level"] == "beleg" or (STRUCK.search(entry["origin"] or "") if two else
                                           entry["id"] in struck or any(UNSURE.search(entry[f] or "") for f in ("name", "birth", "birthPlace", "death", "deathPlace"))):
            continue
        else:
            entry.update(level="bekannt", by=persons[int(by)]["name"] if by.isdigit() else by)
    return wrong, waiting


def wants_pages(root):
    """Schalter in AGENTS.local.md: „Personenseiten: ja“. Ohne diese Zeile gibt es keine Personenseiten."""
    rules = root / "AGENTS.local.md"
    return rules.is_file() and bool(re.search(r"^[-*\s]*Personenseiten:\s*ja\b", rules.read_text(encoding="utf-8"), re.I | re.M))


# Verweise im Text hängen an Nummern, nie an Namen oder Dateien: [Text](person:12), [Text](ort:O003), [Text](https://…)
LINK = re.compile(r"\[([^\]\[^][^\]\[]*)\]\(([^()\s]+(?:\([^()\s]*\)[^()\s]*)*)\)")
STORY = 120                                                             # ab so vielen Wörtern kommt ein Text in den Reiter Geschichten
FACE = re.compile(r"portrae?t|selbstportrae?t|passfoto|bildnis", re.I)


def read_lives(book, data, numbers, secrets):
    """Lebensgeschichten aus leben/NUMMER.md für die Personenseite, siehe LEBENSGESCHICHTEN.md.

    Fußnoten [^…] werden zu [[1]], [[2]] …, ihre Ziele stehen in "sources". Gibt Meldungen zu Unpassendem zurück.
    """
    ids, wrong, lives = {p["id"]: p for p in data["people"]}, [], {}
    towns = {o["id"] for o in data.get("places", ())}
    files = {}                                                          # Dateipfad → Dokument und Seite
    for d in data["documents"]:
        for n, p in enumerate(d["pages"]):
            files[p["file"]] = dict(doc=d["key"], page=n)
    hidden = {p["file"] for d in secrets for p in d["pages"]}
    moved = {}                                                          # umgezogene Datei: am eindeutigen Dateinamen wiederfinden
    for f in files:
        moved.setdefault(f.rsplit("/", 1)[-1], []).append(f)

    def find(target):
        same = moved.get(target.rsplit("/", 1)[-1], [])
        return files.get(target) or (files[same[0]] if len(same) == 1 else None)

    for path in sorted((book / "leben").glob("*.md")):
        if not path.stem.isdigit() or int(path.stem) not in ids:
            wrong.append(f"{path.name}: keine Person mit dieser Nummer")
            continue
        text, life, order = path.read_text(encoding="utf-8").replace("\r\n", "\n"), dict(blocks=[], sources=[]), []
        if any(f in text or f.rsplit("/", 1)[-1] in text for f in hidden):
            wrong.append(f"{path.name}: nennt ein vertrauliches Dokument, wird nicht gezeigt")
            continue
        head = re.match(r"---\n(.*?)\n---\n", text, re.S)
        for line in head[1].splitlines() if head else ():
            key, _, value = line.partition(":")
            if key.strip() in ("satz", "namen", "person", "stand", "gelesen", "geschichte") and value.strip():
                life[key.strip()] = value.strip()

        # Passt der Name gar nicht, gehört der Text zu jemand anderem: lieber nicht zeigen als bei der falschen Person
        name, real = life.pop("person", ""), ids[int(path.stem)].get("name", "")
        if not set(norm(name).split()) & set(norm(real).split()):
            wrong.append(f"{path.name}: Kopfzeile „person: {name}“ passt nicht zu {real}, wird nicht gezeigt")
            continue

        def link(m):
            """Gültige Verweise bleiben, von kaputten bleibt der reine Text."""
            text, target = m[1], m[2]
            kind, _, number = target.partition(":")
            if (kind == "person" and number.isdigit() and int(number) in ids) or (kind == "ort" and number in towns) or re.match(r"https?://", target):
                return m[0]
            wrong.append(f"{path.name}: Verweis geht ins Leere: {text} ({target})")
            return text

        def image(target, caption):
            crop = re.fullmatch(r"(.+?) ((?:\d+(?:\.\d+)?%\s*){4})", target)    # Ausschnitt: links oben rechts unten, in Prozent
            target, box = (crop[1], [float(x) for x in crop[2].replace("%", " ").split()]) if crop else (target, None)
            if box and not (0 <= box[0] < box[2] <= 100 and 0 <= box[1] < box[3] <= 100):
                wrong.append(f"{path.name}: Ausschnitt unklar: {crop[2]}")
                box = None
            if find(target):
                return dict(find(target), caption=caption, box=box)
            wrong.append(f"{path.name}: Bild fehlt im Verzeichnis: {target}")

        def note(m):
            target = m[1].strip()
            if target not in order:
                search = re.fullmatch(r"Suche (\d+)", target)
                if find(target):
                    source = find(target)
                elif search and int(search[1]) in numbers:
                    source = numbers[int(search[1])]
                else:
                    if search or re.search(r"\.(jpe?g|png|webp|gif|md|txt)$", target, re.I):
                        wrong.append(f"{path.name}: Quelle nicht gefunden: {target}")
                    source = dict(text=target)
                order.append(target)
                life["sources"].append(source)
            return f"[[{order.index(target) + 1}]]"

        for block in re.split(r"\n\s*\n", text[head.end():] if head else text):
            block = " ".join(block.split())
            picture = re.fullmatch(r"!\[(.*?)\]\((.+?)\)", block)
            if picture:
                found = image(picture[2], picture[1])
                if found and "image" not in life:
                    life["image"] = found                               # das erste Bild steht oben im Kasten
                elif found:
                    life["blocks"].append(dict(image=found))
            elif block.startswith("#"):
                life["blocks"].append(dict(title=block.lstrip("# ")))
            elif block:
                life["blocks"].append(dict(text=LINK.sub(link, re.sub(r"\[\^(.+?)\]", note, block))))
        # Reiter Geschichten: nur wer genug eigenen Text hat. „geschichte: ja“ oder „nein“ in der Kopfzeile geht vor
        life["words"] = sum(len(re.sub(r"\[\[\d+\]\]", "", LINK.sub(r"\1", b.get("text", ""))).split()) for b in life["blocks"])
        wish = life.pop("geschichte", "").lower()
        life["story"] = life["words"] > 0 and wish != "nein" and (wish == "ja" or life["words"] >= STORY)
        lives[path.stem] = life
    # Ohne eigenen Text: ein Bildnis, auf dem nur diese Person steht
    for d in data["documents"]:
        for n, p in enumerate(d["pages"]):
            if p["image"] and p["href"] and len(p["persons"]) == 1 and FACE.search(p["file"].rsplit("/", 1)[-1]):
                life = lives.setdefault(str(p["persons"][0]), dict(blocks=[], sources=[]))
                life.setdefault("image", dict(doc=d["key"], page=n, caption=p["title"]))
    data["lives"] = lives
    return wrong


def read_places(book, data):
    """Orte und Ereignisse: Geburt, Tod und Heirat aus dem Forschungsbuch, der Rest aus ereignisse.csv.

    Ereignisse ohne Ort (place ist None) stehen nur bei der Person, nicht auf der Karte.
    """
    places, spelled, unknown, events = [], {}, set(), []
    for o in table(book / "orte.csv"):
        places.append(dict(id=o["id"], name=o["name"], now=o["heute"], area=o["region"], land=o["land"],
                           lat=float(o["lat"]) if o["lat"] and o["lon"] else None, lon=float(o["lon"]) if o["lat"] and o["lon"] else None,
                           rough=o["genauigkeit"] != "ort"))
        for s in [o["name"], *o["schreibweisen"].split("|")]:
            if s.strip():
                spelled.setdefault(norm(s), o["id"])

    def enter(persons, kind, date, spelling, stand):
        if spelling and norm(spelling) in spelled:
            events.append(dict(persons=persons, kind=kind, date=date, place=spelled[norm(spelling)], stand=stand))
        elif spelling:
            unknown.add(spelling)

    for p in data["people"]:
        enter([p["id"]], "Geburt", p["birth"], p["birthPlace"], p["level"])
        enter([p["id"]], "Tod", p["death"], p["deathPlace"], p["level"])
    for r in data["relations"]:
        if r["kind"] == "spouse":
            enter([r["a"], r["b"]], "Heirat", r["married"], r["marriedPlace"], r["level"])
    ids, known = {p["id"] for p in data["people"]}, {o["id"] for o in places}
    for e in table(book / "ereignisse.csv"):
        persons = [int(i) for i in e["personen"].split("|") if i.strip().isdigit() and int(i) in ids]
        if not persons or "vertraulich" in " ".join(e.values()).lower():
            continue
        if e["ort"] and e["ort"] not in known:
            unknown.add(e["ort"])
            continue
        events.append(dict(persons=persons, kind=e["art"], date="–".join(filter(None, [e["von"], e["bis"]])), place=e["ort"] or None, text=e["text"], stand=e["stand"]))
    used = {e["place"] for e in events}
    places = [o for o in places if o["id"] in used]
    return places, events, sorted(unknown)


def assume_places(data):
    """Wer gar keinen Ort hat, bekommt für die Karte den Ort eines Kindes, sonst des Partners. Nur in der Ansicht, nie im Forschungsbuch.

    Vermutet wird nur aus eingetragenen Orten, nie aus einer anderen Vermutung. Steht ein Ort da, dessen Lage unklar ist, bleibt es dabei.
    """
    pinned, known, near = {o["id"] for o in data["places"] if o["lat"] is not None}, {}, {}
    for e in data["events"]:
        for i in e["persons"] if e["place"] else ():
            known.setdefault(i, []).append(e)
    for r in data["relations"]:
        if r.get("guess"):                                              # über eine bloße Vermutung wandert kein Ort
            continue
        if r["kind"] == "spouse":
            near.setdefault(r["a"], []).append((r["b"], "partner"))
            near.setdefault(r["b"], []).append((r["a"], "partner"))
        elif r.get("role") not in ("adoptiv", "stief", "pflege"):
            near.setdefault(r["a"], []).append((r["b"], "kind"))

    def rank(choice):
        who, link, e = choice
        early, year = e["kind"] in ("Geburt", "Taufe"), re.search(r"\d{4}", e["date"] or "")
        return (0 if link == "kind" and early else 1 if link == "partner" and not early else 2 if link == "partner" else 3,
                int(year[0]) if year else 9999, who, e["kind"], e["place"])

    found = []
    for p in data["people"]:
        choices = [(who, link, e) for who, link in near.get(p["id"], []) for e in known.get(who, []) if e["place"] in pinned]
        if p["id"] not in known and choices:
            who, link, e = min(choices, key=rank)
            found.append(dict(persons=[p["id"]], kind=e["kind"], date=e["date"], place=e["place"], stand="hinweis", assumed=link, by=who))
    return found


def has_people(book):
    """Steht im eigenen Forschungsbuch schon jemand?"""
    if not book.is_file():
        return False
    db = sqlite3.connect(f"{book.resolve().as_uri()}?mode=ro", uri=True)
    try:
        return db.execute("select count(*) from person").fetchone()[0] > 0
    finally:
        db.close()


def show(page):
    """Seite im Standardprogramm öffnen."""
    if sys.platform == "darwin":
        subprocess.run(["open", str(page)], check=True)
    elif os.name == "nt":
        os.startfile(page)
    else:
        webbrowser.open(page.resolve().as_uri())


def main():
    for stream in (sys.stdout, sys.stderr):                         # Windows kann sonst Zeichen wie → nicht ausgeben
        stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Lokale Stammbaum-Ansicht erzeugen")
    ap.add_argument("--beispiel", action="store_true", help="erfundene Beispielfamilie zeigen (beispiel.html)")
    ap.add_argument("--start", type=int, help="ID der Ausgangsperson (sonst die erste im Forschungsbuch)")
    ap.add_argument("--oeffnen", action="store_true", help="danach im Browser öffnen, ohne eigene Personen die Beispielfamilie")
    a = ap.parse_args()
    if a.oeffnen and not a.beispiel and not has_people(ROOT / "forschungsbuch" / "research.db"):
        print("Noch keine eigenen Personen eingetragen, hier ist die Beispielfamilie.")
        a.beispiel, a.start = True, None
    global DOCS, PREVIEWS
    home = ROOT / "beispiel" if a.beispiel else ROOT
    a.buch, a.ausgabe = home / "forschungsbuch" / "research.db", ROOT / ("beispiel.html" if a.beispiel else "stammbaum.html")
    DOCS = home / "unterlagen"
    if a.beispiel:
        PREVIEWS = ROOT / "ansicht" / "vorschau-beispiel"
    if not a.buch.is_file():
        ap.error(f"Forschungsbuch nicht gefunden: {a.buch}\nNoch keines angelegt? Siehe README.md, oder mit --beispiel die Beispielfamilie ansehen.")
    data, secrets, numbers = load(a.buch)
    add_previews(data["documents"])
    odd_known, waiting = read_known(a.buch.parent, data)                # vor den Orten: Geburt und Tod übernehmen den Stand
    data["places"], data["events"], unknown = read_places(a.buch.parent, data)
    data["wiki"], data["lives"] = a.beispiel or wants_pages(ROOT), {}
    odd_lives = read_lives(a.buch.parent, data, numbers, secrets) if data["wiki"] else []
    for p in (p for d in data["documents"] for p in d["pages"]):
        del p["file"]
    odd, odd_register = read_parents(a.buch.parent, data), data.pop("registerOdd")
    assumed = assume_places(data)
    data["events"] += assumed
    ids = [p["id"] for p in data["people"]]
    if a.start is not None and a.start not in ids:
        ap.error(f"Person {a.start} gibt es nicht.")
    data["start"] = a.start if a.start is not None else min(ids, default=None)
    links = ROOT / "eigenes" / "links.json"
    data["links"] = json.loads(links.read_text(encoding="utf-8")) if links.is_file() and not a.beispiel else []
    data["built"] = dt.datetime.now().strftime("%d.%m.%Y, %H:%M")
    # "<" maskieren, damit kein Text aus der Datenbank das Script-Element beenden kann
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    page = (Path(__file__).parent / "vorlage.html").read_text(encoding="utf-8").replace("/*DATEN*/null", payload, 1)
    ground = Path(__file__).parent / "karte" / "grundkarte.json"
    if ground.is_file():
        page = page.replace("/*KARTE*/null", ground.read_text(encoding="utf-8").replace("<", "\\u003c"), 1)
    tmp = a.ausgabe.with_name(a.ausgabe.name + ".tmp")
    tmp.write_text(page, encoding="utf-8")
    os.chmod(tmp, 0o600)
    os.replace(tmp, a.ausgabe)
    print(f"{len(ids)} Personen, {len(data['relations'])} Beziehungen, {len(data['documents'])} Dokumente mit {sum(len(d['pages']) for d in data['documents'])} Seiten → {a.ausgabe}")
    print(f"Karte: {sum(o['lat'] is not None for o in data['places'])} Orte mit Punkt, ohne Koordinaten: {', '.join(o['name'] for o in data['places'] if o['lat'] is None) or 'keine'}")
    if assumed:
        print(f"Vermuteter Ort nach Kind oder Partner, blass auf der Karte: {len(assumed)} Personen")
    if unknown:
        print(f"Achtung, nicht in orte.csv: {', '.join(unknown)}")
    if odd:
        print(f"Achtung, eltern.csv passt nicht zum Forschungsbuch: {'; '.join(odd)}")
    if odd_register:
        print(f"Achtung, register.csv passt nicht zum Forschungsbuch: {'; '.join(odd_register)}")
    if odd_known:
        print(f"Achtung, bekannt.csv passt nicht zum Forschungsbuch: {'; '.join(odd_known)}")
    if waiting:
        print(f"Persönlich bekannt, wartet noch auf das Ja des Nutzers: {waiting}")
    if odd_lives:
        print(f"Achtung, Lebensgeschichten: {'; '.join(odd_lives)}")
    if secrets:
        print(f"Vertraulich, nicht in der Ansicht: {len(secrets)}")
    for p in (p for d in data["documents"] for p in d["pages"]):
        if not p["href"]:
            print(f"Achtung, Datei fehlt: {p['title']}")
        if not p["persons"]:
            print(f"Achtung, keiner Person zugeordnet: {p['title']}")

    extra = ROOT / "eigenes" / "nach_dem_bauen.py"
    if extra.is_file() and not a.beispiel:
        code = subprocess.run([sys.executable, str(extra)]).returncode
        if code:
            sys.exit(code)
    if a.oeffnen:
        show(a.ausgabe)


if __name__ == "__main__":
    main()
