# Montagsroutine, Stand 21.12.2026 07:38 Berlin

Video-Link fehlt (steht nicht in der Sonntagsdatei), VIDEO_URL steht als Platzhalter (Newsletter-Button, reply_video, video_url leer), du musst ihn nachliefern. Testmail deshalb NICHT gestartet: brevo_send.py weist jede Ausgabe mit VIDEO_URL ab, keine Kampagnen-ID.
Newsletter ohne Gebührenanteil (14.25 %) und ohne "6.02 neue Coins je Gebühren-Coin": data/pruefung/mining-ertrag-monate-*.csv fehlt, das Video sagt beides, Newsletter und X nicht. Dashboard-Lesetexte nicht von Hand geschrieben: index.html trägt keinen Lesetext-Block (check_reads: 0 gefunden), startseite.py schreibt die Sätze im Lauf selbst.

Zahl der Woche (wie Folge 17): 8,143,695.58 KAS Gebühren in den 30 Tagen vom 20.11. bis 19.12.2026, source kaspalytics, gegen 96,123.43 KAS in den 30 Tagen bis 12.12.2026 (84.72-fach).

Dashboard weekly: heute kein Lauf, einmal gestartet (06:32 UTC), durchgelaufen (Commit a563fc2 auf main, neue Kaspalytics-Lesung 0.73 tx/s für 14. bis 20.12.). preis_wache 0 Verstöße auf 65 Seiten, kein Echtzeit-Wort im Dashboard.

Testmail raus: nein (VIDEO_URL). Fundliste: 0 Echtzeit-Wörter, 0 Wenn-dann-Sätze. Abweichend von der Sonntagsdatei: 15. bis 18.12. "at least 8,038,875 kas" statt 8,038,874.47 (gedruckte Endpunkte 8,142,760 minus 103,885), Covenants eigene Woche 13. bis 19.12. (4,226 gegen 5,002, −15.51 %) statt 12. bis 18.12., tps neu 0.73 statt 0.88. Ergänzte Quellen: "source kaspa rest api" bei den Blöcken; jede Kaspalytics-Zahl (Gebühren, tps, Covenants) trägt "source kaspalytics" im selben Satz, "counted" nirgends für fremde Zahlen.

Newsletter Ausgabe 24 wartet auf deine Freigabe. Eingaben brevo-send.yml: html_path newsletter/2026-12-21.html, subject "8.14 million kas paid in kaspa fees in 30 days", mode schedule, send_at 2026-12-21T18:00 (Berlin; vorher mode test mit Link). data/weekly-auto.json steht auf false, nichts geplant.

X main: 8,143,695.58 kas were paid in kaspa fees in the 30 days to 19 december 2026, source kaspalytics, against 96,123.43 kas in the 30 days to 12 december. another million coin day this week, yes or no?

X reply_video: kaspa weekly, episode 17. who got the giant kaspa fees, the at least 5,445,883 kas of 16 december 2026, and the week in numbers. the new episode is up {video_url}

X reply_newsletter: all the weekly numbers in one mail, every monday. https://kaspapulse.com/x

Differenzen gegengerechnet: ok (Wallet 0 − 0 = 0; Abstand 50: −30.41 gegen −31.86, 1.45 Punkte näher; Abstand 21: −24.72 gegen −27.02, 2.30 Punkte; Schluss 0.02242 / 0.02227 − 1 = +0.67 %; Gebühren 8,143,695.58 / 96,123.43 = 84.72; 16.12. 5,940,756.91 − 494,873.91 = 5,445,883.00; 15. bis 18.12. 8,142,760 − 103,885 = 8,038,875; Hashrate 225.44 / 236.72 − 1 = −4.76 %; Blöcke 623,273,764 − 617,224,327 = 6,049,437; Covenant 4,226 / 5,002 − 1 = −15.51 %; Emission 1,585,790 − 1,496,786 = 89,004, × 7 = 623,028; Volumen 5,175,108 / 5,656,920 = 0.91; BTC 47,040.6 / 47,602.1 − 1 = −1.18 %).

Commit a071d7b auf claude/dashboard-2026-12-21 und claude/week-input-2026-12-21 (Newsletter, Grafik 1800x1200, week-input mit week 2026-12-21, X-Queue mit date 2026-12-21, image leer), automerge nach main durch. pulse-studio unverändert.

Video 16:00, Short 17:00. Schick mir den Video-Link, dann trage ich ihn ein und schicke eine neue Testmail. Danach brevo-send.yml mit den Eingaben oben starten, Newsletter geht 18:00. X-Faden 18:15. Discord und Telegram 18:40 automatisch; kommt bis 19:15 kein Post, weekly numbers einmal von Hand starten, Haken 'nur rechnen und drucken' abwählen. Veto bis 17:55: weekly-cancel.yml.
