FÜR DAS FENSTER

# weekly numbers: Lesetext kürzen statt abbrechen, Hashrate als Wochenmittel

- Head: 9866532
- Branch: fix/weekly-numbers-laenge (kaspa-pulse)
- PR: https://github.com/neoalphavault-png/kaspa-pulse/pull/385, nicht selbst gemergt, weil die PR eine Workflow-Datei ändert. Claude prüft, Ben merged.

## Bedarf

- **Für wen:** unser eigener Montagspost in Discord und Telegram. Am 14.12. ging er erst nach einer Handkorrektur raus.
- **Beleg:** Lauf 49350532034 brach ab mit „nachricht zu lang, 2114 zeichen. discord kann 2000“. Im selben Post widersprachen sich zwei Zahlen:
  - die Hashrate-Zeile mit dem Tageswert, „231.2 PH/s up 2.6% this week“;
  - der Lesetext mit dem Wochenmittel, 236.72 PH/s, 19.72 % unter der Vorwoche.
- **Ziel:** Der Post am Mo 21.12. geht ohne Handarbeit und ohne Widerspruch raus.

## Ergebnis

### 1. Längenprüfung vor dem Senden
- **Grenze:** `LAENGE_MAX = 1950`. Ist der Post länger, nimmt `kuerzen()` am Ende des Lesetexts einen ganzen Satz nach dem anderen weg, bis er passt. Die Sätze werden an derselben Stelle getrennt wie in `read_input()`. Zahlen wie 236.72 oder $0.02227 bleiben ganz, weil nach ihrem Punkt kein Leerzeichen folgt.
- **Meldung:** Die Kürzung geht nach #ops-log, mit den Zeichen vorher und nachher und den weggefallenen Sätzen. Im Trockenlauf steht sie nur im Job-Log, außer mit `WN_OPS_VORSCHAU=1`.
- **Telegram:** Telegram bekommt denselben gekürzten Lesetext, damit beide Kanäle gleich sind.
- **Abbruch:** Abgebrochen wird nur noch, wenn der Post auch ohne Lesetext über 1,950 Zeichen liegt. Die Meldung ist dann „nachricht zu lang, … zeichen auch ohne lesetext“.
- **Ohne Lesetext:** Passt der Post nur ohne jeden Satz, geht er ohne den Block „the read“ raus, so wie du es geschrieben hast. Die Ops-Meldung sagt das dann ausdrücklich. Wenn dir in diesem Fall ein Abbruch lieber ist, ändere ich das in einer Zeile.
- **Sendeprüfung:** `post_discord()` prüft dieselbe Grenze noch einmal selbst, vorher lag sie dort bei 1990.

### 2. Hashrate-Zeile als Wochenmittel
- **Fenster:** die sieben Tage bis zum letzten Samstag vor dem Postdatum. Für den Post vom 14.12. ist das 6. bis 12.12., für den 21.12. ist es 13. bis 19.12.
- **Quelle und Methode:** wie im Newsletter. `data/number-of-day-log.json`, eine Lesung am Tag, Mittel der sieben Lesungen, verglichen mit dem Mittel der sieben Tage davor aus derselben Datei. Den Tageswert holt der Bot nicht mehr, `fetch_hashrate()` ist entfernt.
- **Zeile am 14.12.:** „hashrate **236.72 PH/s** average 6 to 12 dec 🔴 down 19.72% on the week before · source kaspa rest api, one reading a day“. Mit zwei Stellen wie im Newsletter und im Lesetext.
- **Nachgerechnet:** Der Log ergibt 236.7202 gegen 294.8662, das sind −19.72 %. Es sind dieselben Zahlen wie im Newsletter vom 14.12.
- **Lücken:**
  - Fehlt in der Postwoche eine Lesung, stoppt der Lauf und nennt die fehlenden Tage. Von Hand gilt dann `override hashrate` in week-input.json als Wochenmittel, optional mit `hashrate_vor`.
  - Fehlt in der Woche davor eine Lesung, steht die Zeile ohne Vergleich da.
  - Der Log hat vom 17.10. bis 15.12. alle 60 Tage, keine Lücke.
- **Nach einer ausgefallenen Woche:** Der Vergleich kommt aus dem Tageslog und nicht aus der History. Deshalb bleibt „on the week before“ auch nach einer ausgefallenen Woche richtig. Die anderen Zeilen sagen weiter „since …“.
- **History:** Jeder neue Eintrag trägt `hashrate_def: mittel7_bis_samstag`.
- **Hinweis Karussell:** `karussell.py` vergleicht die Hashrate zweier Montagseinträge aus der History. Am Sa 26.12. steht der Mittelwert vom 21.12. einmalig gegen den Eintrag vom 14.12. (237.38, noch nach alter Art). Ab dem 2.1. vergleicht es zwei Wochenmittel. Die Sprungbremse (60 %) vergleicht am 21.12. ebenso einmal gemischt, das ist unkritisch.

