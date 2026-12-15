FÜR DAS FENSTER

# Erklärer Do 17.12.2026 (Entity X): Render fertig, Uploadpaket bereit zur Prüfung

- Head pulse-studio: `06783a1` auf `review/erklaerer-2026-12-17-render`
  (baut auf `3381561` von `review/erklaerer-2026-12-17-entityx`: Ledger-Absatz und neuer Pin)
- Sprechtext unverändert, Fassung `98ad6d4`, kein neues Einsprechen
- Ablage-Branch: `claude/ablage-erklaerer-und-weekly-render`

## Ergebnis

- **Hörprüfung:** Alle gesprochenen Zahlen stimmen im Kontext. Die eine unklare Stelle,
  „eighteen minutes“ in Block 6, hat Ben am 15.12. als „eighteen“ bestätigt.
  Damit ist der Bau freigegeben.
- **Länge:** Master 4:47 (287,1 s), −16,2 LUFS, Peak −1,5 dBFS, 93 eingebrannte
  Untertitel, dazu die .srt.
- **Kapitel aus der echten Aufnahme:** 0:00 · 0:39 · 1:32 · 2:18 · 3:17 · 4:11.
  Sie stehen in der Beschreibung.
- **Render:** sechs Szenen, 54 Zustände, davon 46 keine Karte. Drei Musikstücke im
  Wechsel an den Blockgrenzen, kein Erkennungsklang, 15 Zahl-Töne. Abo-Zeile in
  Block 4 und Block 6.
- **Untertitel:** Die Uhrzeiten stehen als 07:39 / 07:54 / 07:57 UTC da und
  nicht als gesprochene Zahlwörter. Zahlen in Ziffern, zum Beispiel 0.84 seconds,
  18 minutes, 1.59 billion, 5.71%.
- **Uploadpaket:**
  - Titel A sowie Titel-Test B und C, wobei C der Ledger-Titel ist.
  - Drei Cover A/B/C (0.84 SECONDS / 3 STOPS / 18 MINUTES).
  - Beschreibung mit den Absätzen „What Kaspa said“ und „What Ledger said“
    (source ledger on x, ohne Link).
  - Pin mit 175 Zeichen.
  - Kontaktbogen des Masters liegt im Paketordner.

## Wachen

- `pruefung.py`: 0 Befunde
- `uploadpaket_wache`: sauber
- Preis-Wache: 0; Dollar/USD in Beschreibung und Pin: 0
- Adress-Check: 0
- Secret-Scan (staged): nichts gefunden
- Kein Name eines Besitzers, Retters, Pools oder einer Börse; kein Explorer-Etikett
- `stil_pruefung` und `stil_mix`: Regeln 1, 2, 6 und 7 ohne Befund, längstes Standbild 3,8 s
- `stand_wache`: längstes Standbild 3,8 s
- `kapitel_wache`: alle 6 Kapitel tragen Stimme, zwischen 96 und 104 Prozent
- `szene_probe`:
  - Keine Band-Befunde mehr, die Etiketten wurden eingerückt.
  - Zwei Kontrastmeldungen an Stempeln, im Bild geprüft und gut lesbar. Es ist
    dieselbe Fehlmessung wie beim Stempel im Erklärer vom 10.12.
  - `render()` bei −0,08 s, vor Szenenbeginn, ebenfalls wie beim 10.12.

## Gefunden und behoben

- **Ton-Versatz im Concat von `stil_mix.py`:** Jede Szene hat 0,45 s Bild-Nachlauf,
  aber keinen Ton dazu. Der Concat hängt die Tonspuren lückenlos aneinander.
  Dadurch lief die Stimme pro Block weiter vor, in Block 6 etwa 2,2 s vor Bild
  und Untertiteln. Die Kapitel-Wache hat das erste Mal mit 89 Prozent
  abgebrochen. Behoben in dieser Folge mit `mix_all.sh`: Der Ton wird bis zur
  Bildlänge aufgefüllt. Danach liegt der Sync am Blockanfang auf ±0,1 s.
- **Standbild 4,8 s in der Kaspa-Karte (Block 1):** Ein Schnitt bei 18,1 s
  behebt es.

## Offene Fragen

1. **Erklärer vom 10.12. (NSA):** Der Master hat denselben Versatz, die Stimme
   setzt in Block 6 etwa 3 s zu früh ein. Falls er schon hochgeladen ist, muss
   Ben entscheiden, ob neu gemischt und ersetzt wird.
   Dazu gehört auch der Fix in `scripts/stil_mix.py`: Ton je Szene auf die
   Bildlänge auffüllen. Das soll ein eigener PR werden, ich habe `stil_mix.py`
   in diesem Branch nicht geändert.
2. **Panel in Block 5:** Für das Erklärer-Video vom 17.09. gab es kein
   Vorschaubild, deshalb zeigt Block 5 ein stilisiertes Panel mit
   „SEP 17, 2026“ und „link in the description“.
3. **Merge-Konflikt:** Der Render-Branch übernimmt nur die Werkzeuge aus main
   (scenes, scripts, asr, assets/sfx). Ein Merge von main kollidiert mit
   `kp/shorts/2026-w51` und `docs/kanal-links.md`, das muss beim Mergen
   jemand lösen.
4. **Videodatei:** Die MP4 (116 MB) ist durch .gitignore nicht im Repo. Sie
   kommt als Datei in den Chat.
