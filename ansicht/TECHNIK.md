# So funktioniert die Website

Für alle, die etwas daran ändern. Neues immer mit `--beispiel` prüfen, auch in Handygröße und in Safari-Technik (WebKit), nicht nur in Chrome.

## Technik
- Neue Reiter in der bestehenden Ansicht (`bauen.py` und `vorlage.html`), kein fremdes Grundgerüst. Alles in einer Datei, offline, keine Kartendienste.
- `bauen.py` liest zusätzlich die Tabellen unten und meldet unbekannte Personen, Orte und Schreibweisen.
- Grundkarte: Küsten, Flüsse, Seen und nahe Grenzen aus OpenStreetMap (ODbL), der Rest Natural Earth 1:10 Mio. (gemeinfrei), Orte: GeoNames (CC BY 4.0). Die Nennung von OpenStreetMap und GeoNames auf der Karte ist Pflicht. Zeigt heutige Grenzen.
- Viele Orte liegen eng beieinander: beim Verkleinern zusammenfassen, Sprungknöpfe für die Gegenden.
- Personen ohne Ort oder Jahr nicht verstecken, sondern als Zahl anzeigen. Ohne Sterbejahr nur bis zum letzten bekannten Ereignis zeigen.

## Reiter „Karte“, so funktioniert er
- Code: Abschnitt „Karte“ in `vorlage.html`, Daten aus `read_places` in `bauen.py` (Geburt, Tod und Heirat aus `research.db`, der Rest aus `ereignisse.csv`). `bauen.py` meldet Orte ohne Koordinaten und Schreibweisen, die in `orte.csv` fehlen.
- Neue Orte: `lat` und `lon` in `orte.csv` eintragen, suchen mit `python3 -I werkzeuge/orte_suchen.py NAME [Land, z. B. DE]`.
- Ein Punkt je Ort, Größe nach Personenzahl, geteilt nach Linien in den Farben des Kreises. Grau: noch keiner Linie zugeordnet.
- Generationen: Die Karte zeigt normalerweise 12 (`reach`), das sind rund 350 Jahre. So weit reichen im deutschsprachigen Raum die meisten Kirchenbücher. Davor sind fast nur Linien mit Adel oder Stadtbürgern überliefert, die Punkte zeigen dann die Überlieferung und nicht die Herkunft der Familie. Die Grenze gilt für alle Linien gleich, nie nach Stand oder Quelle filtern. Seitenverwandte zählen nach ihren nächsten Verwandten (`depthOf`). Was fehlt, steht als Zahl oben. Wer eine frühere Person oder ihren Ort ausdrücklich öffnet, sieht so viele Generationen wie dafür nötig.
- Vermutete Orte: Wer keinen einzigen Ort hat, steht blass beim Ort eines Kindes (zuerst Geburt oder Taufe), sonst des Partners. `assume_places` in `bauen.py` rechnet das bei jedem Bauen neu aus, im Forschungsbuch steht davon nichts. Nie aus einer Vermutung weiter vermuten, Adoptiv-, Stief- und Pflegekinder zählen nicht. Steht ein Ort mit unklarer Lage da, bleibt es beim fehlenden Punkt.
- Nahe Orte stehen als ein Kreis („um Husum“, benannt nach dem Ort mit den meisten Leuten). `grow` legt vorher fest, bei welcher Vergrößerung er sich teilt, daher kommen die Orte nach und nach. Nie alles auf einmal einblenden.
- Klick auf einen Kreis vergrößert, Klick auf einen Ort zeigt rechts seine Leute. Klick auf eine Linie in der Legende zeigt nur diese. Adresse: `#karte/PERSON/ORT`, für die Liste ohne Punkt `#karte/PERSON/offen`.
- Tempo: Die Grundkarte wird auf einer Leinwand gezeichnet (`ground`), nur was im Bild ist und in fünf Feinheitsstufen (`FINE`, gerechnet erst bei Bedarf). Lange Linien sind in Stücke geteilt (`CHUNK`), was nicht im Bild ist, wird übersprungen. Als SVG schaffte Safari nur 17 Bilder je Sekunde, jetzt 60. Im Zeichenschritt `paint` nie Maße aus der Seite lesen, dafür gibt es `survey`. Tempo immer in Safari-Technik (WebKit) prüfen.
- Finger (für Kreis, Baum, Karte und Dokumente gemeinsam in `board`): einer schiebt mit Nachlauf, zwei zoomen und schieben zugleich, Doppeltippen vergrößert, Doppeltippen und Ziehen zoomt mit einem Finger. Der Punkt unter den Fingern muss immer dort bleiben. Safaris `gesture…`-Ereignisse gelten nur für das Trackpad, am Handy kommen sie zusätzlich und müssen ignoriert werden.
- Details am Handy (bis 900 px): `#side` ist ein Blatt, das von unten hereinfährt (`raise`, `lower`), am Start zu. Es öffnet sich beim Antippen von Ort oder Person in jeder Ansicht. Die Seite rückt dabei hinauf, damit das Gewählte darüber sichtbar bleibt (`drift`). Zu mit ×, Hinunterziehen oder Tippen auf eine freie Stelle der Karte.
- Tempo im Kreis: Die Namen liegen auf einer Leinwand (`names`) über den Feldern, die Felder selbst bleiben SVG. `letter` rechnet nur, welcher Name wo passt, `ink` zeichnet, `scene` bewegt beides im selben Bild. Text im Bogen wird Buchstabe für Buchstabe gesetzt (`steps`).
- Grundkarte: `karte/grundkarte.json` (rund 2,7 MB, wird eingebettet), erzeugt von `karte/grundkarte.py` aus `karte/quellen/` (nicht in Git, jederzeit neu ladbar). `karte/osm_laden.py` holt die OpenStreetMap-Daten, der Rest kommt von naturalearthdata.com und download.geonames.org.
- Fein ist nur Mitteleuropa (`CORE`). Beim Vergrößern kommen Flüsse nach Länge dazu (`RIVERS`) und Orte nach Einwohnern (`cities()`, in Deutschland, Österreich und der Schweiz ab 1.500). Die Küsten sind die vereinfachten von OpenStreetMap, ganz nah sieht man das. Die genauen wären ein Download von über 900 MB.