### 3. Selbsttest und Probelauf
Der Selbsttest hat jetzt 194 Fälle, vorher 166. Neu sind die Abschnitte 20 und 21.
- **Hashrate:**
  - das Fenster für den 14.12. und der Fall, dass das Postdatum selbst ein Samstag ist;
  - 236.72 und 294.87 aus den echten Lesungen, die ganze Zeile wörtlich;
  - kein Tageswert in der Zeile, und Lesungen nach Samstag ändern sie nicht;
  - Abbruch bei einer Lücke in der Postwoche, die Zeile ohne Vergleich bei einer Lücke in der Woche davor;
  - die Zeitspanne über den Monatswechsel, das Override, `hashrate_def`.
- **Länge:**
  - der Post vom 14.12. mit dem Lesetext aus dem abgebrochenen Lauf ist ungekürzt zu lang und gekürzt unter 1,950;
  - es fällt nur so viel weg wie nötig, und zwar die letzten Sätze, der Anfang bleibt;
  - ein kurzer Post bleibt unberührt;
  - Abbruch, wenn er ohne Lesetext zu lang ist, und ganz ohne Lesetext kein leerer Block;
  - Telegram mit demselben Lesetext, der Text der Ops-Meldung, kein Senden ohne Webhook und im Trockenlauf.
- **Goldpost:** Der Goldpost vom 03.08. trägt die neue Hashrate-Zeile, als Reihenbruch kommentiert wie die DEX-Zeile. Die drei Längentests prüfen jetzt gegen `LAENGE_MAX`.

**Probelauf A, GitHub, dry_run und force, Woche 2026-12-14:** Lauf 49573686206 auf diesem Branch ist grün.
- **Werte:** Die Werte sind live vom 15.12., nur die Hashrate kommt aus dem Fenster 6. bis 12.12. Der Lesetext ist der gepostete aus `data/week-input.json` (796 Zeichen). Deshalb war keine Kürzung nötig.
- **Rest des Laufs:** Den Webhook `DISCORD_WEBHOOK_LOG` hatte der Schritt in der Umgebung. Nichts wurde gepostet, die History blieb unverändert.

```
📊 **kaspa pulse, week 23 numbers**
december 14

⛏️ **mining**
hashrate **236.72 PH/s** average 6 to 12 dec 🔴 down 19.72% on the week before · source kaspa rest api, one reading a day
block reward **1.84 KAS** 🔻 cut to 1.732 around 4 jan, estimate
emission **1,585,790 KAS** per day

🌐 **network** · source kaspalytics
active addresses **7,638** per day
tps **0.88** 🟢 up 3.5%
addresses with 100 KAS or more **285,722** as of 14 dec 2026

🧱 **layer 2**
total tvl **$330K** 🔴 down 38.4%
kasplex **$83.2K** and igra **$247K**
dex volume, 7 days **$202K** 🟢 up 86.9%
chain fees **$32** for the day

🪙 **supply**
**97.06%** of all KAS already mined
**45.7%** has not moved in over a year · source kaspalytics ⚪ down 9.2%
exchange balances **3.33B KAS** 🟢 down 6.9% · source kaspalytics

💡 **the read**
on saturday 12 december 2026 the largest known wallet sent out all 1,585,601,887 kas within one second, and 18 minutes later 1,591,075,403 kas reached one address in one transfer, counted by us from the kaspa rest api. that address held 1,591,076,403 kas on 12 december, 5.71% of the 27,856,017,599 kas in circulation, source kaspa rest api. kaspa's official account said an on-chain message links the move to a ledger flaw, not confirmed, and that the protocol is unaffected, source kaspa on x. kaspa's hashrate averaged 236.72 PH/s from 6 to 12 december, 19.72% below the week before, source kaspa rest api. kaspa closed saturday 12 december at $0.02227, 31.86% below the 50 week average and 27.02% below the 21 week average, the lowest weekly close in our kraken series since 24 november 2024.

🔗 full dashboard kaspapulse.com
📬 [free cheat sheet plus these numbers by email every monday](<https://kaspapulse.com/discord>)
---- 1722 zeichen ----
DRY_RUN, nichts gepostet
```

