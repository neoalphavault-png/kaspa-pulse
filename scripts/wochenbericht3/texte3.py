"""Forum- und X-Texte fuer Wochenbericht 3 aus zahlen.json, mit Regelpruefung."""
import json, re, sys
z = json.load(open(sys.argv[1])); zc, bc = z["zcash"], z["bch"]
def d(s):
    s = int(round(s)); h, r = divmod(s, 3600); m, x = divmod(r, 60)
    return " ".join((["%d h" % h] if h else []) + (["%d min" % m] if h or m else []) + ["%d s" % x])
n = lambda x: "{:,}".format(x)
zu = zc["zuhoerer"]
basis = ("Our third weekly count, 27 Nov 05:31 utc to 5 Dec 05:33 utc from our own headers. "
         "Of the intervals, %s %% ran longer than 75 s. Six confirmations came within %s in 9 of 10 cases and within %s in 99 of 100. "
         "Our listener counted %s orphaned blocks next to %s chain blocks, one vantage point, so read it as a lower bound. "
         "Of the Zebra connections our listener made, %s %% reported 7.1.0 or newer, connections and not distinct nodes."
         ) % (zc["ueber75_prozent"], d(zc["warten_6"]["p90_s"]), d(zc["warten_6"]["p99_s"]), zu["abgehaengt"], n(zu["kettenbloecke"]), zc["zebra"]["anteil_prozent"])
zt = basis + " @dismad was the weekly line useful for you?"
zt_letzt = basis + " This is our last weekly count for Zcash, and our 30 day follow-up on NU7 comes on Monday."
def bch(k):
    w = bc[f"warten_{k}"]
    return ("Week three on chipnet with one minute blocks, by our own headers from 27 Nov 05:31 utc to 5 Dec 05:31 utc. "
            "Of these blocks, %s %% carry difficulty 1, a testnet rule absent on mainnet, and they are part of every wait. "
            "By first sighting at our listener, 27 Nov 05:37 utc to 5 Dec 01:46 utc, %s blocks usually took %s, "
            "9 of 10 times within %s and 99 of 100 times within %s. Our listener had no gap this week."
            ) % (bc["diff1_prozent"], {12: "twelve", 120: "120"}[k], d(w["median_s"]), d(w["p90_s"]), d(w["p99_s"]))
w120 = bc["warten_120"]
xt = ("Bitcoin Cash chipnet with one minute blocks, counted at our listener from 27 Nov to 5 Dec. "
      "A run of 120 blocks usually took %s, and an ideal 60 s chain gives %s, computed. Of the chipnet blocks, %s %% carry difficulty 1, a testnet rule, "
      "and they are part of every wait. Which window length do you plan around?") % (d(w120["median_s"]), d(bc["computed_60s"].get("120", bc["computed_60s"].get(120))["0.5"]), bc["diff1_prozent"])
def pruefen(name, t):
    f = []
    w = len(t.split())
    if not 60 <= w <= 120: f.append("%d woerter" % w)
    ohne_zeit = re.sub(r"\b\d{1,2}:\d{2}\b", "", t)
    if ":" in ohne_zeit: f.append("doppelpunkt")
    if re.search(r"[–—]| - |->|→", t): f.append("strich oder pfeil")
    for s in re.split(r"(?<=[.?!])\s+", t):
        if s and s[0].isdigit(): f.append("satz beginnt mit ziffer: " + s[:30])
    if re.search(r"\b(now|live|estimate)\b", t, re.I): f.append("verbotenes wort")
    if "chipnet" in t.lower() and "difficulty 1" not in t: f.append("chipnet ohne difficulty 1")
    print("== %s, %d woerter, %d zeichen, %s\n%s\n" % (name, w, len(t), "ok" if not f else "FEHL " + "; ".join(f), t))
for name, t in (("zcash_59124", zt), ("zcash_59124_letzter", zt_letzt), ("bch_2173_12", bch(12)), ("bch_2173_120", bch(120)), ("x", xt)):
    pruefen(name, t)