## Reiter „Kreis“, so funktioniert er
- Code: Abschnitt „Kreis“ in `vorlage.html`. `bauen.py` musste dafür nicht geändert werden.
- Form: Fächer mit 210 Grad (`FAN`), unten offen.
- Linien beginnen bei den Großeltern (oder wo eine Linie früher endet) und heißen nach deren Geburtsnamen. Vier Farben, bei mehreren Vätern oder Müttern bis zu sechs, danach von vorn (`hue`). Dieselben Linien gelten im Reiter „Dokumente“.
- Winkel nach Platzbedarf. Eltern und Großeltern sind gleich breit, wenn alle Seiten weiter zurückreichen. Fehlende Elternteile bleiben frei.
- Start mit 10 Generationen, in schmalen Fenstern mit 7 oder 5. „Alle“ macht den Fächer klein, weil einzelne Äste weit zurückreichen.
- Füllung zeigt den Stand in drei Stufen, von kräftig nach blass: sicher, laut Familie, unsicher (siehe „Bedienung“). „Im Register gefunden“ ist ein halb gefüllter grüner Punkt. In Details und Listen ist „amtlich beglaubigt“ ein grüner Ring, „Dokument vorhanden“ ein voller grüner Punkt. Nicht durch einen Verlauf nach Generation ersetzen.
- Die Stufe kommt aus der Herkunft im Forschungsbuch (`origin_level()` in `bauen.py`): „amtlich beglaubigt“, „kirchlich beglaubigt“ oder „beglaubigt“ ergibt `amtlich`, „nicht beglaubigt“ und „nicht amtlich“ ergibt `hinweis`. Urkunden, Register und Familienstammbücher ergeben `beleg`. Dasselbe gilt für Funde unter „Family papers and relatives“ mit Bild, wenn ihre Fundstelle (`pages`) ein solches Papier nennt (`is_family_record()`).
- `register`: `read_register()` liest `register.csv`. Nur bejahte Funde in Registern oder Abschriften zählen, und sie heben nur „laut Familie“ und „unsicher“ an. Fehlende Bilder stehen als `pending` im Reiter Forschung unter „Bilder nachholen“, bis das Original gelesen ist.
- `bekannt`: `read_known()` liest `bekannt.csv` und hebt bejahte Einträge an, wenn es kein Dokument gibt. Gestrichenes und Daten mit Fragezeichen bleiben unsicher. Voller grüner Punkt und durchgezogene grüne Linie wie bei einem Dokument, „laut Familie“ ist ein blauer Ring und gestrichelt. In der Kette gilt es so viel wie ein Dokument (`SURE`).
- Hat das Amt einen Elternteil gestrichen („nicht amtlich“ an der Beziehung), bleibt diese Person unsicher, auch wenn ihre eigenen Daten beglaubigt sind.
- Am Rand stehen keine Liniennamen und keine Striche, die Legende ist eine Zeile unter dem Fächer.
- Beschriftung (`letter`): Beim Vergrößern kommen die Namen Generation für Generation von innen nach außen dazu, nie alle auf einmal.
  - Eine Generation zeigt ihre Namen ganz oder gar nicht, nie einzelne Felder leer lassen. Erst ganz nah (`deepIn`) zählt das einzelne Feld.
  - Zuerst nur der erste Vorname, dann Vor- und Nachname (notfalls „M. Tannhuber“), dann weitere Vornamen und Jahre, wo Platz ist.
  - `least()` gibt die Mindestbreite je Generation vor, nach außen schmaler. Davon hängt ab, dass die Ringe nacheinander lesbar werden.
  - Alle Namen einer Generation laufen in dieselbe Richtung, auch wenn quer mehr Text ins Feld passen würde. Nur ganz nah darf ein Feld ausweichen, wenn sein Name sonst nicht passt.
  - Neue Namen blenden weich ein (`come`), „+“ und „−“ vergrößern fließend (`glide`).
  - Der erste Vorname ist nicht immer der Rufname.
