FÜR DAS FENSTER

# Entity X, Daten für das Video am Do 7.1.2027

- Gezählt am 22.12.2026 aus der Kaspa REST API, alle 828 Transaktionen der Adresse.
- Seitenabruf und Offset-Abruf liefern dieselben 828, das ist auch die Zahl, die die API selbst nennt. Alle 828 sind von der Kette angenommen.
- Zeiten in UTC, nach der Blockzeit.
- Je Transaktion zählt das Netto der Adresse, also was bei ihr ankam minus ihre eigenen Eingänge.
- Eine Einzahlung ist ein Netto über 1 KAS, ein Abgang ein Netto unter minus 1 KAS, wie in der Kostendatei.
- Keine Seite geändert, kein Workflow-Lauf nötig.
- Der aktuelle Kontostand laut API ist 0 KAS, die Summe aller 828 Netto-Beträge ergibt ebenfalls 0.

## 1. 12.12.2026, 7 oder 8 Transaktionen

**Beide Zahlen sind gezählt, sie zählen Verschiedenes. Fürs Video stimmt 7.**

| Zeit (UTC) | Was | KAS |
|---|---|---|
| 07:39:45.626 bis 07:39:46.466 | 7 Abgänge, die den ganzen Bestand leeren | 1,585,601,886.59 |
| 07:39:50 | 1 KAS kommt herein, 4 Sekunden später | +1.00 |
| 10:22:25 | dieses 1 KAS geht wieder hinaus, Abgang Nummer 8 | 1.00 |

- **Bestand und Gebühren:** Der Bestand vor dem ersten Abgang war 1,585,601,886.59 KAS. Bei den Empfängern kamen 1,585,601,885.94 KAS an, die Netzgebühren der 7 Transaktionen betrugen 0.65 KAS.
- **Woher die 8 kommt:** Die Seite zählt alle Abgänge des Tages, das sind 8. Zusammen sind es 1,585,601,887.59 KAS, gerundet 1,585,601,888.
  - Die Zahl stammt aus einer festen Konstante, die am 12.12. um 13:40 UTC in `scripts/cheat_sheet.py` eingetragen wurde (`BRUCH`, Kommentar „8 abgaenge, netto 1,585,601,888“).
  - Der Kommentar ist falsch, netto sind es 1,585,601,886.59. Das 1 KAS kam am selben Tag herein und ging wieder hinaus.
  - Von dort steht die Zahl in `data/whales-stand.json`, `entity-x.html` (Text, Meta-Beschreibungen, Schema) und `whales/index.html`.
- **Warum die Abgangsdatei 7 zählt:** `data/entity-x-outflows.json` zählt einen Abgang erst ab mehr als 1 KAS. Genau 1.00 KAS fällt dort unter Staub.
- **Fürs Video:**
  - 7 Transaktionen in 0.84 Sekunden;
  - zusammen 1,585,601,887 KAS (gerundet aus 1,585,601,886.59), der ganze Bestand;
  - danach 0 KAS.
  - Newsletter und Read vom 14.12. sagen schon 1,585,601,887.

**Korrekturvorschlag**, nicht umgesetzt, Ben entscheidet:
- **entity-x.html, Text:** „On 12 dec 2026 its whole balance of 1,585,601,887 KAS went out of it in 7 transactions within one second, and its balance after that day was 0 KAS, counted by Kaspa Pulse from the Kaspa REST API.“
- **entity-x.html, Meta und Schema:** „Entity X was the largest single Kaspa address until 12 dec 2026, when its whole balance of 1,585,601,887 KAS left it in 7 transactions within one second. Its deposits and every outflow, counted.“
- **whales/index.html:** „until 12 dec this was the address labelled entity x. that day its whole balance of 1,585,601,887 KAS went out of it in 7 transactions within one second.“
- **scripts/cheat_sheet.py:** `BRUCH` auf `"kas": 1585601887, "tx": 7` setzen und den Kommentar berichtigen. Danach erzeugt der nächste Lauf `data/whales-stand.json` neu.

## 2. Einzahlungen vollständig

**Vom 6.3.2024 bis 12.12.2026 07:39:45 UTC, vor dem ersten großen Abgang:**

| | Anzahl | KAS |
|---|---|---|
| Einzahlungen über 1 KAS | **357** | **1,669,013,686.93** |
| dazu Kleinsteingänge bis 1 KAS | 205 | 138.33 |
| alle Eingänge zusammen | 562 | 1,669,013,825.26 |

