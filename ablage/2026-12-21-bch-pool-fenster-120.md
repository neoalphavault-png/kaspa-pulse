# FÜR DAS FENSTER

**BCH Mainnet: erkannte Pools je Fenster von 120 Blöcken, zum Vergleich 12 Blöcke (Auftrag Ben 18.12.2026, Frist Mo 21.12. 12:00; Nachtrag nach Bens Entscheidung vom 21.12.2026)**

**Anlass:**
- ParyonUSD schreibt im Blog vom 22.10.2026, dass bei einer Einlösefrist von 120 Blöcken fast jeder größere Pool an die Reihe kommt. Das ist laut Auftrag als Quelle (source) genannt, ich habe den Blog nicht selbst gelesen.
- Hier stehen nur gezählte Werte (counted), ohne Wertung.

## Kurz

| | 120 Blöcke, ohne Überlappung | 120 Blöcke, gleitend | 12 Blöcke, ohne Überlappung | 12 Blöcke, gleitend |
|---|---|---|---|---|
| Fenster | 36 | 4260 | 364 | 4368 |
| Erkannte Pools je Fenster, Median | 22 | 22 | 7 | 7 |
| Erkannte Pools, erreichen 9 von 10 Fenstern mindestens | 18 | 18 | 5 | 5 |
| Erkannte Pools, Minimum | 18 | 15 | 1 | 1 |
| **Von den 5 Pools mit mindestens 5 %: Anteil der Fenster, in denen alle 5 vorkommen** | **100 %** | **100 %** | 11,8 % | 11,7 % |
| Von den 5 Pools mit mindestens 5 %: vorhanden je Fenster, Median | 5 | 5 | 4 | 4 |
| Von den 5 Pools mit mindestens 5 %: vorhanden, 9 von 10 Fenstern mindestens | 5 | 5 | 2 | 2 |
| Von den 5 Pools mit mindestens 5 %: vorhanden, Minimum | 5 | 5 | 0 | 0 |
| Von den 10 Pools mit mindestens 2 %: vorhanden je Fenster, Median | 10 | 10 | 5 | 5 |
| Von den 10 Pools mit mindestens 2 %: vorhanden, 9 von 10 Fenstern mindestens | 9 | 9 | 3 | 3 |
| Von den 10 Pools mit mindestens 2 %: vorhanden, Minimum | 7 | 7 | 1 | 0 |
| Anteil der Fenster, in denen alle 10 vorkommen | 63,9 % | 63,1 % | 0 % | 0 % |
| Ohne die Sammelgruppe „solo“, 9 Pools mit mindestens 2 %: Anteil der Fenster, in denen alle 9 vorkommen | 69,4 % | 67,3 % | 0 % | 0 % |
| Ohne „solo“: vorhanden je Fenster, Median | 9 | 9 | 5 | 5 |
| Ohne „solo“: vorhanden, 9 von 10 Fenstern mindestens | 8 | 8 | 3 | 3 |
| Ohne „solo“: vorhanden, Minimum | 7 | 7 | 1 | 0 |

**Hauptzahl (Grenze 5 %, counted):** Die 5 Pools mit mindestens 5 % aller Blöcke sind jcbch, viabtc, antpool, solopool und nicehash. Jeder davon hat in jedem der 36 Fenster ohne Überlappung und in jedem der 4260 gleitenden Fenster von 120 Blöcken mindestens einen Block. Das ist gezählt, nicht vorausgesetzt. Bei 12 Blöcken kommen alle 5 nur in 11,8 % (ohne Überlappung) bzw. 11,7 % (gleitend) der Fenster vor.

**Daneben die Grenze 2 %:** 10 Pools, alle 10 in 63,9 % bzw. 63,1 % der Fenster von 120 Blöcken. Ohne die Sammelgruppe „solo“ bleiben 9 Pools, alle 9 in 69,4 % bzw. 67,3 %.

**Dauer der Fenster nach Blockzeit (gleitend, Median):**
- 120 Blöcke: 19 h 22 min, 9 von 10 Fenstern zwischen 17 h 0 min und 22 h 30 min
- 12 Blöcke: 1 h 45 min

## Zeitraum und Quelle

