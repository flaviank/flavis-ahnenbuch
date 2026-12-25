# Flavis Ahnenbuch

Zweck: Ahnenforschung im deutschsprachigen Raum mit dem Skill `ancestor-helper`, dazu eine lokale Website als Ansicht.

Diese Datei gilt für jeden Agent, egal welches Programm oder Modell. `CLAUDE.md` und `GEMINI.md` verweisen nur hierher.

## Einstieg
1. `AGENTS.local.md` lesen, falls vorhanden: persönliche Regeln des Nutzers, sie gehen vor.
2. Fehlt `STAND.md`: zuerst „Einrichten“ unten.
3. `STAND.md` lesen: was als Nächstes dran ist und was abgesprochen wurde. Nach jeder Runde aktualisieren und kurz halten.
4. Den Skill `ancestor-helper` laden. Kennt dein Programm keine Skills: Ordner mit `python3 werkzeuge/buch.py --wo` finden und dort `SKILL.md` lesen.
5. `python3 werkzeuge/buch.py status`

- `HELPER` im Skill bedeutet hier immer `python3 werkzeuge/buch.py` (Windows: `py -3`).
- Forschungsbuch: `forschungsbuch/`. `research.db` nur über diesen Befehl ändern, nie direkt. Gibt es noch keines, mit `init` anlegen (die CSV-Dateien dort bleiben).
- `beispiel/` enthält eine erfundene Familie. Nie mit den eigenen Daten vermischen.
- Nur ein Agent schreibt gleichzeitig ins Forschungsbuch und in `STAND.md`.

## Einrichten
1. `python3 einrichten.py` legt die privaten Ordner und Listen an und schaltet die Datenschutzprüfung ein.
2. Fehlt der Skill: https://github.com/LifeGood-acc/ancestor-helper in einen temporären Ordner klonen und nach dessen `INSTALL.de.md` installieren, in den Skill-Ordner deines Programms. Kennt es keinen, nach `~/.agents/skills/ancestor-helper`. Liegt der Skill woanders, die Umgebungsvariable `ANCESTOR_HELPER` auf seinen Ordner setzen.
3. Prüfen: `python3 werkzeuge/buch.py --wo`

## Neue Nutzer begleiten
Steht im Forschungsbuch noch fast niemand, führe den Nutzer freundlich durch den Anfang, Schritt für Schritt und ohne ihn mit Fragen oder Aufgaben zu überhäufen. Grundlage ist `ERSTE-SCHRITTE.md`. Was er schon gesagt hat, nicht noch einmal fragen. Will er gleich loslegen, dann los.
1. Sag in zwei, drei Sätzen, wie es abläuft. Dann die Startfragen des Skills und dazu die Frage aus „Sparen mit Unteragents“.
2. Eltern und Großeltern aufnehmen. Bei Lebenden reichen Name und Verwandtschaft.
3. Frag, was daheim liegt (Ahnenpass, Stammbuch, Urkunden, alte Fotos, GEDCOM-Datei), und gib kurze Tipps zum Fotografieren. Kommt ein Bild unscharf oder verkleinert an, sag es und bitte um die Originaldatei.
4. Biete Fragen für Eltern, Großeltern oder andere Verwandte an: aus `unterlagen/FAMILIENFRAGEN.md` höchstens zehn passende, abgestimmt auf die Person und die Lücken im Baum, zum Ausdrucken oder Verschicken. Antworten kommen nach `unterlagen/AUSSAGEN.md`.
5. Zeig früh ein Ergebnis: Ansicht erzeugen, sobald Eltern und Großeltern eingetragen sind.
6. Sag am Ende jeder Runde, was du allein weitersuchst und welche eine Sache der Nutzer als Nächstes beitragen könnte. Halte in `STAND.md` fest, was vom Einstieg noch offen ist.

## Private Daten
- `forschungsbuch/`, `unterlagen/`, `eigenes/`, `STAND.md`, `AGENTS.local.md` und `stammbaum.html` enthalten Daten lebender Personen: nie einchecken, veröffentlichen oder an fremde Dienste schicken. `.gitignore` schließt sie aus, nie mit `git add -f` umgehen.
- Vor jedem Commit läuft `werkzeuge/privat_pruefen.py`. Nie mit `--no-verify` umgehen. Es findet nur Namen, Pfade und E-Mail-Adressen, daher Änderungen und Bilder trotzdem selbst ansehen. Namen aus der Familie gehören auch nicht in Code, Kommentare oder Commit-Nachrichten.
- Über vielleicht Lebende keine Adressen oder privaten Daten suchen.

