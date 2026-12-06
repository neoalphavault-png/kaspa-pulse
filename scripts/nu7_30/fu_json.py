"""data/followup/zcash-nu7-30-days.json und reports/zcash-nu7-30-days.csv aus zahlen.json (nu7_30.py)."""
import csv, io, json, sys
z = json.load(open(sys.argv[1])); site = sys.argv[2]; entwurf = len(sys.argv) > 3 and sys.argv[3] == "--entwurf"
K = z["koepfe"]; kc = K["commit"].split()[0]; kab = K["abruf_utc"]
MC = z["methods_commit"]
HEADS = "our heads, data/zcash-mainnet/koepfe.csv.gz"
rows = []
def row(metric, key, value, unit, kind, method, wf, wt, n, src, commit, cutoff, note=""):
    rows.append({"report_id": "PH-UR-2026-002", "metric": metric, "key": key, "value": value, "unit": unit, "kind": kind,
                 "method": method, "window_from_utc": wf, "window_to_utc": wt, "n": n, "source_file": src,
                 "source_commit": commit, "cutoff_utc": cutoff, "note": note})
# M1, M2, M6, M7 aus report_v1 (30-Tage-Fenster)
for r in z["report_v1"]:
    if r["metric"] in ("M1", "M2", "M6", "M7") and r["value"] != "missing":
        row(r["metric"], r["key"], r["value"], r["unit"], r["kind"], r["method"], r["window_from_utc"], r["window_to_utc"], r["n"],
            HEADS if r["kind"] != "source" else (r["source"] or "config"), kc if r["kind"] != "source" else "", kab,
            ("computed by upgrade_report/report_v1.py at methods %s with window_h 720 and 720" % MC))
fv, fn = z["fenster"]["vor"], z["fenster"]["nach"]
W = {"before": (fv[2], fv[3]), "after": (fn[2], fn[3])}
for teil, p in (("before", "vor"), ("after", "nach")):
    w = z["warten"][p]; T = 75 if p == "vor" else 25
    for k, v in w["k"].items():
        for q, name in (("0.5", "usual"), ("0.9", "9_of_10"), ("0.99", "99_of_100")):
            row("WAIT", "wait_%s_%s_%s" % (k, name, teil), v["counted_s"][q], "s", "counted", "PH-M-001", *W[teil], v["n"], HEADS, kc, kab,
                "time from block h-1 until k more blocks, header time")
            row("WAIT", "wait_%s_%s_%s_model" % (k, name, teil), v["computed_s"][q], "s", "computed", "PH-M-001", *W[teil], "", "Erlang, mean %d s" % T, "", "",
                "tools/conf_wait.py at methods %s" % MC)
row("WAIT", "confirmations_130_reason", "130", "confirmations", "source", "", "", "", "", "Bitpanda support page", "", "2026-11-23",
    "a number an exchange publishes for Zcash, read 23 Nov 2026")
# Zuhoerer
zu = z["zuhoerer"]
for s, name in (("nu7", "series_nu7"), ("dauer", "series_continuous")):
    S = zu[s]; w = S["w"]; c = S["commit"].split()[0]; src = "our listener, " + S["datei"]
    wf, wt = S["fenster"]
    note = "runs %s to %s, %d runs, evaluated with listener/evaluate_zcash.py at methods %s, chain fetched after the runs" % (S["erster"], S["letzter"], S["laeufe"], MC)
    for ph, teil in (("before", "before"), ("from", "after")):
        P = w["phases"][ph]
        if P["chain_blocks_in_window"]:
            row("STALE", "%s_chain_blocks_%s" % (name, teil), P["chain_blocks_in_window"], "blocks", "counted", "PH-M-005", wf, wt, "", src, c, kab, note)
            row("STALE", "%s_orphaned_%s" % (name, teil), P["stale"], "blocks", "counted", "PH-M-005", wf, wt, P["chain_blocks_in_window"] + P["stale"], src, c, kab, note + ", lower bound")
    row("STALE", "%s_orphaned_without_header" % name, w["stale_without_header"], "blocks", "counted", "PH-M-005", wf, wt, "", src, c, kab, note)
    row("M3", "%s_orphaned_branches" % name, w["branches"], "branches", "counted", "PH-M-005", wf, wt, "", src, c, kab, note)
    row("M3", "%s_max_depth" % name, w["max_depth"], "blocks", "counted", "PH-M-005", wf, wt, "", src, c, kab, note)
