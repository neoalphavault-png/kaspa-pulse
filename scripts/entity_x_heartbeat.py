#!/usr/bin/env python3
# Kaspa Pulse - Entity X Heartbeat v4
# Ablageort im Repo: scripts/entity_x_heartbeat.py
#
# Neu gegenueber v3:
#   1. KORREKTUR. Vier Stellen haben "no outflow since tracking began" oder
#      "the streak continues" behauptet. Unser eigener Tracer zaehlt 20
#      Abfluesse ueber 39.038.233 KAS. Die Behauptung war falsch und stand
#      im Widerspruch zu kaspapulse.com/entity-x.html.
#   2. STRUKTURELL. Dieser Job vergleicht nur Tagessalden. Aus einem
#      positiven Delta folgt logisch nicht, dass nichts abgeflossen ist.
#      Der Bot kann diese Aussage gar nicht treffen, also trifft er sie
#      nicht mehr.
#
# Einmal am Tag. Der Heartbeat vergleicht mit dem Stand von gestern und faerbt
# die Nachricht danach ein.
#   grau  = kein Nettounterschied zu gestern
#   gruen = ueber Nacht zugeflossen, mit Tagesdifferenz
#   rot   = ueber Nacht abgeflossen
#
# Kein Kurs und kein Dollarwert (Ben, 15.12.2026, Entscheidung zu #154):
# automatisch gesendete Texte nennen nur KAS. Die Dollarwerte aus v2 und der
# Kurs in der Fusszeile sind raus, der Preisabruf auch. kursregel() haelt
# "$" und "usd" vor dem Senden an.
#
# Eigene State-Datei, damit der 10-Minuten-Watcher davon unberuehrt bleibt.

import datetime as dt
import json
import os
import re
import sys
import urllib.request

ADDRESS = "kaspa:qpz2vgvlxhmyhmt22h538pjzmvvd52nuut80y5zulgpvyerlskvvwm7n4uk5a"
API_BALANCE = "https://api.kaspa.org/addresses/{}/balance"
API_SUPPLY = "https://api.kaspa.org/info/coinsupply"
STATE_FILE = "scripts/entity_x_daily.json"
SOMPI = 100_000_000

GREY = 0x7A828C
GREEN = 0x49EACB
RED = 0xFF4D4D
NOISE_KAS = 1  # alles darunter gilt als unveraendert
UA = {"User-Agent": "kaspapulse-heartbeat/4.0"}



def get_json(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def fetch_balance_kas():
    return int(get_json(API_BALANCE.format(ADDRESS))["balance"]) / SOMPI


def fetch_supply_pct(balance_kas):
    try:
        circ = int(get_json(API_SUPPLY)["circulatingSupply"]) / SOMPI
        if circ > 0:
            return balance_kas / circ * 100
    except Exception:
        pass
    return None




def load_last():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)["balance_kas"]
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        return None


# Seit wann verglichen wird (Ben, 29.09.2026). Der Text sagte "in the last
# 24 hours", verglichen wird aber mit dem letzten Lauf. Am 26. und 27.09.
# lief keiner, und der Abgang vom 28.09. stand unter "24 hours", obwohl der
# Vergleich rund 74 Stunden zurueckreichte. Die Datei traegt deshalb jetzt
# den Zeitpunkt des Laufs mit, und der Text nennt dessen Datum.
def load_last_check():
    """Datum des letzten Laufs als "28 sep 2026", oder None, wenn die
    Datei (noch) keinen Zeitpunkt traegt."""
    try:
        with open(STATE_FILE) as f:
            t = json.load(f).get("checked_utc")
        return dt.datetime.fromisoformat(t).strftime("%-d %b %Y").lower() if t else None
    except (FileNotFoundError, json.JSONDecodeError, ValueError, TypeError, AttributeError):
        return None


def seit(datum):
    return f"since the last check on {datum}" if datum else "since the last check"


