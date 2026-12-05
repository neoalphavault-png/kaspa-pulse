import json, sys, re
z = json.load(open(sys.argv[1])); zc, bc = z["zcash"], z["bch"]; texte = open(sys.argv[2]).read()
def d(s):
    s = int(round(s)); h, r = divmod(s, 3600); m, x = divmod(r, 60)
    return " ".join((["%d h" % h] if h else []) + (["%d min" % m] if h or m else []) + ["%d s" % x])
n = lambda x: "{:,}".format(x).replace(",", "."); de = lambda x: str(x).replace(".", ",")
c = lambda s: s.split()[0]
zu, zk, bk, bz = zc["zuhoerer"], zc["koepfe"], bc["koepfe"], bc["zuhoerer"]
rate = 100 * zu["abgehaengt"] / (zu["abgehaengt"] + zu["kettenbloecke"])
T = ["| Zahl | Wert | Art | Datei | Commit | Stichzeit oder Fenster (UTC) |", "|---|---|---|---|---|---|"]
zf = "%s bis %s" % tuple(x.replace("T", " ").replace("Z", "") for x in zu["fenster"])
T.append(f"| Zcash, Kettenblöcke beim Zuhörer | {n(zu['kettenbloecke'])}, davon {n(zu['angekuendigt'])} angekündigt gesehen | counted | `data/zcash-mainnet/lauscher-dauer/` Läufe {zu['laeufe'][0]} bis {zu['laeufe'][1]}, ausgewertet mit methods `listener/evaluate_zcash.py` | `{c(zu['commit'])}` | {zf} |")
T.append(f"| Zcash, verwaiste Blöcke (untere Grenze) | {zu['abgehaengt']} ({de(round(rate, 2))} %), davon {zu['ohne_kopf']} ohne Kopf, Tiefe höchstens {zu['groesste_tiefe']} | counted | wie oben | `{c(zu['commit'])}` | wie oben, Kette `{c(zk['commit'])}` |")
kf = f"{zc['fenster'][0]} bis {zc['fenster'][1]}, Abruf {zk['abruf_utc']}"
T.append(f"| Zcash, Blockabstände | {n(zc['abstaende'])}, Median {d(zc['median_s'])}, Mittel {de(zc['mittel_s'])} s | counted | `data/zcash-mainnet/koepfe.csv.gz` | `{c(zk['commit'])}` | {kf} |")
T.append(f"| Zcash, Anteil über 75 s | {de(zc['ueber75_prozent'])} % | counted | wie oben | `{c(zk['commit'])}` | wie oben |")
for k in (1, 3, 6):
    w = zc[f"warten_{k}"]; i = zc["computed_25s"].get(str(k)) or zc["computed_25s"][k]
    T.append(f"| Zcash, {k} Bestätigung{'' if k == 1 else 'en'}, üblich / 9 von 10 / 99 von 100 | {d(w['median_s'])} / {d(w['p90_s'])} / {d(w['p99_s'])} (ideale 25-s-Kette {d(i['0.5'])} / {d(i['0.9'])} / {d(i['0.99'])}) | counted, computed | wie oben | `{c(zk['commit'])}` | wie oben |")
