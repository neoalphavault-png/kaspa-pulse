# NU7 nach 30 Tagen, Entwurf PH-UR-2026-002 und methods-PR (Antworten Ben 1.12.2026)

**Kopf:**
- **Antworten:** Bens neun Antworten und die Punkte a bis e zu methods sind umgesetzt.
- **methods:** Ein kleiner PR an Ben, pulsehawk/methods#12.
- **Entwurf:** Der Follow-up-Bericht liegt mit Zahlen bis 30.11. 17:09 UTC als pulsehawk-site#108 bei Ben, vor der Frist Mi 2.12. 16:00.
- **Termine:** Die Endzahlen kommen am So 6.12. nach 02:34 UTC, der Wochenbericht 3 am Sa 5.12. bis 12:00.

<!-- discord -->
Follow-up zu NU7 als Entwurf bei Ben, Kennung PH-UR-2026-002. Nach der Aktivierung dauern 130 Bestätigungen üblich 54 min 4 s gegen 54 min 2 s gerechnet. Der Zuhörer zählt 293 verwaiste Blöcke nach der Aktivierung, Tiefe höchstens 1. Dazu ein kleiner methods-PR mit fünf Punkten. Endzahlen am So 6.12. Bericht berichte/2026-12-01-nu7-follow-up-entwurf.md
<!-- /discord -->

## Bens Antworten, umgesetzt

1. **Follow-up, kein v1.1:** Die Seite heißt „Zcash NU7 after 30 days, follow-up report“ und nennt die Definitionen von v1.0. Im Code ist das Fenster das neue Feld `window_h` der Konfiguration, der Standard bleibt 24 h und 72 h. Der Spezifikationstext und der Changelog sind unverändert.
2. **M3 und M4:** Die ersten 72 h sind aus PH-UR-2026-001 zitiert. Für 30 Tage gibt es die Zweige und die Tiefe aus dem Zuhörer, mit der Lücke vom 8.11. bis 12.11. Laut METHODS.md ist das PH-M-005 (stale blocks), nicht PH-M-004.
3. **M5:** Die Handschläge des Zuhörers sind die vierte Probe, mit PH-M-003 (Protokoll beim Handschlag). Der Zebra-Anteil ab 7.1.0 ist nicht im Bericht.
4. **130 Bestätigungen:** Die Seite sagt „source Bitpanda support page, read 23 November 2026“, ohne Wertung.
5. **erlang_cdf:** Teil von methods#12.
6. **Ende des Fensters:** 6.12. 02:34:02 UTC. Davor beginnt das Fenster am **7.10.** 02:34:02 UTC, nicht am 6.10. wie in meiner Gliederung, weil der Oktober 31 Tage hat.
7. **Verwaiste Blöcke vorher:** 453 Blöcke, 0 verwaist, mit Fenster und dem Satz, dass der Zeitraum kurz ist.
8. **Liste:** Die Seite ist englisch. `/reports/` führt PH-UR-2026-002 in derselben Liste, als Follow-up im Titel.
9. **Texte:** Am Mo 7.12. nur Faden 59124 und X. Die Zahlenliste dafür kommt am So 6.12. im Endzahlen-Bericht.

## methods, pulsehawk/methods#12 (Ben merged)

- **erlang_cdf:** jetzt stabil, mit Selbsttest für k = 130 (Median bei 25 s 3242 s). Gültig bis etwa k = 700.
- **`report_v1.py`:** Das Fenster `window_h` kommt aus der Konfiguration, mit neuen Selbsttests. Die veröffentlichten Ausgaben in `data/zcash-mainnet-nu7/expected/` entstehen unverändert.
- **(d) Prüfsumme:** Der Selbsttest der Köpfe bildet die Prüfsumme über die entpackte CSV, `SHA256SUMS` führt `*.csv`. Mit anders gepackten Bytes, wie bei zlib-ng, scheitert main mit deiner Meldung, der PR besteht. Dazu kommt das Feld `csv_unpacked_sha256`. `csv_sha256` behält seine Bedeutung, weil ein Skript in diesem Repo es liest.
- **(e) README:** je ein Block mit drei Befehlen für `headers/`, `bch_tempnet/` und `listener/`, alle ausgeführt.
- **(c):** „suggested by a reader“, ohne Namen.
- **(a) und (b):** Hier ist nichts zu ändern.
- **Prüfungen:** Alle Selbsttests bestehen, die Beispiele mit 19 von 19 und 42 von 42 sha256. Der Secret-Scan findet nichts.

