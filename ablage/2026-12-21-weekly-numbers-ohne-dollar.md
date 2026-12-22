FÜR DAS FENSTER

# weekly numbers: kein Kurs, kein Dollar ab der Ausgabe vom 28.12. (#154)

- Branch: fix/weekly-numbers-ohne-dollar (kaspa-pulse)
- Antwort auf Bens zwei Punkte vom 21.12.2026

## 1. #385 Frage 2, Post ohne Lesetext
- **Regel:** So ist es seit #385 gebaut, live seit dem 17.12. Passt der Post nur ohne Lesetext, geht er ohne „the read“ raus, ohne Abbruch, und #ops-log bekommt eine Meldung.
- **Heute:** Der Lauf 50860345908 um 18:40 Berlin hat gepostet, Discord und Telegram, die History ist fortgeschrieben.
  - Der Post hatte 1,607 Zeichen und lag damit unter der Grenze. Gekürzt wurde nichts, der Lesetext stand vollständig drin.
  - Er nannte noch den Schluss bei Kraken in Dollar. Das war bis einschließlich heute erlaubt.
  - Falls du gemeint hast, dass heute gar kein Lesetext rausgehen sollte: Das war um 18:50, als ich die Nachricht las, schon gelaufen.

## 2. #154 auch für weekly numbers, ab der Ausgabe vom 28.12.2026
Umgesetzt in `scripts/weekly_numbers.py`, mit derselben Kursregel wie in `entity_x_alert.py` und `entity_x_heartbeat.py`, also "$" und "usd", auch USDT. Gesteuert wird es über das Datum der Ausgabe (`KURS_154_AB`), der Post vom 21.12. bleibt unverändert.
- **Layer 2:** Der Block fällt weg, mit total tvl, kasplex und igra, dex volume und chain fees. In KAS umrechnen würde einen Kursabruf brauchen, das wäre wieder ein Kurs durch die Hintertür. Deshalb weglassen statt umrechnen.
- **Abrufe:** Der Bot holt diese Werte ab dann gar nicht mehr. Das sind vier Abrufe bei DefiLlama weniger, die den Post bisher anhalten konnten. Die History trägt sie ab dem 28.12. nicht mehr. Das Karussell braucht sie nicht, es zeigt seit dem 28.10. keine TVL.
- **SHOW_USD:** gilt nicht mehr. Der Lauf druckt einen Hinweis, ruft keinen Kurs ab und hängt keinen Dollarwert an.
- **Lesetext:** Sätze mit "$", "usd" oder "kraken" fallen heraus. Kraken ist bei uns nur die Kursquelle. Die Meldung geht nach #ops-log, wie bei der Kürzung. Bleibt kein Satz übrig, geht der Post ohne Lesetext raus, wie unter Punkt 1.
- **Letzte Prüfung:** `kursregel_pruefen()` prüft den fertigen Discord- und Telegram-Text vor dem Senden. Ein Fund hält den Post an, das sollte nach den Schritten oben nie vorkommen.
- **Was bleibt:**
  - Hashrate, block reward, emission;
  - network mit active addresses, tps und Adressen ab 100 KAS;
  - supply mit gemined, ruhend und Börsenbestand in KAS;
  - der Lesetext ohne Kurssätze.

### Selbsttest
Der Selbsttest hat jetzt 215 Fälle, vorher 194. Der neue Abschnitt 22 prüft:
- **Datum:** die Grenze zwischen 21.12. und 28.12.
- **Post vom 28.12.:** kein "$" und kein "usd", kein Block layer 2, Hashrate, network und supply bleiben, die Leerzeilen stimmen.
- **SHOW_USD:** ändert ab dem 28.12. nichts mehr.
- **Post vom 21.12.:** behält den Block layer 2.
- **Lesetext:**
  - aus dem Lesetext vom 21.12. fällt genau der Kurssatz;
  - ein Lesetext ohne Kurs bleibt unverändert;
  - usd, usdt und kraken zählen als Kurssatz;
  - besteht der Lesetext nur aus Kurssätzen, steht kein Lesetext im Post.
