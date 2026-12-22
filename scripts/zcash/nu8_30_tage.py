#!/usr/bin/env python3
"""nu8_30_tage.py - Zcash Mainnet, 30 Tage nach NU8 gegen die 30 Tage davor.

Ben, 21.12.2026: Fenster ab Block 3.685.000 (Blockzeit 17.12.2026 03:33:10 UTC)
bis zum letzten Block mit Blockzeit vor Aktivierungszeit + 30 x 24 h; zum
Vergleich die 30 x 24 h davor. Gleiche Rechenwege wie mainnet_auswertung.py
(Kennzahlen gegen eine ideale Kette, hier auf beiden Seiten 25 s, denn NU8
aendert die Zielzeit nicht), dazu Anteil ueber 75 s und ueber 150 s und die
Tagesmittel je UTC-Tag.

Schnitt nach Hoehe wie beim 30-Tage-Bericht NU7:
- nach: Bloecke ab der Aktivierungshoehe bis vor den ersten Block, dessen
  Blockzeit >= Aktivierungszeit + 30 x 24 h ist.
- vor: ab dem ersten Block mit Blockzeit >= Aktivierungszeit - 30 x 24 h bis
  Aktivierungshoehe - 1.
Jeder Block zaehlt mit seinem Abstand zum Vorgaenger (der Aktivierungsblock
also auf der Seite "nach").

Das Fenster "nach" ist vollstaendig, sobald ein Block mit Blockzeit nach dem
Fensterende vorliegt; sonst steht "vollstaendig": false in der Ausgabe.

  python3 scripts/zcash/nu8_30_tage.py --koepfe koepfe.csv.gz --meta koepfe-meta.json \\
      --json nu8.json --md nu8.md [--csv abstaende.csv]
  python3 scripts/zcash/nu8_30_tage.py --selbsttest
"""
import argparse
import csv
import gzip
import json
import math
import os
import statistics
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mainnet_auswertung as M  # noqa: E402

NU8 = 3_685_000
ZIEL = 25.0
TAGE = 30
GRENZEN = (75, 150)


def tagesmittel(paare):
    t = {}
    for _, z, a in paare:
        t.setdefault(datetime.fromtimestamp(z, timezone.utc).strftime("%Y-%m-%d"), []).append(a)
    return [{"tag_utc": k, "abstaende": len(v), "mittel_s": round(statistics.fmean(v), 2),
             "median_s": round(float(statistics.median(v)), 1)} for k, v in sorted(t.items())]


def seite(paare):
    k = M.kennzahlen(paare, ZIEL)
    ab = [a for _, _, a in paare]
    n = len(ab)
    for g in GRENZEN:
        k["gezaehlt"][f"anteil_ueber_{g}s_prozent"] = round(100 * sum(a > g for a in ab) / n, 3)
        k["berechnet"][f"anteil_ueber_{g}s_prozent"] = round(100 * math.exp(-g / ZIEL), 3)
    k["bereich"] = {"von_hoehe": paare[0][0], "bis_hoehe": paare[-1][0],
                    "von_utc": M.utc(paare[0][1]), "bis_utc": M.utc(paare[-1][1])}
    k["tagesmittel"] = tagesmittel(paare)
    return k


