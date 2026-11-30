# NU7 nach 30 Tagen, Zcash Mainnet, Gliederung und offene Fragen (Auftrag Ben 25.11.2026, Frist Mo 30.11. 12:00 Berlin)

**Kopf:** Gliederung des 30-Tage-Berichts, Bestand der Daten und neun Fragen an Ben. Die Daten reichen für alle bestellten Kennzahlen ohne neuen Lauf. Zwei Dinge brauchen vor dem Entwurf am Mi 2.12. eine Entscheidung. Erstens legt die Spezifikation v1.0 das Fenster auf 24 h vor und 72 h nach der Aktivierung fest (Frage 1). Zweitens hat das Werkzeug für die Wartezeit einen Fehler bei 130 Bestätigungen (Frage 5).

<!-- discord -->
NU7 nach 30 Tagen, die Gliederung liegt vor. Köpfe lückenlos ab 20.09., Zuhörer in zwei Serien mit einer Lücke vom 8.11. bis 12.11. Erste Probe nach der Aktivierung, 130 Bestätigungen dauern üblich 54 min 3 s gegen 54 min 2 s gerechnet. Neun Fragen an Ben, vor allem zum Fenster der Spezifikation. Entwurf am Mi 2.12. Bericht berichte/2026-11-30-nu7-30-tage-gliederung.md
<!-- /discord -->

## Bedarf und Zweck (von Ben, 25.11.)

- **Wer braucht das:** Wallets, Zahlungsabwickler, Börsen und Pools, die nach NU7 Bestätigungszahl und Wartezeit für Zcash neu setzen, dazu die Coinholder der Abstimmung über den Retro-Grant.
- **Beleg:** unsere öffentliche Zusage (Wochenbericht seit 22.11., 30-Tage-Bericht bis 7.12.), die Forenfäden 59035 und 59124, eine EU-Börse mit 130 Bestätigungen für Zcash (source, gelesen 23.11.).
- **Zahlungsbereitschaft:** unbelegt.
- **Zweck mit Datum:** Beleg für die Abstimmung über den Retro-Grant (17. bis 29.12.) und Grundlage für den ZCG-Antrag (Einreichung bis Fr 11.12.).

## Kennung und Ort

- **Kennung:** PH-UR-2026-002, die nächste freie Nummer. Im Repo der Seite stehen nur PH-UR-2026-001 und die Testkennungen PH-UR-2025-999 und PH-UR-2026-999.
- **Seite:** `/reports/zcash-nu7-30-days` mit CSV, Aufbau wie `/reports/zcash-nu7`. Der Bericht verweist auf PH-UR-2026-001 und umgekehrt.

## Fenster

- **Nach der Aktivierung:** ab Block 3.543.405 (Kopfzeit 6.11.2026 02:34:02 UTC) bis vor den ersten Block mit Kopfzeit ab 6.12.2026 02:34:02 UTC, also 30 × 24 h, nach Höhe geschnitten wie in v1.0.
- **Vor der Aktivierung:** die 30 Tage davor, ab dem ersten Block mit Kopfzeit ab 6.10.2026 02:34:02 UTC bis 3.543.404.
- **Erste Probe (Köpfe `messung/zcash-mainnet`, Spitze 3.624.395, nur zur Planung):**
  - Vorher 34.397 Abstände ab Block 3.509.008, Mittel 75,36 s.
  - Nachher bis heute 80.991 Abstände, Mittel 25,06 s.
  - Kein negativer Abstand in beiden Fenstern.

## Bestand der Daten

| Daten | Ort | Zeitraum (UTC) | Lücken |
|---|---|---|---|
| Köpfe | `data/zcash-mainnet/koepfe.csv.gz` auf `messung/zcash-mainnet` | ab Block 3.489.717 (20.09.) bis zum letzten Abruf | keine Höhe fehlt |
| Zuhörer, Serie „nu7“ | `data/zcash-mainnet/lauscher-nu7/`, 13 Läufe | 5.11. 17:02:19 bis 8.11. 15:30:05 | in der Serie keine |
| Zuhörer, Serie „dauer“ | `data/zcash-mainnet/lauscher-dauer/`, bisher 77 Läufe | ab 12.11. 21:36:48, läuft weiter | in der Serie keine |
| Lücke zwischen den Serien | | 8.11. 15:30:05 bis 12.11. 21:36:48, 4 Tage 6 h 6 min 43 s | |
| Wache (Spitzenwechsel, Kettenspaltung) | methods `data/zcash-mainnet-nu7/raw/wache-log.csv` | bis 9.11. 08:34:41 (Fenster zu) | 6.11. etwa 02:50 bis 08:11, DNS-Seeds vom Host nicht auflösbar (steht in PH-UR-2026-001) |
| Proben der Peers (M5) | PH-UR-2026-001 | Aktivierung, +24 h, +72 h | n = 28, 6, 8 |

