#!/bin/zsh
# Durchsucht einen heruntergeladenen Registerband (Ordner mit JPG) nach Familiennamen.
# Aufruf: werkzeuge/mac/band_durchsuchen.sh ORDNER name1 [name2 …]
# Treffer sind nur Hinweise: jede Seite selbst ansehen. Kein Treffer heißt nicht „nicht vorhanden“.
set -e
[[ $# -ge 2 && -d "$1" ]] || { echo "Aufruf: $0 ORDNER name1 [name2 …]"; exit 1; }
hier=${0:A:h}; ordner=${1:A}; shift
export NAMEN="$*"
mkdir -p "$hier/bin"
for w in texterkennung ausschnitte; do
  [[ "$hier/bin/$w" -nt "$hier/$w.swift" ]] || swiftc -O "$hier/$w.swift" -o "$hier/bin/$w"
done
text="$hier/bin/text_${ordner:t}.txt"
bilder=("$ordner"/*.jpg); anzahl=${#bilder}
if [[ ! -s "$text" || $(wc -l < "$text") -ne $anzahl ]]; then
  tmp=$(mktemp -d); teil=$(( (anzahl + 3) / 4 ))
  for i in 0 1 2 3; do
    stueck=("${(@)bilder[$((i*teil+1)),$(((i+1)*teil))]}")
    (( ${#stueck} )) && "$hier/bin/texterkennung" "${stueck[@]}" > "$tmp/$i.txt" &
  done
  wait; cat "$tmp"/*.txt > "$text"; rm -r "$tmp"
fi
echo "$anzahl Bilder, $(wc -l < "$text" | tr -d ' ') gelesen"
for n in "$@"; do echo "== $n (Ähnlichkeit, Name, Bild, gelesen als)"; python3 -I "$hier/namen_suchen.py" "$text" "${(L)n}" | head -12; done
