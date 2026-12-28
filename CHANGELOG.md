# Änderungen

Was sich für Nutzer geändert hat, das Neueste zuerst.

## Noch nicht veröffentlicht
- Der Assistent richtet den Einstieg nach deinem Ziel aus: einen Baum anfangen, eine GEDCOM-Datei übernehmen oder eine konkrete Familienfrage prüfen.
- Einstieg ohne Unterlagen: Eine Vorlage für Sprachnotizen hilft, aus Familienerinnerungen einen ersten Stammbaum und eine Suchliste aufzubauen.
- Kreis und Baum: Beruht eine Verbindung nur auf einer Vermutung, sind diese Person und alle dahinter gestrichelt umrandet. Die Farbe zeigt weiter, wie gut die Person selbst belegt ist. So bleiben auch unsichere Spuren sichtbar, ohne wie Tatsachen auszusehen.

## 1.6 (27.12.2026)
- Personenseite: Mehrere Bilder hintereinander in einer Lebensgeschichte erscheinen als Galerie, etwa die Werke eines Malers. Ein Klick öffnet sie groß, mit den Pfeiltasten geht es zum nächsten Bild.
- Kreis: Die Namen einer Generation laufen jetzt alle in dieselbe Richtung. Bisher standen einzelne quer oder andersherum. Das Buch-Zeichen ist kleiner und liegt nicht mehr auf dem Namen.
- Der Beruf steht jetzt auch in den kurzen Details einer Person. Berufe und andere Ereignisse ohne Ort werden angezeigt, bisher fehlten sie auf der Website.
- Stufen: Auch „Kirchenbücher“, „Taufeintrag“, „Heiratsbuch“ und ähnliche Angaben zählen jetzt als Dokument. Bisher standen solche Personen zu Unrecht auf „unsicher“. Steht „Vermutung“ dabei, bleibt es unsicher.
- Verlässlichere Suche: Bringt eine Suchmaske keinen Treffer, macht der Agent eine Gegenprobe mit einem Namen, der sicher drinsteht. Schwer lesbare Einträge, an denen eine Elternverbindung hängt, liest ein zweites Modell, ohne die Vermutung zu kennen. Beide Ideen stammen aus [Paper Trail](https://github.com/nachoiacovino/skills/tree/main/skills/paper-trail) von Nacho Iacovino.
- Aufgeräumt: Vorne stehen nur noch Kreis, Baum, Karte und Geschichten. Dokumente, Personen und Forschung liegen unter „Mehr“.
- Mit eingeschalteten Personenseiten sind die Details kurz, alles Weitere steht auf der ganzen Seite. Aus Listen und Dokumenten öffnet ein Klick auf eine Person gleich ihre Seite.
- Kreis und Baum zeigen drei Stufen statt sechs: sicher, laut Familie, unsicher. Die genaue Stufe steht bei der Person.
- Forschung: eingeklappt mit Anzahl, die doppelte Liste der Dokumente ist weg.
- Handy: Das Bild kommt zuerst, die Knöpfe passen in eine Zeile.
- Neuer Reiter „Geschichten“: eine Kachel für jeden, über den es mehr zu erzählen gibt als Geburt, Heirat und Tod, mit Bild, falls vorhanden. Nach Linie filterbar, dazu ein Knopf „Zufällige Geschichte“. Im Kreis und im Baum zeigt ein kleines Buch, wer eine Geschichte hat. Zu sehen, wenn die Personenseiten eingeschaltet sind.

## 1.5 (26.12.2026)
- Karte: Beim Vergrößern kommen jetzt mehr Einzelheiten dazu: genauere Küsten, Grenzen und Seen, viel mehr Flüsse und Orte ab etwa 1.500 Einwohnern. Fein ist Mitteleuropa. Sie funktioniert weiter ganz ohne Internet, die Datei wird dafür um einige MB größer. Grenzen sind kräftiger gezeichnet als Flüsse.
- Auf Wunsch hat jede Person eine eigene Seite wie in einem Lexikon: „Ganze Seite öffnen“ in den Details. Mit Bild, Lebensdaten, Stationen, Dokumenten und offenen Fragen. Dazu kann der Agent eine kurze Lebensgeschichte mit Fußnoten und Links schreiben und im Internet nach mehr suchen (`LEBENSGESCHICHTEN.md`). Das kostet mehr Guthaben und ist daher aus. Einschalten: `Personenseiten: ja` in `AGENTS.local.md`.
- Bildschirmfotos und Scans werden nicht mehr schräg verzerrt. Nur Handyfotos werden gerade gezogen. Bei schon vorhandenen Bildern (Mac): einmal `werkzeuge/mac/zuschneiden.sh` starten.
- Neue Stufe „Persönlich bekannt“: Was jemand aus erster Hand weiß, etwa über Eltern, Geschwister oder Großeltern, gilt jetzt als sicher und nicht mehr als „laut Familie“. Dabei steht, von wem das Wissen stammt. Der Agent legt dir eine Liste vor, eingetragen wird nach deinem Ja. „Laut Familie“ bleibt für Weitererzähltes und ist jetzt ein blauer Ring statt eines vollen Punktes.

## 1.4 (26.12.2026)
- Stammbaum: Die Linien zeigen jetzt mit Farbe und Strichart, wie sicher eine Verbindung ist, von „Dokument vorhanden“ (grün, durchgezogen) bis „Unsicher“ (orange, gepunktet). Die Erklärung steht darunter.
- Forschung: Balken zeigen je Generation, wie viele Vorfahren bekannt und wie gut sie belegt sind. Ein Klick auf eine Zeile zeigt, wer noch fehlt und wer noch kein Dokument hat.
- Details einer Person: Bei Vorfahren steht jetzt, wie sie mit der Ausgangsperson verbunden sind, Schritt für Schritt, und welcher Schritt am schwächsten belegt ist.

## 1.3.1 (26.12.2026)
- Behoben: Angaben mit einer Herkunft wie „Kirchenbuch, nur Index“ zählten fälschlich als „Dokument vorhanden“.

## 1.3 (26.12.2026)
- Neue Stufe „Im Register gefunden“: Steht jemand etwa bei FamilySearch in einem Register, das Bild dazu ist aber nur vor Ort zu sehen, gilt das nicht mehr als „unsicher“. Es zählt erst, wenn du den Fund bejaht hast. Fremde Stammbäume bleiben „unsicher“.
- Im Reiter „Forschung“ steht unter „Bilder nachholen“, welche Bilder noch fehlen und wo man sie sehen kann. Praktisch für den Besuch in einem Archiv oder FamilySearch-Center.

## 1.2.2 (26.12.2026)
- Quellensammlung: Tipps, wenn die Suche nicht weitergeht, etwa über Adressbücher, Paten und die Geschwister von Ausgewanderten.
- Quellensammlung: neue Seite für Italien, Irland, Großbritannien und die USA, falls eine Spur dorthin führt.

## 1.2.1 (25.12.2026)
- Urkunden und Familienstammbücher, die daheim liegen, zählen jetzt als „Dokument vorhanden“. Bisher stand bei solchen Personen manchmal „laut Familie“, obwohl das Papier gelesen und fotografiert war. Ahnenpässe bleiben „amtlich beglaubigt“.
- Das KI-Programm wechseln: Eine kurze Anleitung hilft, etwa von Claude Code zu Codex zu gehen und zurück. Der neue Agent macht zuerst eine Leseprobe.
- Der Agent geht jetzt von nah nach fern vor und legt neue Funde in kleinen Portionen mit Bild vor, statt sie anzusammeln. Möchtest du es anders, sag es ihm.
- Weniger Stolpersteine beim Eintragen von Heiraten und unsicheren Wörtern, dazu neue Lesetipps in der Quellensammlung.

## 1.2 (25.12.2026)
- Karte: Sie zeigt normalerweise nur die letzten 12 Generationen. Weiter zurück ist meist nur noch eine einzelne Linie bekannt, oft Adel, und die ließ die Familie überall in Europa zu Hause wirken. Unter „Generationen“ lassen sich alle zeigen, der Zeitstrahl richtet sich danach.
- Karte: Wer keinen eigenen Ort hat, steht jetzt blass beim Ort eines Kindes oder des Partners, immer als „vermutet“ gekennzeichnet. Im Forschungsbuch wird dabei nichts eingetragen.

## 1.1 (25.12.2026)
- Karte mit Zeitstrahl: Auf Knopfdruck („Jahre“) zeigt die Karte ruhig, wie viele Leute in welchem Jahr lebten, auch zum Abspielen. Bei langen Vorläufen startet der Zeitstrahl im Hauptbereich, ältere Jahre lassen sich links aufklappen.
- Sparen mit Unteragents: Auf Wunsch gibt der Agent große Fleißarbeit an ein günstigeres Modell weiter und prüft die Funde selbst. Er fragt dich einmal, wenn die erste große Aufgabe ansteht.
- Schärfere Vorschaubilder der Beispielfamilie in der Anleitung.

## 1.0 (25.12.2026)
Erste Version.
- Forschungsbuch, Ablage und Suchlisten, die jeder Agent über `AGENTS.md` bedienen kann
- Website mit Fächer, Stammbaum, Karte, Dokumenten und Jahresregler, offline in einer Datei
- Geführter Einstieg mit Fototipps und Fragen an die Familie
- Quellensammlung nach Regionen, mit Schwerpunkt Wien und Österreich
- Mehrere Väter oder Mütter: rechtliche, leibliche, Adoptiv-, Stief- und Pflegeeltern
- Datenschutzprüfung, damit keine Familiendaten auf GitHub landen