Vor der Aktivierung deckt der Zuhörer nur 453 Kettenblöcke ab (5.11. 17:02 bis 6.11. 02:34). Ein Vergleich der verwaisten Blöcke über 30 Tage vorher ist darum nicht möglich. Der Bericht sagt das.

## Gliederung der Seite

1. **Kopf:** Kennung, Spezifikation, Fenster, Quellen mit Commit, Stichzeit, „How to cite“.
2. **Blockabstände vor und nach** (M1, M2): Median, Mittel, 90. und 99. Perzentil, Verteilung in Klassen, längster Abstand, Abstände über 5 × Ziel. Gezählt neben gerechnet (exponentiell bei 75 s vorher, 25 s nachher).
3. **Wartezeit für 1, 3, 6 und 130 Bestätigungen**, vor und nach: üblich, 9 von 10, 99 von 100, gezählt neben gerechnet (Erlang). Ohne Empfehlung für eine Bestätigungszahl. Erste Probe nachher (bis heute), 130 Bestätigungen, üblich / 9 von 10 / 99 von 100:
   - gezählt 54 min 3 s / 1 h 0 min 3 s / 1 h 5 min 41 s
   - gerechnet 54 min 2 s / 1 h 0 min 20 s / 1 h 5 min 50 s
4. **Verwaiste Blöcke** (untere Grenze): je Serie und zusammen, mit Fenster und Tiefe, Anteil je Woche. Die Lücke zwischen den Serien steht im Text.
5. **Spitzenwechsel und Kettenspaltung** (M3, M4): siehe Frage 2.
6. **Software der Peers** (M5): siehe Frage 3.
7. **Zeit bis stabil** (M6): Wert aus PH-UR-2026-001, mit Verweis, kein neuer Wert.
8. **Prognose gegen Gezähltes:**
   - M7, die Prognose vom 4.11. (02:40:58 UTC, Band 01:14:45 bis 04:07:28 UTC) gegen den Block um 02:34:02 UTC, 6 min 56 s früher.
   - Die gerechneten Werte nach der Aktivierung aus PH-UR-2026-001 (Median 17,3 s, 9 von 10 57,6 s, 99 von 100 115,1 s) gegen die 30 Tage.
9. **Lücken und Fehler mit Zeiten in UTC:**
   - der Hänger der Wache am 6.11.
   - die Lücke zwischen den Zuhörer-Serien
   - die verspäteten Tagesläufe der Köpfe
   - der Fehler der Auswertung, wenn die Kette vor dem Ende der Läufe abgerufen wird (in Wochenbericht 2 bemerkt und vermieden)
   - jeder weitere Fund bis 6.12.
10. **Was der Bericht nicht zeigt:**
    - ein Messpunkt, kein eigener Knoten
    - verwaiste Blöcke nur als untere Grenze
    - Kopfzeiten setzen die Miner
    - gleitende Fenster überlappen, ihre Perzentile sind keine unabhängigen Ziehungen
    - keine Transaktionen, Gebühren, Rechenleistung oder Miner
    - keine Empfehlung einer Bestätigungszahl
    - keine Aussage zu NU7.1 oder zum Dev Fund
11. **Methoden:** PH-M-001 (Köpfe), PH-M-004 und PH-M-005 (Zuhörer), PH-M-006 (Prognose), Link auf methods mit Commit.

**Je Zahl Datei, Commit und Stichzeit:** in der CSV mit den Spalten von v1 (`metric, key, value, unit, kind, method, window_from_utc, window_to_utc, n, source`), Art counted, source oder computed.

## Werkzeuge

