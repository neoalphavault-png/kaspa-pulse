# Bericht 07.12.2026: Sammeltext vom Mo 7.12., vier Punkte

## Offene Fragen

### 1. Punkt 3 (Top 5 wallets): Woher sollen die Bewegungen kommen?
Die Whales-Seite führt keine Bewegungen einzelner Wallets. `whales/index.html` und `data/whales-stand.json` tragen die 8 Zahlen des Cheat Sheets: Entity X, Börsenbestand, unbewegte Coins, Halter, Reward-Schritt, Gebühren, Hashrate und Covenants. Eine Rangliste der Woche lässt sich daraus nicht bauen. Ich habe deshalb noch nichts gebaut. Zur Wahl stehen drei Wege:

- **A. Ranglisten-Archiv `data/richlist/`** (wöchentlicher Abzug der Top 10.000 aus `api.kaspa.org/addresses/top`). Damit ginge es bis Fr 11.12. Drei Haken:
  - Der Kopf von `richlist_log.py` und `data/richlist-log.json` sagt „stufe 1, nur archiv, nichts davon ist veröffentlicht“. Eine Veröffentlichung braucht deine Freigabe.
  - Die Abzüge laufen sonntags gegen 11:45 UTC, nicht Sa bis Fr. Und es ist die Netto-Änderung des Kontostands, nicht die bewegte Menge. Wer 10 Mio. raus- und 9 Mio. reinschickt, steht mit 1 Mio. drin.
  - Probe 29.11. auf 6.12., nur Beträge: −70,061,738 KAS, −19,865,789, +17,829,228, −17,604,300 und −16,140,554 KAS. Alle fünf Adressen tragen in der API ein Label, sehr wahrscheinlich Börsen. „Das Label der Seite“ wäre dann ein Börsenname. Ist das für dich ein Name oder ein neutrales Label?
- **B. Eigene Kettenlesung der großen Transaktionen Sa bis Fr UTC**, wie beim Entity-X-Tracker, aber für alle Adressen. Damit stimmen Zeitraum und „bewegte Menge“ genau. Es ist aber ein neuer Zähler, bis Fr 11.12. nicht verlässlich fertig.
- **C. Nur Entity X:** Das ist eine Wallet und keine Rangliste.

Mein Vorschlag ist A als „largest balance changes of the week“, Sonntag auf Sonntag, mit „wallet 1 bis 5“ statt Labels und der Quelle „source kaspa rest api“. Vorher braucht es deine Freigabe, das Archiv dafür zu öffnen. Sagst du bis Mi 9.12. Bescheid, steht der Entwurf bis Fr 11.12. 12:00.

### 2. Punkt 2: Vorrang und Ausweichen, so richtig?
- **Vorrang:** Am Di und Fr geht der Alltagsvergleich vor eine Entity-X-Bewegung und vor den Plan. Der Tag der Reward-Senkung und die Countdown-Tage gehen vor den Alltagsvergleich.
- **Kollision mit der Zahl des Tages:** Trägt die Zahl des Tages an einem Di oder Fr die Blöcke (`blocks_per_day`), ist Form 4 an dem Tag gesperrt. Das Bild fällt dann auf die normale Rotation zurück, ohne Alltagsvergleich. In den letzten 60 Tagen war das 1 Mal so.
- **Annahmen:** Nacht 8 Stunden, Mittagspause 30 Minuten. Beide stehen im Bild in der Datumszeile.

## Punkt 1: Story für Mi 9.12., kaspa-pulse#371
- **Erledigt.** `scripts/karussell.py`: „full explainer on YouTube“ steht nur noch mit einem Feld `video`, das eine YouTube-Adresse trägt. Sonst fehlt der Satz auf Titelseite und in der Caption.
- Der Haken hängt die große Zahl nicht mehr an, wenn der Satz sie schon nennt. Das Datum steht nur einmal.
- Die Story ist neu gebaut und angesehen. Die Caption lautet jetzt „Our forecast from 7 days out missed by 63 seconds.“ und „The story of the reward step on 5 Dec, counted by Kaspa Pulse.“
- `data/karussell-story.json` ist unverändert.
- Einzelheiten stehen im Nachtrag von `berichte/2026-12-06-story-9-12.md`.
- **Kopf:** `a615605f` auf Branch `story/2026-12-09`, darauf der Nachtrag `6ebbbf98`.

