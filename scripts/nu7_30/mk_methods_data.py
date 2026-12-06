"""Baut data/zcash-mainnet-nu7-30d/ im methods-Checkout aus zahlen.json und den Koepfen.
Aufruf: python3 mk_methods_data.py METHODS_DIR ZAHLEN.json HEADS.csv.gz"""
import csv, gzip, hashlib, io, json, os, subprocess, sys
M, ZJ, HEADS = sys.argv[1:4]
z = json.load(open(ZJ))
D = os.path.join(M, "data", "zcash-mainnet-nu7-30d"); os.makedirs(os.path.join(D, "expected"), exist_ok=True); os.makedirs(os.path.join(D, "listener"), exist_ok=True)
fv, fn = z["fenster"]["vor"], z["fenster"]["nach"]
lo, hi = fv[0] - 1, fn[1]
# Koepfe der beiden Fenster plus der Block davor, gzip ohne Zeitstempel
with gzip.open(HEADS, "rt") as f:
    r = csv.DictReader(f); cols = r.fieldnames
    rows = [x for x in r if lo <= int(x["hoehe"]) <= hi]
buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n"); w.writeheader(); w.writerows(rows)
raw = buf.getvalue().encode(); out = io.BytesIO()
with gzip.GzipFile(fileobj=out, mode="wb", mtime=0, filename="") as g: g.write(raw)
open(os.path.join(D, "heads.csv.gz"), "wb").write(out.getvalue())
cfg = dict(z["config"]); json.dump(cfg, open(os.path.join(D, "config.json"), "w"), indent=1); open(os.path.join(D, "config.json"), "a").write("\n")
# report_v1 laufen lassen und erwartete sha256 ablegen
tmp = os.path.join(os.path.dirname(os.path.abspath(ZJ)), "md-out"); os.makedirs(tmp, exist_ok=True)
subprocess.run(["python3", os.path.join(M, "upgrade_report/report_v1.py"), "--config", os.path.join(D, "config.json"),
                "--heads", os.path.join(D, "heads.csv.gz"), "--out", tmp], check=True, capture_output=True)
stem = "report-v1-zcash-mainnet-nu7"
open(os.path.join(D, "expected", stem + ".sha256"), "w").write(open(os.path.join(tmp, stem + ".sha256")).read())
# Zusammenfassungen der Zuhoerer, nur Zaehlungen, keine Verbindungsliste
keep = ("window_utc", "covered_min", "chain_blocks_in_window", "announced_seen", "stale_count", "stale_without_header", "phases", "branches", "max_depth", "depths")
for s, name in (("nu7", "series-first"), ("dauer", "series-continuous")):
    S = z["zuhoerer"][s]; wv = S["w"]
    o = {k: wv[k] for k in keep if k in wv}
    o["runs"] = S["laeufe"]; o["gaps_inside_series"] = S["luecken"]
    json.dump(o, open(os.path.join(D, "listener", name + ".json"), "w"), indent=1); open(os.path.join(D, "listener", name + ".json"), "a").write("\n")
json.dump({"gap_between_series_utc": z["luecke_zwischen_serien"][:2], "seconds": z["luecke_zwischen_serien"][2],
           "gap_end_of_window_utc": (z.get("luecke_am_ende") or [None, None])[:2], "gap_end_seconds": (z.get("luecke_am_ende") or [None, None, None])[2]},
          open(os.path.join(D, "listener", "gap.json"), "w"), indent=1)
json.dump(z["m5_probe"], open(os.path.join(D, "listener", "probe-plus-30d.json"), "w"), indent=1)
json.dump(z["warten"], open(os.path.join(D, "waits.json"), "w"), indent=1)
wait_satz = ("The waits come from `python3 tools/conf_wait.py --heads data/zcash-mainnet-nu7-30d/heads.csv.gz --target 25 --k 1 3 6 130 "
             "--from-height %d --to-height %d`, and before activation from the same command with `--target 75 --from-height %d --to-height %d`."
             % (fn[0], fn[1], fv[0], fv[1]))
probe_text = ("no probe: no listener ran in the hour around activation plus 30 days (PH-M-003)" if z["m5_probe"].get("keine_probe")
              else "protocol versions at the handshakes in the hour around activation plus 30 days (PH-M-003)")
readme = f"""# Zcash mainnet, NU7 after 30 days (PH-UR-2026-002)

Inputs of the follow-up report PH-UR-2026-002 to PH-UR-2026-001. It uses the definitions of specification v1.0 over 30 times 24 hours on each side of the header time of the activation block 3,543,405 (6 November 2026, 02:34:02 UTC). The windows are set in `config.json` with `window_h`.

| File | Content |
|---|---|
| `config.json` | the config of PH-UR-2026-001 with `window_h` 720 and 720 |
| `heads.csv.gz` | our heads (sha256 of the unpacked CSV {hashlib.sha256(raw).hexdigest()}), blocks {lo:,} to {hi:,}, fetched {z['koepfe']['abruf_utc']} with `headers/ph_headers.py` (PH-M-001) |
| `expected/{stem}.sha256` | sha256 of the report CSV and the uncertainty CSV that `report_v1.py` writes from these inputs |
| `waits.json` | waits for 1, 3, 6 and 130 confirmations before and after, counted and computed, from `tools/conf_wait.py` |
| `listener/series-first.json`, `listener/series-continuous.json` | counts of our two listener series (PH-M-005), from `listener/evaluate_zcash.py` |
| `listener/gap.json` | the times without listener data, between the two series and at the end of the window |
| `listener/probe-plus-30d.json` | {probe_text} |

Reproduce the report values in a checkout of this repository

```
python3 upgrade_report/report_v1.py --config data/zcash-mainnet-nu7-30d/config.json --heads data/zcash-mainnet-nu7-30d/heads.csv.gz --out out
cd out && sha256sum -c ../data/zcash-mainnet-nu7-30d/expected/{stem}.sha256
```

{wait_satz} The listener files are summaries; the raw runs are not part of this folder. Header times are set by miners, orphaned blocks are a lower bound from one listener, and the probe counts connections, not distinct nodes.
"""
open(os.path.join(D, "README.md"), "w").write(readme)
# SHA256SUMS ueber alle Dateien (heads auch entpackt, wie in headers/fixtures)
lines = []
for root, _, files in sorted(os.walk(D)):
    for f in sorted(files):
        if f == "SHA256SUMS": continue
        p = os.path.join(root, f); rel = os.path.relpath(p, D)
        lines.append("%s  %s" % (hashlib.sha256(open(p, "rb").read()).hexdigest(), rel))
open(os.path.join(D, "SHA256SUMS"), "w").write("\n".join(lines) + "\n")
print(D, len(rows), "koepfe")
