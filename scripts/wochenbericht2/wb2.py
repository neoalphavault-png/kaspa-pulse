"""Zahlen fuer Wochenbericht 2. Liest nur Dateien aus den Datenbranches. Fenster ab den Stichzeiten von Wochenbericht 1."""
import csv, gzip, io, json, math, os, re, statistics as st, subprocess, sys, tempfile, datetime as dt
R = "/home/user/kaspa-pulse"
def git(*a): return subprocess.run(["git", "-C", R, *a], capture_output=True, check=True).stdout
def show(ref, p): return git("show", f"{ref}:{p}")
def commit(ref, p): return git("log", "-1", "--format=%h %cI", ref, "--", p).decode().strip()
def ts(s): s=s.replace(" ","T"); b=dt.datetime.strptime(s[:19],"%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc).timestamp(); return b+(float("0."+s[20:23]) if len(s)>20 and s[19]=="." else 0)
def iso(t): return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
def q(v,p): s=sorted(v); k=(len(s)-1)*p; f=math.floor(k); c=min(f+1,len(s)-1); return s[f]+(s[c]-s[f])*(k-f)
def erlang_q(p, k, m):
    def cdf(x):
        l=x/m; term=math.exp(-l); tot=term
        for i in range(1,k): term*=l/i; tot+=term
        return 1-tot
    lo, hi = 0.0, m*k*20
    for _ in range(200):
        mid=(lo+hi)/2
        lo, hi = (mid, hi) if cdf(mid) < p else (lo, mid)
    return round((lo+hi)/2, 1)
out = {}
Z = "origin/messung/zcash-mainnet"; B = "origin/messung/bch-chipnet-xo"; P = "origin/messung/bch-mainnet-probe"
WB1_Z_KOPF = "2026-11-21T06:34:04"; WB1_Z_ZUH_ENDE = "2026-11-21T04:27:43"
WB1_B_KOPF = "2026-11-21 06:31:50"; WB1_B_ZUH = "2026-11-21 04:25:41"
# ---------- Zcash Koepfe
km = json.loads(show(Z, "data/zcash-mainnet/koepfe-meta.json"))
koepfe = {int(r["hoehe"]): int(r["zeit"]) for r in csv.DictReader(io.StringIO(gzip.decompress(show(Z,"data/zcash-mainnet/koepfe.csv.gz")).decode()))}
von = ts(WB1_Z_KOPF); bis = ts(km["abruf_utc"])
hs = [h for h in sorted(koepfe) if von <= koepfe[h] < bis and h-1 in koepfe]
iv = [koepfe[h]-koepfe[h-1] for h in hs]
def fenster(k): return [koepfe[h+k-1]-koepfe[h-1] for h in hs if h+k-1 in koepfe and koepfe[h+k-1] < bis]
z = {"koepfe": {"datei": "data/zcash-mainnet/koepfe.csv.gz", "commit": commit(Z,"data/zcash-mainnet/koepfe.csv.gz"), "abruf_utc": km["abruf_utc"], "spitze": km["spitze_hoehe"]},
     "fenster": [iso(von), iso(bis)], "hoehen": [hs[0], hs[-1]], "abstaende": len(iv), "median_s": st.median(iv),
     "mittel_s": round(sum(iv)/len(iv),2), "ueber75_prozent": round(100*sum(1 for v in iv if v>75)/len(iv),2), "negativ": sum(1 for v in iv if v<0)}
for k in (1,3,6):
    f = fenster(k); z[f"warten_{k}"] = {"n": len(f), "median_s": q(f,.5), "p90_s": q(f,.9), "p99_s": q(f,.99)}
z["computed_25s"] = {k: {p: erlang_q(p, k, 25) for p in (0.5, 0.9, 0.99)} for k in (1,3,6)}
# ---------- Zcash Zuhoerer, nur Laeufe ab dem Ende von Wochenbericht 1
D = "data/zcash-mainnet/lauscher-dauer/"
files = git("ls-tree","--name-only",Z,D).decode().split()
metas = sorted(p for p in files if re.search(r"/s\d+-meta\.json$", p))
WB1_LAEUFE = 37  # Wochenbericht 1 hat die Laeufe s01 bis s37 ausgewertet
woche = [p for p in metas if int(re.search(r"/s(\d+)-meta", p).group(1)) > WB1_LAEUFE]
alle = sorted((ts(json.loads(show(Z,p))["start_utc"]), ts(json.loads(show(Z,p))["ende_utc"]), p) for p in metas)
tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(__file__)))
args = {"ereignisse": [], "koepfe": [], "meta": []}
for m in woche:
    s = m[:-len("-meta.json")]
    for art, suf in (("ereignisse","-ereignisse.jsonl.gz"),("koepfe","-koepfe.jsonl.gz")):
        loc = os.path.join(tmp, os.path.basename(s)+suf.replace(".gz",""))
        open(loc,"wb").write(gzip.decompress(show(Z, s+suf))); args[art].append(loc)
    loc = os.path.join(tmp, os.path.basename(m)); open(loc,"wb").write(show(Z,m)); args["meta"].append(loc)
