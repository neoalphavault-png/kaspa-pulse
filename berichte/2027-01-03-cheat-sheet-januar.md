# Cheat Sheet, Januar-Ausgabe und Monatslauf

Auftrag von Ben vom Sa 2.1.2027. Branch `design/cheat-sheet-monatslauf`, ein PR, nicht selbst gemergt. Er ändert `.github/workflows/cheat-sheet.yml` und `deploy/c2/taktgeber/ausloesen.sh`, deshalb prüft Claude, Ben mergt und zieht c2 nach. Keine neuen Rechte, keine neuen Secrets, nichts gepostet. Keine Adresse steht in einer Datei.

## Fragen an Ben

### 1. Rang 1 heißt bei der Quelle seit dem 13.12. „unlost.money“. Wie soll Zahl 1 damit umgehen?

Davon hängt ab, ob die Januar-Ausgabe überhaupt erscheinen kann. Ohne deine Entscheidung bricht jeder Lauf wie Lauf 15 bei Zahl 1 ab, auch nach diesem PR.

**Befund:**
- Rang 1 ist seit dem 12.12. dieselbe Adresse. In den Ranglisten-Abzügen steht sie so:

  | Abzug | Bestand |
  | --- | --- |
  | 13.12. | 1,591,076,409 KAS |
  | 20.12. | 1,591,076,436 KAS |
  | 27.12. | 1,591,076,437 KAS |

- Das Etikett „unlost.money“ führt die Kaspa REST API seit dem Abzug vom 13.12. Es steht nicht in `data/label-kategorien.json`, deshalb hält der Lauf an.
- Laut Presse ist unlost.money eine Rückholplattform. Sie hat am 12.12. rund 1,59 Mrd. KAS aus 71 Wallets übernommen und zahlt seit dem 26.12. an Besitzer aus, die ihren Anspruch belegen ([Cryptobriefing](https://cryptobriefing.com/kaspa-wallet-emptied-ledger-signing-bug/), [TechFlow](https://techflowpost.com/en-US/newsletter/151310/unlost-money-first-1-04m-kas-fully-returned-1-586b-kas-verified), [RootData](https://www.rootdata.com/news/882125)).
- Die 71 Wallets habe ich nicht selbst gezählt. Nach der Regel „neue Etiketten nicht raten“ habe ich die Kategorie nicht eingetragen.

**Drei Wege:**
- **a) Kategorie `sonstige`.** Zahl 1 zeigt dann Rang 1 wie bisher, rund 5.7 %, ohne Etikett auf der Karte.
  - Aufwand: eine Zeile in `data/label-kategorien.json`. Damit geht der Januar am Mo 4.1.
  - Nachteil: Die Karte fragt „how much does the biggest wallet hold?“, und die Antwort ist ein Verwahrer fremder Coins.
- **b) Neue Kategorie `verwahrer`, die wie eine Börse behandelt wird.** Zahl 1 nimmt dann die größte Adresse ohne Börsen-, Pool-, Brücken- oder Verwahrer-Etikett.
  - Im Abzug vom 27.12. wäre das Rang 6 mit 615,527,852 KAS, etwa 2.2 %. Rang 2 bis 5 tragen Börsen-Etiketten (Gate.io, Kraken, Kraken, Bybit).
  - Die Karte müsste das in einem Satz sagen. Der Wert fällt von 5.7 % auf etwa 2.2 %, also gehört eine Bruchzeile dazu.
  - Aufwand: etwa drei Stunden mit Selbsttest, als Nachtrag zu diesem PR.
- **c) Kategorie `offen`.** Der Lauf hält weiter an, die Januar-Ausgabe kommt nicht.

**Empfehlung:** b, weil es zur bisherigen Regel passt. Börsen zählen nicht als „biggest wallet“, weil sie fremde Coins halten, und ein Verwahrer tut das auch. Wenn der Januar unbedingt am Montag stehen muss, a für Januar und b ab Februar.

### 2. Aus #380, Frage 2: Bleibt Zahl 2 bei der Lesart „moment“, oder geht sie auf „bestand“?

- **Worum es geht:** Zahl 2 (KAS auf Börsen) liest den Wochenpunkt „Sonntag“ als die Messung kurz nach Mitternacht am Sonntag. Die Zahlen 3 und 4 nehmen die Messung am Montag.
- **Empfehlung:** bei „moment“ bleiben.
  - Ein Wechsel verschiebt jeden Wochenpunkt um einen Tag, auch die schon veröffentlichten der Ausgaben 1 bis 3.
  - Gewonnen wäre nur ein gleicher Tag mit Zahl 3 und 4. Der Stichtag steht auf jeder Karte ohnehin dabei.
  - Seit #380 fehlt kein Sonntag mehr.

### 3. Aus #380, Frage 3: Takt und Cron veröffentlichen nie von selbst

- Das löst dieser PR, siehe B.
- **Empfehlung:** so mergen und c2 nachziehen.

### 4. Aufgabe D, wie ich sie gelesen habe

- „Zahl 5 Top 5 wallets“ passt zu keiner Karte im Cheat Sheet. Zahl 5 ist die Reward-Stufe, „Top 5 wallets“ war das Karussell vom 12.12., und der Wechsel auf Rang 1 betrifft Zahl 1.
- Ich habe D deshalb als **Zahl 1** gelesen, siehe D unten.
- Meinst du das Karussell, sag Bescheid.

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
- Frage 1 ist entschieden und die Kategorie für „unlost.money“ steht in `data/label-kategorien.json`.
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
  | 1 größte Wallet | 4.1.2027, Rangliste höchstens 2 Tage alt, Umlauf vom selben Tag |
  | 2 KAS auf Börsen | der letzte Wochenpunkt (Sonntag) vor dem Lauf |
  | 3 unbewegt | der letzte volle Tag, 3.1. |
  | 4 Halter ab 100 KAS | der letzte Wochenpunkt |
  | 5 Reward-Stufe | 4.1.2027. Nach dem Schritt vom 4.1. zeigt sie „around 3 feb, estimate“ und „1.73 to 1.64 KAS per block“, ohne Uhrzeit. Bei einem Lauf am 3.1. stünde dort noch „around 4 jan“. |
  | 6 neue Coins zu Gebühren | der letzte Tag im Tageslog |
  | 7 Hashrate | die letzten 7 Tage bis 3.1. |
  | 8 Covenants | der letzte Wochenpunkt |

- **Offen auf /whales:** die Zahlen 1, 2, 4 und 7, gesperrt bleiben 3, 5, 6 und 8. Die Seite sagt „4 of the 8 are open here“.
- Die Bruchzeile vom 12.12. erscheint im Januar nicht mehr, der Selbsttest „januar-ausgabe ohne bruchzeile“ prüft das.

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
