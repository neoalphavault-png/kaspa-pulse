# Bericht 03.12.2026: History-Push von weekly numbers repariert, zwei Wochen nachgetragen

Auftrag von Ben vom 03.12.2026, nach Bericht #366. Geändert sind nur `scripts/weekly_numbers.py` und `data/weekly-history.json`. weeklynumbers.yml, Workflow-, Deploy- und c2-Dateien sind unverändert. Das Karussell ist nicht nachgeholt, und gepostet ist nichts.

## 1. `history_sichern()` repariert
- **Bot-Identität für jeden git-Aufruf.** `_git()` setzt jetzt `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME` und `GIT_COMMITTER_EMAIL` im Prozess. Die Werte sind dieselben wie bisher beim Commit, „kaspa pulse bot“ und die Actions-Adresse. Damit hat auch `git pull --rebase` einen Committer, wenn es den Commit neu schreibt.
- **`--autostash` beim Pull.** Andere geänderte Dateien im Arbeitsbaum halten das Rebase nicht mehr auf.
- **`git rebase --abort` nach einem gescheiterten Pull.** Ein halbes Rebase blockiert den nächsten Versuch nicht mehr.
- **Der Commit nimmt nur die History.** `commit -- data/weekly-history.json`, damit nichts anderes Gestagtes mitgeht.
- Fünf Versuche und die Pausen 5, 10, 20 und 40 s bleiben wie bisher. In der Abbruchmeldung steht jetzt „das karussell am montag“ statt „am samstag“. Das Karussell läuft seit #351 montags.
- Der Parameter `lauf` für die git-Attrappe ist entfallen. Neu sind `root`, `pfad` und `nach_commit`, nur für den Selbsttest.

### Vorher nachgestellt
Mit einem Wegwerf-Repo gegen den alten Code: keine globale Identität, `user.useConfigOnly`, und main rückt zwischen Commit und Push weiter.
- **Ohne andere Änderung im Baum:** Versuch 1 scheitert mit „no email was given and auto-detection is disabled“, die Versuche 2 bis 5 mit „Please commit or stash them“. Das ist dasselbe Bild wie in den Läufen 60 und 63, nur dort ohne `useConfigOnly` als „empty ident name“.
- **Mit einer weiteren geänderten Datei:** Alle fünf Versuche scheitern mit „Please commit or stash them“.

### Selbsttest, neu mit echten Repos und ohne git-Attrappe
`history_repo_tests()` baut in einem temporären Ordner ein Bare-Repo und zwei Klone. Es gibt keine globale git-Konfiguration und keine geratene Identität. Die Umgebung wird danach wiederhergestellt. Sechs Fälle:
1. main rückt zwischen Commit und Push weiter, der Push klappt im 1. Versuch.
2. Auf main liegen der fremde Commit und die History, Committer ist der Bot.
3. Autostash lässt eine andere Änderung (index.html) im Baum stehen, kein halbes Rebase.
4. Ein Konflikt in der History selbst führt zu fünf Versuchen mit allen vier Pausen und einer klaren Meldung „nicht gepusht, der post ist raus“.
5. Nach `rebase --abort` gibt es kein halbes Rebase und kein „commit or stash“, der Baum ist sauber.
6. Ohne Änderung gibt es weder Commit noch Push.

Die Gegenprobe mit absichtlich kaputtem Code:
| Fassung | Ergebnis |
|---|---|
| Identität nur beim Commit, wie der alte Code | Fälle 1 und 2 rot („no email was given“) |
| ohne `--autostash` | Fälle 1 und 2 rot („Please commit or stash them“) |
| ohne `rebase --abort` | Fall 5 rot („Exiting because of an unresolved conflict“) |

Der Selbsttest dauert etwa 0,6 s.

## 2. Wochen 2026-11-23 und 2026-11-30 nachgetragen
Die Werte stammen nur aus den Job-Logs der gesendeten Posts: weekly numbers Lauf 60 am 23.11. und Lauf 63 am 30.11. Sie sind gerundet wie gepostet. Das ist dasselbe Muster wie beim Nachtrag vom 17.11. für die Woche 2026-11-16. Nichts ist neu gerechnet. Beide Zeilen tragen ein Feld `nachtrag` mit Lauf und Herkunft.

