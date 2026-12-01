"""data/weekly/2026-11-29.json fuer die Seite aus zahlen.json (wb2.py)."""
import json, sys
z = json.load(open(sys.argv[1])); zc, bc, bm = z["zcash"], z["bch"], z["bch_mainnet"]
r = lambda x: round(x, 1)
def W(f): a, b = [x.replace(" ","T").replace("Z","")[:19]+"Z" for x in f]; return {"from_utc": a, "to_utc": b}
d = {"number": 2, "published": "2026-11-29", "format": 2,
 "zcash": {"window": W(zc["fenster"]), "heights": zc["hoehen"], "intervals": zc["abstaende"], "median_s": zc["median_s"], "mean_s": zc["mittel_s"],
           "over_75_pct": zc["ueber75_prozent"],
           "wait": {str(k): {p: r(zc[f"warten_{k}"][f]) for p, f in (("median_s","median_s"),("p90_s","p90_s"),("p99_s","p99_s"))} for k in (1,3,6)},
           "ideal": {str(k): {"median_s": zc["computed_25s"][str(k)]["0.5"] if str(k) in zc["computed_25s"] else zc["computed_25s"][k]["0.5"],
                              "p90_s": (zc["computed_25s"].get(str(k)) or zc["computed_25s"][k])["0.9"],
                              "p99_s": (zc["computed_25s"].get(str(k)) or zc["computed_25s"][k])["0.99"]} for k in (1,3,6)},
           "listener_window": W(zc["zuhoerer"]["fenster"]), "chain_blocks": zc["zuhoerer"]["kettenbloecke"],
           "orphaned": zc["zuhoerer"]["abgehaengt"], "orphaned_without_header": zc["zuhoerer"]["ohne_kopf"], "max_depth": zc["zuhoerer"]["groesste_tiefe"],
           "gaps": zc["luecken"], "overlap_s": -zc["anschluss_s"] if zc["anschluss_s"] < 0 else 0,
           "zebra": {"runs": zc["zebra"]["laeufe"], "connections": zc["zebra"]["verbindungen"], "at_least_7_1_0": zc["zebra"]["ab_7_1_0"],
                     "pct": zc["zebra"]["anteil_prozent"], "run_min_pct": zc["zebra"]["je_lauf_min_max_prozent"][0], "run_max_pct": zc["zebra"]["je_lauf_min_max_prozent"][1]}},
 "bch": {"activation_height": bc["aktivierung"], "window": W(bc["fenster"]), "heights": bc["hoehen"], "intervals": bc["abstaende"], "median_s": bc["median_s"],
         "mean_s": bc["mittel_s"], "diff1_pct": bc["diff1_prozent"],
         "listener_window": W([bc["zuhoerer"]["von"], bc["zuhoerer"]["bis"]]), "listener_heights": bc["zuhoerer"]["hoehen"],
         "wait": {str(k): {"median_s": bc[f"warten_{k}"]["median_s"], "p90_s": bc[f"warten_{k}"]["p90_s"], "p99_s": bc[f"warten_{k}"]["p99_s"],
                           "header_median_s": bc[f"warten_{k}"]["kopfzeit_median_s"]} for k in (1,3,6,12,120)},
         "computed_60s": {str(k): (bc["computed_60s"].get(str(k)) or bc["computed_60s"][k])["0.5"] for k in (1,3,6,12,120)},
         "gaps": bc["luecken"],
         "gap_note": ("The listener stopped after its run ended, because the start of the next run failed at the code host, "
                      "and we started it again by hand. The waits above therefore end on 25 November, the header counts do not.") if bc["luecken"] else ""},
 "bch_mainnet": {"window": W(bm["zeitraum"]), "intervals": bm["abstaende"],
                 "rows": {k: {"counted": {p: bm["k"][k]["counted_s"][p] for p in ("0.5","0.9","0.99")},
                              "computed": {p: bm["k"][k]["computed_s"][p] for p in ("0.5","0.9","0.99")}} for k in ("1","3","6")}}}
json.dump(d, open(sys.argv[2], "w"), indent=1, ensure_ascii=False); open(sys.argv[2], "a").write("\n")