## Punkt 2: Zahl des Tages am Di und Fr mit Alltagsvergleich
„Das Bild“ ist die Instagram-Tagesgrafik aus `scripts/tagesgrafik.py`. Das Bild vom 3.12. war dort Form 4, „285,000 blocks while you slept“.

- **Rotation:** Ab Fr 11.12. nimmt die Rotation am Dienstag und Freitag Form 4. Die Reihenfolge steht oben unter Frage 2.
- **Freitag:** die Nacht, wie bisher, „N blocks while you slept“, die gemessene Blockrate auf 8 Stunden umgerechnet.
- **Dienstag, neu:** die Mittagspause, „N blocks during your lunch break“, auf 30 Minuten umgerechnet. Kopf „YOUR LUNCH BREAK“ (die volle Zeile passt nicht in die Breite), Frage „how many fit into your lunch break?“, Pointe „the chain did not take a lunch break“. Gerundet wird unter 100.000 auf Hunderter, sonst auf Tausender.
- **Herkunft:** Die Blockrate ist in jedem Lauf über 10 Minuten gemessen. Deshalb steht „counted by kaspa pulse“ dabei, nicht „computed“. Keine Echtzeitwörter, kein Kurs, keine andere Chain. Die Wachen prüfen das, der Selbsttest auch.
- **Übrige Tage:** unverändert. Form 4 aus der normalen Rotation bleibt die Nacht. Weil Form 4 dann in der Woche schon lief, nimmt die Rotation sie an den anderen Tagen praktisch nicht mehr.
- **Selbsttest `tagesgrafik.py`, neue Fälle:**
  - Fr 11.12. und Di 15.12. nehmen Form 4, Fr 4.12. und Di 8.12. noch nicht.
  - Der Mittwoch ist kein Alltagstag.
  - Der Alltag schlägt Entity X, Countdown und Reward-Tag schlagen den Alltag.
  - Ohne Form 4 geht die Rotation weiter.
  - Dienstag: Mittagspause im ersten Satz, auf 30 Minuten umgerechnet.
  - Freitag: die Nacht im ersten Satz, auf 8 Stunden umgerechnet.
  - Keine Echtzeit, kein Kurs, keine fremde Chain.
- **Angepasster alter Test:** „90 Tage ohne doppelte Form in einer Woche“ nimmt Form 4 an Alltagstagen aus. Dort ist sie gewollt zweimal die Woche.
- **Zwei Beispielbilder,** aus einer Probemessung mit 9.9 Blöcken je Sekunde gebaut. Das ist ein Probewert, keine Messung.
  - `berichte/bilder/2026-12-07-alltag-freitag.png`: Fr 11.12., „285,000“, „WHILE YOU SLEPT“, Caption „285,000 blocks while you slept.“
  - `berichte/bilder/2026-12-07-alltag-dienstag.png`: Di 15.12., „17,800“, „YOUR LUNCH BREAK“, Caption „17,800 blocks during your lunch break.“
- **Prüfung:** Selbsttests `tagesgrafik.py`, `instagram.py`, `number_of_day_data.py` und `karussell.py` ohne Fehler. Kein Workflow geändert.
- **Kopf:** `76da8e85` auf Branch `feature/alltag-di-fr`, auf main `6fd9ce1c`. Dieser Bericht liegt als eigener Commit darauf.
- **Merge vor Fr 11.12. 07:00 Berlin,** sonst läuft der erste Freitag noch nach der alten Rotation.

## Punkt 3: Top 5 wallets für Sa 12.12.
- Noch nicht gebaut. Die Quelle ist offen, siehe Frage 1.
- Kein Kopf.

## Punkt 4: „Peak Kaspa moments“ und „our rules“ am Mi 9.12.
- Notiert, beide sind gestrichen. Im Repo war für keins von beiden etwas angelegt, also gab es nichts zu entfernen.
- Der Mittwoch gehört der Story aus Punkt 1.
- Kein Kopf, keine Änderung.

## Secret-Scan
`python3 scripts/secret_scan.py --bereich origin/main..HEAD` ohne Fund, auf beiden Branches. Die Ergebnisse stehen in den PRs.
