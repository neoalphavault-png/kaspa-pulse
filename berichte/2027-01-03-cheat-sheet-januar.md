# Cheat Sheet, Januar-Ausgabe und Monatslauf

Auftrag von Ben vom Sa 2.1.2027. Branch `design/cheat-sheet-monatslauf`, ein PR, nicht selbst gemergt. Er ändert `.github/workflows/cheat-sheet.yml` und `deploy/c2/taktgeber/ausloesen.sh`, deshalb prüft Claude, Ben mergt und zieht c2 nach. Keine neuen Rechte, keine neuen Secrets, nichts gepostet. Keine Adresse steht in einer Datei.

## Fragen an Ben

Alle vier Fragen sind entschieden (Ben, 2.1.2027). Offen ist nichts mehr.

| Frage | Entscheidung |
| --- | --- |
| 1. Rang 1 trägt seit dem 13.12. das Etikett „unlost.money“ | Weg b, gleich, ohne Zwischenschritt a. Umgesetzt im Nachtrag unten |
| 2. Zahl 2 „moment“ oder „bestand“ (#380) | bleibt bei „moment“ |
| 3. Takt und Cron veröffentlichen nie von selbst (#380) | gelöst durch B |
| 4. D als Zahl 1 gelesen | richtig gelesen |

## Nachtrag, Zahl 1 ohne Verwahrer (Ben, 2.1.2027)

**Was geändert ist:**
- **`data/label-kategorien.json`:** neue Kategorie `verwahrer`, die wie eine Börse behandelt wird. Das Etikett der Quelle für Rang 1 steht dort mit Datum 2027-01-02. Nur in dieser Datei steht der Name, nie auf Karte, Seite oder im PDF.
- **`scripts/kohorte.py`:** `verwahrer` gehört zu den Kategorien, die aus der Kohorte der 100 größten Adressen entfernt werden, wie `boerse`, `pool`, `miner` und `bruecke`. `data/kohorte.json` hat noch keine Messpunkte, also ändert sich keine gespeicherte Reihe.
- **`scripts/cheat_sheet.py`, Zahl 1:**
  - Zahl 1 ist die größte Adresse ohne Börsen-, Pool-, Miner-, Brücken- oder Verwahrer-Etikett. Der Lauf sucht in den ersten 50 Rängen und überspringt solche Adressen.
  - Ein unbekanntes Etikett oder die Kategorie `offen` **vor** der ersten passenden Adresse hält den Lauf weiter an. Die Abbruchzeile nennt dann den Rang.
  - Die Prüfungen gegen den Kontostand (Einheit, Kontostand größer als 0, mehr als der nächste Rang) gelten jetzt für den gezählten Rang.
  - Das Deckblatt nennt den gezählten Rang, zum Beispiel „rank 6, counted · 4 jan“.
  - Bei einem Wert von 1 zu mehr als 18 hat das Münzbild drei Reihen mit kleineren Münzen, damit nichts unter die Bildzeile läuft. Bis 18 bleibt das Bild wie in den Ausgaben 1 bis 3, der Selbsttest vergleicht das.
- **Ausgaben bis Dezember 2026 behalten ihren Text.** Die Dezember-Seite auf /whales ändert sich durch den Nachtrag nicht, `whales_seite.py --pruefen` meldet „passt“.

**Die Karte ab Januar**, Probe mit den Rängen aus dem Abzug vom 27.12., Stichtag 4.1.2027 angenommen:

- **Satz:** „the biggest wallet without an exchange, pool, bridge or custodian label holds about one in every 45 KAS, rank 6 of the 10,000 largest addresses on 4 jan 2027.“
- **How to read it, die Bruchzeile:** „the last edition counted rank 1 of the list on 12 dec 2026. this edition leaves out addresses with an exchange, pool, bridge or custodian label, so this number does not continue it.“
- **Signal to watch:** „large amounts leaving it, or a different address at the top.“
- Kein Name, keine Besitzer, keine Motive. Der Selbsttest prüft, dass weder das Etikett noch Börsennamen noch eine Adresse in Ergebnis, Karte, PDF oder Teaser stehen. Die Textregeln von `content_wache` sind grün.
- Die Bruchzeile steht nur in der ersten Ausgabe mit der neuen Regel. Ab Februar steht dort, wie gezählt wird.

**Neue Fälle im Selbsttest** (`cheat_sheet.py --selbsttest`, 0 Fehler):
- Verwahrer und Börsen werden übersprungen, die größte Adresse ohne solches Etikett zählt.
- Die Karte sagt die Regel in einem Satz.
- Der Bruch zur Dezember-Ausgabe steht in einer Zeile mit Datum.
- Kein Name des Verwahrers, keine Adresse, keine Doppelpunkte, Gedankenstriche oder Pfeile.
- Die Karte besteht die Textregeln.
- Im Februar gibt es keine Bruchzeile mehr, die Regel bleibt.
- Rang 1 mit Börsen-Etikett wird übersprungen (bisher hielt der Lauf an).
- Ein unbekanntes Etikett vor der ersten passenden Adresse hält an, mit Rang.
- Nur Börsen unter den ersten 50 bricht ab.
- Münzbild 18, 45 und 60: alle Münzen über der Bildzeile.
- Das Deckblatt nennt den gezählten Rang.
- PDF und Teaser tragen keinen Namen des Verwahrers.

Die Selbsttests von `whales_seite`, `richlist_log` (51 Fälle) und `weekly_facts` sind grün. `kohorte.py --selbsttest` meldet einen Fehler, „data/kohorte.json auf stand“. Den meldet `main` genauso, er kommt nicht aus diesem PR.

## A. Ursache von Lauf 15

- **Lauf:** 53110159957, am 1.1.2027 um 09:00 Berlin, Handstart durch den Takt von c2, Kopf `f957a99`.
- **Verlauf:** Der Selbsttest war grün, „termin pruefen“ setzte dran=1, SCHARF stand auf „nein“.
- **Die ABBRUCH-Zeile im Wortlaut**, im Schritt „bauen und melden“, Exit 2:

  ```
  ABBRUCH zahl 1, rang 1 traegt bei der quelle das etikett 'unlost.money' (kategorie unbekannt), Ben entscheidet
  ```

- **Kein alter Stichtag.** Die Zehn-Tage-Frist ist nicht beteiligt und unverändert (`FRIST_TAGE = 10`).
- **Was vor dem nächsten Lauf passieren muss:** Die Quelle ist frisch (Rangliste höchstens 2 Tage alt). Es fehlt nur die Kategorie für das neue Etikett, siehe Frage 1. Ein Skript kann das nicht selbst lösen, ohne zu raten.

## B. Veröffentlichen am 1.

**Wie es jetzt gebaut ist:**
- **Eine Stelle entscheidet:** `scripts/cheat_sheet.py` mit der Funktion `monatslauf()`, aufgerufen über `--monatslauf`, im neuen Job `vorab` von `cheat-sheet.yml`, nach dem Muster aus `tn14-zaehlung.yml`.
- **Takt von c2**, am 1. um 09:00 Berlin: `ausloesen.sh` gibt jetzt `start=takt` mit. Veröffentlicht wird nur, wenn drei Dinge zusammenkommen:
  - `CHEAT_SHEET_LIVE` steht auf „scharf“,
  - heute ist in Berlin der 1.,
  - der Monat hat noch keine Ausgabe im Log.

  Holt c2 den Takt am 2. nach (`Persistent=true`), baut der Lauf nur.
- **Ersatz-Zeitplan von GitHub:** vier Termine am 1., um 07, 08, 11 und 14 Uhr UTC. GitHub startet sie in diesem Konto 6 bis 20 Stunden später.
  - Ein Lauf baut nur, wenn er noch am 1. in Berlin startet (bis 23:59) und der Monat noch keine Ausgabe hat.
  - Sonst endet er im Job `vorab` still und grün, ohne Bau und ohne Meldung.
  - Der Bau-Job hängt an `vorab` und läuft dann gar nicht erst an.
- **Von Hand:** veröffentlicht nur mit `veroeffentlichen` und „scharf“, wie bisher.
- **Keine zweite Ausgabe am selben Tag:** `vorab` lässt keinen zweiten scharfen Lauf zu, auch nicht von Hand. Dazu verweigert `festschreiben()` selbst eine zweite Ausgabe am selben Berliner Tag. Die Läufe stehen in einer `concurrency`-Gruppe nacheinander, deshalb sieht der zweite den Commit des ersten.
- **Ohne „scharf“** baut jeder Weg nur und schickt das Paket VON HAND, wie bisher.
- **Kommentar im Workflow:** Er sagt jetzt, wer veröffentlicht, und nennt 4 offene Zahlen statt 2.

**Selbsttest** (`cheat_sheet.py --selbsttest`, 0 Fehler), neu:

| Fall | Ergebnis |
| --- | --- |
| Takt am 1. mit scharf | veröffentlicht |
| Takt am 1. ohne scharf | baut nur |
| Takt am 2. | baut nur |
| Ersatz-Cron am 1. um 17:18 Berlin, Monat leer | holt nach |
| Ersatz-Cron am 1. ohne scharf | baut nur |
| Ersatz-Cron nach der Ausgabe | endet still (nachholen nur einmal) |
| Ersatz-Cron am 2. um 00:30 Berlin | endet still |
| 23:59 Berlin am 1. | holt noch nach |
| zweite Ausgabe am selben Tag, auch von Hand | nein |
| von Hand am 4.1. mit veroeffentlichen und scharf | veröffentlicht |
| von Hand ohne eins von beiden | nie |
| Probe | veröffentlicht nie |
| `festschreiben()` bei zweiter Ausgabe am selben Tag | verweigert |

**Job `vorab` mit schlankem Checkout**, in einer Kopie nur mit `scripts/` und dem Log getestet, am 2.1.:

```
monatslauf, dran nein, scharf nein, ersatzlauf am 2027-01-02 berlin, nachgeholt wird nur am 1.
monatslauf, dran ja, scharf nein, takt, aber nicht der 1.
monatslauf, dran ja, scharf nein, von hand, veroeffentlichen an, CHEAT_SHEET_LIVE ist nicht scharf
monatslauf, dran ja, scharf nein, von hand, veroeffentlichen an, probe veroeffentlicht nie
```

**Probelauf aus der festen Probe** (`--bauen --aus scripts/cheat-sheet-probe.json`, ohne Melden):

```
edition 1, graphics/cheat-sheet/kaspa-pulse-cheat-sheet-edition-1.pdf, 372406 byte
instagram, 10 seiten unter graphics/cheat-sheet/kaspa-pulse-cheat-sheet-edition-1-instagram, kontrast alle ab 7:1
teaser, 4 seiten und 2 anzeigen, alle pruefungen gruen
```

Nichts ist in `data/` oder auf der Webseite geschrieben.

**Nach dem Merge auf c2:** `sudo /opt/kaspa-pulse/deploy/c2/setup.sh nachziehen`. Es kommt kein neuer Timer dazu, `ausloesen.sh` wird beim nächsten Takt aus dem Repo gelesen. Wichtig ist die Reihenfolge: Die Workflow-Datei mit der Eingabe `start` muss auf `main` stehen, bevor der Takt `start=takt` schickt, sonst antwortet GitHub mit 422. Beides steht in diesem einen PR.

## C. Januar nachholen

**Voraussetzungen:**
- Frage 1 ist entschieden (Weg b) und steht mit diesem PR in `data/label-kategorien.json`.
- Dieser PR ist gemergt.
- `CHEAT_SHEET_LIVE` steht auf `scharf`. Lesen konnte ich die Variable nicht, der Proxy sperrt den Pfad. Lauf 14 hat am 12.12. veröffentlicht, also stand sie damals auf „scharf“.

**Klicks:**
1. GitHub, Repo kaspa-pulse, Reiter Actions, links „cheat sheet“.
2. „Run workflow“, Branch `main`.
3. `veroeffentlichen` anhaken, `edition` leer lassen, `aus_probe` und `whales_probe` nicht anhaken, `start` auf `hand`.
4. „Run workflow“. Im Job `vorab` muss dann „dran ja, scharf ja, von hand, veroeffentlichen an“ stehen.

**Was danach stehen muss** (bei einem Lauf am Mo 4.1.2027):

- **Ausgabe:** `edition 4 · january 2027` im PDF, auf /whales „the january edition, numbers as of 4 jan 2027“.
- `data/cheat-sheet-log.json` hat eine Zeile `n 4, monat 2027-01` mit den Stichtagen.
- **Stichtage je Zahl**, keiner älter als 10 Tage:

  | Zahl | Stichtag |
  | --- | --- |
  | 1 größte Wallet ohne Börsen-, Pool-, Brücken- oder Verwahrer-Etikett | 4.1.2027, Rangliste höchstens 2 Tage alt, Umlauf vom selben Tag. Nach dem Abzug vom 27.12. wäre es Rang 6 mit etwa 2.2 %, den Wert zählt der Lauf |
  | 2 KAS auf Börsen | der letzte Wochenpunkt (Sonntag) vor dem Lauf |
  | 3 unbewegt | der letzte volle Tag, 3.1. |
  | 4 Halter ab 100 KAS | der letzte Wochenpunkt |
  | 5 Reward-Stufe | 4.1.2027. Nach dem Schritt vom 4.1. zeigt sie „around 3 feb, estimate“ und „1.73 to 1.64 KAS per block“, ohne Uhrzeit. Bei einem Lauf am 3.1. stünde dort noch „around 4 jan“. |
  | 6 neue Coins zu Gebühren | der letzte Tag im Tageslog |
  | 7 Hashrate | die letzten 7 Tage bis 3.1. |
  | 8 Covenants | der letzte Wochenpunkt |

- **Offen auf /whales:** die Zahlen 1, 2, 4 und 7, gesperrt bleiben 3, 5, 6 und 8. Die Seite sagt „4 of the 8 are open here“.
- Die Bruchzeile vom 12.12. erscheint im Januar nicht mehr. Stattdessen nennt Zahl 1 den Bruch zur Dezember-Ausgabe: „the last edition counted rank 1 of the list on 12 dec 2026. …“. Das Deckblatt sagt „rank 6, counted · 4 jan“, falls Rang 6 der erste passende bleibt.

## D. Zahl 1 und die offenen Zahlen

**Zahl 1, mit Jahr:**
- Der Satz auf der Karte nennt jetzt das Jahr, „rank 1 of the 10,000 largest addresses on 12 dec 2026“ statt „on 12 dec“.
- Ebenso die Bruchzeile, „until 12 dec 2026 this was the address labelled entity x“.
- /whales ist aus dem gespeicherten Dezember-Stand neu gebaut, nur dieses Wort hat sich geändert. `whales_seite.py --pruefen` meldet „passt“.
- **Neu gezählt:** Rang 1 nach dem Wechsel laut den Abzügen vom 13.12. bis 27.12., siehe Frage 1. Die Zahl für die Januar-Karte zählt erst der Lauf selbst, live und mit Stichtag.

**Wie viele Zahlen auf /whales offen sind:**
- Es sind 4: 1, 2, 4 und 7. Gesperrt sind 3, 5, 6 und 8 (`whales_seite.OFFEN`, `cheat_sheet.TEASER_OFFEN`, Ben 11.12.2026).
- Der Kommentar im Workflow mit „2 offen, 6 gesperrt“ war von vor dem 11.12. und ist in diesem PR berichtigt.

## E. Was für das Cheat Sheet oder die „8 numbers“ wirbt (nur gelesen, nichts geändert)

| Automatik | wo | wie oft je Woche |
| --- | --- | --- |
| Wochenpost weekly numbers, Zeile „free cheat sheet plus these numbers by email every monday“ | Discord, Telegram ohne diese Zeile | 1 (Mo) |
| Wochen-Karussell, letzte Seite mit „cheat sheet delivered after email confirmation.“ (`look_motor.plan_woche`) | Instagram | 1 (Mo 19:00), ruhte 14. bis 27.12. |
| Top 5 wallets, dieselbe letzte Seite (`wallets_woche`) | Instagram | nur an freigegebenen Samstagen, bisher einmal (12.12.) |
| Cheat-Sheet-Teaser, 4 Seiten und 2 Anzeigenbilder, „free by email, link in bio“ | Paket VON HAND, nichts automatisch gepostet | 0 automatisch, einmal im Monat als Paket |
| Kurzlinks /ig, /yt, /x, /threads, /discord mit Kampagne `cheatsheet` | Profile, kein Post | dauerhaft, kein Post |
| Anmeldeblöcke „get the 8 kaspa numbers whales watch“ | Seiten von kaspapulse.com | dauerhaft, kein Post |

- Mittwochs-Story, einfache Story Di und Do, Tagesbild, Threads, Zahl des Tages und X werben nicht für das Cheat Sheet.
- **Ergebnis:** Automatisch geposteter Hinweis ist es zweimal je Woche, Montag auf Discord und Montag auf Instagram, an einem Top-5-Samstag dreimal. Für „höchstens einmal je Woche“ müsste einer der beiden Montagshinweise weg. Ich habe nichts geändert.

## Prüfungen

- **Selbsttests:** `cheat_sheet` 0 Fehler, `whales_seite` alle bestanden.
- **`whales_seite.py --pruefen`:** passt.
- **Workflow:** gültiges YAML, die Jobs `vorab` und `bauen`. `ausloesen.sh` besteht `sh -n`.
- **Textregeln:** Die einzige geänderte sichtbare Zeile ist das Jahr in Zahl 1. Die Wachen des Selbsttests für Karte und /whales sind grün.
- **Secret-Scan:** `python3 scripts/secret_scan.py --bereich origin/main..HEAD` ohne Fund.

## Prüfung des ganzen PR durch Claude (2.1.2027)

**Gefunden und behoben:**
- **Doppelte Ausgabe bei wartenden Läufen.** `actions/checkout` holte `github.sha`, den Stand beim Auslösen. Ein Ersatz-Cron, der in der `concurrency`-Gruppe hinter dem veröffentlichenden Lauf wartet, hätte das Log ohne dessen Ausgabe gelesen und ein zweites Mal veröffentlicht. Die Sperre in `festschreiben()` liest dasselbe Log und hätte nicht gegriffen.
  - **Behoben:** Beide Jobs checken jetzt `ref: github.ref_name` aus, also den Stand des Branches beim Start. Weil die Gruppe ganze Läufe nacheinander abarbeitet, sieht der zweite Lauf den Commit des ersten.

**Geprüft, in Ordnung:**
- **Ohne „scharf“** setzt `vorab` immer „scharf nein“. Der Commit-Schritt hängt an `SCHARF == 'ja'`, also wird nichts geschrieben und nichts veröffentlicht, wie bisher.
- **Schedule ohne Eingaben:** `inputs.*` sind leer. `!inputs.whales_probe` ist wahr, `START` fällt auf „hand“, der Zweig `schedule` wird vorher genommen.
- **Der Job `vorab`** hat nur Leserechte. Er braucht keine Secrets und keine Pakete (nur die Standardbibliothek und `zoneinfo`). Getestet mit einer Kopie nur aus `scripts/` und dem Log.
- **Keine neuen Rechte, keine neuen Secrets.** Der Takt schickt ein Feld mehr (`start=takt`), `takt.sh` kann das schon.
- **Die Korrektur einer Ausgabe** (`--korrektur-senkung`) läuft über `korrektur_festschreiben()` und ist von der Tagessperre nicht betroffen.
- **Die Ausgaben 1 bis 3** und die Dezember-Seite auf /whales bleiben unverändert, bis auf das Jahr in Zahl 1. `whales_seite.py --pruefen` meldet „passt“.
- **Secret-Scan:** nichts gefunden, keine Adresse in einer Datei.

**Bleibt, ohne Änderung:**
- **Sonderfall am 1.:** Startet ein Ersatz-Cron pünktlich um 08:00 Berlin und veröffentlicht, baut der Takt um 09:00 danach nur und schickt ein Paket VON HAND, ohne zu veröffentlichen. Nach den Läufen vom 1.1. (6 bis 20 Stunden Verspätung) ist das unwahrscheinlich.
- **Ein Fehler im Job `vorab`** meldet sich nicht in #ops-log, weil der Schritt „rot nach ops-log“ im Bau-Job steht. Der Lauf ist dann in Actions rot.
