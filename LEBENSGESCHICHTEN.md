# Lebensgeschichten schreiben und erweitern

Für Agents. Gilt nur, wenn in `AGENTS.local.md` steht: `Personenseiten: ja`. Dafür reicht ein günstigeres Modell, wenn es sich genau an diese Regeln hält. Der Text ergänzt nur, was die Website nicht von selbst zeigt: Daten, Familie, Stationen und Dokumente kommen aus dem Forschungsbuch.

## Was kommt wohin?
- **Lebensdaten und Verwandtschaft** (Namen, Geburt, Heirat, Tod, Eltern, Kinder) gehören ins Forschungsbuch, mit den strengen Regeln dort. Findet sich dazu im Internet etwas Neues: zuerst den Nutzer fragen.
- **Geschichten** (was jemand gemacht, gebaut oder erlebt hat) stehen nur auf der Personenseite, mit kurzer Quelle. Sie müssen plausibel sein, nicht bewiesen. Was nicht sicher ist, heißt im Text „wahrscheinlich“ oder „laut …“. Erfunden wird nichts.
- **`eigenes/FUNDE-INTERNET.md`** ist die Materialsammlung dahinter, mit Links und Einzelheiten.

## Aufgabe 1: Texte schreiben
1. `python3 werkzeuge/leben.py` zeigt, wer als Nächstes dran ist. Veraltetes geht vor.
2. `python3 werkzeuge/leben.py NUMMER` gibt das ganze Material zu einer Person aus, mit fertigen Zielen für Fußnoten und Links. Dort genannte Abschriften lesen, dazu die Funde zur Person in `eigenes/FUNDE-INTERNET.md`, falls es welche gibt. Sonst nichts durchsuchen.
3. `forschungsbuch/leben/NUMMER.md` schreiben, sonst nichts ändern.
4. Jeden Satz noch einmal mit dem Material vergleichen: Steht das wirklich dort? Sonst streichen.
5. Nach höchstens zehn Personen `python3 werkzeuge/leben.py --pruefen` und `python3 ansicht/bauen.py`, dann anhalten und die Texte dem Nutzer zeigen. Zu jeder Person in einem Satz: was unsicher war, was du weggelassen hast.
6. Hat der Nutzer einen Text gelesen und für gut befunden: Datum bei `gelesen` eintragen. Bis dahin steht auf der Seite „Entwurf“.

### Aufbau
```
---
person: Name wie im Forschungsbuch
stand: 2026-12-26
gelesen:
satz: Ein Satz, der das Leben zusammenfasst
namen: frühere oder andere Namen
---
![Bildunterschrift](familie/datei.jpg 4% 5% 51% 89%)

Er lernte bei seinem Vater [Karl](person:12) in [Linz](ort:O003).[^familie/datei.jpg] Nächste Aussage.[^Suche 123]

## Zwischenüberschrift
```
- `person` und `stand` sind Pflicht. `stand` ist der Tag, an dem der Text zuletzt mit dem Forschungsbuch verglichen wurde.
- **Reiter „Geschichten“:** Dort erscheint von selbst, wer mindestens 120 Wörter eigenen Text hat. Er ist für Leute, über die es etwas zu erzählen gibt, nicht für bloße Lebensdaten. Passt das im Einzelfall nicht, hilft `geschichte: ja` oder `geschichte: nein` in der Kopfzeile. Auf der Kachel steht der `satz`: Er soll neugierig machen und trotzdem stimmen.
- **Fußnoten:** eine Datei aus `VERZEICHNIS.md`, eine Suche oder ein kurzer Text, etwa `[^Nachruf in der Stadtzeitung, 3. Mai 1912, S. 4]`. Jede Aussage braucht eine.
- **Bilder:** Das erste steht oben im Kasten, weitere im Text. Zwei oder mehr hintereinander, je mit Leerzeile dazwischen, werden zur Galerie, etwa für Werke eines Malers oder Fotos eines Hauses. Die vier Prozentwerte (links, oben, rechts, unten) wählen einen Ausschnitt und können fehlen. Ohne Bild nimmt die Seite ein Dokument mit `portraet`, `selbstportraet`, `bildnis` oder `passfoto` im Dateinamen, wenn nur diese Person darauf steht.

