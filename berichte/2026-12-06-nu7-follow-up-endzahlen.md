# NU7 nach 30 Tagen, Endzahlen PH-UR-2026-002 (So 6.12.2026)

**Kopf:**
- **#108:** Die Endzahlen liegen in pulsehawk-site#108, neuer Kopf `d43048c`, fertig zum Merge am Mo 7.12. 12:00.
- **methods:** Gerechnet mit methods main `bab8f5a` (Merge von #12). Die Eingaben liegen als pulsehawk/methods#13 bei Ben.
- **Abweichung vom Plan:** Der Zuhörer-Lauf ab 5.12. 01:20 UTC wurde um 06:23 UTC von außen abgebrochen und hat seine Daten nicht gesichert. Danach startete kein Lauf mehr. Es fehlen 25 h 5 min Zuhörer-Daten am Ende des Fensters, und es gibt keine vierte Probe zu M5. Beides steht auf der Seite.
- **Neu:** Der Zcash-Zuhörer läuft seit 5.12. 06:23 UTC nicht mehr (Frage 1).

<!-- discord -->
NU7 nach 30 Tagen, die Endzahlen liegen bei Ben, fertig zum Merge am Montag. 130 Bestätigungen dauern üblich 54 min 4 s gegen 54 min 2 s gerechnet. Der Zcash-Zuhörer steht seit 5.12. 06:23 UTC, ein Lauf wurde von außen abgebrochen. Am Ende des Fensters fehlen 25 h Zuhörer-Daten, die vierte Probe entfällt. Bericht berichte/2026-12-06-nu7-follow-up-endzahlen.md
<!-- /discord -->

## Was gemacht wurde

1. **methods#12:** Ben hat ihn am 2.12. als Merge-Commit `bab8f5a` gemergt. Die Endzahlen sind auf einem Checkout von main gerechnet, die Seite nennt `bab8f5a`.
2. **Köpfe:** `zcash-mainnet.yml` per workflow_dispatch gestartet.
   - Der erste Versuch scheiterte, weil alle Peers den Abruf ablehnten („kein peer mehr erreichbar“).
   - Der eine erlaubte Neustart des fehlgeschlagenen Jobs gelang: Köpfe bis 3.647.817, Abruf 6.12. 09:09:26 UTC, Commit `36cf504a`.
   - Das Fenster ist vollständig. Der letzte Block im Fenster ist 3.646.878, mit Kopfzeit 6.12. 02:31:45 UTC.
3. **Zuhörer:** Lauf s100 (Start 5.12. 01:20 UTC) wurde am 5.12. um 06:23:39 UTC abgebrochen, im Schritt „zuhoeren“, vor dem Commit der Rohdaten und vor dem Start des Folgelaufs.
   - Kein Timeout (355 min), keine concurrency-Gruppe. Die API zeigt nicht, wer abgebrochen hat, im Log steht nur „The operation was canceled.“
   - Zur selben Zeit liefen die Chipnet-Läufe normal. Zwei entity-x-alert-Läufe am 4. und 5.12. sind ebenfalls als abgebrochen geführt, ausgelöst vom Konto.
   - **Folgen:** Die Serie „dauer“ endet mit s99 am 5.12. 01:28:47 UTC. Die vierte Probe (Handschläge in der Stunde um 6.12. 02:34:02 UTC) gibt es nicht. Die Seite sagt das so, ohne Ersatzwert.
4. **pulsehawk-site#108, neuer Kopf `d43048c`:**
   - Bens drei Punkte vom 2.12.: PH-M-004 ist aus „Methods used“ entfernt (auch in der CSV steht es nirgends). Die Wörter „Draft“, „Interim“, „follow“ und „latest run“ stehen nicht mehr auf der Seite. Der methods-Commit ist `bab8f5a`.
   - „Reproduce this“ zeigt drei bestätigte Befehle. Sie laufen, sobald methods#13 gemergt ist.
   - Neu sind der Satz zur Lücke am Ende des Fensters und der Satz „There is no probe at 30 days“. Der M3-Satz sagt jetzt „In its two series … with the gaps named below“ statt „Over the 30 days“.
   - Die CSV hat 101 Zeilen, die neue Zeile ist die Lücke am Ende.
   - Startseite und „See a sample report“ bleiben bei PH-UR-2026-001, die Seite von PH-UR-2026-001 verlinkt den Follow-up (seit 2.12. im PR).
   - **Prüfungen:** `b2b_check` 0 von 28 Seiten mit Funden, `report_waechter --pruefen zcash-nu7` ok, Secret-Scan staged und Baum ohne Fund. PR mergebar, beide Scans grün.
5. **pulsehawk/methods#13, `data/zcash-mainnet-nu7-30d/` (Ben merged):**
   - **Inhalt:** Köpfe beider Fenster, Konfiguration mit `window_h`, erwartete sha256, Wartezeiten, Zusammenfassungen der Zuhörer, README und SHA256SUMS.
   - **Befehle:** Die drei Befehle geben `sha256sum -c` OK. Die 40 Kennzahlen aus diesen Eingaben sind genau gleich wie auf der Seite.
   - **Datenfilter:** Der Datenfilter aus CONTRIBUTING.md gibt nichts aus. Die Clone-Zeile steht deshalb nur auf der Seite, nicht im README des Ordners.
   - **Prüfungen:** Selbsttests bestanden, Secret-Scan ohne Fund.

## Zahlentabelle (Endstand)

| Zahl | Wert | Art | Datei | Commit | Fenster oder Stichzeit (UTC) |
|---|---|---|---|---|---|
| Abstände vor / nach | 34.397 / 103.474 | counted | `data/zcash-mainnet/koepfe.csv.gz` | `36cf504a` | vor 2026-10-07 02:37:02 bis 2026-11-06 02:33:21 (Blöcke 3.509.008 bis 3.543.404), nach 2026-11-06 02:34:02 bis 2026-12-06 02:31:45 (Blöcke 3.543.405 bis 3.646.878), Abruf 2026-12-06T09:09:26Z |
| Median vor / nach | 53,0 s / 17,0 s (gerechnet 52,0 s / 17,3 s) | counted, computed | wie oben | `36cf504a` | wie oben |
| 9 von 10 vor / nach | 172,0 s / 57,0 s (gerechnet 172,7 s / 57,6 s) | counted, computed | wie oben | `36cf504a` | wie oben |
| 99 von 100 vor / nach | 347,0 s / 115,0 s (gerechnet 345,4 s / 115,1 s) | counted, computed | wie oben | `36cf504a` | wie oben |
| Mittel vor / nach | 75,36 s / 25,05 s | counted | wie oben | `36cf504a` | wie oben |
| Längster Abstand vor / nach | 15 min 30 s / 4 min 28 s | counted | wie oben | `36cf504a` | wie oben |
| Abstände über 5 × Ziel vor / nach | 234 / 672 (gerechnet 231,8 / 697,2) | counted, computed | wie oben | `36cf504a` | wie oben |
| 1 Bestätigung nach, üblich / 9 von 10 / 99 von 100 | 17 s / 57 s / 1 min 55 s (gerechnet 17 s / 58 s / 1 min 55 s) | counted, computed | wie oben | `36cf504a` | nach |
| 1 Bestätigung vor, üblich / 9 von 10 / 99 von 100 | 53 s / 2 min 52 s / 5 min 47 s (gerechnet 52 s / 2 min 53 s / 5 min 45 s) | counted, computed | wie oben | `36cf504a` | vor |
| 3 Bestätigungen nach, üblich / 9 von 10 / 99 von 100 | 1 min 7 s / 2 min 13 s / 3 min 29 s (gerechnet 1 min 7 s / 2 min 13 s / 3 min 30 s) | counted, computed | wie oben | `36cf504a` | nach |
| 3 Bestätigungen vor, üblich / 9 von 10 / 99 von 100 | 3 min 21 s / 6 min 40 s / 10 min 52 s (gerechnet 3 min 21 s / 6 min 39 s / 10 min 30 s) | counted, computed | wie oben | `36cf504a` | vor |
| 6 Bestätigungen nach, üblich / 9 von 10 / 99 von 100 | 2 min 22 s / 3 min 51 s / 5 min 26 s (gerechnet 2 min 22 s / 3 min 52 s / 5 min 28 s) | counted, computed | wie oben | `36cf504a` | nach |
| 6 Bestätigungen vor, üblich / 9 von 10 / 99 von 100 | 7 min 5 s / 11 min 40 s / 17 min 11 s (gerechnet 7 min 5 s / 11 min 36 s / 16 min 23 s) | counted, computed | wie oben | `36cf504a` | vor |
| 130 Bestätigungen nach, üblich / 9 von 10 / 99 von 100 | 54 min 4 s / 1 h 0 min 1 s / 1 h 5 min 25 s (gerechnet 54 min 2 s / 1 h 0 min 20 s / 1 h 5 min 50 s) | counted, computed | wie oben | `36cf504a` | nach |
| 130 Bestätigungen vor, üblich / 9 von 10 / 99 von 100 | 2 h 42 min 58 s / 2 h 54 min 24 s / 3 h 3 min 55 s (gerechnet 2 h 42 min 5 s / 3 h 1 min 1 s / 3 h 17 min 29 s) | counted, computed | wie oben | `36cf504a` | vor |
| 130 als Zahl einer Börse | „source Bitpanda support page“, gelesen 23.11.2026 | source | - | - | - |
| Serie nu7, vor der Aktivierung | 453 Kettenblöcke, 0 verwaist | counted | `data/zcash-mainnet/lauscher-nu7/` | `3ba17a67` | 2026-11-05 17:02:19 bis zur Aktivierung |
| Serie nu7, nach der Aktivierung | 8.609 Kettenblöcke, 52 verwaist, 12 ohne Kopf | counted | wie oben | `3ba17a67` | Aktivierung bis 2026-11-08 15:30:05, 13 Läufe |
| Serie dauer | 76.579 Kettenblöcke, 290 verwaist, 24 ohne Kopf | counted | `data/zcash-mainnet/lauscher-dauer/` | `5fc1b8bd` | 2026-11-12 21:36:48 bis 2026-12-05 01:28:47, 99 Läufe |
| Beide Serien nach der Aktivierung | 85.188 Kettenblöcke, 342 verwaist (0,4 %), Zweige 306, Tiefe höchstens 1 | counted | wie oben | `3ba17a67`, `5fc1b8bd` | ohne die Lücken |
| Lücke zwischen den Serien | 102 h 6 min 43 s | counted | - | - | 2026-11-08 15:30:05 bis 2026-11-12 21:36:48 |
| Lücke am Ende des Fensters | 25 h 5 min 15 s | counted | - | - | 2026-12-05 01:28:47 bis 2026-12-06 02:34:02 |
| M5 vierte Probe | keine Probe, kein Zuhörer in der Stunde | counted | - | - | 2026-12-06 02:04:02 bis 2026-12-06 03:04:02 |
| M6 Zeit bis stabil / Anteil im Band | 3 h 36 min 56 s / 98,1 % | counted | `koepfe.csv.gz` | `36cf504a` | nach |
| M7 Kopfzeit minus Prognose | -416 s, im Band | computed | Konfiguration PH-UR-2026-001 | - | Prognose 4.11. 02:40:58, Band 01:14:45 bis 04:07:28 |

## Zahlen für die Texte am Mo 7.12. (Forum 59124 und X)

Diese Zahlen standen nicht im Wochentext vom 6.12. Der Wochentext nannte 4,81 % über 75 s, 6 Bestätigungen in 9 von 10 und 99 von 100, 92 verwaiste Blöcke und den Zebra-Anteil.

- **Fenster:** 30 × 24 h vor und nach der Kopfzeit des Aktivierungsblocks 3.543.405 (6.11.2026 02:34:02 UTC), nach Höhe geschnitten. Vorher 7.10. 02:37:02 bis 6.11. 02:33:21 UTC, nachher 6.11. 02:34:02 bis 6.12. 02:31:45 UTC.
- **Median Blockabstand:** vorher 53,0 s, nachher 17,0 s, counted. Gerechnet nachher 17,3 s, computed.
- **130 Bestätigungen nachher:** üblich 54 min 4 s counted gegen 54 min 2 s computed. 9 von 10 innerhalb 1 h 0 min 1 s gegen 1 h 0 min 20 s. Die 130 als „source Bitpanda support page“.
- **130 Bestätigungen vorher:** üblich 2 h 42 min 58 s, counted.
- **Verwaiste Blöcke nachher, beide Serien:** 342 neben 85.188 Kettenblöcken, Tiefe höchstens 1, counted, untere Grenze, ohne die zwei Lücken.
- **Prognose:** Der Aktivierungsblock kam 6 min 56 s vor unserer Prognose vom 4.11. und im Band, computed.
- **Keine Empfehlung:** keine Empfehlung für eine Bestätigungszahl, keine Position zu NU7.1 oder zum Dev Fund.

## PR-Nummern

- pulsehawk-site#108, Follow-up PH-UR-2026-002, Endzahlen, Ben merged am Mo 7.12.
- pulsehawk/methods#13, Eingaben, Ben merged
- dieser Bericht

## Offene Fragen an Ben

1. **Zcash-Zuhörer neu starten?** Die Serie „dauer“ ist bis 31.1.2027 eingestellt, steht aber seit 5.12. 06:23 UTC. Mit Wochenbericht 3 endet die Zcash-Berichterstattung. Soll ich die Kette per workflow_dispatch neu starten (ohne Workflow-Änderung), oder bleibt sie aus? Ich habe sie nicht neu gestartet.
2. **Wer hat abgebrochen?** Hast du den Lauf am 5.12. um 06:23 UTC abgebrochen, oder ist das ein Abbruch von GitHub? Hat ihn sonst niemand abgebrochen, wäre ein Abbruch, der die Rohdaten nicht sichert, ein Grund für einen Schritt mit `if: always()` vor dem Commit. Das wäre eine Workflow-Änderung, also ein eigener PR an dich.
3. **Peers lehnen ab:** Dreimal in einer Woche lehnten alle Zcash-Peers den Abruf der Köpfe ab (1.12., 4.12., 6.12.), jedes Mal half ein späterer Versuch. Soll der Abruf in `zcash-mainnet.yml` wiederholen wie der Start des Folgelaufs? Das ist dieselbe Frage wie Frage 3 im Bericht zu Wochenbericht 3, nur für den Tageslauf.

## Was Ben tun muss

- pulsehawk/methods#13 und pulsehawk-site#108 am Mo 7.12. mergen, methods#13 zuerst, damit die Befehle unter „Reproduce this“ sofort laufen.
- Die drei Fragen beantworten.
