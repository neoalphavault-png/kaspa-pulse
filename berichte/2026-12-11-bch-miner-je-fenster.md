# BCH Mainnet, Miner je Fenster von 12 Blöcken (Auftrag vom 8.12.2026, Frist Fr 11.12. 12:00)

**Kopf:**
- **Ergebnis:** Über 4336 gleitende Fenster von 12 Blöcken zählen wir üblicherweise **7** verschiedene Coinbase-Kennungen. Mindestens **5** erreichen 9 von 10 Fenstern. Das schwächste Fenster hat **2** Kennungen: Höhen 980813 bis 980824, 8.12.2026 10:54:23 bis 11:17:35 UTC (23 min 12 s nach Blockzeit), davon 11 von 12 Blöcken mit der Kennung `solopool`.
- **Grenze:** Das ist eine **Untergrenze** für verschiedene Miner, keine Zahl der Miner. Eine Kennung ist kein Miner (Abschnitt „Grenzen“).
- **Quelle:** Eigene Lesung ganzer Blöcke über das P2P-Netz, Etikett **counted**. Keine fremde Quelle.
- **Zeitraum:** 30 Tage, Höhen 976501 bis 980847, Blockzeit 8.11.2026 15:26:14 bis 8.12.2026 15:24:48 UTC. 4347 Blöcke, keiner fehlt.
- **PR:** Dieser Bericht, Skript und CSV liegen in einem PR (Nummer unten). Ben merged.

<!-- discord -->
BCH Mainnet Miner je Fenster ist fertig. Über 4336 Fenster von 12 Blöcken in 30 Tagen zählen wir üblicherweise 7 verschiedene Coinbase Kennungen, 9 von 10 Fenstern erreichen mindestens 5. Das schwächste Fenster hat 2 Kennungen am 8.12. um 10 Uhr 54 UTC, fast nur solopool. Das ist eine Untergrenze für Miner, keine Minerzahl. Eigene Lesung ganzer Blöcke, kein Block fehlt. Bericht berichte/2026-12-11-bch-miner-je-fenster.md
<!-- /discord -->

## Schritt 1, Entscheidung zur Quelle

Wir lesen selbst, über das P2P-Netz, ohne Konto und ohne fremde API. Das Etikett ist **counted**.

1. **Köpfe:** Die Köpfe kommen aus unserem Header-Client (pulsehawk/methods `headers/ph_headers.py`, Profil `bch-mainnet`, Methode PH-M-001).
   - Geprüft werden die Elternverkettung, Hash ≤ Ziel aus nBits und die Checkpoints aus BCHN `chainparams.cpp` (2 geprüft).
   - Die Spitze haben 4 Peers bestätigt.
2. **Blöcke:** Je Kopf der letzten 30 Tage holen wir den ganzen Block mit `getdata`. Jeder Block muss drei Prüfungen bestehen:
   - Der Hash seines Kopfes ist der angefragte Hash.
   - Die Merkle-Wurzel aus allen Transaktionen ist die Wurzel im Kopf, und die Transaktionen füllen den Block genau.
   - Die erste Transaktion ist eine Coinbase (Vorgänger null).

   So gehört jede gelesene Coinbase sicher zu einem geprüften Kopf.
3. **Lauf:** Der Lauf ging auf GitHub, auf dem Probe-Branch `messung/bch-mainnet-probe`, ohne Secret und ohne Commit nach main, nach deiner Probe-Regel vom 17.11.
   - Gültiger Lauf: Actions-Lauf 48094409094, Daten-Commit `143daf9a`, abgerufen am 8.12.2026 um 15:32:39 UTC.
   - Peers: nur Software „Bitcoin Cash Node“, 0 Abbrüche.
   - Im Log und in den Daten steht keine Adresse und kein Hostname.
4. **Zeitbedarf:** Die eigene Lesung ging innerhalb eines Tages. Eine externe Quelle war nicht nötig.

## Regel für die Kennung

Steht auch im Kopf von `scripts/bch/coinbase_kennung.py`.

