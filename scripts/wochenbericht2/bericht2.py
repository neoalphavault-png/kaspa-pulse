import json, sys, re
z = json.load(open(sys.argv[1])); zc, bc, bm = z["zcash"], z["bch"], z["bch_mainnet"]
texte = open(sys.argv[2]).read()
def d(s):
    s = int(round(s)); h, r = divmod(s, 3600); m, x = divmod(r, 60)
    return " ".join((["%d h" % h] if h else []) + (["%d min" % m] if h or m else []) + ["%d s" % x])
n = lambda x: "{:,}".format(x).replace(",", ".")
de = lambda x: str(x).replace(".", ",")
zu = zc["zuhoerer"]; zk = zc["koepfe"]; bk = bc["koepfe"]; bz = bc["zuhoerer"]
c = lambda s: s.split()[0]
rate = 100*zu["abgehaengt"]/(zu["abgehaengt"]+zu["kettenbloecke"])
T = []
def row(*x): T.append("| " + " | ".join(x) + " |")
row("Zahl","Wert","Art","Datei","Commit","Stichzeit oder Fenster (UTC)"); row(*["---"]*6)
zf = "%s bis %s" % tuple(x.replace("T"," ").replace("Z","") for x in zu["fenster"])
row("Zcash, Kettenblöcke beim Zuhörer", n(zu["kettenbloecke"]), "counted", "`data/zcash-mainnet/lauscher-dauer/` Läufe %s bis %s, ausgewertet mit `scripts/zcash/lauscher_auswertung.py`" % (zu["laeufe"][0], zu["laeufe"][1]), "`%s`" % c(zu["commit"]), zf)
row("Zcash, verwaiste Blöcke (untere Grenze)", "%s (%s %%), davon %s ohne Kopf, Tiefe höchstens %s" % (zu["abgehaengt"], de(round(rate,2)), zu["ohne_kopf"], zu["groesste_tiefe"]), "counted", "wie oben", "`%s`" % c(zu["commit"]), "wie oben, Kette `%s`" % c(zk["commit"]))
kf = "%s bis %s, Abruf %s" % (zc["fenster"][0], zc["fenster"][1], zk["abruf_utc"])
row("Zcash, Blockabstände", "%s, Median %s, Mittel %s s" % (n(zc["abstaende"]), d(zc["median_s"]), de(zc["mittel_s"])), "counted", "`data/zcash-mainnet/koepfe.csv.gz`", "`%s`" % c(zk["commit"]), kf)
row("Zcash, Anteil über 75 s", "%s %%" % de(zc["ueber75_prozent"]), "counted", "wie oben", "`%s`" % c(zk["commit"]), "wie oben")
for k in (1,3,6):
    w = zc[f"warten_{k}"]; i = zc["computed_25s"].get(str(k)) or zc["computed_25s"][k]
    row("Zcash, %d Bestätigung%s, üblich / 9 von 10 / 99 von 100" % (k, "" if k==1 else "en"), "%s / %s / %s" % (d(w["median_s"]), d(w["p90_s"]), d(w["p99_s"])), "counted", "wie oben", "`%s`" % c(zk["commit"]), "wie oben")
    row("Zcash, ideale 25-s-Kette, %d Bestätigung%s" % (k, "" if k==1 else "en"), "%s / %s / %s" % (d(i["0.5"]), d(i["0.9"]), d(i["0.99"])), "computed", "Erlang, Mittel 25 s", "-", "-")
