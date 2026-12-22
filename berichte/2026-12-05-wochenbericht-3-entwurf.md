# Dritter und letzter Wochenbericht zu Zcash, Entwurf (Frist Sa 5.12.2026 12:00 Berlin)

**Kopf:**
- **Stand:** Entwurf mit Zahlen aus unseren Datenbranches, Stichzeit Sa 5.12. 05:33 UTC.
- **Seite:** Sie liegt als PR in pulsehawk-site bei Ben (pulsehawk-site#109, Ben merged), Erscheinen So 6.12.
- **Lücken:** keine in beiden Zuhörern.
- **Zcash-Zuhörer:** Zwei Läufe der Zcash-Kette endeten rot, weil der Abruf der Kette nach dem Lauf scheiterte. Die Rohdaten sind gesichert, die Kette lief weiter.
- **Hinweis „letzter Wochenbericht“:** im Forumstext nur mit Bens Freigabe, dafür zwei Fassungen.

<!-- discord -->
Dritter und letzter Wochenbericht zu Zcash als Entwurf, die Seite liegt als PR in pulsehawk-site bei Ben. Zcash zählt 92 verwaiste Blöcke neben 27.064 Kettenblöcken. Auf Chipnet dauern 120 Blöcke üblich 1 h 59 min 0 s, 19,8 % der Blöcke tragen Difficulty 1. Beide Zuhörer ohne Lücke. Bericht berichte/2026-12-05-wochenbericht-3-entwurf.md
<!-- /discord -->

## Was anders ist als in Wochenbericht 2

- **Fenster:** Die Woche beginnt an den Stichzeiten von Wochenbericht 2.
  - Zcash: Köpfe ab 27.11. 05:31:38 UTC, Zuhörer ab Lauf s65. s65 begann 7 min 46 s vor dem Ende von s64.
  - Chipnet: Köpfe ab 27.11. 05:31:27 UTC, Zuhörer ab dem Neustart am 27.11. 05:36:39 UTC.
- **Zcash-Zuhörer:** ausgewertet mit methods `listener/evaluate_zcash.py` (PR 3) statt mit dem alten Skript.
  - Das alte Skript bricht ab, sobald ein Lauf nach der Spitze der Köpfe endet. Das ist der in PR 3 beschriebene Fehler, hier im Probelauf wieder aufgetreten.
  - Gerechnet ist gegen die Köpfe vom 5.12. 05:33 UTC, abgerufen nach dem letzten ausgewerteten Lauf.
- **BCH Mainnet:** Es gibt keine neue Zählung, #348 bleibt einmalig. Der Abschnitt entfällt auf Seite und in den Texten. `b2b_pages.py` lässt ihn jetzt weg, wenn die Daten fehlen. Seiten 1 und 2 bleiben bytegleich.
- **Fehler korrigiert:** Der Satz zur Überlappung nannte fest „weekly report 1“. Er nennt jetzt den Vorbericht nach seiner Nummer.
- **Zebra ab 7.1.0:** bleibt im Wochenbericht, wie entschieden.

## a) Zahlentabelle

| Zahl | Wert | Art | Datei | Commit | Stichzeit oder Fenster (UTC) |
|---|---|---|---|---|---|
| Zcash, Kettenblöcke beim Zuhörer | 27.064, davon 27.044 angekündigt gesehen | counted | `data/zcash-mainnet/lauscher-dauer/` Läufe s65 bis s99, ausgewertet mit methods `listener/evaluate_zcash.py` | `5fc1b8bd` | 2026-11-27 05:20:54 bis 2026-12-05 01:28:47 |
| Zcash, verwaiste Blöcke (untere Grenze) | 92 (0,34 %), davon 5 ohne Kopf, Tiefe höchstens 1 | counted | wie oben | `5fc1b8bd` | wie oben, Kette `149e46fb` |
| Zcash, Blockabstände | 27.630, Median 17 s, Mittel 25,02 s | counted | `data/zcash-mainnet/koepfe.csv.gz` | `149e46fb` | 2026-11-27 05:31:38 bis 2026-12-05 05:33:14, Abruf 2026-12-05T05:33:14Z |
| Zcash, Anteil über 75 s | 4,81 % | counted | wie oben | `149e46fb` | wie oben |
| Zcash, 1 Bestätigung, üblich / 9 von 10 / 99 von 100 | 17 s / 57 s / 1 min 54 s (ideale 25-s-Kette 17 s / 58 s / 1 min 55 s) | counted, computed | wie oben | `149e46fb` | wie oben |
| Zcash, 3 Bestätigungen, üblich / 9 von 10 / 99 von 100 | 1 min 7 s / 2 min 14 s / 3 min 28 s (ideale 25-s-Kette 1 min 7 s / 2 min 13 s / 3 min 30 s) | counted, computed | wie oben | `149e46fb` | wie oben |
| Zcash, 6 Bestätigungen, üblich / 9 von 10 / 99 von 100 | 2 min 22 s / 3 min 51 s / 5 min 25 s (ideale 25-s-Kette 2 min 22 s / 3 min 52 s / 5 min 28 s) | counted, computed | wie oben | `149e46fb` | wie oben |
| Zcash, Zebra-Verbindungen ab 7.1.0 | 678 von 824 (82,3 %), je Lauf 52,9 bis 100,0 % | counted | `data/zcash-mainnet/lauscher-dauer/s*-meta.json` | `5fc1b8bd` | Läufe s65 bis s99 |
| BCH Chipnet, Abstände der Woche | 11.915, Blöcke 349.140 bis 361.054, Median 48 s, Mittel 58,01 s | counted | `data/bch-chipnet/koepfe.csv.gz` | `fac223b4` | 2026-11-27 05:31:27 bis 2026-12-05 05:31:15, Abruf 2026-12-05T05:31:42Z |
| BCH Chipnet, Anteil Difficulty 1 | 19,8 % (2.355 Blöcke) | counted | wie oben | `fac223b4` | wie oben |
| BCH Chipnet, 1 Blöcke nach Ankunft, üblich / 9 von 10 / 99 von 100 | 49 s / 2 min 1 s / 2 min 20 s (Kopfzeit 48 s / 2 min 2 s / 2 min 20 s; 60-s-Ziel 42 s / 2 min 18 s / 4 min 36 s computed) | counted | `data/bch-chipnet/lauscher/bloecke.csv`, Kopfzeit aus `koepfe.csv.gz` | `cb2e5b61`, `fac223b4` | 2026-11-27 05:37:38 bis 2026-12-05 01:46:52, Blöcke 349.142 bis 360.818, 2 Höhen ohne Sichtung |
| BCH Chipnet, 3 Blöcke nach Ankunft, üblich / 9 von 10 / 99 von 100 | 2 min 51 s / 4 min 34 s / 6 min 4 s (Kopfzeit 2 min 51 s / 4 min 35 s / 6 min 5 s; 60-s-Ziel 2 min 40 s / 5 min 19 s / 8 min 24 s computed) | counted | `data/bch-chipnet/lauscher/bloecke.csv`, Kopfzeit aus `koepfe.csv.gz` | `cb2e5b61`, `fac223b4` | 2026-11-27 05:37:38 bis 2026-12-05 01:46:52, Blöcke 349.142 bis 360.818, 2 Höhen ohne Sichtung |
| BCH Chipnet, 6 Blöcke nach Ankunft, üblich / 9 von 10 / 99 von 100 | 5 min 48 s / 8 min 11 s / 10 min 24 s (Kopfzeit 5 min 49 s / 8 min 11 s / 10 min 24 s; 60-s-Ziel 5 min 40 s / 9 min 16 s / 13 min 6 s computed) | counted | `data/bch-chipnet/lauscher/bloecke.csv`, Kopfzeit aus `koepfe.csv.gz` | `cb2e5b61`, `fac223b4` | 2026-11-27 05:37:38 bis 2026-12-05 01:46:52, Blöcke 349.142 bis 360.818, 2 Höhen ohne Sichtung |
| BCH Chipnet, 12 Blöcke nach Ankunft, üblich / 9 von 10 / 99 von 100 | 11 min 44 s / 15 min 0 s / 18 min 6 s (Kopfzeit 11 min 43 s / 15 min 1 s / 18 min 4 s; 60-s-Ziel 11 min 40 s / 16 min 36 s / 21 min 29 s computed) | counted | `data/bch-chipnet/lauscher/bloecke.csv`, Kopfzeit aus `koepfe.csv.gz` | `cb2e5b61`, `fac223b4` | 2026-11-27 05:37:38 bis 2026-12-05 01:46:52, Blöcke 349.142 bis 360.818, 2 Höhen ohne Sichtung |
| BCH Chipnet, 120 Blöcke nach Ankunft, üblich / 9 von 10 / 99 von 100 | 1 h 59 min 0 s / 2 h 7 min 27 s / 2 h 18 min 13 s (Kopfzeit 1 h 59 min 2 s / 2 h 7 min 24 s / 2 h 18 min 8 s; 60-s-Ziel 1 h 59 min 40 s / 2 h 14 min 14 s / 2 h 26 min 57 s computed) | counted | `data/bch-chipnet/lauscher/bloecke.csv`, Kopfzeit aus `koepfe.csv.gz` | `cb2e5b61`, `fac223b4` | 2026-11-27 05:37:38 bis 2026-12-05 01:46:52, Blöcke 349.142 bis 360.818, 2 Höhen ohne Sichtung |

## Zuhörer und Läufe (UTC)

- **Zcash, Serie „dauer“ (35 Läufe diese Woche):** keine Lücke, die Läufe überlappen. Der Lauf vom 5.12. ab 01:20 UTC läuft gerade.
  - Zwei Läufe endeten rot: 1.12. ab 16:46 UTC und 4.12. ab 19:58 UTC.
  - Ursache war jedes Mal der Schritt „kette danach abrufen“. Die Peers lehnten den Abruf der Köpfe nach dem Lauf ab.
  - Die Rohdaten waren schon committet, und der Folgelauf startete pünktlich. Es gibt also keine Lücke, nur die Auswertung über alle Läufe fehlte in diesen zwei Läufen.
  - Meine Zahlen hier rechnen aus den Rohdaten selbst und sind nicht betroffen.
- **BCH Chipnet (35 Läufe diese Woche):** keine Lücke. Seit dem Merge von #360 und #361 am 28.11. ist keine Kette mehr abgebrochen. Der Lauf vom 5.12. ab 01:39 UTC läuft gerade.

## b) Seite auf pulsehawk.io

pulsehawk-site#109:
- `/weekly/2026-12-06`, gebaut aus `data/weekly/2026-12-06.json`.
- Die Textprüfung findet nichts in 28 Seiten. Ben merged.

## c) Forum Zcash 59124 (97 Wörter)

> Our third weekly count, 27 Nov 05:31 utc to 5 Dec 05:33 utc from our own headers. Of the intervals, 4.81 % ran longer than 75 s. Six confirmations came within 3 min 51 s in 9 of 10 cases and within 5 min 25 s in 99 of 100. Our listener counted 92 orphaned blocks next to 27,064 chain blocks, one vantage point, so read it as a lower bound. Of the Zebra connections our listener made, 82.3 % reported 7.1.0 or newer, connections and not distinct nodes. @dismad was the weekly line useful for you?

## c') Forum Zcash 59124, Fassung mit Hinweis auf den letzten Wochenbericht (107 Wörter)

> Our third weekly count, 27 Nov 05:31 utc to 5 Dec 05:33 utc from our own headers. Of the intervals, 4.81 % ran longer than 75 s. Six confirmations came within 3 min 51 s in 9 of 10 cases and within 5 min 25 s in 99 of 100. Our listener counted 92 orphaned blocks next to 27,064 chain blocks, one vantage point, so read it as a lower bound. Of the Zebra connections our listener made, 82.3 % reported 7.1.0 or newer, connections and not distinct nodes. This is our last weekly count for Zcash, and our 30 day follow-up on NU7 comes on Monday.

## d) Forum BCH 2173, Fassung mit 12 Blöcken (92 Wörter)

> Week three on chipnet with one minute blocks, by our own headers from 27 Nov 05:31 utc to 5 Dec 05:31 utc. Of these blocks, 19.8 % carry difficulty 1, a testnet rule absent on mainnet, and they are part of every wait. By first sighting at our listener, 27 Nov 05:37 utc to 5 Dec 01:46 utc, twelve blocks usually took 11 min 44 s, 9 of 10 times within 15 min 0 s and 99 of 100 times within 18 min 6 s. Our listener had no gap this week.

## d') Forum BCH 2173, Fassung mit 120 Blöcken (98 Wörter)

> Week three on chipnet with one minute blocks, by our own headers from 27 Nov 05:31 utc to 5 Dec 05:31 utc. Of these blocks, 19.8 % carry difficulty 1, a testnet rule absent on mainnet, and they are part of every wait. By first sighting at our listener, 27 Nov 05:37 utc to 5 Dec 01:46 utc, 120 blocks usually took 1 h 59 min 0 s, 9 of 10 times within 2 h 7 min 27 s and 99 of 100 times within 2 h 18 min 13 s. Our listener had no gap this week.

## e) X-Post @pulsehawkio (70 Wörter)

> Bitcoin Cash chipnet with one minute blocks, counted at our listener from 27 Nov to 5 Dec. A run of 120 blocks usually took 1 h 59 min 0 s, and an ideal 60 s chain gives 1 h 59 min 40 s, computed. Of the chipnet blocks, 19.8 % carry difficulty 1, a testnet rule, and they are part of every wait. Which window length do you plan around?

**Doppelte Zahlen:** Der Zcash-Text nennt bewusst weder den Median noch die übliche Wartezeit für 6 Bestätigungen und auch keine 130 Bestätigungen. So kann der Follow-up-Text am Mo 7.12. diese Zahlen über 30 Tage bringen, ohne eine Zahl aus dem Wochentext zu wiederholen.

## PR-Nummern

- pulsehawk-site#109, Wochenseite 3, Ben merged
- dieser Bericht

## Offene Fragen an Ben

1. **Forum 59124:** c oder c'? c' sagt, dass es der letzte Wochenbericht zu Zcash ist, und kündigt den Follow-up für Montag an.
2. **Forum 2173:** 12 oder 120 Blöcke? Auf der Seite stehen beide.
3. **Folgefehler:** Soll der Schritt „kette danach abrufen“ der Zcash-Kette beim Abruf wiederholen, so wie der Start des Folgelaufs? Das wäre eine Workflow-Änderung, also ein eigener PR an dich. Ohne die Änderung fehlt bei einem Fehler nur die Auswertung des Laufs, keine Daten.

## Was Ben tun muss

- pulsehawk-site#109 mergen, am besten am So 6.12. vor dem Posten.
- Die drei Fragen beantworten und die Texte posten.