- **Blöcke:** 30 Tage, Höhen 977909 bis 982287, Blockzeit 18.11.2026 16:42:26 bis 18.12.2026 16:37:44 UTC. Das sind 4379 Blöcke, keiner fehlt.
- **Quelle:** eigene Lesung ganzer Blöcke über das P2P-Netz, counted. Jeder Block ist geprüft: Kopf-Hash, Merkle-Wurzel und Coinbase.
  - Der Lauf ging am 18.12.2026 auf dem Probe-Branch `messung/bch-mainnet-probe`, Actions-Lauf 50340485539, abgerufen um 16:42:46 UTC.
  - Daten-Commit `45a88c7d`: `data/bch-mainnet/coinbase-30d.csv`, sha256 `61371377d55f78f6aac0dc0f8ec58806f55ff5b0bd85151a04058a483c933aae`.
  - Peers: nur Software „Bitcoin Cash Node“.
  - **Abgebrochene Verbindungen:** `miner-je-fenster.json` aus demselben Lauf meldet 8 abgebrochene Peer-Verbindungen (`peer_fehler` 8). Die Blöcke wurden über die übrigen Verbindungen gelesen, es fehlt keiner (0 fehlende Blöcke).
- **Köpfe:** Methode PH-M-001, Spitze 982287, 2 Checkpoints geprüft, Ziel von 4 Peers bestätigt.
- **Lauf:** Ich habe den Probe-Lauf einmal angestoßen, durch einen Push von `anstoss.txt`. Workflow und Cron sind unverändert, und es gibt keinen neuen Lauf.

## Regeln

- **Kennung und Gruppe:** wie bei #378 (`scripts/bch/coinbase_kennung.py`, Regel 6, vorsichtige Fassung). Gruppen fassen nur zusammen und trennen nie.
  - Aus den Kennungen werden 71 erkannte Pools.
- **Unbekannte Blöcke** (ohne Kennung) zählen hier **nicht** als Pool. Sie stehen getrennt.
  - 194 Blöcke im Zeitraum, das sind 4,4 %.
  - Je 120er-Fenster im Median 5 und höchstens 12. Jedes 120er-Fenster hat mindestens einen.
  - Je 12er-Fenster im Median 0 und höchstens 3.
- **Pools mit mindestens 5 %** aller 4379 Blöcke: die ersten 5 Zeilen der Tabelle, zusammen 2644 Blöcke (60,4 %).
- **Pools mit mindestens 2 %** aller 4379 Blöcke, zusammen 3375 Blöcke (77,1 %):

| Pool (Gruppe) | Kennungen in der Gruppe | Blöcke | Anteil im Zeitraum | in 120er-Fenstern, ohne Überlappung | in 120er-Fenstern, gleitend | in 12er-Fenstern, gleitend |
|---|---|---|---|---|---|---|
| jcbch | 1 | 968 | 22,1 % | 100 % | 100 % | 94,5 % |
| viabtc | 1 | 554 | 12,7 % | 100 % | 100 % | 78,0 % |
| antpool | 17 | 482 | 11,0 % | 100 % | 100 % | 73,6 % |
| solopool | 27 | 329 | 7,5 % | 100 % | 100 % | 47,1 % |
| nicehash | 1 | 311 | 7,1 % | 100 % | 100 % | 56,1 % |
| harshy's | 1 | 205 | 4,7 % | 91,7 % | 94,0 % | 32,2 % |
| mining-dutch | 1 | 191 | 4,4 % | 86,1 % | 85,4 % | 26,3 % |
| solo (Sammelgruppe, kein einzelner Pool) | 5 | 122 | 2,8 % | 91,7 % | 94,7 % | 25,1 % |
| poolbtc | 1 | 112 | 2,6 % | 94,4 % | 90,8 % | 26,3 % |
| minersme | 1 | 101 | 2,3 % | 91,7 % | 91,3 % | 23,7 % |

„In Fenstern“ heißt: mindestens ein Block dieses Pools im Fenster. Die übrigen 61 erkannten Pools haben zusammen 810 Blöcke (18,5 %).

**„solo“ ist eine Sammelgruppe, kein einzelner Pool.** Regel 6 fasst darin fünf verschiedene Kennungen zusammen: „solo mined bch“ 89 Blöcke, „solo“ 14, „Mined on SoloBCH“ 13, „SoloBCH Forge“ 5, „solo256“ 1, zusammen 122. Ob dahinter ein Betreiber steht oder mehrere, ist aus den Kennungen nicht ablesbar. Darum stehen die Werte ab 2 % in der Kurztabelle zusätzlich ohne „solo“. Auch `antpool` (17 Kennungen) und `solopool` (27 Kennungen) fassen mehrere Texte zusammen; die Spalte „Kennungen in der Gruppe“ zeigt das für alle Zeilen.

