#!/usr/bin/env python3
"""nu8_7_tage.py - Zcash Mainnet, 7 Tage nach NU8 gegen die 7 Tage davor.

Ben, 24.12.2026. Uhr: Header-Zeiten (vom Miner gesetzt), wie im 30-Tage-Bericht
zu NU7.
- Fenster A (nach NU8): ab Block 3.685.000 bis vor den ersten Block, dessen
  Header-Zeit >= Aktivierungszeit + 7 x 24 h ist (Schnitt nach Hoehe).
- Fenster B (davor): ab dem ersten Block mit Header-Zeit >= Aktivierungszeit
  - 7 x 24 h bis Block 3.684.999.
Jeder Block zaehlt mit seinem Abstand zum Vorgaenger; Bloecke = Intervalle.

Kennzahlen je Fenster: Bloecke, Intervalle, Median, Mittel, Anteil ueber 75 s
(und 150 s), laengster Abstand mit Hoehe (aus nu8_30_tage.seite, das die
Rechenwege von mainnet_auswertung.py nimmt), dazu die Wartezeit auf k
Bestaetigungen wie tools/conf_wait.py in pulsehawk/methods: fuer jeden Block h
im Fenster die Zeit von Block h-1 bis Block h+k-1, beide im Fenster bzw. davor,
geschlossenes Fenster (h+k-1 <= letzter Block des Fensters). Daneben berechnet
fuer eine ideale Kette mit 25 s (Erlang mit k Stufen).

Soll gegen Ist (A): ideale Kette 7 x 86.400 s / 25 s = 24.192 Bloecke gegen die
gezaehlten.

Mit --tage 1 dieselbe Rechnung fuer die ersten 24 Stunden nach der Aktivierung
(Fenster C) gegen die 24 Stunden davor (Ben, 24.12.2026, Zusatz); die Schluessel
heissen dann ebenfalls fenster_a_nach_nu8 / fenster_b_vor_nu8, "tage" steht in
der Ausgabe.

Luecken: fehlt eine Hoehe zwischen dem Block vor Fenster B und dem letzten
Block von A, steht sie unter "luecken" und "belegt" ist false.

  python3 scripts/zcash/nu8_7_tage.py --koepfe koepfe.csv.gz --meta koepfe-meta.json \\
      --json nu8-7.json --csv nu8-7-abstaende.csv
  python3 scripts/zcash/nu8_7_tage.py --selbsttest
"""
import argparse
import csv
import gzip
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mainnet_auswertung as M  # noqa: E402
import nu8_30_tage as N  # noqa: E402

NU8 = 3_685_000
ZIEL = 25.0
TAGE = 7
KS = (6,)
PS = (0.5, 0.9, 0.99)


def erlang_cdf(x, k, mittel):
    lam = x / mittel
    term = math.exp(-lam)
    summe = term
    for i in range(1, k):
        term *= lam / i
        summe += term
    return 1 - summe


def erlang_quantil(p, k, mittel):
    lo, hi = 0.0, mittel * (k + 20) * 4
    for _ in range(200):
        mid = (lo + hi) / 2
        if erlang_cdf(mid, k, mittel) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def warten(zt, k, erste, letzte):
    return [zt[h + k - 1] - zt[h - 1] for h in range(erste, letzte - k + 2) if h - 1 in zt and h + k - 1 in zt]


def luecken(hoehen_da, von, bis):
    fehlt, out, start = [h for h in range(von, bis + 1) if h not in hoehen_da], [], None
    for i, h in enumerate(fehlt):
        if start is None:
            start = h
        if i + 1 == len(fehlt) or fehlt[i + 1] != h + 1:
            out.append({"von_hoehe": start, "bis_hoehe": h, "bloecke": h - start + 1})
            start = None
    return out


def auswerten(zeilen, nu8=NU8, tage=TAGE):
    zt = dict(zeilen)
    if nu8 not in zt:
        return {"belegt": False, "grund": f"aktivierungsblock {nu8} fehlt in den koepfen"}
    t0 = zt[nu8]
    ende, anfang = t0 + tage * 86400, t0 - tage * 86400
    hoehen = sorted(zt)
    vor_kandidaten = [h for h in hoehen if h < nu8 and zt[h] >= anfang]
    if not vor_kandidaten or min(vor_kandidaten) - 1 not in zt and min(vor_kandidaten) == hoehen[0]:
        return {"belegt": False, "grund": "koepfe reichen nicht vor fenster b zurueck"}
    erste_b = min(vor_kandidaten)
    erste_danach = next((h for h in hoehen if h > nu8 and zt[h] >= ende), None)
    letzte_a = (erste_danach - 1) if erste_danach else hoehen[-1]
    lk = luecken(set(zt), erste_b - 1, letzte_a)
    r = {
        "uhr": "header-zeiten (vom miner gesetzt), utc",
        "tage": tage,
        "aktivierung": {"hoehe": nu8, "header_zeit_utc": M.utc(t0)},
        "fenster_a_ende_utc": M.utc(ende), "fenster_b_anfang_utc": M.utc(anfang),
        "vollstaendig": erste_danach is not None,
        "luecken": lk,
        "belegt": erste_danach is not None and not lk,
        "spitze": {"hoehe": hoehen[-1], "header_zeit_utc": M.utc(zt[hoehen[-1]])},
    }
    if lk:
        r["grund"] = "luecken in den koepfen"
        return r
    for name, von, bis in (("fenster_b_vor_nu8", erste_b, nu8 - 1), ("fenster_a_nach_nu8", nu8, letzte_a)):
        paare = [(h, zt[h], zt[h] - zt[h - 1]) for h in range(von, bis + 1)]
        s = N.seite(paare)
        s.pop("tagesmittel", None)
        s["bloecke"] = bis - von + 1
        s["wartezeit"] = {}
        for k in KS:
            w = warten(zt, k, von, bis)
            s["wartezeit"][f"{k}_bestaetigungen"] = {
                "anzahl": len(w),
                "gezaehlt_s": {str(p): round(M.quantil(w, p), 1) for p in PS},
                "berechnet_s": {str(p): round(erlang_quantil(p, k, ZIEL), 1) for p in PS},
            }
        r[name] = s
    soll = tage * 86400 / ZIEL
    ist = r["fenster_a_nach_nu8"]["bloecke"]
    r["soll_gegen_ist_a"] = {"zielzeit_s": ZIEL, "soll_bloecke_computed": soll, "ist_bloecke_counted": ist,
                             "abweichung_bloecke": ist - soll, "abweichung_prozent": round(100 * (ist - soll) / soll, 3)}
    return r


