#!/usr/bin/env python3
"""
KAS-Kursgeschichte ab Handelsbeginn, EINMALIG (Ben, 17.12.2026)
---------------------------------------------------------------

Fuer den Instagram-Beitrag am 25.12.2026, Muse baut daraus ein Diagramm.
Kein Workflow, kein Cron, kein Schluessel.

Zwei Kandidaten mit oeffentlichen Tageskerzen werden geholt und geprueft,
wann sie beginnen und ob Tage fehlen:
  MEXC  spot klines, Paar KASUSDT, Intervall 1d
  Gate  spot candlesticks, Paar KAS_USDT, Intervall 1d
Gespeichert wird der Kandidat, der frueher beginnt, und nur, wenn er vom
ersten Tag bis gestern (UTC) lueckenlos ist. Sonst bricht das Skript ab
und schreibt nichts.

Die Adressen der beiden Schnittstellen stehen bewusst NICHT in dieser
Datei (keine Hostnamen im Repo). Sie kommen beim Aufruf als Argument:

  python3 scripts/kas_history_einmalig.py --mexc <klines-url> --gate <candlesticks-url>

Tagesschluss UTC: jede Kerze beginnt um 00:00 UTC, ihr Schluss ist der
Kurs um 24:00 UTC desselben Tages. Die laufende Kerze von heute zaehlt nicht.

Gegenprobe: ab dem 19.11.2024 gegen data/kas-candles.json (Kraken, KAS/USD,
ebenfalls Tagesschluss UTC), groesste Abweichung in Prozent.
"""

import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUS = os.path.join(ROOT, "data", "kas-history.json")
KRAKEN = os.path.join(ROOT, "data", "kas-candles.json")
SUCHE_AB = dt.date(2022, 1, 1)
UA = "kaspa-pulse-kas-history/1.0"
TAG = dt.timedelta(days=1)


def hole(url, params):
    u = url + "?" + urllib.parse.urlencode(params)
    for versuch in range(3):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            if versuch == 2:
                raise SystemExit("abruf fehlgeschlagen (%s)" % type(exc).__name__)
            time.sleep(2 * (versuch + 1))


def utc_tag(sekunden):
    return dt.datetime.fromtimestamp(int(sekunden), dt.timezone.utc).date()


def sek(tag):
    return int(dt.datetime(tag.year, tag.month, tag.day, tzinfo=dt.timezone.utc).timestamp())


def mexc(url, bis):
    """Kerzen [openTime ms, open, high, low, close, ...]. Ohne startTime und
    endTime liefert die Schnittstelle nur die letzten 500 Tage, deshalb in
    Fenstern von 500 Tagen ab SUCHE_AB."""
    reihe = {}
    a = SUCHE_AB
    while a <= bis:
        b = min(a + dt.timedelta(days=499), bis)
        for k in hole(url, {"symbol": "KASUSDT", "interval": "1d", "limit": 1000,
                            "startTime": sek(a) * 1000, "endTime": (sek(b + TAG) - 1) * 1000}):
            reihe[utc_tag(k[0] / 1000)] = float(k[4])
        a = b + TAG
    return reihe


def gate(url, bis):
    """Kerzen [t sekunden, volumen quote, close, high, low, open, ...]."""
    reihe = {}
    a = SUCHE_AB
    while a <= bis:
        b = min(a + dt.timedelta(days=499), bis)
        for k in hole(url, {"currency_pair": "KAS_USDT", "interval": "1d",
                            "from": sek(a), "to": sek(b)}):
            reihe[utc_tag(k[0])] = float(k[2])
        a = b + TAG
    return reihe


def luecken(reihe, bis):
    """Fehlende Tage vom ersten Tag der Reihe bis bis."""
    if not reihe:
        return None, []
    erster = min(reihe)
    fehlt, t = [], erster
    while t <= bis:
        if t not in reihe:
            fehlt.append(t.isoformat())
        t += TAG
    return erster, fehlt


