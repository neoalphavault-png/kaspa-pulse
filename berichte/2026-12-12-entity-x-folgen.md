# Bericht 12.12.2026: Folgen von Entity X auf 0 KAS

Auftrag von Ben vom Sa 12.12.2026. Geändert sind diese Skripte und Seiten: `scripts/richlist_log.py`, `scripts/kohorte.py`, `scripts/tagesgrafik.py`, `scripts/entity_x_page.py`, `scripts/entity_x_costbasis.py` und `entity-x.html`. Dazu kommen `sitemap.xml` und `data/seiten-stand.json`, die `seo_seiten.py` neu gestempelt hat.

Keine Workflow- oder c2-Datei ist geändert. Keine neue Adresse steht im Repo, im Bericht, in einer Logzeile oder auf der Seite. Die Adresse von Entity X stand schon vorher in `entity-x.html` (Kasten „Verify it yourself“) und bleibt dort.

## Offene Fragen, ganz oben

1. **Der neue Text auf entity-x.html (Punkt 2):** Bitte lies ihn, bevor er auf main geht. Über den ersten Satz und den Platzhalter hinaus habe ich auch Titel, Beschreibung, Überschrift, Untertitel und zwei FAQ-Antworten geändert. Alle sagten, Entity X *ist* die größte Adresse.
2. **Heartbeat und Alert (Punkt 4):** Das ist nur ein Vorschlag, gebaut ist nichts. Soll ich ihn umsetzen?
3. **Form 2 mit der gemessenen größten Wallet (Punkt 3):** ebenfalls nur ein Vorschlag.
4. **data/kohorte.json ist seit dem 07.10. nicht neu geschrieben (Punkt 5):** Kein Workflow ruft `kohorte.py` auf. Soll die Datei neu gerechnet werden, und soll ein Lauf sie künftig schreiben? Das wäre eine Workflow-Änderung, also nur als Vorschlag.

## 1. richlist-log, fertig vor dem Lauf am So 13.12. um 03:15 UTC
- **Neuer Anker:** Rang 0 wird gegen seinen eigenen Kontostand über `/addresses/{rang 0}/balance` geprüft, wie Zahl 1 seit #381. Die Toleranz bleibt 1 %, die Prüfung auf einen Einheitenwechsel (Sompi) auch.
- **Kontostand 0 oder nicht abrufbar:** Ist der Kontostand von Rang 0 gleich 0, bricht der Lauf ab. Ist `/balance` nicht erreichbar, bricht er auch ab, weil es keinen Rückfall auf `entity_x_state.json` mehr gibt. Der galt nur für Entity X.
- **Keine Adresse in der Zeile:** Die neue Zeile im Log trägt `rang0_label` (Label oder null) statt `rang0_adresse`. Der Kopf des Logs nennt `referenz_rang0` mit `{rang 0}` statt der Adresse von Entity X. Ältere Zeilen bleiben, wie sie sind.
- **Keine Adresse in Meldungen:** Ausgabe und Abbruchzeilen nennen keine Adresse. Eine Meldung von `/balance`, die den Pfad enthält, wird zu „{rang 0}“. Die Ausgabe zeigt bei Rang 0 nur das Label oder „ohne label“.
- **Selbsttest, 51 Fälle, grün:**
  - neu „Rang 0 wechselt“ mit eigenem Kontostand, ohne Adresse in der Zeile
  - Rang 0 mit Label
  - Kontostand 0 bricht ab
  - Kontostand passt nicht zur Rangliste
  - `/balance` nicht abrufbar und 503
  - Jede Abbruchzeile wird auf „kaspa:“ geprüft. Die Testadressen sind Marker.
- **Warum der Lauf vorher auch so gescheitert wäre:** Der Workflow lässt `--selftest` vor dem Schnappschuss laufen. Dieser Test war auf main rot (siehe Punkt 5).
- **Trockenlauf gegen die echte API:** Am 12.12. um 13:40 UTC grün. Rang 0 hat 1,591,076,403 KAS gegen einen Kontostand von 1,591,076,403.20 KAS, Abweichung −0.20 KAS. Die Ausgabe enthält keine Adresse.

## 2. entity-x.html, neuer Text (bitte prüfen)
- **Alle Sätze:** Jeder Satz nennt nur Gezähltes mit Datum. Er enthält keine Empfänger, keine Deutung, nichts über Absicht oder Besitzer. Es gibt keine Gedankenstriche, Doppelpunkte oder Pfeile im Fließtext. „today“ und „current“ sind dort entfernt, wo ich Sätze geändert habe.
- **Was erhalten bleibt:** Die Geschichte der Seite (Einzahlungen, Abflusstabelle, Kostenrechnung, Theorien) bleibt stehen.