zb = zc["zebra"]
T.append(f"| Zcash, Zebra-Verbindungen ab 7.1.0 | {zb['ab_7_1_0']} von {zb['verbindungen']} ({de(zb['anteil_prozent'])} %), je Lauf {de(zb['je_lauf_min_max_prozent'][0])} bis {de(zb['je_lauf_min_max_prozent'][1])} % | counted | `data/zcash-mainnet/lauscher-dauer/s*-meta.json` | `{c(zu['commit'])}` | Läufe {zu['laeufe'][0]} bis {zu['laeufe'][1]} |")
bf = f"{bc['fenster'][0]} bis {bc['fenster'][1]}, Abruf {bk['abruf_utc']}"
T.append(f"| BCH Chipnet, Abstände der Woche | {n(bc['abstaende'])}, Blöcke {n(bc['hoehen'][0])} bis {n(bc['hoehen'][1])}, Median {d(bc['median_s'])}, Mittel {de(bc['mittel_s'])} s | counted | `data/bch-chipnet/koepfe.csv.gz` | `{c(bk['commit'])}` | {bf} |")
T.append(f"| BCH Chipnet, Anteil Difficulty 1 | {de(bc['diff1_prozent'])} % ({n(bc['diff1'])} Blöcke) | counted | wie oben | `{c(bk['commit'])}` | wie oben |")
lf = f"{bz['von']} bis {bz['bis']}, Blöcke {n(bz['hoehen'][0])} bis {n(bz['hoehen'][1])}, {bz['ohne_sichtung']} Höhen ohne Sichtung"
for k in (1, 3, 6, 12, 120):
    w = bc[f"warten_{k}"]; i = bc["computed_60s"].get(str(k)) or bc["computed_60s"][k]
    T.append(f"| BCH Chipnet, {k} Blöcke nach Ankunft, üblich / 9 von 10 / 99 von 100 | {d(w['median_s'])} / {d(w['p90_s'])} / {d(w['p99_s'])} (Kopfzeit {d(w['kopfzeit_median_s'])} / {d(w['kopfzeit_p90_s'])} / {d(w['kopfzeit_p99_s'])}; 60-s-Ziel {d(i['0.5'])} / {d(i['0.9'])} / {d(i['0.99'])} computed) | counted | `data/bch-chipnet/lauscher/bloecke.csv`, Kopfzeit aus `koepfe.csv.gz` | `{c(bz['commit'])}`, `{c(bk['commit'])}` | {lf} |")
tab = "\n".join(T)
tx = {b[0]: b for b in re.findall(r"== (\S+), (\d+) woerter, (\d+) zeichen, ok\n(.*?)\n", texte)}
def zitat(name, titel):
    b = tx[name]; return f"## {titel} ({b[1]} Wörter)\n\n> {b[3]}\n"
