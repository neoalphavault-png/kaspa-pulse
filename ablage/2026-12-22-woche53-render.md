FÜR DAS FENSTER

# Woche 53 gerendert: Weekly-Sonderfolge 28.12., Erklärer 31.12., vier Shorts 29.12. bis 1.1.

**Head:** pulse-studio `f9dc52e` (Render `8b241f1`, danach Hörprüfungs-Tabelle korrigiert)
**Branch:** pulse-studio `claude/vigilant-dirac-nw7b8p`, gegen main ohne Konflikt
**Stand:** Di 22.12.2026, Frist Mi 23.12.2026 12:00 Berlin eingehalten

## Eingang

16 Dateien in vier Nachrichten, alle einem Block zugeordnet, keine fehlt.

| Video | Blöcke 1 bis 6, Rohlänge in s |
| --- | --- |
| Weekly 28.12. | 35,05 · 48,45 · 60,39 · 60,74 · 62,70 · 30,36 |
| Erklärer 31.12. | 39,91 · 50,41 · 72,77 · 60,05 · 65,51 · 33,60 |
| Shorts | Di 33,09 · Mi 33,60 · Do 36,07 · Fr 33,60 |

Nur Endklopfer gefunden und geschnitten (Weekly B4, Erklärer B5, alle vier Shorts), kein Klick mitten im Satz.

## Ergebnis

| Datei | Länge | Lautheit | Sync je Block | Stilregeln |
| --- | --- | --- | --- | --- |
| `kw/2026-12-28/render/2026-12-28_1600_YT-LONG_weekly-sonderfolge-2026.mp4` | 4:05 | −16,2 LUFS, Spitze −1,7 dBFS | +0,01 s | ohne Befund, längstes Standbild 3,9 s |
| `ep/2026-12-31/2026-12-31_1600_YT-LONG_erklaerer-kaspa-in-sats-2026.mp4` | 4:25 | −16,1 LUFS, Spitze −1,6 dBFS | +0,01 s | ohne Befund, längstes Standbild 4,0 s |
| `kp/shorts/2026-w53/lieferung/kp-di_yt.mp4` | 31,4 s | −17,7 LUFS normiert | | im Korridor |
| `kp/shorts/2026-w53/lieferung/kp-mi_yt.mp4` | 31,2 s | | | im Korridor |
| `kp/shorts/2026-w53/lieferung/kp-do_yt.mp4` | 33,6 s | | | **über dem Korridor** (Körper 33,08 s) |
| `kp/shorts/2026-w53/lieferung/kp-fr_yt.mp4` | 30,1 s | | | im Korridor |

Je langes Video: Untertitel eingebrannt und als .srt, Cover A/B/C mit 360-px-Gegenprobe, Uploadpaket (`kw/2026-12-28/uploadpaket.md`, `ep/2026-12-31/uploadpaket.md`) mit Titel, Beschreibung, gemessenen Kapiteln, Tags, Pin (148 und 146 Zeichen, mit Newsletter-Aufruf) und drei Telegram-Texten (Kaspa German, Kaspa OGs and Crypto Price Group SFW, Kaspa Official Telegram). Weekly-Titel beginnen mit „Kaspa Crypto“. Erklärer: Bitcoin nur als Maßstab, die Urteilswort-Wache über Titel, Beschreibung, Cover, Telegram und Untertitel hat nichts gefunden.

Korrigiert gegenüber dem Skriptentwurf: Die Weekly-Beschreibung nennt jetzt den 5. Sep 2026 als Ende der 36 Wochen unter der Linie, nicht den 30. Aug (das ist die Wochenmarke).

## Zum Gegenhören

Jede Zahl wurde richtig erkannt. In der Liste stehen nur Sätze, bei denen dem Erkenner ein kleines Wort fehlt. Geschnitten wurde nichts.

Weekly, Zeit im Master: 0:18 „That is a loss of about half“ · 0:46 „So the low arrived…“ · 0:49 „Next, the months“ · 1:08 „It is an average…“ · 1:31 „…thirty six weeks in a row“ · 2:44 „Here is the number…“ · 3:23 „An exchange holds coins…“ · 3:30 „…a small amount of money“ · 3:57 „And tell me in the comments“

Erklärer: 0:06 „…for every day of the year“ · 0:09 „On new year's eve…“ · 2:06 „…a fresh count every thursday“ · 2:51 „By the twentieth of december…“ · 3:09 „The start date matters a lot“ · 4:07 „The explainer comes every thursday…“ · 4:13 „Next, watch our whole year…“ · 4:17 „And tell me in the comments“

Die Zeiten im Block stehen in beiden Uploadpaketen.

## Plan für den Upload Mi/Do

1. Weekly hochladen, planen auf **Mo 28.12. 16:00**, .srt, Test & Compare A/B/C, Endcard `YmUyddMdYI0`. Die Video-ID notieren.
2. Mit dieser ID `<WEEKLY_ID>` ersetzen: in den vier Shorts (Related Video und Watch next) und in der Erklärer-Beschreibung.
3. Shorts planen auf **Di 29.12., Mi 30.12., Do 31.12. und Fr 1.1., je 12:00**.
4. Erklärer hochladen, planen auf **Do 31.12. 16:00**. Endcard auf die Weekly.
5. Nach dem jeweiligen Livegang: den Pin setzen und die Telegram-Texte posten, `VIDEO_URL` durch den Link ersetzen.

## Offene Fragen

1. **Endsatz der Shorts.** Das Manifest übernahm „Subscribe for the Thursday explainer.“ und „One number like this every day.“ aus der Vorwoche. Die Skripte vom 21.12. enthalten ihn aber nicht, und es kam keine Endsatz-Aufnahme. Die Shorts enden deshalb mit Bens Schlussfrage, je eine Fassung. Soll ein Endsatz nachgesprochen werden?
2. **Do-Short 33,6 s**, also über dem Korridor. Nichts gestrichen, weil kein Satz entbehrlich ist, ohne die Aussage zu zerlegen. Darf er so bleiben?
3. **Shorts-Titel mit Fragezeichen** (z. B. „Kaspa Reward Cuts Pump The Price? We Checked All 12“). Ben hat die Themen freigegeben. Die Regel der Vorwoche verlangt eine Aussage ohne Fragezeichen. Bitte entscheiden.
4. **Bau-Abweichungen:** Der Di-Short zeigt ein Raster statt 12 Kacheln, der Do-Short Ziffern statt des 10.000er-Rasters. Beide Abweichungen stehen offen im Docstring.
5. **Link-Wache:** Sie lässt den Platzhalter `<WEEKLY_ID>` jetzt mit einem Hinweis durch, jeder andere interne Name bleibt ein Befund. `VIDEO_URL` in den Telegram-Texten meldet sie wie in der Vorwoche als erwarteten Befund.
