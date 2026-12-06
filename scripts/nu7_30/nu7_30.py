"""Zahlen fuer PH-UR-2026-002 (Follow-up NU7 nach 30 Tagen). Liest nur Datenbranches und methods.
Aufruf: python3 nu7_30.py METHODS_DIR AUS.json"""
import csv, gzip, io, json, os, re, subprocess, sys, tempfile, datetime as D
M, AUS = sys.argv[1], sys.argv[2]
R = "/home/user/kaspa-pulse"; Z = "origin/messung/zcash-mainnet"
def git(*a, repo=R): return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout
def show(p): return git("show", f"{Z}:{p}")
def commit(p): return git("log", "-1", "--format=%h %cI", Z, "--", p).decode().strip()
ts = lambda s: D.datetime.fromisoformat(s.replace("Z", "+00:00").replace(" ", "T")).timestamp() if "+" not in s else D.datetime.fromisoformat(s).timestamp()
iso = lambda t: D.datetime.fromtimestamp(t, D.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
ACT = 3543405; MIN_PROT = 170190; TAGE = 30
tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(__file__)))
out = {"methods_commit": git("rev-parse", "--short", "HEAD", repo=M).decode().strip()}
# --- Koepfe und report_v1 mit 30-Tage-Fenster
heads = os.path.join(tmp, "heads.csv.gz"); open(heads, "wb").write(show("data/zcash-mainnet/koepfe.csv.gz"))
km = json.loads(show("data/zcash-mainnet/koepfe-meta.json"))
out["koepfe"] = {"datei": "data/zcash-mainnet/koepfe.csv.gz", "commit": commit("data/zcash-mainnet/koepfe.csv.gz"), "abruf_utc": km["abruf_utc"], "spitze": km["spitze_hoehe"]}
cfg = json.load(open(os.path.join(M, "upgrade_report/configs/zcash-mainnet-nu7.json")))
cfg["window_h"] = {"before": 24 * TAGE, "after": 24 * TAGE}
cp = os.path.join(tmp, "config-30d.json"); json.dump(cfg, open(cp, "w"), indent=1)
od = os.path.join(tmp, "report"); os.makedirs(od)
subprocess.run(["python3", os.path.join(M, "upgrade_report/report_v1.py"), "--config", cp, "--heads", heads, "--out", od], check=True, capture_output=True)
out["report_v1"] = [r for r in csv.DictReader(open(os.path.join(od, "report-v1-zcash-mainnet-nu7.csv"))) if not r["key"].startswith("block")]
out["config"] = cfg
# --- Wartezeiten mit conf_wait (dieselben Hoehen wie report_v1)
sys.path.insert(0, os.path.join(M, "upgrade_report")); sys.path.insert(0, os.path.join(M, "tools"))
import report_v1 as RV, conf_wait as CW
chain = RV.read_heads(heads) if hasattr(RV, "read_heads") else None
t = CW.read_heads(heads)
t_act = t[ACT]
ch = {h: (None, x) for h, x in t.items()}
vor, nach = RV.windows(ch, ACT, t_act, 24 * TAGE, 24 * TAGE)
out["fenster"] = {"vor": [vor[0], vor[-1], iso(t[vor[0]]), iso(t[vor[-1]])], "nach": [nach[0], nach[-1], iso(t[nach[0]]), iso(t[nach[-1]])],
                  "ende_soll_utc": iso(t_act + TAGE * 86400), "anfang_soll_utc": iso(t_act - TAGE * 86400), "vollstaendig": t[nach[-1]] >= t_act + TAGE * 86400 - 600}
def warte(hs, T):
    # ein Fenster zaehlt nur, wenn h-1 und h+k-1 im selben Fenster liegen (fuer "nach" darf h-1 der letzte Block vorher sein, wie bei M1)
    s = CW.summary(t, [1, 3, 6, 130], T, hs[0], hs[-1])
    return s