def auswerten(zeilen, nu8=NU8, tage=TAGE):
    """zeilen: [(hoehe, zeit)] nach hoehe, lueckenlos."""
    zt = dict(zeilen)
    if nu8 not in zt:
        raise SystemExit(f"aktivierungsblock {nu8} fehlt in den koepfen")
    t0 = zt[nu8]
    ende, anfang = t0 + tage * 86400, t0 - tage * 86400
    hoehen = sorted(zt)
    for a, b in zip(hoehen, hoehen[1:]):
        if b != a + 1:
            raise SystemExit(f"luecke in den koepfen nach hoehe {a}")
    erste_vor = next(h for h in hoehen if zt[h] >= anfang)
    if erste_vor - 1 not in zt:
        raise SystemExit("koepfe reichen nicht 30 tage vor die aktivierung zurueck")
    erste_danach = next((h for h in hoehen if h > nu8 and zt[h] >= ende), None)
    letzte_nach = (erste_danach - 1) if erste_danach else hoehen[-1]
    paar = lambda h: (h, zt[h], zt[h] - zt[h - 1])
    vor = [paar(h) for h in range(erste_vor, nu8)]
    nach = [paar(h) for h in range(nu8, letzte_nach + 1)]
    return {
        "aktivierung": {"hoehe": nu8, "blockzeit_utc": M.utc(t0)},
        "fensterende_utc": M.utc(ende), "fensteranfang_vor_utc": M.utc(anfang),
        "vollstaendig": erste_danach is not None,
        "spitze": {"hoehe": hoehen[-1], "blockzeit_utc": M.utc(zt[hoehen[-1]])},
        "vor_nu8": seite(vor), "nach_nu8": seite(nach),
    }


def md(r, meta):
    z = [f"Quelle: eigene Header ueber P2P, Abruf {meta.get('abruf_utc')}. Peer-Software: "
         f"{', '.join(meta.get('peer_software') or [])}. Gegenproben: "
         + (", ".join(f"{g['agent']} {g['gleich']}/{g['verglichen']}" for g in meta.get("gegenproben", [])) or "keine") + ".",
         f"Aktivierung {r['aktivierung']['hoehe']:,} um {r['aktivierung']['blockzeit_utc']} UTC, "
         f"Fensterende {r['fensterende_utc']} UTC, vollstaendig: {'ja' if r['vollstaendig'] else 'nein'}.", ""]
    for teil, titel in (("vor_nu8", "30 Tage vor NU8"), ("nach_nu8", "30 Tage ab NU8")):
        k = r[teil]
        g, b = k["gezaehlt"], k["berechnet"]
        z += [f"### {titel}, gegen 25 s ({k['abstaende']:,} Abstaende, Bloecke {k['bereich']['von_hoehe']:,} bis "
              f"{k['bereich']['bis_hoehe']:,}, {k['bereich']['von_utc']} bis {k['bereich']['bis_utc']} UTC)", "",
              "| Kennzahl | gezaehlt | berechnet |", "|---|---:|---:|",
              f"| Mittel | {g['mittel_s']} s | {b['mittel_s']:.0f} s |",
              f"| Median | {g['median_s']} s | {b['median_s']} s |",
              f"| p90 | {g['p90_s']} s | {b['p90_s']} s |",
              f"| p99 | {g['p99_s']} s | {b['p99_s']} s |"]
        z += [f"| Anteil ueber {x} s | {g[f'anteil_ueber_{x}s_prozent']} % | {b[f'anteil_ueber_{x}s_prozent']} % |" for x in GRENZEN]
        z += [f"| Laengste Luecke | {g['laengste_luecke_s']} s (vor Block {g['laengste_luecke_vor_block']:,}, "
              f"{g['laengste_luecke_utc']} UTC) | {b['laengste_luecke_s']} s |",
              f"| Negative Abstaende | {g['negativ']} | 0 |", "",
              "| Tag (UTC) | Abstaende | Mittel | Median |", "|---|---:|---:|---:|"]
        z += [f"| {t['tag_utc']} | {t['abstaende']:,} | {t['mittel_s']} s | {t['median_s']} s |" for t in k["tagesmittel"]]
        z.append("")
    return "\n".join(z)