- **`upgrade_report/report_v1.py`** (methods): rechnet M1, M2, M6 und M7, aber nur im festen Fenster 24 h und 72 h (Frage 1).
- **`tools/conf_wait.py`** (methods): Wartezeit für k Bestätigungen. Bei k = 130 bricht `erlang_cdf()` mit einem Überlauf ab, weil λ^i und i! einzeln gerechnet werden. Die Lösung ist eine schrittweise Summe wie in unseren Skripten, sie ergibt bei k = 1 bis 12 dieselben Werte (Frage 5).
- **`listener/evaluate_zcash.py`** (methods, PR 3): verwaiste Blöcke je Serie. Die Kette wird nach dem letzten Lauf abgerufen.

## Termine

- Mi 2.12. 16:00 Entwurf mit den Zahlen bis dahin, Seite als PR in pulsehawk-site (Ben merged)
- So 6.12. endgültige Zahlen nach Ablauf der 30 Tage (Zcash-Lauf von Hand nach 02:34 UTC)
- Mo 7.12. 12:00 fertig zum Merge, danach die Texte für Forum und X

## PR-Nummern

- dieser Bericht

## Offene Fragen an Ben

1. **Fenster und Spezifikation:** v1.0 legt das Fenster fest auf 24 h vor und 72 h nach der Aktivierung, in Text und Code (`BEFORE_H, AFTER_H = 24, 72`). Mein Vorschlag ist eine **v1.1** mit einem Fensterfeld in der Konfiguration. Der Standard bleibt 24 h und 72 h, PH-UR-2026-002 nennt 30 Tage. Dazu gehört eine Zeile im Changelog auf `/standard/upgrade-report/` und ein kleiner PR in methods. Die Alternative ist ein „Follow-up“ mit den Definitionen von v1.0 außerhalb der Spezifikation, so benannt. Welche Variante?
2. **M3 und M4:** Die Wache lief nur bis 9.11. Für 30 Tage gibt es Spitzenwechsel nur aus dem Zuhörer, als verwaiste Blöcke mit Tiefe (PH-M-004 und PH-M-005 statt PH-M-002). Vorschlag: M3 und M4 der ersten 72 h aus PH-UR-2026-001 zitieren, für 30 Tage die Zählung des Zuhörers mit der Lücke 8.11. bis 12.11. Einverstanden?
3. **M5:** Die drei Proben stehen in PH-UR-2026-001. Für +30 Tage kann ich ohne neuen Bau die Handschläge des Zuhörers zählen, Anteil unter dem Mindestprotokoll 170190. Soll das als vierte Probe hinein? Und soll der Anteil der Zebra-Verbindungen ab 7.1.0 in den Bericht, oder bleibt er wegen der Nähe zu NU7.1 im Wochenbericht?
4. **130 Bestätigungen:** Nennt der Bericht den Grund (eine EU-Börse veröffentlicht 130 Bestätigungen, source) oder steht 130 ohne Begründung neben 1, 3 und 6? Mein Vorschlag ist ohne Namen der Börse, mit dem Satz „a number an exchange publishes“.
5. **Fehler in `tools/conf_wait.py`:** Ein kleiner PR in methods, der nur `erlang_cdf()` stabil macht, mit Selbsttest für k = 130. Ben merged. Darf ich den bauen? Das ist eine Fehlerbehebung, kein neuer Bau.
6. **Ende des Fensters:** 6.12. 02:34:02 UTC, 30 × 24 h nach der Kopfzeit des Aktivierungsblocks. Richtig so, oder ganze Kalendertage bis 6.12. 00:00 UTC?
7. **Verwaiste Blöcke vorher:** Nur 453 Blöcke vor der Aktivierung haben Zuhörer-Daten. Zeigt der Bericht diese Zahl (0 verwaiste) mit Fenster, oder lässt er den Vorher-Vergleich bei verwaisten Blöcken weg?
8. **Sprache und Seiten:** Seite englisch wie PH-UR-2026-001, Bericht an dich deutsch. Soll `/reports/` den neuen Bericht in derselben Liste wie PH-UR-2026-001 führen?
9. **Texte am 7.12.:** Forum 59035 und 59124, dazu X. Soll 59035 einen eigenen Text bekommen, oder derselbe Text in beiden Fäden? Unsere Regel erlaubt dieselbe Zahl nur einmal je Plattform und Tag.

## Was Ben tun muss

- Die neun Fragen beantworten, am besten bis Di 1.12., damit der Entwurf am Mi 2.12. kommt.
