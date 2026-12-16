FÜR DAS FENSTER

# stil_mix-Sync-Fix als PR, Messung Weekly 16, Merge-Konflikt im Render-Branch des 17.12.

## 1. Fix-PR auf main

- **PR:** neoalphavault-png/pulse-studio#79
- **Branch:** `claude/vigilant-dirac-nw7b8p`, Head `1399b53`. Geändert ist nur `scripts/stil_mix.py`.
- **Bedarf:** jeder Erklärer und jede Weekly ab Mo 21.12.2026.
- **Ziel:** gemergt bis Fr 18.12. 16:00, vor dem Render der Weekly 17.
- **Beleg:** Im Erklärer vom 17.12. brach die Kapitel-Wache bei 89 Prozent ab. Block 6 lief 2,2 s vor.
- **Ursache:**
  - Jede Szene hat einen Bild-Nachlauf ohne Ton.
  - Der concat-Demuxer setzte die Tonspuren trotzdem lückenlos aneinander.
  - Dadurch kam die Stimme pro Block um etwa 0,45 s zu früh.
- **Änderung:**
  - Die Stimme wird je Szene als PCM auf die Bildlänge gekürzt oder mit Stille aufgefüllt.
  - Danach wird an jedem Blockanfang der Sync gemessen, per Kreuzkorrelation gegen die Stimme der Szene.
  - Ab 0,2 s Versatz ist das ein Abbruch mit Exit 1.
  - Dazu kommen der Modus `--messen` (nur messen) und ein `--selbsttest`.
- **Geprüft:**
  - Selbsttest OK. Der alte Weg wird mit −0,44 / −0,90 s gefunden und bricht ab, der neue liegt bei ±0,00 s.
  - Voller Lauf auf den Szenen vom 17.12.: Sync je Block +0,01 s, −16,2 LUFS, Kapitel und Länge 4:47 unverändert.
  - Secret-Scan sauber, keine Workflow-Datei angefasst.

## 2. Messung (nur gemessen, nichts ersetzt)

Werte sind der Versatz der Stimme am Blockanfang. Minus heißt: Die Stimme kommt zu früh.

- **Weekly 16 vom 14.12.:** hat denselben Versatz. Block 2 −0,40 · Block 3 −0,85 · Block 4 −1,31 · Block 5 −1,80 · Block 6 −2,31 s.
- **Erklärer vom 10.12. (NSA):** Block 2 −0,48 · Block 3 −0,92 · Block 4 −1,41 · Block 5 −1,88 · Block 6 −2,32 s.
  - Korrektur zum Bericht vom 15.12.: Dort stand „etwa 3 s“. Das war eine grobe Schätzung per Spracherkennung, gemessen sind es 2,3 s.
  - Er bleibt online, wie er ist (Ben, 16.12.).
- **Erklärer vom 17.12.:** höchstens −0,07 s, also unter der Grenze. Er wurde mit von Hand aufgefülltem Ton gemischt. Die abgenommene MP4 bleibt unverändert.

## 3. Merge-Konflikt, Render-Branch des 17.12.

- **Branch:** `review/erklaerer-2026-12-17-render`, Head `ce7c718`. Das ist ein Merge von main.
- **Konflikte nach Bens Vorgabe gelöst:**
  - `docs/kanal-links.md` und `kp/shorts/2026-w51/skripte.md` + `woche.json`: Stand aus main.
  - Ebenso `scripts/sheet.py`.
  - `kp/shorts/2026-w51/bauen.py` der alten Fassung ist entfernt. Main hat die Datei nicht.
- **Diff gegen main danach:** 78 Dateien, nur Zugänge, keine Änderung an bestehenden Dateien.
  - `ep/2026-12-17/`, 69 Dateien: Uploadpaket, Beschreibung, Kapitel, Untertitel (.srt), Kontaktbögen, Berichte (json), Bens Rohblöcke und Wortzeiten, render_all.sh und mix_all.sh.
  - Neun Szenendateien der Folge: `scenes/e17s1`–`e17s6.html`, `scenes/ep1217.js`, `scenes/_kopf17.inc`, `scenes/e17-lesungen.js`. Sie sind neu und ändern keine bestehende Datei. Sie werden gebraucht, damit der Render nachbaubar bleibt.
- **Geprüft:** Alle sechs Szenen laufen nach dem Merge mit dem main-Werkzeug ohne Fehler.
- Ben mergt.

## 4. Stand Upload

- Ben lädt die abgenommene MP4 für Do 17.12. hoch, Head des Pakets `06783a1`.
- Der Sprechtext bleibt eingefroren.
- Neues zu Entity X kommt bis dahin nur in Beschreibung und Pin.
- Das Panel in Block 5 bleibt.

## Offene Fragen

1. Wenn der PR gemergt ist, sollte der Render-Branch des 17.12. (`mix_all.sh`) nicht mehr als Vorlage dienen. Ab der Weekly 17 genügt `stil_mix.py` allein.
2. **Kleinigkeit:** Im Probelauf mit dem neuen Skript lag der Peak bei −1,4 statt −1,5 dBFS. Das ist innerhalb des Limiters und kein Befund, ich nenne es nur.