**Probelauf B, lokal, derselbe Lauf mit dem Lesetext aus dem abgebrochenen Lauf (1,263 Zeichen, Commit 0a9be23):**
- **Werte:** Die Zahlen stehen als override in einer Probedatei außerhalb des Repos, aus dem Post im Log von Lauf 49350532034 und der History vom 14.12.
- **Abweichungen:** Die TVL ist auf die gedruckten Werte gerundet, deshalb steht „down 34.2%“ statt 34.3 %. Die DEX-Zeile hat keine Prozentzahl, weil das Fenster davor nur mit dem Live-Abruf kommt.
- **Aufruf:** `DRY_RUN=1 FORCE=1 WN_HEUTE=2026-12-14 WN_UHR=18:40`. Die History blieb unverändert.

```
📊 **kaspa pulse, week 23 numbers**
december 14

⛏️ **mining**
hashrate **236.72 PH/s** average 6 to 12 dec 🔴 down 19.72% on the week before · source kaspa rest api, one reading a day
block reward **1.84 KAS** 🔻 cut to 1.732 around 4 jan, estimate
emission **1,585,790 KAS** per day

🌐 **network** · source kaspalytics
active addresses **7,638** per day
tps **0.88** 🟢 up 3.5%
addresses with 100 KAS or more **285,752** as of 13 dec 2026

🧱 **layer 2**
total tvl **$353K** 🔴 down 34.2%
kasplex **$89.3K** and igra **$263K**
dex volume, 7 days **$205K**
chain fees **$161** for the day

🪙 **supply**
**97.06%** of all KAS already mined
**45.7%** has not moved in over a year · source kaspalytics ⚪ down 9.2%
exchange balances **3.33B KAS** 🟢 down 6.9% · source kaspalytics

💡 **the read**
on saturday 12 december 2026 the largest known wallet sent out all 1,585,601,887 kas within one second, and 18 minutes later 1,591,075,403 kas reached one address in one transfer, counted by us from the kaspa rest api. that address held 1,591,076,403 kas on 12 december, 5.71% of the 27,856,017,599 kas in circulation, source kaspa rest api. kaspa's hashrate averaged 236.72 PH/s from 6 to 12 december, 19.72% below the 294.87 PH/s of 29 november to 5 december, source kaspa rest api. the chain carried 0.88 standard transactions per second in the 7 day average from 7 to 13 december, about 76,032 a day, source kaspalytics. 2,599 addresses held a KCC-20 token on saturday 12 december at noon utc, 92 more than the 2,507 of 5 december, in our own node count. kaspa closed saturday 12 december at $0.02227, 0.49% lower than the $0.02238 close of 5 december, 31.86% below the 50 week average and 27.02% below the 21 week average on 12 december, the lowest weekly close of the 107 weeks in our kraken series since 24 november 2024.

🔗 full dashboard kaspapulse.com
📬 [free cheat sheet plus these numbers by email every monday](<https://kaspapulse.com/discord>)
---- 1944 zeichen ----
DRY_RUN, nichts gepostet
weekly numbers, the read gekuerzt. der post hatte 2179 zeichen, grenze 1950, jetzt 1944. 2 saetze von hinten weg
- the 50 week line sits at $0.032684 and the 21 week line at $0.030517, source kraken, week to 12 december.
- the block reward stepped down 5.61% on saturday 5 december to 1.8354 kas, and the next step comes around 4 january, an estimate.
trockenlauf, die kuerzung geht nicht an ops
```

Ohne Kürzung hätte dieser Post jetzt 2,179 Zeichen. Die neue Hashrate-Zeile ist 65 Zeichen länger als die alte. Gekürzt sind es 1,944. Die zwei weggefallenen Sätze sind die 50- und 21-Wochen-Linie und die Stufe. Die Stufe steht auch in der Zeile „block reward“.

### 4. Workflow-Datei
`.github/workflows/weeklynumbers.yml` bekommt eine Zeile:
- **Was:** `DISCORD_WEBHOOK_LOG: ${{ secrets.DISCORD_WEBHOOK_LOG }}` im Schritt „rechnen und posten“, mit Kommentar.
- **Warum:** Ohne sie hat der Schritt den Ops-Webhook nicht, und die Kürzungsmeldung stünde nur im Job-Log. Das Secret gibt es schon, der Schritt „abbruch an ops melden“ benutzt es.
- **Sonst:** Sonst ändert sich nichts am Workflow, keine Deploy- und keine c2-Datei. Deshalb merge ich nicht selbst.

## Offen bei dir
1. #385 mergen. Vorher ändert sich am Montag nichts, dann würde der Post wieder abbrechen, sobald er zu lang ist.
2. Passt der Post nur ganz ohne Lesetext, geht er ohne „the read“ raus, wie im Auftrag. Sag Bescheid, wenn du dann lieber einen Abbruch willst.
3. Für die Montagsroutine: Was im Lesetext hinten steht, fällt zuerst weg. Die wichtigste Zahl gehört nach vorn, wie bisher.
