# Italien, Irland, Großbritannien und USA

Nur lesen, wenn eine Spur dorthin führt, etwa bei Ausgewanderten. Selbst geforscht hat damit hier noch niemand. Die Angaben stammen aus den [genealogy-agent-skills](https://github.com/ItIsCuthNotCup/genealogy-agent-skills) von Jacob Cuthbertson, ob die Seiten erreichbar sind, wurde im Dezember 2026 geprüft. Südtirol steht in [oesterreich.md](oesterreich.md).

## Italien, vor allem der Süden
| Quelle | Was | Zugang | Stand |
|---|---|---|---|
| [Antenati](https://antenati.cultura.gov.it) | Zivilstandsregister der Staatsarchive | frei | nachgeschlagen, 12/2026, beim Prüfen für Programme gesperrt, im Browser öffnen |
| [Staatsarchiv Salerno](https://assa.cultura.gov.it/vistadb/listeleva.php) | Musterungslisten (Liste di Leva) | frei | nachgeschlagen, 12/2026 |
| [Staatsarchiv Cosenza](https://postercosenza.cultura.gov.it/ricerca-anagrafica/) | Personensuche, auch Musterungslisten | frei | nachgeschlagen, 12/2026 |
| [Staatsarchiv Messina](https://asmessina.cultura.gov.it) | Militärregister als PDF | frei | nachgeschlagen, 12/2026, genaue Seite nicht gefunden, dort suchen |
| [Cognomix](https://www.cognomix.it/mappe-dei-cognomi-italiani/) | heutige Verbreitung von Familiennamen | frei | nachgeschlagen, 12/2026 |
| [Italian Parish Records](https://www.italianparishrecords.org/) | von Freiwilligen erfasste Register | frei | nachgeschlagen, 12/2026 |

- **Musterungslisten** nennen Geburtsdatum, Geburtsort und beide Eltern, aber nur bei Männern. Für eine Frau daher ihre Brüder suchen.
- **Herkunftsort unbekannt?** Die Verbreitung der Namen von Mann und Frau vergleichen. Das gibt Orte zum Nachsehen, keinen Beleg.
- Gemeinden wurden umbenannt und geteilt. Immer prüfen, wie der Ort damals hieß und wozu er gehörte.

## Irland, Nordirland und Großbritannien
| Quelle | Was | Zugang | Stand |
|---|---|---|---|
| [PRONI Will Calendars](https://apps.proni.gov.uk/WillsCalendar_IE/WillsSearch.aspx) | Verzeichnis der Testamente in Nordirland, 1858 bis 1965 | frei | nachgeschlagen, 12/2026 |
| [Registry of Deeds Index](https://irishdeedsindex.net/search/index.php) | irische Grundstücks- und Eheverträge, 1708 bis 1929 | frei | nachgeschlagen, 12/2026 |
| [Historic Graves](https://historicgraves.com/) | irische Grabinschriften | frei | nachgeschlagen, 12/2026 |
| [IGP](https://www.igp-web.com) | Abschriften von Kirchenbüchern und Listen, nach Grafschaft | frei | nachgeschlagen, 12/2026 |
| [The Gazette](https://www.thegazette.co.uk) | Amtsblätter von London, Edinburgh und Belfast ab 1665, mit Nachlassaufrufen | frei | nachgeschlagen, 12/2026 |

- 1922 verbrannten in Dublin viele Volkszählungen und Testamente. Die Registry of Deeds blieb erhalten.
- Entscheidend ist das Townland, die kleinste Ortseinheit, nicht nur die Grafschaft.

## USA
| Quelle | Was | Zugang | Stand |
|---|---|---|---|
| [Volkszählung 1950](https://1950census.archives.gov) | Namen, Alter, Beruf, Adresse, mit Bildern | frei | nachgeschlagen, 12/2026 |

- **Zuerst in den USA suchen, dann in der alten Heimat:** Volkszählungen, Einbürgerung, Schiffslisten, Musterungskarten, Heirats- und Sterbeurkunden. Vieles davon liegt bei [FamilySearch](https://www.familysearch.org).
- **Alle ausgewanderten Geschwister** mitsuchen. Wer später starb, hat oft ausführlichere Papiere.
- **Namen wurden angepasst**, etwa Hübner zu Heebner oder Rittinghausen zu Rittenhouse. ä, ö und ü werden zu a, o, u, e oder i.
- Automatisch erkannte Namen immer am Bild prüfen.

## Fertige Suchskripte
Die [genealogy-agent-skills](https://github.com/ItIsCuthNotCup/genealogy-agent-skills) (Apache 2.0) enthalten Python-Skripte für mehrere dieser Quellen: `italian-state-archives-genealogy`, `ulster-scots-genealogy`, `us-vital-census-bridge` und `open-archives-and-books` (The Gazette). Hier nicht ausprobiert. Erst holen, wenn man sie braucht, und vorher den Code ansehen.
