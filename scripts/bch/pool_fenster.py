#!/usr/bin/env python3
"""pool_fenster.py - Erkannte Pools je Fenster von N Bloecken, BCH Mainnet.

Auftrag Ben 18.12.2026: ParyonUSD schreibt (Blog 22.10.2026), mit einer Einloesefrist
von 120 Bloecken komme fast jeder groessere Pool an die Reihe. Nachgezaehlt wird mit
den Kennungen aus coinbase_kennung.py (Zaehlung je 12 Bloecke, #378), in der
vorsichtigen Fassung (Regel 6 dort: Gruppen, die nur zusammenfassen, nie trennen).

Je Fenstergroesse (120 und 12 zum Vergleich), je Art (ohne Ueberlappung, gleitend):
- Zahl verschiedener erkannter Pools je Fenster. Bloecke ohne Kennung zaehlen hier
  NICHT als Pool; sie stehen getrennt (Bloecke ohne Kennung je Fenster).
- Fuer jeden Pool mit mindestens 2 % aller Bloecke im Zeitraum: Anteil der Fenster, in
  denen er mindestens einen Block hat. Dazu: Anteil der Fenster, in denen alle diese
  Pools vorkommen, und wie viele von ihnen ueblicherweise vorkommen.
Ohne Ueberlappung: Fenster ab dem ersten Block, ein Rest am Ende zaehlt nicht.

  python3 scripts/bch/pool_fenster.py --csv coinbase-30d.csv --json out.json
  python3 scripts/bch/pool_fenster.py --selbsttest
"""
import argparse
import csv
import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coinbase_kennung as C  # noqa: E402

GROESSEN = (120, 12)
# Grenzen fuer "groesserer Pool" (Ben 21.12.2026: Hauptzahl 5 %, daneben 2 %).
# "solo" ist eine Sammelgruppe aus mehreren Kennungen (Regel 6 in coinbase_kennung.py)
# und kein einzelner Pool; die 2-%-Werte gibt es darum zusaetzlich ohne "solo".
LISTEN = (("pools_ab_5_prozent", 0.05, ()), ("pools_ab_2_prozent", 0.02, ()),
          ("pools_ab_2_prozent_ohne_solo", 0.02, ("solo",)))


def fenster(bloecke, n, gleitend):
    schritt = 1 if gleitend else n
    out = []
    for i in range(0, len(bloecke) - n + 1, schritt):
        w = bloecke[i:i + n]
        if w[-1][0] - w[0][0] != n - 1:
            continue                       # nicht lueckenlos
        out.append(w)
    return out


def listenwerte(liste, da):
    vorhanden = [sum(1 for p in liste if p in s) for s in da]
    return {"anzahl": len(liste),
            "je_pool_anteil_fenster": {p: round(sum(1 for s in da if p in s) / len(da), 4) for p in liste},
            "anteil_fenster_mit_allen": round(sum(1 for x in vorhanden if x == len(liste)) / len(da), 4),
            "vorhanden_je_fenster_median": C.q(vorhanden, 0.5),
            "vorhanden_je_fenster_9_von_10_mindestens": C.q(vorhanden, 0.1),
            "vorhanden_je_fenster_min": min(vorhanden)}


def auswerten(bloecke):
    """bloecke: [(hoehe, zeit, kennung)] nach hoehe."""
    g = C.gruppen([k for _, _, k in bloecke])
    gr = [(h, t, g[k]) for h, t, k in bloecke]
    gesamt = Counter(x for _, _, x in gr)
    n = len(gr)
    listen = {name: sorted([p for p, c in gesamt.items() if p != C.OHNE and p not in ohne and c / n >= grenze],
                           key=lambda p: -gesamt[p]) for name, grenze, ohne in LISTEN}
    mitglieder = {}
    for k in set(k for _, _, k in bloecke):
        mitglieder.setdefault(g[k], set()).add(k)
    iso = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    erg = {"bloecke": n, "hoehen": [gr[0][0], gr[-1][0]], "zeitraum_utc": [iso(gr[0][1]), iso(gr[-1][1])],
           "erkannte_pools_im_zeitraum": len([p for p in gesamt if p != C.OHNE]),
           "ohne_kennung_bloecke": gesamt.get(C.OHNE, 0),
           "fenster": {}}
    for name, liste in listen.items():
        erg[name] = [{"pool": p, "bloecke": gesamt[p], "anteil": round(gesamt[p] / n, 4),
                      "kennungen_in_gruppe": len(mitglieder[p])} for p in liste]
    for groesse in GROESSEN:
        for art, gl in (("ohne_ueberlappung", False), ("gleitend", True)):
            ws = fenster(gr, groesse, gl)
            pools = [len({x for _, _, x in w if x != C.OHNE}) for w in ws]
            ohne = [sum(1 for _, _, x in w if x == C.OHNE) for w in ws]
            da = [{x for _, _, x in w} for w in ws]
            schwach = min(range(len(ws)), key=lambda i: (pools[i], i))
            erg["fenster"][f"{groesse}_{art}"] = {
                "fenster": len(ws),
                "rest_bloecke_ohne_fenster": (len(gr) - len(ws) * groesse) if not gl else 0,
                "pools_je_fenster": {"median": C.q(pools, 0.5), "9_von_10_mindestens": C.q(pools, 0.1),
                                     "min": min(pools), "max": max(pools),
                                     "verteilung": dict(sorted(Counter(pools).items()))},
                "schwaechstes_fenster": {"hoehen": [ws[schwach][0][0], ws[schwach][-1][0]],
                                         "zeit_utc": [iso(ws[schwach][0][1]), iso(ws[schwach][-1][1])],
                                         "pools": pools[schwach]},
                "ohne_kennung_je_fenster": {"median": C.q(ohne, 0.5), "max": max(ohne),
                                            "fenster_mit_mindestens_einem": sum(1 for x in ohne if x)},
                **{name: listenwerte(liste, da) for name, liste in listen.items()},
            }
    return erg