zb = zc["zebra"]
row("Zcash, Zebra-Verbindungen ab 7.1.0", "%s von %s (%s %%), je Lauf %s bis %s %%" % (zb["ab_7_1_0"], zb["verbindungen"], de(zb["anteil_prozent"]), de(zb["je_lauf_min_max_prozent"][0]), de(zb["je_lauf_min_max_prozent"][1])), "counted", "`data/zcash-mainnet/lauscher-dauer/s*-meta.json` (`peers[].software`)", "`%s`" % c(zu["commit"]), "Läufe %s bis %s" % (zu["laeufe"][0], zu["laeufe"][1]))
bf = "%s bis %s, Abruf %s" % (bc["fenster"][0], bc["fenster"][1], bk["abruf_utc"])
row("BCH Chipnet, Abstände der Woche", "%s, Blöcke %s bis %s, Median %s, Mittel %s s" % (n(bc["abstaende"]), n(bc["hoehen"][0]), n(bc["hoehen"][1]), d(bc["median_s"]), de(bc["mittel_s"])), "counted", "`data/bch-chipnet/koepfe.csv.gz`", "`%s`" % c(bk["commit"]), bf)
row("BCH Chipnet, Anteil Difficulty 1 in der Woche", "%s %% (%s Blöcke)" % (de(bc["diff1_prozent"]), n(bc["diff1"])), "counted", "wie oben", "`%s`" % c(bk["commit"]), "wie oben")
lf = "%s bis %s, Blöcke %s bis %s" % (bz["von"], bz["bis"], n(bz["hoehen"][0]), n(bz["hoehen"][1]))
for k in (1,3,6,12,120):
    w = bc[f"warten_{k}"]; i = bc["computed_60s"].get(str(k)) or bc["computed_60s"][k]
    row("BCH Chipnet, %d Blöcke nach Ankunft, üblich / 9 von 10 / 99 von 100" % k, "%s / %s / %s (Kopfzeit %s / %s / %s; 60-s-Ziel %s / %s / %s computed)" % (d(w["median_s"]), d(w["p90_s"]), d(w["p99_s"]), d(w["kopfzeit_median_s"]), d(w["kopfzeit_p90_s"]), d(w["kopfzeit_p99_s"]), d(i["0.5"]), d(i["0.9"]), d(i["0.99"])), "counted", "`data/bch-chipnet/lauscher/bloecke.csv`, Kopfzeit aus `koepfe.csv.gz`", "`%s`, `%s`" % (c(bz["commit"]), c(bk["commit"])), lf)
for k in ("1","3","6"):
    r = bm["k"][k]
    row("BCH Mainnet, %s Bestätigung%s, üblich / 9 von 10 / 99 von 100" % (k, "" if k=="1" else "en"), "gezählt %s / %s / %s, gerechnet %s / %s / %s" % tuple([d(r["counted_s"][p]) for p in ("0.5","0.9","0.99")] + [d(r["computed_s"][p]) for p in ("0.5","0.9","0.99")]), "counted und computed", "`data/bch-mainnet/wartezeit.json` auf `messung/bch-mainnet-probe`", "`%s`" % c(bm["commit"]), "2026-05-15 12:55:32 bis 2026-11-22 09:49:02, %s Abstände" % n(bm["abstaende"]))
tab = "\n".join(T)
luecke = bc["luecken"][0]
blocks = re.findall(r"== (\S+), (\d+) woerter, (\d+) zeichen, ok\n(.*?)\n", texte)
tx = {b[0]: b for b in blocks}
def zitat(name, titel):
    b = tx[name]; return "## %s (%s Wörter)\n\n> %s\n" % (titel, b[1], b[3])
