# Das KI-Programm wechseln

Du kannst jederzeit von einem KI-Programm zum anderen wechseln, etwa von Claude Code zu Codex, und auch wieder zurück. Alles Wichtige liegt in diesem Ordner, nicht im Chat.

## Für dich
1. Sag dem bisherigen Agent: „Ich wechsle das Programm, mach alles für die Übergabe fertig.“
2. Sichere den ganzen Ordner.
3. Öffne im neuen Programm genau diesen Ordner und schreib:

   > Lies AGENTS.md, AGENT-WECHSELN.md und STAND.md. Mach die Leseprobe und zeig mir das Ergebnis. Danach machen wir weiter.

Lass nie zwei Programme gleichzeitig am Forschungsbuch arbeiten. Abwechseln geht.

## Für den Agent, der übergibt
- `STAND.md` auf den letzten Stand bringen: was als Nächstes dran ist, was auf den Nutzer wartet, was abgesprochen ist. Erledigtes streichen.
- Was nur im Chat steht oder in deinem eigenen Gedächtnis, dorthin schreiben. Wünsche des Nutzers gehören in `AGENTS.local.md`.
- Erlaubnisse für Webseiten mit Datum notieren und für welchen Agent sie gelten.
- Für die Leseprobe einen Eintrag in alter Schrift nennen, den der Nutzer schon bestätigt hat, mit Dateiname. Die richtige Lesung nicht danebenschreiben, sondern nur sagen, wo sie steht.

## Für den Agent, der übernimmt
1. Den Einstieg aus `AGENTS.md` machen. Prüfen, ob der Skill gefunden wird: `python3 werkzeuge/buch.py --wo`
2. **Leseprobe:** den genannten Eintrag selbst lesen und erst danach mit der bestätigten Lesung vergleichen. Dem Nutzer ehrlich sagen, wie gut es ging. Klappt es schlecht, keine eigenen Lesungen eintragen.
3. **Erlaubnisse gelten nicht von selbst für dich.** Das Forschungsbuch weiß nicht, welcher Agent fragt, und sagt vielleicht „erlaubt“. Den Nutzer fragen und seine Antwort in `STAND.md` festhalten.