out["warten"] = {"vor": warte(vor, 75), "nach": warte(nach, 25)}
# --- Zuhoerer: Serien nu7 und dauer mit evaluate_zcash
def serie(name, bis_t=None):
    d = f"data/zcash-mainnet/lauscher-{name}/"
    files = git("ls-tree", "--name-only", Z, d).decode().split()
    metas = sorted(p for p in files if re.search(r"/s\d+-meta\.json$", p))
    nutz = []
    for m in metas:
        mj = json.loads(show(m))
        if bis_t is None or ts(mj["ende_utc"]) <= bis_t:
            nutz.append((m, mj))
    a = {"events": [], "heads_seen": [], "meta": []}
    for m, _ in nutz:
        s = m[:-len("-meta.json")]
        for k, suf in (("events", "-ereignisse.jsonl.gz"), ("heads_seen", "-koepfe.jsonl.gz")):
            loc = os.path.join(tmp, name + "-" + os.path.basename(s) + suf); open(loc, "wb").write(show(s + suf)); a[k].append(loc)
        loc = os.path.join(tmp, name + "-" + os.path.basename(m)); open(loc, "wb").write(show(m)); a["meta"].append(loc)
    o = os.path.join(tmp, f"zuh-{name}.json")
    subprocess.run(["python3", os.path.join(M, "listener/evaluate_zcash.py"), "--events", *a["events"], "--heads-seen", *a["heads_seen"],
                    "--meta", *a["meta"], "--heads", heads, "--activation", str(ACT), "--out", o], check=True, capture_output=True)
    w = json.load(open(o))
    L = sorted((ts(mj["start_utc"]), ts(mj["ende_utc"])) for _, mj in nutz)
    return {"datei": d, "commit": git("log", "-1", "--format=%h %cI", Z, "--", d).decode().strip(), "laeufe": len(nutz),
            "erster": os.path.basename(nutz[0][0])[:3], "letzter": os.path.basename(nutz[-1][0])[:3],
            "fenster": [iso(L[0][0]), iso(L[-1][1])], "luecken": [(iso(x[1]), iso(y[0]), round(y[0] - x[1])) for x, y in zip(L, L[1:]) if y[0] > x[1] + 1],
            "auswertung": w, "metas": [mj for _, mj in nutz]}
abruf = ts(km["abruf_utc"])
s_nu7 = serie("nu7"); s_dauer = serie("dauer", abruf)
def kurz(s):
    w = s["auswertung"]; k = list(w.keys())
    return {x: s[x] for x in ("datei", "commit", "laeufe", "erster", "letzter", "fenster", "luecken")} | {"keys": k}
out["zuhoerer"] = {"nu7": kurz(s_nu7) | {"w": {k: v for k, v in s_nu7["auswertung"].items() if not isinstance(v, list) or len(v) < 50}},
                   "dauer": kurz(s_dauer) | {"w": {k: v for k, v in s_dauer["auswertung"].items() if not isinstance(v, list) or len(v) < 50}}}
ende_fenster = t_act + TAGE * 86400
out["luecke_am_ende"] = ([s_dauer["fenster"][1], iso(min(ende_fenster, abruf)), round(min(ende_fenster, abruf) - ts(s_dauer["fenster"][1]))]
                         if ts(s_dauer["fenster"][1]) < min(ende_fenster, abruf) - 600 else None)
out["luecke_zwischen_serien"] = [s_nu7["fenster"][1], s_dauer["fenster"][0], round(ts(s_dauer["fenster"][0]) - ts(s_nu7["fenster"][1]))]
# --- M5, vierte Probe (Ben 2.12.2026): nur Handschlaege in der Stunde um t_act + 30 d, also +-30 min,
# ueber alle Laeufe der Serie dauer. Solange die Stunde nicht vorbei ist (Entwurf), der letzte Lauf.
ziel = t_act + TAGE * 86400
von_s, bis_s = ziel - 1800, ziel + 1800
hs = [p for mj in s_dauer["metas"] for p in mj["peers"] if p.get("verbunden_utc") and von_s <= ts(p["verbunden_utc"]) <= bis_s]
fertig = any(ts(mj["ende_utc"]) >= bis_s for mj in s_dauer["metas"])
abruf_t = ts(km["abruf_utc"])
if not hs and abruf_t > bis_s:
    # die Stunde ist vorbei und kein Handschlag liegt darin: keine Probe (der Zuhoerer lief nicht)
    out["m5_probe"] = {"ist_30_tage": True, "keine_probe": True, "fenster": [iso(von_s), iso(bis_s)], "peers": 0, "unter_min": 0,
                       "ohne_version": 0, "versionen": [], "lauf_start": iso(von_s), "lauf_ende": iso(bis_s)}
elif fertig and hs:
    v = [p.get("version") for p in hs]
    out["m5_probe"] = {"ist_30_tage": True, "fenster": [iso(von_s), iso(bis_s)], "peers": len(v),
                       "unter_min": sum(1 for x in v if x is not None and x < MIN_PROT), "ohne_version": sum(1 for x in v if x is None),
                       "versionen": sorted(set(x for x in v if x is not None)), "lauf_start": iso(von_s), "lauf_ende": iso(bis_s)}
else:
    mj = s_dauer["metas"][-1]
    v = [p.get("version") for p in mj["peers"]]
    out["m5_probe"] = {"ist_30_tage": False, "fenster": [mj["start_utc"], mj["ende_utc"]], "peers": len(v),
                       "unter_min": sum(1 for x in v if x is not None and x < MIN_PROT), "ohne_version": sum(1 for x in v if x is None),
                       "versionen": sorted(set(x for x in v if x is not None)), "lauf_start": mj["start_utc"], "lauf_ende": mj["ende_utc"]}
json.dump(out, open(AUS, "w"), indent=1, ensure_ascii=False, default=str)
print("ok")
