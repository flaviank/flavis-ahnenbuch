# Flavis Ahnenbuch

Flavis Ahnenbuch hilft dir, mit deinem KI-Programm deine Vorfahren zu finden und die Ergebnisse schön anzusehen.

![Fächer mit der erfundenen Beispielfamilie](bilder/kreis.png)

- **Forschen:** Dein Agent sucht in Quellen, liest alte Dokumente und hält fest, was belegt ist und was nur vermutet. Grundlage ist der Skill [ancestor-helper](https://github.com/LifeGood-acc/ancestor-helper).
- **Speichern:** Personen, Quellen und offene Fragen liegen in einer SQLite-Datenbank auf deinem Computer.
- **Ansehen:** Ein Python-Skript macht daraus eine einzige HTML-Datei mit Fächer, Stammbaum, Karte, Dokumenten und Jahresregler. Sie läuft offline im Browser, ohne Server und ohne Konto.

Ausgelegt auf Deutschland, Österreich und die Schweiz, mit Ablage, Suchlisten und einer wachsenden [Quellensammlung nach Regionen](QUELLEN.md). Je kräftiger die Farbe im Fächer, desto besser ist eine Person belegt.

![Karte mit der erfundenen Beispielfamilie](bilder/karte.png)

## Kurz ansehen
Auf dem Mac `Stammbaum öffnen.command` doppelklicken, unter Windows `Stammbaum oeffnen.bat`. Oder im Terminal: `python3 ansicht/bauen.py --oeffnen`. Solange du noch niemanden eingetragen hast, siehst du eine erfundene Beispielfamilie, danach deine eigene.

Blockiert der Mac den Doppelklick, nimm den Weg über das Terminal.

## Loslegen
Du brauchst Python ab 3.9 und ein KI-Programm, das auf deinem Computer Dateien lesen und Befehle ausführen kann, etwa Claude Code, Codex oder Gemini CLI. Alle Regeln stehen in [AGENTS.md](AGENTS.md). Benutzt wurde es bisher nur mit Claude Code.

1. Dieses Projekt klonen (`git clone https://github.com/flaviank/flavis-ahnenbuch`) oder als ZIP laden und den Ordner im KI-Programm öffnen.
2. Schreiben: „Lies AGENTS.md und richte alles ein.“
3. Neuen Chat im selben Ordner öffnen und schreiben: „Hilf mir, meine Vorfahren zu finden.“

Dann führt es dich durch den Anfang. Am meisten hilft, was du schon hast: Namen der Großeltern, Fotos von Ahnenpass, Stammbuch und Urkunden, eine GEDCOM-Datei. Fehlen Unterlagen, kannst du mit Sprachnotizen von Eltern, Großeltern oder anderen Verwandten anfangen. Eine Vorlage zum Einsprechen und Tipps zum Fotografieren stehen in [Erste Schritte](ERSTE-SCHRITTE.md).

## Im Alltag
- **Dokument gefunden?** In den Chat geben oder den Dateipfad nennen. Der Agent legt es ab, liest es und trägt es ein.
- **Etwas geladen?** „Downloads sind da.“ Der Agent führt eine Liste, was du laden könntest.
- **Weitermachen?** „Mach beim Stammbaum weiter.“ Der Stand steht in `STAND.md`.
- **Guthaben sparen?** Auf Wunsch gibt der Agent große Fleißarbeit an ein günstigeres Modell weiter. Er fragt dich, wenn es sich zum ersten Mal lohnt.
- **Anderes KI-Programm?** Du kannst jederzeit wechseln, siehe [Das KI-Programm wechseln](AGENT-WECHSELN.md).
- **Website öffnen:** `Stammbaum öffnen.command`, unter Windows `Stammbaum oeffnen.bat`.

## Deine Daten
- `forschungsbuch/`, `unterlagen/`, `eigenes/`, `STAND.md`, `AGENTS.local.md` und `stammbaum.html` sind privat und von Git ausgeschlossen. Lade sie nirgends hoch, sie enthalten Daten lebender Personen.
- **Sichere den ganzen Ordner regelmäßig selbst.** Weil die Daten nicht in Git liegen, sind sie dort auch nicht gesichert. Eine Kopie auf einer externen Festplatte oder in deinem Cloudspeicher reicht.
- Was dein KI-Programm liest, verarbeitet dessen Anbieter. Gib keine Ausweise oder Bankunterlagen hinein.

## Was wo läuft
| | Mac | Windows, Linux |
|---|---|---|
| Website | ja | Erzeugen wird automatisch geprüft, sonst wenig getestet |
| Forschung mit dem Agent | ja | sollte gehen, nicht getestet |
| Fotos gerade zuschneiden, Registerbände durchsuchen (`werkzeuge/mac/`) | ja (braucht `xcode-select --install`) | nein |

Für Koordinaten auf der Karte lädt `python3 werkzeuge/orte_laden.py` einmalig die Ortslisten.

## Neue Version holen
Was sich geändert hat, steht in der [Änderungsliste](CHANGELOG.md). Schreib „Hol die neue Version.“ Oder selbst: `git pull`. Deine eigenen Daten bleiben dabei unberührt. Eigene Wünsche gehören in `AGENTS.local.md`, eigene Zusätze in `eigenes/`, dann gibt es keine Konflikte. Möchtest du etwas an der Website anders haben, sag es einfach: Dein KI-Programm zeigt dir, wie es nur für dich geht oder für alle.

## Mitmachen
Hast du einen Fehler gefunden, etwas verbessert oder eine Idee? Oder kennst du gute Quellen für deine Gegend? Vorschläge sind sehr willkommen, als Issue oder Pull Request. Dein KI-Programm kann dir dabei helfen, sag einfach: „Schlag das auf GitHub vor.“ Bitte **keine echten Familiendaten oder Screenshots davon**, nimm die Beispielfamilie.

## Dank und Lizenzen
- Forschungsmethode und Forschungsbuch: [ancestor-helper](https://github.com/LifeGood-acc/ancestor-helper) (MIT), wird getrennt installiert.
- Karte: © [OpenStreetMap-Mitwirkende](https://www.openstreetmap.org/copyright) und [Natural Earth](https://www.naturalearthdata.com) (gemeinfrei). Die Kartendaten in `ansicht/karte/grundkarte.json` stehen daher unter der [ODbL](https://opendatacommons.org/licenses/odbl/1-0/), nicht unter MIT. Orte: [GeoNames](https://www.geonames.org) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
- Dieses Projekt: MIT, siehe [LICENSE](LICENSE).
