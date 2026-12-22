# Bericht 12.12.2026: Cheat Sheet, Börsen-Stichtag und Abbruch von Lauf 13

Auftrag von Ben vom Sa 12.12.2026. Geändert sind nur `scripts/kaspalytics.py` und `scripts/cheat_sheet.py`. Keine Workflow- und keine c2-Datei ist angefasst, und nichts ist veröffentlicht.

## Offene Fragen, ganz oben

### 1. Entity X ist seit heute leer, der Lauf bricht jetzt bei Zahl 1 ab
- **Befund:** Beim Probelauf meldet die Kaspa REST API für die Adresse von Entity X einen Kontostand von 0 KAS und 0 UTXOs.
- **Abgänge am 12.12.:** Es gab 8 Abgänge, netto 1,585,601,888 KAS, der erste um 07:39 UTC. Gezählt habe ich das selbst aus den Transaktionen der Adresse in der Kaspa REST API.
- **Folge im Skript:** Zahl 1 rechnet auf Seite 1 „about one in N“ aus dem Kontostand. Mit 0 KAS brach der Bau bisher mit einer Division durch null ab.
- **Was ich geändert habe:** `z_entityx` bricht jetzt sauber mit Namen ab, so wie die anderen Wachen: „ABBRUCH entity x, kontostand 0 KAS laut kaspa rest api, zahl 1 wartet auf bens entscheidung“.
- **Was das nicht ist:** keine inhaltliche Lösung. Was Zahl 1 bei einem leeren Kontostand zeigt, entscheidest du. Ich deute die Abgänge nicht.
- **Damit gilt:** Der Lauf „cheat sheet“ mit `veroeffentlichen` bricht auch nach diesem Fix ab, jetzt bei Zahl 1 statt bei Zahl 2. Es geht nichts raus, und die Seite /whales bleibt auf November.

### 2. „moment“ oder „bestand“ für Zahl 2, ab Januar?
Zahl 2 liest ihre Stempel um einen Tag anders als die Zahlen 3 und 4, siehe Punkt 1 unten. Soll das bleiben, oder soll Zahl 2 ab der Januar-Ausgabe wie die anderen auf „bestand“ gehen? Der Wechsel würde jeden Wochenpunkt um einen Tag verschieben, deshalb nicht still und nicht jetzt.

### 3. Takt und Cron veröffentlichen nie von selbst
Das betrifft Punkt 6 unten, nur als Vorschlag. Willst du das ändern? Das ginge nur über eine Workflow- oder c2-Datei, also als eigener PR an dich.

## Ursache von Lauf 13, nachgeprüft
- **Die Stempel:** Ich habe `supply/exchange-holdings` am 12.12. selbst gelesen, 1.200 Punkte. Deine Beobachtung stimmt:

| Stempel | Datum des Stempels | fehlender Tag |
|---|---|---|
| 2026-11-30T00:00:01.398Z und 2026-11-30T23:59:57.437Z | 30.11. zweimal | 01.12. |
| 2026-12-05T00:00:01.300Z und 2026-12-05T23:59:57.786Z | 05.12. zweimal | 06.12. |
| 2026-12-07T00:00:00.398Z und 2026-12-07T23:59:58.432Z | 07.12. zweimal | 08.12. |

- **Warum der Sonntag fehlte:** `z_boersen` liest die Reihe mit der Art „moment“. `kaspalytics.stichtag()` kannte diese Art bis heute nicht und nahm deshalb das reine Datum des Stempels. Bei mehreren Stempeln an einem Datum gewinnt der spätere.
- **Folge:** Für Sonntag 06.12. gab es keinen Punkt. Die Wochenreihe endete am 29.11., und am 12.12. war der Stichtag 13 Tage alt. Die Zehn-Tage-Wache hat zu Recht abgebrochen.

## 1. Die Regel, und warum „moment“ und „bestand“ verschieden sind

### Wo sie sitzt
- Sie steht an einer Stelle, in `kaspalytics.stichtag(label, "moment")`.
- Sie gilt für einen Stempel ab dem 30.11.2026 (`MOMENT_AB`), der in der letzten Stunde vor Mitternacht liegt, also ab 23:00 UTC. Ein solcher Stempel trägt den Folgetag. Jeder andere Stempel behält seinen Tag.
- Damit trägt jede Messung den Tag, den sie eröffnet, so wie es die Stempel kurz nach Mitternacht immer taten.
- Nur das Cheat Sheet liest mit „moment“, kein anderes Skript ändert sein Verhalten.