rep = f"""# Dritter und letzter Wochenbericht zu Zcash, Entwurf (Frist Sa 5.12.2026 12:00 Berlin)

**Kopf:**
- **Stand:** Entwurf mit Zahlen aus unseren Datenbranches, Stichzeit Sa 5.12. 05:33 UTC.
- **Seite:** Sie liegt als PR in pulsehawk-site bei Ben (pulsehawk-site#109, Ben merged), Erscheinen So 6.12.
- **Lücken:** keine in beiden Zuhörern.
- **Zcash-Zuhörer:** Zwei Läufe der Zcash-Kette endeten rot, weil der Abruf der Kette nach dem Lauf scheiterte. Die Rohdaten sind gesichert, die Kette lief weiter.
- **Hinweis „letzter Wochenbericht“:** im Forumstext nur mit Bens Freigabe, dafür zwei Fassungen.

<!-- discord -->
Dritter und letzter Wochenbericht zu Zcash als Entwurf, die Seite liegt als PR in pulsehawk-site bei Ben. Zcash zählt {zu['abgehaengt']} verwaiste Blöcke neben {n(zu['kettenbloecke'])} Kettenblöcken. Auf Chipnet dauern 120 Blöcke üblich {d(bc['warten_120']['median_s'])}, {de(bc['diff1_prozent'])} % der Blöcke tragen Difficulty 1. Beide Zuhörer ohne Lücke. Bericht berichte/2026-12-05-wochenbericht-3-entwurf.md
<!-- /discord -->

## Was anders ist als in Wochenbericht 2

- **Fenster:** Die Woche beginnt an den Stichzeiten von Wochenbericht 2.
  - Zcash: Köpfe ab 27.11. 05:31:38 UTC, Zuhörer ab Lauf s65. s65 begann {d(-zc['anschluss_s'])} vor dem Ende von s64.
  - Chipnet: Köpfe ab 27.11. 05:31:27 UTC, Zuhörer ab dem Neustart am 27.11. 05:36:39 UTC.
- **Zcash-Zuhörer:** ausgewertet mit methods `listener/evaluate_zcash.py` (PR 3) statt mit dem alten Skript.
  - Das alte Skript bricht ab, sobald ein Lauf nach der Spitze der Köpfe endet. Das ist der in PR 3 beschriebene Fehler, hier im Probelauf wieder aufgetreten.
  - Gerechnet ist gegen die Köpfe vom 5.12. 05:33 UTC, abgerufen nach dem letzten ausgewerteten Lauf.
- **BCH Mainnet:** Es gibt keine neue Zählung, #348 bleibt einmalig. Der Abschnitt entfällt auf Seite und in den Texten. `b2b_pages.py` lässt ihn jetzt weg, wenn die Daten fehlen. Seiten 1 und 2 bleiben bytegleich.
- **Fehler korrigiert:** Der Satz zur Überlappung nannte fest „weekly report 1“. Er nennt jetzt den Vorbericht nach seiner Nummer.
- **Zebra ab 7.1.0:** bleibt im Wochenbericht, wie entschieden.

## a) Zahlentabelle

{tab}

## Zuhörer und Läufe (UTC)

- **Zcash, Serie „dauer“ ({zc['laeufe']} Läufe diese Woche):** keine Lücke, die Läufe überlappen. Der Lauf vom 5.12. ab 01:20 UTC läuft gerade.
  - Zwei Läufe endeten rot: 1.12. ab 16:46 UTC und 4.12. ab 19:58 UTC.
  - Ursache war jedes Mal der Schritt „kette danach abrufen“. Die Peers lehnten den Abruf der Köpfe nach dem Lauf ab.
  - Die Rohdaten waren schon committet, und der Folgelauf startete pünktlich. Es gibt also keine Lücke, nur die Auswertung über alle Läufe fehlte in diesen zwei Läufen.
  - Meine Zahlen hier rechnen aus den Rohdaten selbst und sind nicht betroffen.
- **BCH Chipnet ({bc['laeufe']} Läufe diese Woche):** keine Lücke. Seit dem Merge von #360 und #361 am 28.11. ist keine Kette mehr abgebrochen. Der Lauf vom 5.12. ab 01:39 UTC läuft gerade.

## b) Seite auf pulsehawk.io

pulsehawk-site#109:
- `/weekly/2026-12-06`, gebaut aus `data/weekly/2026-12-06.json`.
- Die Textprüfung findet nichts in 28 Seiten. Ben merged.

{zitat('zcash_59124', 'c) Forum Zcash 59124')}
{zitat('zcash_59124_letzter', "c') Forum Zcash 59124, Fassung mit Hinweis auf den letzten Wochenbericht")}
{zitat('bch_2173_12', 'd) Forum BCH 2173, Fassung mit 12 Blöcken')}
{zitat('bch_2173_120', "d') Forum BCH 2173, Fassung mit 120 Blöcken")}
{zitat('x', 'e) X-Post @pulsehawkio')}
**Doppelte Zahlen:** Der Zcash-Text nennt bewusst weder den Median noch die übliche Wartezeit für 6 Bestätigungen und auch keine 130 Bestätigungen. So kann der Follow-up-Text am Mo 7.12. diese Zahlen über 30 Tage bringen, ohne eine Zahl aus dem Wochentext zu wiederholen.

## PR-Nummern

- pulsehawk-site#109, Wochenseite 3, Ben merged
- dieser Bericht

## Offene Fragen an Ben

1. **Forum 59124:** c oder c'? c' sagt, dass es der letzte Wochenbericht zu Zcash ist, und kündigt den Follow-up für Montag an.
2. **Forum 2173:** 12 oder 120 Blöcke? Auf der Seite stehen beide.
3. **Folgefehler:** Soll der Schritt „kette danach abrufen“ der Zcash-Kette beim Abruf wiederholen, so wie der Start des Folgelaufs? Das wäre eine Workflow-Änderung, also ein eigener PR an dich. Ohne die Änderung fehlt bei einem Fehler nur die Auswertung des Laufs, keine Daten.

## Was Ben tun muss

- pulsehawk-site#109 mergen, am besten am So 6.12. vor dem Posten.
- Die drei Fragen beantworten und die Texte posten.
"""
open(sys.argv[3], "w").write(rep)