| Stelle | alt | neu |
|---|---|---|
| title, og, twitter, ld+json headline | Entity X Kaspa, The Biggest Wallet on the Chain | Entity X Kaspa, the Biggest Wallet until 12 dec 2026 |
| meta description (5 Stellen) | Entity X is the largest single Kaspa address. What it holds today, … | Entity X was the largest single Kaspa address until 12 dec 2026, when 1,585,601,888 KAS left it in 8 transactions. Its deposits and every outflow, counted. (155 Zeichen) |
| h1 | What is Entity X? Kaspa's biggest wallet, explained. | What is Entity X? Kaspa's biggest wallet until 12 dec 2026, explained. |
| Untertitel | One single address holds more $KAS than any exchange on earth. … | Until 12 dec 2026 one single address held more $KAS than any exchange. Here is everything that's actually verifiable about it, and nothing that isn't. |
| Kasten oben, Etikett | Entity X balance today | Entity X balance, read when the page loads |
| erster Satz, „The short answer“ | **Entity X is the largest single Kaspa address.** | **Until 12 dec 2026 Entity X was the largest single Kaspa address. On 12 dec 2026 1,585,601,888 KAS went out of it in 8 transactions, and its balance after that day was 0 KAS, counted by Kaspa Pulse from the Kaspa REST API.** |
| gleicher Absatz | … It is a share of circulating supply so large that in July 2026 it exceeded a third … | … In July 2026 it held more than a third of what all known exchanges held combined. |
| Fakt 1 und 2, Etikett | current balance, one address, … / share … held in this single wallet … | balance of this one address, read when the page loads, verifiable on any explorer / share of all circulating KAS in this single wallet, … |
| Verify it yourself | (labeled "Entity X", rank #1) | (labeled "Entity X", rank #1 until 12 dec 2026) |
| FAQ „What is Entity X on Kaspa?“, sichtbar und ld+json | Entity X is the largest single Kaspa address, one whale wallet whose owner is unknown. … | Entity X is the name block explorers gave one Kaspa address. Until 12 dec 2026 it was the largest single Kaspa address. On 12 dec 2026 1,585,601,888 KAS went out of it in 8 transactions, and its balance after that day was 0 KAS. Its deposits and its full outflow history are tracked on this page, read directly from the public Kaspa API. |
| FAQ „Who is the biggest Kaspa whale?“, sichtbar und ld+json | The largest known single wallet is the address the community calls Entity X. Its current share … | Until 12 dec 2026 the largest known single wallet was the address the community calls Entity X. Its balance after 12 dec 2026 was 0 KAS. The cheat sheet on kaspapulse.com/whales/ counts the biggest wallet anew each month, from the ranking of the 10,000 largest addresses. This page documents the on-chain record of Entity X without claiming certainty. |

**Der Platzhalter.** Das Seitenskript nahm einen Kontostand von 0 als „keine Daten“ und ließ den Platzhalter stehen. Jetzt gilt:
- **Kontostand 0:** Oben steht „0 KAS“, darunter „balance 0 KAS after 12 dec 2026 · that day 1,585,601,888 KAS went out in 8 transactions, counted by kaspa pulse“. Die Fakten lauten „0 KAS“ und „0%“, ohne Dollarwert.
- **Kostenbox:** „what the same coins are worth“ und „unrealized“ zeigen „—“ statt −100 %. Diese Regel steht gleich im Seitenskript und im Stempel (`entity_x_page.werte`), sonst fiele der Abgleich im Kostenlauf durch.
- **Kontostand über 0:** Bekommt die Adresse wieder KAS, zeigt die Seite wie bisher den Live-Wert.
- **Geprüft mit Playwright bei 390 px:** Ich habe die Seite einmal mit Kontostand 0 und einmal mit 1.586 Mrd. KAS geladen, die API-Antworten waren gestellt. Beide Fälle verhalten sich wie beschrieben.

**Gefunden und mit erledigt, damit der Kostenlauf am Mo 14.12. um 03:00 UTC nicht scheitert:**
- **Kostenrechnung:** `entity_x_costbasis.py` schrieb bei 0 KAS `balance_kas: null`. Dann hätte `entity_x_page.py` die Datei abgelehnt („reliable, aber … bestand fehlt“). Jetzt schreibt es 0. `null` heißt weiter „nicht abrufbar“ und bleibt ein Fehler.
- **KOPF-WACHE:** Der Stempel bricht ab, wenn ein gestempelter Wert auch im Kopf oder im ld+json steht. Zwei meiner ersten Fassungen lösten das aus: „rank 1“ im ld+json, und „12 Dec 2026“ im Titel, weil die Abflusstabelle ab Montag Zeilen vom 12.12. genau in diesem Format trägt. Beides ist umformuliert.
- **Simulierter Montag mit den 8 Abgängen:** Datei gültig, KOPF-WACHE ohne Fund.
- **Nicht lokal prüfbar:** `entity_x_page.py --check` braucht Chrome mit `--dump-dom`, und das hängt in dieser Umgebung, mit Chrome und mit Chromium. Im Runner läuft es am Montag wie bisher.
- **Keine weitere Seite betroffen:** Außer in week/, newsletter/ und archive/ sagt keine andere Seite, Entity X sei die größte Adresse.

## 3. Tagesgrafik Form 2
- **Bei 0 KAS:** `messen_2` wirft bei einem Kontostand von 0 ein `Stop` mit dem Grund „entity x kontostand 0 KAS laut kaspa rest api“. Die Rotation nimmt Form 2 dann heraus und wählt die nächste Form. Es gibt keine Division durch null und kein Bild mit 0.00 %.
- **Im Log:** Der Grund des Tages in `data/tagesgrafik-log.json` trägt dann den Zusatz „form 2 faellt aus (entity x kontostand 0 KAS laut kaspa rest api)“. Im Lauflog steht wie bisher „form 2 faellt heute aus: …“.
- **Selbsttest:** neuer Fall „form 2 bei kontostand 0 faellt aus, mit namen“, 0 Fehler. Die Discord-Meldungen im Test sind gestubbt, gesendet wurde nichts.
- **Vorschlag, nicht gebaut:** Form 2 zeigt künftig „the biggest wallet“, gemessen wie Zahl 1 im Cheat Sheet. Das wäre Rang 1 der Rangliste, mit eigenem Kontostand und Umlauf im selben Lauf, ohne Adresse. Die „letzte Bewegung“ bräuchte dann die Transaktionen dieser Adresse, nur im Speicher gelesen. Ein Wechsel auf Rang 1 würde wie in Punkt 6 erkannt und im Bild als „a different address is rank 1 since …“ benannt.

## 4. Heartbeat und Alert bei Kontostand 0 (nur gelesen)
**Heartbeat (`entity-x-heartbeat`, täglich 14:07 UTC, Discord):**
- **Sa 12.12., 14:07:** Er meldet den Abgang. Der gespeicherte Stand ist 1,585,601,886.59 KAS vom 12.12. um 07:01 UTC. Die Nachricht lautet „🔴 daily check. coins left the wallet / **1,585,601,887 KAS** left since the last check on 12 dec 2026, worth about $… / the wallet **now** holds **0 KAS** / movement reported, motive unknown.“
- **Ab So 13.12., täglich gleich:**
  - „⚪ daily check. nothing moved“
  - „entity x still holds **0 KAS**, unchanged since the last check on … at today's price of $… that stack is worth about **$0**.“
  - „the coin count did not move. only the dollar number does, because the market does.“
  - „every coin that ever left this wallet is counted at kaspapulse.com/entity-x.html.“
  - Der Satz wiederholt sich jeden Tag, mit „today“ und „$0“.

**Alert (c2, jede Minute in Fenstern von 15 Minuten):**
- **Bei 0 KAS bleibt er still.** Ein Kontostand von 0 gegen einen gespeicherten Stand von 0 ergibt die Zeile „no alert … delta +0 KAS“ und `STATE_CHANGED=0`. Er postet nichts.
- **Der Satz mit „now“:** Gepostet wird nur bei einem Abgang oder Zugang, und dann steht dort „now {x} KAS, was {y} KAS“.

**Vorschlag, nicht gebaut:**
- **Heartbeat still bei 0 gegen 0:** Steht der Kontostand bei 0 und der gespeicherte Stand auch, schickt er nichts. Er schreibt nur „entity x weiter 0 KAS, kein post“ ins Lauflog und speichert den Stand. Ein Zugang ab 1 KAS meldet er wie bisher grün.
- **„now“ ersetzen, Heartbeat:** „the wallet now holds **X KAS**“ wird zu „at this check the wallet held **X KAS**“, in Rot und in Grün.
- **„now“ ersetzen, Alert:** „now X KAS, was Y KAS“ wird zu „balance at this check X KAS, before Y KAS“. Dasselbe gilt für den Zugang.
- **Optional:** Den Dollarwert im Heartbeat bei 0 KAS ganz weglassen.

## 5. Die zwei Selbsttests, die auf main rot waren
**Richlist (`richlist_log.py --selftest`), Ursache Entity X:**
- **Was rot war:** Der Fall „der rueckfall liefert eine zahl“ verlangte, dass `scripts/entity_x_state.json` mehr als 1 Mrd. KAS enthält. Der Alert hat dort am 12.12. den Stand 0 gespeichert.
- **Reparatur:** Den Rückfall gibt es nicht mehr (Punkt 1), also fällt der Fall weg. Die neuen Fälle prüfen den Anker gegen Rang 0. Der Test ist grün, mit 51 Fällen.

**Kohorte (`kohorte.py --selbsttest`), andere Ursache:**
- **Was rot ist:** Der Fall „data/kohorte.json auf stand“. Die Datei wurde zuletzt am 07.10.2026 geschrieben, ihr letzter Messpunkt ist der 04.10. Das Log hat inzwischen 11 Wochen bis zum 06.12. Kein Workflow ruft `kohorte.py` auf, also veraltet die Datei jede Woche. Mit Entity X hat das nichts zu tun. Ich habe die Datei nicht neu geschrieben (Frage 4).
- **Die Stelle, die an Entity X hängt, ist repariert:** Ab dem Wochenstand vom 13.12. steht Entity X nicht mehr in der Rangliste. `rechne()` hätte mit „Entity X steht nicht in der kohorte“ abgebrochen, und der Selbsttest wäre mit `StopIteration` gestorben.
- **Jetzt:**
  - **Rechnung:** Steht Entity X nicht in der Rangliste, ist ihr Anteil 0, mit einer Warnung. Steht sie noch in der Rangliste, nur nicht in der Kohorte, bricht der Lauf weiter ab.
  - **Einheitsprobe im Selbsttest:** Sie vergleicht jetzt Rang 0 mit dem Kontostand des Laufs. Bis zum 06.12. war Rang 0 Entity X, das Ergebnis ist also dasselbe.
  - **Probe mit der echten Rangliste vom 12.12.:** Kohorte 20.34 %, Entity X 0 %, die Warnung steht da.
  - **Neuer Testfall:** „Entity X nicht in der rangliste“.

## 6. Späterer Wechsel auf Rang 1, Vorschlag in drei Sätzen
Beim Bau einer Ausgabe liest der Cheat Sheet aus dem Archiv `data/richlist/<datum>.top.json.gz` die Rangliste, die dem Stichtag der Vorausgabe am nächsten liegt. Er vergleicht nur im Speicher, ob deren Rang 0 dieselbe Adresse ist wie der heutige Rang 1. In die Probe und ins Log schreibt er nur „rang_1_gleich: ja/nein“ und das Datum der Vergleichsliste, nie eine Adresse, und bei „nein“ erscheint auf Karte und /whales automatisch die Bruchzeile mit den gezählten Abgängen der alten Adresse.

## Selbsttests und Proben
- **Selbsttests:**
  - `richlist_log.py --selftest`: ok, 51 Fälle
  - `entity_x_page.py --selftest`: ok, 56 Fälle, neu „bestand 0“
  - `tagesgrafik.py --selftest`: 0 Fehler
  - `kohorte.py --selbsttest`: 1 Fehler, „data/kohorte.json auf stand“, siehe Punkt 5
  - `cheat_sheet.py --selbsttest`: 0 Fehler
  - `whales_seite.py --selbsttest`: alle bestanden
  - `kaspalytics.py --selftest`: ok, 50 Fälle
  - `seo_seiten.py --selbsttest`: 0 Fehler
  - `entity_x_heartbeat.py --selftest`: 0 Fehler
  - `entity_x_alert.py --selftest`: alle bestanden
- **`seo_pruefung.py --gegen origin/main`:** 0 Fehler, 0 Warnungen. Der Titel hat 52 Zeichen, die Beschreibung 155.
- **`richlist_log.py --trocken`:** grün, ohne Adresse.
- **Versehentlicher Start:** `entity_x_costbasis.py` startete bei einem Aufruf mit `--help`, weil das Skript keine Argumente kennt. Es las 500 Transaktionen aus der öffentlichen API und brach am geschlossenen Ausgabe-Pipe ab, bevor es schrieb. `data/entity-x-costbasis.json` ist unverändert.
- **Secret-Scan:** `python3 scripts/secret_scan.py --bereich origin/main..HEAD`, siehe Kopf.

## Kopf
Auf main `675b98f4`. `5132f006` ist richlist-log, `50d61c08` sind Seite, Form 2, Kohorte und Kostenrechnung, danach kommt der Merge von main. Dieser Bericht ist ein eigener Commit darauf. Branch `fix/entity-x-folgen`.