- Adresse: `#kreis/PERSON/MITTE`.

## Reiter „Baum“, Linien
- Farbe und Strichart (`.proof`) zeigen den Stand der Beziehung, nicht den der Person. Die Farben sind dieselben wie bei den Punkten auf den Karten. Dünn und grau: Elternteil unbekannt, oder das Paar ist nur über gemeinsame Kinder verbunden.
- `fork` zeichnet jede Verzweigung in Stücken, damit nie zwei Farben übereinanderliegen. Gemeinsame Stücke zeigen den besten Stand, das letzte Stück zur Karte den eigenen.
- Kinder und Geschwister hängen am Paar, dort zählt der schwächere Elternteil. Halbgeschwister erkennt man am Text auf der Karte („über …“).

## Vorfahren je Generation (Reiter „Forschung“)
- `generations()` zeichnet je Generation einen Balken, ausgehend von `start`. Bis `NEAR` (7) mit Balken, weiter zurück nur Zahlen unter „Weiter zurück“, ab der 13. Generation ohne „von …“.
- Gezählt werden Plätze (2, 4, 8 …): Wer über zwei Wege Vorfahre ist, füllt zwei. Bei mehreren Vätern oder Müttern zählt nur einer (`pair`), zuerst der leibliche. Der Kreis zeigt dagegen alle.
- Die Farbe zeigt den Stand der Person, nicht den der Verbindung. Den zeigen die Linien im Baum.

