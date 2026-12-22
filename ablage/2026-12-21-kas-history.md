FÜR DAS FENSTER

# KAS-Kursgeschichte ab Handelsbeginn, für Instagram am 25.12.

- Branch: daten/kas-history (kaspa-pulse)
- PR: an Ben, nicht selbst gemergt
- Dateien: `data/kas-history.json`, `scripts/kas_history_einmalig.py`, dieser Bericht

## Kurz
Die Reihe kommt von MEXC, KAS/USDT, Tagesschluss UTC. Sie geht vom 27.09.2022 bis 21.12.2026 und hat 1,547 Tage ohne Lücke. Verlängert am 22.12.2026 (bisher bis 16.12.2026, 1,542 Tage), die bisherigen Werte sind unverändert. Sie liegt in `data/kas-history.json` und ist für Muse fertig. Ben muss keine CSV laden.

## 1. Zwei Kandidaten

| Börse | Paar | erster Tag | Tage bis 21.12.2026 | fehlende Tage |
|---|---|---|---|---|
| MEXC | KAS/USDT | 27.09.2022 | 1,547 | 0 |
| Gate | KAS/USDT | 21.03.2023 | 1,372 | 0 |

- **Wahl:** MEXC beginnt knapp sechs Monate früher, deshalb ist MEXC die Quelle.
- **Abfrage:** Beide liefern ihre Tageskerzen öffentlich und ohne Schlüssel.
- **MEXC ohne Zeitraum:** Ohne Start- und Endzeit gibt MEXC nur die letzten 500 Tage zurück. Das Skript fragt deshalb in Fenstern von 500 Tagen ab dem 01.01.2022. Vor dem 27.09.2022 kommt nichts.
- **MEXC gegen Gate:** An 1,372 gemeinsamen Tagen weichen die beiden höchstens um 8.41 % ab, und das nur an einem Tag, dem 16.04.2023. Das war ein Absturztag:
  - MEXC fiel von 0.033678 auf 0.023812, Gate auf 0.025998.
  - Am Tag davor und danach liegen beide unter 0.3 % auseinander.
  - Es ist echte Bewegung zum Tagesschluss, kein Datenfehler.
- **Was fehlt:** Der Handel mit KAS begann schon früher in 2022, auf kleineren Börsen. Diese Monate deckt keiner der beiden Kandidaten ab. Andere Börsen habe ich nicht geprüft, jede wäre ein weiterer freizugebender Host gewesen. Im Diagramm sollte deshalb „from the MEXC listing on 27 september 2022“ stehen, nicht „since trading began“.

## 2. data/kas-history.json
- **Quelle im Klartext:** `"MEXC spot, pair KAS/USDT, daily close UTC, public candles without key"`, dazu Börse, Paar, Basis (Tagesschluss UTC) und Einheit (USDT per KAS).
- **Zeitraum:** Beginn 2022-09-27, Ende 2026-12-21, 1,547 Tage, 0 fehlend.
- **Reihe:** `series` als [Datum, Schluss]. Das Datum ist der UTC-Tag der Kerze, der Schluss ist der Kurs am Ende dieses Tages.
- **Ausgerechnet:**
  - höchster Tagesschluss 0.205605 am 31.07.2024;
  - tiefster Tagesschluss 0.001596 am 22.10.2022;
  - jüngster Wert 0.021076 am 21.12.2026.
- **Ausreißer:** Ich habe die größten Tagesbewegungen angesehen, sie sind plausibel. Die größte ist +39.4 % am 01.11.2022, bei Kursen um 0.002. Ein Schluss von null kommt nicht vor.

## 3. Gegenprobe mit Kraken
Verglichen habe ich 763 Tage vom 19.11.2024 bis 21.12.2026 mit `data/kas-candles.json` (Kraken, KAS/USD, Tagesschluss UTC).
- **Größte Abweichung:** 3.68 % am 02.01.2025, Kraken 0.1225 gegen MEXC 0.127009.
- **Mittel:** Im Mittel liegen die beiden 0.184 % auseinander. Nur 24 Tage liegen über 1 %.
- **Datumsbezug:** Er passt, beide Reihen meinen denselben UTC-Tag.
- **Unterschied:** USDT und USD sind nicht dasselbe, der Unterschied liegt im Bereich dieser Abweichungen.

## 4. Einmaliges Skript
`scripts/kas_history_einmalig.py` ist einmalig gedacht, ohne Workflow, Cron und Schlüssel.
- **Ohne Hostnamen:** Die Adressen der beiden Schnittstellen stehen nicht in der Datei, sie kommen beim Aufruf als Argument.
- **Aufruf:** `python3 scripts/kas_history_einmalig.py --mexc <klines-url> --gate <candlesticks-url> --bis 2026-12-21` (zuerst mit `--bis 2026-12-16`)
- **Ohne `--bis`:** Ohne diese Angabe nimmt es gestern (UTC). Die laufende Kerze von heute zählt nie.
- **Bei Lücken:** Hat die frühere Quelle eine Lücke, bricht das Skript ab und schreibt nichts.
- **Geprüft:** Keine Adresse, kein Hostname und kein Schlüssel in den neuen Dateien. Der Secret-Scan ist sauber.

## 5. Netzwerk
Aus dieser Sitzung waren die Börsen zunächst nicht erreichbar. Mit deiner Freigabe stehen die Kerzen-Schnittstellen von MEXC und Gate jetzt in der Netzwerkliste der Default-Umgebung. Sie werden nur für diesen Abruf gebraucht. Wenn du sie wieder entfernen willst, geht das unter den Umgebungseinstellungen.

## Offen bei dir
1. PR mergen.
2. Soll die Reihe bis zum 24.12. verlängert werden, startet ein weiterer Aufruf das Skript mit `--bis 2026-12-24`. Sag Bescheid, dann mache ich das am 25.12. früh.