**Fenster:**
- **Ohne Überlappung:** Die Fenster beginnen beim ersten Block, ein Rest am Ende zählt nicht. Bei 120 Blöcken bleiben 59 Blöcke übrig, bei 12 Blöcken 11.
- **Gleitend:** Jedes Fenster beginnt einen Block später.

**Schwächste Fenster:**
- **120, gleitend:** 15 erkannte Pools, Höhen 978791 bis 978910, 24.11.2026 17:29:04 bis 25.11.2026 11:07:37 UTC.
- **120, ohne Überlappung:** 18 Pools, beim ersten Fenster ab 977909 (18.11.). Viermal mehr gibt es ebenfalls 18.
- **12:** 1 erkannter Pool, Höhen 981053 bis 981064, 9.12.2026 22:19:09 bis 22:39:35 UTC. Darin 11 Blöcke `harshy's` und 1 Block ohne Kennung.
- **12, gleitend:** Ein Fenster hat keinen der 10 Pools mit mindestens 2 %. Es beginnt bei 981078, mit 11 Blöcken `bitofsin` (unter 2 % im Zeitraum) und 1 Block `2miners`.

## Grenzen

- **Zeitbezug:** Gezählt bei der Hashrate der letzten 30 Tage. Das sagt nichts über die Lage nach Mai.
- **Eine Kennung ist kein Miner.** Hinter einem Pool stehen viele Miner, bei `solopool` und `solo` dem Namen nach einzelne Solo-Miner.
  - Die Zahl erkannter Pools je Fenster ist eine Untergrenze für verschiedene Miner. Die Regel fasst nur zusammen, und Blöcke ohne Kennung zählen nicht mit.
  - Für die Frage, welcher Pool an die Reihe kommt, zählt der Pool als Ganzes. Das ist hier gezählt.
- **Kennungen sind frei wählbar** und nicht geprüft. Ein Pool kann mehrere Texte nutzen oder keinen.
- **Die Grenzen 5 % und 2 %** beziehen sich auf alle Blöcke des Zeitraums, auch die ohne Kennung. Mit einer anderen Grenze ändern sich die Liste und der Anteil „alle vorhanden“.
- **Blockzeiten** setzt der Miner. Die Fenster laufen über die Höhe, nicht über die Uhr.

## Dateien und Nachrechnen

- **`scripts/bch/pool_fenster.py`:** neu, nur Auswertung, mit Selbsttest (14 Prüfungen, offline, darunter Grenze 5 %, Grenze 2 % mit und ohne „solo“, Zahl der Kennungen je Gruppe). Die Gruppenregel kommt aus `coinbase_kennung.py`, das unverändert bleibt.
- **`ablage/2026-12-21-bch-pool-fenster.json`:** alle Werte, auch die Verteilungen.
- **`ablage/2026-12-21-bch-pool-fenster-120er.csv`:** die 36 Fenster von 120 Blöcken ohne Überlappung, mit Höhen, Zeiten, erkannten Pools, Blöcken ohne Kennung und den vorhandenen und fehlenden Pools mit mindestens 2 % und mit mindestens 5 %. Erzeugt mit `--fenster-csv`. sha256 `814882776ff5f7827a4ff1da4aaa527652125766aa2cc9fc4391f6bfdcc5f156`. Die ersten 8 Spalten sind gleich der vorigen Fassung.

```
git show origin/messung/bch-mainnet-probe:data/bch-mainnet/coinbase-30d.csv > /tmp/cb.csv
python3 scripts/bch/pool_fenster.py --selbsttest
python3 scripts/bch/pool_fenster.py --csv /tmp/cb.csv --json /tmp/f.json --fenster-csv /tmp/f120.csv
```

Nachgerechnet: Die JSON aus diesem Aufruf ist byteweise gleich der abgelegten. Secret-Scan `--staged` und `--baum` ohne Fund.

## Fragen an Ben

1. **Grenze:** erledigt nach Bens Entscheidung vom 21.12.: 5 % als Hauptzahl, 2 % daneben, 2 % zusätzlich ohne „solo“. Regel 6 in `coinbase_kennung.py` ist unverändert, kein neuer Lauf.
2. **Darf das zu Paryon oder ins Forum?** Kein Text von mir, wie immer.
