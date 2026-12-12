# Bericht 12.12.2026: Cheat Sheet, Zahl 1 gemessen statt fest verdrahtet

Auftrag von Ben vom Sa 12.12.2026, nach PR #380. Geändert sind `scripts/cheat_sheet.py` und `scripts/whales_seite.py`. Keine Workflow- oder c2-Datei ist geändert, nichts ist veröffentlicht. Keine Adresse steht im Bericht, im Skript, in der Probe oder in einer Abbruchmeldung.

## Offene Fragen, ganz oben

### 1. Dieser PR setzt auf #380 auf
Der Branch `fix/cheat-sheet-zahl-1` enthält die zwei Commits von #380. Wird #380 zuerst gemerged, bleibt hier nur der Zahl-1-Commit übrig.

### 2. richlist-log bricht am So 13.12. um 03:15 UTC ab (nur gelesen, nicht geändert)
- **Warum:** `richlist_log.py` prüft die Einheit der Rangliste gegen Entity X auf Rang 0. Rang 0 ist nicht mehr Entity X, also bricht der Lauf ab und schreibt nichts.
- **Die Abbruchzeile nennt dabei die neue Adresse auf Rang 0 im Actions-Log.**
- **Vorschlag:** Den Anker auf „Rang 0 gegen seinen eigenen Kontostand“ umstellen, so wie es die neue Zahl 1 hier schon tut. Das wäre ein eigener PR, du entscheidest.
- **Auswirkung auf diese Ausgabe:** Der Cheat Sheet hängt davon nicht ab. Er liest die Rangliste live.

### 3. Ein künftiger Wechsel auf Rang 1 wird nicht automatisch als Bruch erkannt
- Der Bruch vom 12.12. steht als gezählte Tatsache fest im Skript (`BRUCH`).
- Einen späteren Wechsel könnte das Skript nur erkennen, wenn es die Adresse von Rang 1 speichert, auch nicht als Hash. Das tut es nach der Regel „keine Adresse in Dateien“ nicht.
- Die Karte sagt deshalb ab Januar allgemein „rank 1 can be a different address in the next edition“. Soll ein Wechsel erkannt werden, brauche ich deine Entscheidung, wie das ohne Adresse gehen soll.

### 4. Tagesgrafik Form 2 und die Seite entity-x.html lesen weiter die feste Adresse
- **Form 2:** Siehe Liste A. Form 2 lief diese Woche schon. Ab der Woche vom 14.12. kann die Rotation sie wieder wählen, und dann zeigt sie 0.00 % oder teilt durch null.
- **entity-x.html:** Die Seite zeigt den Platzhalter, und ihr erster Satz „Entity X is the largest single Kaspa address“ stimmt nicht mehr.
- Beides ist nicht Teil dieses Auftrags.

## A. Wer liest den Kontostand von Entity X (gelesen am 12.12. gegen 13:45 UTC)
Bis Mo 14.12. 11:00 UTC (12:00 Berlin), Zeiten in UTC:

| Eintrag | nächster Lauf | mit 0 KAS | anhalten ohne Workflow-Datei |
|---|---|---|---|
| entity-x-heartbeat (Discord) | Sa 12.12. 14:07 | zeigt 0, mit dem Abgang und einem Dollarwert | Actions, „Disable workflow“ |
| richlist-log | So 13.12. 03:15 | bricht ab, schreibt nichts | Actions, „Disable workflow“ |
| entity-x-alert (c2) | alle 15 min | nicht betroffen, meldet nur Änderungen | Dienst auf c2 |
| entityxcostbasis und entity_x_page | Mo 14.12. 03:00 | zeigt alten Wert, `balance_kas` wird leer | Actions, „Disable workflow“ |
| entityxoutflows | Mo 14.12. 03:20 | zeigt die 8 Abgänge, gezählt | Actions, „Disable workflow“ |
| entity-x.html | live | Platzhalter statt Zahl, der erste Satz stimmt nicht mehr | nur über eine Änderung der Seite |
| /whales | statisch | zeigt alten Wert mit Datum (Ausgabe November) | nicht nötig |
| cheat sheet | auf Befehl | bricht ab (#380). Mit diesem PR misst er Rang 1 | `CHEAT_SHEET_LIVE` |
| Tagesgrafik, Instagram-Bild, Threads | So und Mo 06:30 | nicht betroffen, Form 2 lief schon am 07.12. | `IG_STOPP`, `IG_MODUS`, `THREADS_LIVE` |
| number of day | So und Mo 08:12 | nicht betroffen, `whale_weight` fällt weg | – |
| dashboard weekly | Mo 05:37 | zeigt 0, aber nur im Datenblock von index.html, nicht sichtbar | Actions, „Disable workflow“ |
| monday briefing | Mo 06:17 | nicht betroffen | – |
| weekly send, weekly numbers | Mo ab 13:55 | nach dem Fenster | – |
| Karussell Sa 12.12. | 14:00 | nicht betroffen, vergleicht die Sonntage 29.11. und 06.12. | `KARUSSELL_STOPP` |
| Story-Vorlage | Mo 06:45 | nicht betroffen | – |

## B. Zahl 1 neu

### B2. Rangliste vor dem Bau
Quelle ist `api.kaspa.org/addresses/top` mit dem Stand 12.12.2026 12:40 UTC, die Etiketten kommen von `/addresses/names`:

| Rang | Bestand | Anteil am Umlauf | Etikett der Quelle |
|---|---|---|---|
| 1 | 1,591,076,403 KAS | 5.712 % | keins |
| 2 | 762,709,855 KAS | 2.738 % | Gate.io |
| 3 | 711,245,534 KAS | 2.553 % | Kraken |

- Rang 1 trägt kein Börsen-Etikett, dein Haltepunkt greift also nicht.
- Gezählt: Keiner der 8 Abgänge vom 12.12. ging direkt an die Adresse auf Rang 1.

### B1. Wie Zahl 1 jetzt gemessen wird (`z_entityx`, Schlüssel bleibt wegen Log und Frischeprüfung)
1. Die Rangliste und das Etikettenverzeichnis werden live gelesen, mit denselben Endpunkten und Formprüfungen wie `richlist_log.py`. Die Rangliste darf höchstens 2 Tage alt sein.
2. Trägt Rang 1 ein Etikett der Kategorie Börse, Pool, Miner, Brücke oder offen (laut `data/label-kategorien.json`), oder ein Etikett, das dort nicht steht, hält der Lauf an. Die Meldung nennt das Etikett, nie die Adresse.
3. Der Kontostand von Rang 1 wird live über `/addresses/{adr}/balance` gelesen. Er muss auf 1 % zum Betrag in der Rangliste passen, das ist die Einheitenprobe. Er darf nicht 0 sein und nicht unter dem Betrag von Rang 2 liegen.
4. Der Umlauf wird live über `/info/coinsupply` im selben Lauf gelesen. Kontostand und Umlauf haben damit denselben Stichtag.
5. Die Herkunft lautet „counted by kaspa pulse“.
6. Die Adresse verlässt die Funktion nie. Die Probe trägt nur Stichtag, Kontostand, Umlauf, den Stand der Rangliste, Rang, Etikett („entity x“ oder leer) und den Bruch.

### B3. Die Zeile zum 12.12. auf der Karte
Unter „how to read it“, nur Gezähltes:

> until 12 dec this was the address labelled entity x. that day 1,585,601,888 KAS went out of it in 8 transactions. since then a different address is rank 1, so this number does not continue the last edition.

- Sie nennt keine Empfänger, keine Deutung, keinen Besitzer und keinen Kurs.
- Statt „left“ steht „went out of it“, weil die Wache auf /whales „left“ als Druckwort ablehnt.
- „Signal to watch“ lautet jetzt „large amounts leaving it, or a new address at rank 1.“
- Das alte „and where they land“ ist weg, ebenso „it has never been named“.

### B4. Wie die Karte den Bruch zeigt
- **Keine Reihe:** Zahl 1 hat keine Reihe und keinen Vergleichswert zur Vorausgabe. Die Karte zeigt nur den Wert vom Stichtag mit den Münzen „one in 18“. Es gibt also keinen Pfeil und kein „von 5.5 % auf 5.7 %“.
- **Die Bruchzeile sagt es ausdrücklich:** Die alte Wallet endet am 12.12., seitdem ist eine andere Adresse Rang 1, und die Zahl setzt die letzte Ausgabe nicht fort. So liest sich der Wert nicht als Bewegung derselben Wallet.
- **Wann die Zeile erscheint:** Nur wenn der Stichtag von Zahl 1 in der Vorausgabe (`data/cheat-sheet-log.json`) vor dem 12.12. liegt. Das gilt für die Dezember-Ausgabe, deren Vorausgabe November den Stichtag 01.11. hat. In der Januar-Ausgabe fällt sie weg.
- **Deckblatt:** Zahl 1 trägt dort jetzt „rank 1, counted · 12 dec“ statt „entity x · …“.
- **/whales:** Die Seite zeigt die Bruchzeile unter dem Datum von Zahl 1, nur wenn es einen Bruch gibt. Die Herkunft lautet dort „counted by kaspa pulse from the ranking of the 10,000 largest addresses, balance and supply as of 12 dec 2026“.
- **Ältere Ausgaben bleiben, wie sie sind:** Ausgaben ohne Rangliste (Oktober, November) behalten ihren alten Text. Die Novemberseite /whales, aus `scripts/cheat-sheet-probe.json` neu gebaut, ist Pixel für Pixel gleich der Fassung ohne diesen PR.

### B5. Saubere Abbrüche
Alle Abbrüche haben einen Namen, keiner enthält eine Adresse:
- Rangliste nicht lesbar, etwa bei 503, falscher Form oder einem Stand älter als 2 Tage
- Kontostand 0, der Abbruch aus #380, jetzt auf Rang 1 bezogen
- Einheit passt nicht, oder der Live-Wert liegt unter Rang 2

### B6. Selbsttests
- **`cheat_sheet.py --selbsttest`:** 0 Fehler. Neu sind diese Fälle:
  - Rang 1 trägt das Etikett Entity X. Die Karte sagt „explorers call it entity x“, ohne Bruch.
  - **Rang 1 wechselt** zu einer anderen Adresse ohne Etikett. Wert und Stichtag kommen von der neuen Adresse, der Umlauf aus demselben Lauf, und die Karte nennt den Bruch wörtlich.
  - In Ergebnis und Karte steht keine Adresse. Die Kartentexte enthalten keinen Doppelpunkt, keinen Gedankenstrich und keinen Pfeil.
  - In der Januar-Ausgabe gibt es keine Bruchzeile.
  - Der Lauf hält an bei einem Börsen-Etikett und bei einem unbekannten Etikett.
  - Er bricht ab, wenn die Rangliste nicht lesbar ist (503), wenn sie zu alt ist, bei Kontostand 0, wenn die Einheit nicht passt und wenn der Live-Wert unter Rang 2 liegt.
  - Die Testadressen sind Marker wie „kaspa:probe-neu“, keine echten.
- **`whales_seite.py --selbsttest`:** alle bestanden.
- **`kaspalytics.py --selftest`:** ok, 50 Fälle.
- **Schon auf main rot, nicht durch diesen PR:**
  - `kohorte.py --selbsttest`, 1 Fehler: `data/kohorte.json` ist nicht auf Stand.
  - `richlist_log.py --selftest`: Der Rückfall liefert keine Zahl, weil der gespeicherte Stand von Entity X jetzt 0 ist.

## Probelauf ohne Veröffentlichen
- **`cheat_sheet.py --probe` am 12.12. gegen 13:38 UTC:** Alle acht Stichtage sind frisch.
  - entityx 12.12., boersen 06.12., unbewegt 11.12., halter 10.12.
  - senkung 12.12., gebuehren 12.12., hashrate 11.12., covenants 10.12.
  - In der Probe steht keine Adresse.
- **Zahl 1:** 1,591,076,403 KAS bei einem Umlauf von 27,856,005,569 KAS, beide vom 12.12. Das sind 5.712 %, auf der Karte „5.7%“, „about one in every 18 KAS“.
- **`--bauen --aus <probe>`:** grün.
  - PDF Ausgabe 3, Deckblatt und 10 Instagram-Seiten, Kontrast überall ab 7:1.
  - Teaser mit 4 Seiten und 2 Anzeigen, alle Prüfungen grün.
  - Seite 2 und das Deckblatt habe ich angesehen. Eine erste, längere Quellenzeile lief in „kaspapulse.com“ hinein. Sie ist jetzt wieder „counted by kaspa pulse · supply as of 12 dec 2026“.
- **`whales_seite.py --aus <probe> --edition 3 --vorschau`:** gebaut und angesehen, die Bruchzeile steht unter dem Datum.
- **Nichts geschrieben:** Keine Datei in `data/` und keine Webseite ist verändert.
- **Secret-Scan:** `python3 scripts/secret_scan.py --bereich origin/main..HEAD`, 4 Commits, nichts gefunden. Keine echte Adresse im Diff.

## Kann „cheat sheet“ mit veröffentlichen laufen?
Ja, sobald #380 und dieser PR gemerged sind. Der Probelauf vom 12.12. baut alle 8 Zahlen grün. Liest der Lauf am So 13.12., gilt Stichtag 13.12., und die Bruchzeile bleibt drin.

Wenn er doch abbricht, dann mit Namen, und nichts geht raus. Möglich ist das in drei Fällen:
- Rang 1 trägt dann ein Börsen-Etikett.
- Die Rangliste ist älter als 2 Tage.
- Rang 1 bewegt sich zwischen Rangliste und Kontostand um mehr als 1 %.

## Kopf
`db9cc9cd` (Zahl 1) auf `e6362147` (#380) auf main `cfb8a388`. Dieser Bericht ist ein eigener Commit darauf. Branch `fix/cheat-sheet-zahl-1`.