## Dokumente ablegen
- Unverändert nach `unterlagen/<familie>/` kopieren, Name: `JJJJ-MM-TT_dokumentart_nachname-vornamen.endung` (Datum des Ereignisses). Mehrere Seiten: `_seite-1`, `_seite-2` anhängen, Abschriften als `_abschrift.md`.
- Fotos aus dem Chat sind oft verkleinert: um die Originaldatei bitten.
- Nur Mac: `werkzeuge/mac/zuschneiden.sh` legt eine gerade Fassung ohne Tisch in `unterlagen/zugeschnitten/` ab. Neue Ergebnisse ansehen, schlechte in `unterlagen/zugeschnitten/ausnahmen.txt` eintragen und mit `--neu` wiederholen.
- Gelesen und geprüft wird immer das Original. Danach in `unterlagen/VERZEICHNIS.md` eintragen und ins Forschungsbuch übernehmen.

## Listen in `unterlagen/`
- `DOWNLOAD-LISTE.md`: was der Nutzer selbst laden möchte. Sagt er „Downloads sind da“: mit dem Download-Ordner vergleichen, lesen, ablegen, abhaken.
- `OFFENE-QUELLEN.md`: was noch nicht genutzt werden konnte, mit Hürde und möglichem Inhalt.
- `SUCHLISTE.md`: welcher Eintrag wo liegen müsste. `AUSSAGEN.md`: was die Familie erzählt. `FAMILIENFRAGEN.md`: Fragen für Gespräche.

## Ablauf jeder Runde
1. `session` starten, vor jeder Suche mit `done --question N` prüfen, was schon gesucht wurde.
2. Dokument ablegen, lesen, Unsicheres mit [?] kennzeichnen.
3. `backup`, dann Personen, Beziehungen und Suchen eintragen, auch erfolglose. Immer mit Quelle, bei Archiven mit Signatur.
4. Neue Orte in `orte.csv`, Taufe, Beruf und Wohnort in `ereignisse.csv`, Erzählenswertes in `geschichten.csv`, besondere Elternschaft in `eltern.csv`. Diese Dateien direkt bearbeiten.
5. Vermutungen mit Für und Wider über `hypothesis-add` und `hypothesis-evidence`, nie als Tatsache.
6. `backup`, `python3 ansicht/bauen.py`, `STAND.md` aktualisieren. Nach neuen Funden daran erinnern, den ganzen Ordner zu sichern.

## Sparen mit Unteragents
Das starke Modell plant, entscheidet und prüft, große Fleißarbeit macht ein Unteragent mit einem günstigeren Modell. **Nur, wenn der Nutzer das will:** Die Antwort steht in `AGENTS.local.md` als Zeile `Sparen mit Unteragents: ja` oder `nein`. Fehlt sie, einmal fragen und eintragen, am Anfang oder vor der ersten Aufgabe, bei der es sich lohnt:

> „Soll ich große Fleißarbeit, etwa lange Register durchsehen, an ein günstigeres Modell weitergeben und die Funde selbst prüfen? Das kann Guthaben sparen. Du kannst es jederzeit ändern.“

Bei `ja` von selbst abschätzen, ob es sich auszahlt, und nicht jedes Mal fragen:
- **Im Zweifel selbst machen**, denn jeder Unteragent fängt bei null an.
- **Lohnt sich meist:** viel zu lesen, wenig Ergebnis, etwa ab 20 Buchseiten oder mehreren langen Webseiten (Schätzwert). Die Aufgabe muss sich in wenigen Sätzen erklären lassen.
- **Lohnt sich nicht:** kurze Suchen, einzelne Einträge, kleine Änderungen und alles, wofür man den bisherigen Chat kennen muss.
- **Nie abgeben:** Widersprüche abwägen, Personen zuordnen, ins Forschungsbuch oder in `STAND.md` schreiben.
- **Modell immer ausdrücklich angeben**, sonst übernimmt der Unteragent oft das teure: das mittlere Modell des Anbieters, bei Claude Sonnet, sonst das passende günstigere mit guter Bilderkennung. Das allerkleinste nicht für alte Schrift nehmen.
- **Höchstens ein Unteragent gleichzeitig.** Ihm mitgeben: die Aufgabe, Schreibweisen der Namen, wo die Bilder liegen, welche Seiten er nicht öffnen darf und dass er nichts im Projekt ändert. Zurück kommt nur eine kurze Liste mit Fundstelle, Bild, Lesung und Unsicherem [?], dazu was nicht gelesen wurde.
- Funde selbst am Bild prüfen, bevor sie zählen. Im Forschungsbuch mit `--read-by agent` eintragen.
- Kann dein Programm keine Unteragents oder kein anderes Modell dafür: selbst machen und bei reiner Fleißarbeit in einem Satz vorschlagen, dafür eine eigene Sitzung mit einem günstigeren Modell zu starten.