### Ergebnis an der echten Reihe ab 29.11.
- Jeder Tag kommt genau einmal vor, keiner fehlt und keiner ist doppelt.
- Der 06.12. ist die Messung 2026-12-05T23:59:57.786Z.
- Die Messung 2026-12-07T23:59:58.432Z gehört zum 08.12.

### Warum erst ab dem 30.11.
- In der Reihe liegen 112 Stempel um 23:59, davon 109 vor dem 30.11.
- Zwei davon liegen auf einem Sonntag, an dem auch ein Stempel kurz nach Mitternacht liegt: der 06.09. und der 04.10.2026. Bisher gewann dort der spätere Stempel.
- Der 04.10. ist der Börsen-Stichtag von Ausgabe 1, beide Sonntage stehen in der Wochenreihe von Ausgabe 2.
- Ohne Grenze hätte die Regel beide Wochenpunkte still getauscht, am 04.10. zum Beispiel 3,781,925,849 gegen 3,792,226,980 KAS. Mit der Grenze bleibt alles bis zum 29.11. wie gehabt.

### Warum „moment“ und „bestand“
- **„bestand“:** Das ist die Regel vom 22.09.2026 im Kopf von `kaspalytics.py`. Eine Messung kurz nach Mitternacht ist der Stand vom Ende des Vortags und gehört dorthin. Die Zahlen 3 und 4 (unbewegte Coins, Halter), das Dashboard und weekly numbers lesen so.
- **„moment“:** Die Art kam am 11.10.2026 mit dem ersten Bau des Cheat Sheets (`5847f8eb`), ohne Begründung im Commit oder im Code. Weil `stichtag()` sie nicht kannte, galt bis heute das reine Datum. Praktisch heißt das: Der Wochenpunkt „Sonntag“ von Zahl 2 ist die Messung kurz nach Mitternacht AM Sonntag, also der Stand vom Ende des Samstags. Bei „bestand“ wäre es die Messung kurz nach Mitternacht am Montag.

### Soll das so bleiben?
- **Für die Dezember-Ausgabe ja.** So passt sie zu Ausgabe 1 und 2, und nichts verschiebt sich still.
- **Für später ist es deine Entscheidung (Frage 2).** Mit „bestand“ wäre der Stichtag 06.12. die Messung 2026-12-07T00:00:00.398Z, das sind 3,573,554,148 KAS, rund 12.8%. Jeder frühere Wochenpunkt würde ebenso um einen Tag wandern.

## 2. Ausgabe 1 und 2 verschieben sich nicht
Geprüft an der echten Reihe vom 12.12., alte Lesart (reines Datum) gegen neue Regel:
- **Tage:** Kein einziger Tag bis zum 29.11. hat einen anderen Wert, 0 Abweichungen.
- **Sonntage:** Alle 153 Sonntage bis zum 29.11. sind Zeichen für Zeichen gleich.
- **Ausgabe 1 und 2:** Die Börsen-Stichtage laut `data/cheat-sheet-log.json`, 04.10. (Ausgabe 1) und 25.10. (Ausgabe 2), sind unverändert, ebenso ihre Werte, 3,781,925,849 und 3,722,422,346 KAS.
- **Gespeicherte Reihe von Ausgabe 2:** Die 12 Wochenpunkte aus `data/cheat-sheet-edition-2-probe.json` (09.08. bis 25.10.) habe ich mit der neuen Lesart nachgerechnet, 0 Abweichungen.

Die Wochenreihe des Probelaufs vom 12.12., die 12 Punkte für Zahl 2:

| Sonntag | KAS | Anteil | Stempel |
|---|---|---|---|
| 20.09. | 3,790,083,168 | 13.677% | 2026-09-20T00:00:01.765Z |
| 27.09. | 3,751,975,653 | 13.533% | 2026-09-27T00:00:02.761Z |
| 04.10. | 3,781,925,849 | 13.634% | 2026-10-04T23:59:59.533Z, wie bisher |
| 11.10. | 3,783,448,915 | 13.634% | 2026-10-11T00:00:00.330Z |
| 18.10. | 3,812,397,097 | 13.732% | 2026-10-18T00:00:02.788Z |
| 25.10. | 3,722,422,346 | 13.402% | 2026-10-25T00:00:02.461Z |
| 01.11. | 3,628,988,452 | 13.059% | 2026-11-01T00:00:03.351Z |
| 08.11. | 3,599,365,889 | 12.947% | 2026-11-08T00:00:04.048Z |
| 15.11. | 3,726,056,174 | 13.397% | 2026-11-15T00:00:07.769Z |
| 22.11. | 3,714,794,435 | 13.351% | 2026-11-22T00:00:09.139Z |
| 29.11. | 3,723,424,481 | 13.376% | 2026-11-29T00:00:11.541Z |
| **06.12.** | **3,612,893,282** | **12.974%** | 2026-12-05T23:59:57.786Z, neu |