## Verbindung zur Ausgangsperson (Details einer Person)
- `chain()` sucht den Weg von `start` zu einem Vorfahren, `link()` zeigt ihn. Bei mehreren Wegen zählt der mit dem besten schwächsten Glied, dann der kürzere.
- Bewertet werden die Beziehungen, nicht die Personen. Sind mehrere Schritte gleich schwach, steht der nächste zur Ausgangsperson da: Dort lohnt sich die Suche zuerst.
- Nur für Vorfahren. Geschwister, Stief- und Pflegeeltern haben keine Kette.

## Mehrere Väter oder Mütter, so funktioniert es
- `read_parents()` in `bauen.py` hängt die Art aus `eltern.csv` an die Beziehung (`role`, `roleText`) und meldet Zeilen, die zu keiner Beziehung passen. Ohne Datei bleibt alles wie bei zwei Eltern.
- `role()` macht daraus „Rechtlicher Vater“ oder „Leiblicher Vater, laut Familie“. Der Zusatz kommt aus der Herkunft der Beziehung.
- `parents` enthält alle Eltern, `roots` nur die Vorfahren, also ohne Stief- und Pflegeeltern.
- `couple()` entscheidet, wer wegen gemeinsamer Kinder als Paar gilt. Eingetragene Ehen gelten immer.

## Jahresregler, so funktioniert er
- Der Regler erscheint erst über den Knopf „Jahre“ (`dockYears`), Ausschalten zeigt wieder alle Jahre.
- Code: Abschnitt „Jahresregler“ in `vorlage.html`. Ziehen oder klicken im Verlauf, Pfeiltasten (1 Jahr), Bild auf/ab (10 Jahre), Esc oder ganz rechts = alle Jahre.
- Solange ein Jahr gewählt ist, zeigt die Füllung nicht den Stand, sondern: kräftig = lebte und die Jahre sind bekannt, mittel = lebte wohl, geschätzt, sehr blass = lebte nicht. Die Legende wechselt mit.
- Beim Einschalten zeigt der Kreis alle Generationen, danach wieder die vorige Zahl.
- `lived()` bestimmt die Lebensspanne. Bekannt ist die Zeit zwischen genauer Geburt und genauem Tod. Fehlt eins davon, zählen Heirat und Geburten der Kinder als Lebenszeichen.
- Geschätzt wird nach dem Mittel im Forschungsbuch: 30 Jahre beim ersten bekannten Kind, 70 Lebensjahre. „bef X“ bei der Geburt ist nur eine Grenze (meist 15 Jahre vor dem ersten Kind), kein Geburtsjahr.
- „Bekannt“ heißt nur: Daten stehen im Forschungsbuch. Ob die Person selbst belegt ist, zeigt der Stand ohne gewähltes Jahr.

## Dokumente, so funktioniert es
- `read_documents()` in `bauen.py` fasst Fotos mit gleichem Dateinamen vor der Seitenangabe (`datum_art_name`) zu einem Dokument zusammen. Reihenfolge nach der Zahl im Namen, Abschriften (`.md`) zuletzt. Neue Dokumente erscheinen von selbst, wenn sie nach den Regeln in `AGENTS.md` abgelegt sind.
- Der Titel kommt von der ersten Seite ohne „, Seite 1“ und Ähnliches (`TAIL`), die Art aus dem Dateinamen (`KINDS`). Passt keine, gilt „Briefe und Papiere“.
- Die Erklärung neben dem Foto ist die Spalte „Wichtigste Angaben“.
- **Vertraulich:** Steht „vertraulich“ in Titel oder Angaben einer Seite, kommt das ganze Dokument nicht in `stammbaum.html`, auch nicht in Personenkarte und Forschung. Sätze in der Notiz der Person, die darauf beruhen, fallen ebenfalls weg (`without_secrets`). `bauen.py` meldet die Zahl. Das Forschungsbuch bleibt unverändert.
- Vorschaubilder liegen in `ansicht/vorschau/` (privat, nicht in Git). `bauen.py` erzeugt sie mit `sips`, erneuert geänderte und löscht dort überflüssige. Der Ordner kann jederzeit weg.
- Farbe und Linie wie im Kreis (`lineOf`), Seitenverwandte zählen zur Linie ihrer Vorfahren.
- Personenkarte: je Dokument die Seite, die am wenigsten andere Personen nennt (`bestPage`).
- Vollansicht: Pfeiltasten blättern, am Ende geht es zum nächsten Dokument der Auswahl. Doppelklick vergrößert, Ziehen verschiebt, Esc schließt. Adresse: hinter `!` stehen Dokument und Seite, „Zurück“ im Browser schließt.