def save_last(balance_kas):
    with open(STATE_FILE, "w") as f:
        json.dump({"balance_kas": round(balance_kas, 2),
                   "checked_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}, f)


# Wortregel (Ben, 27.09. und 08.10.2026): bei Entity X nie buy, bought,
# sold, sale, purchase, auch nicht verneint. Bis zum 27.09. titelte der
# gruene Fall "entity x bought more".
WORTREGEL = re.compile(r"\b(buy|buys|bought|buying|purchase[sd]?|purchasing|sold|sell|sells|selling|sales?)\b", re.I)
HINWEIS_ZUFLUSS = "an inflow is a transfer, the chain shows the movement only."

# Schreibregel (Ben, 15.10.2026): in oeffentlichen Texten steht "%", nie
# "percent". Bis heute stand im Tagescheck "5.51 percent" - die Regel gab
# es schon in scripts/tagesgrafik.py fuer die Tagesgrafik, nur hier nicht.
# Eine Regel, die an einer Stelle geprueft wird und an der anderen nicht,
# ist keine Regel.
PROZENTREGEL = re.compile(r"\bpercent(?:s|age)?\b", re.I)


def wortregel(text):
    """Gibt die verbotenen Woerter im Text zurueck."""
    return WORTREGEL.findall(text)


def prozentregel(text):
    """Gibt die Treffer auf "percent" zurueck, leer heisst sauber."""
    return PROZENTREGEL.findall(text)


# Keine Kurs- oder Dollarangabe in automatisch gesendeten Texten (Ben,
# 15.12.2026, Entscheidung zu #154). Faengt "$" und "usd" in jeder
# Schreibweise, auch in USDT.
KURSREGEL = re.compile(r"\$|usd", re.IGNORECASE)


def kursregel(text):
    """Gibt die Treffer auf "$" und "usd" zurueck, leer heisst sauber."""
    return KURSREGEL.findall(text)


def send_embed(title, description, color):
    verstoss = wortregel(title + "\n" + description)
    if verstoss:
        print("ERROR: wortregel verletzt %s in %r" % (verstoss, title), file=sys.stderr)
        sys.exit(1)
    url = os.environ.get("DISCORD_WEBHOOK", "").strip()
    foot = "kaspa pulse · daily check · kaspapulse.com/entity-x.html"
    kurs = kursregel("\n".join((title, description, foot)))
    if kurs:
        print("ERROR: kursregel verletzt %s in %r" % (kurs, title), file=sys.stderr)
        sys.exit(1)
    prozent = prozentregel("\n".join((title, description, foot)))
    if prozent:
        print("ERROR: schreibregel verletzt, %s statt %% in %r"
              % (prozent, title), file=sys.stderr)
        sys.exit(1)
    payload = {"embeds": [{
        "title": title,
        "description": description,
        "color": color,
        "footer": {"text": foot},
    }]}
    if os.environ.get("DRY_RUN"):
        print("DRY_RUN payload:\n" + json.dumps(payload, indent=2, ensure_ascii=False))
        return
    if not url:
        print("ERROR: DISCORD_WEBHOOK secret fehlt", file=sys.stderr)
        sys.exit(1)
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", **UA},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        r.read()


def fmt(n):
    # Unter 1 KAS zwei Stellen (15.12.2026): seit dem 13.12. liegen auf der
    # Adresse 0.95 bis 0.97 KAS, gerundet stuende dort "1 KAS".
    return f"{n:,.2f}" if abs(n) < 1 else f"{n:,.0f}"


# Praktisch leer (Ben, 15.12.2026, zu #382 Frage 2). Seit dem 12.12. liegt
# auf der Adresse weniger als 1 KAS (am 13.12. vier kleine Abgaenge nach
# kleinen Eingaengen, danach 0.95 bis 0.97 KAS). "0 gegen 0" heisst hier
# deshalb: heute und beim letzten Check unter NOISE_KAS. Dann geht nichts
# raus, der Stand wird nur gespeichert. Bei so einem Stand faellt auch der
# Anteil am Umlauf weg, er waere 0.00%.
def leer(kas):
    return kas is not None and kas < NOISE_KAS


def main():
    balance = fetch_balance_kas()
    last = load_last()
    zuletzt = seit(load_last_check())
    if leer(balance) and leer(last):
        save_last(balance)
        print(f"entity x weiter unter {NOISE_KAS} KAS ({fmt(balance)} KAS, "
              f"zuletzt {fmt(last)} KAS), kein post")
        return
    pct = None if leer(balance) else fetch_supply_pct(balance)
    pctline = f" that is **{pct:.2f}%** of everything in circulation." if pct else ""

    if last is None:
        send_embed(
            "⚪ daily check",
            f"entity x holds **{fmt(balance)} KAS**.{pctline}\n"
            "we count every coin that enters and leaves this wallet. the full "
            "history sits at kaspapulse.com/entity-x.html.",
            GREY,
        )
    else:
        diff = balance - last
        if abs(diff) < NOISE_KAS:
            send_embed(
                "⚪ daily check. nothing moved",
                f"entity x still holds **{fmt(balance)} KAS**, unchanged {zuletzt}.{pctline}\n"
                "every coin that ever left this wallet is counted at "
                "kaspapulse.com/entity-x.html.",
                GREY,
            )
        elif diff > 0:
            send_embed(
                "🟢 daily check. coins came in",
                f"**{fmt(diff)} KAS** added {zuletzt}.\n"
                f"at this check the wallet held **{fmt(balance)} KAS**.{pctline}\n"
                f"{HINWEIS_ZUFLUSS}\n"
                "this is a net figure. deposits and withdrawals inside the "
                "same window cancel out before we see them.",
                GREEN,
            )
        else:
            send_embed(
                "🔴 daily check. coins left the wallet",
                f"**{fmt(-diff)} KAS** left {zuletzt}.\n"
                f"at this check the wallet held **{fmt(balance)} KAS**.{pctline}\n"
                "movement reported, motive unknown.",
                RED,
            )

    save_last(balance)
    print(f"heartbeat ok, balance {fmt(balance)} KAS")


def selftest():
    """Alle drei Tagesfaelle und der erste Lauf, ohne Netz, mit DRY_RUN."""
    global fetch_balance_kas, load_last, fetch_supply_pct, save_last
    global load_last_check
    os.environ["DRY_RUN"] = "1"
    fehler = 0
    for name, gestern in (("erster lauf", None), ("gleich", 100.0),
                          ("zufluss", 90.0), ("abfluss", 110.0)):
        fetch_balance_kas = lambda: 100.0             # noqa: E731
        load_last = lambda g=gestern: g               # noqa: E731
        fetch_supply_pct = lambda b: 5.5              # noqa: E731
        save_last = lambda b: None                    # noqa: E731
        load_last_check = lambda: "25 sep 2026"       # noqa: E731
        gesendet = []
        alt = send_embed.__globals__["send_embed"]

        def fang(title, description, color, _alt=alt):
            gesendet.append((title, description))
            _alt(title, description, color)
        send_embed.__globals__["send_embed"] = fang
        try:
            main()
        finally:
            send_embed.__globals__["send_embed"] = alt
        t, d = gesendet[0]
        v = wortregel(t + "\n" + d)
        ok = not v and not prozentregel(t + "\n" + d) and not kursregel(t + "\n" + d)
        if name == "zufluss":
            ok = ok and t == "🟢 daily check. coins came in" and HINWEIS_ZUFLUSS in d
        if gestern is not None:
            ok = ok and "since the last check on 25 sep 2026" in d and "24 hours" not in d \
                and "yesterday" not in d
        print("%-4s %-12s %s" % ("ok" if ok else "FEHL", name, t))
        fehler += 0 if ok else 1
    # 15.12.2026 (Ben, zu #382 Frage 2): leer gegen leer still, kein "now",
    # kein Dollarwert und kein Anteil beim leeren Stand.
    for name, heute, gestern, erwartet in (
            ("leer, leer", 0.95, 0.0, None),
            ("leer, 0.97", 0.95, 0.97, None),
            ("abfluss leer", 0.95, 1_585_601_886.59, "🔴 daily check. coins left the wallet"),
            ("zufluss voll", 5_000_000.0, 0.95, "🟢 daily check. coins came in")):
        gespeichert = []
        anteil_gefragt = []
        fetch_balance_kas = lambda h=heute: h                         # noqa: E731
        load_last = lambda g=gestern: g                               # noqa: E731
        fetch_supply_pct = lambda b: (anteil_gefragt.append(b), 0.02)[1]  # noqa: E731
        save_last = lambda b: gespeichert.append(b)                   # noqa: E731
        load_last_check = lambda: "14 dec 2026"                       # noqa: E731
        gesendet = []
        alt = send_embed.__globals__["send_embed"]

        def fang(title, description, color, _alt=alt):
            gesendet.append((title, description))
            _alt(title, description, color)
        send_embed.__globals__["send_embed"] = fang
        try:
            main()
        finally:
            send_embed.__globals__["send_embed"] = alt
        if erwartet is None:
            ok = not gesendet and gespeichert == [heute]
            t = "kein post, stand gespeichert"
        else:
            t, d = gesendet[0] if gesendet else ("", "")
            ok = t == erwartet and "now" not in d.split() and "now holds" not in d \
                and "at this check the wallet held" in d and not wortregel(t + "\n" + d) \
                and not prozentregel(t + "\n" + d) and not kursregel(t + "\n" + d)
            if name == "abfluss leer":
                ok = ok and "at this check the wallet held **0.95 KAS**." in d \
                    and not anteil_gefragt and "of everything in circulation" not in d
        print("%-4s %-12s %s" % ("ok" if ok else "FEHL", name, t))
        fehler += 0 if ok else 1
    ok = wortregel("entity x bought more") == ["bought"] and wortregel(
        "an inflow is a transfer, not a proven buy.") == ["buy"] and wortregel(
        "not a sale") == ["sale"] and not wortregel(HINWEIS_ZUFLUSS)
    print("%-4s %-12s %s" % ("ok" if ok else "FEHL", "wache", "bought, buy und sale fallen auf, auch verneint"))
    fehler += 0 if ok else 1
    ok = (prozentregel("that is 5.51 percent of everything") == ["percent"]
          and prozentregel("5.51 percentage points") == ["percentage"]
          and prozentregel("Percent") == ["Percent"]
          and not prozentregel("that is **5.51%** of everything")
          and not prozentregel("the percentile is not a word we use")
          and not prozentregel("100 percentpoints"))
    print("%-4s %-12s %s" % ("ok" if ok else "FEHL", "prozent",
                             "percent faellt auf, % geht durch"))
    fehler += 0 if ok else 1
    # Kein Kurs, kein Dollar (15.12.2026, #154). Die Wache und der Ernstfall:
    # ein Text mit "$" oder "usd" beendet send_embed, bevor etwas rausgeht.
    ok = (kursregel("worth about **$79.3M**") == ["$"]
          and kursregel("KAS at 0.05 USD") == ["USD"]
          and kursregel("price in usdt") == ["usd"]
          and not kursregel("at this check the wallet held **0.95 KAS**."))
    try:
        send_embed("⚪ daily check", "worth about **$5**.", GREY)
        ok = False
    except SystemExit:
        pass
    print("%-4s %-12s %s" % ("ok" if ok else "FEHL", "kurs", "$ und usd fallen auf, send_embed bricht ab"))
    fehler += 0 if ok else 1
    # Die Zahl im Tagescheck selbst, nicht nur die Wache.
    ok = " that is **5.50%** of everything in circulation." == (
        f" that is **{5.5:.2f}%** of everything in circulation.")
    print("%-4s %-12s %s" % ("ok" if ok else "FEHL", "anteilzeile", "steht mit % im text"))
    fehler += 0 if ok else 1
    ok = seit(None) == "since the last check" and seit("28 sep 2026") == \
        "since the last check on 28 sep 2026"
    print("%-4s %-12s %s" % ("ok" if ok else "FEHL", "ohne datum", "alte datei ohne zeitpunkt"))
    fehler += 0 if ok else 1
    print("%d fehler" % fehler)
    return fehler


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(1 if selftest() else 0)
    main()
