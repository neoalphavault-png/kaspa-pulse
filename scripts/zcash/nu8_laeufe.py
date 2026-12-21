#!/usr/bin/env python3
"""nu8_laeufe.py - Laeufe von zcash-mainnet.yml im NU8-Fenster aus der Git-Geschichte.

Jeder gruene Lauf committet koepfe-meta.json auf messung/zcash-mainnet. Dieses
Skript liest jede Fassung dieser Datei ab einem Datum und listet je Lauf:
Abruf, Spitze, Peer-Software, Gegenproben (gleich/verglichen je Software),
verworfene Abzweige und abgebrochene Peer-Verbindungen. Rote Laeufe committen
nichts; sie kommen aus der Actions-Liste und werden im Bericht von Hand genannt.
Ausgegeben werden auch die UTC-Tage ohne gruenen Lauf.

  python3 scripts/zcash/nu8_laeufe.py --ref origin/messung/zcash-mainnet --ab 2026-12-17 --bis 2027-01-16 --json laeufe.json
"""
import argparse
import json
import subprocess
from datetime import date, timedelta

PFAD = "data/zcash-mainnet/koepfe-meta.json"


def git(*a):
    return subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="origin/messung/zcash-mainnet")
    ap.add_argument("--ab", required=True)
    ap.add_argument("--bis", required=True)
    ap.add_argument("--json", required=True)
    a = ap.parse_args()
    laeufe = []
    for zeile in git("log", a.ref, f"--since={a.ab}T00:00:00Z", "--format=%H", "--", PFAD).split():
        m = json.loads(git("show", f"{zeile}:{PFAD}"))
        laeufe.append({"commit": zeile[:8], "abruf_utc": m.get("abruf_utc"), "spitze": m.get("spitze_hoehe"),
                       "peer_software": m.get("peer_software"),
                       "gegenproben": [{k: g.get(k) for k in ("agent", "verglichen", "gleich")} for g in m.get("gegenproben", [])],
                       "gegenproben_ohne_antwort": len(m.get("gegenproben_ohne_antwort", [])),
                       "abzweige_verworfen": len(m.get("abzweige_verworfen", [])),
                       "peer_fehler": m.get("peer_fehler"), "checkpoints_geprueft": m.get("checkpoints_geprueft")})
    laeufe.sort(key=lambda x: x["abruf_utc"] or "")
    tage = {l["abruf_utc"][:10] for l in laeufe if l["abruf_utc"]}
    d, ende, ohne = date.fromisoformat(a.ab), date.fromisoformat(a.bis), []
    while d <= ende:
        if d.isoformat() not in tage:
            ohne.append(d.isoformat())
        d += timedelta(days=1)
    abw = sum(1 for l in laeufe for g in l["gegenproben"] if g["gleich"] != g["verglichen"])
    soft = sorted({g["agent"] for l in laeufe for g in l["gegenproben"]})
    r = {"laeufe_gruen": len(laeufe), "tage_ohne_gruenen_lauf": ohne, "gegenproben_software": soft,
         "laeufe_mit_gegenprobe_zebra": sum(1 for l in laeufe if any("Zebra" in (g["agent"] or "") for g in l["gegenproben"])),
         "laeufe_mit_gegenprobe_zakura": sum(1 for l in laeufe if any("Zakura" in (g["agent"] or "") for g in l["gegenproben"])),
         "gegenproben_mit_abweichung": abw, "abzweige_verworfen_summe": sum(l["abzweige_verworfen"] for l in laeufe),
         "laeufe": laeufe}
    with open(a.json, "w") as f:
        json.dump(r, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(json.dumps({k: v for k, v in r.items() if k != "laeufe"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
