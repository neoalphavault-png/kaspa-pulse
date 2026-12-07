# NU7 nach 30 Tagen, Texte und Stand zum Merge (Mo 7.12.2026)

**Kopf:**
- **#108:** pulsehawk-site#108 ist mergebar, beide Scans sind grün, neuer Kopf `eb5e682`. pulsehawk/methods#13 ist offen. Ben merged, methods#13 zuerst.
- **Texte:** Die Texte für Forum 59124 und X stehen unten, nichts in 59035.
- **Abnahme:** Die Abnahme auf pulsehawk.io steht im Nachtrag unten, sie ist bestanden.

<!-- discord -->
NU7 nach 30 Tagen, PH-UR-2026-002 ist fertig zum Merge. Neuer Kopf von pulsehawk-site 108 ist eb5e682, mergebar, Scans grün. Die Texte für Forum 59124 und X stehen im Bericht. Die Abnahme auf der Seite folgt nach dem Merge. Bericht berichte/2026-12-07-nu7-follow-up-texte.md
<!-- /discord -->

## Stand der PRs

- **pulsehawk/methods#13** (Eingaben): offen, wartet auf Ben.
- **pulsehawk-site#108** (Follow-up): mergebar, Scans grün, Kopf `eb5e682` (vorher `d43048c`).
  - **Warum ein neuer Kopf:** Nach dem Merge von #109 (Wochenbericht 3) habe ich main in den Branch gemischt (Merge-Commit, kein Rebase) und neu gebaut.
  - **Grund:** Mit PH-UR-2026-002 (veröffentlicht 7.12.) zählt die Seite wieder als frisch. Ohne Neubau hätte die Startseite nach Bens Merge die zeitlose Fassung behalten, die ein Neubau nicht mehr erzeugt.
  - **Startseite nach dem Neubau:** Sie zeigt wieder die Kopfzahl von PH-UR-2026-001 und die Messkacheln, wie vor dem 30.11. Sie bleibt bei PH-UR-2026-001, wie entschieden.
  - **Prüfungen:** `b2b_check` 0 von 29 Seiten mit Funden, `report_waechter --pruefen zcash-nu7` ok, Secret-Scan ohne Fund. Ein zweiter Bau ändert nichts.
  - Der Merge-Versuch auf main hatte vorher keinen Konflikt gezeigt.

## Texte zum Posten (nach dem Merge)

Nur Zahlen aus dem Abschnitt „Zahlen für die Texte“ im Bericht vom 6.12. Keine Zahl aus dem Wochentext vom 6.12., keine Empfehlung einer Bestätigungszahl, keine Position zu NU7.1 oder zum Dev Fund, kein Zebra-Anteil. Die Texte nennen keine URL. Ben kann den Link auf `/reports/zcash-nu7-30-days` beim Posten anhängen.

### Forum Zcash 59124 (109 Wörter)

> Our 30 day follow-up on NU7 is published as report PH-UR-2026-002, counted from our own headers over 30 days on each side of the activation block. The median block interval went from 53.0 s to 17.0 s, against 17.3 s computed for the 25 s target. We list 130 confirmations because an exchange publishes that number (source Bitpanda support page). After activation 130 blocks usually took 54 min 4 s against 54 min 2 s computed, and in the 30 days before activation 2 h 42 min 58 s. Our listener counted 342 orphaned blocks next to 85,188 chain blocks, a lower bound, and the report names its gaps.

### X-Post @pulsehawkio (72 Wörter)

> Zcash 30 days after NU7, counted from our own headers. A run of 130 blocks usually took 54 min 4 s, and the 25 s target gives 54 min 2 s, computed. In the 30 days before activation the same 130 blocks usually took 2 h 42 min 58 s. We list 130 because an exchange publishes that number for Zcash. The full follow-up report PH-UR-2026-002 names every window and every gap.

| Zahl im Text | Wert | Art | Fenster |
|---|---|---|---|
| Median Blockabstand vorher / nachher | 53,0 s / 17,0 s | counted | 7.10. 02:37:02 bis 6.11. 02:33:21 UTC / 6.11. 02:34:02 bis 6.12. 02:31:45 UTC |
| Median nachher, gerechnet | 17,3 s | computed | 25-s-Ziel |
| 130 Bestätigungen nachher / gerechnet | 54 min 4 s / 54 min 2 s | counted / computed | nachher |
| 130 Bestätigungen vorher | 2 h 42 min 58 s | counted | vorher |
| 130 als Zahl einer Börse | Bitpanda support page, gelesen 23.11.2026 | source | - |
| Verwaiste Blöcke nachher | 342 neben 85.188 Kettenblöcken | counted, untere Grenze | beide Zuhörer-Serien ohne die Lücken |

## Nachtrag 7.12.2026 11:50 UTC, Abnahme auf pulsehawk.io

- **Merges:** Ben hat pulsehawk/methods#13 um 08:41:01 UTC gemergt (Merge-Commit `eb3fb6a`) und pulsehawk-site#108 um 08:41:20 UTC (Kopf `eb5e682`, Merge-Commit `64315c3`).
- **Live abgerufen:** `/reports/zcash-nu7-30-days`, `/reports/`, die Startseite, `/reports/zcash-nu7`, die CSV und `/cases/kaspa`. Alle antworten mit 200.
- **Follow-up-Seite:**
  - Kennung PH-UR-2026-002, Endzahlen wie im Bericht vom 6.12.: Median 53,0 s und 17,0 s (gerechnet 17,3 s), 130 Bestätigungen nachher 54 min 4 s gegen 54 min 2 s gerechnet, vorher 2 h 42 min 58 s.
  - Bitpanda als Quelle, 342 verwaiste neben 85.188 Kettenblöcken.
  - Lücke am Ende 25 h 5 min 15 s, „There is no probe at 30 days“, methods-Commit `bab8f5a`.
  - Kein „Draft“, „Interim“, „latest run“ und kein PH-M-004.
- **CSV:** Die live ausgelieferte CSV hat die sha256 `18996993ed66c559…`. Das ist derselbe Wert wie in `data/reports.json` und wie die Datei auf main.
- **Reproduce this:** Die drei bestätigten Befehle stehen auf der Seite. Frisch ausgeführt gegen einen neuen Klon von methods (main `eb3fb6a`) geben sie für beide Dateien „OK“.
- **Startseite:** Startseite und „See a sample report“ (geprüft auf `/cases/kaspa`) zeigen auf `/reports/zcash-nu7`, also PH-UR-2026-001. Die Seite von PH-UR-2026-001 verlinkt den Follow-up.
- **`/reports/`:** führt PH-UR-2026-002 als neuesten Eintrag, als Follow-up gekennzeichnet.
- **Ergebnis:** Die Abnahme ist bestanden. Die zwei Texte (Forum 59124 und X) können gepostet werden.

## PR-Nummern

- pulsehawk/methods#13, Ben merged
- pulsehawk-site#108, Ben merged
- dieser Bericht

## Offene Fragen an Ben

1. Keine neue.

## Was Ben tun muss

- methods#13 mergen, danach pulsehawk-site#108 (Kopf `eb5e682`).
- Die zwei Texte posten, wenn die Seite online ist.