Die 357 und ihre Summe decken sich auf den Cent mit der Kostendatei.

**Danach, ab dem ersten großen Abgang:**
- **Eingänge:** 113 zusammen mit 125.77 KAS.
  - 4 davon liegen über 1 KAS, zusammen 116.66: 10.00 am 13.12., 100.16 am 13.12., 1.50 am 17.12. und 5.00 am 17.12.
  - 109 liegen bei höchstens 1 KAS, zusammen 9.11.
- **Weitergeleitet:** Alles davon ging in 114 kleinen Abgängen wieder hinaus, ebenfalls 125.77 KAS.
- **Letzte Bewegung:** 17.12.2026 um 03:59 UTC. Der Bestand ist seit Ende des 12.12. jeden Tag 0.

## 3. Anteil von Börsen an den Einzahlungen, neu gezählt

**Methode:** dieselbe wie in `data/entity-x-inflows.json`, jetzt über alle 357 Einzahlungen statt über 313.
- Der Netto-Zufluss wird anteilig auf die Absender verteilt.
- Die 60 größten Absender werden einzeln geprüft, bei den 25 größten wird ein Schritt zurückverfolgt.
- Als Börse zählt nur eine Wallet, die ein Block-Explorer als Börse beschriftet. Die Liste der Beschriftungen hat den Stand vom 3.8.2026.

| | KAS | Anteil |
|---|---|---|
| **von beschrifteten Börsen-Wallets, direkt oder über eine Zwischenadresse** | **1,465,756,898** | **87.82 %** |
| davon direkt | 1,457,041,043 | 87.30 % |
| davon über eine Zwischenadresse | 8,715,855 | 0.52 % |
| nicht gezählt, nur wahrscheinlich (Wallets mit über 5,000 Transaktionen, ohne Beschriftung) | 41,457,924 | 2.48 % |
| Rest (frische Wallets, unklar, kleine Absender ohne Einzelprüfung) | 161,798,865 | 9.69 % |

- **Zum Vergleich:** Am 21.9.2026 waren es 88.06 % von 1,577,117,541 KAS.
- **Ablauf:** 141 Absender, 0 fehlgeschlagene Abfragen. Zweimal musste die API wegen Drosselung abgewartet werden.

## 4. Tagesreihe des Bestands

Die Datei ist `ablage/2026-12-30-d1-entity-x-bestand.csv`.
- **Aufbau:** Spalten `datum,kas`, Bestand am Ende jedes UTC-Tages, zwei Stellen.
- **Zeitraum:** 6.3.2024 bis 13.12.2026, 1,013 Tage ohne Lücke.
- **Höchster Tagesendstand:** 1,591,673,677.78 KAS am 6.12.2026.
- **Vor dem Abgang:** Am 11.12.2026 waren es 1,585,601,886.59 KAS.
- **Danach:** am 12.12. und 13.12. 0.00.
- **Inhalt:** keine Adresse und keine Transaktions-ID in der Datei.

## 5. Die fünf Zahlen

| Aussage | Ergebnis |
|---|---|
| erste Einzahlung 6.72 KAS am 6.3.2024 | **bestätigt**, 10:42 UTC |
| größte Einzahlung 90,000,000 KAS am 11.3.2024 | **bestätigt**, genau 89,999,999.9999 KAS um 08:38 UTC, gerundet 90,000,000 |
| längste Zeit ohne Abgang 235 Tage, 19.9.2024 bis 12.5.2025 | **bestätigt**, 235.0 Tage |
| stärkster Monat Oktober 2025 mit 237,952,403 KAS | **bestätigt**, 237,952,402.77 KAS aus Einzahlungen über 1 KAS. Mit Kleinsteingängen wären es 237,952,411.27 KAS. Platz 2 ist März 2024 mit 146,702,252 KAS. |
| Abgänge vor dem 12.12.2026 zusammen 83,411,939 KAS | **bestätigt**, 83,411,938.67 KAS in 32 Abgängen. Kleinstabgänge gab es vorher keine. |

## Ablauf und Grenzen
- **Netzwerk:** Mit deiner Freigabe steht die Kaspa REST API seit heute in der Netzwerkliste der Default-Umgebung.
- **Kein Workflow:** Ein Workflow-Lauf war nicht nötig.
- **Rohdaten:** Rohdaten und Rechnung liegen nur im Arbeitsordner der Sitzung, nicht im Repo.
- **Inhalt des Berichts:** keine Adresse, keine Namen von Besitzern, Börsen oder Pools, kein Kurs und keine Deutung.