1. Das erste Push im Coinbase-Skript ist die Blockhöhe (BIP34) und wird übersprungen.
2. Vom Rest zählen lesbare ASCII-Abschnitte ab 4 Zeichen mit mindestens einem Buchstaben.
3. Enthält der Text `/name/`, ist das die Kennung. Sonst gilt der längste lesbare Abschnitt.
4. Ohne lesbaren Text ist die Kennung „(keine Kennung)“. **Alle Blöcke ohne Kennung bilden eine eigene Gruppe**, wie verlangt.
5. **Gruppe:** Damit ein Pool nicht in Schreibweisen zerfällt, fassen wir Kennungen zu Gruppen zusammen. Zum Beispiel sind „Mined by AntPool965{“ und „Mined by ANTPOOLBCH“ beide `antpool`.
   - „mined by/on/with“ vorn fällt weg.
   - Es zählt das erste Wort, klein geschrieben, ohne Ziffern am Ende und ohne „bch“ am Ende.
   - Unter 3 Zeichen oder unter 3 Buchstaben: keine Kennung (Zufallsbytes, die lesbar aussehen).
   - Ein Schlüssel, der in 30 Tagen nur einmal vorkommt, braucht 5 Zeichen und einen Vokal.
6. **Wirkung von Regel 5:** Jede dieser Regeln fasst nur zusammen und trennt nie. Die Zahl je Fenster kann dadurch nur kleiner werden. Aus 146 rohen Kennungen werden 69 Gruppen.
   - Ohne Regel 5 wären es üblicherweise 8, für 9 von 10 Fenstern mindestens 6, und das Minimum bliebe 2.
   - Wir geben die kleineren Werte an, weil sie die vorsichtige Untergrenze sind.

## Ergebnis

| Wert | Zahl | Art |
|---|---|---|
| Blöcke | 4347 (Höhen 976501 bis 980847) | counted |
| Fenster (gleitend, 12 aufeinanderfolgende Blöcke) | 4336 | counted |
| Verschiedene Kennungen je Fenster, üblicher Wert (Median) | 7 | counted |
| Wert, den 9 von 10 Fenstern mindestens erreichen (10. Perzentil) | 5 | counted |
| Schwächstes Fenster | 2 Kennungen, Höhen 980813 bis 980824, 8.12.2026 10:54:23 bis 11:17:35 UTC | counted |
| Anteil der häufigsten Kennung je Fenster, üblich | 4 von 12 (0,3333) | counted |
| Anteil der häufigsten Kennung, den 9 von 10 Fenstern höchstens haben | 5 von 12 (0,4167) | counted |
| Höchster Anteil der häufigsten Kennung | 11 von 12 (0,9167), im schwächsten Fenster | counted |

Zur Einordnung des 9-von-10-Werts: Mindestens 5 Kennungen haben 96,6 % der Fenster (4188 von 4336), mindestens 6 haben 87,5 % (3795).

**Verteilung der verschiedenen Kennungen je Fenster:**

| Kennungen | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Fenster | 1 | 29 | 118 | 393 | 848 | 1139 | 1025 | 556 | 196 | 27 | 4 |

**Schwache Fenster:**
- Nur das Fenster ab 980813 hat 2 Kennungen.
- 29 Fenster haben 3 Kennungen. Sie liegen in drei Häufungen:
  - 16. bis 18.11. und einzelne am 26.11., 28.11. und 1.12., meist mit `jcbch` als häufigster Kennung
  - 2.12. mit `antpool`
  - 7.12. 22:34 UTC bis 8.12. 11:30 UTC (Fensterbeginn bis Fensterende) mit `solopool`
- Die Fenster-CSV enthält jedes Fenster mit Zeit.

**Häufigste Gruppen über alle 4347 Blöcke:**

| Gruppe | Blöcke | Anteil |
|---|---|---|
| jcbch | 1068 | 24,6 % |
| viabtc | 558 | 12,8 % |
| antpool | 483 | 11,1 % |
| nicehash | 336 | 7,7 % |
| solopool | 273 | 6,3 % |
| (keine Kennung) | 192 | 4,4 % |
| mining-dutch | 175 | 4,0 % |

Die übrigen 62 Gruppen haben zusammen 1262 Blöcke (29,0 %). In 2256 der 4336 Fenster ist `jcbch` die häufigste Gruppe.

## Grenzen (bitte so weitergeben)

1. **Eine Kennung ist kein Miner.** Hinter einer Pool-Kennung können viele Miner stehen. Dein Beispiel „P2Poolv2“ (BCH 2724) kommt im Zeitraum nicht vor.
   - Das deutlichste Beispiel hier ist `solopool`. Das ist dem Namen nach ein Solo-Pool, und die 11 Blöcke im schwächsten Fenster können von 11 verschiedenen Minern stammen.
   - Bei `nicehash`, `antpool`, `viabtc` und `jcbch` stehen ebenfalls viele Hasher hinter einer Kennung.
2. **Blöcke ohne Kennung** bilden eine Gruppe. Sie können von mehreren Minern stammen.
   - Dazu zählen auch 26 Blöcke mit kurzem oder einmaligem Text, den Regel 5 als Zufall wertet.
   - Darunter sind einige echte Namen, zum Beispiel „XP BCH PooL“ (3 Blöcke) und „FOSS || GTFO“ (1).
   - Das senkt die Zahl je Fenster nur.
3. **Die Zusammenfassung zu Gruppen** (Regel 5) kann zwei verschiedene Miner zusammenlegen, zum Beispiel „SoloBCH“ und „solo mined bch“ unter `solo`. Auch das senkt die Zahl nur.
4. **Kennungen sind frei wählbar.** Ein Miner kann jeden Text schreiben oder mehrere Texte benutzen. Er kann auch den Text eines anderen Pools benutzen. Das prüft niemand.
5. **Daraus folgt:** Die gezählte Zahl verschiedener Kennungen je Fenster ist eine **Untergrenze** für verschiedene Miner. Sie sagt nichts darüber, wie viele Miner es tatsächlich sind, und nichts über Hashrate-Anteile einzelner Miner.
6. **Zeiten:** Die Zeitpunkte sind Blockzeiten aus dem Kopf. Der Miner setzt sie selbst, und sie können um Minuten abweichen. Die Fenster laufen über die Höhe, nicht über die Uhr.

## Lücken

- Kein Block fehlt. Angefragt 4347, geprüft und gelesen 4347.
- Der größte Block im Zeitraum hatte 8 859 641 Byte.
  - Im ersten Versuch lag die Grenze für eine Nachricht bei 8 MB (aus dem Header-Client). Ab Höhe 978727 brach deshalb jeder Peer ab.
  - Das Skript nimmt jetzt Blöcke bis 256 MB an. Erst der Lauf danach ist gültig.
- Der 30-Tage-Zeitraum beginnt beim ersten Block, dessen Blockzeit höchstens 30 Tage vor der Blockzeit der Spitze liegt.

## Dateien in diesem PR

- **`berichte/2026-12-11-bch-miner-je-fenster-bloecke.csv`:** je Block `hoehe, hash, zeit_utc, kennung_roh, gruppe` (4347 Zeilen).
  - In `kennung_roh` sind Teile, die wie eine Webadresse oder ein Domainname aussehen, abgeschnitten.
  - Das rohe Coinbase-Skript steht nicht in den Daten. Wer nachprüfen will, holt den Block über seinen Hash.
- **`berichte/2026-12-11-bch-miner-je-fenster-fenster.csv`:** je Fenster `von_hoehe, bis_hoehe, zeit_von_utc, zeit_bis_utc, verschiedene_gruppen, haeufigste_gruppe, anteil_haeufigste` (4336 Zeilen).
- **`scripts/bch/coinbase_kennung.py`:**
  - Lesen der Blöcke mit allen Prüfungen, die Kennungsregel und die Fensterzählung.
  - Ein Selbsttest mit 18 Prüfungen, offline.
  - Die Auswertung `--aus-csv` rechnet beide CSV ohne Netz aus der Lauf-CSV neu.

**Nachrechnen ohne Netz:**

```
python3 scripts/bch/coinbase_kennung.py --selbsttest
git show origin/messung/bch-mainnet-probe:data/bch-mainnet/coinbase-30d.csv > /tmp/cb.csv
python3 scripts/bch/coinbase_kennung.py --aus-csv /tmp/cb.csv --json /tmp/f.json --csv-aus /tmp/b.csv
```

## PRs

- **Dieser PR:** Bericht, beide CSV und das Skript. Ben merged, nicht Claude selbst, weil das Ergebnis an Mathieu Geukens geht und du es vorher sehen willst.
- **Probe-Branch `messung/bch-mainnet-probe`:** kein PR, nach der Probe-Regel. Er enthält Workflow-Änderungen.
  - Methods wird von main statt von `headers/bch-mainnet` geholt.
  - Ein neuer Schritt „coinbase-kennung je block“ kam dazu.
  - Die Workflow-Datei auf main ist unberührt.

## Offene Fragen an Ben

1. **Zusammenfassung zu Gruppen:** Soll Mathieu die vorsichtige Fassung bekommen (7 / 5 / 2) oder die rohen Kennungen (8 / 6 / 2)?
   - Ich empfehle die vorsichtige Fassung mit der rohen in einem Satz daneben, wie oben.
2. **Laufender Zeitraum:** Soll der 30-Tage-Zeitraum bis zur Frist am 11.12. nachgezogen werden? Das ist ein Anstoß auf dem Probe-Branch, etwa 10 min.
   - Der jetzige endet am 8.12. 15:24:48 UTC.
3. **Offen von früher:** Wer hat s100 abgebrochen? Und soll der PR zum Filter für pulsehawk.io in `bericht_discord.py` kommen?

## Was Ben tun muss

1. Den PR prüfen und mergen.
2. Die Zahlen und die Grenzen an Mathieu Geukens geben, die Untergrenze dabei wörtlich.
3. Frage 1 und 2 beantworten. Ohne Antwort bleibt es bei der vorsichtigen Fassung und dem Stand vom 8.12.