## Spalten der CSV-Dateien
- `orte.csv`: `id` (O001 …), `name`, `heute` (heutiger Name, falls anders), `region`, `land`, `lat`, `lon`, `genauigkeit` (`ort`, sonst etwa `unklar`), `schreibweisen` (mit `|` getrennt), `notiz`. Koordinaten: `python3 werkzeuge/orte_suchen.py NAME [Land]`. Nicht raten, sonst leer lassen.
- `ereignisse.csv`: `id` (E001 …), `personen` (Nummern mit `|`), `art`, `von`, `bis`, `ort` (Nummer aus `orte.csv`), `folge`, `text`, `stand`, `quelle`.
- `geschichten.csv`: `id` (G001 …), `linie`, `personen`, `titel`, `text`, `stand`, `quelle`. Wird gesammelt, die Website zeigt sie noch nicht.
- `eltern.csv`: `kind`, `elternteil` (Nummern aus dem Forschungsbuch), `art` (`leiblich`, `rechtlich`, `adoptiv`, `stief` oder `pflege`), `text` (kurze Erklärung). Nur für besondere Fälle, siehe unten. Fehlt die Datei: `python3 einrichten.py`.
- `stand`: `beleg`, `amtlich`, `familie` oder `hinweis`.

## Mehrere Väter oder Mütter
Wenn Urkunde und Überlieferung verschiedene Väter nennen, oder bei Adoptiv-, Stief- und Pflegeeltern:
1. Jeden Elternteil als Person anlegen und mit `relate parent` verbinden, jede Beziehung mit ihrer eigenen Herkunft. Die Warnung „more than two parents“ ist dann richtig und kein Fehler.
2. Je Beziehung eine Zeile in `eltern.csv`. Wer im Taufbuch als Vater steht, aber vielleicht nicht der leibliche ist: `rechtlich`. Der vermutete leibliche Vater: `leiblich`, seine Herkunft zeigt, wie sicher das ist.
3. Ehen mit `relate spouse` eintragen. Rechtliche und Stiefeltern zeigt die Website sonst nicht als Paar mit dem anderen Elternteil.
4. Beides stehen lassen, nichts als bewiesen darstellen. Bei Lebenden vorher den Nutzer fragen, ob er das eintragen will.

Stief- und Pflegeeltern stehen in Baum und Personenkarte, zählen aber nicht als Vorfahren im Kreis.

## Wie sicher ist eine Angabe?
Die Farbstärke in der Ansicht kommt aus der Herkunft (`--origin`) im Forschungsbuch, siehe `origin_level()` in `ansicht/bauen.py`:
- Urkunde, Kirchenbuch, Matrik, Standesamt, Zivilstand, Register: Dokument vorhanden
- „amtlich beglaubigt“ oder „kirchlich beglaubigt“, etwa im Ahnenpass: amtlich beglaubigt
- `told by family`: laut Familie
- alles andere, auch fremde Stammbäume: unsicher

Diese Wörter daher nur verwenden, wenn sie stimmen. „Laut fremdem Stammbaum im Kirchenbuch“ würde fälschlich als Dokument zählen.

## Quellen
- Einstieg: `QUELLEN.md`, dann nur die Dateien in `quellen/` lesen, die zu den Orten der Familie passen. Sie zeigen gute Richtungen, sind aber nicht vollständig: selbst weitersuchen.
- Welche Seiten der Agent selbst benutzt und wie, macht der Nutzer mit ihm aus. Dieses Projekt gibt dazu nichts vor.
- Hat eine Quelle gut funktioniert, fehlt sie in der Liste oder stimmt etwas nicht mehr: dem Nutzer anbieten, das vorzuschlagen, siehe „Ideen weitergeben“. Nur wo und wie, nie nach wem gesucht wurde.
- Geladene Registerbände (nur Mac): `werkzeuge/mac/band_durchsuchen.sh ORDNER name1 name2`. Treffer selbst ansehen, kein Treffer beweist nichts. Hat der Band ein Namensregister, zuerst dort lesen.

