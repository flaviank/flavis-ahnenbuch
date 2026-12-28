# Erste Schritte

Du musst nichts vorbereiten. Schreib deinem KI-Programm „Hilf mir, meine Vorfahren zu finden“, es führt dich durch. Hier steht, was dich erwartet.

## Womit möchtest du anfangen?

- **Neu anfangen.** Erzähl, was du schon weißt. Namen, Unterlagen oder eine Sprachnotiz aus der Familie sind ein guter Anfang.
- **Einen Stammbaum übernehmen.** Nenne dem Agenten den Pfad zu deiner GEDCOM-Datei. Er zeigt dir vor dem Import, was die Datei enthält. Du entscheidest, ob er sie übernimmt.
- **Eine Frage klären.** Sag zum Beispiel: „In meiner Familie heißt es, wir seien mit dieser Person verwandt.“ Nenne die Herkunft der Geschichte und die nächste Person, die du sicher zuordnen kannst. Der Agent leitet daraus die erste Suche ab.

## 1. Was du schon weißt
Erzähl einfach drauflos: du, deine Eltern, deine Großeltern. Ein Name und ein ungefähres Jahr oder ein Ort reichen für den Anfang. „Weiß ich nicht“ ist völlig in Ordnung.

Gibt es schon einen Stammbaum, etwa bei MyHeritage oder Ancestry? Dort kannst du ihn meist als GEDCOM-Datei herunterladen.

## 2. Ohne Unterlagen mit Sprachnotizen anfangen
Frag Eltern, Großeltern oder andere Verwandte, ob sie dir erzählen möchten, woran sie sich erinnern. Wenn sie einverstanden sind, können sie selbst eine kurze Sprachnotiz aufnehmen oder ihr nehmt das Gespräch gemeinsam auf. Stichpunkte gehen genauso. Fang bei den Ältesten an, wenn du mehrere fragen kannst.

> Erzähl mir einfach, was du über unsere Familie weißt. Wer gehört zu wem? Wie hießen die Eltern und Großeltern, auch vor der Heirat? Wo haben sie gelebt, und ungefähr wann? Welche Berufe, Umzüge oder Geschichten fallen dir ein? Sag gern dazu, was du selbst erlebt hast, was dir erzählt wurde und wo du dir unsicher bist.

Bei lebenden Verwandten reichen Name und Verwandtschaft. Lass private Kontaktdaten weg. Bewahre Aufnahmen und Abschriften privat unter `unterlagen/` auf. Wenn dein KI-Programm die Aufnahme nicht lesen kann oder du sie lokal behalten willst, reichen ein lokal erstelltes Transkript oder deine Notizen.

Gib dem Agenten das Material mit dem Namen der erzählenden Person und dem Datum. Er hält die Aussagen in `unterlagen/AUSSAGEN.md` fest, baut daraus einen ersten Stammbaum und sammelt offene Fragen in `unterlagen/SUCHLISTE.md`. Er zeigt dir zuerst die nahen Generationen und prüft dann die wichtigsten offenen Angaben anhand von Quellen.

## 3. Was daheim liegt
Schau in Schubladen, Alben und Kartons, auch bei Eltern und Großeltern. Das Wertvollste zuerst:

- **Ahnenpass, Ahnentafel, Ariernachweis:** reichen oft bis etwa 1800 zurück
- **Stammbuch oder Familienbuch**
- **Geburts-, Tauf-, Heirats- und Sterbeurkunden**
- Partezettel, Todesanzeigen, Sterbebilder, Grabinschriften
- Briefe, Zeugnisse, Dienst- und Wehrpässe
- Fotos, auf deren Rückseite etwas steht

## 4. Gut fotografieren
- Bei Tageslicht, ohne Blitz, gerade von oben. Das ganze Blatt mit Rand, scharf bis in die Ecken.
- Jede Seite einzeln, **auch Rückseiten, Stempel und Randvermerke**.
- Kleine Schrift zusätzlich aus der Nähe.
- Am besten die Originaldateien auf den Computer übertragen (AirDrop, Kabel) und den Ordner nennen. In Chats und Messengern werden Bilder oft verkleinert.

Umbenennen und sortieren musst du nichts, das macht der Agent. Aktuelle Ausweise und Bankunterlagen lass bitte weg.

## 5. Gezielt nachfragen
Das ist oft das Wichtigste, denn Papiere kann man später noch suchen, Erinnerungen nicht. Fang bei den Ältesten an. Nach dem Einrichten liegt eine Frageliste in `unterlagen/FAMILIENFRAGEN.md`. Der Agent macht dir daraus gern eine kurze Liste für eine bestimmte Person.

Gib ihm danach deine Notizen, so wie sie sind.

## 6. Zum ersten Mal ansehen
Schon mit Eltern und Großeltern lohnt sich ein Blick auf die Website: `Stammbaum öffnen.command` doppelklicken, unter Windows `Stammbaum oeffnen.bat`. Danach sucht der Agent weiter, und der Fächer wächst.
