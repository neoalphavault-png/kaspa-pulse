FÜR DAS FENSTER

# Abschlussbericht 14.12.2026 · Erklärer Do 17.12. (Entity X) und Weekly 16

## Head und Branch

| Repo | Branch | Head |
| --- | --- | --- |
| pulse-studio | `review/erklaerer-2026-12-17-entityx` | `c2fac71` |
| pulse-studio | `review/weekly-2026-12-14-render` | `50956dd` |

Beide gepusht, Ben mergt.

## Ergebnis

**Erklärer Do 17.12.2026, 16:00, Entity X, der Weg vom 12.12.2026** (ersetzt kUSDT)

- Skript in sechs Blöcken, 766 Wörter, gerechnet etwa 4:49. Ablage in `ep/2026-12-17/` (skript.md, szenenplan.md, uploadpaket.md, text/01–06.txt, weg.html). Ben spricht bis Mi ein; der Lauf am Mi 18:00 prüft nur noch diese Fassung.
- Zahlen direkt aus kaspa-pulse main `b5f04d9` gelesen und gegen Bens Liste geprüft, keine Abweichung. 7 Abgänge in 0.84 s (07:39:45.626 bis 07:39:46.466 UTC), 1,585,601,886.59 KAS, ohne Wechselgeld, an eine Zwischenadresse (511 Transaktionen, Rang 1,379, 1,906,545 KAS). Weiterleitung 07:54:06 UTC 1,000 KAS und 07:57:47 UTC 1,591,075,403 KAS an die Adresse auf Rang 1 der Rangliste vom 13.12. (1,591,076,409 KAS, 5.71 % des Umlaufs). Rund 5.47 Mio. KAS aus anderen Quellen, gerechnet. Am 13.12. vier kleine Abgänge, zusammen 110.27 KAS.
- Bens Antworten vom 14.12. eingebaut: Explorer-Etikett nie nennen; 8. Abgang ganz gestrichen; Abwechslung gegen docs/erklaerer-archiv.md; Abgänge vom 10.12. bleiben draußen; „a week earlier" bleibt.
- Titel „Kaspa Whale Moved 1.59 Billion KAS. We Followed Every Step", Cover A/B/C (0.84 SECONDS, 3 STOPS, 18 MINUTES), Weg-Grafik mit drei Punkten und Kontaktbogen, Endcard auf die Weekly 16 (iaAgZHKw3jw), verwandtes Video hVeyhdxsw_c.
- Wachen: pruefung.py 0 Befunde, uploadpaket_wache sauber, Preis-Wache, Adress-Check und Secret-Scan ohne Fund. text_wache meldet nur das gesprochene „percent" in Block 4 (Zahlen im Ton als Wörter, bleibt so).
- Zwei Änderungen außerhalb des Pakets, von Ben abgenommen: `docs/kanal-links.md` führt die Weekly 16 (iaAgZHKw3jw); `scripts/sheet.py` findet Chromium wieder (veralteter fester Pfad).

**Weekly 16**

- Cover A neu gebaut: −19.7 %, Zeile „ARE MINERS LEAVING?", 1280×720, bei 360 px angesehen. Ben tauscht es in YouTube Studio.
- Telegram und Discord: „watch, 3 minutes" statt „4 minutes" (Video 3:24).

## Offene Fragen

1. Weekly 16, Telegram- und Discord-Text: Der Platzhalter `VIDEO_URL` steht noch drin. Vor dem Posten `https://youtu.be/iaAgZHKw3jw` einsetzen. Auf dem Weekly-Branch steht die ID noch nicht in kanal-links.md, deshalb nicht selbst eingesetzt.
2. Mittwochs-Short-Reward-Formen auf `review/erklaerer-2026-12-17` (Frage vom 13.12.) sind weiter unbeantwortet.
