#!/usr/bin/env python3
"""Legt die eigenen, privaten Ordner und Listen aus vorlagen/ an. Vorhandenes wird nie überschrieben.

Aufruf: python3 einrichten.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)   # sonst scheitern Umlaute unter Windows
    if sys.version_info < (3, 9):
        sys.exit("Python 3.9 oder neuer ist nötig.")
    for source in sorted((ROOT / "vorlagen").rglob("*")):
        target = ROOT / source.relative_to(ROOT / "vorlagen")
        if source.name == ".DS_Store" or source.is_dir():
            continue
        if target.exists():
            print(f"schon da:  {target.relative_to(ROOT)}")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        print(f"angelegt:  {target.relative_to(ROOT)}")
    if (ROOT / ".git").exists() and shutil.which("git"):
        subprocess.run(["git", "-C", str(ROOT), "config", "core.hooksPath", ".githooks"], check=True)
        print("Datenschutzprüfung vor jedem Commit ist eingeschaltet.")
    if not subprocess.run([sys.executable, str(ROOT / "werkzeuge" / "buch.py"), "--wo"], capture_output=True).returncode:
        print("\nFertig. Öffne diesen Ordner in deinem KI-Programm und schreib: „Hilf mir, meine Vorfahren zu finden.“")
    else:
        print("\nEs fehlt noch der Skill ancestor-helper. Schreib deinem KI-Programm:\n"
              "Installiere den Skill ancestor-helper, wie es in AGENTS.md unter „Einrichten“ steht.")


if __name__ == "__main__":
    main()
