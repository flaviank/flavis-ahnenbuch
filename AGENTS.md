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
- Übernimmst du von einem anderen Programm, oder will der Nutzer wechseln: `AGENT-WECHSELN.md`.

## Einrichten
1. `python3 einrichten.py` legt die privaten Ordner und Listen an und schaltet die Datenschutzprüfung ein.
2. Fehlt der Skill: https://github.com/LifeGood-acc/ancestor-helper in einen temporären Ordner klonen und nach dessen `INSTALL.de.md` installieren, in den Skill-Ordner deines Programms. Kennt es keinen, nach `~/.agents/skills/ancestor-helper`. Liegt der Skill woanders, die Umgebungsvariable `ANCESTOR_HELPER` auf seinen Ordner setzen.
3. Prüfen: `python3 werkzeuge/buch.py --wo`

## Neue Nutzer begleiten
Steht im Forschungsbuch noch fast niemand, führe den Nutzer freundlich durch den Anfang, Schritt für Schritt und ohne ihn mit Fragen oder Aufgaben zu überhäufen. Grundlage ist `ERSTE-SCHRITTE.md`. Was er schon gesagt hat, nicht noch einmal fragen. Will er gleich loslegen, dann los.
1. Wenn das Ziel noch offen ist, frage: „Möchtest du neu anfangen, einen vorhandenen Stammbaum übernehmen oder eine bestimmte Person, Verbindung oder Familiengeschichte prüfen?“
2. Richte den Einstieg nach der Antwort aus:
   - **Neu anfangen:** Erkläre den Ablauf in zwei, drei Sätzen. Nutze die Startfragen des Skills und nimm Eltern und Großeltern auf, soweit bekannt. Bei Lebenden reichen Name und Verwandtschaft.
   - **Stammbaum übernehmen:** Bitte um den lokalen Pfad zur GEDCOM-Datei. Prüfe sie mit `gedcom DATEI` zunächst ohne Speichern, zeige die Zusammenfassung und importiere erst nach dem Ja des Nutzers. Kläre bei Bedarf, wer in der Ansicht im Mittelpunkt stehen soll.
   - **Gezielt prüfen:** Halte fest, was genau geklärt werden soll, woher die Vermutung stammt und welche Person oder Verbindung schon sicher bekannt ist. Formuliere daraus die erste Suchfrage. Beginne beim nächsten sicheren Anknüpfungspunkt und frage nur nach Angaben, die dafür gebraucht werden.
3. Frag, was daheim liegt (Ahnenpass, Stammbuch, Urkunden, alte Fotos, GEDCOM-Datei), und gib kurze Tipps zum Fotografieren. Kommt ein Bild unscharf oder verkleinert an, sag es und bitte um die Originaldatei.
   - Fehlen Unterlagen oder ein vorhandener Stammbaum, biete gleich die Sprachnotiz aus `ERSTE-SCHRITTE.md` an. Ein Gespräch mit Einverständnis, ein lokales Transkript oder Stichpunkte reichen. Halte die Aussagen mit Datum und erzählender Person in `unterlagen/AUSSAGEN.md` fest. Ordne sie als „laut Familie“ ein und halte Unsicherheiten und Widersprüche fest. Erfasse daraus zuerst die nahen Generationen und leite konkrete Fragen für `unterlagen/SUCHLISTE.md` ab. Bei Lebenden reichen Name und Verwandtschaft.
4. Biete Fragen für Eltern, Großeltern oder andere Verwandte an: aus `unterlagen/FAMILIENFRAGEN.md` höchstens zehn passende, abgestimmt auf die Person und die Lücken im Baum, zum Ausdrucken oder Verschicken. Antworten kommen nach `unterlagen/AUSSAGEN.md`.
5. Zeig früh ein Ergebnis: einen kleinen Stammbaum mit dem, was schon bekannt ist, eine Vorschau des Imports oder die erste konkrete Suchfrage, je nach Ziel.
6. Sag am Ende jeder Runde, was du allein weitersuchst und welche eine Sache der Nutzer als Nächstes beitragen könnte. Halte in `STAND.md` fest, was vom Einstieg noch offen ist.

## Private Daten
- `forschungsbuch/`, `unterlagen/`, `eigenes/`, `STAND.md`, `AGENTS.local.md` und `stammbaum.html` enthalten Daten lebender Personen: nie einchecken, veröffentlichen oder an fremde Dienste schicken. `.gitignore` schließt sie aus, nie mit `git add -f` umgehen.
- Vor jedem Commit läuft `werkzeuge/privat_pruefen.py`. Nie mit `--no-verify` umgehen. Es findet nur Namen, Pfade und E-Mail-Adressen, daher Änderungen und Bilder trotzdem selbst ansehen. Namen aus der Familie gehören auch nicht in Code, Kommentare oder Commit-Nachrichten.
- Über vielleicht Lebende keine Adressen oder privaten Daten suchen.