kette = os.path.join(tmp,"kette.csv.gz"); open(kette,"wb").write(show(Z,"data/zcash-mainnet/koepfe.csv.gz"))
aus = os.path.join(tmp,"woche.json")
subprocess.run(["python3", R+"/scripts/zcash/lauscher_auswertung.py", "--ereignisse", *args["ereignisse"], "--koepfe", *args["koepfe"], "--meta", *args["meta"], "--kette", kette, "--aus", aus, "--nu7", "3543405"], check=True, capture_output=True)
w = json.load(open(aus))
mw = [json.loads(show(Z,p)) for p in woche]
z["zuhoerer"] = {"datei": D+"s*-ereignisse.jsonl.gz, s*-koepfe.jsonl.gz, s*-meta.json, ausgewertet mit scripts/zcash/lauscher_auswertung.py", "commit": git("log","-1","--format=%h %cI",Z,"--",D).decode().strip(),
     "laeufe": [os.path.basename(woche[0])[:3], os.path.basename(woche[-1])[:3], len(woche)],
     "fenster": [mw[0]["start_utc"], mw[-1]["ende_utc"]], "kettenbloecke": w["kettenbloecke_im_fenster"], "angekuendigt": w["davon_angekuendigt_gesehen"],
     "abgehaengt": w["abgehaengt_anzahl"], "ohne_kopf": w["abgehaengt_ohne_kopf"], "groesste_tiefe": w["groesste_tiefe"], "abgedeckt_min": w["abgedeckt_min"]}
wl = sorted((ts(m["start_utc"]), ts(m["ende_utc"])) for m in mw)
z["laeufe"] = len(wl); z["luecken"] = [(iso(a[1]), iso(b[0]), round(b[0]-a[1])) for a, b in zip(wl, wl[1:]) if b[0] > a[1] + 1]
# Anschluss an Wochenbericht 1
s37 = [a for a in alle if a[2].endswith("/s%02d-meta.json" % WB1_LAEUFE)][0]
z["anschluss_s"] = round(wl[0][0] - s37[1])  # negativ = Ueberlappung mit s37
# Zebra-Versionen je Lauf
def ver(s):
    m_ = re.match(r"/Zebra:(\d+)\.(\d+)\.(\d+)(-[^/]*)?/", s)
    return None if not m_ else ((int(m_.group(1)),int(m_.group(2)),int(m_.group(3))), m_.group(4) or "")
zl = []
for m in mw:
    v = [ver(p["software"]) for p in m["peers"] if "Zebra" in p["software"]]
    v = [x for x in v if x]
    neu = sum(1 for (t, suf) in v if t >= (7,1,0) and not re.match(r"-(alpha|beta|rc)", suf))
    zl.append((m["start_utc"], len(v), neu))
tot = sum(a for _,a,_ in zl); nn = sum(c for *_,c in zl)
z["zebra"] = {"laeufe": len(zl), "verbindungen": tot, "ab_7_1_0": nn, "anteil_prozent": round(100*nn/tot,1),
              "erster_lauf": [zl[0][0], zl[0][1], zl[0][2]], "letzter_lauf": [zl[-1][0], zl[-1][1], zl[-1][2]],
              "je_lauf_min_max_prozent": [round(min(100*c/a for _,a,c in zl if a),1), round(max(100*c/a for _,a,c in zl if a),1)]}
