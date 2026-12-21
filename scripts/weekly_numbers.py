#!/usr/bin/env python3
"""
kaspa pulse - weekly numbers bot
--------------------------------

Baut den Montags-Post fuer #weekly-numbers.

Was der Bot SELBST holt (8 Zeilen):
  hashrate (Wochenmittel aus data/number-of-day-log.json, seit 15.12.2026),
  block reward + naechster Cut, emission, tvl gesamt,
  kasplex/igra split, dex volume, chain fees, prozent gemined

Was von Hand kommt (eine Sache):
  "the read" in data/week-input.json. Sonst nichts mehr.

DER WEG DAHIN, 21. BIS 23.09.2026
Bis zum 21.09. standen fuenf Zahlen von Hand in der Eingabedatei, jede aus
einem Diagramm abgelesen und als Screenshot geschickt. Am 22.09. fiel
holders weg: der uebernommene Wert 792098 stand exakt in der
Kaspalytics-Reihe address/count/meaningful-balance, am 06.09. Am 23.09.
fielen die restlichen vier, nachdem jede gegen den Handwert derselben
Woche gestellt worden war (Lauf 35752265732):

    active_addr    hand 7760          bot 7791          +0,40%
    dormant_pct    hand 50,54         bot 50,59         +0,10%
    exchange_kas   hand 3.790.000.000 bot 3.791.425.244 +0,04%
    tps            hand 2,76          bot 1,47          -46,74%

Die ersten drei sind dieselbe Zahl, einmal abgelesen und einmal gelesen.
Bei exchange_kas ist die Botzahl sogar genauer, der Handwert war der
gerundete Tooltip. Bei dormant_pct wurde zusaetzlich geprueft, ob die
hodl-waves-Seite aus dem Hinweis dasselbe misst wie supply/inactive: die
Summe der Reihen ab 1y ergab 50,57 gegen 50,59, also dieselbe Zahl im
Rahmen der Rundung.

tps ist der Ausreisser und kein Lesefehler. Die Korrektur vom 16.09.
(Wochenmittel, nur Standard) steckte seitdem im Bot, aber nicht im Post,
weil der Handwert weiter nach der alten Definition eingetragen wurde. Mit
der Umstellung wird die Korrektur zum ersten Mal sichtbar, und die Zahl
faellt einmalig um rund die Haelfte. Das steht in data/weekly-notes.md.

Jedes dieser Felder bleibt ueber override von Hand setzbar.

Und "the read" bleibt von Hand geschrieben. Das ist Absicht, das ist der
einzige Teil des Posts der uns von einem Datenfeed unterscheidet.

Aufrufe
  python3 scripts/weekly_numbers.py             normal, postet
  DRY_RUN=1 python3 scripts/weekly_numbers.py   rechnet und druckt, postet nicht
  FORCE=1 ...                                   ueberstimmt Sprungbremse und Dublette
  SHOW_USD=1 ...                                haengt Dollarwerte an zwei Zeilen
  python3 scripts/weekly_numbers.py --selftest  laeuft ohne Netz gegen feste Werte
"""

import datetime as dt
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kaspalytics  # noqa: E402
import telegram_post  # noqa: E402
import utm  # noqa: E402

UA = "kaspa-pulse-weekly/1.0 (+https://kaspapulse.com)"
TIMEOUT = 20
RETRIES = 3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# WN_INPUT, WN_HEUTE und WN_UHR gibt es nur fuer Trockenlaeufe
# (quellen_probe.py montag): eine andere Eingabedatei, ein simuliertes Datum
# und eine simulierte Uhrzeit in Berlin. Im Workflow ist keins davon gesetzt.
INPUT_PATH = os.environ.get("WN_INPUT") or os.path.join(ROOT, "data", "week-input.json")
HISTORY_PATH = os.path.join(ROOT, "data", "weekly-history.json")
# Die Tageslesungen der Hashrate, eine am Tag, dieselbe Datei wie im
# Newsletter (Ben, 15.12.2026). WN_NOD_LOG nur fuer Probelaeufe.
NOD_LOG_PATH = os.environ.get("WN_NOD_LOG") or os.path.join(ROOT, "data", "number-of-day-log.json")

# --- Reward-Anker, identisch zu reward_cut_alert v3 -------------------------
ANCHOR_TS = 1783280744
ANCHOR_REWARD = 2.44997148
STEP = (365.25 / 12) * 86400
R = 0.5 ** (1 / 12)
BPS = 10
DAY = 86400

# --- Ausgabennummer --------------------------------------------------------
ISSUE_ANCHOR_WEEK = "2026-08-03"
ISSUE_ANCHOR_NUM = 4

# Welche Definition von tps in einer History-Zeile steckt. Seit dem
# 16.09.2026 ist tps das Wochenmittel nur der Standard-Transaktionen, davor
# war es ein einzelner Tag mit Coinbase (data/weekly-notes.md). Zeilen ohne
# dieses Feld sind nach der alten Definition gemessen. Einen Vergleich gibt
# es nur zwischen zwei Zeilen derselben Definition, sonst stuende im Post
# "down 48%", obwohl nur die Zaehlweise gewechselt hat.
TPS_DEF = "standard_7d"

# Unter diesem Prozentwert heisst eine Veraenderung "unchanged"
FLAT_PCT = 1.0

# Richtung: +1 heisst hoch ist gut, -1 heisst runter ist gut, 0 heisst neutral.
# Steht bewusst als Tabelle da. Das Vorzeichen allein sagt NICHT ob eine Zahl
# gut ist. Boersenbestand runter ist gruen, TVL runter ist rot.
DIRECTION = {
    "hashrate": +1,
    "tps": +1,
    "active_addr": +1,
    "holders": +1,
    "tvl_total": +1,
    "dex_vol": +1,
    "chain_fees": +1,
    "exchange_kas": -1,
    "dormant_pct": 0,
    "mined_pct": 0,
    "block_reward": 0,
    "emission": 0,
}

# Welche Zeilen im Post eine Wochenveraenderung tragen. Entspricht genau dem
# Post vom 03.08. Wer mehr will, setzt hier einen Schluessel auf True.
SHOW_DELTA = {
    "hashrate": True,
    "tps": True,
    "tvl_total": True,
    "dex_vol": True,
    "dormant_pct": True,
    "exchange_kas": True,
    "active_addr": False,
    "holders": False,
    "chain_fees": False,
    "mined_pct": False,
}

# Bot-Regel 10: um jeden Wert ein Fenster. Lieber kein Post als ein falscher.
WERTEBEREICH = {
    "hashrate": (10.0, 10000.0),        # PH/s
    "block_reward": (0.0001, 500.0),    # KAS
    "mined_pct": (90.0, 100.0),
    "tvl_kasplex": (0.0, 5e9),
    "tvl_igra": (0.0, 5e9),
    "tvl_total": (1.0, 1e10),
    "dex_vol": (0.0, 1e10),
    "chain_fees": (0.0, 1e8),
    "active_addr": (100, 5e7),
    "tps": (0.0, 3000.0),
    "holders": (10000, 5e8),
    "holders_100kas": (10000, 5e7),
    "dormant_pct": (0.0, 100.0),
    "exchange_kas": (1e6, 3e10),
    "price": (0.0001, 100.0),
}

# Bot-Regel 12 mit Zaehnen: ein Sprung gegen die eigene Reihe stoppt den Post.
# Zweimal in einer Woche hat eine stille Definitionsaenderung eine falsche
# Zahl produziert. So etwas muss ab jetzt per FORCE bestaetigt werden.
MAX_JUMP = {
    "hashrate": 0.60,
    "block_reward": 0.10,
    "mined_pct": 0.01,
    "tvl_total": 0.80,
    "dex_vol": 4.00,
    "chain_fees": 5.00,
    "active_addr": 1.50,
    "tps": 1.50,
    "holders": 0.20,
    "dormant_pct": 0.10,
    "exchange_kas": 0.25,
}

# DAS DEX-VOLUMEN IST EIN WOCHENWERT, seit dem 19.10.2026 (Ben, Weg 3).
#
# Bis dahin las _llama_overview total24h - einen TAGESWERT - und die Zeile
# trug trotzdem eine Wochenveraenderung. Am 19.10. hat die Sprungbremse das
# aufgedeckt: 4.448 auf 51.173, also +1050 Prozent. Beide Zahlen waren
# richtig gelesen und beide waren einzelne SONNTAGE (11.10. und 18.10.).
# Die Woche selbst, 11. bis 17. Oktober, lag bei 213.688, und im
# 7-Tage-Fenster ist das Volumen gegenueber dem Block davor um 57,5 Prozent
# GEFALLEN. Der Post haette "+1050 % on the week" gesagt.
#
# Jetzt steht total7d in der Zeile, und die Prozentzahl kommt aus
# total14dto7d - aus DERSELBEN Antwort, nicht aus unserer History. Damit
# vergleicht die Zeile zwei Siebentagefenster statt zwei Sonntage.
#
# DER REIHENBRUCH steht in der History, nach dem Muster von tps_def: jede
# neue Zeile traegt dex_def, und wo die Definition nicht uebereinstimmt,
# wird nicht verglichen - weder in der Zeile noch in der Sprungbremse.
DEX_DEF = "total7d"
DEX_DEF_VOR = "total14dto7d"

MANUAL_KEYS = []          # seit 23.09.2026 leer, siehe KL_FELDER
AUTO_KEYS = [
    "hashrate", "block_reward", "emission", "mined_pct",
    "tvl_kasplex", "tvl_igra", "tvl_total", "dex_vol", "chain_fees",
    "holders", "active_addr", "dormant_pct", "exchange_kas", "tps", "holders_100kas",
]

MONTHS = ["january", "february", "march", "april", "may", "june", "july",
          "august", "september", "october", "november", "december"]
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday",
            "saturday", "sunday"]

# Schreibregel. Gilt fuer alles was nach aussen geht, also auch fuer den Bot.
# LAENGE DES POSTS (Ben, 15.12.2026). Am 14.12.2026 brach der Lauf
# 49350532034 mit "nachricht zu lang, 2114 zeichen" ab, der Post ging erst nach
# einer Handkorrektur raus. Jetzt kuerzt das Skript ueber LAENGE_MAX den
# Lesetext satzweise von hinten (kuerzen()) und meldet das im Ops-Kanal.
# Abgebrochen wird nur noch, wenn der Post auch ohne Lesetext zu lang ist.
# 1950 laesst Discord (2000) etwas Luft.
LAENGE_MAX = 1950

# DIE HASHRATE-ZEILE IST EIN WOCHENMITTEL, seit dem 15.12.2026 (Ben).
# Bis dahin stand dort eine einzelne Lesung vom Montag gegen die einzelne
# Lesung der Vorwoche. Am 14.12. sagte die Zeile "231.2 PH/s up 2.6% this
# week" und der Lesetext darunter "236.72 PH/s, 19.72% below the week
# before", beide richtig gelesen, fuer Leser ein Widerspruch. Jetzt rechnet
# die Zeile wie der Newsletter, das Mittel der sieben Tageslesungen bis
# Samstag aus data/number-of-day-log.json gegen die sieben Tage davor.
HASHRATE_DEF = "mittel7_bis_samstag"
HASHRATE_QUELLE = " · source kaspa rest api, one reading a day"

# KEIN KURS, KEIN DOLLAR (Ben, 21.12.2026). Die Entscheidung zu #154 vom
# 15.12.2026 gilt ab der Ausgabe vom 28.12.2026 auch fuer den Montagspost:
# keine Kurs- oder Dollarangabe in automatisch gesendeten Texten. Ab dann
#   - faellt der Block "layer 2" weg (tvl, kasplex und igra, dex volume,
#     chain fees, alles Dollarbetraege), und der Bot holt diese Werte nicht
#     mehr, vier Quellen weniger, die den Post anhalten koennen;
#   - gilt SHOW_USD nicht mehr, und es wird kein Kurs abgerufen;
#   - fallen Saetze mit Kurs oder Dollar aus dem Lesetext, gemeldet in
#     #ops-log wie die Kuerzung. Ein Satz mit "source kraken" ist bei uns
#     immer ein Kurssatz, Kraken ist nur unsere Kursquelle;
#   - prueft kursregel_pruefen() den fertigen Text vor dem Senden.
# KURSREGEL ist dieselbe wie in entity_x_alert.py und entity_x_heartbeat.py.
KURS_154_AB = dt.date(2026, 12, 28)
KURSREGEL = re.compile(r"\$|usd", re.I)
READ_KURS = re.compile(r"\$|usd|\bkraken\b", re.I)

FORBIDDEN = ["—", "–", " - ", ":", "→"]


class Stop(Exception):
    """Abbruch mit Klartext. Kein halber Post."""


# ---------------------------------------------------------------- netzwerk --

def http_json(url, tries=RETRIES):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            last = exc
            if i + 1 < tries:
                time.sleep(2 * (i + 1))
    raise Stop("abruf fehlgeschlagen %s (%s)" % (url, last))


def hashrate_fenster(week_date):
    """Die sieben Tage bis zum letzten Samstag VOR dem Postdatum. Fuer den
    Post vom Montag 14.12.2026 ist das 6. bis 12.12.2026."""
    zurueck = (week_date.weekday() - 5) % 7 or 7
    bis = week_date - dt.timedelta(days=zurueck)
    return bis - dt.timedelta(days=6), bis


def hashrate_mittel(log, von, bis):
    """(mittel, fehlende tage). Ein Mittel gibt es nur aus allen sieben
    Tageslesungen, wie im Newsletter, sonst None und die fehlenden Tage."""
    lesung = {}
    for e in log or []:
        try:
            lesung[str(e.get("date"))[:10]] = float(e["hashrate"])
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    tage = [von + dt.timedelta(days=i) for i in range((bis - von).days + 1)]
    fehlt = [t.isoformat() for t in tage if t.isoformat() not in lesung]
    if fehlt or len(tage) != 7:
        return None, fehlt
    return sum(lesung[t.isoformat()] for t in tage) / 7.0, []


def hashrate_woche(week_date, log=None):
    """Wochenmittel der Hashrate und das der Woche davor, beide aus
    data/number-of-day-log.json. Fehlt in der Postwoche ein Tag, stoppt der
    Lauf (von Hand ueber override hashrate). Fehlt in der Woche davor ein
    Tag, steht die Zeile ohne Vergleich da."""
    if log is None:
        log = load_json(NOD_LOG_PATH, default=[])
    von, bis = hashrate_fenster(week_date)
    mittel, fehlt = hashrate_mittel(log, von, bis)
    if mittel is None:
        raise Stop("im log data/number-of-day-log.json fehlen tageslesungen "
                   "vom %s bis %s (%s). das wochenmittel gibt es nur aus "
                   "sieben lesungen. von hand, override hashrate in "
                   "week-input.json ist dann das wochenmittel"
                   % (von, bis, ", ".join(fehlt)))
    vor_von, vor_bis = von - dt.timedelta(days=7), bis - dt.timedelta(days=7)
    vor, fehlt_vor = hashrate_mittel(log, vor_von, vor_bis)
    if vor is None:
        print("WARN hashrate, in der woche %s bis %s fehlen lesungen (%s), "
              "die zeile steht ohne vergleich" % (vor_von, vor_bis, ", ".join(fehlt_vor)))
    return {"hashrate": mittel, "hashrate_von": von.isoformat(),
            "hashrate_bis": bis.isoformat(), "hashrate_vor": vor}


def fetch_supply():
    d = http_json("https://api.kaspa.org/info/coinsupply")
    circ = float(d["circulatingSupply"]) / 1e8
    mx = float(d["maxSupply"]) / 1e8
    if mx <= 0:
        raise Stop("coinsupply liefert maxSupply 0")
    return {"circ": circ, "mined_pct": 100.0 * circ / mx}


def _llama_chain_key(name):
    n = str(name or "").strip().lower()
    if n.startswith("kasplex"):
        return "kasplex"
    if n.startswith("igra"):
        return "igra"
    return None


def fetch_llama_tvl():
    rows = http_json("https://api.llama.fi/v2/chains")
    out = {}
    for row in rows:
        key = _llama_chain_key(row.get("name"))
        if key and key not in out:
            out[key] = float(row.get("tvl") or 0.0)
    return out


def _llama_roh(kind, chain):
    """Die ganze Antwort einer Kette, oder None."""
    url = ("https://api.llama.fi/overview/%s/%s"
           "?excludeTotalDataChart=true&excludeTotalDataChartBreakdown=true"
           % (kind, chain))
    try:
        return http_json(url, tries=2)
    except Stop:
        return None


def _llama_overview(kind, chain, feld="total24h"):
    d = _llama_roh(kind, chain)
    if d is None:
        return None
    v = d.get(feld)
    return float(v) if v is not None else None