## Dokumente ablegen
- Unverändert nach `unterlagen/<familie>/` kopieren, Name: `JJJJ-MM-TT_dokumentart_nachname-vornamen.endung` (Datum des Ereignisses). Mehrere Seiten: `_seite-1`, `_seite-2` anhängen, Abschriften als `_abschrift.md`.
- Fotos aus dem Chat sind oft verkleinert: um die Originaldatei bitten.
- Nur Mac: `werkzeuge/mac/zuschneiden.sh` legt von Handyfotos eine gerade Fassung ohne Tisch in `unterlagen/zugeschnitten/` ab. Bildschirmfotos und Scans bleiben, wie sie sind. Neue Ergebnisse ansehen, schlechte in `unterlagen/zugeschnitten/ausnahmen.txt` eintragen und mit `--neu` wiederholen.
- Gelesen und geprüft wird immer das Original. Danach in `unterlagen/VERZEICHNIS.md` eintragen und ins Forschungsbuch übernehmen.

## Listen in `unterlagen/`
- `DOWNLOAD-LISTE.md`: was der Nutzer selbst laden möchte. Sagt er „Downloads sind da“: mit dem Download-Ordner vergleichen, lesen, ablegen, abhaken.
- `OFFENE-QUELLEN.md`: was noch nicht genutzt werden konnte, mit Hürde und möglichem Inhalt.
- `SUCHLISTE.md`: welcher Eintrag wo liegen müsste. `AUSSAGEN.md`: was die Familie erzählt. `FAMILIENFRAGEN.md`: Fragen für Gespräche.

## Reihenfolge
Außer der Nutzer möchte es anders:
- **Von nah nach fern:** eine Generation möglichst fertig machen, bevor es weiter zurückgeht. Auf einer unbelegten Verbindung keine lange Linie aufbauen. Weiter dahinter nur suchen, wenn es hilft, sie zu klären.
- Was bald nicht mehr zugänglich ist, geht vor: befristete Zugänge, Papiere bei Verwandten, Erinnerungen der Ältesten.
- **Funde in kleinen Portionen vorlegen:** nach höchstens fünf neuen Funden anhalten und sie einzeln zeigen, mit Bild und zwei, drei Sätzen: was steht da, was ist neu, was ist unsicher. Nach dem Ja des Nutzers mit `confirm NUMMER --user-said-yes` bestätigen, erst dann weitersuchen.

## Ablauf jeder Runde
1. `session` starten, vor jeder Suche mit `done --question N` prüfen, was schon gesucht wurde.
2. Dokument ablegen, lesen, Unsicheres mit [?] kennzeichnen.
3. `backup`, dann Personen, Beziehungen und Suchen eintragen, auch erfolglose. Immer mit Quelle, bei Archiven mit Signatur.
   - Kein `[?]` in der Notiz einer Suche, wenn der Rest sicher ist: Sie lässt sich sonst nicht bestätigen. Das unsichere Wort getrennt eintragen.
   - Ein Heiratseintrag belegt oft beide Elternpaare. `relation-proof` verlangt aber eine Suche zu einer Frage über das Kind oder einen Partner. Daher für Braut und Bräutigam je eine Frage anlegen und den Fund bei beiden eintragen.
   - Dazuschreiben, ob der Name im Dokument stand oder ob nach einem schon vermuteten Namen gesucht wurde, und was abweicht.
   - **Gegenprobe:** Bringt eine Suchmaske, ein Index oder eine Volltextsuche keinen Treffer, mit denselben Einstellungen einen Namen suchen, der dort sicher steht. In die Notiz: `Gegenprobe: NAME, gefunden` oder `nicht gefunden`. Klappt auch das nicht, war die Quelle so nicht durchsuchbar und die Suche zählt nicht als erledigt. War keine möglich, das dazuschreiben. Bei selbst gelesenen Seiten reicht, welche Bilder gelesen wurden und ob alle lesbar waren.
   - **Blind gegenlesen:** Hängt eine Elternverbindung an einem einzigen, schwer lesbaren Eintrag, liest ihn vor dem Bestätigen ein zweites Modell, ohne die Vermutung zu kennen. Wie: `UNTERAGENTS.md`, „Blind gegenlesen“.