def selbsttest():
    n = 0

    def ok(c, was):
        nonlocal n
        n += 1
        if not c:
            raise SystemExit("FEHLER: " + was)
    ok(abs(erlang_quantil(0.5, 1, 25) - 25 * math.log(2)) < 0.01, "median einer stufe")
    ok(round(erlang_quantil(0.5, 6, 600)) == 3402, "median sechs stufen bei 600 s wie conf_wait")
    a = 1000 + 24_192
    z = [(h, 1_000_000 + 25 * h) for h in range(0, a + 24_192 + 10)]
    r = auswerten(z, nu8=a)
    ok(r["belegt"], "belegt")
    ok(r["fenster_a_nach_nu8"]["bloecke"] == 24_192 and r["fenster_b_vor_nu8"]["bloecke"] == 24_192, "bloecke")
    ok(r["soll_gegen_ist_a"]["abweichung_prozent"] == 0, "soll gleich ist")
    w = r["fenster_a_nach_nu8"]["wartezeit"]["6_bestaetigungen"]
    ok(w["gezaehlt_s"]["0.5"] == 150 and w["anzahl"] == 24_192 - 5, "wartezeit 6, geschlossenes fenster")
    ok(r["fenster_a_nach_nu8"]["gezaehlt"]["anteil_ueber_75s_prozent"] == 0, "anteil 75")
    z2 = [x for x in z if not (a + 100 <= x[0] <= a + 102)]
    r2 = auswerten(z2, nu8=a)
    ok(not r2["belegt"] and r2["luecken"] == [{"von_hoehe": a + 100, "bis_hoehe": a + 102, "bloecke": 3}], "luecke")
    r3 = auswerten(z[:a + 500], nu8=a)
    ok(not r3["belegt"] and not r3["vollstaendig"], "unvollstaendig nicht belegt")
    r4 = auswerten(z, nu8=a, tage=1)
    ok(r4["belegt"] and r4["fenster_a_nach_nu8"]["bloecke"] == 3456 and r4["soll_gegen_ist_a"]["soll_bloecke_computed"] == 3456,
       "24 stunden")
    print(f"{n} pruefungen, alle bestanden")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--koepfe")
    ap.add_argument("--meta")
    ap.add_argument("--json")
    ap.add_argument("--csv", help="Abstaende beider Fenster: fenster,height,header_time_utc_unix,interval_s")
    ap.add_argument("--tage", type=int, default=TAGE, help="Fensterlaenge je Seite in Tagen (Standard 7, Fenster C: 1)")
    ap.add_argument("--selbsttest", action="store_true")
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    meta = json.load(open(a.meta))
    with gzip.open(a.koepfe, "rt") as f:
        zeilen = sorted((int(z["hoehe"]), int(z["zeit"])) for z in csv.DictReader(f))
    r = auswerten(zeilen, tage=a.tage)
    r["quelle"] = {k: meta.get(k) for k in ("abruf_utc", "peer_software", "gegenproben", "pruefungen",
                                             "checkpoints_geprueft", "peer_fehler")}
    r["quelle"]["abzweige_verworfen"] = len(meta.get("abzweige_verworfen", []))
    with open(a.json, "w") as f:
        json.dump(r, f, indent=2, ensure_ascii=False)
        f.write("\n")
    if a.csv and r.get("fenster_a_nach_nu8"):
        zt = dict(zeilen)
        with open(a.csv, "w") as f:
            f.write("window,height,header_time_unix_utc,interval_s\n")
            for name, teil in (("B", "fenster_b_vor_nu8"), ("A", "fenster_a_nach_nu8")):
                b = r[teil]["bereich"]
                for h in range(b["von_hoehe"], b["bis_hoehe"] + 1):
                    f.write(f"{name},{h},{zt[h]},{zt[h] - zt[h - 1]}\n")
    print(json.dumps({"belegt": r["belegt"], "luecken": r.get("luecken"), "spitze": r.get("spitze")}))


if __name__ == "__main__":
    main()