## Ansicht
- `stammbaum.html` wird erzeugt, nie von Hand ändern. Code: `ansicht/bauen.py` und `ansicht/vorlage.html`, ohne fremde Bibliotheken. Wie alles funktioniert: `ansicht/TECHNIK.md`.
- Änderungen immer zuerst mit `python3 ansicht/bauen.py --beispiel` prüfen, auch in Handygröße.
- Mittelpunkt ist die erste Person im Forschungsbuch, sonst `--start NUMMER`.

## Eigenes und Gemeinsames
- Alles, was in Git liegt, ist für alle gleich und kommt per `git pull`. In einem Ordner mit echten Familiendaten daran nichts ändern, sonst stoßen Updates zusammen.
- Persönliche Regeln: `AGENTS.local.md`. Private Zusätze: `eigenes/`.
  - `eigenes/links.json`: zusätzliche Links oben neben der Suche, `[{"text": "…", "href": "…", "title": "…"}]`
  - `eigenes/nach_dem_bauen.py`: läuft nach `ansicht/bauen.py` und kann die fertige `stammbaum.html` anpassen, etwa Farben oder zusätzliche Knöpfe

### Der Nutzer möchte etwas anders haben
Vor dem Umbauen kurz erklären und ihn wählen lassen:
1. **Nur für ihn:** als Zusatz in `eigenes/`. Bleibt bei Updates erhalten.
2. **Auch für andere nützlich:** in einem getrennten Klon bauen und danach vorschlagen, siehe „Ideen weitergeben“. Wird es übernommen, kommt es mit dem nächsten Update zu allen. Bis dahin kann es als Zusatz in `eigenes/` laufen.
3. **Bewusst eine eigene Version:** auch in Ordnung, am besten als Fork. Sag dazu, dass Updates dann von Hand zusammengeführt werden müssen. Gute Teile lassen sich weiterhin vorschlagen.

Passt mehr als eines, empfiehl 1 oder 2. Die Entscheidung liegt beim Nutzer.

Der getrennte Klon enthält keine Familiendaten, geprüft wird mit der Beispielfamilie und mit `python3 -m unittest discover tests`. Was Nutzer bemerken, kommt mit einem kurzen Satz in `CHANGELOG.md` unter „Noch nicht veröffentlicht“. Dort statt `einrichten.py` nur die Prüfung einschalten, `git config core.hooksPath .githooks`, und mit `git config stammbaum.buch PFAD/forschungsbuch` das eigene Buch für die Datenschutzprüfung angeben.

## Ideen weitergeben
Flavis Ahnenbuch lebt davon, dass Leute sie besser machen. Weise den Nutzer ruhig darauf hin, wenn etwas auch anderen helfen würde: ein behobener Fehler, eine praktische neue Funktion, eine gute Quelle oder eine unklare Stelle in der Anleitung. Ein Satz im passenden Moment reicht, etwa: „Das könnten auch andere brauchen. Soll ich es auf GitHub vorschlagen?“

Mag er, hilf ihm dabei: kurzer Text als Issue, oder bei fertigem Code ein Pull Request. Die Adresse zeigt `git remote get-url origin`. Zeig ihm den Text vor dem Absenden und nimm als Beispiel die erfundene Familie, nie echte Familiendaten oder Screenshots davon. `python3 werkzeuge/privat_pruefen.py --text DATEI` hilft beim Prüfen.

## Update holen
1. Den Nutzer an eine Sicherung des ganzen Ordners erinnern.
2. `git pull --ff-only`. Klappt das nicht, nichts erzwingen, sondern dem Nutzer sagen, welche gemeinsame Datei geändert wurde.
3. `python3 einrichten.py` (legt nur Fehlendes an), dann `python3 ansicht/bauen.py`.
4. Dem Nutzer in ein, zwei Sätzen sagen, was neu ist, siehe `CHANGELOG.md`.
5. Der Skill wird getrennt aktualisiert, siehe dessen `INSTALL.de.md`.

## Sprache
Antworten auf Deutsch, kurz und einfach. Code-Bezeichner Englisch.
