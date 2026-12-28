# Montagsroutine, Stand 28.12.2026 07:37 Berlin

Sonntagsdatei fehlte, selbst gerechnet (die Sonntagsaufgabe war ausgesetzt; Grundlage sind Skript und Uploadpaket der Sonderfolge in pulse-studio/kw/2026-12-28/).
Video-Link fehlt, du musst ihn nachliefern: VIDEO_URL steht als Platzhalter im Newsletter-Knopf und in reply_video, video_url ist leer. Testmail deshalb NICHT gestartet, brevo_send.py weist jede Ausgabe mit VIDEO_URL ab. Keine Kampagnen-ID.
Das Video sagt, der tiefste Tagesschluss des Jahres sei der 20.12. mit 0.02137. Am 21.12. lag der Schluss tiefer, 0.02091 (source kraken). Das Video nennt seinen Datenstand 20.12.; der Newsletter nennt beide Werte.
Der Wochenpost in Discord und Telegram trägt die Heldenzahl nicht: der Bot nimmt ab heute jeden Satz mit "kraken" oder Dollar aus dem Lesetext (#154). Es bleiben Adressen, neue Coins und Hashrate. Der Post selbst war hier nicht trocken zu testen, kaspalytics.com ist aus der Sitzung gesperrt.
Dashboard-Lesetexte nicht von Hand geschrieben: index.html trägt keinen Lesetext-Block (check_reads: 0 gefunden), wie in der Vorwoche.

Zahl der Woche (wie das Video): 44 von 51 Wochenschlüssen vom 3.1. bis 19.12.2026 lagen unter der 21-Wochen-Linie, source kraken. Mit dem Schluss vom 26.12. sind es 45 von 52.
Woche: Schluss Sa 26.12. 0.02443, +8.97 %; 23.12 % unter der 50-Wochen-Linie (0.031777), 16.60 % unter der 21-Wochen-Linie (0.029294).

Dashboard weekly: heute kein Lauf vorhanden, einmal gestartet (06:33 UTC), grün durchgelaufen (Commit 4de4ddfe auf main).

Testmail raus: nein (VIDEO_URL). Fundliste: 1 Echtzeit-Wort ersetzt ("now the week" zu "then the week"), 0 Wenn-dann-Sätze, 1 Fund der Reward-Wache behoben (Jahr bei "1 january" ergänzt). Ergänzte Quellen: "source kraken" an den Kurszeilen. "counted" steht nirgends für fremde Zahlen. Text-Wachen danach ohne Fund.

Newsletter Ausgabe 25 wartet auf deine Freigabe, data/weekly-auto.json steht auf false, nichts geplant.
Eingaben brevo-send.yml, erst mit eingetragenem Link:
1. mode test, html_path newsletter/2026-12-28.html, subject "kaspa closed 44 of 51 weeks below its 21 week line"
2. mode schedule, html_path newsletter/2026-12-28.html, subject wie oben, send_at 2026-12-28T18:00 (Berlin)

X main: kaspa closed 44 of 51 weeks below its 21 week line, from 3 january to 19 december 2026, source kraken. the other 7 came in a row, 12 september to 24 october. which number of 2026 surprised you the most?

X reply_video: kaspa weekly, special edition. the whole year to 20 december 2026 in numbers, the price, the line, the new coins and the addresses. the new episode is up {video_url}

X reply_newsletter: all the weekly numbers in one mail, every monday. https://kaspapulse.com/x

Differenzen gegengerechnet: ok (Wochen 51 − 44 = 7, 52 − 45 = 7; Abstand 50: 30.41 − 23.12 = 7.29 Punkte näher; Abstand 21: 24.72 − 16.60 = 8.12 Punkte näher; Wallet 0.95 − 0 = 0.95 KAS, Staub; Adressen ab 1 KAS 563,663 − 540,582 = 23,081; Emission 1,585,790 − 1,496,786 = 89,004, × 7 = 623,028; Schluss 0.02443 / 0.02242 − 1 = +8.97 %; Jahr 0.02443 / 0.04288 − 1 = −43.03 %; Hashrate 232.51 / 225.44 − 1 = +3.13 %; Covenant 7,055 / 4,226 − 1 = +66.94 %; Volumen 3,939,324 / 5,175,108 = 0.76; BTC 49,298.1 / 47,040.6 − 1 = +4.80 %).

Commit 630691f7 auf claude/week-input-2026-12-28 und claude/dashboard-2026-12-28, automerge nach main durch (Newsletter, Grafik 1800x1200, week-input mit week 2026-12-28, X-Queue mit date 2026-12-28, image leer). pulse-studio unverändert.

Video 16:00, Short 17:00 (nach dem Bericht vom 18.12. entfällt der Montags-Short heute). Schick mir den Video-Link, dann trage ich ihn ein und schicke eine neue Testmail. Danach brevo-send.yml mit den Eingaben oben starten, Newsletter geht 18:00. X-Faden 18:15. Discord und Telegram 18:40 automatisch; kommt bis 19:15 kein Post, weekly numbers einmal von Hand starten, Haken 'nur rechnen und drucken' abwählen. Veto bis 17:55: weekly-cancel.yml.
Ablage: claude/ablage-weekly-montag, Head = dieser Commit (Hash in der Schlussmeldung)