## 3. Selbsttest mit den sechs Stempeln
- **`kaspalytics.py --selftest`:**
  - Ohne Regel fallen die sechs Stempel auf drei Doppeltage. Mit Regel ergeben sie 30.11., 01.12., 05.12., 06.12., 07.12. und 08.12., keiner doppelt, und der 06.12. ist da.
  - Kurz nach Mitternacht, 09:00 und 22:59 bleiben auf ihrem Tag. 23:00 zählt zum Folgetag.
  - Der Monats- und der Jahreswechsel stimmen.
  - Vor dem 30.11. bleibt 23:59 auf seinem Tag (04.10., 06.09., 29.11.).
  - „bestand“ ist unverändert.
- **`cheat_sheet.py --selbsttest`:** `z_boersen` mit einer Reihe aus den echten Stempeln ab 30.11., am 12.12. gelesen.
  - Der Stichtag ist der 06.12., mit dem Wert der Messung 2026-12-05T23:59:57.786Z.
  - Ohne Regel endet die Reihe am 29.11., so wie in Lauf 13.
  - Die Wochenpunkte bis 29.11. sind gleich, jeder ist ein Sonntag und keiner doppelt.
  - Die Zehn-Tage-Wache lässt den 06.12. am 12.12. durch, 6 Tage. Den 29.11. hält sie auf, 13 Tage.
  - Neu ist auch der saubere Abbruch bei Entity X mit 0 KAS.
- **Ergebnisse:**
  - `kaspalytics` ok, 50 Fälle
  - `cheat_sheet` 0 Fehler
  - `weekly_numbers` alle bestanden
  - `address_thresholds_log` ok, 34 Fälle
  - `covenants_log` ok, 44 Fälle
  - `whales_seite` alle bestanden

## 4. Die Zehn-Tage-Wache
Sie ist unverändert, `FRIST_TAGE = 10` und `frische_pruefen` wie bisher.

## 5. Was die Dezember-Ausgabe für Zahl 2 zeigen wird
- **Wert:** Stichtag 06.12.2026, 3,612,893,282 KAS. Das ist ein Anteil von 12.974% am Umlauf, auf der Karte steht „13.0%“, „of all KAS, about one in eight“, „3,612,893,282 KAS · 6 dec 2026“.
- **Text der Karte:** Er kommt aus dem Probelauf: „coins on exchanges can be sold fast. that share has slipped from 13.7% in september to 13.0% on 6 dec.“ Er enthält keine Deutung einer Ursache.
- **Der große Rückgang ist noch nicht drin:** Der Fall von rund 3.71 Mrd. am 04.12. auf rund 3.28 Mrd. liegt zum größten Teil nach dem Stichtag. Die Messung 2026-12-07T23:59:58.432Z mit 3,277,604,225 KAS gehört zum 08.12. Bis zum 06.12. sind es 3,711,734,748 (04.12.) → 3,635,512,468 (05.12.) → 3,612,893,282 (06.12.), gegen den 29.11. minus 3.0%. Die Dezember-Ausgabe zeigt also 3.61 Mrd. Der Rückgang auf 3.28 Mrd. erscheint frühestens mit dem Stichtag 13.12. in der Januar-Ausgabe.
- **Prüffenster:** Für Zahl 2 hat `cheat_sheet.py` kein Wertefenster. Geprüft werden nur die Frische (10 Tage), mindestens 4 Wochenpunkte und ein gemeinsamer Stichtag mit dem Umlauf. Das Fenster in `kaspalytics.FENSTER` (1 Mio. bis 30 Mrd.) gilt nur für weekly numbers. Weder der Wert vom 06.12. noch 3.28 Mrd. würden also aufgehalten. Ein Fenster gegen Sprünge gibt es für Zahl 2 nicht. Soll eins dazukommen, ist das ein eigener Auftrag.

