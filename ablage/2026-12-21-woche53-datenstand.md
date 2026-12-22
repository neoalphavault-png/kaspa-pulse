FÜR DAS FENSTER

Frage: „Kaspa Broke down. Then It Did Something Bitcoin Didn't.“ → Erklärer 31.12.: Hat Kaspa 2026 gegen Bitcoin gewonnen, in Sats gerechnet?
Suchbegriff: „kaspa coin“ 8.726 (Konkurrenz 14) für die Weekly 28.12., „kaspa crypto“ 8.876 (Konkurrenz 17) für den Erklärer 31.12.; „kaspa“ 162.687; Suchfrage „how to mine kaspa“ 4.817 (Konkurrenz 26) für den Short Mi 30.12.
Ausreißer 1: „KASPA Miners LEAVING? | Future OUTLOOK“ (The Crypto Channel, 9,4x, 11.12.); nicht genommen, die Miner-Frage lief in der Weekly 14.12.
Ausreißer 2: „Why Patient Degens Still Watch Kaspa“ (The Crypto Lunatic, 8,4x, 16.12.)
Ausreißer 3: „Kaspa Broke down. Then It Did Something Bitcoin Didn't.“ (Crypto Trading, 3,3x, 1,9K Aufrufe, 09.12.); daraus das Thema für den Erklärer
Guthaben: 762 → 742 vidIQ-Credits (20 verbraucht, Budget 20; heute nichts verbraucht)

Stand: Mo 21.12.2026, Lieferung der W53-Skripte mit Datenstand So 20.12.2026.

## Head

- pulse-studio `claude/vigilant-dirac-nw7b8p` @ `754bf4b` (gepusht, mit den Antworten vom 21.12.)
- kaspa-pulse main @ `f4bd881` (Datenquelle; Kerzen bis 20.12.2026, Stand 21.12. 06:10 utc)

## Branch

- Skripte: pulse-studio `claude/vigilant-dirac-nw7b8p`
- Dieser Bericht: kaspa-pulse `claude/ablage-erklaerer-und-weekly-render`. Neu von main angelegt, weil die Berichte vom 18.12. und vom 20.12. schon in main sind und der Branch gelöscht war.

## Ergebnis

- `zahlen.py --stichtag 2026-12-20`, `kp/shorts/2026-w53/bauen.py` und `skripte_bauen.py` sind gelaufen. **0 Befunde, kein HINWEIS**, alle Assertions grün.
- Lieferung: `kw/2026-12-28/skript.md` (718 Wörter), `ep/2026-12-31/skript.md` (751 Wörter), `kp/shorts/2026-w53/skripte.md` (di 78, mi 77, do 80, fr 79 Wörter).
- Gegen die Entwürfe vom 17.12. geprüft:
  - Weekly 28.12.: 51 Wochen (vorher 50), 44 davon unter der 21-Wochen-Linie, acht Wochen in Folge darunter.
  - Jahrestief jetzt am 20.12. mit 2,137 Cent (gesprochen „two point one four“). Jahr −50,16 %.
  - Halterdatum 19.12. (563.054 ab 1 KAS).
  - Satz zum Rückgang im Erklärer: „By the twentieth of december, Kaspa gave back about nineteen percent in sats.“ (13 Wörter).

## Inhaltliche Änderung, bitte vor der Aufnahme lesen

**Erklärer 31.12.: Das Sats-Jahr ist nicht mehr flach.** Mit Datenstand 17.12. stand KAS bei 49,01 → 49,11 Sats, mit Datenstand 20.12. sind es 49,01 → 46,05 Sats, also −6,03 % (KAS −50,16 % gegen BTC −46,97 %, source kraken). Die Assertion „almost exactly the same share“ hat das gefangen. Umgestellt sind:
- Titel A: „Kaspa Crypto vs Bitcoin 2026: 49 Sats In, 46 Sats Out“
- Hook: „A whole year, and about six percent less.“ / „But that small change hides a wild ride.“
- Block 2: „Kaspa fell a little harder.“ / „So in sats, Kaspa ended about six percent lower.“
- Block 5: „And a single year in sats says nothing about what comes next.“
- Antwort: „Over the whole year, no, it ended about six percent lower.“

Die Antwort bleibt „nein“, nur die Begründung ändert sich. Die Sats schwanken stark: zwischen dem 17.12. und dem 20.12. lagen drei Punkte. Das Skript nennt seinen Datenstand. Neue Assertions halten Titel und Sätze an die Zahlen.

**Short Fr 1.1.:** Er hatte schon im Entwurf 74 Wörter, die alte Prüfdatei war veraltet. Jetzt „So over those two months, the promise held.“, 79 Wörter.

## Überschneidung mit Weekly 17 (heute)

Keine Zahl doppelt. Weekly 17 handelt von Gebühren; das Wort kommt in keinem W53-Text vor. Thematisch berührt sich der Short Mi 30.12. („What Did The Network Pay Miners?“, Jahressumme neuer Coins) mit Weekly 17 („every fee goes to the miners, still mostly new coins“). Er passt als Fortsetzung, die Zahl ist eine andere.

## Antworten von Ben (21.12.2026) und was daraus wurde

1. **Short Fr 1.1. bleibt.** Er beginnt jetzt mit Zahl und Frage: „Ten blocks a second, does Kaspa keep that promise?“. Beide Messtage werden genannt, 79 Wörter.
2. **Themen der Shorts bleiben.**
3. **Erklärer 24.12.:** keine Nachaufnahme, er ist hochgeladen und geplant.
4. **Erklärer 31.12.:** Die Fassung mit 49 auf 46 Sats ist angenommen. Bitcoin dient nur als Maßstab, zwei Zahlen stehen nebeneinander, es gibt kein Urteil.
   - Ersetzt sind „beat“, „better“, „won“, „lead“ und „did something bitcoin didn't“.
   - Titel B: „Kaspa Crypto In Sats 2026: 34.87 To 56.74 In 27 Days“.
   - Cover: „49 → 46 SATS“, kein Gewinner.
   - Eine Wache in `skripte_bauen.py` bricht bei Urteilswörtern ab. 0 Befunde.
5. **Aufnahme Di 22.12. früh, Render bis Mi 23.12. 12:00.** Ben lädt Mi oder Do hoch und plant: Weekly Mo 28.12. 16:00, Erklärer Do 31.12. 16:00, Shorts Di 29.12. bis Fr 1.1. je 12:00.
6. **Aufgaben So 27.12. und Mi 30.12. sind ausgesetzt**, nichts zu tun.

## Offene Fragen

Keine. Weekly 17 ist von Ben am 21.12.2026 freigegeben, trotz Kapitel-Wache Kapitel 1 bei 89,3 % (Stimme vollständig, Bericht 2026-12-21-weekly17.md).
