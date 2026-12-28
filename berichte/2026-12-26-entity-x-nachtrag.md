# Entity X, Nachtrag zu #408, Sa 26.12.2026

Nur `entity-x.html` und `scripts/entity_x_page.py`, keine Workflow-Datei. Zahlen aus `data/entity-x-costbasis.json` (Stand 24.12.2026).

## 1. Letzter echter Abfluss statt Staub

**Abflusstabelle, Satz unter der Tabelle:**
- **Vorher:** „Last outflow on 17 Dec 2026, 5 KAS.“ Das war eine Staubzeile.
- **Jetzt:** „The latest of them went out on 12 Dec 2026, 12,124,869 KAS.“ Er steht direkt hinter „The 29 real transfers total …“, „them“ meint also die echten Abflüsse.
- **Regel:** Gemeint ist der jüngste Abfluss ab 100,000 KAS, dieselbe Grenze, ab der die Tabelle eine Zeile nicht grau zeigt. Gibt es keinen echten Abfluss, steht dort der jüngste überhaupt.

**Kurzantwort im Zustand „Adresse leer“ (`bLeer`):**
- **Vorher:** „… had left it by 17 Dec 2026, the date of the latest outflow, …“
- **Jetzt:** „Counted by Kaspa Pulse, everything the address ever received went out again, all but a few coins by 12 Dec 2026, the date of the latest real transfer, and its balance in our count of 24 Dec 2026 is 0 KAS.“
- **Warum nicht wörtlich „had left it by 12 Dec 2026“:** Die letzte gezählte Einzahlung kam laut Datei am 17 Dec 2026, also nach dem 12.12. Nach dem letzten echten Abfluss gingen noch sechs Staubabflüsse hinaus, zusammen rund 117 KAS. „Alles war am 12.12. weg“ stimmt deshalb nicht ganz. Folgt auf den letzten echten Abfluss kein Staub mehr, schreiben Stempel und Seitenskript wie bisher „had left it by …“.

## 2. Ohne „net“
„about 138 KAS net together“ heißt jetzt „about 138 KAS in total“, im Stempel, im Seitenskript und im gestempelten Text der Seite.

## 3. Selbsttest
- **Vorher und nachher:** vorher 82 Fälle, jetzt 91, alle grün (`python3 scripts/entity_x_page.py --selftest`).
- **Neu geprüft:**
  - Ein Staubabfluss nach dem letzten echten Abfluss ändert weder Datum noch Betrag.
  - Die Kurzantwort im Zustand „Adresse leer“ nennt das Datum des letzten echten Abflusses.
  - Ohne echten Abfluss gilt der jüngste.
  - In keinem Satz steht „net“, der Staubsatz heißt „in total“.
  - Ein zweites Stempeln ändert nichts.
- **Stempel und Seitenskript gleich:** Die Browserprüfung `--check` vergleicht alle 25 Stellen und 45 Tabellenzeilen Zeichen für Zeichen mit dem Seitenskript in Chromium. Sie ist grün in allen vier Zweigen: zuverlässig, unzuverlässig, Rundung und der andere Zustand der Adresse. Die echte Datei endet mit zwei Staubabflüssen am 17.12., der neue Fall ist damit im Browser geprüft.

## Bewusst nicht geändert, bitte entscheiden
Die Notiz in der Kostenbox (`cbNoteLeer`) sagt „45 outflows went out, the latest on 17 Dec 2026.“ Der Satz zählt alle 45 Abflüsse einschließlich Staub, das Datum passt also zur Zahl. Soll dort auch der letzte echte Abfluss stehen, wäre es zum Beispiel „45 outflows went out, the latest real transfer on 12 Dec 2026“. Das ist eine kleine Änderung an derselben Stelle in beiden Dateien.

## Textregeln
- Keine Gedankenstriche, Doppelpunkte oder Pfeile in den neuen Sätzen.
- „Counted“ steht nur vor unserer eigenen Zählung.
- Neue Zahlen nur aus der Datei, mit Datum.
- Keine Adresse, keine Vermutung über Inhaber oder Absicht.

## Stempel der Seitendaten (neu gefasst am 27.12. nach dem Konflikt)
- **Was der PR jetzt stempelt:** nur `entity-x.html`. Dazu gehören die Zeile `lastmod` in `sitemap.xml` (2026-12-26) und der Eintrag `entity-x.html` in `data/seiten-stand.json` (Hash fa0ddf9c79d3ef54, Zeit 2026-12-26T21:36:01Z, gleich dem `dateModified` der Seite).
- **Von main übernommen:** `kaspa-mining.html`, `kaspa-tvl.html` und alle übrigen Einträge in `data/seiten-stand.json`. Der Branch ist per Merge-Commit auf main gebracht, ohne Force-Push.
- **Warum die beiden Stempel gewandert sind:**
  - **Ursache:** Die Bot-Läufe „seiten zahlen“ und „covenants log“ führen `seiten_zahlen.py` aus. Das Skript schreibt im Runner auch `kaspa-tvl.html` und `kaspa-mining.html` neu, danach hält `seo_seiten.py` den Hash dieser Fassung fest.
  - **Fehlende Seiten im Commit:** `git add` nimmt in „seiten zahlen“ `kaspa-tvl.html` nicht mit, in „covenants log“ fehlt `kaspa-mining.html`.
  - **Folge:** Auf main steht für beide Seiten ein Hash, der nicht zum committeten Text passt. Jedes spätere Stempeln hielt den unveränderten Text deshalb für neu und schrieb die Uhrzeit des eigenen Laufs hinein. So war es mein Lauf am 26.12., und so ist es jeden Morgen der Lauf „number of the day“.
- **Künftig:**
  - **In meinen PRs:** Ich nehme die Stempel nur für die Seiten mit, die der PR inhaltlich ändert. Alle anderen Dateien bleiben in der Fassung von main.
  - **An der Ursache:** Die beiden fehlenden Seiten gehören in das `git add` der zwei Workflows. Das ist eine Workflow-Änderung, also ein eigener PR, den Ben merged.
- **Prüfung `seo_seiten.py --pruefen`:**
  - **Ergebnis:** Sie bleibt im PR rot, aber nur mit `kaspa-mining.html`, `kaspa-tvl.html` und deren Einträgen in `data/seiten-stand.json`. Auf main ist sie genauso rot (am 27.12. lokal geprüft), aus dem oben genannten Grund.
  - **entity-x.html:** stimmt, Hash und Zeitstempel passen.

## Nachprüfung am 27.12. nach dem Merge von main
- **Selbsttest:** `python3 scripts/entity_x_page.py --selftest` ergibt „selftest ok, 91 faelle“.
- **Browser:** `python3 scripts/entity_x_page.py --check` ergibt „pruefung ok“. 25 Stellen und 45 Tabellenzeilen sind zeichengleich zum Browser, in allen vier Zweigen.
- **Neues Stempeln:** Ein erneuter Lauf von `entity_x_page.py` auf dem aktuellen `data/entity-x-costbasis.json` ändert `entity-x.html` nicht.
