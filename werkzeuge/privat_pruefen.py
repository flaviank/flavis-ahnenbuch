#!/usr/bin/env python3
"""Hält private Daten aus Git heraus. Läuft vor jedem Commit von selbst (.githooks, eingeschaltet von einrichten.py).

Aufruf: python3 werkzeuge/privat_pruefen.py              prüft, was für den Commit vorgemerkt ist
        python3 werkzeuge/privat_pruefen.py --nachricht DATEI    prüft die Commit-Nachricht
        python3 werkzeuge/privat_pruefen.py --text DATEI         prüft einen Text, etwa einen Vorschlag für GitHub
Verglichen wird mit den Namen im eigenen Forschungsbuch. Liegt es woanders: git config stammbaum.buch PFAD/forschungsbuch
Harmlose Wörter, die zufällig auch Familiennamen sind: je Zeile eins in eigenes/pruefung-erlaubt.txt neben dem Forschungsbuch.
Kein Treffer ist keine Garantie: Bilder und Umschreibungen erkennt das Programm nicht.
"""
import re
import sqlite3
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
PRIVATE = re.compile(r"(forschungsbuch|unterlagen|eigenes)/|(STAND|AGENTS\.local)\.md$|stammbaum\.html$|.*\.ged$", re.I)
TRACES = re.compile(r"/Users/(?!\.\.\.)[\w.-]+|/home/[\w.-]+|C:\\Users\\[\w.-]+|(?<![\w.])[\w.+-]+@(?!users\.noreply|example)[\w-]+\.(?:com|net|org|at|de|ch|li|la|eu|io)\b")
SKIP = {"ansicht/karte/grundkarte.json", "werkzeuge/privat_pruefen.py"}


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True).stdout


def names():
    """Familiennamen ab 4 Buchstaben und ganze Namen aus dem eigenen Forschungsbuch, das nur gelesen wird."""
    book = (ROOT / (git("config", "--get", "stammbaum.buch").decode().strip() or "forschungsbuch")).resolve()
    if not (book / "research.db").is_file():
        return None
    allowed = book.parent / "eigenes" / "pruefung-erlaubt.txt"
    fine = set(allowed.read_text(encoding="utf-8").split("\n")) if allowed.is_file() else set()
    db = sqlite3.connect(f"file:{quote(str(book / 'research.db'))}?mode=ro", uri=True)
    found = set()
    for name, surname in db.execute("SELECT name, surname FROM person"):
        words = re.findall(r"[^\W\d_][\w-]+", re.sub(r"\(.*?\)", "", name or ""))
        found |= {w for w in re.findall(r"[^\W\d_]{4,}", surname or "")}
        if len(words) > 1:
            found.add(" ".join(words))
    db.close()
    return found - fine


def main():
    for stream in (sys.stdout, sys.stderr):                         # sonst scheitern manche Zeichen unter Windows
        stream.reconfigure(encoding="utf-8")
    known, bad = names(), []
    pattern = re.compile(r"(?<!\w)(" + "|".join(sorted(map(re.escape, known), key=len, reverse=True)) + r")(?!\w)") if known else None

    def look(label, text):
        for number, line in enumerate(text.splitlines(), 1):
            hits = {m[0] for m in TRACES.finditer(line)} | ({m[0] for m in pattern.finditer(line)} if pattern else set())
            if hits:
                bad.append(f"{label}:{number}: {', '.join(sorted(hits))}")

    if sys.argv[1:2] == ["--text"]:
        look("Text", Path(sys.argv[2]).read_text(encoding="utf-8"))
        if not bad:
            print("Keine bekannten Namen, Pfade oder E-Mail-Adressen gefunden." if known else "Keine Pfade oder E-Mail-Adressen gefunden, Namen nicht geprüft (kein Forschungsbuch).")
    elif sys.argv[1:2] == ["--nachricht"]:
        look("Commit-Nachricht", "\n".join(l for l in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines() if not l.startswith(("#", "Co-Authored-By:"))))
    else:
        for file in filter(None, git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").decode().split("\0")):
            if PRIVATE.match(file):
                bad.append(f"{file}: gehört nie in Git")
            elif file not in SKIP:
                look(file, file + "\n" + git("show", f":{file}").decode("utf-8", "ignore"))
        if known is None:
            print("Hinweis: kein eigenes Forschungsbuch gefunden, Familiennamen daher nicht geprüft.")
    if bad:
        print("Gestoppt, vielleicht privat:\n  " + "\n  ".join(bad[:40]) + "\nBereinigen, oder Harmloses in eigenes/pruefung-erlaubt.txt eintragen.")
        sys.exit(1)


if __name__ == "__main__":
    main()