| Feld | 2026-11-23 | 2026-11-30 | Stelle im Post |
|---|---|---|---|
| issue | 20 | 21 | „week 20/21 numbers“ |
| hashrate | 323.7 | 314.0 | PH/s |
| block_reward | 1.94 | 1.94 | „1.94 KAS“ |
| emission | 1680086 | 1680086 | „1,680,086 KAS per day“ |
| mined_pct | 96.94 | 96.98 | „% of all KAS already mined“ |
| tvl_kasplex | 129000 | 115000 | „$129K“ / „$115K“ |
| tvl_igra | 430000 | 396000 | „$430K“ / „$396K“ |
| tvl_total | 559000 | 511000 | „$559K“ / „$511K“ |
| dex_vol | 90400 | 61900 | „$90.4K“ / „$61.9K“, 7 Tage |
| chain_fees | 36 | 154 | „$36“ / „$154“ |
| active_addr | 8217 | 5470 | per day |
| dormant_pct | 52.8 | 53.1 | „has not moved in over a year“ |
| exchange_kas | 3730000000 | 3720000000 | „3.73B“ / „3.72B KAS“ |
| tps | 0.89 | 0.80 | tps |
| holders_100kas | 291566 | 290886 | Stand 22.11. / 29.11. laut Post |
| tps_def, dex_def | standard_7d, total7d | standard_7d, total7d | Konstanten im Code beider Läufe, keine Messwerte |

**Nicht belegbar, deshalb nicht eingetragen:**
- `holders` (meaningful-balance): steht nicht im Post, so wie schon am 9.11. und 16.11.
- Volle Genauigkeit für `block_reward` und `emission`: Die History hat sonst 1.944544 und 1680085.715606. Gepostet waren 1.94 und 1,680,086, und mehr lässt sich nicht belegen.
- `price`: Der Wert wird nur mit SHOW_USD geschrieben, und das war in beiden Läufen leer.

**Folgen:**
- Für den 7.12. findet `previous_entry()` die Vorwoche 2026-11-30 mit passender tps- und dex-Definition. Die Prozente im Post gelten damit wieder gegen die Vorwoche. Am 30.11. standen sie noch gegen den 16.11.
- `karussell.ausgaben_fuer(history, "2026-11-30")` findet jetzt 2026-11-30 und 2026-11-23.
- Hinweis: Weil die Werte gerundet sind, rechnen die Prozente am 7.12. gegen gerundete Vorwochenwerte. Am 23.11. war es mit dem Nachtrag vom 16.11. genauso.

## Prüfung
- **Selbsttests ohne Fehler:** weekly_numbers (alle Testfälle bestanden), karussell, karussell_post (karussell-log.json byte-gleich), number_of_day_data, story_vorlage und seo_seiten.
- **`data/weekly-history.json`:** nur zwei Einträge angehängt, keine andere Zeile geändert.
- **Secret-Scan:** `python3 scripts/secret_scan.py --bereich origin/main..HEAD` ohne Fund, das Ergebnis steht im PR.

## Hinweis zu weeklynumbers.yml (nicht geändert)
Der Schritt „history zurueckschreiben“ im Workflow setzt `user.name` und `user.email` per `git config`, bevor er `git pull --rebase --autostash` aufruft. Er hat also eine Identität und trägt den Fehler nicht in sich. Nach dem Skript findet er ohnehin nichts mehr zu pushen. Ich habe ihn wie beauftragt nicht angefasst.

## Merge
Keine Workflow-, Deploy- oder c2-Datei ist geändert. Du hast den PR aber ausdrücklich an dich gegeben, also merged Ben. Bitte bis Mo 7.12. 12:00, damit der Takt um 18:40 Berlin mit dem neuen Code läuft.

## Kopf
Die Änderung steht in `80112989` auf main `d2e5dd95`. Dieser Bericht liegt als eigener Commit darauf.
