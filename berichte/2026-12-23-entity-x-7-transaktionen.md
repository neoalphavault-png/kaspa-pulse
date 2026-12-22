# Entity X: 7 Transaktionen, 1,585,601,887 KAS, within one second

Auftrag Ben 22.12.2026. Umsetzung des Korrekturvorschlags aus Abschnitt 1 von `ablage/2026-12-30-d1-entity-x-daten.md`.
- **Die Zahl:** 7 Abgänge am 12.12.2026 von 07:39:45.626 bis 07:39:46.466 UTC leerten den ganzen Bestand von 1,585,601,886.59 KAS, gerundet 1,585,601,887.
- **Die bisherige 8:** Sie zählte 1 KAS mit, das 4 Sekunden danach einging und um 10:22 UTC wieder hinausging.

## Geändert

| Datei | Stelle | neu |
|---|---|---|
| `entity-x.html` | Lesetext „Until 12 dec 2026 …“ | „On 12 dec 2026 its whole balance of 1,585,601,887 KAS went out of it in 7 transactions within one second, and its balance after that day was 0 KAS, counted by Kaspa Pulse from the Kaspa REST API.“ |
| `entity-x.html` | Meta-Beschreibung, Open Graph, Twitter, WebPage- und Article-Schema (5 Stellen) | „… when its whole balance of 1,585,601,887 KAS left it in seven transactions within one second. Its deposits and every outflow, counted.“ |
| `entity-x.html` | FAQ „What is Entity X“, im ld+json und sichtbar | „… its whole balance of 1,585,601,887 KAS went out of it in seven transactions within one second, …“ |
| `entity-x.html` | Seitenskript bei Kontostand 0 | „balance 0 KAS after 12 dec 2026 · that day its whole balance of 1,585,601,887 KAS went out in 7 transactions within one second, counted by kaspa pulse“ |
| `whales/index.html` | Hinweis unter Zahl 1 | „until 12 dec this was the address labelled entity x. that day its whole balance of 1,585,601,887 KAS went out of it in 7 transactions within one second. since then …“ |
| `scripts/cheat_sheet.py` | `BRUCH` | `"kas": 1585601887, "tx": 7, "spanne": "within one second"`. Der Kommentar ist berichtigt (7 Abgänge, netto 1,585,601,886.59, die alte 8 erklärt). Der Kartensatz nimmt die Spanne auf, und der Selbsttest prüft den neuen Wortlaut und dass 1,585,601,888 und „8 transactions“ nicht mehr vorkommen. |
| `data/whales-stand.json` | `bruch` | `kas` 1585601887, `tx` 7, `spanne` „within one second“. `whales_seite.py --pruefen` meldet „whales/index.html passt“, Seite und Datei stimmen überein. |

**Warum im Kopf „seven“ steht:** In Kopf und ld+json steht „seven“ statt „7“, im Lesetext, im Seitenskript und auf /whales die Ziffer.
- Die Kopf-Wache von `entity_x_page.py` sucht jeden gestempelten Wert der Seite auch im Kopf und im ld+json, damit er dort nicht einfriert.
- Einer dieser Werte ist zurzeit genau 7, die Zahl der Kleinstabgänge. Mit „7 transactions“ im Kopf schlug die Wache deshalb an.
- Die Wache abzuschwächen wäre der falsche Weg. Wenn du überall die Ziffer willst, geht das nur, wenn die Wache einstellige Werte überspringt. Das wäre eine eigene, kleine Änderung an `entity_x_page.py`.

**Seitenstand mitgezogen:** `seo_seiten.py` hat den Seitenstand von entity-x, `sitemap.xml` und `data/seiten-stand.json` neu geschrieben. Dabei kam auch `kaspa-tvl.html` mit. Dessen Stand hing schon auf main hinter dem Inhalt her (der Zahlenbot hatte die Seite heute geändert), `--pruefen` war auf main deshalb rot. Jetzt ist es grün.

## Geprüft
- **Textwachen:**
  - `content_wache.py --text` für alle neuen Sätze: grün.
  - `preis_wache.py entity-x.html whales/index.html`: 0 Verstöße.
  - Kein Echtzeitwort, kein Doppelpunkt, kein Gedankenstrich und kein Pfeil in den geänderten Sätzen.
- **Seitenprüfungen:**
  - `entity_x_page.py --check`: Prüfung ok. Der Abgleich im Browser ist zeichengleich, die Kopf-Wache findet 0 von 75 Werten.
  - `seo_seiten.py --pruefen`: alles auf Stand.
  - `whales_seite.py --pruefen`: passt.
- **Selbsttests:**
  - `cheat_sheet.py`: 0 Fehler.
  - `seo_seiten.py`: 0 Fehler.
  - `seo_faq.py`: ok.
  - `whales_seite.py`: alle Fälle bestanden.
  - `entity_x_page.py`: 56 Fälle ok.
- **Secret-Scan** über den Bereich: nichts gefunden.
- **Keine Workflow- und keine c2-Datei.**

## Fundstellen im Repo nach der Änderung
Gesucht habe ich nach „8 transactions“, „1,585,601,888“ und „1585601888“, in der PDF per Text-Auszug.

| Fundstelle | Was | Umgang |
|---|---|---|
| `kaspa-pulse-cheat-sheet.pdf` | die veröffentlichte Ausgabe 3 vom 12.12., Karte 1: „that day 1,585,601,888 KAS went out of it in 8 transactions“ | **nicht geändert.** Ein Neubau braucht den Bau mit Browser, der in dieser Sitzung nicht läuft (kein Playwright für Python). Die nächste Ausgabe nennt den Bruch nicht mehr, er steht nur in der Ausgabe direkt danach. Willst du die Ausgabe 3 berichtigt haben, baue ich sie aus der gespeicherten Probe neu, in einem eigenen PR. |
| `scripts/tagesgrafik.py:3130` | Testwert `"netto": -1585601888.0` im Selbsttest für Kontostand 0 | nicht geändert, der Wert wird nirgends angezeigt. Er prüft nur, dass Form 2 bei 0 KAS ausfällt. |
| `scripts/cheat_sheet.py:235` und `:2259` | der berichtigende Kommentar und die Prüfung, dass die alte Zahl nicht mehr erscheint | gewollt |
| `berichte/2026-12-12-cheat-sheet-boersen-stichtag.md`, `berichte/2026-12-12-cheat-sheet-zahl-1.md`, `berichte/2026-12-12-entity-x-folgen.md` | alte Berichte mit 8 und 1,585,601,888 | nicht geändert, sie sind der Stand vom 12.12. |
| `ablage/2026-12-30-d1-entity-x-daten.md` | erklärt die alte 8 | gewollt |
| `kaspa-covenants.html` | „12 jul · 8 transactions“ im Diagramm | andere Zahl, nicht betroffen |
| `newsletter/2026-12-07.html` | „or 8 transactions on 100 blocks“ | andere Zahl, alter Newsletter, nicht geändert |

Der Newsletter vom 14.12. sagt schon 1,585,601,887 KAS und „within one second“. Seiten, Erklärer und das Video vom 7.1. nennen damit dieselbe Zahl.