- **Kursregel:** lässt einen sauberen Post durch und hält "$" und "USDT" an.
- **Ops-Meldung:** ihr Text stimmt, und sie geht nicht raus ohne Webhook, im Trockenlauf oder ohne Kurssatz.
- **Abrufe:** `collect_auto` ruft ab dem 28.12. weder DefiLlama noch die Gebührenquelle auf. Die History-Zeile hat dann keine Dollarwerte.

### Probelauf
Lokal, Trockenlauf mit SHOW_USD für eine gedachte Ausgabe am 28.12.
- **Lesetext:** der vom 21.12.
- **Zahlen:** als override, die Hashrate gerundet, deshalb 4.77 % statt 4.76 %.
- **Rest:** Die History blieb unverändert.

```
SHOW_USD gilt ab der ausgabe vom 28.12.2026 nicht mehr (#154), kein kurs, kein dollar
kein kurs, kein dollar (#154). tvl, dex volume und chain fees werden nicht geholt
📊 **kaspa pulse, week 25 numbers**
december 28

⛏️ **mining**
hashrate **225.44 PH/s** average 20 to 26 dec 🔴 down 4.77% on the week before · source kaspa rest api, one reading a day
block reward **1.84 KAS** 🔻 cut to 1.732 around 4 jan, estimate
emission **1,585,790 KAS** per day

🌐 **network** · source kaspalytics
active addresses **7,400** per day
tps **0.73** ⚪ unchanged
addresses with 100 KAS or more **285,700** as of 27 dec 2026

🪙 **supply**
**97.07%** of all KAS already mined
**45.8%** has not moved in over a year · source kaspalytics ⚪ up 3.4%
exchange balances **3.30B KAS** ⚪ unchanged · source kaspalytics

💡 **the read**
8,143,695.58 kas were paid in fees on kaspa in the 30 days from 20 november to 19 december 2026, source kaspalytics, against 96,123.43 kas in the 30 days to 12 december 2026. the 30 day total grew by at least 5,445,883 kas on 16 december 2026 alone, source kaspalytics, and on kaspa every fee goes to the miners. kaspa's hashrate averaged 225.44 PH/s from 13 to 19 december, 4.76% below the 236.72 PH/s of 6 to 12 december, source kaspa rest api, the lowest weekly average of the 16 full weeks in our daily log, which starts on 13 august 2026.

🔗 full dashboard kaspapulse.com
📬 [free cheat sheet plus these numbers by email every monday](<https://kaspapulse.com/discord>)
---- 1312 zeichen ----
DRY_RUN, nichts gepostet
weekly numbers, kein kurs und kein dollar (#154). 1 satz mit kurs oder dollar aus dem read genommen
- kaspa closed saturday 19 december at $0.02242, 30.41% below the 50 week average and 24.72% below the 21 week average, source kraken.
trockenlauf, die kursmeldung geht nicht an ops
```

### Keine Workflow-Datei
- Diese PR ändert keine Workflow-, Deploy- oder c2-Datei. Der Ops-Webhook steht seit #385 schon im Schritt „rechnen und posten“.
- Für die Montagsroutine heißt das: Kurssätze im Lesetext sind ab dem 28.12. verschwendet, sie fallen automatisch weg. Der Newsletter ist von #154 nicht betroffen, der Versand dort löst du von Hand aus.

## 3. kas-history (#387)
Für Di 22.12. um 19:00 Berlin ist ein Termin in dieser Sitzung geplant. Dann läuft das Skript mit `--bis 2026-12-21`, der erste Punkt bleibt der 27.09.2022. Danach ziehe ich den Bericht nach, mit Tagen, jüngstem Wert und der Gegenprobe gegen Kraken. Es folgen der Secret-Scan und ein kleiner PR an dich mit dem neuen Kopf. Muse hat die Daten am Mi 23.12. früh.