def kraken_probe(reihe):
    k = json.load(open(KRAKEN, encoding="utf-8"))
    kr = {dt.date.fromisoformat(z[0]): float(z[1]) for z in k["kas_daily"]}
    tage = sorted(t for t in kr if t in reihe and t >= dt.date(2024, 11, 19))
    abw = [(abs(reihe[t] / kr[t] - 1) * 100, t) for t in tage]
    groesste, tag = max(abw)
    mittel = sum(a for a, _ in abw) / len(abw)
    ueber1 = sum(1 for a, _ in abw if a > 1.0)
    return {"days_compared": len(tage), "from": tage[0].isoformat(), "to": tage[-1].isoformat(),
            "largest_pct": round(groesste, 2), "largest_on": tag.isoformat(),
            "kraken_close": kr[tag], "this_close": reihe[tag],
            "mean_abs_pct": round(mittel, 3), "days_over_1pct": ueber1}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mexc", required=True, help="url der klines-schnittstelle")
    ap.add_argument("--gate", required=True, help="url der candlesticks-schnittstelle")
    ap.add_argument("--bis", help="letzter tag JJJJ-MM-TT, sonst gestern utc")
    ap.add_argument("--aus", default=AUS)
    arg = ap.parse_args()
    bis = (dt.date.fromisoformat(arg.bis) if arg.bis
           else dt.datetime.now(dt.timezone.utc).date() - TAG)

    kandidaten = {}
    for name, fn, url in (("MEXC", mexc, arg.mexc), ("Gate", gate, arg.gate)):
        r = {t: c for t, c in fn(url, bis).items() if t <= bis}
        erster, fehlt = luecken(r, bis)
        kandidaten[name] = (r, erster, fehlt)
        print("%-5s beginnt %s, %d tage bis %s, fehlend %d%s"
              % (name, erster, len(r), bis, len(fehlt),
                 (" (" + ", ".join(fehlt[:10]) + ")") if fehlt else ""))

    m, g = kandidaten["MEXC"][0], kandidaten["Gate"][0]
    beide = sorted(set(m) & set(g))
    if beide:
        a, t = max((abs(m[t] / g[t] - 1) * 100, t) for t in beide)
        print("MEXC gegen Gate, %d gemeinsame tage, groesste abweichung %.2f%% am %s"
              % (len(beide), a, t))

    name = min(kandidaten, key=lambda n: kandidaten[n][1] or dt.date.max)
    reihe, erster, fehlt = kandidaten[name]
    if fehlt:
        raise SystemExit("ABBRUCH %s hat %d fehlende tage, nichts geschrieben" % (name, len(fehlt)))

    tage = sorted(reihe)
    hoch = max(tage, key=lambda t: (reihe[t], t))
    tief = min(tage, key=lambda t: (reihe[t], t))
    paar = {"MEXC": "KAS/USDT", "Gate": "KAS/USDT"}[name]
    out = {
        "source": "%s spot, pair %s, daily close UTC, public candles without key" % (name, paar),
        "exchange": name,
        "pair": paar,
        "basis": "daily close UTC, each candle covers one full UTC day and its close is the price at the end of that day",
        "unit": "USDT per KAS",
        "note": "trading started earlier on other exchanges, this series starts at the %s listing" % name,
        "made": dt.datetime.now(dt.timezone.utc).date().isoformat(),
        "begin": tage[0].isoformat(),
        "end": tage[-1].isoformat(),
        "days": len(tage),
        "missing_days": 0,
        "high": {"date": hoch.isoformat(), "close": reihe[hoch]},
        "low": {"date": tief.isoformat(), "close": reihe[tief]},
        "latest": {"date": tage[-1].isoformat(), "close": reihe[tage[-1]]},
        "kraken_check": kraken_probe(reihe),
        "series": [[t.isoformat(), reihe[t]] for t in tage],
    }
    with open(arg.aus, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print(json.dumps({k: v for k, v in out.items() if k != "series"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