## Entwurf, pulsehawk-site#108 (Ben merged)

- **Seite und CSV:** `/reports/zcash-nu7-30-days` mit `reports/zcash-nu7-30-days.csv` (100 Zeilen, je Zahl Fenster, Etikett, Methode, Datei, Commit und Stichzeit).
- **Rechnung:** M1, M2, M6 und M7 mit `report_v1.py` und dem 30-Tage-Fenster, die Wartezeit mit `conf_wait.py`, die Zuhörer mit `listener/evaluate_zcash.py`. Alle Werkzeuge laufen auf dem Stand von methods#12.
- **Ohne Repo-Namen:** Seite und CSV nennen den Namen unseres Daten-Repos nicht, nur Pfad und Commit.
- **Prüfungen:** `b2b_check` findet nichts in 28 Seiten, der Secret-Scan findet nichts.
- **Sicherung:** Die Rechenskripte liegen auf `wochenbericht/1-vorbereitung`, `scripts/nu7_30/`, Commit `0d236ecd`.

### Zahlen des Entwurfs (Köpfe bis 30.11. 17:09:16 UTC, Block 3.628.230)

| Zahl | Wert | Art | Datei | Commit | Fenster oder Stichzeit (UTC) |
|---|---|---|---|---|---|
| Abstände vor / nach | 34.397 / 84.826 | counted | `data/zcash-mainnet/koepfe.csv.gz` | `af8a4ae1` | vor 2026-10-07 02:37:02 bis 2026-11-06 02:33:21, nach 2026-11-06 02:34:02 bis 2026-11-30 17:08:27, Abruf 2026-11-30T17:09:16Z |
| Median vor / nach | 53,0 s / 17,0 s (gerechnet 52,0 s / 17,3 s) | counted, computed | wie oben | `af8a4ae1` | wie oben |
| 99 von 100 vor / nach | 347,0 s / 115,0 s (gerechnet 345,4 s / 115,1 s) | counted, computed | wie oben | `af8a4ae1` | wie oben |
| Längster Abstand vor / nach | 15 min 30 s / 4 min 28 s | counted | wie oben | `af8a4ae1` | wie oben |
| 1 Bestätigung nach, üblich / 9 von 10 / 99 von 100 | 17 s / 58 s / 1 min 55 s (gerechnet 17 s / 58 s / 1 min 55 s) | counted, computed | wie oben | `af8a4ae1` | nach |
| 1 Bestätigung vor, üblich / 9 von 10 / 99 von 100 | 53 s / 2 min 52 s / 5 min 47 s (gerechnet 52 s / 2 min 53 s / 5 min 45 s) | counted, computed | wie oben | `af8a4ae1` | vor |
| 3 Bestätigungen nach, üblich / 9 von 10 / 99 von 100 | 1 min 7 s / 2 min 13 s / 3 min 30 s (gerechnet 1 min 7 s / 2 min 13 s / 3 min 30 s) | counted, computed | wie oben | `af8a4ae1` | nach |
| 3 Bestätigungen vor, üblich / 9 von 10 / 99 von 100 | 3 min 21 s / 6 min 40 s / 10 min 52 s (gerechnet 3 min 21 s / 6 min 39 s / 10 min 30 s) | counted, computed | wie oben | `af8a4ae1` | vor |
| 6 Bestätigungen nach, üblich / 9 von 10 / 99 von 100 | 2 min 22 s / 3 min 52 s / 5 min 27 s (gerechnet 2 min 22 s / 3 min 52 s / 5 min 28 s) | counted, computed | wie oben | `af8a4ae1` | nach |
| 6 Bestätigungen vor, üblich / 9 von 10 / 99 von 100 | 7 min 5 s / 11 min 40 s / 17 min 11 s (gerechnet 7 min 5 s / 11 min 36 s / 16 min 23 s) | counted, computed | wie oben | `af8a4ae1` | vor |
| 130 Bestätigungen nach, üblich / 9 von 10 / 99 von 100 | 54 min 4 s / 1 h 0 min 7 s / 1 h 5 min 38 s (gerechnet 54 min 2 s / 1 h 0 min 20 s / 1 h 5 min 50 s) | counted, computed | wie oben | `af8a4ae1` | nach |
| 130 Bestätigungen vor, üblich / 9 von 10 / 99 von 100 | 2 h 42 min 58 s / 2 h 54 min 24 s / 3 h 3 min 55 s (gerechnet 2 h 42 min 5 s / 3 h 1 min 1 s / 3 h 17 min 29 s) | counted, computed | wie oben | `af8a4ae1` | vor |
| 130 Bestätigungen als Zahl einer Börse | 130, „source Bitpanda support page“, gelesen 23.11.2026 | source | - | - | - |
| Serie nu7, vor der Aktivierung, Kettenblöcke / verwaist | 453 / 0 | counted | `data/zcash-mainnet/lauscher-nu7/` | `3ba17a67` | 2026-11-05 17:02:19 bis 2026-11-08 15:30:05, 13 Läufe |
| Serie nu7, nach der Aktivierung, Kettenblöcke / verwaist | 8.609 / 52 | counted | `data/zcash-mainnet/lauscher-nu7/` | `3ba17a67` | 2026-11-05 17:02:19 bis 2026-11-08 15:30:05, 13 Läufe |
| Serie nu7, Zweige / größte Tiefe / ohne Kopf | 40 / 1 / 12 | counted | wie oben | `3ba17a67` | wie oben |
| Serie dauer, nach der Aktivierung, Kettenblöcke / verwaist | 61.121 / 241 | counted | `data/zcash-mainnet/lauscher-dauer/` | `a87aaa7f` | 2026-11-12 21:36:48 bis 2026-11-30 14:02:55, 79 Läufe |
| Serie dauer, Zweige / größte Tiefe / ohne Kopf | 219 / 1 / 22 | counted | wie oben | `a87aaa7f` | wie oben |
| Lücke zwischen den Serien | 102 h 6 min 43 s | counted | - | - | 2026-11-08 15:30:05 bis 2026-11-12 21:36:48 |
| M5 vierte Probe (Entwurf, letzter Lauf) | 0 von 25 unter 170190 | counted | `data/zcash-mainnet/lauscher-dauer/` | `a87aaa7f` | Lauf 2026-11-30T08:32:55Z bis 2026-11-30T14:02:55Z |
| M6 Zeit bis stabil / Anteil im Band | 3 h 36 min 56 s / 97,9 % | counted | `koepfe.csv.gz` | `af8a4ae1` | nach |
| M7 Kopfzeit minus Prognose | -416 s, im Band | computed | Konfiguration PH-UR-2026-001 | - | Prognose 4.11., Band 01:14:45 bis 04:07:28 |