4. Neue Orte in `orte.csv`, Taufe, Beruf und Wohnort in `ereignisse.csv`, Erzählenswertes in `geschichten.csv`, besondere Elternschaft in `eltern.csv`, Registerfunde ohne Bild in `register.csv`, Wissen aus erster Hand in `bekannt.csv`. Diese Dateien direkt bearbeiten.
5. Vermutungen mit Für und Wider über `hypothesis-add` und `hypothesis-evidence`, nie als Tatsache.
6. `backup`, `python3 ansicht/bauen.py`, `STAND.md` aktualisieren. Nach neuen Funden daran erinnern, den ganzen Ordner zu sichern.

## Sparen mit Unteragents
Große Fleißarbeit, etwa ab 20 Buchseiten oder mehreren langen Webseiten, kann ein Unteragent mit einem günstigeren Modell übernehmen. Ob der Nutzer das will, steht in `AGENTS.local.md` als `Sparen mit Unteragents: ja` oder `nein`.
- Fehlt die Zeile: erst fragen, wenn die erste solche Aufgabe ansteht, nicht am Anfang. Nur einmal, dann eintragen. Etwa: „Das sind rund 200 Seiten. Soll ich so etwas an ein günstigeres Modell weitergeben und die Funde selbst prüfen? Das kann Guthaben sparen, und du kannst es jederzeit ändern.“
- `ja`: vor solchen Aufgaben `UNTERAGENTS.md` lesen. `nein`: selbst machen, nicht mehr fragen.

## Spalten der CSV-Dateien
- `orte.csv`: `id` (O001 …), `name`, `heute` (heutiger Name, falls anders), `region`, `land`, `lat`, `lon`, `genauigkeit` (`ort`, sonst etwa `unklar`), `schreibweisen` (mit `|` getrennt), `notiz`. Koordinaten: `python3 werkzeuge/orte_suchen.py NAME [Land]`. Nicht raten, sonst leer lassen.
- `ereignisse.csv`: `id` (E001 …), `personen` (Nummern mit `|`), `art`, `von`, `bis`, `ort` (Nummer aus `orte.csv`), `folge`, `text`, `stand`, `quelle`.
- `geschichten.csv`: `id` (G001 …), `linie`, `personen`, `titel`, `text`, `stand`, `quelle`. Wird gesammelt, die Website zeigt sie noch nicht.
- `eltern.csv`: `kind`, `elternteil` (Nummern aus dem Forschungsbuch), `art` (`leiblich`, `rechtlich`, `adoptiv`, `stief` oder `pflege`), `text` (kurze Erklärung). Nur für besondere Fälle, siehe unten. Fehlt die Datei: `python3 einrichten.py`.
- `register.csv`: `suche` (Nummer im Forschungsbuch), `was` (kurz, etwa „Heirat Muster und Beispiel 1852“), `bild` (Film- und Bildnummer), `wo` (wo man das Bild sehen kann), `bejaht` (Datum, an dem der Nutzer Ja gesagt hat, sonst leer). Siehe „Im Register gefunden“. Fehlt die Datei: `python3 einrichten.py`.
- `bekannt.csv`: `person`, `zu` (leer: die Angaben zur Person selbst, sonst Nummer des Kindes, Elternteils oder Partners: die Verbindung), `von` (Nummer oder Name dessen, der es aus erster Hand weiß), `bejaht` (Datum, an dem der Nutzer Ja gesagt hat, sonst leer). Siehe „Persönlich bekannt“. Fehlt die Datei: `python3 einrichten.py`.
- `stand`: `beleg`, `amtlich`, `register`, `familie` oder `hinweis`.

## Personenseiten und Lebensgeschichten
Auf Wunsch bekommt jede Person auf der Website eine eigene Seite wie in einem Lexikon, dazu schreibt der Agent kurze Lebensgeschichten. Das ist viel zusätzliche Arbeit für den Agent, daher ein Schalter in `AGENTS.local.md`: `Personenseiten: ja` oder `nein`. Ohne die Zeile sind sie aus.
- Fehlt die Zeile: einmal fragen, sobald Großeltern und Urgroßeltern gut belegt sind, nicht früher. Antwort eintragen. Etwa: „Soll jede Person eine eigene Seite mit einer kurzen Lebensgeschichte bekommen? Das kostet mehr Guthaben, und du kannst es jederzeit ausschalten.“
- `nein`: keine Texte schreiben, nicht mehr fragen. Vorhandene Texte bleiben liegen und sind nur nicht zu sehen.
- `ja`: vor dem Schreiben und vor der Suche nach Lebensläufen im Internet `LEBENSGESCHICHTEN.md` lesen. Texte nicht nebenbei schreiben, sondern nur, wenn der Nutzer es möchte.

