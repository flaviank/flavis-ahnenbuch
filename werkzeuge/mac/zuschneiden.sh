#!/bin/zsh
# Erzeugt schöne Fassungen (ohne Tisch, gerade) nach unterlagen/zugeschnitten/. Originale bleiben unverändert.
# Aufruf: werkzeuge/mac/zuschneiden.sh [--neu]   (--neu erzeugt auch vorhandene noch einmal)
# Zeilen mit PRÜFEN und jedes neue Ergebnis ansehen. Schlechte in unterlagen/zugeschnitten/ausnahmen.txt eintragen.
set -e
hier=${0:A:h}; projekt=${hier:h:h}; mkdir -p "$hier/bin" "$projekt/unterlagen/zugeschnitten"
[[ "$hier/bin/zuschneiden" -nt "$hier/zuschneiden.swift" ]] || swiftc -O "$hier/zuschneiden.swift" -o "$hier/bin/zuschneiden"
"$hier/bin/zuschneiden" "$projekt/unterlagen" "$projekt/unterlagen/zugeschnitten" "$@"