def fetch_price():
    """Kette wie in bots v3. Binance bewusst nicht drin, sperrt US-IPs."""
    chain = [
        ("https://api.kraken.com/0/public/Ticker?pair=KASUSD",
         lambda d: float(list(d["result"].values())[0]["c"][0])),
        ("https://api.kucoin.com/api/v1/market/orderbook/level1?symbol=KAS-USDT",
         lambda d: float(d["data"]["price"])),
        ("https://api.bybit.com/v5/market/tickers?category=spot&symbol=KASUSDT",
         lambda d: float(d["result"]["list"][0]["lastPrice"])),
        ("https://api.mexc.com/api/v3/ticker/price?symbol=KASUSDT",
         lambda d: float(d["price"])),
        ("https://api.coingecko.com/api/v3/simple/price"
         "?ids=kaspa&vs_currencies=usd",
         lambda d: float(d["kaspa"]["usd"])),
    ]
    for url, pick in chain:
        try:
            v = pick(http_json(url, tries=1))
            lo, hi = WERTEBEREICH["price"]
            if lo <= v <= hi:
                return v
        except Exception:  # noqa: BLE001
            continue
    return None  # graceful degradation, der Post kommt trotzdem


# ------------------------------------------------------------------ reward --

def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc)


def reward_state(now_ts):
    n = math.floor((now_ts - ANCHOR_TS) / STEP)
    cur = ANCHOR_REWARD * (R ** n)
    nxt_ts = ANCHOR_TS + (n + 1) * STEP
    return cur, cur * R, nxt_ts


# --------------------------------------------------------------- formatter --

def fmt_int(n):
    return "{:,}".format(int(round(float(n))))


def fmt_money(v):
    v = float(v)
    if v >= 1e9:
        return "$%.2fB" % (v / 1e9)
    if v >= 1e6:
        return "$%.2fM" % (v / 1e6)
    if v >= 1e5:
        return "$%dK" % round(v / 1e3)
    if v >= 1e3:
        return "$%.1fK" % (v / 1e3)
    return "$%d" % round(v)


def fmt_kas(v):
    v = float(v)
    if v >= 1e9:
        return "%.2fB KAS" % (v / 1e9)
    if v >= 1e6:
        return "%.2fM KAS" % (v / 1e6)
    return "%s KAS" % fmt_int(v)


def fmt_num(v, nd=1):
    return ("%." + str(nd) + "f") % float(v)


def month_day(d):
    return "%s %d" % (MONTHS[d.month - 1], d.day)


def tag_kurz(d):
    """2026-10-25 -> "25 oct 2026", wie im karussell und im cheat sheet."""
    d = dt.date.fromisoformat(str(d)[:10])
    return "%d %s %d" % (d.day, MONTHS[d.month - 1][:3], d.year)


def delta(key, now, prev, nd=1):
    """gibt (kreis, text) zurueck, oder (None, None) ohne vergleichswoche"""
    if now is None or prev is None:
        return None, None
    try:
        prev = float(prev)
        now = float(now)
    except (TypeError, ValueError):
        return None, None
    if prev == 0:
        return None, None
    pct = (now - prev) / abs(prev) * 100.0
    if abs(pct) < FLAT_PCT:
        return "⚪", "unchanged"
    d = DIRECTION.get(key, 0)
    if d == 0:
        circle = "⚪"
    else:
        good = (pct > 0 and d > 0) or (pct < 0 and d < 0)
        circle = "\U0001f7e2" if good else "\U0001f534"
    return circle, "%s %s%%" % ("up" if pct > 0 else "down",
                                fmt_num(abs(pct), nd))


def tail(key, now, prev, extra=""):
    """haengt ' KREIS text' an eine zeile, oder nichts"""
    if not SHOW_DELTA.get(key, False):
        return ""
    c, t = delta(key, now, prev)
    if c is None:
        return ""
    return " %s %s%s" % (c, t, extra)


def cut_phrase(nxt, nxt_ts, now_ts):
    """Die naechste Stufe nur als Schaetzung, ohne Uhrzeit und ohne Wochentag
    (Ben, 12.11. und 19.11.2026): "cut to 1.835 around 5 dec, estimate". Der
    Termin haengt am DAA score, die Form kommt aus stufe_schaetzung.py, wie im
    Cheat Sheet und auf /whales. now_ts bleibt fuer die Aufrufer."""
    import stufe_schaetzung
    return "cut to %.3f %s" % (nxt, stufe_schaetzung.kurz(utc(nxt_ts)))


def stufe_pruefen(*texte, now=None):
    """Der fertige Post nennt die naechste Stufe nur als Schaetzung (Ben,
    19.11.2026). Ein Fund haelt den Post an, wie assert_punctuation."""
    import stufe_schaetzung
    fund = [v for t in texte for v in stufe_schaetzung.verstoesse(t, now)]
    if fund:
        raise Stop("der post nennt die naechste stufe nicht als schaetzung: %s" % fund[0])
    return True


def vergleich_seit(prev, week_date):
    """Wie der Vergleich im Post heisst. Liegt die Vorwoche genau sieben
    Tage zurueck, bleibt es beim gewohnten Text ("this week" bei der
    Hashrate, sonst nur die Prozentzahl). Sonst steht an jedem Vergleich
    "since <datum der vorwoche>", denn nach einer ausgefallenen Woche ist
    der Abstand zwei oder drei Wochen, und "this week" waere falsch."""
    try:
        pw = dt.date.fromisoformat(str((prev or {}).get("week", "")))
    except ValueError:
        return None
    if (week_date - pw).days == 7:
        return None
    return " since " + month_day(pw)


# Bens Regel (16.10.2026): Kaspalytics-Reihen tragen immer "source kaspalytics",
# "counted" steht nur bei eigenen Zaehlungen. Im Post nennt deshalb jede
# Kaspalytics-Zeile ihre Quelle (KL_FELDER oben), und ein Read, der eine
# Kaspalytics-Reihe nennt, bekommt die Quelle angehaengt, falls er sie nicht
# selbst nennt.
QUELLE_KL = " · source kaspalytics"
READ_KL = (("covenant", re.compile(r"\bcovenant", re.I)),
           ("address", re.compile(r"\b(active addresses|addresses holding|addresses with|holders)\b", re.I)),
           ("throughput", re.compile(r"\b(tps|throughput)\b", re.I)),
           ("exchange", re.compile(r"\b(exchange (balances?|wallets|holdings)|on exchanges)\b", re.I)),
           ("dormant supply", re.compile(r"\b(not moved|untouched|dormant)\b", re.I)))


def read_mit_quelle(read):
    """Haengt an den Read, welche Kaspalytics-Reihen er nennt, mit Quelle."""
    read = read.strip()
    if "kaspalytics" in read.lower():
        return read
    arten = [name for name, rx in READ_KL if rx.search(read)]
    if not arten:
        return read
    liste = arten[0] if len(arten) == 1 else ", ".join(arten[:-1]) + " and " + arten[-1]
    return read + " %s figures source kaspalytics." % liste


def spanne(von, bis):
    """"6 to 12 dec", ueber den monat "29 nov to 5 dec"."""
    von = dt.date.fromisoformat(str(von)[:10])
    bis = dt.date.fromisoformat(str(bis)[:10])
    if (von.year, von.month) == (bis.year, bis.month):
        return "%d to %d %s" % (von.day, bis.day, MONTHS[bis.month - 1][:3])
    return "%d %s to %d %s" % (von.day, MONTHS[von.month - 1][:3],
                               bis.day, MONTHS[bis.month - 1][:3])


def hashrate_zeile(v):
    """Das Wochenmittel mit Zeitraum, der Vergleich gegen die sieben Tage
    davor, zwei Stellen wie im Newsletter. Kein Tageswert."""
    zeile = "hashrate **%s PH/s** average %s" % (
        fmt_num(v["hashrate"], 2), spanne(v["hashrate_von"], v["hashrate_bis"]))
    if SHOW_DELTA.get("hashrate"):
        c, t = delta("hashrate", v["hashrate"], v.get("hashrate_vor"), nd=2)
        if c is not None:
            zeile += " %s %s on the week before" % (c, t)
    return zeile + HASHRATE_QUELLE


def ohne_dollar(week_date):
    """True ab der Ausgabe vom 28.12.2026, siehe KURS_154_AB."""
    return dt.date.fromisoformat(str(week_date)[:10]) >= KURS_154_AB


def layer2_zeilen(v, prev, extra):
    """Der Block "layer 2", nur bis zur Ausgabe vom 21.12.2026 (#154)."""
    out = ["\U0001f9f1 **layer 2**"]
    out.append("total tvl **%s**%s" % (
        fmt_money(v["tvl_total"]),
        tail("tvl_total", v["tvl_total"], prev.get("tvl_total"), extra)))
    out.append("kasplex **%s** and igra **%s**" % (
        fmt_money(v["tvl_kasplex"]), fmt_money(v["tvl_igra"])))
    # SIEBEN TAGE, und die Prozentzahl gegen die sieben davor - aus
    # derselben Antwort, nicht aus der History. "7 days" steht in der Zeile,
    # damit niemand sie fuer einen Tageswert haelt (wie die Gebuehrenzeile
    # "for the day" sagt).
    out.append("dex volume, 7 days **%s**%s" % (
        fmt_money(v["dex_vol"]),
        tail("dex_vol", v["dex_vol"], v.get("dex_vol_vor"), extra)))
    # ohne frischen wert keine zeile, siehe gebuehren_pruefen()
    if v.get("chain_fees") is not None:
        out.append("chain fees **%s** for the day%s" % (
            fmt_money(v["chain_fees"]),
            tail("chain_fees", v["chain_fees"], prev.get("chain_fees"), extra)))
    out.append("")
    return out


def build_message(v, prev, issue, week_date, read, price=None, show_usd=False,
                  quelle="discord", tps_def=TPS_DEF):
    prev = prev or {}
    kein_dollar = ohne_dollar(week_date)
    if kein_dollar:
        show_usd = False
    seit = vergleich_seit(prev, week_date)
    extra = seit or ""
    # tps nur gegen eine vorwoche derselben definition, siehe TPS_DEF
    tps_prev = prev.get("tps") if prev.get("tps_def") == tps_def else None
    out = []
    out.append("\U0001f4ca **kaspa pulse, week %d numbers**" % issue)
    out.append(month_day(week_date))
    out.append("")

    out.append("⛏️ **mining**")
    out.append(hashrate_zeile(v))
    out.append("block reward **%.2f KAS** \U0001f53b %s" % (
        v["block_reward"], v["cut_phrase"]))
    line = "emission **%s KAS** per day" % fmt_int(v["emission"])
    if show_usd and price:
        line += " worth %s" % fmt_money(v["emission"] * price)
    out.append(line)
    out.append("")

    out.append("\U0001f310 **network**" + QUELLE_KL)
    out.append("active addresses **%s** per day%s" % (
        fmt_int(v["active_addr"]),
        tail("active_addr", v["active_addr"], prev.get("active_addr"), extra)))
    out.append("tps **%s**%s" % (
        fmt_num(v["tps"], 2),
        tail("tps", v["tps"], tps_prev, extra)))
    # dieselbe definition wie karussell und cheat sheet (Ben, 01.11.2026):
    # adressen ab 100 KAS, mit dem stichtag der quelle. die reihe "holders"
    # (meaningful-balance) hat keine belegte schwelle und steht nicht mehr im post.
    if v.get("holders_100kas") is not None:
        out.append("addresses with 100 KAS or more **%s** as of %s" % (
            fmt_int(v["holders_100kas"]), tag_kurz(v["holders_100kas_tag"])))
    out.append("")

    # ab 28.12.2026 kein layer-2-block, alle vier zeilen sind dollar (#154)
    if not kein_dollar:
        out.extend(layer2_zeilen(v, prev, extra))

    out.append("\U0001fa99 **supply**")
    out.append("**%s%%** of all KAS already mined"
               % fmt_num(v["mined_pct"], 2))
    line = "**%s%%** has not moved in over a year" % fmt_num(v["dormant_pct"]) + QUELLE_KL
    dc, dtxt = delta("dormant_pct", v["dormant_pct"], prev.get("dormant_pct"))
    if SHOW_DELTA.get("dormant_pct") and dc:
        line += " %s %s%s" % (dc, dtxt, extra)
    out.append(line)
    line = "exchange balances **%s**%s" % (
        fmt_kas(v["exchange_kas"]),
        tail("exchange_kas", v["exchange_kas"], prev.get("exchange_kas"), extra))
    if show_usd and price:
        line += " worth %s" % fmt_money(v["exchange_kas"] * price)
    out.append(line + QUELLE_KL)
    out.append("")

    # ohne lesetext (kuerzen() hat jeden satz gebraucht) faellt der block weg
    if str(read or "").strip():
        out.append("\U0001f4a1 **the read**")
        out.append(read_mit_quelle(read))
        out.append("")
    out.append("\U0001f517 full dashboard kaspapulse.com")
    out.append(newsletter_zeile(quelle))
    return "\n".join(out)


def newsletter_zeile(quelle):
    """Die Anmeldezeile unter dem Wochenpost. Der Link traegt seine Quelle
    (scripts/utm.py), Discord und Telegram bekommen deshalb NICHT denselben
    Link. Der Anker #subscribe ist die id des Anmeldeformulars in index.html
    (<div class="subscribe" id="subscribe">), utm.ANKER haengt ihn an.

    Discord bekommt seit dem 25.09.2026 einen maskierten Link, damit der
    UTM-Anhang nicht im Post steht. Telegram nicht: telegram_post.py sendet
    reinen Text ohne parse_mode, ein maskierter Link stuende dort roh als
    [text](url). Telegram behaelt deshalb die bisherige Zeile mit sichtbarem
    Link."""
    # Discord bekommt seit dem 17.10.2026 den Kurzlink (Ben), Telegram hat
    # keinen eigenen Kurzlink und behaelt den UTM-Link.
    import kurzlinks
    link = (kurzlinks.kurzlink(quelle) if quelle in kurzlinks.KANAL_ORDNER
            else utm.link(quelle, campaign="weekly-numbers"))
    if quelle == "discord":
        # spitze klammern: discord zeigt dann keine vorschaukarte mit der
        # og:description der seite unter dem post
        return ("\U0001f4ec [free cheat sheet plus these numbers by email "
                "every monday](<%s>)" % link)
    return "\U0001f4e9 the same numbers by email every monday " + link


URL_IM_TEXT = re.compile(r"https?://\S+")

# Wortregel (Ben, 27.09. und 08.10.2026), dieselbe Wache wie in
# entity_x_heartbeat.py: nie buy, bought, sold, sale, purchase, auch nicht
# verneint.
WORTREGEL = re.compile(r"\b(buy|buys|bought|buying|purchase[sd]?|purchasing|sold|sell|sells|selling|sales?)\b", re.I)


def wortregel(text):
    return WORTREGEL.findall(text)


def assert_punctuation(text):
    """Schreibregel mechanisch statt aus dem Gedaechtnis.

    Links sind davon ausgenommen. Die Regel ("keine Gedankenstriche, keine
    Doppelpunkte, keine Pfeile") ist eine Regel fuer PROSA; ein Doppelpunkt
    in https:// ist keine Interpunktion, sondern Teil einer Adresse. Ohne
    diese Ausnahme koennte kein Post einen Link tragen, und der Anmeldelink
    mit seiner Quelle muss unter jeden Wochenpost."""
    text = URL_IM_TEXT.sub("", text)
    hits = [c for c in FORBIDDEN if c in text]
    if hits:
        raise Stop("schreibregel verletzt, gefunden %r. keine gedankenstriche, "
                   "keine doppelpunkte, keine pfeile im post" % hits)
    worte = wortregel(text)
    if worte:
        raise Stop("wortregel verletzt, gefunden %r. kein buy, bought, sold, "
                   "sale oder purchase im post" % worte)
    # echtzeit-woerter (Ben, 17.10.2026), dieselbe liste wie die zahl des tages
    from number_of_day import echtzeit_treffer
    wort = echtzeit_treffer(text)
    if wort:
        raise Stop("echtzeitregel verletzt, gefunden %r. messtag nennen statt dessen" % wort)


# ------------------------------------------------------------------ pruefen --

def bereich_pruefen(values):
    for key, val in values.items():
        if key not in WERTEBEREICH or val is None:
            continue
        lo, hi = WERTEBEREICH[key]
        if not (lo <= float(val) <= hi):
            raise Stop("wert ausserhalb des fensters, %s = %s erlaubt %s bis %s"
                       % (key, val, lo, hi))


def check_jumps(values, prev, force=False):
    """Ein Sprung gegen die eigene Reihe stoppt den Post.

    UEBER EINEN REIHENBRUCH WIRD NICHT VERGLICHEN. dex_vol war bis zum
    19.10.2026 ein Tageswert und ist seit dem ein Siebentagefenster; die
    Vorwoche steht noch in der alten Definition da. Ohne diese Ausnahme
    waere der erste Lauf nach der Umstellung garantiert rot, und zwar
    ohne Befund - genau die Art Alarm, die man danach abschaltet."""
    warn = []
    for key, limit in MAX_JUMP.items():
        now = values.get(key)
        old = (prev or {}).get(key)
        if now is None or old in (None, 0):
            continue
        if key == "dex_vol" and (prev or {}).get("dex_def") != DEX_DEF:
            print("dex_vol: die vorwoche steht in der alten definition "
                  "(%s), es wird nicht verglichen"
                  % ((prev or {}).get("dex_def") or "total24h"))
            continue
        move = abs(float(now) - float(old)) / abs(float(old))
        if move > limit:
            warn.append("%s springt um %.0f prozent, von %s auf %s, grenze %.0f"
                        % (key, move * 100, old, now, limit * 100))
    if warn and not force:
        raise Stop("sprungbremse. " + " | ".join(warn) +
                   ". erst pruefen, dann mit FORCE=1 starten wenn die zahl stimmt")
    for w in warn:
        print("WARN sprung akzeptiert weil FORCE gesetzt, " + w)


