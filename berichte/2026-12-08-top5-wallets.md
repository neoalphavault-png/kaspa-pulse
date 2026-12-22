# Bericht 08.12.2026: Top 5 wallets für Sa 12.12., Entwurf

Auftrag von Ben vom 08.12.2026, Punkt 1 (Weg A freigegeben) und Punkt 2 (Vorrang beim Alltagsvergleich bestätigt, siehe unten). Ausgewertet wird im Wochenrückblick am So 13.12.

## Offene Fragen
1. **Zahl auf der Seite:** Die volle Zahl, zum Beispiel 70,061,738, passt nicht als große Zahl in die Seitenbreite. Die Wache von look_motor bricht dann ab. Die große Zahl steht deshalb in Millionen mit 2 Stellen, „70.06M“. Die volle Zahl in KAS steht direkt darunter im Satz, zum Beispiel „70,061,738 KAS less on 6 dec 2026 than on 29 nov 2026“. Passt das so, oder lieber nur die volle Zahl in kleinerer Schrift? Das wäre ein neues Layout.
2. **Im Entwurf heißt es noch „meme“:** Der Post läuft im Meme-Takt (Entwurf Sa 13:00, Post 15:00). Im Entwurf in #ops-log steht deshalb „ENTWURF karussell meme fuer 2026-12-12“, im Log `art meme`. Die Bilder und die Caption sind die Top 5. Ist das in Ordnung, oder soll ich die Art umbenennen? Dann müssten karussell.yml und die c2-Takte geändert werden, also ein eigener PR an dich.

## Was am Sa 12.12. passiert
- **Der Takt bleibt:** karussell.yml mit `art=meme`, Entwurf um 13:00, Post um 15:00 Berlin. Workflow und Takte sind unverändert.
- **Was der Takt baut:** `scripts/karussell_post.py` erkennt den freigegebenen Samstag (`wallets_woche.FREIGABE = {"2026-12-12"}`) und baut dann statt des Memes das neue Karussell aus `scripts/wallets_woche.py`. Die Meme-Sperre gilt an dem Tag nicht. Das Meme-Motiv ist seit dem 31.10. gepostet, und seitdem bleibt der Samstag leer.
- **Nur dieser Samstag:** Ab dem 19.12. gilt wieder alles wie vorher. Ein weiterer Samstag braucht deine Freigabe und einen Eintrag in FREIGABE.
- **Veto und Freischaltung wie immer:** Veto mit `KARUSSELL_STOPP=2026-12-12`. Scharf nur mit dem Takt und `KARUSSELL_LIVE`.

## Die Daten
- **Quelle:** das Ranglisten-Archiv, `data/richlist/2026-11-29.top.json.gz` und `2026-12-06.top.json.gz`, jeweils die Top 10.000 aus der Kaspa REST API. Beide Abzüge stammen von 11:43 UTC. Im Bild steht „source kaspa rest api“.
- **Zeitraum:** Sonntag auf Sonntag, der letzte Abzug vor dem Posttag gegen den eine Woche davor.
- **Was gezeigt wird:** die Netto-Änderung des Kontostands, nicht die bewegte Menge. Das Wort „moved“ kommt in keinem Text des Karussells vor, eine Wache prüft das. Ausnahme ist nur die feste Newsletter-Zeile „the kaspa numbers that moved“.
- **Gewertet:** nur Adressen, die in beiden Abzügen stehen, das sind 9.820. Je 180 Adressen kamen neu in die Liste oder fielen heraus. Für sie fehlt ein Stand auf der anderen Seite, deshalb zählen sie nicht.
- **Ergebnis 29.11. auf 6.12.2026:**

| Seite | Änderung | Richtung |
|---|---|---|
| wallet 1 | 70,061,738 KAS | weniger |
| wallet 2 | 19,865,789 KAS | weniger |
| wallet 3 | 17,829,228 KAS | mehr |
| wallet 4 | 17,604,300 KAS | weniger |
| wallet 5 | 16,140,554 KAS | weniger |

- **Labels:** Alle 5 Adressen tragen im Verzeichnis der API ein Label. Keines davon steht im Bild oder in der Caption.

## Keine Namen, keine Adressen
- **Benennung:** Die Wallets heißen „wallet 1 of 5“ bis „wallet 5 of 5“, nach der Größe der Änderung. Es gibt keine Labels, keine Börsennamen und keine Vermutung, wem eine Wallet gehört.
- **Adressen:** Sie werden nur für den Abgleich der zwei Abzüge gelesen und verlassen `rangliste()` nicht. Auch das Manifest des Entwurfs enthält keine Adresse, im Probelauf geprüft.
- **Die Wache in `wallets_woche.wache()` prüft jeden Text auf Seiten und Caption:**
  - keine Adresse (`kaspa:` oder eine lange Adressform);
  - keines der Labels aus den Verzeichnissen in `data/richlist/`;
  - kein „moved“;
  - dazu die Textregeln aus karussell (`text_pruefen`, `caption_pruefen`).