rep = f"""# Zweiter Wochenbericht Zcash und Bitcoin Cash, Entwurf (Auftrag Ben 23.11.2026, Frist Fr 27.11. 12:00 Berlin)

**Kopf:** Entwurf mit Zahlen aus unseren Datenbranches, Stand Fr 27.11. 05:32 UTC. Die Seite liegt als PR in pulsehawk-site (pulsehawk-site#107, Ben merged), die Texte für Forum und X stehen unten, Ben postet am So 29.11. Neu ist eine Lücke im Chipnet-Zuhörer vom 25.11. 15:53:16 bis 27.11. 05:36:39 UTC, Ursache und Neustart unten.

<!-- discord -->
Zweiter Wochenbericht als Entwurf, die Seite liegt als PR in pulsehawk-site bei Ben. Zcash zählt {zu["abgehaengt"]} verwaiste Blöcke neben {n(zu["kettenbloecke"])} Kettenblöcken, 6 Bestätigungen üblich {d(zc["warten_6"]["median_s"])}. Der Chipnet-Zuhörer hatte eine Lücke vom 25.11. 15:53 bis 27.11. 05:36 UTC, weil der Folgelauf nicht starten konnte, er läuft wieder. Bericht berichte/2026-11-27-wochenbericht-2-entwurf.md
<!-- /discord -->

## Bens Vorgaben (22. bis 25.11.), umgesetzt

- **BCH Mainnet:** Die ganze Tabelle (1, 3 und 6 Bestätigungen, üblich, 9 von 10, 99 von 100, gezählt neben gerechnet) steht nur auf der Seite. Forum und X nennen nur die Zeile für 6 Bestätigungen.
- **Difficulty 1:** Jede Chipnet-Spanne trägt den Hinweis, auch im Forumstext. Der X-Text nennt keine Chipnet-Spanne.
- **Zebra ab 7.1.0:** Ohne neuen Bau aus den Lauf-Metadaten gezählt. Es sind Verbindungen eines Zuhörers, keine eindeutigen Knoten, und eine Alpha zählt nicht als 7.1.0.
- **Fenster:** Jede Zahl nennt ihr Fenster in UTC. Die Woche beginnt an den Stichzeiten von Wochenbericht 1.
- **12 oder 120 Blöcke:** Beide stehen auf der Seite. Für das Forum gibt es zwei Fassungen, Entscheidung am Entwurf (Frage 1).

## a) Zahlentabelle

Den Zcash-Lauf habe ich am 27.11. um 05:30 UTC von Hand gestartet (workflow_dispatch, keine Workflow-Änderung). Die Chipnet-Köpfe kamen über den Anstoß auf dem Datenbranch. Die Wartezeit für k Bestätigungen ist die Zeit von einem Block, bis k weitere Blöcke gefolgt sind.

{tab}

**Zcash, Zuhörer:** Ausgewertet sind nur die Läufe {zu["laeufe"][0]} bis {zu["laeufe"][1]} ({zu["laeufe"][2]} Läufe), gegen die Kette vom 27.11. 05:31 UTC, die nach den Läufen abgerufen wurde. Lauf s38 begann {d(-zc["anschluss_s"])} vor dem Ende von s37, dem letzten Lauf in Wochenbericht 1. Einzelne Blöcke dieser Minuten können in beiden Berichten stehen.

**BCH Chipnet:** Die Kopfzahlen laufen über die ganze Woche. Die Ankunftszeiten enden am 25.11. 15:51:53 UTC, wegen der Lücke unten.

## Lücken der Zuhörer (UTC)

- **Zcash, Serie „dauer“ ({zc["laeufe"]} Läufe dieser Woche):** keine, die Läufe überlappen.
- **BCH Chipnet:** eine Lücke von {luecke[0]} bis {luecke[1]}, {d(luecke[2])}.
  - **Ursache:** Der Lauf vom 25.11. ab 10:22 UTC wollte um 15:45 UTC den Folgelauf starten. Die GitHub-API antwortete zweimal mit HTTP 503 und 504. Der Workflow gibt dann nur eine Warnung aus, und die Kette endete mit dem Lauf um 15:53:16 UTC.
  - **Behebung:** Ich habe den Zuhörer am 27.11. um 05:36:39 UTC von Hand neu gestartet (workflow_dispatch mit denselben Eingaben, keine Workflow-Änderung).
  - **Vorschlag:** Der Workflow sollte den Start des Folgelaufs nach einem Fehler einige Male wiederholen. Das wäre eine Workflow-Änderung, also ein PR an Ben (Frage 2).

## b) Seite auf pulsehawk.io

pulsehawk-site#107:
- `/weekly/2026-11-29`, gebaut aus `data/weekly/2026-11-29.json`, das der Rechenlauf schreibt.
- `b2b_pages.py` baut jetzt eine Seite je Datei in `data/weekly/`. Woche 1 bleibt bytegleich.
- Textprüfung 0 von 27 Seiten mit Funden. Ben merged.

{zitat("zcash_59124", "c) Forum Zcash 59124")}
{zitat("bch_2173_12", "d) Forum BCH 2173, Fassung mit 12 Blöcken")}
{zitat("bch_2173_120", "d') Forum BCH 2173, Fassung mit 120 Blöcken")}
{zitat("x", "e) X-Post @pulsehawkio")}
## PR-Nummern

- pulsehawk-site#107, Wochenseite 2, Ben merged
- dieser Bericht

## Offene Fragen an Ben

1. Im Forum 2173 die Fassung mit 12 Blöcken (heutiges Fenster) oder mit 120 Blöcken (Fenster nach dem Upgrade)? Auf der Seite stehen beide.
2. Soll der Chipnet-Zuhörer den Start des Folgelaufs bei einem Fehler der GitHub-API wiederholen? Das wäre eine kleine Änderung in `bch-chipnet-lauscher.yml`, also ein PR an dich. Die Zcash-Kette hat dieselbe Stelle.
3. Miner je Fenster (Auftrag vom 25.11.): Deine Wahl zwischen eigenem Knoten (Befehl auf c2) und fremder Quelle (Freigabe des Hosts) steht noch aus.

## Was Ben tun muss

- pulsehawk-site#107 mergen, am besten am So 29.11. vor dem Posten.
- Die Texte c, d oder d' und e posten.
- Die drei Fragen beantworten.
"""
open(sys.argv[3], "w").write(rep)
print(len(rep.split()))
