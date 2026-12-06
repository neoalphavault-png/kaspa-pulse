# Wochenbericht 3, Fix der Beschreibung vor dem Merge (Ben 6.12.2026)

**Kopf:**
- **Fix:** Die Beschreibung der Wochenseite 3 nennt kein Mainnet mehr. pulsehawk-site#109 hat den neuen Kopf `99d12c3`, ist mergebar, und beide Scans sind grün.
- **Bens Antworten:** Forum 59124 mit Fassung c', Forum 2173 mit 12 Blöcken. „kette danach abrufen“ wird nicht wiederholt, kein Workflow-PR, Zcash läuft aus.
- **Texte:** Die gewählten Texte stehen unten, bereit zum Posten.

<!-- discord -->
Wochenbericht 3, die Beschreibung der Seite nennt kein Mainnet mehr, wenn die Mainnet-Daten fehlen. Neuer Kopf von pulsehawk-site 109 ist 99d12c3, die Seiten 1 und 2 bleiben bytegleich. Die gewählten Texte stehen im Bericht. Bericht berichte/2026-12-06-wochenbericht-3-fix.md
<!-- /discord -->

## Was gemacht wurde

- **`scripts/b2b_pages.py`:** Die Beschreibung (meta description, og:description, Zeile in `llms.txt`) nennt „mainnet waits counted beside computed“ nur noch, wenn die Wochendatei `bch_mainnet` enthält. Ohne Mainnet-Daten lautet sie „Zcash orphaned blocks, confirmation waits and Zebra versions, Bitcoin Cash chipnet waits up to 120 blocks, counted by our listeners, every gap named.“ (149 Zeichen).
- **Geänderte Dateien:** `weekly/2026-12-06.html` (description und og:description), `llms.txt` (Zeile zu Weekly report 3), `scripts/b2b_pages.py` und `index.html` (nur das Baudatum).
- **Seiten 1 und 2:** `weekly/2026-11-22.html` und `weekly/2026-11-29.html` sind bytegleich, mit sha256 vor und nach dem Bau geprüft. Die Zeile zu Woche 2 in `llms.txt` nennt Mainnet weiter, dort ist es richtig.
- **Prüfungen:** `b2b_check` 0 von 28 Seiten mit Funden, Secret-Scan staged und Baum ohne Fund.
- **Neuer Kopf:** pulsehawk-site#109 `99d12c3` (vorher `c4cc5bd`), mergebar, beide Scans grün.

## Texte zum Posten (gewählt von Ben)

### Forum Zcash 59124, Fassung c' (107 Wörter)

> Our third weekly count, 27 Nov 05:31 utc to 5 Dec 05:33 utc from our own headers. Of the intervals, 4.81 % ran longer than 75 s. Six confirmations came within 3 min 51 s in 9 of 10 cases and within 5 min 25 s in 99 of 100. Our listener counted 92 orphaned blocks next to 27,064 chain blocks, one vantage point, so read it as a lower bound. Of the Zebra connections our listener made, 82.3 % reported 7.1.0 or newer, connections and not distinct nodes. This is our last weekly count for Zcash, and our 30 day follow-up on NU7 comes on Monday.

### Forum BCH 2173, Fassung mit 12 Blöcken (92 Wörter)

> Week three on chipnet with one minute blocks, by our own headers from 27 Nov 05:31 utc to 5 Dec 05:31 utc. Of these blocks, 19.8 % carry difficulty 1, a testnet rule absent on mainnet, and they are part of every wait. By first sighting at our listener, 27 Nov 05:37 utc to 5 Dec 01:46 utc, twelve blocks usually took 11 min 44 s, 9 of 10 times within 15 min 0 s and 99 of 100 times within 18 min 6 s. Our listener had no gap this week.

### X-Post @pulsehawkio (70 Wörter)

> Bitcoin Cash chipnet with one minute blocks, counted at our listener from 27 Nov to 5 Dec. A run of 120 blocks usually took 1 h 59 min 0 s, and an ideal 60 s chain gives 1 h 59 min 40 s, computed. Of the chipnet blocks, 19.8 % carry difficulty 1, a testnet rule, and they are part of every wait. Which window length do you plan around?

## PR-Nummern

- pulsehawk-site#109, Wochenseite 3, Kopf `99d12c3`, Ben merged
- dieser Bericht

## Offene Fragen an Ben

1. Keine neue. Aus dem Bericht vom 6.12. zu PH-UR-2026-002 sind Frage 1 und 2 offen (Zcash-Zuhörer neu starten, wer den Lauf am 5.12. abgebrochen hat). Mit „Zcash läuft aus“ nehme ich an: kein Neustart. Frage 3 dort ist mit deiner Antwort hier erledigt.

## Was Ben tun muss

- pulsehawk-site#109 mergen und die drei Texte posten.
