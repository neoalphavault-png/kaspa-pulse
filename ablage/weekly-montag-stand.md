# Montagsroutine, Stand 07.12.2026 07:37 Berlin

Sonntagsdatei fehlte, selbst gerechnet (pulse-studio docs/weekly/2026-12-07.md liegt nur auf review/weekly-2026-12-07, nicht gemergt). Meine Rechnung aus data/kas-candles.json, data/weekly.json, data/number-of-day-log.json, data/covenants-log.json, scripts/entity_x_daily.json und den KCC-20-Läufen auf claude/ablage-kcc20 deckt sich Wert für Wert mit ihr.
Video-Link fehlt, VIDEO_URL steht als Platzhalter (Newsletter-Button, reply_video, video_url leer), du musst ihn nachliefern. Testmail deshalb NICHT gestartet: brevo_send.py weist jede Ausgabe mit VIDEO_URL ab, keine Kampagnen-ID.
Neu seit Sonntag: dashboard weekly hat heute die nächste Kaspalytics-Lesung geholt, 0.85 tx/s im 7-Tage-Mittel 30.11. bis 06.12.2026. Sie steht im Newsletter als zweite Zeile und beantwortet damit die Schlussfrage des Videos ("more or fewer next week?") um 18:00. Die X-Frage fragt deshalb nach der Woche bis 13.12. Dashboard-Hinweis: zwei Share-Texte in index.html (100-KAS-Adressen, Gebührenanteil) tragen "source kaspa pulse" bei Kaspalytics-Zahlen, kommt aus startseite.py, nicht geändert.

Zahl der Woche: Kaspa trug im 7-Tage-Mittel vom 23. bis 29.11.2026 0,80 Standard-Transaktionen je Sekunde, rund 69.120 am Tag, source kaspalytics, gegen 864.000 Blöcke am Tag, 12,5 Blöcke je Transaktion (wie Folge 15).

Dashboard weekly: heute kein Lauf, einmal gestartet (06:32 UTC), durchgelaufen (Commit ebb450b auf main, index.html neu gerendert). Die Schritt-Texte schreibt startseite.py aus den Daten; preis_wache 0 Verstöße, check_reads ok, weekly_facts ok.

Testmail raus: nein (VIDEO_URL). Fundliste: 0 Echtzeit-Wörter, 0 Wenn-dann-Sätze. Ersetzt: "so one kas bought 52.01 satoshis" durch "was worth 52.01 satoshis" (Wortregel buy/bought). Ergänzte Quelle: "source kraken" beim Bitcoin-Satz. Kaspalytics-Zahlen (tps, Covenant-Tx) tragen alle "source kaspalytics" im selben Satz.

Newsletter Ausgabe 22 wartet auf deine Freigabe. Eingaben brevo-send.yml: html_path newsletter/2026-12-07.html, subject "69,120 kaspa transactions a day, 12.5 blocks for each one", mode schedule, send_at 2026-12-07T18:00 (Berlin; vorher mode test mit Link). data/weekly-auto.json steht auf false, nichts geplant.

X main: does anybody use kaspa? from 23 to 29 november 2026 the chain carried 0.80 standard transactions a second, about 69,120 a day, source kaspalytics. how many a day do you expect in the 7 days to 13 december?

X reply_video: who uses kaspa, three counts from the week the price fell, and the week in numbers. the new episode is up {video_url}

X reply_newsletter: all the weekly numbers in one mail, every monday. https://kaspapulse.com/x

Differenzen gegengerechnet: ok (Wallet 1,577,658,485.73 − 1,570,771,477.74 = 6,887,007.99; Abstand 50: −32.49 gegen −22.56, 9.93 Punkte weiter; Abstand 21: −28.59 gegen −19.29, 9.30 Punkte; KCC-20 2,507 − 2,308 = 199; Emission 1,585,790 − 1,496,786 = 89,004, × 7 = 623,028; Covenant 5,099 gegen 5,210 = −2.13 %).

Commit f98170d auf claude/dashboard-2026-12-07 und claude/week-input-2026-12-07 (Newsletter, Grafik 1800x1200, week-input mit week 2026-12-07, X-Queue mit date 2026-12-07). pulse-studio unverändert.

Video 16:00, Short 17:00. Schick mir den Video-Link, dann trage ich ihn ein und schicke eine neue Testmail. Danach brevo-send.yml mit den Eingaben oben starten, Newsletter geht 18:00. X-Faden 18:15. Discord und Telegram 18:40 automatisch; kommt bis 19:15 kein Post, weekly numbers einmal von Hand starten, Haken 'nur rechnen und drucken' abwählen. Veto bis 17:55: weekly-cancel.yml.