### Links, die nicht kaputtgehen
- `[Text](person:12)` führt zu einer Person, `[Text](ort:O003)` auf die Karte. Immer die Nummer nehmen, nie den Namen: Wird jemand umbenannt, stimmt der Link weiter. Jede Person und jeden Ort nur beim ersten Mal verlinken.
- Zeigt eine Nummer ins Leere, bleibt auf der Seite der normale Text stehen, und `bauen.py` meldet es. Nummern in `orte.csv` nie neu vergeben.
- Verschobene Dateien findet die Seite am Dateinamen wieder. Umbenannte meldet sie.
- Passt der Name bei `person` nicht mehr zur Nummer, wird der Text nicht gezeigt.
- **Internet:** `[Text](https://…)` nur zum Erklären und nur auf dauerhafte Seiten, etwa Wikipedia. Woher eine Aussage über die Person stammt, steht als kurzer Text in der Fußnote: Verfasser, Titel, Jahr, Seite. So findet man die Quelle auch, wenn der Link verschwindet. Die Adresse steht in der Fundliste.
- Etwa zweimal im Jahr oder auf Wunsch: `python3 werkzeuge/leben.py --netz` findet tote Internetadressen.

### Stil
- Sachlich und einfach, wie in einem Lexikon. Kurze Sätze. Kein Forschungsweg („bei genauerem Lesen“), keine Wertungen.
- **Nichts erfinden, nichts ausschmücken.** Kein „vermutlich glücklich“, kein „wie damals üblich“ ohne Quelle. Wenig Material ergibt zwei Sätze, das ist gut so.
- Was im Material UNSICHER, VERMUTUNG oder „laut Familie“ heißt, im Text auch so nennen oder weglassen. Widersprüche nicht selbst auflösen, sondern melden.
- Das Besondere behalten: ein Beruf, ein Umzug, ein Satz aus einem Brief.
- **Krankheiten und NS-Zeit** gehören dazu, wenn eine Quelle sie nennt: sachlich, nur was dort steht, ohne Schlüsse über die Schuld oder Rolle der Person. Betrifft es Leute, deren Kinder noch leben könnten, vorher fragen.
- **Nur nach Rückfrage:** vielleicht Lebende. **Weglassen und dem Nutzer melden:** Verbrechen, uneheliche Kinder, Familienstreit.
- Vertrauliche Dokumente nie erwähnen, auch nicht in Fußnoten.

## Aufgabe 2: im Internet mehr herausfinden
Eigene Aufgabe, nur wenn der Nutzer sie will. Nie im selben Durchgang wie das Schreiben: erst finden und in die Liste schreiben, dann den Text erweitern.
1. Reihenfolge aus `python3 werkzeuge/leben.py --alle`, ohne die, die schon in `eigenes/FUNDE-INTERNET.md` stehen. Nur Verstorbene. Von Lebenden nie Name oder Daten in eine Suche eingeben.
2. Lohnt es sich? Zuerst Leute, die Spuren hinterlassen haben: Beamte, Pfarrer, Lehrer, Künstler, Unternehmer, Offiziere, Vereinsleute. Bei anderen eher nach Betrieb, Hof, Schiff oder Ort suchen.
3. **Freie Websuche, ohne den Skill `ancestor-helper`.** Er ist für Register gemacht und führt sonst wieder nur zu Geburt, Heirat und Tod. Gesucht wird, was jemand gemacht, geschaffen oder erlebt hat, was andere über ihn schrieben, dazu Bilder und das Umfeld. Kirchenbücher und fremde Stammbäume bleiben hier außen vor.
4. Was schon bekannt ist, zeigt `python3 werkzeuge/leben.py NUMMER`. Der suchende Agent schreibt nur in eine Liste, `eigenes/FUNDE-INTERNET.md`: Inhalt in eigenen Worten, Link, und wie sicher es dieselbe Person ist. Sperren nie umgehen, erlaubte Seiten stehen in `STAND.md`.
5. **Ist es wirklich dieselbe Person?** Der Name allein reicht nie. Es müssen mindestens zwei weitere Dinge passen, etwa Geburtsjahr und Beruf, oder Ort und Ehepartner. Sonst gilt es als unsicher.
6. Nach fünf Personen anhalten und die besten Funde zeigen.
7. Danach prüft ein starkes Modell die Funde an der Quelle und schreibt aus den guten die Personenseite. Ließ sich eine Quelle nicht öffnen, das dem Nutzer sagen. Betrifft ein Fund Lebensdaten oder Verwandtschaft, zuerst den Nutzer fragen, dann mit den Regeln des Skills ins Forschungsbuch eintragen.

Allgemeines zur Zeit (was ein Beruf bedeutete, was in einem Ort geschah) darf dazu, in ein, zwei Sätzen, mit eigener Quelle und klar getrennt von dem, was über die Person selbst bekannt ist.

## Aufteilen
- Ein Agent schreibt, ein anderer prüft Stichproben gegen das Material: bei den ersten zehn Texten alle, danach etwa jeden fünften. Findet er eine erfundene Aussage, die ganze Gruppe prüfen.
- Immer nur einer gleichzeitig arbeitet im selben Ordner.
