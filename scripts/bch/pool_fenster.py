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
SCHWELLE = 0.02


def fenster(bloecke, n, gleitend):
    schritt = 1 if gleitend else n
    out = []
    for i in range(0, len(bloecke) - n + 1, schritt):
        w = bloecke[i:i + n]
        if w[-1][0] - w[0][0] != n - 1:
            continue                       # nicht lueckenlos
        out.append(w)
    return out


def auswerten(bloecke):
    """bloecke: [(hoehe, zeit, kennung)] nach hoehe."""
    g = C.gruppen([k for _, _, k in bloecke])
    gr = [(h, t, g[k]) for h, t, k in bloecke]
    gesamt = Counter(x for _, _, x in gr)
    n = len(gr)
    gross = sorted([p for p, c in gesamt.items() if p != C.OHNE and c / n >= SCHWELLE], key=lambda p: -gesamt[p])
    iso = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    erg = {"bloecke": n, "hoehen": [gr[0][0], gr[-1][0]], "zeitraum_utc": [iso(gr[0][1]), iso(gr[-1][1])],
           "erkannte_pools_im_zeitraum": len([p for p in gesamt if p != C.OHNE]),
           "ohne_kennung_bloecke": gesamt.get(C.OHNE, 0),
           "pools_ab_2_prozent": [{"pool": p, "bloecke": gesamt[p], "anteil": round(gesamt[p] / n, 4)} for p in gross],
           "fenster": {}}
    for groesse in GROESSEN:
        for art, gl in (("ohne_ueberlappung", False), ("gleitend", True)):
            ws = fenster(gr, groesse, gl)
            pools = [len({x for _, _, x in w if x != C.OHNE}) for w in ws]
            ohne = [sum(1 for _, _, x in w if x == C.OHNE) for w in ws]
            da = [{x for _, _, x in w} for w in ws]
            gross_da = [sum(1 for p in gross if p in s) for s in da]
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
                "pools_ab_2_prozent": {
                    "anzahl": len(gross),
                    "je_pool_anteil_fenster": {p: round(sum(1 for s in da if p in s) / len(ws), 4) for p in gross},
                    "anteil_fenster_mit_allen": round(sum(1 for x in gross_da if x == len(gross)) / len(ws), 4),
                    "vorhanden_je_fenster_median": C.q(gross_da, 0.5),
                    "vorhanden_je_fenster_9_von_10_mindestens": C.q(gross_da, 0.1),
                    "vorhanden_je_fenster_min": min(gross_da),
                },
            }
    return erg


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
    print(f"{n} pruefungen, alle bestanden")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv")
    ap.add_argument("--json")
    ap.add_argument("--selbsttest", action="store_true")
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    with open(a.csv) as f:
        b = sorted((int(r["hoehe"]), int(r["zeit"]), r["kennung"]) for r in csv.DictReader(f))
    erg = auswerten(b)
    with open(a.json, "w") as f:
        json.dump(erg, f, indent=1, ensure_ascii=False)
    print(json.dumps({k: v["pools_je_fenster"]["median"] for k, v in erg["fenster"].items()}))


if __name__ == "__main__":
    main()
