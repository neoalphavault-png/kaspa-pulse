# Montagsroutine, Stand 14.12.2026 07:38 Berlin

Sonntagsdatei fehlte, selbst gerechnet (pulse-studio docs/weekly/2026-12-14.md liegt nur auf review/weekly-2026-12-14, nicht gemergt); meine Rechnung deckt sich mit ihr bis auf eine Stelle: Video und Beschreibung sagen "1,585,601,888 kas in 8 transactions" (data/whales-stand.json), die Abgangsliste (data/entity-x-outflows.json) zeigt 7 Abgänge am 12.12. 07:39:45 bis 07:39:46 UTC mit zusammen 1,585,601,886.59 KAS, exakt der Stand vom 12.12. 07:01 UTC. Newsletter und Read tragen deshalb 1,585,601,887 ohne Zahl der Transaktionen.
Video-Link fehlt, VIDEO_URL steht als Platzhalter (Newsletter-Button, reply_video, video_url leer), du musst ihn nachliefern. Testmail deshalb NICHT gestartet: brevo_send.py weist jede Ausgabe mit VIDEO_URL ab, keine Kampagnen-ID.

Zahl der Woche (wie Folge 16): 1.59 Mrd. KAS (1,591,075,403) erreichten am Sa 12.12.2026 um 07:57 UTC in einer Transaktion eine Adresse, 18 Minuten nach dem ersten Abgang bei der größten bekannten Wallet, selbst gezählt aus der kaspa rest api.

Dashboard weekly: heute kein Lauf, einmal gestartet (06:32 UTC), durchgelaufen (Commit 34a3fbe auf main, index.html neu gerendert, neue Kaspalytics-Lesung 0.88 tx/s für 07. bis 13.12.). preis_wache 0 Verstöße, check_reads ok, kein Echtzeit-Wort im Dashboard.

Testmail raus: nein (VIDEO_URL). Fundliste: 0 Echtzeit-Wörter, 0 Wenn-dann-Sätze. Ersetzt: "in the first full week after" durch "in the week after" (Wort first), X-Hauptpost "counted from the kaspa rest api" durch "counted by us from the kaspa rest api". Ergänzte Quellen: "source kaspa rest api" bei Hashrate (Vorlage sagte "our own daily reading"), Umlauf, Rangliste und Blockzahl; Kaspalytics-Zahlen (tps, Covenant-Tx) tragen alle "source kaspalytics" im selben Satz.

Newsletter Ausgabe 23 wartet auf deine Freigabe. Eingaben brevo-send.yml: html_path newsletter/2026-12-14.html, subject "1.59 billion kas reached one address in 18 minutes", mode schedule, send_at 2026-12-14T18:00 (Berlin; vorher mode test mit Link). data/weekly-auto.json steht auf false, nichts geplant.

X main: 1.59 billion kas reached one address in one transfer on 12 december 2026, 18 minutes after the largest known wallet sent its coins out, counted by us from the kaspa rest api. next monday, will that address hold more or less?

X reply_video: kaspa weekly episode 16, the 1.59 billion kas transfer step by step, the hashrate after the reward step and the weekly close. the new episode is up {video_url}

X reply_newsletter: all the weekly numbers in one mail, every monday. https://kaspapulse.com/x

Differenzen gegengerechnet: ok (Wallet 1,585,601,886.59 − 1,577,658,485.73 = 7,943,400.86; von anderswo 1,591,075,403 − 1,585,601,887 = 5,473,516 (nicht im Text); Anteil 1,591,076,403 / 27,856,017,599 = 5.71 %; Abstand 50: −31.86 gegen −32.49, 0.63 Punkte näher; Abstand 21: −27.02 gegen −28.59, 1.57 Punkte; Schluss 0.02227 / 0.02238 − 1 = −0.49 %; Hashrate 236.72 / 294.87 − 1 = −19.72 %; Covenant 5,002 gegen 4,712 = +6.15 %; KCC-20 2,599 − 2,507 = 92; Blöcke 617,224,327 − 611,179,397 = 6,044,930; Emission 1,585,790 − 1,496,786 = 89,004, × 7 = 623,028; tps 0.88 × 86,400 = 76,032).

Commit da2028a auf claude/dashboard-2026-12-14 und claude/week-input-2026-12-14 (Newsletter, Grafik 1800x1200, week-input mit week 2026-12-14, X-Queue mit date 2026-12-14, image leer). pulse-studio unverändert.

Video 16:00, Short 17:00. Schick mir den Video-Link, dann trage ich ihn ein und schicke eine neue Testmail. Danach brevo-send.yml mit den Eingaben oben starten, Newsletter geht 18:00. X-Faden 18:15. Discord und Telegram 18:40 automatisch; kommt bis 19:15 kein Post, weekly numbers einmal von Hand starten, Haken 'nur rechnen und drucken' abwählen. Veto bis 17:55: weekly-cancel.yml.
