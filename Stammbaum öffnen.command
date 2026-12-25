#!/bin/zsh
# Doppelklick: Stammbaum neu erzeugen und im Browser öffnen, ohne eigene Daten die Beispielfamilie
cd "$(dirname "$0")" && python3 ansicht/bauen.py --oeffnen