def selbsttest():
    n = 0

    def ok(c, was):
        nonlocal n
        n += 1
        if not c:
            raise SystemExit("FEHLER: " + was)
    # Kette mit genau 25 s, Aktivierung bei 1000, 30 Tage = 103680 Bloecke
    z = [(h, 1_000_000 + 25 * h) for h in range(0, 1000 + 2 * 103_680 + 10)]
    r = auswerten(z, nu8=1000 + 103_680, tage=30)
    ok(r["vollstaendig"], "vollstaendig")
    ok(r["nach_nu8"]["abstaende"] == 103_680, "abstaende nach")
    ok(r["vor_nu8"]["abstaende"] == 103_680, "abstaende vor")
    ok(r["nach_nu8"]["bereich"]["von_hoehe"] == 1000 + 103_680, "aktivierungsblock zaehlt nach")
    ok(r["vor_nu8"]["bereich"]["bis_hoehe"] == 1000 + 103_679, "vor endet davor")
    ok(r["nach_nu8"]["gezaehlt"]["median_s"] == 25, "median")
    ok(r["nach_nu8"]["gezaehlt"]["anteil_ueber_75s_prozent"] == 0, "anteil 75")
    ok(len(r["nach_nu8"]["tagesmittel"]) in (30, 31), "tagesmittel")
    ok(r["nach_nu8"]["berechnet"]["anteil_ueber_75s_prozent"] == round(100 * math.exp(-3), 3), "berechnet 75")
    # unvollstaendig: Kette endet vor Fensterende
    r2 = auswerten(z[:1000 + 103_680 + 500], nu8=1000 + 103_680)
    ok(not r2["vollstaendig"] and r2["nach_nu8"]["abstaende"] == 500, "unvollstaendig")
    # eine Luecke von 200 s
    z3 = [(h, t + (175 if h >= 1000 + 103_700 else 0)) for h, t in z]
    r3 = auswerten(z3, nu8=1000 + 103_680)
    g = r3["nach_nu8"]["gezaehlt"]
    ok(g["laengste_luecke_s"] == 200 and g["laengste_luecke_vor_block"] == 1000 + 103_700, "laengste luecke")
    ok(g["anteil_ueber_150s_prozent"] > 0, "anteil 150")
    print(f"{n} pruefungen, alle bestanden")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--koepfe")
    ap.add_argument("--meta")
    ap.add_argument("--json")
    ap.add_argument("--md")
    ap.add_argument("--csv", help="Abstaende beider Fenster: seite,height,timestamp,interval_s")
    ap.add_argument("--selbsttest", action="store_true")
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    meta = json.load(open(a.meta))
    with gzip.open(a.koepfe, "rt") as f:
        zeilen = sorted((int(z["hoehe"]), int(z["zeit"])) for z in csv.DictReader(f))
    r = auswerten(zeilen)
    r["quelle"] = {"abruf_utc": meta.get("abruf_utc"), "peer_software": meta.get("peer_software"),
                   "gegenproben": meta.get("gegenproben"), "pruefungen": meta.get("pruefungen"),
                   "checkpoints_geprueft": meta.get("checkpoints_geprueft"),
                   "abzweige_verworfen": len(meta.get("abzweige_verworfen", [])),
                   "peer_fehler": meta.get("peer_fehler")}
    with open(a.json, "w") as f:
        json.dump(r, f, indent=2, ensure_ascii=False)
        f.write("\n")
    with open(a.md, "w") as f:
        f.write(md(r, meta))
    if a.csv:
        zt = dict(zeilen)
        with open(a.csv, "w") as f:
            f.write("side,height,timestamp,interval_s\n")
            for teil, name in (("vor_nu8", "before"), ("nach_nu8", "after")):
                b = r[teil]["bereich"]
                for h in range(b["von_hoehe"], b["bis_hoehe"] + 1):
                    f.write(f"{name},{h},{zt[h]},{zt[h] - zt[h - 1]}\n")
    print(json.dumps({"vollstaendig": r["vollstaendig"], "vor": r["vor_nu8"]["abstaende"],
                      "nach": r["nach_nu8"]["abstaende"], "spitze": r["spitze"]["hoehe"]}))


if __name__ == "__main__":
    main()