## Mehrere Väter oder Mütter
Wenn Urkunde und Überlieferung verschiedene Väter nennen, oder bei Adoptiv-, Stief- und Pflegeeltern:
1. Jeden Elternteil als Person anlegen und mit `relate parent` verbinden, jede Beziehung mit ihrer eigenen Herkunft. Die Warnung „more than two parents“ ist dann richtig und kein Fehler.
2. Je Beziehung eine Zeile in `eltern.csv`. Wer im Taufbuch als Vater steht, aber vielleicht nicht der leibliche ist: `rechtlich`. Der vermutete leibliche Vater: `leiblich`, seine Herkunft zeigt, wie sicher das ist.
3. Ehen mit `relate spouse` eintragen. Rechtliche und Stiefeltern zeigt die Website sonst nicht als Paar mit dem anderen Elternteil.
4. Beides stehen lassen, nichts als bewiesen darstellen. Bei Lebenden vorher den Nutzer fragen, ob er das eintragen will.

Stief- und Pflegeeltern stehen in Baum und Personenkarte, zählen aber nicht als Vorfahren im Kreis.

## Wie sicher ist eine Angabe?
Die Farbstärke in der Ansicht kommt aus der Herkunft (`--origin`) im Forschungsbuch, siehe `origin_level()` in `ansicht/bauen.py`:
- Urkunde, Kirchenbuch, Matrik, Tauf-, Trau- und Sterbeeintrag, Heiratsbuch, Standesamt, Zivilstand, Register: Dokument vorhanden
- steht „Vermutung“ oder „wahrscheinlich“ dabei: unsicher. Bei einer Beziehung strichelt die Ansicht zusätzlich diese Person und alle dahinter. So lässt sich eine gute Spur zeigen, wenn der Nutzer es möchte: Eltern mit ihrer eigenen Quelle anlegen, nur die Beziehung als „Vermutung: …“ mit kurzem Grund
- „amtlich beglaubigt“ oder „kirchlich beglaubigt“, etwa im Ahnenpass: amtlich beglaubigt
- `told by family`: laut Familie
- alles andere, auch fremde Stammbäume und alles mit dem Wort „Index“: unsicher

Diese Wörter daher nur verwenden, wenn sie stimmen. „Laut fremdem Stammbaum im Kirchenbuch“ würde fälschlich als Dokument zählen.

### Persönlich bekannt
Was jemand aus erster Hand weiß, ist mehr als „laut Familie“: Eltern, Geschwister, Kinder, Partner und oft die Großeltern. In der Ahnenforschung heißt das primäre Information. Es steht gleich unter „Dokument vorhanden“ und gilt als sicher.
1. Entscheidend ist nicht der Verwandtschaftsgrad, sondern ob der Genannte die Person **selbst gekannt** hat. Die Lebensdaten müssen dazu passen. Hat der Nutzer seinen Großvater nie erlebt, wohl aber dessen Kind, dann steht das Kind bei `von`.
2. Weitererzähltes bleibt „laut Familie“, auch wenn es glaubwürdig klingt.
3. Person und Verbindung sind zwei Zeilen in `bekannt.csv`. Bei der Person muss der Genannte auch Geburtstag und Ort sicher wissen.
4. Dem Nutzer die Liste zeigen und erst nach seinem Ja das Datum in `bejaht` eintragen. Bei Zweifeln an der leiblichen Elternschaft nicht verwenden.
5. Die Herkunft im Forschungsbuch bleibt, wie sie ist. Kommt später eine Urkunde dazu, geht sie von selbst vor.

### Im Register gefunden
Steht jemand in einem Register oder einer Abschrift, etwa bei FamilySearch, und das Bild dazu ist gesperrt oder nur vor Ort zu sehen, ist das besser als „unsicher“, aber noch kein Dokument. Dafür gibt es eine eigene Stufe zwischen „amtlich beglaubigt“ und „laut Familie“:
1. Suche mit `--seen index --index-kind register` (oder `transcription`) eintragen, dann `original NUMMER --why "locked: …"`. Fremde Stammbäume (`tree`) zählen nie.
2. Zeile in `register.csv`, damit das Bild unter „Bilder nachholen“ im Reiter Forschung steht.
3. Name, Datum und Ort müssen zur Person passen. Den Fund dem Nutzer zeigen, nach seinem Ja das Datum in `bejaht` eintragen. `confirm` lehnt solche Funde ab, das ist richtig so.
4. Beziehungen, die der Eintrag nennt, mit `relation-proof` an die Suche hängen.
5. Ist das Bild da: `original NUMMER --image DATEI`. Die Stufe wechselt dann von selbst auf „Dokument vorhanden“.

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