## Personenseite, so funktioniert es
- `#seite/NUMMER`, gezeichnet von `dossier()`. Kein eigener Reiter: Sie öffnet sich über „Ganze Seite öffnen“ in der Personenkarte, danach bleiben Namen und Suche auf den Seiten.
- Nur an, wenn in `AGENTS.local.md` die Zeile `Personenseiten: ja` steht (`wants_pages()`), im Beispiel immer.
- Verweise hängen an Nummern (`person:12`, `ort:O003`). `read_lives()` prüft jeden, von kaputten bleibt der reine Text. „Erwähnt bei“ entsteht umgekehrt aus denselben Verweisen.
- `read_lives()` in `bauen.py` liest `forschungsbuch/leben/NUMMER.md` (Aufbau in `LEBENSGESCHICHTEN.md`), macht aus Fußnoten `[[1]]` und meldet fehlende Bilder und Quellen. Ohne Datei steht dort die Notiz aus dem Forschungsbuch.
- Zwei oder mehr Bilder hintereinander im Text fasst `dossier()` zur Galerie zusammen (`works`). Was dort hängt, fehlt unten bei „Bilder und Dokumente“.

## Geschichten, so funktioniert es
- Reiter `#geschichten`, gezeichnet von `tales()`. Zu sehen nur, wenn die Personenseiten an sind und es mindestens eine Geschichte gibt.
- Wer hineinkommt, entscheidet `read_lives()`: ab `STORY` Wörtern eigenem Text, ohne Überschriften, Fußnoten und Bildunterschriften. `geschichte: ja` oder `nein` in der Kopfzeile geht vor. Der längste Text steht zuerst.
- Mit Bild ist eine Kachel doppelt so breit. Kurze Kacheln füllen Lücken (`dense`), die Reihenfolge kann daher leicht abweichen.
- Das kleine Buch (`BOOK`) steht im Kreis auf der Leinwand in der äußeren Ecke, klein und ohne je einen Namen zu verschieben oder zu verkleinern (Wunsch: Schrift bleibt gleich, ob mit oder ohne Geschichte). Läge es auf der Schrift, bleibt es weg. Im Baum auf der Karte.

## Bedienung: Grundsätze
Neues kommt nur dazu, wenn es etwas ersetzt oder in einen vorhandenen Platz passt. Im Zweifel weglassen.
- Reiter: vorne nur, was man anschaut (Kreis, Baum, Karte, Geschichten). Was man nachschlägt, liegt unter „Mehr“ (`#menu`).
- Ein Klick auf eine Person: In Kreis, Baum und Karte (`STAGES`) kommen kurze Details daneben (`brief()`), überall sonst die ganze Seite. Ohne Personenseiten zeigt `detail()` wie früher alles in den Details.
- Eine Personenseite gehört zu dem Reiter, aus dem man kommt (`cameFrom`).
- Drei Stufen in Kreis und Baum (`rough()`): sicher, laut Familie, unsicher. „Sicher“ sind Dokument, persönlich bekannt, amtlich beglaubigt und bejahte Registerfunde. Die genaue Stufe steht bei der Person und in der Forschung.
- Gestrichelt heißt „nur vermutet verbunden“ und liegt über der Farbe: Die Farbe zeigt den Stand der Person, die Strichelung die Verbindung. `load()` setzt `guess` an Beziehungen, die unsicher sind und in deren Herkunft „Vermutung“ oder „wahrscheinlich“ steht. Alles dahinter ist mit gestrichelt, immer von der Ausgangsperson aus gerechnet, egal wer gerade in der Mitte steht (`shaky()`).
- Die Forschung ist eingeklappt, jede Überschrift zeigt die Anzahl.
- Am Handy kommt das Bild zuerst, darunter die Knöpfe in einer Zeile, dann die Legende.