## 6. Warum die Läufe 11 und 12 grün waren, ohne zu veröffentlichen (nur gelesen)
| Lauf | Start | Auslöser | SCHARF | Zeile „termin pruefen“ |
|---|---|---|---|---|
| 11 | 02.12. 03:50 UTC | schedule | ja | „es ist 04:00 Berlin, gebaut wird um 09:00. nichts zu tun“ |
| 12 | 02.12. 05:19 UTC | schedule | ja | „es ist 06:00 Berlin, gebaut wird um 09:00. nichts zu tun“ |

- **Die zwei Crons waren verspätet:** Sie sind für den 1.12. um 07:00 und 08:00 UTC angelegt, also 08:00 und 09:00 Berlin. GitHub hat sie erst am 02.12. um 04:00 und 06:00 Berlin gestartet, rund 20 Stunden zu spät.
- **Die Stundenprüfung ließ deshalb nichts bauen:** Sie lässt einen Cron-Lauf nur um 09:00 Berlin bauen. Beide setzten `dran=0` und endeten grün, ohne Bau. SCHARF stand auf „ja“, kam aber nie zum Zug.
- **Der Takt von c2 baute, veröffentlichte aber nicht:** Das war Lauf 10, am 01.12. um 08:00 UTC, also 09:00 Berlin, als `workflow_dispatch` ohne Eingaben, so steht es in `deploy/c2/taktgeber/ausloesen.sh`. Im Workflow gilt `SCHARF` bei `workflow_dispatch` nur mit `veroeffentlichen=true`. Lauf 10 lief deshalb mit „SCHARF: nein“, baute Ausgabe 3 mit `--bauen --melden` und schickte sie VON HAND. Veröffentlicht wurde nichts.
- **Damit veröffentlicht am 1. des Monats keiner der drei Wege von selbst.** Der Takt darf nicht, und die Crons dürfen nur genau um 09:00 Berlin.
- **Widerspruch:** Der Kommentar in `ausloesen.sh` sagt, der Workflow ersetze die Datei der Webseite, wenn CHEAT_SHEET_LIVE auf „scharf“ steht. Der Takt gebe bewusst nichts mit, damit keine zweite Stelle entsteht. Der Workflow verlangt für einen Lauf vom Takt aber zusätzlich `veroeffentlichen`. Diese zweite Stelle gibt es also doch, und der Takt erfüllt sie nie.
- **Vorschlag, nicht umgesetzt (Frage 3), eine der beiden Änderungen:**
  - a) `ausloesen.sh` gibt `veroeffentlichen=true` mit. Das ist eine c2-Datei. Die Variable CHEAT_SHEET_LIVE bleibt die eine Stelle, an der es hängt, denn der Workflow verlangt sie weiter.
  - b) Die Bedingung `SCHARF` in `cheat-sheet.yml` lässt einen Lauf vom Takt zu. Das ist eine Workflow-Datei. Dazu käme bei den Crons statt „genau 09“ „ab 09 am 1. oder 2., wenn noch nicht gebaut“.

## Probelauf
- **Live ohne Veröffentlichen:** `python3 scripts/cheat_sheet.py --probe` am 12.12.
  - Alle acht Stichtage sind frisch: entityx 12.12., boersen **06.12.**, unbewegt 11.12., halter 10.12., senkung 12.12., gebuehren 12.12., hashrate 11.12., covenants 10.12.
  - `frische_pruefen` ist grün.
- **Live mit Bauen:** `--bauen` am 12.12. hält danach mit dem neuen Abbruch bei Zahl 1, Entity X 0 KAS (Frage 1). Vor dem Fix stürzte derselbe Bau mit einer Division durch null ab.
- **Aus der festen Probe:** `--bauen --aus scripts/cheat-sheet-probe.json` ist grün.
  - Es entstanden PDF, Deckblatt und 10 Instagram-Seiten, die Kontrastprüfung ist grün.
  - Teaser: alle Prüfungen grün.
- **Nichts geschrieben:** Keine Datei in `data/` und keine Webseite ist verändert. `git status` zeigte nach den Läufen nur die zwei Skripte und diesen Bericht.
- **Secret-Scan:** `python3 scripts/secret_scan.py --bereich origin/main..HEAD` ohne Fund. Keine Adresse steht im Bericht.

## Kopf
Die Änderung steht in `56894bc1` auf main `cfb8a388`. Dieser Bericht liegt als eigener Commit darauf. Branch `fix/cheat-sheet-boersen-stichtag`.