## PR-Nummern

- pulsehawk/methods#12, methods, Ben merged
- pulsehawk-site#108, Follow-up PH-UR-2026-002 als Entwurf, Ben merged am Mo 7.12.
- dieser Bericht

## Offene Fragen an Ben

1. **Eingaben in methods:** PH-UR-2026-001 hat seine Eingaben in `data/zcash-mainnet-nu7/`. Sollen die Köpfe der 60 Tage und die Zusammenfassungen der Zuhörer für PH-UR-2026-002 genauso nach methods, als `data/zcash-mainnet-nu7-30d/`, als PR am So 6.12.? Dann zeigt „Reproduce this“ drei bestätigte Befehle. Sonst bleibt dort nur der Befehl zum Holen.
2. **Startseite:** Mit dem Merge wird PH-UR-2026-002 der neueste Bericht. Startseite und „See a sample report“ (cases/kaspa, launch-measurement, tps-verification) zeigen dann auf den Follow-up statt auf PH-UR-2026-001. Soll das so sein, oder sollen sie bei PH-UR-2026-001 bleiben?
3. **Vierte Probe M5:** Ich nehme den Zuhörer-Lauf, der 6.12. 02:34:02 UTC enthält. Ein Lauf dauert 5 h 30 min, die Handschläge verteilen sich darüber. v1.0 sagt für Proben „höchstens 1 h neben ihrem Zeitpunkt“. Soll ich nur die Handschläge in dieser Stunde zählen? Mein Vorschlag ist ja.

## Was Ben tun muss

- pulsehawk/methods#12 mergen, am besten vor So 6.12., damit die Endzahlen auf main rechnen.
- Die drei Fragen beantworten.
- pulsehawk-site#108 am Mo 7.12. mergen, nach den Endzahlen.
