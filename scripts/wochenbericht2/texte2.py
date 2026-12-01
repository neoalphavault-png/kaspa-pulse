"""Forum- und X-Texte fuer Wochenbericht 2 aus zahlen.json, mit Regelpruefung."""
import json, re, sys
z = json.load(open(sys.argv[1])); zc, bc, bm = z["zcash"], z["bch"], z["bch_mainnet"]
def d(s):
    s = int(round(s)); h, r = divmod(s, 3600); m, x = divmod(r, 60)
    return " ".join((["%d h" % h] if h else []) + (["%d min" % m] if h or m else []) + ["%d s" % x])
n = lambda x: "{:,}".format(x)
zu = zc["zuhoerer"]
zt = ("Our second weekly count, 21 Nov 06:34 utc to 27 Nov 05:31 utc from our own headers. "
      "The median block interval was %s, and %s %% of intervals ran longer than 75 s. "
      "Six confirmations usually took %s, 9 of 10 times within %s and 99 of 100 times within %s. Our listener counted %s orphaned blocks next to %s chain blocks, "
      "one vantage point, so read it as a lower bound. Of the Zebra connections our listener made, %s %% reported 7.1.0 or newer, "
      "connections and not distinct nodes. @dismad does the 99 of 100 line help you more than the 9 of 10 one?"
      ) % (d(zc["median_s"]), zc["ueber75_prozent"], d(zc["warten_6"]["median_s"]), d(zc["warten_6"]["p90_s"]), d(zc["warten_6"]["p99_s"]),
           zu["abgehaengt"], n(zu["kettenbloecke"]), zc["zebra"]["anteil_prozent"])
bm6 = bm["k"]["6"]
def bch(k):
    w = bc[f"warten_{k}"]
    return ("Week two on chipnet with one minute blocks. By our own headers from 21 Nov 06:31 utc to 27 Nov 05:31 utc, "
            "%s %% of the blocks carry difficulty 1, a testnet rule absent on mainnet, and they are part of every wait. "
            "By first sighting at our listener, 21 Nov 04:25 utc to 25 Nov 15:51 utc, %s blocks usually took %s and 9 of 10 times came within %s. "
            "Our listener has a gap from 25 Nov 15:53 utc to 27 Nov 05:36 utc. "
            "On mainnet, counted since 15 May, six blocks usually took %s against %s computed for 600 s."
            ) % (bc["diff1_prozent"], {12: "twelve", 120: "120"}[k], d(w["median_s"]), d(w["p90_s"]),
                 d(bm6["counted_s"]["0.5"]), d(bm6["computed_s"]["0.5"]))
xt = ("Bitcoin Cash mainnet, counted from our own headers, 27,314 block intervals from 15 May to 22 Nov. "
      "Six confirmations usually took %s, and the 600 s rule gives %s. "
      "The slow end runs longer than computed, 9 of 10 waits came within %s against %s. "
      "Exchanges and payment processors, which wait do you plan for?"
      ) % (d(bm6["counted_s"]["0.5"]), d(bm6["computed_s"]["0.5"]), d(bm6["counted_s"]["0.9"]), d(bm6["computed_s"]["0.9"]))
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
for name, t in (("zcash_59124", zt), ("bch_2173_12", bch(12)), ("bch_2173_120", bch(120)), ("x", xt)):
    pruefen(name, t)