# ------------------------------------------------------------------ dateien --

def load_json(path, default=None):
    if not os.path.exists(path):
        if default is None:
            raise Stop("datei fehlt %s" % path)
        return default
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


# DER SERIENSTART DER WOCHENREIHE IST DER 24.11.2024 (Ben, 19.10.2026, wie
# im Newsletter korrigiert). Die Marke in ROWS ist der SONNTAG, der
# Wochenanfang, und ROWS[0] ist 2024-11-24. Der 19.11.2024 ist die erste
# TAGESkerze der Kraken-Reihe - sie ist in die Wochentexte gerutscht und
# stand am 12.10. und am 19.10. im read. Gemeldet wird nur, wo die 19 in
# EINEM Satz mit "week" steht; wo wirklich die Tagesreihe gemeint ist,
# bleibt sie richtig.
SERIE_ALT = re.compile(r"\b19\s+nov(?:ember)?\s+2024\b", re.I)
SERIE_RICHTIG = "24 november 2024"

# KEINE KURSNAHEN WENN-DANN-SAETZE (Ben, 5.11.2026). Bis zur Ausgabe vom
# 2.11. stand im read und im newsletter "a close above $0.035239 next week
# would put it back above both lines". Das ist ein Kursziel in anderen
# Worten. Ab der Ausgabe 8.11. steht dort nur noch der Wert der Linie, mit
# Quelle: "the 50 week line sits at $0.035239, source kraken"
# (linienwert_satz). Alte Ausgaben unter newsletter/ bleiben, wie sie sind.
KURS_REGEL_AB = dt.date(2026, 11, 8)
KURS_WENN_DANN = (
    # "a close above $0.035", "a weekly close back above the line"
    re.compile(r"\b(?:a|any|the next|another)\s+(?:weekly\s+|daily\s+)?close\s+(?:back\s+)?"
               r"(?:above|below|under|over|beyond)\b", re.I),
    # "if kaspa closes above ...", "if it holds $0.03"
    re.compile(r"\bif\s+(?:kaspa|kas|it|the\s+(?:price|close))\s+(?:closes|holds|breaks|reclaims|clears)\b",
               re.I),
    # ein dollarbetrag und "would" im selben satz
    re.compile(r"\$\s?\d[\d.,]*[^.!?]*\bwould\b|\bwould\b[^.!?]*\$\s?\d", re.I),
)


def kurs_wenn_dann(text):
    """Die Saetze im text, die einen Kurs an eine Bedingung haengen."""
    treffer = []
    for satz in re.split(r"(?<=[.?!])\s+", text or ""):
        if any(rx.search(satz) for rx in KURS_WENN_DANN):
            treffer.append(satz.strip())
    return treffer


def linienwert_satz(wochen=50, labels=None, closes=None):
    """Der reine Linienwert statt eines Wenn-dann-Satzes (Ben, 5.11.2026).
    50 Wochen ist das einfache Mittel, 21 Wochen das exponentielle, dieselbe
    Rechnung wie weekly_facts.py und kaspa-weekly.html. Wochenschluesse aus
    data/kas-candles.json (kraken)."""
    import weekly_facts
    r = weekly_facts.linie(wochen, labels, closes)
    return "the %d week line sits at $%.6f, source kraken" % (wochen, r["linie"])


def read_input(path=None):
    data = load_json(path or INPUT_PATH)
    week = str(data.get("week", "")).strip()
    try:
        wd = dt.date.fromisoformat(week)
    except ValueError:
        raise Stop("week fehlt oder ist kein datum im format JJJJ-MM-TT")
    manual = data.get("manual") or {}
    missing = [k for k in MANUAL_KEYS
               if manual.get(k) is None or manual.get(k) == ""]
    if missing:
        raise Stop("handzahlen fehlen, %s. der post geht nicht raus solange "
                   "eine zahl fehlt" % ", ".join(missing))
    read = str(data.get("read", "")).strip()
    if len(read) < 40:
        raise Stop("the read fehlt oder ist zu kurz. das ist der teil der uns "
                   "von einem datenfeed unterscheidet, den schreibt kein bot")
    wenn_dann = kurs_wenn_dann(read) if wd >= KURS_REGEL_AB else []
    if wenn_dann:
        try:
            ersatz = "%s. %s." % (linienwert_satz(50), linienwert_satz(21))
        except Exception as exc:                       # noqa: BLE001
            ersatz = "the 50 week line sits at $x, source kraken (linie nicht berechnet, %s)" % exc
        raise Stop("the read haengt den kurs an eine bedingung, das gibt es ab der ausgabe "
                   "8.11.2026 nicht mehr (Ben, 5.11.2026). gefunden in: %r. statt dessen den "
                   "reinen linienwert, zum beispiel: %s" % (wenn_dann[0][:120], ersatz))
    for satz in re.split(r"(?<=[.?!])\s+", read):
        if SERIE_ALT.search(satz) and "week" in satz.lower():
            raise Stop(
                "the read sagt %s ueber die wochenreihe. die faengt am %s an "
                "- die marke in ROWS ist der SONNTAG, der wochenanfang, und "
                "ROWS[0] ist 2024-11-24. der 19.11.2024 ist die erste "
                "TAGESkerze der kraken-reihe. gefunden in: %r"
                % (SERIE_ALT.search(satz).group(0), SERIE_RICHTIG,
                   satz.strip()[:110]))
    return {
        "week": week,
        "date": wd,
        "manual": {k: float(manual[k]) for k in MANUAL_KEYS},
        "read": read,
        "override": data.get("override") or {},
        "issue": data.get("issue"),
    }


def issue_number(week_date, given=None):
    if given:
        return int(given)
    anchor = dt.date.fromisoformat(ISSUE_ANCHOR_WEEK)
    return ISSUE_ANCHOR_NUM + (week_date - anchor).days // 7


def previous_entry(history, week):
    past = [h for h in history if str(h.get("week", "")) < week]
    past.sort(key=lambda h: h["week"])
    return past[-1] if past else None


# ------------------------------------------------------------------ posten --

def saetze(text):
    """Teilt den Lesetext in Saetze, an derselben Stelle wie read_input().
    Zahlen wie 236.72 oder $0.02227 bleiben ganz, dort folgt kein Leerzeichen."""
    return [t for t in re.split(r"(?<=[.?!])\s+", str(text or "").strip()) if t]


def kuerzen(baue, read, grenze=LAENGE_MAX):
    """baue(read) liefert den fertigen Post. Ist er laenger als grenze, faellt
    der Lesetext satzweise von hinten weg, bis er passt. Gibt (post, read,
    weggefallene saetze) zurueck. Passt er auch ohne Lesetext nicht, stoppt
    der Lauf wie bisher."""
    bleibt = saetze(read)
    weg = []
    msg = baue(" ".join(bleibt))
    while len(msg) > grenze and bleibt:
        weg.insert(0, bleibt.pop())
        msg = baue(" ".join(bleibt))
    if len(msg) > grenze:
        raise Stop("nachricht zu lang, %d zeichen auch ohne lesetext. grenze %d, "
                   "discord kann 2000" % (len(msg), grenze))
    return msg, " ".join(bleibt), weg


def kuerzung_text(weg, vorher, nachher, grenze=LAENGE_MAX, ohne_read=False):
    """Die Meldung an #ops-log, wenn kuerzen() Saetze weggenommen hat."""
    n = len(weg)
    text = ("weekly numbers, the read gekuerzt. der post hatte %d zeichen, "
            "grenze %d, jetzt %d. %d %s von hinten weg%s\n%s"
            % (vorher, grenze, nachher, n, "satz" if n == 1 else "saetze",
               ", der lesetext steht nicht im post" if ohne_read else "",
               "\n".join("- " + t for t in weg)))
    return text[:1900]


def kuerzung_melden(weg, vorher, nachher, dry=False, hook=None, ohne_read=False):
    """Meldet die Kuerzung im Ops-Kanal. Im Trockenlauf nur im Job-Log,
    ausser mit WN_OPS_VORSCHAU=1."""
    if not weg:
        return False
    text = kuerzung_text(weg, vorher, nachher, ohne_read=ohne_read)
    print(text)
    if dry and os.environ.get("WN_OPS_VORSCHAU", "").strip() != "1":
        print("trockenlauf, die kuerzung geht nicht an ops")
        return False
    return _log_senden(text, "weekly kuerzung", hook)


def read_ohne_kurs(read):
    """Nimmt die Saetze mit Kurs oder Dollar aus dem Lesetext (#154, ab
    28.12.2026). Gibt (rest, weggenommene saetze) zurueck."""
    bleibt, weg = [], []
    for t in saetze(read):
        (weg if READ_KURS.search(t) else bleibt).append(t)
    return " ".join(bleibt), weg


def kurs_text(weg, ohne_read=False):
    """Die Meldung an #ops-log, wenn read_ohne_kurs() Saetze genommen hat."""
    n = len(weg)
    return ("weekly numbers, kein kurs und kein dollar (#154). %d %s mit kurs "
            "oder dollar aus dem read genommen%s\n%s"
            % (n, "satz" if n == 1 else "saetze",
               ", der lesetext steht nicht im post" if ohne_read else "",
               "\n".join("- " + t for t in weg)))[:1900]


def kurs_melden(weg, dry=False, hook=None, ohne_read=False):
    """Wie kuerzung_melden: im Trockenlauf nur im Job-Log."""
    if not weg:
        return False
    text = kurs_text(weg, ohne_read=ohne_read)
    print(text)
    if dry and os.environ.get("WN_OPS_VORSCHAU", "").strip() != "1":
        print("trockenlauf, die kursmeldung geht nicht an ops")
        return False
    return _log_senden(text, "weekly kursregel", hook)


def kursregel_pruefen(*texte):
    """Der fertige Post traegt ab 28.12.2026 kein "$" und kein "usd" (#154).
    Ein Fund haelt den Post an, wie assert_punctuation."""
    fund = [f for t in texte for f in KURSREGEL.findall(t)]
    if fund:
        raise Stop("kursregel verletzt, %r im post. kein kurs, kein dollar (#154)" % fund[:3])
    return True