## Seiten
7 Seiten, Look v2 aus look_motor:
1. **Titelseite** im Look A-papier: „largest balance changes of the week“, „top 5“, der Zeitraum „29 nov to 6 dec 2026“, die zwei Abzüge mit Uhrzeit und die Quelle. Kein Diagramm.
2. **Seiten 2 bis 6, wallet 1 bis 5,** abwechselnd D-dunkel und D-hell. Jede Seite trägt:
   - den Rang, „wallet N of 5“;
   - die Änderung als große Zahl und voll in KAS mit „more“ oder „less“;
   - beide Daten;
   - „balance change between 2 weekly snapshots, source kaspa rest api“.
3. **Letzte Seite,** Newsletter im Look A-papier mit der Cheat-Sheet-Zeile aus kaspa-pulse#376 und dem Kurzlink kaspapulse.com/nl.

Bilder in `berichte/bilder/2026-12-08-wallets/`: `seite-1` bis `seite-7` und `bogen.png` mit allen Seiten auf einem Blatt. Sie sind aus den echten Abzügen gebaut, so wie der Takt sie bauen würde.

## Caption
Gebaut wird sie nach der Stimm-Regel, Plattform „meme“. Am Samstag wählt die Regel den Bauplan gegen den Stand des Tages. Im Probelauf war es zahl_zuerst:

```
70,061,738 KAS less in one wallet after a week.

The 5 largest balance changes among the top 10,000 wallets by balance from 29 Nov to 6 Dec 2026, source Kaspa REST API.

Weekly Kaspa numbers in our newsletter, link in bio.

#kaspa #kas #blockdag
```

Die anderen Baupläne:
- **beobachtung:** „One wallet ended the week with 70,061,738 KAS less.“
- **einordnung:** „A balance change is the difference between 2 snapshots, not a single transfer.“
- **pointe:** „5 wallets, 5 numbers, no names.“
- **frage:** „Which of these changes would you have guessed?“

Alle Baupläne bestehen `caption_pruefen`.

## Zu Punkt 2, Alltagsvergleich
Der Vorrang ist so umgesetzt, wie du ihn bestätigt hast. Seit kaspa-pulse#375 ist er auf main. Hier ist nichts zu ändern.

## Cheat-Sheet-Zeile
Die letzte Seite nutzt `newsletter_inhalt(cheat=True)` aus kaspa-pulse#376. Die Änderung an `scripts/look_motor.py` ist hier wortgleich enthalten, damit dieser PR für sich läuft. Egal, welcher PR zuerst gemergt wird, der zweite bringt an `look_motor.py` nichts Neues mehr.

## Prüfung
- **Selbsttest `wallets_woche.py`, 0 Fehler.** Er läuft mit einem Probe-Archiv aus erfundenen Adressen, nie veröffentlicht, und prüft:
  - Stichtage und Rangfolge;
  - neu dazugekommene und herausgefallene Adressen;
  - keine Adresse in der Rangliste;
  - 7 Seiten, Looks, Rang, Betrag, Datum und Quelle;
  - „more“ und „less“ statt eines Minuszeichens;
  - die Newsletter-Seite mit Cheat Sheet;
  - alle 5 Baupläne der Caption;
  - die Wache gegen Adresse, Label und „moved“ in Bild und Caption;
  - dass ein nicht freigegebener Tag stoppt.
- **Selbsttest `karussell_post.py`, 0 Fehler.** Neu sind diese Fälle:
  - Am 12.12. hält die Meme-Sperre die Wallets nicht auf, und es gibt kein Hintergrundmotiv.
  - Am 19.12. gilt wieder die Meme-Sperre.
  - Der Selbsttest von `wallets_woche` läuft mit, also auch im Schritt „selbsttest“ von karussell.yml, ohne Workflow-Änderung.
- **Selbsttests ohne Fehler:** `karussell.py`, `meme_wahr.py`, `stimme.py` und `look_motor.py`.
- **Probelauf:** `karussell_post.py entwurf --art meme --fuer 2026-12-12 --probe`, ohne Webhook, nichts gemerkt.
  - Es wurden 7 Seiten gebaut, alle Bildwachen grün.
  - Das Manifest enthält keine Adresse.
  - Keine Datei in `data/` wurde verändert.
- **Secret-Scan:** `python3 scripts/secret_scan.py --bereich origin/main..HEAD` ohne Fund.

## Kopf
Die Änderung steht in `e70c7d9c` auf main `d9ef5c2c`. Dieser Bericht liegt als eigener Commit darauf.