def fenster_csv(bloecke, pfad, groesse=120):
    """Je Fenster ohne Ueberlappung eine Zeile, mit vorhandenen und fehlenden Pools ab 2 % und ab 5 %."""
    g = C.gruppen([k for _, _, k in bloecke])
    gr = [(h, t, g[k]) for h, t, k in bloecke]
    e = auswerten(bloecke)
    l2 = [x["pool"] for x in e["pools_ab_2_prozent"]]
    l5 = [x["pool"] for x in e["pools_ab_5_prozent"]]
    iso = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    with open(pfad, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["von_hoehe", "bis_hoehe", "zeit_von_utc", "zeit_bis_utc", "erkannte_pools", "bloecke_ohne_kennung",
                    "pools_ab_2_prozent_vorhanden", "pools_ab_2_prozent_fehlend",
                    "pools_ab_5_prozent_vorhanden", "pools_ab_5_prozent_fehlend"])
        for ws in fenster(gr, groesse, False):
            da = {x for _, _, x in ws}
            w.writerow([ws[0][0], ws[-1][0], iso(ws[0][1]), iso(ws[-1][1]), len(da - {C.OHNE}),
                        sum(1 for _, _, x in ws if x == C.OHNE),
                        sum(1 for p in l2 if p in da), " ".join(p for p in l2 if p not in da),
                        sum(1 for p in l5 if p in da), " ".join(p for p in l5 if p not in da)])


def selbsttest():
    n = 0

    def ok(c, was):
        nonlocal n
        n += 1
        if not c:
            raise SystemExit("FEHLER: " + was)
    namen = ["Alphapool", "Betapool", "Gammapool", C.OHNE]
    b = [(1000 + i, 1_000_000 + 600 * i, namen[i % 4]) for i in range(250)]
    ok(len(fenster(b, 120, False)) == 2 and len(fenster(b, 120, True)) == 131, "zahl der fenster")
    ok(len(fenster(b[:50] + b[51:], 12, False)) == 19, "luecke bricht fenster")
    e = auswerten(b)
    f = e["fenster"]["12_gleitend"]
    ok(f["pools_je_fenster"]["min"] == 3 and f["pools_je_fenster"]["max"] == 3, "ohne kennung ist kein pool")
    ok(f["ohne_kennung_je_fenster"]["median"] == 3, "ohne kennung getrennt gezaehlt")
    ok(e["fenster"]["120_ohne_ueberlappung"]["rest_bloecke_ohne_fenster"] == 10, "rest")
    ok([x["pool"] for x in e["pools_ab_2_prozent"]] == ["alphapool", "betapool", "gammapool"], "pools ab 2 %")
    ok(f["pools_ab_2_prozent"]["anteil_fenster_mit_allen"] == 1.0, "alle grossen pools da")
    # seltener pool: unter 2 % zaehlt nicht zu den grossen, wohl aber als erkannter pool
    b2 = [(h, t, "Rarepool" if h == 1005 else k) for h, t, k in b]
    e2 = auswerten(b2)
    ok("rarepool" not in [x["pool"] for x in e2["pools_ab_2_prozent"]], "unter 2 % nicht gross")
    ok(e2["fenster"]["12_gleitend"]["pools_je_fenster"]["max"] == 4, "seltener pool zaehlt als erkannt")
    b3 = [(1000 + i, 1_000_000 + 600 * i, "Alphapool" if i % 25 else ("solo" if i % 50 else "Mined on SoloBCH")) for i in range(500)]
    e3 = auswerten(b3)
    ok([x["pool"] for x in e3["pools_ab_5_prozent"]] == ["alphapool"], "grenze 5 %")
    ok([x["pool"] for x in e3["pools_ab_2_prozent"]] == ["alphapool", "solo"], "grenze 2 % mit solo")
    ok(e3["pools_ab_2_prozent"][1]["kennungen_in_gruppe"] == 2, "kennungen je gruppe")
    ok([x["pool"] for x in e3["pools_ab_2_prozent_ohne_solo"]] == ["alphapool"], "ohne solo")
    ok(e3["fenster"]["120_gleitend"]["pools_ab_5_prozent"]["anteil_fenster_mit_allen"] == 1.0, "5 % in allen fenstern gezaehlt")
    print(f"{n} pruefungen, alle bestanden")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv")
    ap.add_argument("--json")
    ap.add_argument("--fenster-csv", help="120er-Fenster ohne Ueberlappung als CSV")
    ap.add_argument("--selbsttest", action="store_true")
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    with open(a.csv) as f:
        b = sorted((int(r["hoehe"]), int(r["zeit"]), r["kennung"]) for r in csv.DictReader(f))
    erg = auswerten(b)
    if a.fenster_csv:
        fenster_csv(b, a.fenster_csv)
    with open(a.json, "w") as f:
        json.dump(erg, f, indent=1, ensure_ascii=False)
    print(json.dumps({k: v["pools_je_fenster"]["median"] for k, v in erg["fenster"].items()}))


if __name__ == "__main__":
    main()