g = z["luecke_zwischen_serien"]
row("GAP", "listener_gap_between_series", g[2], "s", "counted", "PH-M-005", g[0], g[1], "", "our listener, data/zcash-mainnet/lauscher-*/", "", kab, "no listener ran")
ge = z.get("luecke_am_ende")
if ge:
    row("GAP", "listener_gap_end_of_window", ge[2], "s", "counted", "PH-M-005", ge[0], ge[1], "", "our listener, data/zcash-mainnet/lauscher-dauer/", "", kab,
        "no listener data from the end of run s99 to the end of the window; the next run was cancelled before it saved its data")
# M5 vierte Probe
m5 = z["m5_probe"]
if m5.get("keine_probe"):
    row("M5", "peers_below_min_protocol_listener_plus_30d", "missing", "%", "counted", "PH-M-003", m5["fenster"][0], m5["fenster"][1], 0,
        "our listener, data/zcash-mainnet/lauscher-dauer/", "", kab, "no listener ran in the hour around activation plus 30 days")
elif True:
  row("M5", "peers_below_min_protocol_listener_plus_30d" if m5["ist_30_tage"] else "peers_below_min_protocol_listener_latest_run",
    round(100.0 * m5["unter_min"] / m5["peers"], 1), "%", "counted", "PH-M-003", m5["lauf_start"], m5["lauf_ende"], m5["peers"],
    "our listener, data/zcash-mainnet/lauscher-dauer/", zu["dauer"]["commit"].split()[0], kab,
    "handshakes of our listener, minimum protocol 170190, versions %s" % m5["versionen"])
# zitiert aus PH-UR-2026-001
for key, val, unit, n, note in (("tip_switches_depth_1_after_72h", 19, "switches", 19, "watch, first 72 h"), ("tip_switches_depth_2_plus_after_72h", 0, "switches", 19, "watch, first 72 h"),
                                ("chain_split_duration_after_72h", 0, "s", "", "watch, first 72 h"),
                                ("peers_below_min_protocol_activation", 7.1, "%", 28, "probe"), ("peers_below_min_protocol_plus_24h", 33.3, "%", 6, "probe"),
                                ("peers_below_min_protocol_plus_72h", 25.0, "%", 8, "probe")):
    row("CITED", key, val, unit, "counted", "PH-M-002" if "switch" in key or "split" in key else "PH-M-003", "", "", n, "PH-UR-2026-001, reports/zcash-nu7.csv", "", "2026-11-09", note)
buf = io.StringIO(); wr = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator="\n"); wr.writeheader(); wr.writerows(rows)
open(site + "/reports/zcash-nu7-30-days.csv", "w").write(buf.getvalue())
# Daten fuer die Seite
rv = {r["key"]: r for r in z["report_v1"]}
d = {"id": "PH-UR-2026-002", "follow_up_of": "PH-UR-2026-001", "draft": entwurf, "published": "2026-12-07",
     "cutoff_utc": kab, "heads": {"commit": kc, "tip": K["spitze"]}, "methods_commit": MC,
     "window": {"before": {"from_utc": fv[2], "to_utc": fv[3], "heights": [fv[0], fv[1]]}, "after": {"from_utc": fn[2], "to_utc": fn[3], "heights": [fn[0], fn[1]]},
                "planned_end_utc": z["fenster"]["ende_soll_utc"], "planned_start_utc": z["fenster"]["anfang_soll_utc"], "complete": z["fenster"]["vollstaendig"]},
     "m1": {k: rv[k]["value"] for k in rv if rv[k]["metric"] in ("M1", "M2", "M6", "M7")},
     "n": {"before": rv["p50_before"]["n"], "after": rv["p50_after"]["n"]},
     "waits": {p: {k: {"counted": v["counted_s"], "computed": v["computed_s"], "n": v["n"]} for k, v in z["warten"][p]["k"].items()} for p in ("vor", "nach")},
     "listener": {s: {"window": zu[s]["fenster"], "runs": zu[s]["laeufe"], "commit": zu[s]["commit"].split()[0], "gaps": zu[s]["luecken"],
                      "before": zu[s]["w"]["phases"]["before"], "after": zu[s]["w"]["phases"]["from"], "without_header": zu[s]["w"]["stale_without_header"],
                      "branches": zu[s]["w"]["branches"], "max_depth": zu[s]["w"]["max_depth"]} for s in ("nu7", "dauer")},
     "listener_gap": g, "listener_gap_end": ge, "m5": m5, "csv_rows": len(rows)}
json.dump(d, open(site + "/data/followup/zcash-nu7-30-days.json", "w"), indent=1, ensure_ascii=False); open(site + "/data/followup/zcash-nu7-30-days.json", "a").write("\n")
print(len(rows), "zeilen")