out["zcash"] = z
# ---------- BCH chipnet
A = 332451
cm = json.loads(show(B, "data/bch-chipnet/koepfe-meta.json"))
ck = {int(r["hoehe"]): (int(r["zeit"]), r["nbits"]) for r in csv.DictReader(io.StringIO(gzip.decompress(show(B,"data/bch-chipnet/koepfe.csv.gz")).decode()))}
top = max(ck)
bv = ts(WB1_B_KOPF)
wh = [h for h in range(A, top+1) if ck[h][0] > bv]   # Bloecke der Woche nach Kopfzeit
civ = [ck[h][0]-ck[h-1][0] for h in wh]
b = {"koepfe": {"datei": "data/bch-chipnet/koepfe.csv.gz", "commit": commit(B,"data/bch-chipnet/koepfe.csv.gz"), "abruf_utc": cm["abruf_utc"], "spitze": top},
     "aktivierung": A, "fenster": [iso(ck[wh[0]-1][0]), iso(ck[top][0])], "hoehen": [wh[0], top], "abstaende": len(civ), "median_s": st.median(civ), "mittel_s": round(sum(civ)/len(civ),2),
     "diff1": sum(1 for h in wh if ck[h][1]=="1d00ffff")}
b["diff1_prozent"] = round(100*b["diff1"]/len(wh),1)
rows = list(csv.DictReader(io.StringIO(show(B,"data/bch-chipnet/lauscher/bloecke.csv").decode())))
seen_all = {int(r["height"]): ts(r["first_seen_utc"]) for r in rows if r["first_seen_utc"]}
seen = {h:t for h,t in seen_all.items() if t > ts(WB1_B_ZUH)}
sh = sorted(seen)
b["zuhoerer"] = {"datei": "data/bch-chipnet/lauscher/bloecke.csv", "commit": commit(B,"data/bch-chipnet/lauscher/bloecke.csv"), "hoehen": [sh[0], sh[-1]],
                 "von": iso(seen[sh[0]]), "bis": iso(seen[sh[-1]]), "bloecke": len(sh), "ohne_sichtung": sum(1 for h in range(sh[0], sh[-1]+1) if h not in seen_all)}
for k in (1,3,6,12,120):
    f = [seen_all[h+k-1]-seen_all[h-1] for h in sh if all(x in seen_all for x in range(h-1, h+k)) and seen_all[h-1] > ts(WB1_B_ZUH)]
    g = [ck[h+k-1][0]-ck[h-1][0] for h in wh if h+k-1 in ck]
    b[f"warten_{k}"] = {"n": len(f), "median_s": round(q(f,.5),1), "p90_s": round(q(f,.9),1), "p99_s": round(q(f,.99),1),
                        "kopfzeit_n": len(g), "kopfzeit_median_s": q(g,.5), "kopfzeit_p90_s": q(g,.9), "kopfzeit_p99_s": q(g,.99)}
b["computed_60s"] = {k: {p: erlang_q(p, k, 60) for p in (0.5,0.9,0.99)} for k in (1,3,6,12,120)}
bm = sorted(p for p in git("ls-tree","-r","--name-only",B,"data/bch-chipnet/lauscher/").decode().split() if p.endswith("/meta.json"))
bl = sorted((ts(json.loads(show(B,p))["start_utc"]), ts(json.loads(show(B,p))["ende_utc"])) for p in bm)
bl = [x for x in bl if x[1] > ts(WB1_B_ZUH)]
b["laeufe"] = len(bl); b["luecken"] = [(iso(a[1]), iso(c[0]), round(c[0]-a[1])) for a, c in zip(bl, bl[1:]) if c[0] > a[1] + 1]
# Kette brach am 25.11. ab (Neustart des Folgelaufs scheiterte an HTTP 503/504 der GitHub-API), Neustart von Hand 27.11.
NEUSTART = "2026-11-27 05:36:39"
if bl and bl[-1][1] < ts(cm["abruf_utc"]) - 600:
    b["luecken"].append((iso(bl[-1][1]), NEUSTART, round(ts(NEUSTART) - bl[-1][1])))
out["bch"] = b
# ---------- BCH mainnet, gezaehlt (Testlauf 22.11.) neben gerechnet
wz = json.loads(show(P, "data/bch-mainnet/wartezeit.json"))
out["bch_mainnet"] = {"datei": "data/bch-mainnet/wartezeit.json", "commit": commit(P, "data/bch-mainnet/wartezeit.json"),
                      "zeitraum": ["2026-05-15 12:55:32", "2026-11-22 09:49:02"], "abstaende": wz["intervals"], "k": wz["k"]}
json.dump(out, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