## Aussehen
- Alle Farben und Schriften stehen als Variablen am Anfang von `vorlage.html`, je hell und dunkel. Buchschrift: Iowan Old Style (auf Mac und iPhone vorhanden), sonst Palatino oder Georgia. Nichts wird nachgeladen.
- Linienfarben `--l1` bis `--l6` sind gerechnet: Linien, die sich im Fächer berühren, sind auch bei Farbsehschwäche unterscheidbar (Abstand in OKLab mindestens 9 bei voller Stärke), und die Schrift bleibt lesbar. Werte nicht nach Gefühl ändern.
- Leisten und Personenkarte schweben über der Zeichenfläche. `free()` rechnet aus, was frei bleibt, danach richten sich Einpassen und Zoom. Neue schwebende Teile unten brauchen die Klasse `low`.
- Breiten: ab 1441 Punkten Reiter und Knöpfe nebeneinander, bis 1440 Knöpfe über den Reitern, bis 900 alles untereinander. Legende und Jahresregler richten sich nach `--floor` und `--rise`.

## Datenstruktur
`research.db` bleibt maßgeblich für Personen, Beziehungen, Suchen und Vermutungen. Daneben sechs Tabellen in `forschungsbuch/`:

| Datei | Inhalt | Spalten |
|---|---|---|
| `orte.csv` | jeder Ort einmal | `id` (O…), `name`, `heute`, `region`, `land`, `lat`, `lon`, `genauigkeit` (ort, ungefähr, unklar), `schreibweisen` (genau wie in `research.db`, mit `\|` getrennt), `notiz` |
| `ereignisse.csv` | alles zwischen Geburt und Tod | `id` (E…), `personen` (Nummern aus `research.db`, mit `\|` getrennt), `art`, `von`, `bis`, `ort` (O…), `folge` (Reihenfolge, wenn Jahre fehlen), `text`, `stand`, `quelle`. Ohne `ort` steht es nur bei der Person, nicht auf der Karte |
| `eltern.csv` | Art der Elternschaft, nur für besondere Fälle | `kind`, `elternteil` (Nummern aus `research.db`), `art` (leiblich, rechtlich, adoptiv, stief, pflege), `text` |
| `register.csv` | Funde in Registern und Abschriften, deren Bild noch fehlt | `suche` (Nummer aus `research.db`), `was`, `bild`, `wo`, `bejaht` (Datum) |
| `bekannt.csv` | Wissen aus erster Hand | `person`, `zu` (leer oder Nummer: die Verbindung), `von` (Nummer oder Name), `bejaht` (Datum) |
| `geschichten.csv` | kurze Texte | `id` (G…), `linie`, `personen`, `titel`, `text`, `stand`, `quelle` |

- **Geburt, Tod und Heirat stehen nur in `research.db`**, nie doppelt in `ereignisse.csv`.
- Datum als `1862`, `1862-03` oder `1862-03-05`, sonst leer. Umgerechnete Daten im Text mit dem Original vermerken.
- `stand`: `beleg` (Original gelesen), `familie` (erzählt), `hinweis` (alles andere, auch Ahnentafeln).
- Einträge mit „vertraulich“ in `quelle` nie in der Ansicht zeigen.
- Arten bisher: Taufe, Konfirmation, Beruf, Wohnort, Besitz, Begräbnis, Ehrung. Neue nur, wenn keine passt.
- Koordinaten nur mit den heruntergeladenen Listen suchen, kein Ort geht ins Internet. Nie raten: Unklare Orte bleiben ohne Koordinaten und stehen in der Karte unter „ohne Punkt“. Fehlt ein Ort in GeoNames, den Nachbarort nehmen, `genauigkeit` auf „ungefähr“ setzen und ihn in `notiz` nennen.
