#!/usr/bin/env python3
"""Ruft helper.py des Skills ancestor-helper für das Forschungsbuch in diesem Ordner auf, egal welches KI-Programm.

Aufruf: python3 werkzeuge/buch.py BEFEHL …    (etwa status, --help)
        python3 werkzeuge/buch.py --wo         zeigt, wo der Skill liegt
Gesucht wird in ANCESTOR_HELPER (Umgebungsvariable, Skill-Ordner) und in den üblichen Skill-Ordnern.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROGRAMS = (".agents", ".claude", ".codex", ".gemini", ".copilot", ".cursor")


def skill():
    own = os.environ.get("ANCESTOR_HELPER")
    places = [Path(own).expanduser()] if own else [b / p / "skills" / "ancestor-helper" for b in (ROOT, Path.home()) for p in PROGRAMS]
    return next((p for p in places if (p / "scripts" / "helper.py").is_file()), None)


def main():
    found = skill()
    if not found:
        sys.exit("Der Skill ancestor-helper fehlt. Installieren: siehe AGENTS.md, Abschnitt „Einrichten“.")
    if sys.argv[1:] == ["--wo"]:
        return print(found)
    sys.exit(subprocess.run([sys.executable, "-I", "-B", str(found / "scripts" / "helper.py"), "--dir", str(ROOT / "forschungsbuch"), *sys.argv[1:]]).returncode)


if __name__ == "__main__":
    main()