def post_discord(msg, dry=False, msg_tg=None):
    hook = (os.environ.get("DISCORD_WEBHOOK_WEEKLY")
            or os.environ.get("DISCORD_WEBHOOK"))
    if len(msg) > LAENGE_MAX:
        raise Stop("nachricht zu lang, %d zeichen. grenze %d, discord kann 2000"
                   % (len(msg), LAENGE_MAX))
    if dry:
        print("DRY_RUN, nichts gepostet")
        return
    if not hook:
        raise Stop("kein webhook. DISCORD_WEBHOOK_WEEKLY als repository secret "
                   "anlegen, der webhook muss im kanal weekly-numbers haengen")
    body = json.dumps({"content": msg,
                       "allowed_mentions": {"parse": []}}).encode("utf-8")
    req = urllib.request.Request(
        hook, data=body,
        headers={"Content-Type": "application/json", "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        if r.status not in (200, 204):
            raise Stop("discord antwortet %s" % r.status)
    print("gepostet")

    # spiegel nach telegram. faellt er aus, bleibt discord unberuehrt,
    # siehe telegram_post.py. der dry-run kommt hier gar nicht erst an.
    # msg_tg traegt denselben Text mit utm_source=tg statt discord.
    telegram_post.send_text(msg_tg or msg)


# -------------------------------------------------------------------- lauf --

def _need(d, key):
    if key not in d:
        raise Stop("kette %s steht nicht in der defillama antwort" % key)
    return d[key]


def _sum_overview(kind, feld="total24h"):
    total = 0.0
    got = 0
    for chain in ("kasplex", "igra"):
        val = _llama_overview(kind, chain, feld)
        if val is not None:
            total += val
            got += 1
    if got == 0:
        raise Stop("defillama %s liefert fuer keine der beiden ketten "
                   "einen wert (%s)" % (kind, feld))
    if got < 2:
        print("WARN defillama %s hat nur eine der beiden ketten geliefert" % kind)
    return total


def dex_fenster():
    """(diese sieben tage, die sieben davor) ueber beide Ketten.

    AUS DERSELBEN ANTWORT, in einem Zug. Zwei getrennte Abfragen koennten
    zwischen zwei Minuten liegen, und dann vergliche die Prozentzahl zwei
    Staende. Das Fenster davor darf fehlen - dann steht keine Prozentzahl
    in der Zeile, und das ist besser als eine falsche."""
    jetzt = davor = 0.0
    got = 0
    for chain in ("kasplex", "igra"):
        d = _llama_roh("dexs", chain)
        if d is None or d.get(DEX_DEF) is None:
            continue
        got += 1
        jetzt += float(d[DEX_DEF])
        if d.get(DEX_DEF_VOR) is not None:
            davor += float(d[DEX_DEF_VOR])
    if got == 0:
        raise Stop("defillama dexs liefert fuer keine der beiden ketten ein "
                   "%s" % DEX_DEF)
    if got < 2:
        print("WARN defillama dexs hat nur eine der beiden ketten geliefert")
    return jetzt, (davor or None)


# ---------------------------------------------------------- kaspalytics --
# Bis zum 21.09.2026 kamen fuenf Zahlen von Hand aus Diagrammen. Seit dem
# 22.09. holt der Bot holders selbst, seit dem 23.09. auch die restlichen
# vier. Damit bleibt in data/week-input.json nur noch "the read" von Hand,
# und der Montag braucht keine Screenshots mehr.
#
# ACHTUNG, ZWEI BEDEUTUNGEN FUER EIN WORT. In scripts/kaspalytics.py heisst
# das Feld "holders" der RUHENDE ANTEIL in Prozent, hier heisst "holders"
# die ADRESSZAHL und der ruhende Anteil heisst "dormant_pct". Die Zuordnung
# unten ist deshalb absichtlich ueber Kreuz und keine Schlamperei. Das
# Umbenennen steht nach dem Montagslauf am 28.09. an.
#
# unser name -> name in kaspalytics.py
KL_FELDER = {
    "holders":      "holder_addr",    # adressen mit nennenswertem guthaben
    "active_addr":  "active_addr",    # aktive adressen, kurve ALL UNIQUE
    "dormant_pct":  "holders",        # ruhender anteil ab 1 jahr, in prozent
    "exchange_kas": "exchange_kas",   # bekannte boersenbestaende
    "tps":          "tps",            # wochenmittel, nur Standard, siehe 16.09.
}

_KL = {}


def kaspalytics_reset():
    """Den Zwischenspeicher leeren. Braucht nur der Selbsttest."""
    _KL.clear()


def kaspalytics_werte():
    """sammle() genau einmal je Lauf.

    Frueher holte jedes Feld einzeln, das waeren jetzt fuenf Laeufe ueber
    dieselben Endpunkte. sammle() holt alles in einem Rutsch und faengt
    dabei je Feld ab: faellt eine Reihe aus, stehen die anderen trotzdem.
    """
    if not _KL:
        werte, tage, probleme = kaspalytics.sammle()
        _KL["werte"], _KL["tage"], _KL["probleme"] = werte, tage, probleme
        if probleme:
            print("kaspalytics meldet %d probleme: %s"
                  % (len(probleme), " | ".join(probleme)))
    return _KL["werte"]


def kl_feld(unser_name):
    """Ein Kaspalytics-Feld holen. Fehlt es, scheitert das laut.

    Ein stiller Rueckfall auf die Vorwoche waere hier das Schlimmste, was
    passieren koennte: die Zeile stuende im Post, saehe richtig aus und
    waere eine Woche alt. Stattdessen faengt collect_auto den Fehler,
    nennt das Feld beim Namen und der Post geht nicht raus. Von Hand
    setzbar bleibt jedes dieser Felder ueber override.
    """
    name = KL_FELDER[unser_name]
    wert = kaspalytics_werte().get(name)
    if wert is None:
        raise RuntimeError("kaspalytics liefert %s nicht" % name)
    return float(wert)


def fetch_holders():
    """Die Zahl der Adressen mit nennenswertem Guthaben.

    Bis zum 21.09.2026 stand sie als Handwert in week-input.json, ohne
    geklaerte Quelle, und wurde Woche fuer Woche uebernommen. Am 22.09.
    wurde im Runner nachgesehen: der uebernommene Wert 792098 steht exakt
    in der Reihe address/count/meaningful-balance, am 06.09.
    """
    return kl_feld("holders")


SCHWELLE_100 = "distribution/kas-threshold/100+"


def fetch_ab_100(heute=None, holer=None):
    """(wert, stichtag) der Adressen ab 100 KAS aus Kaspalytics, der letzte
    abgeschlossene Tag vor heute (Ben, 01.11.2026). Die Schwelle steht im
    Pfad der Quelle, dieselbe Reihe wie im Karussell und im Cheat Sheet."""
    heute = heute or dt.datetime.now(dt.timezone.utc).date()
    d = (holer or kaspalytics.hole)(SCHWELLE_100)
    werte = kaspalytics.reihe(d, "Addresses")
    tage = {}
    for lab, w in zip(d.get("labels") or [], werte):
        if w is None:
            continue
        try:
            t = kaspalytics.stichtag(lab, "bestand")
        except ValueError:
            continue
        if t < heute:
            tage[t] = float(w)
    if not tage:
        raise RuntimeError("kaspalytics liefert keine adressen ab 100 KAS")
    t = max(tage)
    return tage[t], t.isoformat()


def collect_auto(now_ts, override, week_date=None, kein_dollar=False):
    """holt was zu holen ist. jedes feld laesst sich per override setzen."""
    v = {}
    errors = []

    def take(key, fn):
        if override.get(key) is not None:
            v[key] = float(override[key])
            print("override %s = %s" % (key, v[key]))
            return
        try:
            v[key] = fn()
        except Exception as exc:  # noqa: BLE001
            errors.append("%s (%s)" % (key, exc))

    # das wochenmittel bis samstag, siehe HASHRATE_DEF. von hand ist
    # override hashrate das wochenmittel, hashrate_vor das der woche davor
    # (ohne hashrate_vor steht die zeile ohne vergleich).
    woche = week_date or utc(now_ts).date()
    if override.get("hashrate") is not None:
        von, bis = hashrate_fenster(woche)
        v["hashrate"] = float(override["hashrate"])
        v["hashrate_von"], v["hashrate_bis"] = von.isoformat(), bis.isoformat()
        hv = override.get("hashrate_vor")
        v["hashrate_vor"] = float(hv) if hv is not None else None
        print("override hashrate = %s (wochenmittel %s bis %s)" % (v["hashrate"], von, bis))
    else:
        try:
            v.update(hashrate_woche(woche))
        except Exception as exc:  # noqa: BLE001
            errors.append("hashrate (%s)" % exc)
    take("mined_pct", lambda: fetch_supply()["mined_pct"])
    take("holders", fetch_holders)
    if override.get("holders_100kas") is not None:
        if not override.get("holders_100kas_tag"):
            errors.append("holders_100kas (override ohne holders_100kas_tag, jede zahl braucht ihren stichtag)")
        else:
            v["holders_100kas"] = float(override["holders_100kas"])
            v["holders_100kas_tag"] = str(override["holders_100kas_tag"])
    else:
        try:
            v["holders_100kas"], v["holders_100kas_tag"] = fetch_ab_100(utc(now_ts).date())
        except Exception as exc:  # noqa: BLE001
            errors.append("holders_100kas (%s)" % exc)
    take("active_addr", lambda: kl_feld("active_addr"))
    take("dormant_pct", lambda: kl_feld("dormant_pct"))
    take("exchange_kas", lambda: kl_feld("exchange_kas"))
    take("tps", lambda: kl_feld("tps"))

    # ab 28.12.2026 stehen tvl, dex und gebuehren nicht mehr im post (#154),
    # dann werden sie auch nicht geholt
    if kein_dollar:
        print("kein kurs, kein dollar (#154). tvl, dex volume und chain fees "
              "werden nicht geholt")
    else:
        tvl = {}
        if override.get("tvl_kasplex") is None or override.get("tvl_igra") is None:
            try:
                tvl = fetch_llama_tvl()
            except Exception as exc:  # noqa: BLE001
                errors.append("defillama chains (%s)" % exc)
        take("tvl_kasplex", lambda: _need(tvl, "kasplex"))
        take("tvl_igra", lambda: _need(tvl, "igra"))
        take("dex_vol", lambda: dex_fenster()[0])
        # Das Fenster davor ist KEINE Postzahl: es steht in keiner Zeile, nur in
        # der Prozentangabe, und sein Fehlen darf den Post nicht anhalten.
        if override.get("dex_vol") is None:
            try:
                v["dex_vol_vor"] = dex_fenster()[1]
            except Stop as exc:
                print("WARN das vorige dex-fenster kam nicht (%s), die zeile "
                      "bleibt ohne prozentzahl" % exc)
        take("chain_fees", lambda: _sum_overview("fees"))

    cur, nxt, nxt_ts = reward_state(now_ts)
    if override.get("block_reward") is not None:
        cur = float(override["block_reward"])
        nxt = cur * R
    v["block_reward"] = cur
    v["emission"] = cur * BPS * DAY
    v["cut_phrase"] = cut_phrase(nxt, nxt_ts, now_ts)

    if "tvl_kasplex" in v and "tvl_igra" in v:
        v["tvl_total"] = v["tvl_kasplex"] + v["tvl_igra"]
    if override.get("tvl_total") is not None and not kein_dollar:
        v["tvl_total"] = float(override["tvl_total"])

    if errors:
        raise Stop("diese werte kamen nicht, " + " | ".join(errors) +
                   ". entweder quelle pruefen oder den wert in week-input.json "
                   "unter override von hand eintragen")
    return v


# Ein Handwert fuer die Gebuehren traegt sein Messdatum als override
# "chain_fees_stand" (JJJJ-MM-TT). Ist er aelter als GEBUEHR_TAGE Tage oder
# fehlt das Datum, faellt die Zeile weg. Bis zum 25.09.2026 stand dort der
# Wert 226 vom 03.08. Woche fuer Woche mit "for the day" im Post.
GEBUEHR_TAGE = 7


def gebuehren_pruefen(v, override, woche):
    """Entfernt chain_fees aus v, wenn der Wert ein Handwert ohne Datum
    oder ein Handwert von vor GEBUEHR_TAGE Tagen oder mehr ist. Ein live
    geholter Wert bleibt. Gibt den Grund zurueck oder None."""
    if override.get("chain_fees") is None or "chain_fees" not in v:
        return None
    stand = str(override.get("chain_fees_stand") or "").strip()
    try:
        alter = (dt.date.fromisoformat(str(woche)) - dt.date.fromisoformat(stand)).days
    except ValueError:
        alter = None
    if alter is not None and 0 <= alter < GEBUEHR_TAGE:
        return None
    del v["chain_fees"]
    return ("chain fees faellt weg: handwert %s %s. ohne wert juenger als %d "
            "tage steht keine gebuehrenzeile im post"
            % (override.get("chain_fees"),
               "ohne messdatum" if alter is None else "vom %s, %d tage alt" % (stand, alter),
               GEBUEHR_TAGE))


# Das Veto aus weekly-cancel.yml. Liegt data/weekly-veto und traegt es das
# heutige Datum, postet kein automatischer Lauf. Ein Veto mit aelterem Datum
# blockiert nichts: aufgeraeumt hat es bisher weekly-guard.yml, und das ist
# seit dem 12.09.2026 abgeschaltet.
VETO_PATH = os.environ.get("WN_VETO") or os.path.join(ROOT, "data", "weekly-veto")


def veto_heute(pfad, heute):
    """Der Inhalt des Vetos, wenn es heute gilt, sonst None."""
    try:
        with open(pfad, encoding="utf-8") as fh:
            text = fh.read().strip()
    except OSError:
        return None
    return text if str(heute) in text else None


# Automatische Anstoesse. Weder ein Termin- noch ein Push-Lauf postet eine
# Woche, die nicht heute ist. Der Start von Hand (workflow_dispatch) bleibt
# frei, dafuer ist er da.
AUTO_EVENTS = ("push", "schedule")

# Montags gilt: Video 16:00, Newsletter 18:00, X-Faden 18:15 von Hand, erst
# danach Discord und Telegram. Ein automatischer Lauf postet deshalb nie vor
# 18:30 Berlin. Der Termin steht zweimal im Workflow, 16:40 und 17:40 UTC;
# in der Sommerzeit ist der erste 18:40 Berlin, in der Winterzeit der
# zweite. Der jeweils andere endet gruen ohne Post, entweder weil es zu
# frueh ist oder weil die Woche schon in der History steht.
POST_AB = "18:30"


def zu_frueh(event, uhr):
    """True, wenn ein automatischer Lauf vor POST_AB (Berlin) kaeme."""
    return event in AUTO_EVENTS and str(uhr) < POST_AB


def falsche_woche(event, week, heute):
    """Gibt die Abbruchmeldung zurueck, wenn ein automatischer Lauf eine
    Woche posten wuerde, die nicht heute ist, sonst None.

    Push: am 22. und 23.09.2026 haben zwei PR-Merges die Datei beruehrt und
    je einen echten Lauf gestartet; ohne Sprungbremse waere der Montagspost
    an einem Dienstag mit den Zahlen vom Dienstag rausgegangen.
    Termin: steht montags um 18:40 Berlin noch die alte Woche in der Datei, hat
    die Montagsroutine nicht (rechtzeitig) geliefert. Dann kein Post mit
    alter Woche, sondern ein roter Lauf, den man sieht."""
    if event not in AUTO_EVENTS:
        return None
    if str(week).strip() == str(heute).strip():
        return None
    return ("%s-lauf, aber week in data/week-input.json ist %s und heute ist "
            "%s (Berlin). kein post. entweder hat die montagsroutine die neue "
            "woche nicht eingetragen, oder der lauf kam an einem anderen tag. "
            "wenn der post trotzdem raus soll, von hand per workflow_dispatch "
            "starten" % (event, week or "leer", heute))


def jetzt_berlin():
    """(datum, uhrzeit) in Berlin als ("JJJJ-MM-TT", "HH:MM")."""
    from zoneinfo import ZoneInfo
    jetzt = dt.datetime.now(ZoneInfo("Europe/Berlin"))
    tag, uhr = jetzt.date().isoformat(), jetzt.strftime("%H:%M")
    fest_tag = os.environ.get("WN_HEUTE", "").strip()
    fest_uhr = os.environ.get("WN_UHR", "").strip()
    if fest_tag:
        dt.date.fromisoformat(fest_tag)
        tag = fest_tag
    if fest_uhr:
        dt.datetime.strptime(fest_uhr, "%H:%M")
        uhr = fest_uhr
    if fest_tag or fest_uhr:
        print("hinweis: zeit simuliert, %s %s Berlin" % (tag, uhr))
    return tag, uhr


def heute_berlin():
    return jetzt_berlin()[0]


def ops_zeile(log):
    """Die eine Zeile, die an den Ops-Kanal geht: die letzte ABBRUCH-Zeile,
    sonst die letzte Fehlerzeile, sonst die letzte Zeile ueberhaupt."""
    zeilen = [z.strip() for z in (log or "").splitlines() if z.strip()]
    for z in reversed(zeilen):
        if z.startswith("ABBRUCH"):
            return z
    for z in reversed(zeilen):
        if re.search(r"error|fehl|FAIL|Traceback|exception", z, re.I):
            return z
    return zeilen[-1] if zeilen else "kein log, der lauf ist vor dem ersten schritt gestorben"


def _log_senden(text, was, hook=None):
    """Nach #ops-log ueber scripts/ops_melden.py (Art "log", seit 28.10.2026).
    hook="" heisst im Selbsttest: nichts senden. Ein Fehler wird gedruckt,
    nicht geworfen."""
    if hook is not None and not hook:
        print("kein webhook, %s nur im job-log" % was)
        return False
    import ops_melden as om
    try:
        return om.log(text, was=was) is not None
    except Exception as exc:  # noqa: BLE001
        print("WARN %s ging nicht raus: %s" % (was, om.sauber(exc)))
        return False


def ops_vorschau(msg, hook=None):
    """Nur im Trockenlauf mit WN_OPS_VORSCHAU=1: der Discord-Text des
    Wochenposts geht nach #ops-log, damit man sieht, wie Discord ihn
    darstellt (maskierte Links, Fett, Emojis). Nie an den oeffentlichen
    Kanal."""
    return _log_senden("vorschau, trockenlauf, nicht oeffentlich\n\n" + msg, "weekly vorschau", hook)


def ops_melden(log_pfad, hook=None, lauf="", anlass=""):
    """Schickt die ops_zeile eines roten Laufs nach #ops-log. Ohne
    DISCORD_WEBHOOK_LOG steht sie nur im Job-Log, der Schritt wird davon
    nicht selbst rot."""
    try:
        with open(log_pfad, encoding="utf-8", errors="replace") as fh:
            log = fh.read()
    except OSError:
        log = ""
    zeile = ops_zeile(log)
    text = ("weekly numbers ist rot (%s)\n%s\n%s" % (anlass or "?", zeile, lauf)).strip()[:1900]
    print(text)
    _log_senden(text, "weekly rot", hook)
    return 0


def history_eintrag(week, issue, v, price=None):
    entry = {"week": week, "issue": issue}
    for k in AUTO_KEYS + MANUAL_KEYS:
        if k in v:
            entry[k] = round(float(v[k]), 6)
    if "tps" in entry:
        entry["tps_def"] = TPS_DEF
    if "hashrate" in entry:
        entry["hashrate_def"] = HASHRATE_DEF
    if "dex_vol" in entry:
        entry["dex_def"] = DEX_DEF
    if price:
        entry["price"] = price
    return entry


def main():
    dry = os.environ.get("DRY_RUN", "").strip() not in ("", "0", "false")
    force = os.environ.get("FORCE", "").strip() not in ("", "0", "false")
    show_usd = os.environ.get("SHOW_USD", "").strip() not in ("", "0", "false")

    event = os.environ.get("GITHUB_EVENT_NAME", "")
    history = load_json(HISTORY_PATH, default=[])
    peek = str(load_json(INPUT_PATH).get("week", "")).strip()
    heute, uhr = jetzt_berlin()
    # vor 18:30 Berlin postet kein automatischer lauf, siehe POST_AB. das ist
    # kein fehler: im winter feuert der erste termin um 17:40 Berlin und
    # endet hier gruen, der zweite um 18:40 postet.
    if zu_frueh(event, uhr):
        print("%s-lauf um %s Berlin, vor %s. kein post, der montagstermin um "
              "18:40 Berlin postet" % (event, uhr, POST_AB))
        return 0
    # das veto von heute gilt fuer termin und push
    if event in AUTO_EVENTS:
        veto = veto_heute(VETO_PATH, heute)
        if veto:
            print("%s-lauf, aber heute liegt ein veto, kein post. %s" % (event, veto))
            return 0
    # der montagstermin prueft die woche VOR der dublettenpruefung. sonst
    # liefe er gruen durch, wenn die routine nicht geliefert hat und noch
    # die schon gepostete woche in der datei steht, und niemand merkt es.
    if event == "schedule":
        falsch = falsche_woche(event, peek, heute)
        if falsch:
            raise Stop(falsch)
    # dublettenpruefung. so laeuft ein merge, der die datei nach dem post
    # noch einmal beruehrt, gruen durch.
    if any(h.get("week") == peek for h in history) and not force:
        print("woche %s steht schon in der history. nichts gepostet. "
              "mit FORCE=1 starten wenn das absicht ist" % peek)
        return 0
    falsch = falsche_woche(event, peek, heute)
    if falsch:
        raise Stop(falsch)

    inp = read_input()
    now_ts = time.time()
    kein_dollar = ohne_dollar(inp["date"])
    if kein_dollar and show_usd:
        print("SHOW_USD gilt ab der ausgabe vom 28.12.2026 nicht mehr (#154), "
              "kein kurs, kein dollar")
        show_usd = False
    v = collect_auto(now_ts, inp["override"], week_date=inp["date"],
                     kein_dollar=kein_dollar)
    grund = gebuehren_pruefen(v, inp["override"], inp["week"])
    if grund:
        print(grund)
    v.update(inp["manual"])
    prev = previous_entry(history, inp["week"])

    bereich_pruefen({k: v.get(k) for k in WERTEBEREICH if k in v})
    check_jumps(v, prev, force=force)

    price = fetch_price() if show_usd else None  # Regel 8, nur bei bedarf
    issue = issue_number(inp["date"], inp["issue"])
    def baue(read, quelle="discord"):
        return build_message(v, prev, issue, inp["date"], read,
                             price=price, show_usd=show_usd, quelle=quelle)
    read_roh, weg_kurs = inp["read"], []
    if kein_dollar:
        read_roh, weg_kurs = read_ohne_kurs(read_roh)
    vorher = len(baue(read_roh))
    msg, read, weg = kuerzen(baue, read_roh)
    # telegram bekommt denselben, gegebenenfalls gekuerzten lesetext
    msg_tg = baue(read, quelle="tg")
    assert_punctuation(msg)
    assert_punctuation(msg_tg)
    if kein_dollar:
        kursregel_pruefen(msg, msg_tg)
    stufe_pruefen(msg, msg_tg, now=dt.datetime.now(dt.timezone.utc).date())
    print(msg)
    print("---- %d zeichen ----" % len(msg))

    if dry and os.environ.get("WN_OPS_VORSCHAU", "").strip() == "1":
        ops_vorschau(msg)
    post_discord(msg, dry=dry, msg_tg=msg_tg)
    kurs_melden(weg_kurs, dry=dry, ohne_read=not read)
    kuerzung_melden(weg, vorher, len(msg), dry=dry, ohne_read=not read)

    if not dry:
        entry = history_eintrag(inp["week"], issue, v, price)
        history = [h for h in history if h.get("week") != inp["week"]]
        history.append(entry)
        history.sort(key=lambda h: h["week"])
        with open(HISTORY_PATH, "w", encoding="utf-8") as fh:
            json.dump(history, fh, indent=2)
            fh.write("\n")
        print("history fortgeschrieben, %d wochen" % len(history))
        if os.environ.get("GITHUB_ACTIONS") == "true":
            history_sichern(inp["week"])
    return 0


# HISTORY SOFORT SICHERN (Ben, 17.11.2026). Am 9.11. und am 16.11. ging der
# Wochenpost raus, aber der Push der history scheiterte: takt-uhrwerk pusht
# taeglich um 18:40 Berlin, in derselben Minute wie takt-weeklynumbers am
# Montag, und der Schritt im Workflow hat nur einen Versuch (lauf 42666853629
# "cannot lock ref", lauf 43920758686 "fetch first"). Ohne die Woche in der
# history fehlt dem Karussell am Samstag die Montagsausgabe (14.11.), und die
# Dublettenbremse kennt die Woche nicht. Deshalb committet und pusht das
# Skript die history selbst, mit Wiederholung. Der Schritt "history
# zurueckschreiben" im Workflow findet danach nichts mehr und endet gruen.
PUSH_WARTEN = (5, 10, 20, 40)          # sekunden vor dem 2. bis 5. versuch

# BOT-IDENTITAET FUER JEDEN GIT-AUFRUF (Ben, 03.12.2026). Am 23.11. und 30.11.
# trug nur der commit die Identitaet (-c user.name/-c user.email). Rueckte
# main zwischen Commit und Push weiter, schrieb git pull --rebase den Commit
# neu und brauchte einen Committer, den der Runner nicht hat ("empty ident
# name"). Das Rebase blieb halb stehen, jeder weitere Versuch endete mit
# "Please commit or stash them", die Woche fehlte in der history und das
# Karussell am Montag 19:00 hatte keine Montagsausgabe (Bericht 03.12.2026).
# Jetzt laeuft jeder git-Aufruf mit GIT_AUTHOR_* und GIT_COMMITTER_* im
# Prozess, der Pull mit --autostash, und ein gescheiterter Pull raeumt mit
# git rebase --abort auf, bevor der naechste Versuch kommt.
BOT_NAME = "kaspa pulse bot"
BOT_EMAIL = "actions@github.com"


def _git(*args, root=None):
    import subprocess
    env = dict(os.environ, GIT_AUTHOR_NAME=BOT_NAME, GIT_AUTHOR_EMAIL=BOT_EMAIL,
               GIT_COMMITTER_NAME=BOT_NAME, GIT_COMMITTER_EMAIL=BOT_EMAIL)
    r = subprocess.run(["git", "-C", root or ROOT] + list(args),
                       capture_output=True, text=True, env=env)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def _letzte(out):
    return out.strip().splitlines()[-1] if out.strip() else "ohne ausgabe"


def history_sichern(week, warten=None, root=None, pfad=None, nach_commit=None):
    """Commit und Push von data/weekly-history.json, bis zu fuenf Versuche.
    Gibt die Zahl der Versuche zurueck, sonst Stop mit klarer Meldung: der
    Post ist dann schon draussen, nur die history fehlt. root, pfad und
    nach_commit sind fuer den Selbsttest mit einem Wegwerf-Repo."""
    warten = warten if warten is not None else time.sleep
    root = root or ROOT
    rel = os.path.relpath(pfad or HISTORY_PATH, root)
    rc, _ = _git("diff", "--quiet", "--", rel, root=root)
    if rc == 0:
        print("history ohne aenderung, nichts zu pushen")
        return 0
    _git("add", rel, root=root)
    rc, out = _git("commit", "-m", "weekly numbers, woche %s fortgeschrieben" % week, "--", rel,
                   root=root)
    if rc != 0:
        raise Stop("history nicht committet, der post ist raus. %s" % out.strip()[-200:])
    if nach_commit:
        nach_commit()
    letzter = ""
    for n in range(len(PUSH_WARTEN) + 1):
        if n:
            warten(PUSH_WARTEN[n - 1])
        rc, out = _git("pull", "--rebase", "--autostash", "origin", "main", root=root)
        if rc != 0:
            # ein halbes Rebase blockiert sonst jeden weiteren Versuch
            _git("rebase", "--abort", root=root)
        else:
            rc, out = _git("push", "origin", "HEAD:main", root=root)
            if rc == 0:
                print("history gepusht, versuch %d" % (n + 1))
                return n + 1
        letzter = _letzte(out)
        print("history push versuch %d abgelehnt, %s" % (n + 1, letzter))
    raise Stop("history nach %d versuchen nicht gepusht, der post ist raus. woche %s fehlt in "
               "data/weekly-history.json, das karussell am montag hat dann keine montagsausgabe. "
               "zuletzt %s" % (len(PUSH_WARTEN) + 1, week, letzter))


def history_repo_tests(tmp):
    """Selbsttest von history_sichern gegen echte git-Repos in tmp. Gibt
    (name, ok, meldung) zurueck. Die Umgebung wird danach wiederhergestellt."""
    import contextlib
    import io
    import subprocess
    erg = []
    alt = dict(os.environ)
    basis = os.path.join(tmp, "gitprobe")
    os.makedirs(basis, exist_ok=True)
    os.environ.update(HOME=basis, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME",
              "GIT_COMMITTER_EMAIL", "EMAIL", "GIT_DIR", "GIT_WORK_TREE"):
        os.environ.pop(k, None)
    fremd = ["-c", "user.name=anderer bot", "-c", "user.email=bot@example.invalid"]

    def g(cwd, *args):
        return subprocess.run(["git", "-C", cwd] + list(args), capture_output=True, text=True)

    def schreibe(pfad, text):
        with open(pfad, "w", encoding="utf-8") as fh:
            fh.write(text)

    def aufbau(fall):
        d = os.path.join(basis, fall)
        origin, a, b = (os.path.join(d, x) for x in ("origin.git", "a", "b"))
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", origin], capture_output=True)
        subprocess.run(["git", "clone", "-q", origin, a], capture_output=True)
        os.makedirs(os.path.join(a, "data"))
        schreibe(os.path.join(a, "data", "weekly-history.json"), "[]\n")
        schreibe(os.path.join(a, "index.html"), "alt\n")
        g(a, "add", ".")
        g(a, *fremd, "commit", "-qm", "start")
        g(a, "push", "-q", "origin", "HEAD:main")
        subprocess.run(["git", "clone", "-q", origin, b], capture_output=True)
        g(a, "config", "user.useConfigOnly", "true")
        return origin, a, b

    def anderer_bot(b, datei, text):
        def schieben():
            schreibe(os.path.join(b, datei), text)
            g(b, "add", ".")
            g(b, *fremd, "commit", "-qm", "anderer bot")
            g(b, "push", "-q", "origin", "HEAD:main")
        return schieben

    def halbes_rebase(a):
        gd = os.path.join(a, ".git")
        return os.path.isdir(os.path.join(gd, "rebase-merge")) or os.path.isdir(os.path.join(gd, "rebase-apply"))

    try:
        # a) main rueckt weiter, dazu eine andere geaenderte Datei im Baum
        origin, a, b = aufbau("weiter")
        hp = os.path.join(a, "data", "weekly-history.json")
        schreibe(hp, '[{"week": "2026-12-07"}]\n')
        schreibe(os.path.join(a, "index.html"), "neu, nicht committet\n")
        pausen = []
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                n = history_sichern("2026-12-07", warten=pausen.append, root=a, pfad=hp,
                                    nach_commit=anderer_bot(b, "uhrwerk.txt", "x\n"))
        except Stop as exc:
            n = "Stop: %s" % str(exc)[-90:]
        log = g(origin, "log", "--format=%s|%cn", "main").stdout.splitlines()
        stand = g(origin, "show", "main:data/weekly-history.json").stdout
        erg.append(("main rueckt zwischen commit und push weiter, push klappt im 1. versuch",
                    n == 1 and pausen == [], (n, pausen)))
        erg.append(("auf main liegen der fremde commit und die history, committer ist der bot",
                    len(log) == 3 and log[0] == "weekly numbers, woche 2026-12-07 fortgeschrieben|"
                    + BOT_NAME and log[1].startswith("anderer bot") and "2026-12-07" in stand, log))
        erg.append(("autostash laesst die andere aenderung im baum stehen",
                    open(os.path.join(a, "index.html"), encoding="utf-8").read() == "neu, nicht committet\n"
                    and g(a, "status", "--porcelain").stdout.strip() == "M index.html"
                    and not halbes_rebase(a), g(a, "status", "--porcelain").stdout))

        # b) konflikt in der history selbst: fuenf versuche, kein halbes rebase
        origin, a, b = aufbau("konflikt")
        hp = os.path.join(a, "data", "weekly-history.json")
        schreibe(hp, '[{"week": "a"}]\n')
        pausen = []
        puffer = io.StringIO()
        meldung = ""
        try:
            with contextlib.redirect_stdout(puffer):
                history_sichern("2026-12-07", warten=pausen.append, root=a, pfad=hp,
                                nach_commit=anderer_bot(b, "data/weekly-history.json", '[{"week": "b"}]\n'))
        except Stop as exc:
            meldung = str(exc)
        versuche = [z for z in puffer.getvalue().splitlines() if z.startswith("history push versuch")]
        erg.append(("konflikt in der history meldet klar, post ist raus, history fehlt",
                    "nicht gepusht" in meldung and "post ist raus" in meldung
                    and pausen == list(PUSH_WARTEN) and len(versuche) == 5, meldung[:120]))
        erg.append(("nach rebase --abort kein halbes rebase, kein \"commit or stash\"",
                    not halbes_rebase(a) and not any("commit or stash" in z for z in versuche)
                    and g(a, "status", "--porcelain").stdout.strip() == "", versuche[-1:]))

        # c) nichts geaendert, nichts gepusht
        origin, a, b = aufbau("leer")
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                n = history_sichern("2026-12-07", warten=pausen.append, root=a,
                                    pfad=os.path.join(a, "data", "weekly-history.json"))
        except Stop as exc:
            n = "Stop: %s" % str(exc)[-90:]
        erg.append(("ohne aenderung kein commit und kein push",
                    n == 0 and len(g(origin, "log", "--format=%s", "main").stdout.splitlines()) == 1, n))
    finally:
        os.environ.clear()
        os.environ.update(alt)
    return erg


# ---------------------------------------------------------------- selftest --

GOLD_PREV = {
    "week": "2026-07-27",
    "hashrate": 262.3,
    "block_reward": 2.44997148,
    "mined_pct": 96.15,
    "tvl_total": 1962470.0,
    "dex_vol": 133009.0,
    "chain_fees": 305.0,
    "active_addr": 7950,
    "tps": 0.75,
    "holders": 735960,
    "dormant_pct": 50.47,
    "exchange_kas": 3941512619.0,
}

GOLD_NOW = {
    # seit 15.12.2026 ist die hashrate das wochenmittel bis samstag, der
    # vergleich das mittel der woche davor (am 03.08. die lesung 262.3)
    "hashrate": 342.5,
    "hashrate_von": "2026-07-26",
    "hashrate_bis": "2026-08-01",
    "hashrate_vor": 262.3,
    "block_reward": 2.44997148,
    "emission": 2.44997148 * BPS * DAY,
    "mined_pct": 96.21,
    "tvl_kasplex": 342947.0,
    "tvl_igra": 1490000.0,
    "tvl_total": 1832947.0,
    "dex_vol": 109200.0,
    "chain_fees": 226.0,
    "active_addr": 13940,
    "tps": 0.91,
    "holders": 747603,
    "holders_100kas": 295772.0,
    "holders_100kas_tag": "2026-10-25",
    "dormant_pct": 50.60,
    "exchange_kas": 3854799342.0,
}

GOLD_READ = ("more machines joined the network than at any point this quarter, "
             "and the reward per machine drops on wednesday. miners are paying "
             "more to earn less. that is a bet on later, not on today.")

GOLD_MSG = "\n".join([
    "\U0001f4ca **kaspa pulse, week 4 numbers**",
    "august 3",
    "",
    "⛏️ **mining**",
    # REIHENBRUCH 15.12.2026 (Ben). Im Post vom 03.08. stand hier
    #   "hashrate **342.5 PH/s** \U0001f7e2 up 30.6% this week"
    # eine einzelne Lesung gegen die einzelne Lesung der Vorwoche. Seit dem
    # 15.12. steht das Wochenmittel bis Samstag in der Zeile, mit Zeitraum,
    # Vergleich gegen die sieben Tage davor und Quelle, wie im Newsletter.
    "hashrate **342.50 PH/s** average 26 jul to 1 aug \U0001f7e2 up 30.58% on the week before"
    " · source kaspa rest api, one reading a day",
    # seit 19.11.2026 die stufe als schaetzung, sonst zeichengleich wie am 03.08.
    "block reward **2.45 KAS** \U0001f53b cut to 2.312 around 5 aug, estimate",
    "emission **2,116,775 KAS** per day",
    "",
    "\U0001f310 **network** · source kaspalytics",
    "active addresses **13,940** per day",
    "tps **0.91** \U0001f7e2 up 21.3%",
    # seit 01.11.2026 die adressen ab 100 KAS mit stichtag (Ben)
    "addresses with 100 KAS or more **295,772** as of 25 oct 2026",
    "",
    "\U0001f9f1 **layer 2**",
    "total tvl **$1.83M** \U0001f534 down 6.6%",
    "kasplex **$343K** and igra **$1.49M**",
    # REIHENBRUCH 19.10.2026. Im Post vom 03.08. stand hier
    #   "dex volume **$109K** \U0001f534 down 17.9%"
    # Die Zahl war ein Tageswert und die Prozentangabe verglich zwei
    # einzelne Tage. Seit dem 19.10. steht ein Siebentagefenster in der
    # Zeile; die Prozentzahl kommt aus total14dto7d, und das hatte der Lauf
    # vom 03.08. nicht gespeichert. Der Goldtest reproduziert den Post
    # deshalb mit der NEUEN Zeile - bis auf sie ist er unveraendert.
    "dex volume, 7 days **$109K**",
    "chain fees **$226** for the day",
    "",
    "\U0001fa99 **supply**",
    "**96.21%** of all KAS already mined",
    # seit 16.10.2026 bewusst geaendert: kaspalytics-zeilen nennen ihre quelle
    "**50.6%** has not moved in over a year · source kaspalytics ⚪ unchanged",
    "exchange balances **3.85B KAS** \U0001f7e2 down 2.2% · source kaspalytics",
    "",
    "\U0001f4a1 **the read**",
    GOLD_READ,
    "",
    "\U0001f517 full dashboard kaspapulse.com",
    # seit 25.09.2026 bewusst geaendert: die anmeldezeile in discord ist ein
    # maskierter link. der goldpost vom 03.08. trug noch die sichtbare url.
    "\U0001f4ec [free cheat sheet plus these numbers by email every monday]"
    "(<https://kaspapulse.com/discord>)",
])


# DIE WOCHE VOM 14.12.2026, fuer die Selbsttests zur Laenge und zur
# Hashrate (Ben, 15.12.2026). Die Tageslesungen aus
# data/number-of-day-log.json vom 29.11. bis 14.12.2026, gerundet auf vier
# Stellen, der Lesetext so, wie er im Lauf 49350532034 stand (1,263
# Zeichen, der Post kam auf 2,114).
LOG_1412 = [{"date": "2026-11-%02d" % (29 + i), "hashrate": w}
            for i, w in enumerate((323.2439, 300.9238))] + \
           [{"date": "2026-12-%02d" % (1 + i), "hashrate": w}
            for i, w in enumerate((303.12, 299.0998, 285.9146, 271.4144, 280.3473,
                                   274.3233, 259.2328, 220.1477, 222.0388, 231.3751,
                                   227.3921, 222.5317, 212.2631, 229.0021))]
READ_1412 = ('on saturday 12 december 2026 the largest known wallet sent out all 1,5'
             '85,601,887 kas within one second, and 18 minutes later 1,591,075,403 k'
             'as reached one address in one transfer, counted by us from the kaspa r'
             'est api. that address held 1,591,076,403 kas on 12 december, 5.71% of '
             "the 27,856,017,599 kas in circulation, source kaspa rest api. kaspa's "
             'hashrate averaged 236.72 PH/s from 6 to 12 december, 19.72% below the '
             '294.87 PH/s of 29 november to 5 december, source kaspa rest api. the c'
             'hain carried 0.88 standard transactions per second in the 7 day averag'
             'e from 7 to 13 december, about 76,032 a day, source kaspalytics. 2,599'
             ' addresses held a KCC-20 token on saturday 12 december at noon utc, 92'
             ' more than the 2,507 of 5 december, in our own node count. kaspa close'
             'd saturday 12 december at $0.02227, 0.49% lower than the $0.02238 clos'
             'e of 5 december, 31.86% below the 50 week average and 27.02% below the'
             ' 21 week average on 12 december, the lowest weekly close of the 107 we'
             'eks in our kraken series since 24 november 2024. the 50 week line sits'
             ' at $0.032684 and the 21 week line at $0.030517, source kraken, week t'
             'o 12 december. the block reward stepped down 5.61% on saturday 5 decem'
             'ber to 1.8354 kas, and the next step comes around 4 january, an estima'
             'te.')


# Der Lesetext vom 21.12.2026 (letzte Ausgabe vor #154), fuer die Selbsttests
# zur Kursregel. Sein letzter Satz nennt den Schluss bei Kraken in Dollar.
READ_2112 = ('8,143,695.58 kas were paid in fees on kaspa in the 30 days from 20 nov'
             'ember to 19 december 2026, source kaspalytics, against 96,123.43 kas i'
             'n the 30 days to 12 december 2026. the 30 day total grew by at least 5'
             ',445,883 kas on 16 december 2026 alone, source kaspalytics, and on kas'
             "pa every fee goes to the miners. kaspa's hashrate averaged 225.44 PH/s"
             ' from 13 to 19 december, 4.76% below the 236.72 PH/s of 6 to 12 decemb'
             'er, source kaspa rest api, the lowest weekly average of the 16 full we'
             'eks in our daily log, which starts on 13 august 2026. kaspa closed sat'
             'urday 19 december at $0.02242, 30.41% below the 50 week average and 24'
             '.72% below the 21 week average, source kraken.')


def run_selftest():
    import calendar
    import tempfile

    fails = []

    def ok(name, cond, detail=""):
        print(("  ok   " if cond else "  FAIL ") + name +
              ("" if cond else "  " + str(detail)))
        if not cond:
            fails.append(name)

    def raises(name, fn):
        try:
            fn()
        except Stop as exc:
            print("  ok   %s (%s)" % (name, str(exc)[:60]))
            return
        print("  FAIL " + name + "  kein abbruch, obwohl erwartet")
        fails.append(name)

    print("selftest weekly_numbers")

    # 1 geldformat
    ok("fmt_money 1832947", fmt_money(1832947) == "$1.83M", fmt_money(1832947))
    ok("fmt_money 342947", fmt_money(342947) == "$343K", fmt_money(342947))
    ok("fmt_money 109200", fmt_money(109200) == "$109K", fmt_money(109200))
    ok("fmt_money 19600", fmt_money(19600) == "$19.6K", fmt_money(19600))
    ok("fmt_money 226", fmt_money(226) == "$226", fmt_money(226))

    # 2 kas format
    ok("fmt_kas 3.85B", fmt_kas(3854799342) == "3.85B KAS", fmt_kas(3854799342))
    ok("fmt_kas 11.65M", fmt_kas(11654139) == "11.65M KAS", fmt_kas(11654139))

    # 3 reward anker rollt auf den bekannten cut
    ts = calendar.timegm((2026, 8, 3, 12, 0, 0))
    cur, nxt, nxt_ts = reward_state(ts)
    ok("reward jetzt 2.44997148", abs(cur - 2.44997148) < 1e-8, cur)
    ok("reward danach 2.312", "%.3f" % nxt == "2.312", nxt)
    ok("cut am 5.8.2026 06.15 utc",
       utc(nxt_ts).strftime("%Y-%m-%d %H.%M") == "2026-08-05 06.15",
       utc(nxt_ts))
    ok("cut satz als schaetzung", cut_phrase(nxt, nxt_ts, ts) ==
       "cut to 2.312 around 5 aug, estimate", cut_phrase(nxt, nxt_ts, ts))

    # 4 weit entfernter cut, dieselbe form
    far = calendar.timegm((2026, 7, 6, 12, 0, 0))
    c2, n2, t2 = reward_state(far)
    ok("ferner cut, dieselbe form", cut_phrase(n2, t2, far) == "cut to 2.312 around 5 aug, estimate",
       cut_phrase(n2, t2, far))

    # 4b der fall vom 16.11.2026 (Ben, 19.11.): "cut to 1.835 on december 5, 00.15 utc"
    import stufe_schaetzung
    nov = calendar.timegm((2026, 11, 16, 17, 40, 0))
    c3, n3, t3 = reward_state(nov)
    cp = cut_phrase(n3, t3, nov)
    ok("cut 16.11. around 5 dec, estimate, ohne uhrzeit", cp == "cut to 1.835 around 5 dec, estimate", cp)
    zeile = "block reward **%.2f KAS** \U0001f53b %s" % (c3, cp)
    ok("stufe_schaetzung findet nichts in der reward-zeile",
       stufe_schaetzung.verstoesse(zeile, dt.date(2026, 11, 16)) == []
       and bool(stufe_schaetzung.verstoesse("block reward **1.94 KAS** cut to 1.835 on december 5, 00.15 utc",
                                            dt.date(2026, 11, 16))),
       stufe_schaetzung.verstoesse(zeile, dt.date(2026, 11, 16)))
    try:
        stufe_pruefen("block reward **1.94 KAS** cut to 1.835 on december 5, 00.15 utc",
                      now=dt.date(2026, 11, 16))
        halt = False
    except Stop:
        halt = True
    ok("der alte satz haelt den post an", halt)

    # 5 richtung der farbe
    ok("boersenbestand runter ist gruen",
       delta("exchange_kas", 90.0, 100.0)[0] == "\U0001f7e2")
    ok("tvl runter ist rot", delta("tvl_total", 90.0, 100.0)[0] == "\U0001f534")
    ok("hashrate hoch ist gruen", delta("hashrate", 110.0, 100.0)[0] == "\U0001f7e2")
    ok("hashrate runter ist rot", delta("hashrate", 90.0, 100.0)[0] == "\U0001f534")
    ok("kleine bewegung ist unchanged",
       delta("holders", 100.4, 100.0) == ("⚪", "unchanged"))
    ok("ohne vorwoche kein kreis", delta("hashrate", 100.0, None) == (None, None))

    # 6 die harte probe, der post vom 03.08. zeichen fuer zeichen
    v = dict(GOLD_NOW)
    v["cut_phrase"] = cut_phrase(nxt, nxt_ts, ts)
    # der goldpost vom 03.08. ist ganz nach der alten tps-definition
    # gemessen, jetzt und vorwoche, also vergleicht er tps
    msg = build_message(v, GOLD_PREV, 4, dt.date(2026, 8, 3), GOLD_READ,
                        tps_def=None)
    if msg != GOLD_MSG:
        for a, b in zip(msg.split("\n"), GOLD_MSG.split("\n")):
            if a != b:
                print("      ist  %r" % a)
                print("      soll %r" % b)
    ok("post vom 03.08. reproduziert, dex-zeile in der neuen fassung",
       msg == GOLD_MSG)
    # 6a-bis DAS DEX-FENSTER (Ben, 19.10.2026, Weg 3)
    check_dex = dict(v)
    check_dex["dex_vol_vor"] = 612803.0
    m_dex = build_message(dict(check_dex, dex_vol=260413.0), GOLD_PREV, 4,
                          dt.date(2026, 8, 3), GOLD_READ, tps_def=None)
    zeile = [z for z in m_dex.split("\n") if z.startswith("dex volume")][0]
    ok("die zeile sagt sieben tage", zeile.startswith("dex volume, 7 days"), zeile)
    ok("und vergleicht gegen das fenster davor, nicht gegen die vorwoche",
       "down 57.5%" in zeile, zeile)
    m_ohne_vor = build_message(dict(v, dex_vol=260413.0), GOLD_PREV, 4,
                               dt.date(2026, 8, 3), GOLD_READ, tps_def=None)
    z_ohne = [z for z in m_ohne_vor.split("\n") if z.startswith("dex volume")][0]
    ok("fehlt das fenster davor, steht keine prozentzahl da",
       z_ohne == "dex volume, 7 days **$260K**", z_ohne)
    # Die Sprungbremse vergleicht nicht ueber den Reihenbruch.
    alt_def = {"dex_vol": 4448.0}                      # ohne dex_def = alt
    neu_def = {"dex_vol": 4448.0, "dex_def": DEX_DEF}
    check_jumps({"dex_vol": 260413.0}, alt_def)
    ok("ueber den reihenbruch wird nicht verglichen", True)
    raises("in derselben definition schlaegt die bremse weiter an",
           lambda: check_jumps({"dex_vol": 260413.0}, neu_def))
    ok("die history-zeile traegt die definition",
       history_eintrag("2026-10-19", 15, {"dex_vol": 260413.0}).get("dex_def"),
       DEX_DEF)
    ok("prozent als %, nie percent (regel 19.10.2026)",
       "percent" not in msg and "**50.6%** has not moved" in msg
       and "up 21.3%" in msg, msg)
    ok("laenge unter dem discord limit", len(msg) <= LAENGE_MAX, len(msg))

    # 6b quellen (Ben 16.10.2026): kaspalytics-reihen nennen ihre quelle
    ok("netzwerk-kopf nennt kaspalytics", "**network** · source kaspalytics" in msg)
    ok("read mit covenant-zahl bekommt die quelle",
       read_mit_quelle("covenant transactions came to 219 a day against 245.")
       == "covenant transactions came to 219 a day against 245. covenant figures source kaspalytics.")
    ok("read mit mehreren reihen nennt alle",
       read_mit_quelle("covenant transactions at 219, active addresses at 5,553.").endswith(
           "covenant and address figures source kaspalytics."))
    ok("read, der kaspalytics schon nennt, bleibt", read_mit_quelle(
        "covenant transactions at 219, source kaspalytics.") == "covenant transactions at 219, source kaspalytics.")
    ok("read ohne kaspalytics-reihe bleibt", read_mit_quelle(GOLD_READ) == GOLD_READ)
    ok("entity x adresse ist keine kaspalytics-reihe", read_mit_quelle(
        "the address the explorer calls entity x took in 4.77M KAS.") == "the address the explorer calls entity x took in 4.77M KAS.")
    assert_punctuation(read_mit_quelle("throughput read 0.78 accepted transactions per second, "
                                       "covenant transactions came to 219 a day."))
    print("  ok   schreibregel mit quellenzeile eingehalten")

    # 7 schreibregel
    assert_punctuation(msg)
    print("  ok   schreibregel im goldpost eingehalten")
    raises("doppelpunkt wird abgefangen",
           lambda: assert_punctuation("the read: numbers"))
    raises("gedankenstrich wird abgefangen",
           lambda: assert_punctuation("hashrate — up"))
    raises("pfeil wird abgefangen",
           lambda: assert_punctuation("2.45 → 2.31"))
    raises("bought wird abgefangen",
           lambda: assert_punctuation("the largest address bought more"))
    raises("sold wird abgefangen, auch verneint",
           lambda: assert_punctuation("the coins were not sold"))
    ok("eingang ohne kaufwort geht durch",
       not wortregel("the address took in 4.77M KAS in deposits"))

    # 8 plausibilitaetsfenster
    raises("absurde hashrate stoppt",
           lambda: bereich_pruefen({"hashrate": 999999.0}))
    raises("dormant ueber 100 stoppt",
           lambda: bereich_pruefen({"dormant_pct": 140.0}))
    bereich_pruefen({k: GOLD_NOW[k] for k in GOLD_NOW if k in WERTEBEREICH})
    print("  ok   echte werte liegen im fenster")

    # 9 sprungbremse
    check_jumps(GOLD_NOW, GOLD_PREV)
    print("  ok   echte woche passiert die sprungbremse")
    raises("verdreifachte hashrate stoppt",
           lambda: check_jumps({"hashrate": 900.0}, GOLD_PREV))
    check_jumps({"hashrate": 900.0}, GOLD_PREV, force=True)
    print("  ok   FORCE laesst den sprung durch")

    # 10 ausgabennummer
    ok("issue 03.08. ist 4", issue_number(dt.date(2026, 8, 3)) == 4)
    ok("issue 10.08. ist 5", issue_number(dt.date(2026, 8, 10)) == 5)
    ok("issue 07.09. ist 9", issue_number(dt.date(2026, 9, 7)) == 9)
    ok("issue laesst sich ueberschreiben",
       issue_number(dt.date(2026, 8, 10), 12) == 12)

    # 11 vorwoche finden
    hist = [{"week": "2026-07-20"}, {"week": "2026-07-27"}, {"week": "2026-08-03"}]
    ok("vorwoche ist die letzte davor",
       previous_entry(hist, "2026-08-03")["week"] == "2026-07-27")
    ok("erste woche hat keine vorwoche",
       previous_entry(hist, "2026-07-13") is None)

    # 12 eingabedatei
    tmp = tempfile.mkdtemp()

    def write_input(obj):
        p = os.path.join(tmp, "week-input.json")
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(obj, fh)
        return p

    good = {
        "week": "2026-08-10",
        "manual": {"active_addr": 14000, "tps": 0.95, "holders": 748000,
                   "dormant_pct": 50.5, "exchange_kas": 3800000000},
        "read": GOLD_READ,
    }
    got = read_input(write_input(good))
    ok("eingabedatei wird gelesen", got["week"] == "2026-08-10")
    # die pruefung "fehlende handzahl stoppt" ist am 23.09.2026 entfallen,
    # weil es keine pflicht-handzahl mehr gibt. was den lauf jetzt noch
    # stoppt, steht weiter unten: ein fehlender read und ein datum im
    # falschen format.

    # seit dem 23.09.2026 ist KEIN feld mehr handwert. eine eingabedatei
    # ohne manual-block muss durchlaufen, und was dort stehengeblieben
    # ist, darf nicht mehr in den post wandern: sonst haette die
    # umstellung nichts geaendert und niemandem waere es aufgefallen.
    ohne = json.loads(json.dumps(good))
    del ohne["manual"]
    got2 = read_input(write_input(ohne))
    ok("eingabedatei ohne handwerte laeuft durch", got2["week"] == "2026-08-10")
    ok("handwerte sind leer", got2["manual"] == {})
    ok("MANUAL_KEYS ist leer", MANUAL_KEYS == [])
    for feld in ("holders", "active_addr", "dormant_pct", "exchange_kas", "tps"):
        ok("%s ist ein automatisches feld" % feld,
           feld in AUTO_KEYS and feld not in MANUAL_KEYS)
    mit = read_input(write_input(good))
    ok("stehengebliebene handwerte werden ignoriert", mit["manual"] == {})

    # Ein Stub, der an der LAUFENDEN Woche haengt. Der feste Stub in
    # kaspalytics.py liegt im August 2026; collect_auto rechnet aber gegen
    # das heutige Datum, und dann faellt tps aus, weil sein Siebentagefenster
    # leer bleibt. Ein Test, der aus dem falschen Grund rot wird, ist so
    # wenig wert wie einer, der aus dem falschen Grund gruen wird.
    def stub_diese_woche(pfad):
        anker = kaspalytics.wochenanker(dt.datetime.now(dt.timezone.utc).date())
        tage = [anker - dt.timedelta(days=n) for n in range(12, 0, -1)]
        fluss = [t.strftime("%Y-%m-%dT00:00:00.000Z") for t in tage]
        # bestaende mit echtem mitternachtsschlupf, abwechselnd
        bestand = [(t.strftime("%Y-%m-%dT23:59:59.400Z") if i % 2 == 0
                    else (t + dt.timedelta(days=1)).strftime("%Y-%m-%dT00:00:02.100Z"))
                   for i, t in enumerate(tage)]
        n = len(tage)
        if pfad.startswith("transactions/accepted/addresses"):
            return {"labels": fluss, "datasets": [
                {"label": "Addresses", "data": [7000 + i for i in range(n)]}]}
        if pfad.startswith("transactions/accepted/count"):
            return {"labels": fluss, "datasets": [
                {"label": "Standard", "data": [86400] * n},
                {"label": "Coinbase", "data": [120000] * n}]}
        if pfad.startswith("address/count"):
            return {"labels": bestand, "datasets": [
                {"label": "Addresses", "data": [790000 + i for i in range(n)]}]}
        if pfad.startswith("supply/inactive"):
            return {"labels": bestand, "datasets": [
                {"label": "CSPERCENT", "data": [50.5 + i / 100.0 for i in range(n)]}]}
        if pfad == SCHWELLE_100:
            return {"labels": bestand, "datasets": [
                {"label": "Addresses", "data": [295000 + i for i in range(n)]}]}
        if pfad.startswith("supply/exchange-holdings"):
            return {"labels": bestand, "datasets": [
                {"label": "Balance", "data": [3.8e9 + i for i in range(n)]}]}
        if pfad.startswith("covenants/transactions"):
            return {"labels": fluss, "datasets": [
                {"label": "Transactions", "data": [500 + i for i in range(n)]}]}
        raise RuntimeError("unbekannter pfad im wochenstub, %s" % pfad)

    # der weg, auf dem die fuenf zahlen jetzt kommen. gestubbt wird der
    # echte stub aus kaspalytics.py, damit hier nicht eine zweite,
    # abweichende vorstellung von den reihen entsteht.
    echte_hole = kaspalytics.hole
    try:
        kaspalytics.hole = kaspalytics._stub
        kaspalytics_reset()
        heute = dt.date(2026, 8, 18)
        soll, _, _ = kaspalytics.sammle(heute=heute, holer=kaspalytics._stub)
        kaspalytics_reset()
        _KL["werte"], _KL["tage"], _KL["probleme"] = soll, {}, []
        ok("holders kommt aus der adressreihe", fetch_holders() == 789500.0)
        ok("active_addr kommt aus der eigenen reihe",
           kl_feld("active_addr") == float(soll["active_addr"]))
        ok("dormant_pct kommt aus dem ruhenden anteil",
           kl_feld("dormant_pct") == float(soll["holders"]))
        ok("exchange_kas kommt aus dem boersenbestand",
           kl_feld("exchange_kas") == float(soll["exchange_kas"]))
        ok("tps kommt aus dem wochenmittel", kl_feld("tps") == float(soll["tps"]))
        # die kreuzung der beiden holders-bedeutungen ist der gefaehrliche
        # teil. dormant_pct ist ein prozentwert, holders eine adresszahl;
        # wer sie vertauscht, faellt hier auf.
        ok("dormant_pct ist ein prozentwert", 0.0 < kl_feld("dormant_pct") < 100.0)
        ok("holders ist eine adresszahl", kl_feld("holders") > 1000.0)
        ok("die beiden sind nicht dieselbe zahl",
           kl_feld("holders") != kl_feld("dormant_pct"))
    finally:
        kaspalytics.hole = echte_hole
        kaspalytics_reset()

    # faellt eine einzelne reihe aus, stoppt der lauf und nennt das feld.
    # ein stiller rueckfall auf die vorwoche waere das schlimmste: die
    # zeile stuende im post, saehe richtig aus und waere eine woche alt.
    echte_hole = kaspalytics.hole
    try:
        def halb(pfad):
            if pfad.startswith("supply/exchange-holdings"):
                raise RuntimeError("503")
            return stub_diese_woche(pfad)
        kaspalytics.hole = halb
        kaspalytics_reset()
        rest = {"hashrate": 300.0, "mined_pct": 93.0, "tvl_kasplex": 1.0,
                "tvl_igra": 1.0, "dex_vol": 1.0, "chain_fees": 1.0}
        try:
            collect_auto(time.time(), rest)
            ok("faellt eine reihe aus, stoppt der lauf", False)
        except Stop as exc:
            ok("faellt eine reihe aus, stoppt der lauf", "exchange_kas" in str(exc))
            ok("und nur dieses eine feld wird genannt",
               all(x not in str(exc) for x in
                   ("holders", "active_addr", "dormant_pct", "tps")))
        # mit heiler quelle laeuft derselbe aufruf vollstaendig durch
        kaspalytics.hole = stub_diese_woche
        kaspalytics_reset()
        v_ganz = collect_auto(time.time(), rest)
        ok("mit heiler quelle sind alle fuenf felder da",
           all(x in v_ganz for x in ("holders", "active_addr", "dormant_pct",
                                     "exchange_kas", "tps")))
        ok("tps ist das wochenmittel, nicht der tageswert", v_ganz["tps"] == 1.0)
        # adressen ab 100 KAS mit stichtag (Ben, 01.11.2026)
        ok("adressen ab 100 KAS mit stichtag vor heute",
           v_ganz.get("holders_100kas", 0) >= 295000 and
           v_ganz.get("holders_100kas_tag", "9999") < dt.datetime.now(dt.timezone.utc).date().isoformat(),
           (v_ganz.get("holders_100kas"), v_ganz.get("holders_100kas_tag")))
        ok("newsletter mit derselben definition wie karussell und cheat sheet",
           "addresses with 100 KAS or more **295,772** as of 25 oct 2026" in GOLD_MSG
           and "holding a balance" not in GOLD_MSG)
        try:
            collect_auto(time.time(), dict(rest, holders_100kas=1.0))
            ok("override ohne stichtag stoppt", False)
        except Stop as exc:
            ok("override ohne stichtag stoppt", "holders_100kas_tag" in str(exc))
    finally:
        kaspalytics.hole = echte_hole
        kaspalytics_reset()

    # jedes der fuenf felder bleibt per override von hand setzbar
    echte_hole = kaspalytics.hole
    try:
        kaspalytics.hole = lambda pfad: (_ for _ in ()).throw(RuntimeError("503"))
        kaspalytics_reset()
        v_ov = collect_auto(time.time(), {
            "holders": 792098, "active_addr": 7760, "dormant_pct": 50.54,
            "exchange_kas": 3790000000, "tps": 2.76,
            "hashrate": 300.0, "mined_pct": 93.0,
            "tvl_kasplex": 1.0, "tvl_igra": 1.0,
            "dex_vol": 1.0, "chain_fees": 1.0,
            "holders_100kas": 295772, "holders_100kas_tag": "2026-10-25"})
        ok("override setzt holders", v_ov["holders"] == 792098.0)
        ok("override setzt adressen ab 100 KAS mit stichtag",
           v_ov["holders_100kas"] == 295772.0 and v_ov["holders_100kas_tag"] == "2026-10-25")
        ok("override setzt active_addr", v_ov["active_addr"] == 7760.0)
        ok("override setzt dormant_pct", v_ov["dormant_pct"] == 50.54)
        ok("override setzt exchange_kas", v_ov["exchange_kas"] == 3790000000.0)
        ok("override setzt tps", v_ov["tps"] == 2.76)
        ok("und dann kommt der lauf ganz ohne kaspalytics aus",
           all(x in v_ov for x in ("holders", "active_addr", "dormant_pct",
                                   "exchange_kas", "tps")))
    finally:
        kaspalytics.hole = echte_hole
        kaspalytics_reset()

    bad2 = json.loads(json.dumps(good))
    # Der Serienstart, der am 12.10. und am 19.10. im read stand.
    bad_serie = json.loads(json.dumps(good))
    bad_serie["read"] = ("the close fell 13.34% and sits below the 50 week "
                         "average, in the 50 weeks the line exists in our "
                         "series, which starts on 19 november 2024.")
    raises("der alte serienstart im read stoppt",
           lambda: read_input(write_input(bad_serie)))
    ok_serie = json.loads(json.dumps(good))
    ok_serie["read"] = bad_serie["read"].replace("19 november", "24 november")
    read_input(write_input(ok_serie))
    print("  ok   der richtige serienstart geht durch")
    # Die Tagesreihe darf weiter am 19. anfangen, wenn kein "week" im Satz steht.
    tag_serie = json.loads(json.dumps(good))
    tag_serie["read"] = ("the close fell 13.34% on saturday. our own kraken "
                         "series, which starts 19 nov 2024, holds every daily "
                         "candle since then.")
    read_input(write_input(tag_serie))
    print("  ok   die tagesreihe darf weiter am 19. anfangen")
    bad2["read"] = "kurz"
    raises("fehlender read stoppt", lambda: read_input(write_input(bad2)))

    # 12b keine kursnahen wenn-dann-saetze ab der ausgabe 8.11. (Ben, 5.11.2026)
    alt_satz = ("the close sits 7.72% below the 50 week average. a close above $0.035239 "
                "next week would put it back above both lines, 8.19% over this close.")
    wd_alt = dict(good, week="2026-11-09", read=alt_satz)
    raises("fall 1, wenn-dann-satz zum kurs ab 9.11. stoppt", lambda: read_input(write_input(wd_alt)))
    try:
        read_input(write_input(wd_alt))
    except Stop as exc:
        ok("fall 1, die meldung nennt den ersatz mit linienwert und quelle",
           "the 50 week line sits at $" in str(exc) and "source kraken" in str(exc), str(exc)[:300])
    ok("fall 1, vor der regel (ausgabe 2.11.) unveraendert lesbar",
       read_input(write_input(dict(good, week="2026-11-02", read=alt_satz)))["read"] == alt_satz)
    neu_satz = ("the close sits 7.72% below the 50 week average. the 50 week line sits at "
                "$0.035239, source kraken. the 21 week line sits at $0.033950, source kraken.")
    ok("fall 2, reiner linienwert geht durch",
       read_input(write_input(dict(good, week="2026-11-09", read=neu_satz)))["read"] == neu_satz)
    ok("wenn-dann erkennt auch if it closes, weekly close back above und would mit betrag", all(
        kurs_wenn_dann(t) for t in ("if kaspa closes above the line it ends the run.",
                                    "a weekly close back above the line ends 9 weeks.",
                                    "at $0.04 the close would be 12% higher.")))
    ok("wenn-dann laesst reine beschreibungen stehen", not kurs_wenn_dann(
        "the close fell 9.65% and sits 7.72% below the 50 week average. it closed above the "
        "21 week line for 3 weeks. hashrate read 368.09 PH/s."))
    lab = ["w%02d" % i for i in range(60)]
    cl = [0.03 + i * 0.0001 for i in range(60)]
    ok("linienwert satz, 50 wochen einfaches mittel mit quelle",
       linienwert_satz(50, lab, cl) == "the 50 week line sits at $%.6f, source kraken" % (sum(cl[10:]) / 50),
       linienwert_satz(50, lab, cl))
    ok("linienwert satz besteht die schreibregel", (assert_punctuation(linienwert_satz(21, lab, cl)) or True)
       and not kurs_wenn_dann(linienwert_satz(21, lab, cl)))
    bad3 = json.loads(json.dumps(good))
    bad3["week"] = "10.08.2026"
    raises("falsches datumsformat stoppt", lambda: read_input(write_input(bad3)))

    # 13 dollarversion baut und bleibt im limit
    usd = build_message(v, GOLD_PREV, 4, dt.date(2026, 8, 3), GOLD_READ,
                        price=0.02639, show_usd=True)
    ok("usd version nennt den emissionswert", "worth $55.9K" in usd,
       [l for l in usd.split("\n") if "emission" in l])
    ok("usd version nennt den boersenwert", "worth $101.73M" in usd,
       [l for l in usd.split("\n") if "exchange" in l])
    assert_punctuation(usd)
    ok("usd version bleibt unter dem limit", len(usd) <= LAENGE_MAX, len(usd))

    # 14 telegram-spiegel ist verdrahtet und faellt weich aus
    ok("telegram modul ist eingebunden", hasattr(telegram_post, "send_text"))
    ok("ohne secrets meldet telegram sauber False",
       telegram_post.send_text("selbsttest") is False)

    # 15 tps nur gegen dieselbe definition (reparatur 25.09.2026)
    alt = dict(GOLD_PREV, week="2026-07-27")
    neu = build_message(v, alt, 5, dt.date(2026, 8, 3), GOLD_READ)
    tps_zeile = [l for l in neu.split("\n") if l.startswith("tps ")][0]
    ok("tps ohne vergleich gegen alte definition", tps_zeile == "tps **0.91**",
       tps_zeile)
    gleich = dict(alt, tps_def=TPS_DEF)
    neu2 = build_message(v, gleich, 5, dt.date(2026, 8, 3), GOLD_READ)
    tps2 = [l for l in neu2.split("\n") if l.startswith("tps ")][0]
    ok("tps mit vergleich bei gleicher definition", "up 21.3%" in tps2, tps2)
    e = history_eintrag("2026-09-28", 12, {"tps": 1.47, "hashrate": 350.0})
    ok("history zeile traegt die definition", e.get("tps_def") == TPS_DEF, e)
    ok("ohne tps keine definition",
       "tps_def" not in history_eintrag("2026-09-28", 12, {"hashrate": 350.0}))

    # 16 abstand zur vorwoche (reparatur 25.09.2026)
    sep7 = dict(GOLD_PREV, week="2026-09-07", tps_def=TPS_DEF)
    lang = build_message(v, sep7, 12, dt.date(2026, 9, 28), GOLD_READ)
    ok("drei wochen abstand, kein this week", "this week" not in lang)
    # seit 15.12.2026 vergleicht die hashrate ihr wochenmittel mit den sieben
    # tagen davor aus dem tageslog, nicht mit der history. eine ausgefallene
    # woche aendert daran nichts, "on the week before" bleibt richtig.
    ok("hashrate vergleicht auch nach drei wochen mit der woche davor",
       "up 30.58% on the week before" in lang and "hashrate" not in
       " ".join(l for l in lang.split("\n") if "since" in l),
       [l for l in lang.split("\n") if l.startswith("hashrate")])
    ok("alle anderen vergleiche sagen since",
       all("since september 7" in l for l in lang.split("\n")
           if "%" in l and ("up " in l or "down " in l)
           and not l.startswith("hashrate")),
       [l for l in lang.split("\n") if "%" in l])
    ok("unchanged sagt ebenfalls since",
       "unchanged since september 7" in lang)
    assert_punctuation(lang)
    ok("drei wochen bleibt unter dem limit", len(lang) <= LAENGE_MAX, len(lang))
    ok("sieben tage bleibt this week",
       vergleich_seit({"week": "2026-09-21"}, dt.date(2026, 9, 28)) is None)
    ok("ohne vorwoche kein since", vergleich_seit(None, dt.date(2026, 9, 28)) is None)

    # 17 automatische laeufe posten nur am tag selbst (25.09.2026)
    ok("push am montag selbst geht durch",
       falsche_woche("push", "2026-09-28", "2026-09-28") is None)
    ok("termin am montag selbst geht durch",
       falsche_woche("schedule", "2026-09-28", "2026-09-28") is None)
    ok("push mit alter woche bricht ab",
       "kein post" in (falsche_woche("push", "2026-09-21", "2026-09-28") or ""))
    ok("termin mit alter woche bricht ab",
       "kein post" in (falsche_woche("schedule", "2026-09-21", "2026-09-28") or ""))
    ok("von hand gestartet bleibt frei",
       falsche_woche("workflow_dispatch", "2026-09-21", "2026-09-28") is None)
    ok("leere woche bricht ab",
       "leer" in (falsche_woche("schedule", "", "2026-09-28") or ""))
    ok("heute_berlin ist ein datum",
       bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", heute_berlin())), heute_berlin())
    alt_heute = os.environ.get("WN_HEUTE")
    os.environ["WN_HEUTE"] = "2026-09-28"
    ok("WN_HEUTE simuliert das datum", heute_berlin() == "2026-09-28")
    alt_uhr = os.environ.get("WN_UHR")
    os.environ["WN_UHR"] = "18:40"
    ok("WN_UHR simuliert die uhrzeit", jetzt_berlin() == ("2026-09-28", "18:40"))
    for k, alt in (("WN_HEUTE", alt_heute), ("WN_UHR", alt_uhr)):
        if alt is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = alt

    # 17b nie vor 18:30 Berlin (Video 16:00, Newsletter 18:00, X 18:15)
    ok("termin 16:20 ist zu frueh", zu_frueh("schedule", "16:20") is True)
    ok("termin 17:40 (winter, erster lauf) ist zu frueh",
       zu_frueh("schedule", "17:40") is True)
    ok("termin 18:40 postet", zu_frueh("schedule", "18:40") is False)
    ok("termin 19:40 (sommer, zweiter lauf) ist nicht zu frueh",
       zu_frueh("schedule", "19:40") is False)
    ok("push am vormittag ist zu frueh", zu_frueh("push", "10:16") is True)
    ok("von hand gilt keine uhrzeit", zu_frueh("workflow_dispatch", "10:16") is False)

    # 17c anmeldezeile (25.09.2026)
    tg = build_message(v, GOLD_PREV, 4, dt.date(2026, 8, 3), GOLD_READ,
                       tps_def=None, quelle="tg")
    ok("telegram behaelt die sichtbare zeile mit utm_source=tg",
       tg.split("\n")[-1] == "\U0001f4e9 the same numbers by email every monday "
       "https://kaspapulse.com/?utm_source=tg&utm_medium=chat"
       "&utm_campaign=weekly-numbers#subscribe", tg.split("\n")[-1])
    ok("telegram hat keinen maskierten link", "](" not in tg)
    for wort in ("right now", "live", "currently", "at the moment", "now"):
        try:
            assert_punctuation("hashrate %s at 360 PH" % wort)
            ok("echtzeit %r stoppt den wochenpost" % wort, False)
        except Stop:
            ok("echtzeit %r stoppt den wochenpost" % wort, True)
    # der threads-post vom 20.10. 17:10, wortgleich (Ben, 21.10.2026)
    for was, satz, soll in (
            ("der satz mit now stoppt den wochenpost",
             "294,512 kaspa addresses now hold at least 100 KAS.", True),
            ("known und nowhere gehen durch",
             "a known address went nowhere on 16 oct", False)):
        try:
            assert_punctuation(satz)
            ok(was, not soll)
        except Stop:
            ok(was, soll)
    ok("discord zeile ist maskiert und zeigt auf den kurzlink",
       re.fullmatch(r"\U0001f4ec \[[^\]]+\]\(<https://kaspapulse\.com/discord>\)",
                    newsletter_zeile("discord")) is not None, newsletter_zeile("discord"))
    assert_punctuation(tg)
    print("  ok   schreibregel in der telegram-fassung eingehalten")

    # 17d gebuehren nur frisch (25.09.2026)
    for name, ov, bleibt in (
            ("handwert ohne datum faellt weg", {"chain_fees": 226}, False),
            ("handwert vom 03.08. faellt weg",
             {"chain_fees": 226, "chain_fees_stand": "2026-08-03"}, False),
            ("handwert von vor 7 tagen faellt weg",
             {"chain_fees": 226, "chain_fees_stand": "2026-09-21"}, False),
            ("handwert von vor 2 tagen bleibt",
             {"chain_fees": 240, "chain_fees_stand": "2026-09-26"}, True),
            ("live geholter wert bleibt", {}, True)):
        vv = {"chain_fees": float(ov.get("chain_fees", 250))}
        gebuehren_pruefen(vv, ov, "2026-09-28")
        ok(name, ("chain_fees" in vv) == bleibt, vv)
    ohne = dict(v)
    del ohne["chain_fees"]
    m_ohne = build_message(ohne, GOLD_PREV, 4, dt.date(2026, 8, 3), GOLD_READ, tps_def=None)
    ok("ohne gebuehrenwert keine gebuehrenzeile", "chain fees" not in m_ohne)
    ok("und kein for the day", "for the day" not in m_ohne)

    # 17e veto (25.09.2026)
    vp = os.path.join(tmp, "weekly-veto")
    ok("ohne vetodatei kein veto", veto_heute(vp, "2026-09-28") is None)
    with open(vp, "w", encoding="utf-8") as fh:
        fh.write("veto von hand am 2026-09-28 (weekly-cancel.yml, lauf 1, ausgeloest von ben)\n")
    ok("veto von heute gilt", veto_heute(vp, "2026-09-28") is not None)
    ok("veto von letzter woche blockiert nichts", veto_heute(vp, "2026-10-05") is None)

    # 18 ops-meldung
    ok("ops nimmt die abbruchzeile",
       ops_zeile("a\nABBRUCH sprungbremse. tvl\nnode 20 is deprecated\n")
       == "ABBRUCH sprungbremse. tvl")
    ok("ops nimmt sonst die fehlerzeile",
       ops_zeile("x\nTraceback (most recent call last)\n  File y\nKeyError: 'week'\nende")
       == "KeyError: 'week'")
    ok("ops ohne log meldet das",
       ops_zeile("").startswith("kein log"))
    lp = os.path.join(tmp, "wn.log")
    with open(lp, "w", encoding="utf-8") as fh:
        fh.write("ABBRUCH sprungbremse. tvl_total springt\n")
    # die ausgabe dieser beiden faelle bleibt im puffer: der selbsttest
    # schreibt ins selbe weekly.log wie der echte lauf, und ihre zeile
    # "ABBRUCH sprungbremse" stand am 9.11. und 16.11. als grund in #ops-log,
    # obwohl der push gescheitert war (Ben, 17.11.2026)
    import contextlib
    import io
    puffer = io.StringIO()
    with contextlib.redirect_stdout(puffer):
        r1 = ops_melden(lp, hook="", lauf="https://x/run/1", anlass="schedule")
        r2 = ops_melden(os.path.join(tmp, "fehlt.log"), hook="")
    ok("ops ohne secret springt sauber ueber", r1 == 0)
    ok("ops ohne logdatei stuerzt nicht ab", r2 == 0)
    ok("die ABBRUCH-zeile des ops-tests bleibt im puffer, nicht im log", "ABBRUCH" in puffer.getvalue())

    # 19 history sofort sichern, mit einem echten Wegwerf-Repo, ohne
    # git-Attrappe (Ben, 03.12.2026). Nachgestellt wird der Runner: keine
    # globale git-Identitaet, keine geratene (user.useConfigOnly), und main
    # rueckt zwischen Commit und Push weiter, wie am 23.11. und 30.11.
    for name, ok_, msg in history_repo_tests(tmp):
        ok(name, ok_, msg)
    ok("die abbruchzeile des pushs geht an ops", ops_zeile(
        "selbsttest ok\ngepostet\nhistory fortgeschrieben, 13 wochen\nABBRUCH history nach 5 versuchen "
        "nicht gepusht, der post ist raus\n").startswith("ABBRUCH history nach 5 versuchen"))

    # 20 HASHRATE ALS WOCHENMITTEL (Ben, 15.12.2026)
    ok("fenster fuer den post vom 14.12. ist 6. bis 12.12.",
       hashrate_fenster(dt.date(2026, 12, 14)) == (dt.date(2026, 12, 6), dt.date(2026, 12, 12)))
    ok("am samstag selbst zaehlt die woche davor",
       hashrate_fenster(dt.date(2026, 12, 12)) == (dt.date(2026, 11, 29), dt.date(2026, 12, 5)))
    hw = hashrate_woche(dt.date(2026, 12, 14), LOG_1412)
    ok("wochenmittel 6. bis 12.12. wie im newsletter, 236.72",
       fmt_num(hw["hashrate"], 2) == "236.72", hw)
    ok("woche davor 29.11. bis 5.12., 294.87",
       fmt_num(hw["hashrate_vor"], 2) == "294.87", hw)
    z = hashrate_zeile(hw)
    ok("die zeile vom 14.12. sagt dasselbe wie der lesetext",
       z == "hashrate **236.72 PH/s** average 6 to 12 dec \U0001f534 down 19.72% "
            "on the week before · source kaspa rest api, one reading a day", z)
    ok("kein tageswert in der zeile, weder sonntag noch montag",
       "229.0" not in z and "212.2" not in z and "this week" not in z, z)
    anders = [dict(e, hashrate=999.0) if e["date"] >= "2026-12-13" else e for e in LOG_1412]
    ok("lesungen nach samstag aendern die zeile nicht",
       hashrate_zeile(hashrate_woche(dt.date(2026, 12, 14), anders)) == z)
    raises("fehlt ein tag in der postwoche, stoppt der lauf",
           lambda: hashrate_woche(dt.date(2026, 12, 14),
                                  [e for e in LOG_1412 if e["date"] != "2026-12-09"]))
    ohne_vor = hashrate_woche(dt.date(2026, 12, 14),
                              [e for e in LOG_1412 if e["date"] != "2026-12-02"])
    z2 = hashrate_zeile(ohne_vor)
    ok("fehlt ein tag in der woche davor, steht die zeile ohne vergleich",
       ohne_vor["hashrate_vor"] is None and "%" not in z2
       and z2.endswith(HASHRATE_QUELLE), z2)
    ok("ueber den monat", spanne("2026-11-29", "2026-12-05") == "29 nov to 5 dec")
    echte_hole = kaspalytics.hole
    try:
        kaspalytics.hole = lambda pfad: (_ for _ in ()).throw(RuntimeError("503"))
        kaspalytics_reset()
        v_hr = collect_auto(time.time(), {
            "holders": 1, "active_addr": 1, "dormant_pct": 1, "exchange_kas": 1e9,
            "tps": 1, "hashrate": 236.72, "hashrate_vor": 294.87, "mined_pct": 97.0,
            "tvl_kasplex": 1.0, "tvl_igra": 1.0, "dex_vol": 1.0, "chain_fees": 1.0,
            "holders_100kas": 1, "holders_100kas_tag": "2026-12-13"},
            week_date=dt.date(2026, 12, 14))
        ok("von hand ist override hashrate das wochenmittel, mit woche davor",
           hashrate_zeile(v_hr) == z, hashrate_zeile(v_hr))
    finally:
        kaspalytics.hole = echte_hole
        kaspalytics_reset()
    ok("die history-zeile traegt die hashrate-definition",
       history_eintrag("2026-12-21", 24, {"hashrate": 236.72}).get("hashrate_def") == HASHRATE_DEF)
    assert_punctuation(z)

    # 21 LAENGE, der lesetext wird satzweise von hinten gekuerzt (Ben, 15.12.2026)
    v1412 = dict(GOLD_NOW, **hw)
    v1412["cut_phrase"] = "cut to 1.732 around 4 jan, estimate"

    def baue1412(read, quelle="discord"):
        return build_message(v1412, GOLD_PREV, 23, dt.date(2026, 12, 14), read, quelle=quelle)
    voll = baue1412(READ_1412)
    ok("der post vom 14.12. ist ungekuerzt zu lang", len(voll) > 2000, len(voll))
    kurz, read_kurz, weg = kuerzen(baue1412, READ_1412)
    ok("gekuerzt passt er unter %d" % LAENGE_MAX, len(kurz) <= LAENGE_MAX, len(kurz))
    ok("es faellt nur so viel weg wie noetig",
       len(baue1412(" ".join(saetze(READ_1412)[:len(saetze(read_kurz)) + 1]))) > LAENGE_MAX)
    ok("weg sind die letzten saetze, vorne bleibt alles",
       bool(weg) and saetze(read_kurz) + weg == saetze(READ_1412)
       and read_kurz.startswith("on saturday 12 december 2026"), (len(weg), read_kurz[-80:]))
    ok("jeder satz bleibt ganz, zahlen mit punkt werden nicht zerschnitten",
       all(t.endswith(".") for t in saetze(READ_1412)) and "$0.02227" in READ_1412
       and len(saetze(READ_1412)) == 8, len(saetze(READ_1412)))
    ok("der rest des posts bleibt",
       "\U0001f517 full dashboard kaspapulse.com" in kurz and kurz.endswith(")")
       and z in kurz)
    assert_punctuation(kurz)
    kurz_ok, read_ok, weg_ok = kuerzen(baue1412, GOLD_READ)
    ok("ein kurzer post bleibt unberuehrt",
       weg_ok == [] and read_ok == GOLD_READ and kurz_ok == baue1412(GOLD_READ))
    raises("zu lang auch ohne lesetext, dann abbruch wie bisher",
           lambda: kuerzen(lambda r: "x" * 1960 + r, READ_1412))
    leer, read_leer, weg_alle = kuerzen(lambda r: "x" * 1940 + r, READ_1412)
    ok("passt er nur ohne lesetext, faellt der ganze lesetext weg",
       read_leer == "" and len(weg_alle) == 8 and leer == "x" * 1940)
    ohne = baue1412("")
    ok("ohne lesetext steht kein leerer read-block im post",
       "the read" not in ohne and "\n\n\n" not in ohne)
    tg_kurz = baue1412(read_kurz, quelle="tg")
    ok("telegram bekommt denselben gekuerzten lesetext",
       read_kurz in tg_kurz and weg[0] not in tg_kurz)
    t = kuerzung_text(weg, len(voll), len(kurz))
    ok("die ops-meldung nennt zeichen und weggefallene saetze",
       ("hatte %d zeichen" % len(voll)) in t and ("jetzt %d" % len(kurz)) in t
       and weg[-1][:40] in t, t[:160])
    ok("ohne webhook geht die kuerzung nur ins job-log",
       kuerzung_melden(weg, len(voll), len(kurz), hook="") is False)
    ok("im trockenlauf geht die kuerzung nicht an ops",
       kuerzung_melden(weg, len(voll), len(kurz), dry=True) is False)
    ok("ohne kuerzung keine meldung", kuerzung_melden([], 100, 100) is False)
    raises("post_discord haelt die grenze selbst",
           lambda: post_discord("x" * (LAENGE_MAX + 1), dry=True))
    # 22 KEIN KURS, KEIN DOLLAR ab der ausgabe vom 28.12.2026 (Ben, 21.12.2026, #154)
    ok("die ausgabe vom 21.12. ist noch die alte", not ohne_dollar(dt.date(2026, 12, 21)))
    ok("ab der ausgabe vom 28.12. gilt #154", ohne_dollar(dt.date(2026, 12, 28))
       and ohne_dollar("2027-01-04"))
    v2812 = dict(GOLD_NOW, **hw)
    v2812["cut_phrase"] = "cut to 1.732 around 4 jan, estimate"
    for k in ("tvl_kasplex", "tvl_igra", "tvl_total", "dex_vol", "chain_fees"):
        v2812.pop(k, None)
    m2812 = build_message(v2812, GOLD_PREV, 25, dt.date(2026, 12, 28), GOLD_READ)
    ok("kein $ und kein usd im post vom 28.12.", not KURSREGEL.search(m2812), KURSREGEL.findall(m2812))
    ok("der block layer 2 faellt weg, mit tvl, dex volume und chain fees",
       all(x not in m2812 for x in ("layer 2", "tvl", "dex volume", "chain fees", "kasplex")), m2812)
    ok("hashrate, netzwerk und supply bleiben",
       all(x in m2812 for x in ("hashrate **236.72 PH/s**", "**network** · source kaspalytics",
                                "**supply**", "exchange balances **3.85B KAS**", "the read")))
    ok("zwischen den bloecken genau eine leerzeile", "\n\n\n" not in m2812)
    assert_punctuation(m2812)
    usd = build_message(v2812, GOLD_PREV, 25, dt.date(2026, 12, 28), GOLD_READ,
                        price=0.02242, show_usd=True)
    ok("show_usd haengt ab 28.12. keinen dollarwert mehr an", usd == m2812)
    m2112 = build_message(dict(v1412, tvl_total=330000.0, tvl_kasplex=83200.0, tvl_igra=247000.0,
                               dex_vol=202000.0, chain_fees=32.0),
                          GOLD_PREV, 24, dt.date(2026, 12, 21), GOLD_READ)
    ok("die ausgabe vom 21.12. behaelt den block layer 2", "**layer 2**" in m2112 and "$" in m2112)
    rest, weg_k = read_ohne_kurs(READ_2112)
    ok("aus dem read vom 21.12. faellt genau der kurssatz",
       len(weg_k) == 1 and "$0.02242" in weg_k[0] and "source kraken" in weg_k[0]
       and saetze(rest) == saetze(READ_2112)[:-1], weg_k)
    ok("ein read ohne kurs bleibt", read_ohne_kurs(GOLD_READ) == (GOLD_READ, []))
    ok("usd, usdt und kraken zaehlen als kurssatz", len(read_ohne_kurs(
        "fees were 5 USD a day. volume was 3 usdt. the 50 week line sits at 0.03, source kraken. "
        "hashrate rose.")[1]) == 3)
    leer_k, alle_k = read_ohne_kurs("kaspa closed at $0.02. the 21 week line, source kraken.")
    ok("besteht der read nur aus kurssaetzen, steht kein read im post",
       leer_k == "" and len(alle_k) == 2
       and "the read" not in build_message(v2812, GOLD_PREV, 25, dt.date(2026, 12, 28), leer_k))
    ok("kursregel_pruefen laesst einen sauberen post durch", kursregel_pruefen(m2812))
    raises("kursregel_pruefen haelt $ an", lambda: kursregel_pruefen(m2812, "tvl **$330K**"))
    raises("kursregel_pruefen haelt usdt an", lambda: kursregel_pruefen("0.02 USDT per kas"))
    tk = kurs_text(weg_k)
    ok("die ops-meldung nennt #154 und den satz", "#154" in tk and "$0.02242" in tk, tk[:120])
    ok("ohne webhook geht die kursmeldung nur ins job-log", kurs_melden(weg_k, hook="") is False)
    ok("im trockenlauf geht die kursmeldung nicht an ops", kurs_melden(weg_k, dry=True) is False)
    ok("ohne kurssatz keine kursmeldung", kurs_melden([]) is False)
    echte = (fetch_llama_tvl, dex_fenster, _sum_overview, kaspalytics.hole)
    try:
        def nie(*a, **k):
            raise RuntimeError("darf ab 28.12. nicht gerufen werden")
        g = globals()
        g["fetch_llama_tvl"], g["dex_fenster"], g["_sum_overview"] = nie, nie, nie
        kaspalytics.hole = nie
        kaspalytics_reset()
        v_kd = collect_auto(time.time(), {
            "holders": 1, "active_addr": 1, "dormant_pct": 1, "exchange_kas": 1e9,
            "tps": 1, "hashrate": 236.72, "mined_pct": 97.0,
            "holders_100kas": 1, "holders_100kas_tag": "2026-12-27"},
            week_date=dt.date(2026, 12, 28), kein_dollar=True)
        ok("ab 28.12. holt der bot tvl, dex und gebuehren nicht mehr",
           all(k not in v_kd for k in ("tvl_kasplex", "tvl_igra", "tvl_total", "dex_vol", "chain_fees")))
        ok("und die history-zeile traegt sie nicht",
           all(k not in history_eintrag("2026-12-28", 25, v_kd) for k in ("tvl_total", "dex_vol", "chain_fees")))
    except Stop as exc:
        ok("ab 28.12. holt der bot tvl, dex und gebuehren nicht mehr", False, exc)
    finally:
        g = globals()
        g["fetch_llama_tvl"], g["dex_fenster"], g["_sum_overview"], kaspalytics.hole = echte
        kaspalytics_reset()
    print("")
    if fails:
        print("%d von %d fehlgeschlagen: %s" % (len(fails), len(fails), fails))
        return 1
    print("alle testfaelle bestanden")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(run_selftest())
    if "--ops-meldung" in sys.argv:
        i = sys.argv.index("--ops-meldung")
        pfad = sys.argv[i + 1] if len(sys.argv) > i + 1 else ""
        sys.exit(ops_melden(pfad, lauf=os.environ.get("LAUF", ""),
                            anlass=os.environ.get("GITHUB_EVENT_NAME", "")))
    try:
        sys.exit(main())
    except Stop as e:
        print("ABBRUCH " + str(e))
        sys.exit(1)
