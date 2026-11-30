# Montagsroutine, Stand 30.11.2026 07:40 Berlin

Sonntagsdatei fehlte, selbst gerechnet (pulse-studio docs/weekly/2026-11-30.md liegt nur auf review/weekly-2026-11-30, nicht gemergt). Meine Rechnung aus data/kas-candles.json, data/number-of-day-log.json, scripts/entity_x_daily.json und den KCC-20-Läufen deckt sich Wert für Wert mit ihr. Hashrate (309.33 PH/s) aus dem Log dieses review-Branches, main trägt Lesungen nur bis 21.11.
Video-Link fehlt, VIDEO_URL steht als Platzhalter (Newsletter-Button, reply_video, video_url leer), du musst ihn nachliefern. Testmail deshalb NICHT gestartet: brevo_send.py weist jede Ausgabe mit VIDEO_URL ab, keine Kampagnen-ID.

Zahl der Woche: die größte bekannte Wallet hat vom 21.11. 20:28 bis 28.11.2026 21:40 UTC 4,49 Mio. KAS aufgenommen (4,492,151.34), gleich groß wie 37,9 % der 11,844,565 KAS, die in denselben 7,05 Tagen neu entstanden, eigene Lesung der Kette.

Dashboard weekly: heute kein Lauf, einmal gestartet, durchgelaufen (Commit 899b974b auf main). index.html mit startseite.py neu gerendert, passt zu den Daten; die fünf Schritt-Texte schreibt startseite.py aus den Daten, Wachen grün (preis_wache 0 Verstöße).

Testmail raus: nein (VIDEO_URL). Fundliste: 0 Echtzeit-Wörter, 0 Wenn-dann-Sätze, 0 ergänzte Quellen (keine Kaspalytics- oder Fremdzahl außer kraken). Ersetzt vor Abgabe: im Read "up 2.28% from $0.02544" (preis_wache rot, Betrag neben "from") durch "2.28% higher than the $0.02544 close of 21 november".

Newsletter Ausgabe 21 wartet auf deine Freigabe. Eingaben brevo-send.yml: html_path newsletter/2026-11-30.html, subject "the largest known wallet took in 4.49M kas in 7 days, 37.9% of the new coins", mode schedule, send_at 2026-11-30T18:00 (vorher mode test mit Link). data/weekly-auto.json steht auf false, nichts geplant.

X main: the largest known kaspa wallet took in 4.49M kas from 21 to 28 nov 2026, equal in size to 37.9% of the new coins minted in those 7.05 days, in our own chain reading. how much will it take in by next saturday?

X reply_video: who takes in kaspa's new coins, what the next reward step changes, and the week in numbers. the new episode is up {video_url}

X reply_newsletter: all the weekly numbers in one mail, every monday. https://kaspapulse.com/x

Differenzen gegengerechnet: ok (Wallet 1,570,771,477.74 − 1,566,279,326.40 = 4,492,151.34, gerundete Endpunkte ergäben 4,492,152, deshalb im Newsletter mit zwei Nachkommastellen; Abstand 50: 25.21 − 22.56 = 2.65; Abstand 21: 22.58 − 19.29 = 3.29; kUSDT 91 − 37 = 54; KCC-20 2,308 − 2,126 = 182; Emission 1,680,086 − 1,585,790 = 94,296, × 7 = 660,072).

Commit 1ce42760 auf claude/dashboard-2026-11-30 und claude/week-input-2026-11-30 (Newsletter, Grafik 1800x1200, week-input mit week 2026-11-30, X-Queue mit date 2026-11-30). pulse-studio unverändert.

Video 16:00, Short 17:00. Schick mir den Video-Link, dann trage ich ihn ein und schicke eine neue Testmail. Danach brevo-send.yml mit den Eingaben oben starten, Newsletter geht 18:00. X-Faden 18:15. Discord und Telegram 18:40 automatisch; kommt bis 19:15 kein Post, weekly numbers einmal von Hand starten, Haken 'nur rechnen und drucken' abwählen. Veto bis 17:55: weekly-cancel.yml.
