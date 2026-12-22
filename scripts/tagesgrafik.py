#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tagesgrafik.py, eine Grafik pro Tag fuer X und Discord.

ZWECK (Ben, 29.09.2026). Eine Grafik, die ein Kaspa-Halter teilt, um damit
anzugeben. Hype ueber Fakten, nie ueber den Kurs. Jede Grafik hat drei
Zutaten: eine Zahl, die stolz macht, einen Kontrast, der sie sofort
verstaendlich macht, und eine Zeile Absender.

HAUSNORM SEIT 29.09.2026 (Ben, Richtung C). Die Zahl ist das Bild: jede Form
hat genau ein Objekt, das die Daten selbst IST und ohne Lesen verstanden
wird. Der Rahmen ist bei allen gleich, nur das Objekt wechselt: Kopfzeile
oben links, die eine Zahl, das Objekt, eine Bedeutungszeile, eine kleine
Datumszeile mit Messzeit und Herkunft, unten die Signatur (Falke, KASPA
PULSE, Pulslinie mit einer EKG-Zacke in #49EACB). Das Logo steht nur unten.
Hoechstens vier Texte. Keine Verlaeufe, kein Glow, keine Rahmen, Balken ab
null. 1080x1350, Vorschau 390 px.

LOOK-TAKT SEIT 15.10.2026 (Ben). Drei Looks, dunkel, hell und teal, Farben
in look_takt.LOOKS. Je Kanal (instagram, threads, x, discord) ein eigenes
Bild im Look aus seinem Takt dunkel, hell, teal, hell; der Speicher ist
data/look-takt.json. Die Form kommt weiter aus dem Wochentag. Schriften
eingebettet (Archivo, IBM Plex Mono, IBM Plex Sans). Groessen nach der
Feed-Tabelle: Kopf 64, grosse Zahl ab 200, alles Kleine ab 34, Rand 60,
Fusszeile mittig. Zwei Diagramme nie nebeneinander (GERUEST).

ELF FORMEN, jede mit eigener Vorlage (FORMEN unten) und eigener Messung:

   1  Wochenzahl        montags fest. Adressen mit mindestens 100 KAS
                        oder Hashrate gegen die Vorwoche, im Lauf gemessen
                        (week-input.json steht um 07:30 noch auf der Vorwoche)
   2  Entity X          Anteil am Umlauf plus letzte Bewegung, von der Kette
   3  Countdown         Tage bis zur naechsten Reward-Senkung, Anker-Arithmetik
   4  Massstab          Bloecke waehrend 8 Stunden Schlaf, je Herzschlag, aus der
                        einen im Lauf gemessenen Blockrate
   5  Miner-Oekonomie   neue Coins gegen Gebuehren, dieselben 30 Tage
   6  Aus der Kette     ein Fakt aus der Historie
   7  Community         Frage aus #data-requests, von Hand
                        (data/tagesgrafik-community.json)
   8  Sicherheit        Hashrate und Sicherheitsbudget, nie ein Angriff
   9  Adressen          Adressen ueber Schwellen mit Wochenbewegung
  10  Herkunft          kein Premine, kein Presale, kein Dev-Fund, gemint-Anteil
  11  Schlafende Coins  Anteil des Umlaufs, der seit 1 Jahr unbewegt ist, darin
                        seit 2 Jahren (Kaspalytics supply/inactive, Ben 30.09.2026)
  12  Boersen           geparkt, kein Code, bis die Boersensumme geklaert ist
                        (Kaspalytics 3.78B gegen unsere Labels 6.1B, docs/pruefung)
  13  Nodes             vorbereitet, gesperrt bis die Tagesreihe beschlossen ist

LUECKE BEI FORM 9. Ben wollte 1k, 10k, 100k und 1M KAS. Kaspalytics hat
Schwellen nur fuer 0,01, 1 und 100 KAS, 1000+ antwortet mit http 400
(address_thresholds_log.py, 22.09.2026). Die Rangliste (richlist_log.py)
reicht bis 284.576 KAS und ist Stufe 1, nur Archiv. Form 9 zeigt deshalb
100 und 1 KAS. Lieber eine Luecke als eine falsche Zeile.

FORM 5 LIVE STATT CSV. Die Monats-CSV liegt nur auf dem Pruef-Branch und
waere eingefroren. Gerechnet wird mit derselben Methode im selben Lauf:
Gebuehren je Tag von Kaspalytics, neue Coins je Tag aus dem Emissionsplan,
fuer genau dieselben Tage, Hashrate aus api.kaspa.org fuer dieselben Tage.

REGELN, vor jedem Rendern erzwungen (textpruefung()):
  die Datumszeile beginnt mit "<tag> <mon> <jahr>, <hh:mm> utc" und endet auf
  "counted by kaspa pulse" (nur eigene Zaehlung) oder "source ..." allein
  "%" statt "percent", Ziffern statt Zahlwoertern
  kein Doppelpunkt ausser in Uhrzeiten, kein Gedankenstrich, kein Pfeil
  keine Domain, kein Link (einzige Ausnahme ist das Explorer-Label gate.io)
  kein Kursziel, kein Dollar- oder Kurswert
  Wortliste: sold, buy, bought, purchase, dump, whale, because, motive ...
  Echtzeit-Woerter: around the clock, real time, every minute, instantly, live ...
  kein Vergleich mit einer anderen Chain (bitcoin, ethereum ...), nie
  "neue KAS" nur aus neue_kas(), immer mit Fenster
  Form 8 ohne Angreifer-Szenario (attack, 51, attacker ...)
  kein "never" und kein "record", "highest", "lowest" ohne Zeitraum
  X-Text in drei Zeilen, ohne Link, unter 240 Zeichen: Zeile 1 ohne
  Dezimalstelle, Zeile 3 eine Frage. Der Link steht nur im Feld antwort,
  seit 17.10.2026 der Kurzlink https://kaspapulse.com/x statt eines UTM-Links.
  Solange @gokugalax das Label von X traegt (X_LINKANTWORT nicht gesetzt,
  Ben 31.10.2026), hat auch die Antwort keinen Link und keine Domain, und sie
  wiederholt keine Zahl aus Bild oder Post (content_wache.antwort_verstoesse).

ROTATION (waehle_form()). Ereignis schlaegt Plan: Reward-Senkung in hoechstens
3 Tagen gibt Form 3, eine Entity-X-Bewegung ab 500.000 KAS in den letzten
24 Stunden Form 2, Montag Form 1. Sonst die Form, die in dieser Woche noch
nicht lief und in den letzten 30 Tagen am seltensten, bei Gleichstand die,
deren letzter Lauf am laengsten her ist. data/tagesgrafik-log.json haelt,
welche Form wann lief.

KOLLISION MIT DER ZAHL DES TAGES (v5, 30.09.2026). Vor der Wahl liest die
Rotation, welche Kennzahl number_of_day heute traegt (aus dem Log oder vorab
mit number_of_day_data.choose() gerechnet), und ueberspringt jede Form mit
derselben Kennzahl (NOTD_KENNZAHL, FORM_KENNZAHL). Ereignisse eingeschlossen.

GEGEN WAS? (v5). Jedes Objekt zeigt den Vergleich selbst: eine zweite Groesse
im selben Massstab, den Rest einer Flaeche oder vorher gegen nachher.

AUSGABE: PNG 1080x1350 je Kanal (das Instagram-Bild ohne Kanal im Namen,
dazu -threads, -x, -discord), Vorschau 390 px, Discord-Text, X-Text, die
Antwort unter dem X-Post und eine Zeile Selbstpruefung. Mit --senden geht die Kontrolle nach #ops-log und der X-Post als VON HAND nach #moderator-only (ops_melden)

ZWEITER VERSAND, OEFFENTLICH (Ben, 21.10.2026): mit --senden geht zusaetzlich
der Discord-Text mit dem Discord-Bild nach #daily-graphic, ueber das Secret
DISCORD_WEBHOOK_DAILY_GRAPHIC. Nur diese zwei Stuecke, nichts aus der
Kontrolle. Fehlt das Secret, wird nur protokolliert, ohne Abbruch.
#moderator-only bleibt vorerst als Kontrolle daneben stehen.

    python3 scripts/tagesgrafik.py --out /tmp/tg                 heute, rotiert
    python3 scripts/tagesgrafik.py --out /tmp/tg --form 4        eine Form
    python3 scripts/tagesgrafik.py --messen --form 4 > m.json    nur messen
    python3 scripts/tagesgrafik.py --aus m.json --out /tmp/tg    aus Messung
    python3 scripts/tagesgrafik.py --selftest
"""
import argparse
import html as html_mod
import base64
import datetime as dt
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

LOG = REPO / "data" / "tagesgrafik-log.json"
COMMUNITY = REPO / "data" / "tagesgrafik-community.json"
W, H = 1080, 1350
VORSCHAU = 390
REST = "https://api.kaspa.org"
UA = "kaspa-pulse-bot (+https://kaspapulse.com)"
TIMEOUT = 25
EX_ADR = "kaspa:qpz2vgvlxhmyhmt22h538pjzmvvd52nuut80y5zulgpvyerlskvvwm7n4uk5a"
GENESIS = "58c2d4199e21f910d1571d114969cecef48f09f934d42ccb6a281a15868f2999"
MONATE = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
X_ZEIT = "17:00"                     # Ben plant X um 17:00 Berlin
# #daily-graphic (Ben, 21.10.2026): die Grafik geht zusaetzlich oeffentlich
# raus. Die Adresse steht NUR im Secret DISCORD_WEBHOOK_DAILY_GRAPHIC, nie
# in einer Datei im Repo. Fehlt das Secret, wird nur protokolliert.
ENV_OEFFENTLICH = "DISCORD_WEBHOOK_DAILY_GRAPHIC"
# Fuer den Selbsttest: faengt die Anfrage ab, statt sie zu schicken.
OEFFNER = None
EX_EREIGNIS = 500000                 # KAS in 24 h, dann Form 2
CUT_EREIGNIS_TAGE = 3                # Reward-Senkung in hoechstens 3 Tagen, dann Form 3
GEB_MIN_TAGE = 25                    # weniger Gebuehrentage in 30, dann ist die Reihe gebrochen
GEB_FRIST_TAGE = 10                  # aelter nimmt der Monatsbau keinen Wert
GEB_ERINNERUNG_TAGE = 7              # so lange gebrochen, dann einmal erinnern
FREIGESCHALTET = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11}   # 13 erst nach Bens Beschluss


class Stop(Exception):
    """Diese Form kann heute nicht belegt werden. Lieber keine Grafik als
    eine falsche."""


# ------------------------------------------------------------------ werkzeug

def hole(url, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA,
                                                       "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as exc:                   # noqa: BLE001
            last = exc
            if i + 1 < tries:
                time.sleep(2 * (i + 1))
    raise Stop("abruf fehlgeschlagen %s (%s)" % (url, last))


def jetzt_utc():
    return dt.datetime.now(dt.timezone.utc)


def tag(d):
    """datum als "29 sep 2026"."""
    if isinstance(d, str):
        d = dt.date.fromisoformat(d[:10])
    return "%d %s %d" % (d.day, MONATE[d.month - 1], d.year)


def tag_kurz(d):
    if isinstance(d, str):
        d = dt.date.fromisoformat(d[:10])
    return "%d %s" % (d.day, MONATE[d.month - 1])


def stufe_satz(t):
    """'around 5 dec, an estimate, the step is set by daa score'."""
    import stufe_schaetzung
    return stufe_schaetzung.countdown(t)


def stufe_kurz(t):
    """'around 5 dec, estimate', die naechste Reward-Stufe nur als Schaetzung
    (Ben, 12.11.2026). Die Form kommt aus stufe_schaetzung.py."""
    import stufe_schaetzung
    return stufe_schaetzung.kurz(t)


def uhr(t):
    return t.strftime("%H:%M") + " utc"


def ganz(n):
    return "{:,}".format(int(round(float(n))))


def kas(v):
    v = float(v)
    if abs(v) >= 1e9:
        return "%.2fB KAS" % (v / 1e9)
    if abs(v) >= 1e6:
        return "%.2fM KAS" % (v / 1e6)
    return "%s KAS" % ganz(v)


def kurz(v):
    v = float(v)
    if abs(v) >= 1e9:
        return "%.2fB" % (v / 1e9)
    if abs(v) >= 1e6:
        return "%.2fM" % (v / 1e6)
    return ganz(v)


def berlin_jetzt():
    from zoneinfo import ZoneInfo
    fest = os.environ.get("TG_JETZT", "").strip()      # nur fuer trockenlaeufe
    if fest:
        return dt.datetime.fromisoformat(fest).astimezone(ZoneInfo("Europe/Berlin"))
    return dt.datetime.now(ZoneInfo("Europe/Berlin"))


# --------------------------------------------------------------- messungen
# Jede Messung gibt ein dict zurueck, das "messzeit_utc" traegt. Alles, was in
# einer Grafik steht, stammt aus genau einem solchen dict, also aus einem Lauf.

def m_supply():
    d = hole(REST + "/info/coinsupply")
    circ = float(d["circulatingSupply"]) / 1e8
    mx = float(d["maxSupply"]) / 1e8
    if not (1e10 < circ < mx <= 3e10):
        raise Stop("coinsupply unplausibel, circ %s max %s" % (circ, mx))
    return circ, mx


def m_balance(adr):
    d = hole(REST + "/addresses/%s/balance" % adr)
    return int(d["balance"]) / 1e8


_ROH = {}


def m_blockrate(sekunden=60):
    """Bloecke je Sekunde, gemessen als Zuwachs des virtuellen DAA-Scores."""
    a = hole(REST + "/info/blockdag")
    ta = time.time()
    time.sleep(sekunden)
    b = hole(REST + "/info/blockdag")
    tb = time.time()
    da, db = int(a["virtualDaaScore"]), int(b["virtualDaaScore"])
    bps = (db - da) / (tb - ta)
    if not 5 < bps < 15:
        raise Stop("blockrate unplausibel %.2f" % bps)
    # Rohzahl fuers Log (Ben, 27.10.2026): die gezaehlte Zahl selbst, nicht nur
    # die Rate. Aus bps und blockrate_sek liess sie sich nicht zurueckrechnen,
    # weil das echte Fenster ein paar Zehntel ueber BLOCKRATE_SEK liegt.
    _ROH.clear()
    _ROH.update({"daa_start": da, "daa_zuwachs": db - da, "fenster_sek": round(tb - ta, 3)})
    # auch ins job-log, ein handlauf ohne senden schreibt kein log
    print("blockrate roh, daa %d bis %d, gezaehlt %d in %.3f s, %s utc" % (
        da, db, db - da, tb - ta, dt.datetime.fromtimestamp(ta, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")))
    return bps, db


def m_entityx_bewegungen(tage=7):
    """Alle Transaktionen von Entity X der letzten `tage` Tage, netto je
    Transaktion (Eingaenge von Entity X minus Ausgaenge an Entity X), wie
    entity_x_outflows.py."""
    ab_ms = int((jetzt_utc() - dt.timedelta(days=tage)).timestamp() * 1000)
    txs, before = [], 0
    for _ in range(10):
        url = (REST + "/addresses/%s/full-transactions-page?limit=100"
               "&resolve_previous_outpoints=light" % EX_ADR)
        if before:
            url += "&before=%d" % before
        seite = hole(url)
        if not seite:
            break
        txs += seite
        aeltester = min(t.get("block_time") or 0 for t in seite)
        if aeltester < ab_ms:
            break
        before = aeltester
    gesehen, zeilen = set(), []
    for t in txs:
        tid, bt = t.get("transaction_id"), t.get("block_time") or 0
        if tid in gesehen or bt < ab_ms or t.get("is_accepted") is False:
            continue
        gesehen.add(tid)
        rein = sum(float(o.get("amount", 0)) for o in t.get("outputs") or []
                   if (o.get("script_public_key_address") or o.get("address")) == EX_ADR) / 1e8
        raus = 0.0
        for i in t.get("inputs") or []:
            if i.get("previous_outpoint_address") is None:
                raise Stop("eingang ohne adresse in %s, netto nicht belegbar" % tid)
            if i.get("previous_outpoint_address") == EX_ADR:
                raus += float(i.get("previous_outpoint_amount") or 0) / 1e8
        zeilen.append({"zeit_utc": dt.datetime.fromtimestamp(bt / 1000, dt.timezone.utc)
                       .isoformat(timespec="seconds"), "tx": tid, "netto": rein - raus})
    zeilen.sort(key=lambda z: z["zeit_utc"])
    return zeilen


def reward_plan():
    import number_of_day_data as nod
    return nod


def m_kl_reihe(pfad, name, art):
    """Kaspalytics-Tagesreihe {datum: wert}, stichtag wie in kaspalytics.py."""
    import kaspalytics as k
    d = k.hole(pfad)
    werte = k.reihe(d, name) if name else (d.get("datasets") or [{}])[0].get("data") or []
    aus = {}
    for lab, v in zip(d.get("labels") or [], werte):
        if v is None:
            continue
        try:
            aus[k.stichtag(lab, art).isoformat()] = float(v)
        except ValueError:
            continue
    return aus


# Eine Hashrate je Lauf (Ben, 30.09.2026): jede Form nimmt das Tagesmittel aus
# /info/hashrate/history, einmal geholt. Keine Momentmessung daneben, damit
# nie ein Tageswert und ein Momentwert ungekennzeichnet in einem Bild stehen.
_HASHRATE = {}


def m_hashrate_tage():
    """Tagesmittel der Hashrate in TH/s aus api.kaspa.org/info/hashrate/history."""
    if "tage" not in _HASHRATE:
        roh = hole(REST + "/info/hashrate/history")
        je = {}
        for x in roh:
            t = dt.datetime.fromtimestamp(x["timestamp"] / 1000, dt.timezone.utc)
            je.setdefault(t.date().isoformat(), []).append(x["hashrate_kh"] / 1e9)
        _HASHRATE["tage"] = {d: sum(v) / len(v) for d, v in je.items()}
    return _HASHRATE["tage"]


def emission_am_tag(datum):
    """Neue KAS an einem UTC-Tag aus dem Emissionsplan, eine Senkung innerhalb
    des Tages wird sekundengenau geteilt."""
    nod = reward_plan()
    a = dt.datetime.combine(dt.date.fromisoformat(datum), dt.time(), dt.timezone.utc).timestamp()
    e = a + 86400
    summe, t = 0.0, a
    while t < e:
        cur, _, nxt = nod.reward_state(t)
        bis = min(e, nxt)
        summe += cur * nod.BPS * (bis - t)
        t = bis
    return summe


# ------------------------------------------------------------ die formen
# Jede Form: messen(now) -> werte (json-faehig), vorlage(werte, now) -> seite.
# Die Seite hat genau vier Texte (kopf, zahl, bedeutung, datumszeile) und ein
# Objekt, das die Daten IST (objekt(x, y, w, h) -> svg). Rahmen fuer alle
# gleich: Kopf oben links, Zahl, Objekt, Bedeutung, Datumszeile, Signatur.
#
# HERKUNFT (Ben, 29.09.2026). "counted by kaspa pulse" steht nur, wo wir die
# gezeigte Zahl selbst aus Kettendaten oder dem Emissionsplan gerechnet
# haben. Steckt eine Kaspalytics-Zahl darin, steht allein die Quelle.
SELBST = "counted by kaspa pulse"
# form 6, der daa score aus /info/blockdag (virtualDaaScore)
QUELLE_DAA = "source kaspa rest api"
# Werte aus festen Protokollregeln (Ben, 9.11.2026): der Reward-Cut-Countdown
# kommt aus dem Emissionsplan, gezaehlt wird dort nichts.
RECHNUNG = "computed by kaspa pulse from the emission schedule"
# x-termin und aufforderung zum teilen im discord-text (Ben, 9.11.2026)
DISCORD_KOEDER = re.compile(r"\bit\s+goes\s+on\s+x\b|\bshare\s+it\s+first\b", re.I)
# Die Datumszeile darf zwei Zeilen fuellen, nicht mehr. 140 Zeichen sind bei
# 30 px gut zwei Zeilen auf 952 px Breite (Form 9 im Selbsttest hat 133).
DATUMSZEILE_MAX = 140

# Farben (Hausnorm seit 29.09.2026): Hintergrund, Akzent, und genau ein
# dritter Ton fuer den "Rest" der Daten. Weiss nur fuer Kopf und Zahl.
BG, AK, RESTTON, WEISS = "#080B0F", "#49EACB", "#2B7A6C", "#FFFFFF"
# Seit dem Look-Takt (Ben, 15.10.2026) setzt look_setzen() diese Farben je
# Bild aus look_takt.LOOKS. TEXT2 ist die zweite Textfarbe (Datum, kleine
# Beschriftung), MARK die Markierung (Pulslinie).
TEXT2, MARK, LOOK = "#A9B7B4", "#49EACB", "dunkel"
ZAHL = WEISS


def look_setzen(name):
    """Stellt alle Farben auf einen Look. Die Vorlagen lesen die Farben beim
    Zeichnen, also gilt der Look fuer das naechste html()."""
    global BG, AK, RESTTON, WEISS, AK_DUNKEL, TEXT2, MARK, LOOK, ZAHL
    import look_takt
    lk = look_takt.look(name)
    BG, AK, RESTTON, WEISS = lk["grund"], lk["akzent"], lk["rest"], lk["text"]
    ZAHL = lk.get("zahl", lk["text"])
    AK_DUNKEL, TEXT2, MARK, LOOK = lk["akzent2"], lk["text2"], lk["markierung"], name


def schrift(farbe):
    """Textfarbe zu einer Datenfarbe. Der Resteton ist im hellen und im
    Teal-Look zu blass fuer Schrift, dort steht TEXT2. Ebenso der dunkle
    Akzent der Form 11: im hellen Look 5.7:1, im Teal-Look 6.7:1, die Wache
    stoppte das Bild (29.10.2026). Die Farbe zeigt das Kaestchen davor."""
    return TEXT2 if farbe in (RESTTON, AK_DUNKEL) else farbe

# Eine Blockrate je Lauf, fuer jede Form, die eine braucht, ueber 10 Minuten
# gemessen (Ben, 30.09.2026). 60 Sekunden schwankten zwischen 9.75 und 9.93.
BLOCKRATE_SEK = 600
_BLOCKRATE = {}


def blockrate():
    if "bps" not in _BLOCKRATE:
        _BLOCKRATE["bps"], _BLOCKRATE["daa"] = m_blockrate(BLOCKRATE_SEK)
    return _BLOCKRATE["bps"], _BLOCKRATE["daa"]


def neue_kas(von, bis):
    """DIE Rechnung fuer "neue KAS" in jeder Form (Ben, 29.09.2026): Summe des
    Emissionsplans ueber die vollen UTC-Tage von..bis (beide eingeschlossen).
    Gibt (summe, tage) zurueck. Eine Tageszahl im Bild ist summe / tage, und
    das Fenster steht immer dabei."""
    a, b = dt.date.fromisoformat(von), dt.date.fromisoformat(bis)
    tage = [(a + dt.timedelta(days=i)).isoformat() for i in range((b - a).days + 1)]
    return sum(emission_am_tag(d) for d in tage), len(tage)


def gestern(now):
    return (now.date() - dt.timedelta(days=1)).isoformat()


# --------------------------------------------------------------- objekte

def o_punkte(x, y, w, h, n, farbe=None, hervor=0, hervor_farbe=None, r=0.36):
    """n Punkte im Raster, so gross wie das Feld es erlaubt. Die letzten
    `hervor` Punkte in hervor_farbe."""
    farbe, hervor_farbe = farbe or AK, hervor_farbe or AK
    if n <= 0:
        return ""
    best = None
    for spalten in range(1, n + 1):
        zeilen = math.ceil(n / spalten)
        z = min(w / spalten, h / zeilen)
        if best is None or z > best[0]:
            best = (z, spalten, zeilen)
        if spalten * z > w and z < best[0]:
            break
    z, spalten, zeilen = best
    x0 = x + (w - spalten * z) / 2
    s = []
    for i in range(n):
        f = hervor_farbe if i >= n - hervor else farbe
        s.append("<circle cx='%.1f' cy='%.1f' r='%.2f' fill='%s'/>"
                 % (x0 + (i % spalten) * z + z / 2, y + (i // spalten) * z + z / 2, z * r, f))
    return "".join(s)


def o_waffel(x, y, w, h, pct, n=10):
    gap = 8
    feld = min(w, h)
    q = (feld - (n - 1) * gap) / n
    x0 = x + (w - feld) / 2
    s = []
    for i in range(n * n):
        xx, yy = x0 + (i % n) * (q + gap), y + (i // n) * (q + gap)
        anteil = max(0.0, min(1.0, pct - i))
        s.append("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' rx='4' fill='%s'/>"
                 % (xx, yy, q, q, RESTTON))
        if anteil > 0:
            s.append("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' rx='4' fill='%s'/>"
                     % (xx, yy, q * anteil, q, AK))
    return "".join(s)


def o_saeulen(x, y, w, h, werte, hervor_index, zahl_platz=0):
    """Saeulen ab null, alle im Resteton, eine in Akzent. zahl_platz haelt
    rechts Platz frei (Form 3, die Zahl steht neben der Stufe)."""
    n = len(werte)
    gap = 6
    bw = (w - zahl_platz - gap * (n - 1)) / n
    hi = max(werte)
    s = []
    for i, v in enumerate(werte):
        hh = h * v / hi
        s.append("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' rx='4' fill='%s'/>"
                 % (x + i * (bw + gap), y + h - hh, bw, hh, AK if i == hervor_index else RESTTON))
    return "".join(s), bw, gap


def o_zwei_saeulen(x, y, w, h, links, rechts):
    """Zwei Saeulen ab null im selben Massstab, je mit kleiner Beschriftung
    darunter. links und rechts sind (wert, text, farbe). Die Prueffrage
    "gegen was?" (Ben, 30.09.2026): das Bild zeigt die Bezugsgroesse selbst."""
    unter, bw, gap = 60, 300, 120
    x0 = x + (w - 2 * bw - gap) / 2
    hi = max(links[0], rechts[0])
    s = ""
    for i, (v, text, farbe) in enumerate((links, rechts)):
        hs = max((h - unter) * v / hi, 4)
        s += ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' rx='4' fill='%s'/>"
              % (x0 + i * (bw + gap), y + h - unter - hs, bw, hs, farbe))
        s += ("<text x='%.1f' y='%.1f' fill='%s' font-size='34' text-anchor='middle'>%s</text>"
              % (x0 + i * (bw + gap) + bw / 2, y + h - 12, schrift(farbe), text))
    return s


def o_flaeche_linie(x, y, w, h, werte):
    """Flaeche ab null im Resteton, Linie in Akzent, letzter Punkt markiert."""
    hi = max(werte) * 1.08
    n = len(werte)
    w = w - 10                       # der endpunkt (r 10) bleibt aus dem rand
    pts = [(x + w * i / (n - 1), y + h - h * v / hi) for i, v in enumerate(werte)]
    linie = " ".join("%.1f,%.1f" % p for p in pts)
    return ("<polygon points='%.1f,%.1f %s %.1f,%.1f' fill='%s'/>"
            "<polyline points='%s' fill='none' stroke='%s' stroke-width='3' stroke-linejoin='round'/>"
            "<circle cx='%.1f' cy='%.1f' r='10' fill='%s'/>"
            % (x, y + h, linie, x + w, y + h, RESTTON, linie, AK, pts[-1][0], pts[-1][1], AK))


# --------------------------------------------------------------- form 1

def messen_1(now):
    """Wochenzahl. Zwei Kandidaten, beide im Lauf gemessen: Adressen mit
    mindestens 100 KAS (Kaspalytics) und Hashrate (api.kaspa.org,
    Tagesmittel). Je 8 Tage, gestern gegen 7 Tage davor.

    Nicht aus data/week-input.json: die Montagsroutine schreibt die Datei
    gegen 08:40 Berlin, um 07:30 steht dort noch die Vorwoche."""
    kand = []
    tage = [(now.date() - dt.timedelta(days=i)).isoformat() for i in range(8, 0, -1)]
    try:
        # ab 100 KAS, die schwelle steht im pfad der quelle (Ben, 28.10.2026)
        h = m_kl_reihe("distribution/kas-threshold/100+", "Addresses", "bestand")
        if all(d in h for d in tage):
            kand.append({"was": "holders", "reihe": [h[d] for d in tage], "tage": tage})
    except Exception as exc:                        # noqa: BLE001
        print("form 1, holders nicht belegt: %s" % exc)
    try:
        if "hashrate" in GESPERRTE_KENNZAHLEN:
            raise Stop("die zahl des tages zeigt heute die hashrate")
        hr = m_hashrate_tage()
        if all(d in hr for d in tage):
            kand.append({"was": "hashrate", "reihe": [hr[d] / 1000 for d in tage], "tage": tage})
    except Exception as exc:                        # noqa: BLE001
        print("form 1, hashrate nicht belegt: %s" % exc)
    if not kand:
        raise Stop("keine wochenzahl belegt")
    return {"kandidaten": kand}


def vorlage_1(w, now):
    for k in w["kandidaten"]:
        k["pct"] = 100 * (k["reihe"][-1] / k["reihe"][0] - 1)
    k = max(w["kandidaten"], key=lambda x: x["pct"])
    r, t = k["reihe"], k["tage"]
    if k["was"] == "holders":
        bed = "addresses with at least 100 KAS, %s against %s" % (tag_kurz(t[-1]), tag_kurz(t[0]))
        her = "source kaspalytics address counts"
        zus = "one column per day, from zero"
    else:
        bed = "daily hashrate, %s against %s" % (tag_kurz(t[-1]), tag_kurz(t[0]))
        her = "source kaspa rest api hashrate"
        zus = "daily hashrate, one column per day, from zero"

    def objekt(x, y, ww, hh):
        # nur zwei saeulen, der erste und der letzte tag, ab null, die
        # rechte hell, beide klein beschriftet (Ben, 30.09.2026, v4)
        unter, bw, gap = 52, 300, 120
        x0 = x + (ww - 2 * bw - gap) / 2
        hi = max(r[0], r[-1])
        s = ""
        for i, (v, farbe) in enumerate(((r[0], RESTTON), (r[-1], AK))):
            hs = (hh - unter) * v / hi
            s += ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' rx='4' fill='%s'/>"
                  % (x0 + i * (bw + gap), y + hh - unter - hs, bw, hs, farbe))
            s += ("<text x='%.1f' y='%.1f' fill='%s' font-size='34' text-anchor='middle'>%s</text>"
                  % (x0 + i * (bw + gap) + bw / 2, y + hh - 10, schrift(farbe), tag_kurz(t[-1 if i else 0])))
        return s
    ganzzahl = abs(round(k["pct"]))
    wie = "rose" if k["pct"] > 0 else "fell"
    if k["was"] == "holders":
        n = r[-1] - r[0]
        x1 = "kaspa %s %s addresses with at least 100 KAS in one week." % (
            "gained" if n >= 0 else "lost", ganz(abs(n)))
        x2 = "%s against %s, source kaspalytics address counts" % (tag_kurz(t[-1]), tag(t[0]))
        x3 = "how many is that a day?"
        einord = "that is about %s %s a day over those 7 days" % (ganz(abs(n) / 7), "more" if n >= 0 else "fewer")
        pointe = "the count went up, not down" if n > 0 else "the count went down in those 7 days"
        aufl = ("%s in 7 days is about %s a day. source kaspalytics, %s on %s and %s on %s." % (
            ganz(abs(n)), ganz(abs(n) / 7), ganz(r[-1]), tag_kurz(t[-1]), ganz(r[0]), tag_kurz(t[0])))
    else:
        x1 = ("kaspa hashrate %s %d%% in one week." % (wie, ganzzahl) if ganzzahl
              else "kaspa hashrate held within 1% of the week before.")
        x2 = "daily average, %s against %s, source kaspa rest api" % (tag_kurz(t[-1]), tag(t[0]))
        x3 = "how many hashes is that?"
        einord = "on %s the network averaged %.1f PH/s, on %s it was %.1f PH/s" % (
            tag_kurz(t[-1]), r[-1], tag_kurz(t[0]), r[0])
        pointe = ("more work behind the same 10 blocks a second" if k["pct"] > 0
                  else "the same 10 blocks a second, with %s work behind them" % (
                      "less" if k["pct"] < 0 else "as much"))
        aufl = ("on %s the network averaged %.1f PH/s, that is %s quadrillion hashes every second. "
                "on %s the average was %.1f PH/s." % (tag_kurz(t[-1]), r[-1], ganz(r[-1]),
                                                      tag_kurz(t[0]), r[0]))
    return {"kopf": "THIS WEEK", "zahl": "%+.1f%%" % k["pct"], "bedeutung": bed,
            "zusatz": zus.replace("one column per day", "first and last day"), "herkunft": her,
            "objekt": objekt, "x1": x1, "x2": x2, "x3": x3, "aufloesung": aufl,
            "einordnung": einord, "pointe": pointe,
            "pruefung": ("ja, %s steigt gegen die Vorwoche, und die Saeulen zeigen es ab null"
                         % k["was"]) if k["pct"] > 0 else
                        "nein, %s ist gegen die Vorwoche gefallen" % k["was"]}


# --------------------------------------------------------------- form 2

def messen_2(now):
    circ, _ = m_supply()
    bal = m_balance(EX_ADR)
    # seit 12.12.2026 steht entity x auf 0 KAS (Ben, 12.12.2026): dann faellt
    # form 2 aus der rotation, statt durch null zu teilen oder 0.00% zu zeigen
    if not bal > 0:
        raise Stop("entity x kontostand %s KAS laut kaspa rest api" % kurz(bal))
    bew = m_entityx_bewegungen(7)
    return {"circ": circ, "bal": bal, "bewegungen": bew}


def ex_24h(w, now):
    grenze = (now - dt.timedelta(hours=24)).isoformat(timespec="seconds")
    return [b for b in w["bewegungen"] if b["zeit_utc"] >= grenze and abs(b["netto"]) >= EX_EREIGNIS]


STREIFEN_MIN_390 = 3      # px in der 390er vorschau, darunter kein streifen


def streifen_breite(seite, w, netto):
    """Breite des Bewegungsstreifens am Wallet-Quadrat. Flaechentreu im
    Massstab des Umlaufs: Kante des Wallet-Quadrats mal Bewegung / Guthaben
    (Ben, 30.09.2026)."""
    wa = seite * math.sqrt(w["bal"] / w["circ"])
    return wa, wa * abs(netto) / w["bal"]


def vorlage_2(w, now):
    """Die Wallet als Flaeche im Umlauf, beide im selben Flaechenmassstab.
    Die letzte Bewegung ist ein heller Streifen an der Kante des
    Wallet-Quadrats, im selben Massstab. Ist er in der 390er Vorschau unter
    3 px, faellt er weg und die Bewegung steht nur in der Bedeutungszeile.
    Kein Dollarwert."""
    anteil = 100 * w["bal"] / w["circ"]
    gross = [b for b in w["bewegungen"] if abs(b["netto"]) >= 100000]
    ereignis = ex_24h(w, now)
    b = max(ereignis, key=lambda x: abs(x["netto"])) if ereignis else (gross[-1] if gross else None)
    # die seite des umlauf-quadrats haengt nur an der objektzone, siehe html()
    _, oy, ow, oh = objektzone(zahlgroesse("%.2f%%" % anteil))
    seite = min(ow * 0.78, oh)
    streifen = False
    if b:
        _, sb = streifen_breite(seite, w, b["netto"])
        streifen = sb * VORSCHAU / W >= STREIFEN_MIN_390
        t = dt.datetime.fromisoformat(b["zeit_utc"])
        wie = "left" if b["netto"] < 0 else "came in"
        bed = "of all KAS sits in one wallet. %s KAS %s on %s%s" % (
            kurz(abs(b["netto"])), wie, tag_kurz(t.date()), ", the bright strip" if streifen else "")
        x2 = "%s KAS %s it on %s, %s, counted on chain" % (
            kurz(abs(b["netto"])), "left" if b["netto"] < 0 else "came into", tag(t.date()), uhr(t))
    else:
        bed = "of all KAS sits in one wallet, no move above 100,000 KAS in 7 days"
        x2 = "no move above 100,000 KAS in the 7 days to %s, counted on chain" % tag(now.date())

    def objekt(x, y, ww, hh):
        seite = min(ww * 0.78, hh)
        s = ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' rx='4' fill='%s'/>"
             % (x, y, seite, seite, RESTTON))
        wa = seite * math.sqrt(w["bal"] / w["circ"])
        if streifen:
            # kam etwas herein, ist der streifen teil des guthabens und liegt
            # innen an der rechten kante; ging etwas hinaus, liegt er aussen.
            _, sb = streifen_breite(seite, w, b["netto"])
            innen = b["netto"] > 0
            s += ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' fill='%s'/>"
                  % (x, y, wa - (sb + 4 if innen else 0), wa, AK))
            s += ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' fill='%s'/>"
                  % (x + (wa - sb if innen else wa + 4), y, sb, wa, AK))
        else:
            s += ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' rx='4' fill='%s'/>"
                  % (x, y, wa, wa, AK))
        return s
    return {"kopf": "ENTITY X MOVED" if ereignis else "ENTITY X", "zahl": "%.2f%%" % anteil,
            "bedeutung": bed, "zusatz": "areas to scale, the big square is all KAS in circulation",
            "streifen": streifen, "herkunft": SELBST, "objekt": objekt,
            "x1": "one wallet holds about 1 in %d of all KAS in circulation." % round(w["circ"] / w["bal"]),
            "x2": x2, "x3": "how many KAS is that?",
            # die stimm-texte fragen anders, die alte schlussfrage bleibt nur im x-text
            "frage": "would you have guessed 1 in %d?" % round(w["circ"] / w["bal"]),
            "einordnung": "the address is public, so anyone can check its balance on the chain",
            "pointe": "one address, out in the open",
            "aufloesung": "%s KAS sit in that one wallet on %s, %.2f%% of the %s KAS in circulation. "
                          "its address is public, and we check it several times a day." % (
                              ganz(w["bal"]), tag_kurz(now.date()), anteil, kurz(w["circ"])),
            "pruefung": "nein, eine Wallet-Bewegung wird als Nachricht geteilt, nicht zum Angeben. "
                        "Die Form bleibt, weil Halter sie sehen wollen"}


# --------------------------------------------------------------- form 3

def daa_schritt_ts(now, daa=None):
    """Der naechste Schritt als Zeitpunkt, geschaetzt aus dem DAA-Score am
    Morgen (Ben, 23.11.2026): Ziel-Score nach kaspa_reward_prognose, die
    restlichen Scores bei 10 je Sekunde. None, wenn der Score nicht kommt."""
    import kaspa_reward_prognose as krp
    try:
        daa = int(daa if daa is not None else hole(REST + "/info/blockdag")["virtualDaaScore"])
    except Exception as exc:                               # noqa: BLE001
        print("daa-score nicht erreichbar (%s), der schritt kommt aus dem emissionsplan" % type(exc).__name__)
        return None
    _, ziel = krp.naechster(daa)
    return now.timestamp() + (ziel - daa) / 10.0


def messen_3(now, daa=None):
    nod = reward_plan()
    cur, nxt, nxt_ts = nod.reward_state(now.timestamp())
    plan_ts = nxt_ts
    geschaetzt = daa_schritt_ts(now, daa)
    # nur eine schaetzung, die zum plan passt (hoechstens zwei tage daneben)
    if geschaetzt is not None and abs(geschaetzt - plan_ts) < 2 * 86400:
        nxt_ts = geschaetzt
    # fuenf vergangene stufen, die laufende, die naechste
    stufen = [nod.reward_state(nxt_ts - (k + 0.5) * nod.STEP)[0] for k in range(5, -1, -1)]
    if abs(stufen[-1] - cur) > 1e-9:
        raise Stop("treppe passt nicht zur laufenden stufe")
    return {"cur": cur, "nxt": nxt, "nxt_ts": nxt_ts, "plan_ts": plan_ts, "stufen": stufen + [nxt],
            "aus_daa": nxt_ts != plan_ts}


def cut_tage(w, now):
    return (w["nxt_ts"] - now.timestamp()) / 86400


def vorlage_3(w, now):
    t = dt.datetime.fromtimestamp(w["nxt_ts"], dt.timezone.utc)
    tage = math.ceil(cut_tage(w, now))
    zahl = "%d day%s" % (tage, "" if tage == 1 else "s")

    def objekt(x, y, ww, hh):
        platz = 330
        s, bw, gap = o_saeulen(x, y, ww, hh, w["stufen"], len(w["stufen"]) - 1, zahl_platz=platz)
        # die zahl steht neben der naechsten stufe, nicht darueber
        xs = x + len(w["stufen"]) * (bw + gap) + 24
        ys = y + hh - hh * w["stufen"][-1] / max(w["stufen"])
        # die tage bis zur stufe sind eine schaetzung, die stufe haengt am daa
        # score (Ben, 20.11.2026): "about" ueber der zahl, "estimate" darunter
        s += ("<text x='%.1f' y='%.1f' fill='%s' font-family='Archivo' font-weight='800' "
              "font-size='64'>about</text>" % (xs + 6, ys - 24, WEISS))
        s += ("<text x='%.1f' y='%.1f' fill='%s' font-family='Archivo' font-weight='900' "
              "font-size='220' letter-spacing='-6' data-rolle='zahl'>%d</text><text x='%.1f' y='%.1f' "
              "fill='%s' font-family='Archivo' font-weight='800' font-size='64'>day%s</text>"
              "<text x='%.1f' y='%.1f' fill='%s' font-family='Archivo' font-weight='800' "
              "font-size='64'>estimate</text>"
              % (xs, ys + 150, WEISS, tage, xs + 6, ys + 222, WEISS, "" if tage == 1 else "s",
                 xs + 6, ys + 294, WEISS))
        # die beiden letzten stufen tragen ihren wert, klein ueber der saeule
        # (Ben, 02.10.2026). kein eigenes textelement der seite, die zahl
        # bleibt die einzige grosse zahl, die fusszeile bleibt.
        n = len(w["stufen"])
        for i, farbe in ((n - 2, RESTTON), (n - 1, AK)):
            v = w["stufen"][i]
            s += ("<text x='%.1f' y='%.1f' fill='%s' font-size='34' font-weight='600' "
                  "text-anchor='middle'>%.2f</text>" % (x + i * (bw + gap) + bw / 2,
                                                       y + hh - hh * v / max(w["stufen"]) - 14, schrift(farbe), v))
        return s
    return {"kopf": "NEXT REWARD CUT", "zahl": zahl, "zahl_im_objekt": True,
            # die naechste stufe nur als schaetzung, ohne uhrzeit (Ben, 12.11.2026)
            "bedeutung": "KAS per block, one step a month. the next step %s" % stufe_kurz(t),
            "zusatz": "from zero",
            "herkunft": RECHNUNG, "objekt": objekt,
            # die feste formulierung (Ben, 23.11.2026), stufe_schaetzung.countdown
            "stufe_satz": stufe_satz(t),
            "x1": "kaspa cuts its block reward again in about %s, %s." % (zahl, stufe_satz(t)),
            "x2": "as of %s, %s" % (tag(now.date()), RECHNUNG),
            "x3": "how often does that happen?",
            "einordnung": "the reward steps down once a month, and 12 steps halve it",
            "pointe": "no vote needed, the schedule sets the date",
            "aufloesung": "once a month, and 12 steps halve the reward. the next step, %s, takes it from "
                          "%.2f to %.2f KAS per block." % (stufe_kurz(t), w["cur"], w["nxt"]),
            "pruefung": "ja, knappe Terminzahl mit Datum, Halter teilen Countdowns gern"}


# --------------------------------------------------------------- form 4

RUHEPULS, SCHLAF_H = 60, 8

# ALLTAG AM DIENSTAG UND FREITAG (Ben, 07.12.2026, Wochenbilanz 6.12.). Das
# Bild vom 3.12. ("285,000 blocks while you slept") erreichte 2,027 Konten,
# Bilder mit nackter Zahl 23 bis 61. Ab Fr 11.12.2026 traegt das Bild am
# Dienstag und Freitag im ersten Satz einen Vergleich aus dem Alltag mit einer
# Zeitangabe: die Rotation nimmt an diesen Tagen Form 4, und die Bloecke
# werden auf den Zeitraum umgerechnet. Freitag die Nacht (8 Stunden),
# Dienstag die Mittagspause (30 Minuten). Die Blockrate ist im Lauf gemessen,
# also steht "counted by kaspa pulse" dabei, nicht "computed". Die uebrigen
# Tage bleiben wie bisher, auch Form 4 aus der Rotation bleibt die Nacht.
ALLTAG_AB = dt.date(2026, 12, 11)
ALLTAG_TAGE = {1: "mittag", 4: "schlaf"}          # weekday() 1 = di, 4 = fr
ALLTAG_ZEITRAUM = {
    # name: (minuten, kopf, im satz, objekt-wort, frage, pointe)
    "schlaf": (SCHLAF_H * 60, "WHILE YOU SLEPT", "while you slept", "%d hours" % SCHLAF_H,
               "how many did you sleep through?", "the chain did not take the night off"),
    "mittag": (30, "YOUR LUNCH BREAK", "during your lunch break", "30 minutes",
               "how many fit into your lunch break?", "the chain did not take a lunch break"),
}


def alltag_tag(d):
    """Der Zeitraum fuer diesen Berliner Tag, wenn er ein Alltagstag ist
    (Dienstag oder Freitag ab ALLTAG_AB), sonst None."""
    return ALLTAG_TAGE.get(d.weekday()) if d >= ALLTAG_AB else None


def messen_4(now):
    bps, daa = blockrate()
    from zoneinfo import ZoneInfo
    tag_b = now.astimezone(ZoneInfo("Europe/Berlin")).date()
    return {"bps": bps, "daa": daa, "sek": BLOCKRATE_SEK, "zeitraum": alltag_tag(tag_b) or "schlaf"}


def vorlage_4(w, now):
    """Zwei Balken ab null im selben Zeitraum: deine Herzschlaege gegen
    die Bloecke, der Bloecke-Balken hell (Ben, 30.09.2026, v5). Die Bloecke
    aus der einen Blockrate, ueber 10 Minuten gemessen. Der Zeitraum ist die
    Nacht (8 Stunden) oder am Dienstag die Mittagspause (30 Minuten)."""
    minuten, kopf, alltag, dauer, frage, pointe = ALLTAG_ZEITRAUM[w.get("zeitraum") or "schlaf"]
    bloecke = w["bps"] * minuten * 60
    schlaege = RUHEPULS * minuten
    je_schlag = bloecke / schlaege
    runden = -3 if bloecke >= 100000 else -2

    def objekt(x, y, ww, hh):
        return o_zwei_saeulen(x, y, ww, hh,
                              (schlaege, "your heartbeats, %s" % ganz(schlaege), RESTTON),
                              (bloecke, "blocks, %s" % ganz(round(bloecke, runden)), AK))
    return {"kopf": kopf, "zahl": ganz(round(bloecke, runden)), "alltag": alltag,
            "bedeutung": "%.0f blocks for every heartbeat %s" % (je_schlag, alltag),
            "zusatz": "the same %s, from zero, resting pulse %d assumed" % (dauer, RUHEPULS),
            "herkunft": SELBST, "objekt": objekt,
            "x1": "kaspa added %s blocks %s." % (ganz(round(bloecke, runden)), alltag),
            "x2": "%s at the block rate we measured over %d minutes, %s, %s" % (
                dauer, w.get("sek", BLOCKRATE_SEK) // 60, tag(now.date()), uhr(now)),
            "x3": frage,
            "einordnung": "at a resting pulse of %d that is about %.0f blocks for every heartbeat" % (
                RUHEPULS, je_schlag),
            "pointe": pointe,
            "aufloesung": "about %.0f for every heartbeat, at a resting pulse of %d that is %s beats "
                          "in %s. we measured %.2f blocks per second over %d minutes." % (
                              je_schlag, RUHEPULS, ganz(schlaege), dauer, w["bps"],
                              w.get("sek", BLOCKRATE_SEK) // 60),
            "pruefung": "ja, die Bloecke stehen im Bild neben dem eigenen Herzschlag"}


# --------------------------------------------------------------- form 5

def messen_5(now):
    """30 volle UTC-Tage bis gestern. Gebuehren und neue Coins fuer dieselben
    Tage; ein Tag ohne Gebuehrenwert faellt aus Zaehler UND Nenner."""
    bis = now.date() - dt.timedelta(days=1)
    tage = [(bis - dt.timedelta(days=i)).isoformat() for i in range(30)]
    fees = m_kl_reihe("transactions/accepted/fees/total", None, "fluss")
    mit = sorted(d for d in tage if d in fees)
    if len(mit) < GEB_MIN_TAGE:
        raise Stop("nur %d von 30 tagen mit gebuehr, %d gebraucht" % (len(mit), GEB_MIN_TAGE))
    f = sum(fees[d] for d in mit)
    e = sum(neue_kas(d, d)[0] for d in mit)
    return {"tage": len(mit), "von": mit[0], "bis": mit[-1], "fees": f, "emission": e}


def vorlage_5(w, now):
    fx = w["emission"] / w["fees"]
    n = round(fx) + 1
    return {"kopf": "WHAT PAYS THE MINERS", "zahl": "%sx" % ganz(fx),
            "bedeutung": "more KAS in new coins than in fees. the one bright square is the fees",
            "zusatz": "%d days to %s, one square each" % (w["tage"], tag(w["bis"])),
            "herkunft": "source kaspalytics fees, kaspa emission schedule",
            "objekt": lambda x, y, ww, hh: o_punkte(x, y, ww, hh, n, RESTTON, hervor=1, r=0.42),
            "x1": "kaspa miners earned %s times more in new coins than in fees." % ganz(fx),
            "x2": "%d days to %s, source kaspalytics fees and the emission schedule" % (
                w["tage"], tag(w["bis"])),
            "x3": "so what pays the miners?",
            "einordnung": "fees paid %s KAS in the same %d days" % (ganz(w["fees"]), w["tage"]),
            "pointe": "new coins still carry the miners",
            "aufloesung": "mostly new coins, %s KAS in those %d days. fees paid %s KAS in the same days." % (
                kurz(w["emission"]), w["tage"], ganz(w["fees"])),
            "pruefung": "nein, stark, aber fuer Halter erklaerungsbeduerftig. Nerds teilen sie, "
                        "der Durchschnitt nicht"}


# --------------------------------------------------------------- form 6

def messen_6(now):
    w = {}
    d = hole(REST + "/info/blockdag")
    w["daa"] = int(d["virtualDaaScore"])
    return w


# Crescendo, der Wechsel von 1 auf 10 Bloecke je Sekunde. Protokollkonstante
# aus rusty-kaspa v2.1.0, consensus/core/src/config/params.rs, MAINNET_PARAMS
# (crescendo_activation), "roughly 2025-05-05 1500 UTC".
CRESCENDO_DAA = 110165000


def vorlage_6(w, now):
    """Ein waagerechtes Lineal, eine Marke je 100 Millionen Bloecke, der
    Endpunkt mit der Zahl daneben, die Startmarke "nov 2021" (Ben,
    30.09.2026). Nur der Monat, weil der Genesis-Block der API der Neustart
    vom 22.11.2021 ist und schon DAA 1.312.860 traegt.
    v5, "gegen was?": das Lineal ist geteilt, vor Crescendo im dritten Ton,
    danach hell. So steht im Bild, wie viel davon in den letzten Monaten kam."""
    daa = w["daa"]
    mio = round(daa / 1e6)
    danach = 100 * (daa - CRESCENDO_DAA) / daa

    def objekt(x, y, ww, hh):
        platz = 250                      # rechts fuer "553M" neben dem endpunkt
        L = ww - platz
        ym = y + hh * 0.5
        x_ende = x + L
        xc = x + L * CRESCENDO_DAA / daa
        s = ["<rect x='%.1f' y='%.1f' width='%.1f' height='14' rx='3' fill='%s'/>"
             % (x, ym - 7, xc - x, RESTTON),
             "<rect x='%.1f' y='%.1f' width='%.1f' height='14' rx='3' fill='%s'/>"
             % (xc, ym - 7, x + L - xc, AK)]
        # startmarke, dann je 100M eine marke, alle gleich
        for k in range(int(daa // 1e8) + 1):
            mx = x + L * (k * 1e8) / daa
            s.append("<rect x='%.1f' y='%.1f' width='6' height='80' rx='3' fill='%s'/>"
                     % (mx - (0 if k == 0 else 3), ym - 40, RESTTON))
        s.append("<text x='%.1f' y='%.1f' fill='%s' font-size='34'>nov 2021</text>"
                 % (x, ym + 96, TEXT2))
        s.append("<rect x='%.1f' y='%.1f' width='6' height='120' rx='3' fill='%s'/>"
                 % (xc - 3, ym - 60, AK))
        s.append("<text x='%.1f' y='%.1f' fill='%s' font-size='34' text-anchor='middle'>may 2025</text>"
                 % (xc, ym - 84, AK))
        s.append("<circle cx='%.1f' cy='%.1f' r='18' fill='%s'/>" % (x_ende, ym, AK))
        s.append("<text x='%.1f' y='%.1f' fill='%s' font-size='64' font-family='Archivo' "
                 "font-weight='800'>%dM</text>"
                 % (x_ende + 40, ym + 23, AK, mio))
        return "".join(s)
    jahre = (now - dt.datetime(2021, 11, 7, tzinfo=dt.timezone.utc)).days / 365.25
    return {"kopf": "FROM THE CHAIN", "zahl": "%dM" % mio,
            "bedeutung": "blocks since nov 2021, %d%% of them since may 2025" % math.floor(danach),
            "zusatz": "daa score, a mark every 100 million, 10 blocks a second since may 2025, 1 before",
            # der daa score ist ein zaehler des protokolls, den wir von der api
            # lesen. wir zaehlen ihn nicht und rechnen ihn nicht aus einer regel,
            # also "source kaspa rest api" statt "counted" (Ben, 13.11.2026)
            "herkunft": QUELLE_DAA, "objekt": objekt,
            # zeile 1 rundet wie das bild, ueberall dieselbe zahl (Ben, 20.11.2026)
            "x1": "the kaspa chain counts about %d million blocks since nov 2021." % mio,
            "x2": "the daa score on %s, %s, %s" % (tag(now.date()), uhr(now), QUELLE_DAA),
            "x3": "who keeps that count?",
            "einordnung": "every kaspa node keeps the same count, the daa score",
            "pointe": "one counter, running since nov 2021",
            "aufloesung": "every kaspa node does, it is the daa score, %s on %s, %s. the same counter "
                          "has run since the first blocks in nov 2021." % (
                              ganz(daa), tag_kurz(now.date()), uhr(now)),
            "pruefung": "ja, das Lineal zeigt vorher gegen nachher, %.1f Jahre Kette" % (
                math.floor(jahre * 10) / 10)}


# --------------------------------------------------------------- form 7

def messen_7(now):
    """Von Hand: data/tagesgrafik-community.json, die erste Frage mit
    "offen": true. Ben liefert Frage, Antwort, Zahl, Namen, Messdatum und
    das Objekt, seit v5 (30.09.2026) immer mit Vergleich im Bild:
    {"art": "anteil", "prozent": p} oder
    {"art": "zwei", "a": {"wert": x, "text": "..."}, "b": {"wert": y, "text": "..."}},
    b ist die Zahl der Frage und steht hell. "punkte" allein zeigt nur die
    eine Zahl in anderer Gestalt und wird abgelehnt."""
    try:
        d = json.loads(COMMUNITY.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise Stop("keine community-datei")
    for e in d.get("fragen") or []:
        if e.get("offen"):
            # nie mit vorlagentext (Ben, 17.10.2026): ein platzhalter in
            # irgendeinem feld nimmt form 7 heute aus der rotation
            import content_wache
            for k, v in sorted(e.items()):
                if isinstance(v, str) and content_wache.PLATZHALTER.search(v):
                    raise Stop("community-frage mit platzhalter in %s, form 7 faellt aus" % k)
            art = (e.get("objekt") or {}).get("art")
            if art not in ("anteil", "zwei"):
                raise Stop("form 7 braucht einen vergleich im bild, objekt anteil oder zwei, nicht %r" % art)
            return {"eintrag": e}
    raise Stop("keine offene community-frage")


def vorlage_7(w, now):
    e = w["eintrag"]
    ob = e.get("objekt") or {}

    def objekt(x, y, ww, hh):
        if ob.get("art") == "anteil":
            return o_waffel(x, y, ww, hh, float(ob["prozent"]))
        return o_zwei_saeulen(x, y, ww, hh,
                              (float(ob["a"]["wert"]), ob["a"]["text"], RESTTON),
                              (float(ob["b"]["wert"]), ob["b"]["text"], AK))
    zusatz = "one square is 1%" if ob.get("art") == "anteil" else "both from zero"
    return {"kopf": "%s ASKED" % e["name"].upper(), "zahl": e["zahl"],
            "bedeutung": "%s, %s" % (e["antwort"], tag(e["stand"])),
            "zusatz": zusatz, "herkunft": e.get("quelle") or SELBST, "objekt": objekt,
            "x1": "%s %s." % (e["zahl"], e["antwort"]),
            "x2": "asked by %s in our discord, %s" % (e["name"], tag(e["stand"])),
            "x3": "what should we count next?",
            "einordnung": "%s asked in #data-requests, and the answer is in the picture" % e["name"],
            "pointe": "one question, one number",
            # hoechstens ein methoden-wort je text (Ben, 07.11.2026)
            "aufloesung": ("%s asked, and we counted %s on %s. ask the next one in #data-requests." % (
                e["name"], e["zahl"], tag_kurz(e["stand"])) if not e.get("quelle") else
                "%s asked, and the answer is %s on %s, %s. ask the next one in #data-requests." % (
                e["name"], e["zahl"], tag_kurz(e["stand"]), e["quelle"])),
            "pruefung": "ja, wer gefragt hat, teilt die Antwort mit seinem Namen darauf"}


# --------------------------------------------------------------- form 8

def messen_8(now):
    """Eine Hashrate je Lauf: das Tagesmittel. Die grosse Zahl ist gestern,
    die Flaeche die 90 Tage bis gestern, beide aus derselben Reihe."""
    hr = m_hashrate_tage()
    tage = [(now.date() - dt.timedelta(days=i)).isoformat() for i in range(90, 0, -1)]
    if tage[-1] not in hr:
        raise Stop("kein tagesmittel der hashrate fuer %s" % tage[-1])
    reihe = [hr[d] / 1000 for d in tage if d in hr]
    if len(reihe) < 80:
        raise Stop("hashrate-reihe hat nur %d von 90 tagen" % len(reihe))
    neu, _ = neue_kas(gestern(now), gestern(now))
    return {"ph": hr[tage[-1]] / 1000, "reihe": reihe, "von": tage[0], "bis": tage[-1],
            "neu": neu, "neu_tag": gestern(now)}


def vorlage_8(w, now):
    t = w["bis"]
    return {"kopf": "SECURED BY WORK", "zahl": "%.1f PH/s" % w["ph"],
            "bedeutung": "%s quadrillion hashes every second on %s" % (ganz(w["ph"]), tag_kurz(t)),
            "zusatz": "daily hashrate %s, 90 days, from zero" % tag_kurz(t),
            "herkunft": "source kaspa rest api hashrate",
            "objekt": lambda x, y, ww, hh: o_flaeche_linie(x, y, ww, hh, w["reihe"]),
            "x1": "kaspa miners ran %s quadrillion hashes every second." % ganz(w["ph"]),
            "x2": "daily average %s, source kaspa rest api" % tag(t),
            "x3": "what was that work paid?",
            "frage": "did you expect that much work behind every block?",
            "einordnung": "%s new KAS were issued on %s, from the emission schedule" % (
                kurz(w["neu"]), tag_kurz(w["neu_tag"])),
            "pointe": "that is the work behind every block",
            "aufloesung": "%s new KAS on %s, from the emission schedule. the hashrate that day "
                          "averaged %.1f PH/s." % (kurz(w["neu"]), tag_kurz(w["neu_tag"]), w["ph"]),
            "pruefung": "ja, Quadrillion pro Sekunde ist ein Angeber-Kontrast ohne Kursbezug"}


# --------------------------------------------------------------- form 9

def messen_9(now):
    """Adressen ab 100 KAS, die letzten 8 Tage als Tageswerte, damit das
    Objekt die Zugaenge je Tag zeigen kann."""
    import address_thresholds_log as atl
    roh, probleme = atl.sammle(heute=now.date())
    tage = sorted(d for d in roh if "holders_100kas" in roh[d])
    if not tage:
        raise Stop("keine schwellen: %s" % probleme)
    d1 = tage[-1]
    acht = [d1 - dt.timedelta(days=i) for i in range(7, -1, -1)]
    fehlt = [d.isoformat() for d in acht if d not in tage]
    if fehlt:
        raise Stop("adressen ab 100 KAS fehlen fuer %s" % ", ".join(fehlt))
    return {"d1": d1.isoformat(), "d0": acht[0].isoformat(),
            "tage": {d.isoformat(): roh[d]["holders_100kas"] for d in acht}}


def o_tagesspalten(x, y, w, h, werte, beschriftung):
    """Eine Spalte je Tag, ein Punkt je Adresse, alle Spalten im selben
    Punktabstand. Zugaenge stehen hell ueber der Linie, ein Tag mit
    Rueckgang zeigt seine Punkte im Resteton darunter, die Zahl unten traegt
    das Vorzeichen. So stimmt jede Spalte, auch wenn ein Tag faellt."""
    n = len(werte)
    gap, unter, luft = 24, 52, 14
    cw = (w - gap * (n - 1)) / n
    hoch = h - unter - luft
    auf = max([v for v in werte if v > 0] or [0])
    ab = max([-v for v in werte if v < 0] or [0])
    best = (0, 1)
    for k in range(1, 40):
        zeilen = math.ceil(auf / k) + math.ceil(ab / k)
        pz = min(cw / k, hoch / max(1, zeilen))
        if pz > best[0]:
            best = (pz, k)
    pz, k = best
    yl = y + math.ceil(auf / k) * pz + luft / 2          # die linie
    s = []
    if ab:
        s.append("<rect x='%.1f' y='%.1f' width='%.1f' height='2' fill='%s'/>" % (x, yl - 1, w, RESTTON))
    for i, v in enumerate(werte):
        x0 = x + i * (cw + gap) + (cw - k * pz) / 2
        for j in range(abs(v)):
            cx = x0 + (j % k) * pz + pz / 2
            if v > 0:
                cy, farbe = yl - luft / 2 - (j // k) * pz - pz / 2, AK
            else:
                cy, farbe = yl + luft / 2 + (j // k) * pz + pz / 2, RESTTON
            s.append("<circle cx='%.1f' cy='%.1f' r='%.1f' fill='%s'/>" % (cx, cy, pz * 0.36, farbe))
        s.append("<text x='%.1f' y='%.1f' fill='%s' font-size='34' text-anchor='middle'>%s</text>"
                 % (x + i * (cw + gap) + cw / 2, y + h - 10, TEXT2, beschriftung[i]))
    return "".join(s)


def vorlage_9(w, now):
    """Das Objekt zeigt nur die neuen Adressen, ein Punkt je Adresse, sieben
    Spalten fuer sieben Tage, die Tageszahl klein darunter (Ben, 30.09.2026).
    Die Gesamtzahl bleibt die grosse Zahl oben."""
    reihe = [w["tage"][d] for d in sorted(w["tage"])]
    tage = sorted(w["tage"])[1:]
    neu = [b - a for a, b in zip(reihe, reihe[1:])]
    j = reihe[-1]
    plus = j - reihe[0]
    rueck = any(v < 0 for v in neu)
    return {"kopf": "ADDRESSES", "zahl": ganz(j),
            "bedeutung": "addresses hold at least 100 KAS, %+d in 7 days, one dot each" % plus,
            "zusatz": "one column per day, %s to %s%s" % (
                tag_kurz(tage[0]), tag_kurz(tage[-1]), ", below the line a day that fell" if rueck else ""),
            "herkunft": "source kaspalytics address thresholds",
            "objekt": lambda x, y, ww, hh: o_tagesspalten(x, y, ww, hh, neu, ["%+d" % v for v in neu]),
            "x1": "%s kaspa addresses hold at least 100 KAS." % ganz(j),
            "x2": "%s, source kaspalytics address thresholds" % tag(w["d1"]),
            "x3": "how many joined this week?",
            "einordnung": "on the days it grew, %s came in" % ganz(sum(v for v in neu if v > 0)),
            "pointe": "one dot per address in the picture",
            "aufloesung": "%+d net in the 7 days to %s. %s came in on the days it grew%s." % (
                plus, tag_kurz(w["d1"]), ganz(sum(v for v in neu if v > 0)),
                "".join(", and it fell by %s on %s" % (ganz(-v), tag_kurz(d))
                        for d, v in zip(tage, neu) if v < 0)),
            "pruefung": ("ja, die Schwelle waechst, und jeder kann sich darin wiederfinden"
                         if plus > 0 else "nein, die Zahl ist in dieser Woche gefallen")}


# --------------------------------------------------------------- form 10

def messen_10(now):
    circ, mx = m_supply()
    return {"circ": circ, "max": mx}


def vorlage_10(w, now):
    pct = 100 * w["circ"] / w["max"]
    return {"kopf": "MINED SO FAR", "zahl": "%.2f%%" % pct, "bedeutung": "0 premine",
            "bedeutung_fett": True,
            "zusatz": "one square is 1% of all KAS that will ever exist",
            "herkunft": SELBST,
            "objekt": lambda x, y, ww, hh: o_waffel(x, y, ww, hh, pct),
            "x1": "%d%% of all KAS that will ever exist is already mined, with 0 premine." % round(pct),
            "x2": "%s, coin supply against max supply" % tag(now.date()),
            "x3": "how much is left?",
            "einordnung": "%s KAS are left to mine, %.2f%% of the maximum" % (kurz(w["max"] - w["circ"]), 100 - pct),
            "pointe": "0 premine, every coin so far came from work",
            "aufloesung": "%s KAS, %.2f%% of the %s maximum. every coin so far came from proof of "
                          "work since the first blocks in nov 2021." % (
                              kurz(w["max"] - w["circ"]), 100 - pct, kurz(w["max"])),
            "pruefung": "ja, fairer Start ist der Stolz der Community, und die Zahl belegt ihn"}


def messen_11(now):
    """Schlafende Coins. Kaspalytics supply/inactive, Reihe CSPERCENT, fuer
    minAge=1year und minAge=2years. Momentaufnahme, Stichtag nach der
    Mitternachtsregel in kaspalytics.stichtag. Beide Werte vom selben
    Stichtag, sonst keine Grafik."""
    eins = m_kl_reihe("supply/inactive?minAge=1year", "CSPERCENT", "bestand")
    zwei = m_kl_reihe("supply/inactive?minAge=2years", "CSPERCENT", "bestand")
    # nie der laufende tag (regel 2 in kaspalytics.py): am 30.09.2026 um 18:26
    # utc lag schon ein punkt fuer den 30.09. vor (lauf 36758580309)
    heute = now.date().isoformat()
    gemeinsam = sorted(d for d in set(eins) & set(zwei) if d < heute)
    if not gemeinsam:
        raise Stop("kein gemeinsamer stichtag fuer 1 und 2 jahre")
    d = gemeinsam[-1]
    if d < (now.date() - dt.timedelta(days=3)).isoformat():
        raise Stop("letzter stichtag %s ist aelter als 3 tage" % d)
    p1, p2 = eins[d], zwei[d]
    if not 0 < p2 <= p1 < 100:
        raise Stop("anteile unplausibel, 1 jahr %s, 2 jahre %s" % (p1, p2))
    return {"stichtag": d, "p1": p1, "p2": p2}


AK_DUNKEL = "#2FAE96"   # nur form 11: der akzent dunkler abgesetzt (Ben, 30.09.2026)


def vorlage_11(w, now):
    """Ein Balken ueber die volle Breite. Hell der Anteil seit 1 Jahr
    unbewegt, darin dunkler abgesetzt der seit 2 Jahren, der Rest im dritten
    Ton. Kein Motiv, kein dormant, kein hodl."""
    p1, p2, d = w["p1"], w["p2"], w["stichtag"]
    halb = 45 <= p1 <= 55
    bed = ("half of all KAS has not moved in a year" if halb
           else "%d%% of all KAS has not moved in a year" % round(p1))

    def objekt(x, y, ww, hh):
        bh = 200
        yb = y + (hh - bh) / 2 - 90
        s = ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' rx='6' fill='%s'/>"
             % (x, yb, ww, bh, RESTTON))
        s += ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' rx='6' fill='%s'/>"
              % (x, yb, ww * p1 / 100, bh, AK))
        s += ("<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' rx='6' fill='%s'/>"
              % (x, yb, ww * p2 / 100, bh, AK_DUNKEL))
        # kleine legende in drei zeilen unter dem balken, je ein farbquadrat
        for i, (farbe, text) in enumerate(((AK_DUNKEL, "not moved in 2 years or more, %.2f%%" % p2),
                                           (AK, "not moved in 1 to 2 years, %.2f%%" % (p1 - p2)),
                                           (RESTTON, "moved within a year, %.2f%%" % (100 - p1)))):
            yl = yb + bh + 60 + i * 50
            s += ("<rect x='%.1f' y='%.1f' width='26' height='26' rx='4' fill='%s'/>"
                  "<text x='%.1f' y='%.1f' fill='%s' font-size='34'>%s</text>"
                  % (x, yl - 25, farbe, x + 42, yl, schrift(farbe), text))
        return s
    return {"kopf": "SLEEPING COINS", "zahl": "%.2f%%" % p1, "bedeutung": bed,
            "zusatz": "", "herkunft": "source kaspalytics, age estimated by daa score, %s" % tag(d),
            "objekt": objekt,
            "x1": (bed if halb else "%d%% of all KAS in circulation has not moved in a year" % round(p1)) + ".",
            "x2": "%s, source kaspalytics, age estimated by daa score" % tag(d),
            "x3": "how much has not moved in 2 years?",
            "einordnung": "%.2f%% has not moved in 2 years" % p2,
            "pointe": "the other %.2f%% moved within the year" % (100 - p1),
            "aufloesung": "%.2f%% has not moved in 2 years, and %.2f%% in 1 year, as of %s. kaspalytics "
                          "estimates the age of each coin from the daa score of its last move." % (
                              p2, p1, tag_kurz(d)),
            "pruefung": "ja, die Haelfte des Umlaufs unbewegt ist eine Zahl, die Halter gern zeigen"}


def messen_13(now):
    raise Stop("form 13 ist gesperrt, bis die tagesreihe der nodes beschlossen ist")


def vorlage_13(w, now):
    return {"kopf": "NODES", "zahl": ganz(w["nodes"]),
            "bedeutung": "reachable over IPv4, counted by us", "zusatz": "", "herkunft": SELBST,
            "objekt": lambda x, y, ww, hh: o_punkte(x, y, ww, hh, int(w["nodes"])),
            "x1": "", "x2": "", "x3": "is yours one of them?", "aufloesung": "",
            "pruefung": "offen, erst nach Bens Beschluss"}


FORMEN = {
    1: ("wochenzahl", messen_1, vorlage_1),
    2: ("entity x", messen_2, vorlage_2),
    3: ("countdown", messen_3, vorlage_3),
    4: ("massstab", messen_4, vorlage_4),
    5: ("miner-oekonomie", messen_5, vorlage_5),
    6: ("aus der kette", messen_6, vorlage_6),
    7: ("community", messen_7, vorlage_7),
    8: ("sicherheit", messen_8, vorlage_8),
    9: ("adressen", messen_9, vorlage_9),
    10: ("herkunft", messen_10, vorlage_10),
    11: ("schlafende coins", messen_11, vorlage_11),
    13: ("nodes", messen_13, vorlage_13),
}


# ------------------------------------------------------------ textpruefung

WORTLISTE = ("sold", "sell", "sells", "selling", "sale", "bought", "buy", "buys", "buying",
             "purchase", "purchased", "dump", "dumping", "whale", "whales", "because",
             "motive", "panic", "exit", "cash out", "profit", "wants", "intends", "plans",
             "preparing", "moon", "pump", "bullish", "bearish", "target", "to the moon",
             "dormant", "hodl", "hodling", "hodlers", "diamond hands")
# Form 11 zeigt, dass Coins nicht bewegt wurden, nie warum (Ben, 30.09.2026).
MOTIV_11 = ("deliberately", "deliberate", "forgotten", "forget", "lost", "conviction", "believe",
            "believers", "faith", "refuse", "refusing", "waiting", "patient", "patience",
            "long term holders", "long-term holders", "strong hands", "weak hands", "never sell")
# Echtzeit-Woerter (Ben, 27.09. und 29.09.2026): unsere Bots pruefen mehrmals
# am Tag, nicht laufend. Die Woerter fallen ueberall, auch wo sie fuer Bloecke
# stimmen wuerden.
ECHTZEIT = ("around the clock", "real time", "realtime", "real-time", "every minute",
            "instantly", "instant", "live", "the second", "the moment", "24/7",
            # dieselben woerter wie die zahl des tages (Ben, 17.10.2026)
            "right now", "currently", "as we speak", "this second",
            # "now" allein, nach dem Threads-Post vom 20.10. 17:10
            # ("294,512 kaspa addresses now hold at least 100 KAS"). Nur als
            # ganzes Wort, "known" und "nowhere" bleiben erlaubt (Ben, 21.10.2026).
            "now")
# Kein Vergleich mit einer anderen Chain, in keiner Form (Ben, 29.09.2026).
FREMDE_CHAINS = ("bitcoin", "btc", "ethereum", "eth", "solana", "sol", "cardano", "xrp",
                 "litecoin", "ltc", "dogecoin", "doge", "monero", "xmr", "alephium", "alph",
                 "ergo", "erg", "chain b", "other chain", "other chains")
ANGRIFF = ("attack", "attacker", "attackers", "51", "hack", "hacked", "rent", "rented",
           "break the chain", "double spend", "double-spend", "take over", "overpower")
ZAHLWORTE = ("two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
             "eleven", "twelve", "twenty", "thirty", "forty", "fifty", "hundred",
             "thousand")
ZEITRAUM = re.compile(r"since \d{1,2} [a-z]{3}|since (19|20)\d\d|since the first block|"
                      r"since [a-z]{3} (19|20)\d\d|in the \d+ (days|weeks|months)|"
                      r"in \d+ (days|weeks|months)|\d+ days to|where our series starts|"
                      r"in our (log|series) since", re.I)
# seit der stimm-regel (Ben, 07.11.2026) stehen die monate in den posttexten
# gross ("6 Nov 2026"), die wache nimmt beide schreibungen
DATUM = re.compile(r"\b\d{1,2} (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\b", re.I)
DATUMSZEILE = re.compile(r"^\d{1,2} (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec) \d{4}, "
                         r"\d\d:\d\d utc \u00b7 ")
ERLAUBTE_DOMAIN = {"gate.io"}


def pruefe_eine(t, form=None, feld="", massstab=False):
    """massstab True heisst Bauplan vergleich der Stimm-Regel (Ben,
    07.11.2026): Bitcoin darf als Massstab stehen, keine andere Chain, und
    die Werturteile faengt stimme.regel_verstoesse."""
    fehler = []
    ohne = re.sub(r"\b\d{1,2}:\d{2}\b", "", t)
    for z, name in ((":", "doppelpunkt"), ("\u2014", "gedankenstrich"), ("\u2013", "gedankenstrich"),
                    (" - ", "bindestrich als satzzeichen"), ("\u2192", "pfeil"), ("->", "pfeil"),
                    ("=>", "pfeil")):
        if z in ohne:
            fehler.append("%s in %s" % (name, feld))
    for m in re.finditer(r"\b[\w-]+\.(com|org|io|net|stream|xyz|app|dev|de|fyi)\b", t, re.I):
        if m.group(0).lower() not in ERLAUBTE_DOMAIN:
            fehler.append("domain %r in %s" % (m.group(0), feld))
    if re.search(r"https?://|www\.|kaspapulse", t, re.I):
        fehler.append("link in %s" % feld)
    klein = " %s " % re.sub(r"[^a-z0-9/ ]", " ", t.lower())
    for liste, name in ((WORTLISTE, "wortliste"), (ECHTZEIT, "echtzeit-wort"),
                        (FREMDE_CHAINS, "andere chain")):
        for w in liste:
            if massstab and name == "andere chain" and w in ("bitcoin", "btc"):
                continue
            if " %s " % w in klein:
                fehler.append("%s %r in %s" % (name, w, feld))
    if "percent" in klein:
        fehler.append("'percent' statt %% in %s" % feld)
    for w in ZAHLWORTE:
        if " %s " % w in klein:
            fehler.append("zahlwort %r in %s" % (w, feld))
    if "$" in t or re.search(r"\b(usd|usdt|dollars?|price)\b", t, re.I):
        fehler.append("kurs- oder dollarangabe in %s" % feld)
    if form == 11:
        for w in MOTIV_11:
            if " %s " % w in klein:
                fehler.append("motiv %r in %s" % (w, feld))
    if form == 8:
        for w in ANGRIFF:
            if " %s " % w in klein:
                fehler.append("angriffsszenario %r in %s" % (w, feld))
    for w in ("never", "record", "highest", "lowest", "all time", "ever seen"):
        if " %s " % w in klein and not ZEITRAUM.search(t):
            fehler.append("%r ohne zeitraum in %s" % (w, feld))
    return fehler


def x_zeilen(x):
    """Die Form des X-Texts: drei Zeilen, Zeile 1 ohne Dezimalstelle, Zeile 3
    eine Frage, ein Datum, unter 240 Zeichen. Der X-Text faellt nicht unter
    die Stimm-Regel (Ben, 07.11.2026, der automatische X-Post ist
    abgeschaltet) und bleibt, wie er war."""
    fehler = []
    zeilen = x.split("\n")
    if len(zeilen) != 3:
        fehler.append("x-text hat %d zeilen, verlangt sind 3" % len(zeilen))
    if re.search(r"\d\.\d", zeilen[0]):
        fehler.append("x-zeile 1 hat eine dezimalstelle")
    if len(zeilen) == 3 and not zeilen[2].endswith("?"):
        fehler.append("x-zeile 3 endet nicht mit fragezeichen")
    if not DATUM.search(x):
        fehler.append("x-text ohne datum")
    if len(x) >= 240:
        fehler.append("x-text hat %d zeichen, erlaubt sind unter 240" % len(x))
    return fehler


def textpruefung(s, form):
    """Alle Regeln. Leere Liste heisst gruen; nur dann wird gerendert."""
    import stimme
    fehler = []
    plaene = s.get("bauplaene") or {}
    felder = {"kopf": s["kopf"], "zahl": s["zahl"], "bedeutung": s["bedeutung"],
              "datumszeile": s["datumszeile"], "x": s["x"], "discord": s["discord"]}
    if "threads" in s:
        felder["threads"] = s["threads"]
    for k, v in felder.items():
        fehler += pruefe_eine(v, form, k, massstab=plaene.get(k) == "vergleich")
    # die stimm-regel (Ben, 07.11.2026): schreibung, bauplan, methoden-wort,
    # floskeln, je text; dazu kein bauplan zweimal am tag. x und die antwort
    # darunter fallen nicht darunter (der automatische x-post ist abgeschaltet)
    for k in KANAL_FOLGE:
        if k in s:
            fehler += ["%s, %s" % (k, f) for f in stimme.regel_verstoesse(s[k], plaene.get(k))]
    fehler += stimme.tag_verstoesse(plaene)
    # das feld antwort ist der einzige ort mit link (Ben, 30.09.2026, v4). der
    # link selbst ist von den satzregeln ausgenommen, der rest nicht.
    import content_wache
    lk = antwort_link(form)
    label = x_label()
    if not label and s.get("antwort", "").count(lk) != 1:
        fehler.append("antwort traegt den link %s nicht genau einmal" % lk)
    fehler += content_wache.antwort_verstoesse(s.get("antwort", ""), bild_texte(s), label)
    fehler += pruefe_eine(s.get("antwort", "").replace(lk, ""), form, "antwort")
    # die antwort geht als x-antwort raus, x zaehlt jeden link als 23 zeichen
    lang = len(s.get("antwort", "").replace(lk, "x" * 23))
    if lang > 280:
        fehler.append("antwort hat %d zeichen nach x-zaehlung, erlaubt sind 280" % lang)
    fehler += x_zeilen(s["x"])
    if MAIL_SATZ not in s["discord"].lower() or MAIL_SATZ not in s.get("antwort", "").lower():
        fehler.append("sonntagsmail-satz fehlt in discord oder antwort")
    if len(s["datumszeile"]) > DATUMSZEILE_MAX:
        fehler.append("datumszeile %d zeichen, hoechstens %d" % (len(s["datumszeile"]), DATUMSZEILE_MAX))
    if not DATUMSZEILE.match(s["datumszeile"]):
        fehler.append("datumszeile beginnt nicht mit '<tag> <mon> <jahr>, <hh:mm> utc \u00b7'")
    her = s["datumszeile"].split(" \u00b7 ")[-1]
    if not (her in (SELBST, RECHNUNG) or her.startswith("source ")):
        fehler.append("datumszeile endet weder auf %r, %r noch auf 'source ...'" % (SELBST, RECHNUNG))
    if form == 3 and her != RECHNUNG:
        fehler.append("form 3 kommt aus dem emissionsplan, die herkunft ist %r" % RECHNUNG)
    if "kaspalytics" in s["datumszeile"] and SELBST in s["datumszeile"]:
        fehler.append("counted by kaspa pulse neben einer kaspalytics-zahl")
    # der x-termin und die aufforderung zum teilen gehoeren nicht mehr in den
    # discord-text (Ben, 9.11.2026)
    if DISCORD_KOEDER.search(s["discord"]):
        fehler.append("discord-text nennt den x-termin oder fordert zum teilen auf")
    if not re.match(r"(ja|nein|offen), ", s.get("pruefung", "")):
        fehler.append("selbstpruefung beginnt nicht mit ja oder nein")
    # "worth watching" aus dem mail-satz ist kein wert
    if form == 2 and re.search(r"\$|usd|\bworth\b(?! watching)", " ".join(felder.values()), re.I):
        fehler.append("form 2 nennt einen dollarwert")
    if "instagram" in s:
        fehler += ig_pruefung(s["instagram"], form, s)
    return fehler


# ------------------------------------------------------------ texte

# Der Mail-Satz (Ben, 17.10.2026). Der alte Satz versprach, "the take" und
# "worth watching" stuenden nur in der Mail. Das stimmte nicht mehr: the take
# steht auch im Montagsvideo und auf dem Dashboard. Der neue Satz verspricht
# nur, was die Mail wirklich ist: alle Wochenzahlen, montags.
MAIL_SATZ = "all the weekly numbers in one mail, every monday."


# Instagram (Ben, 08.10.2026). Zeile 1 und 2 wie Discord, ohne den
# 17:00-Satz, die Zahl mit Datum, eine Frage zum Mitmachen, die Credit-Zeile,
# "link in bio" und hoechstens fuenf passende Hashtags. Kein Link, dieselbe
# Wortwache wie Discord und X (pruefe_eine).
# Seit der Stimm-Regel (Ben, 07.11.2026) steht eine Frage nur noch beim
# Bauplan frage, und "what number would you put next to this one?" faellt
# ganz weg.
IG_FRAGEN = ("what should we count next on kaspa?",
             "which kaspa number do you want us to track next?",
             "did you expect this number?")
IG_TAGS = ("#kaspa", "#kas", "#blockdag")
IG_TAGS_FORM = {4: ("#proofofwork",), 5: ("#proofofwork",), 8: ("#proofofwork",)}
IG_MIN_TAGS = 3
IG_MAX_TAGS = 5
IG_MAX_ZEICHEN = 2200


# Die Pflichtzeile am Fuss, dieselbe wie unter den Reels (Ben,
# 09.10.2026). Instagram macht Links in der Caption ohnehin nicht
# klickbar, also sagt die Zeile, wofuer die Bio gut ist.
IG_ZEILE_BIO = "Weekly Kaspa numbers in our newsletter, link in bio."
# Die Veraenderung steht als Teilsatz in "bedeutung", z. B.
# "addresses hold at least 100 KAS, +369 in 7 days, one dot each".
_IG_DELTA = re.compile(r"[+-]\s?[\d][\d,.]*\s?%?\s+in\s+\d+\s+(?:day|days|hours|weeks)\b",
                       re.I)


def _ig_kern(t):
    """Nur die Ziffern einer Angabe, fuer den Vergleich zweier Zahlen."""
    return re.sub(r"[^0-9]", "", t or "")


def _ig_zahlmuster(zahl):
    """Findet die Zahl der Seite auch dann, wenn die Caption die Einheit
    ausschreibt: 553M steht dort als "553 million". Komma als Tausender-
    trenner ist frei, Ziffern davor oder danach nicht."""
    kern = re.match(r"[+-]?[\d][\d,.]*", (zahl or "").strip())
    if not kern:
        return None
    ziffern = re.sub(r"[^0-9.]", "", kern.group(0))
    teil = "[,]?".join(re.escape(z) for z in ziffern.split(".")[0])
    rest = ziffern.split(".")[1:]
    if rest:
        teil += r"\." + re.escape(rest[0])
    return re.compile(r"(?<![\d,.])" + teil + r"(?![\d])")


def ig_veraenderung(s):
    """Die Veraenderung der Form, wenn sie eine hat. Sonst leer."""
    m = _IG_DELTA.search(s.get("bedeutung", "") or "")
    return m.group(0).strip() if m else ""


def ig_kopf(s):
    """Die erste Zeile der Caption, Zahl mit Einheit und, wenn die Form eine
    hat, die Veraenderung."""
    # ig_zahl traegt Zahl UND Einheit. Fehlt sie der Form, traegt die
    # erste Zeile des X-Texts dieselbe Aussage - geraten wird nichts.
    kopf = (s.get("ig_zahl") or s["x1"]).rstrip(" .")
    delta = ig_veraenderung(s)
    # Keine Veraenderung anhaengen, die die Zahl der Seite wiederholt:
    # bei Formen wie der Hashrate IST die Zahl schon die Veraenderung.
    if delta and _ig_kern(delta) == _ig_kern(s["zahl"]):
        delta = ""
    if delta and delta.lower() not in kopf.lower():
        kopf = "%s, %s" % (kopf, delta)
    return kopf


def ig_caption(s, form, messzeit, bauplan="zahl_zuerst"):
    """Bloecke nach Bauplan, jede Angabe genau einmal (Ben, 09.10.2026, seit
    07.11.2026 mit der Stimm-Regel).

        Zahl mit Einheit, dazu die Veraenderung, wenn die Form eine hat
        je nach Bauplan ein Satz (einordnung, pointe, vergleich) oder die
        Frage (nur beim Bauplan frage); bei zahl_zuerst nichts
        Stichtag und Quelle
        die Newsletter-Zeile
        drei bis fuenf Hashtags

    datum_voran zieht den Stichtag nach vorn ("On 6 Nov 2026, ...") und
    laesst im Quellenblock nur die Quelle. beobachtung gibt es auf Instagram
    nicht, die Caption fuehrt immer mit der Zahl. Gibt "" fuer einen
    Bauplan, der hier nicht geht. Ohne Schreibung, die setzt texte()."""
    tags = (IG_TAGS + IG_TAGS_FORM.get(form, ()))[:IG_MAX_TAGS]
    stand = s.get("ig_stand") or tag(ig_stichtag(s, messzeit))
    kopf = ig_kopf(s)
    her = s["herkunft"].rstrip(" .")
    mitte = {"einordnung": s.get("einordnung"), "pointe": s.get("pointe"),
             "vergleich": s.get("vergleich"),
             "frage": IG_FRAGEN[messzeit.date().toordinal() % len(IG_FRAGEN)]}
    if bauplan == "datum_voran":
        bloecke = ["on %s, %s." % (stand, kopf), "%s." % her]
    elif bauplan == "zahl_zuerst":
        bloecke = ["%s." % kopf, "as of %s, %s." % (stand, her)]
    elif mitte.get(bauplan):
        m = mitte[bauplan].strip()
        bloecke = ["%s." % kopf, m if m.endswith("?") else m.rstrip(" .") + ".", "as of %s, %s." % (stand, her)]
    else:
        return ""
    return "\n\n".join(bloecke + [IG_ZEILE_BIO, " ".join(tags)])


def ig_zahl(s, form):
    """Die Zahl der Seite mit Einheit, fuer Kommentar-Entwuerfe (Ben,
    09.10.2026, keine Zahl ohne Einheit). Leer, wenn die Form keine eindeutige
    Einheit hat; dann nennt der Entwurf keine Zahl."""
    z = s["zahl"]
    if form == 1:
        return "%s %s in one week" % (s["bedeutung"].split(",")[0], z)
    if form == 7:
        return s["x1"].rstrip(".") if s["x1"].startswith(z) else ""
    if form == 6 and z.endswith("M"):
        return "%s million blocks since nov 2021" % z[:-1]
    muster = {2: "%s of all KAS in circulation at one address",
              3: "about %s to the next block reward cut, " + s.get("stufe_satz", "estimate"),
              4: "%s blocks " + s.get("alltag", "while you slept"),
              5: "%s more KAS for miners from new coins than from fees",
              8: "%s of hashrate",
              9: "%s addresses holding at least 100 KAS",
              10: "%s of all KAS that will ever exist is already mined",
              11: "%s of all KAS in circulation not moved in a year",
              13: "%s reachable nodes"}
    return muster[form] % z if form in muster else ""


def ig_stichtag(s, messzeit):
    """Das Datum der Zahl. Eigene Zaehlung: der Tag unserer Messung. Fremde
    Quelle: der spaeteste Tag, den Herkunft, Zeile 2, Zeile 1 oder der Zusatz
    nennen und der nicht nach der Messung liegt (Form 9 am 08.10.2026 zeigte
    sonst den Messtag statt des Stichtags der Quelle). Findet sich keiner,
    wird nicht geraten."""
    heute = messzeit.date()
    if s["herkunft"] in (SELBST, RECHNUNG):
        return heute
    text = " ".join(s.get(k, "") or "" for k in ("herkunft", "x2", "x1", "zusatz"))
    tage = []
    for m in re.finditer(r"\b(\d{1,2}) (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)(?: (\d{4}))?\b", text):
        jahr = int(m.group(3)) if m.group(3) else heute.year
        try:
            d = dt.date(jahr, MONATE.index(m.group(2)) + 1, int(m.group(1)))
        except ValueError:
            continue
        if not m.group(3) and d > heute:
            d = d.replace(year=jahr - 1)
        if d <= heute:
            tage.append(d)
    if not tage:
        raise Stop("instagram, kein stichtag fuer die fremde quelle %r" % s["herkunft"])
    return max(tage)


def ig_pruefung(t, form, s=None, bauplan=None):
    """Regeln nur fuer die Caption, zusaetzlich zu pruefe_eine.

    Die Bloecke stehen seit dem 09.10.2026 so: Zahl, (Satz oder Frage nach
    Bauplan), Stichtag und Quelle, Newsletter-Zeile, Hashtags. Eine Frage
    zum Mitmachen ist seit der Stimm-Regel (Ben, 07.11.2026) keine Pflicht
    mehr, sie steht nur beim Bauplan frage. Wird s uebergeben, prueft die
    Wache zusaetzlich, dass Zahl und Quelle GENAU EINMAL dastehen - genau
    das stand vorher doppelt drin."""
    fehler = pruefe_eine(t, form, "instagram", massstab=bauplan == "vergleich")
    if "it goes on x" in t.lower():
        fehler.append("instagram nennt den x-termin")
    if IG_ZEILE_BIO not in t:
        fehler.append("instagram ohne die newsletter-zeile")
    tags = re.findall(r"#\w+", t)
    if not IG_MIN_TAGS <= len(tags) <= IG_MAX_TAGS:
        fehler.append("instagram hat %d hashtags, erlaubt %d bis %d"
                      % (len(tags), IG_MIN_TAGS, IG_MAX_TAGS))
    if not DATUM.search(t):
        fehler.append("instagram ohne datum")
    absaetze = t.split("\n\n")
    if len(absaetze) < 4:
        fehler.append("instagram hat %d bloecke, mindestens 4" % len(absaetze))
    if t.count("?") > 1:
        fehler.append("instagram hat mehr als eine frage")
    if len(t) > IG_MAX_ZEICHEN:
        fehler.append("instagram hat %d zeichen, erlaubt %d" % (len(t), IG_MAX_ZEICHEN))
    if s:
        # die feste countdown-formulierung nennt den schritt mit datum (Ben,
        # 23.11.2026). sie zaehlt nicht als zweites datum und nicht als zweite zahl
        if form == 3 and s.get("stufe_satz"):
            t = re.sub(re.escape(s["stufe_satz"]), "STUFE", t, flags=re.I)
            absaetze = t.split("\n\n")
        muster = _ig_zahlmuster(s.get("zahl"))
        if muster and len(muster.findall(t)) != 1:
            fehler.append("instagram nennt %s %d mal, genau einmal ist richtig"
                          % (s["zahl"], len(muster.findall(t))))
        quelle = (s.get("herkunft") or "").strip().rstrip(".").lower()
        if quelle and t.lower().count(quelle) != 1:
            fehler.append("instagram nennt die quelle %d mal, genau einmal ist richtig"
                          % t.lower().count(quelle))
        datumszeilen = [z for z in absaetze if DATUM.search(z)]
        if len(datumszeilen) != 1:
            fehler.append("instagram traegt das datum in %d bloecken, genau einem ist richtig"
                          % len(datumszeilen))
    return fehler


def antwort_link(form):
    """Der Link unter dem X-Post, der Kurzlink fuer X (Ben, 17.10.2026). form
    bleibt als Parameter, die Zuordnung je Form traegt der Kurzlink nicht mehr."""
    import kurzlinks
    return kurzlinks.kurzlink("x")


def x_label():
    """True, solange @gokugalax das Label von X traegt (Ben, 31.10.2026). Der
    Schalter ist derselbe wie fuer automatische Antworten mit Link,
    X_LINKANTWORT (x_post.py, seit 09.10.2026): fehlt er, gilt das Label, und
    die Antwort unter dem X-Post traegt keinen Link und keine Domain."""
    import x_post
    return not x_post.linkantwort_an()


def bild_texte(s):
    """Alle Texte aus Bild und X-Post, gegen die die Antwort nichts
    wiederholen darf. Die Beschriftungen im Objekt (Balken, Legende) zaehlen mit."""
    aus = [s.get(k, "") for k in ("kopf", "zahl", "bedeutung", "zusatz", "datumszeile", "x")]
    if callable(s.get("objekt")):
        try:
            svg = s["objekt"](60, 400, 960, 700)
            aus += [html_mod.unescape(t) for t in re.findall(r"<text[^>]*>([^<]*)</text>", svg)]
        except Exception:                                   # noqa: BLE001
            pass
    return [t for t in aus if t]


# Welche Bitcoin-Zahl einer Form als Massstab daneben stehen darf, Schluessel
# in data/bitcoin-massstab.json (stimme.bitcoin_zahl). Die Datei fehlt noch
# (Stand 07.11.2026), bis dahin faellt der Bauplan vergleich aus.
BITCOIN_KENNZAHL = {3: "reward_cut", 4: "blocks_8h", 5: "fee_share", 8: "hashrate", 10: "mined_pct"}

# Die Kanaele der Tagesgrafik unter der Stimm-Regel, in der Reihenfolge der
# Bauplan-Wahl: Instagram zuerst, weil es die engste Form hat (Ben,
# 07.11.2026). X nicht, der automatische X-Post ist abgeschaltet.
KANAL_FOLGE = ("instagram", "threads", "discord")


def texte(s, form, messzeit, stand=None, tag_iso=None):
    """X in drei Zeilen (Ben, 30.09.2026, v4): der Satz zum Nachsprechen, das
    Fenster oder die Quelle, der Haken als Frage. Die Aufloesung steht im
    Feld antwort, dem einzigen Ort mit Link. X und Antwort bleiben, wie sie
    waren: der automatische X-Post ist abgeschaltet und faellt nicht unter
    die Stimm-Regel (Ben, 07.11.2026).

    Instagram, Threads und Discord folgen der Stimm-Regel: je Kanal ein
    Bauplan aus stimme.py, keiner zweimal am selben Tag; stand ist der
    Tagesstand aus data/stimme-stand.json (ohne: ein leerer Tag). Threads
    bekommt einen eigenen Text statt des X-Texts, Discord die Saetze, den
    17:00-Satz und den Mail-Satz ohne Link. Die Vorlagen schreiben klein,
    die Schreibung kommt am fertigen Text dazu."""
    import stimme
    s = dict(s)
    stand = {"tage": {}} if stand is None else stand
    tag_iso = tag_iso or messzeit.date().isoformat()
    teile = [tag(messzeit.date()) + ", " + uhr(messzeit)]
    if s.get("zusatz"):
        teile.append(s["zusatz"])
    teile.append(s["herkunft"])
    s["datumszeile"] = " \u00b7 ".join(teile)
    x1 = s["x1"].rstrip(".") + "."
    x2 = s["x2"].rstrip(".") + "."
    s["x"] = "%s\n%s\n%s" % (x1, x2, s["x3"])
    # die antwort loest auf und wiederholt keine zahl aus bild oder post,
    # solange das x-label gilt ohne link (Ben, 31.10.2026)
    import content_wache
    aufl = content_wache.ohne_wiederholung(s["aufloesung"], bild_texte(s))
    s["antwort"] = " ".join(t for t in (aufl, MAIL_SATZ, "" if x_label() else antwort_link(form)) if t)
    # Zahl mit Einheit und Datum der Zahl zuerst, die Caption fuehrt mit
    # beidem (Ben, 09.10.2026) und die Kommentar-Entwuerfe nutzen sie auch.
    s["ig_zahl"] = ig_zahl(s, form)
    s["ig_stand"] = tag(ig_stichtag(s, messzeit))
    s["vergleich"] = (stimme.bitcoin_zahl(BITCOIN_KENNZAHL[form], tag_iso) or "") if form in BITCOIN_KENNZAHL else ""

    def saetze(b):
        return stimme.saetze(b, s["x1"], s["x2"], herkunft=s["herkunft"], stand=s["ig_stand"],
                             einordnung=s.get("einordnung", ""), pointe=s.get("pointe", ""),
                             frage=s.get("frage") or s.get("x3", ""), vergleich=s["vergleich"],
                             zahl_kern=s.get("ig_zahl", ""))

    def threads_text(b):
        z = saetze(b)
        return stimme.schreibung("\n".join(z)) if z else ""

    def discord_text(b):
        z = saetze(b)
        if not z:
            return ""
        # ohne den x-termin und die aufforderung zum teilen (Ben, 9.11.2026):
        # engagement-koeder sind verboten, @gokugalax postet seit #285 nicht mehr
        return stimme.schreibung("%s\n\n%s" % ("\n".join(z), MAIL_SATZ))

    def ig_text(b):
        if b == "vergleich" and not s["vergleich"]:
            return ""
        c = ig_caption(s, form, messzeit, b)
        return stimme.schreibung(c) if c else ""

    import threads
    bauen = {"instagram": ig_text, "threads": threads_text, "discord": discord_text}
    pruefen = {"instagram": lambda t, b: ig_pruefung(t, form, s, b),
               "threads": lambda t, b: threads.wache(t, bauplan=b),
               "discord": lambda t, b: pruefe_eine(t, form, "discord", massstab=b == "vergleich")}
    s["bauplaene"] = {}
    for k in KANAL_FOLGE:
        # das countdown-bild geht auf instagram mit frage (Ben, 23.11.2026)
        b, t = stimme.waehlen(tag_iso, k, bauen[k], stand, pruefen[k],
                              zuerst="frage" if form == 3 and k == "instagram" else None)
        s["bauplaene"][k] = b
        s[k] = t
    return s


# ------------------------------------------------------------ rendern
# Schriften seit dem Look-Takt (Ben, 15.10.2026) eingebettet, aus
# graphics/fonts: Archivo 800/900 fuer Kopf und Zahl, IBM Plex Mono fuer die
# Datumszeile, IBM Plex Sans fuer Bedeutung, Beschriftung und Fusszeile.
# Damit misst der Runner dieselben Breiten wie ein Lauf von Hand.
#
# Groessen nach der Tabelle fuer den Instagram-Feed: Kopf 64, grosse Zahl ab
# 200, alles Kleine ab 34, Inhalt mindestens 60 px vom Rand, die Fusszeile
# mittig, nicht in einer Ecke. data-rolle markiert Kopf und Zahl fuer die
# Groessenwache.

RAND = 60
HAUS = "IBM Plex Sans"
CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;background:%(grund)s;position:relative;overflow:hidden;
  font-family:'IBM Plex Sans',sans-serif;-webkit-font-smoothing:antialiased;font-feature-settings:'tnum' 1}
.kopf{position:absolute;left:60px;right:60px;top:66px;font-family:'Archivo',sans-serif;font-weight:800;
  font-size:64px;line-height:1;letter-spacing:1px;color:%(text)s;white-space:nowrap}
.zahl{position:absolute;left:60px;top:146px;font-family:'Archivo',sans-serif;font-weight:900;color:%(zahlfarbe)s;
  line-height:0.86;letter-spacing:-4px;white-space:nowrap}
.zahl .einheit{font-size:0.36em;font-weight:800;letter-spacing:0;margin-left:18px}
.bed{position:absolute;left:60px;right:60px;font-weight:500;font-size:44px;line-height:1.18;color:%(akzent)s}
.bed.fett{font-family:'Archivo',sans-serif;font-weight:800;font-size:64px;line-height:1.05}
.datum{position:absolute;left:60px;right:60px;bottom:132px;font-family:'IBM Plex Mono',monospace;
  font-weight:400;font-size:34px;line-height:1.28;color:%(text2)s;letter-spacing:-0.5px}
.sig{position:absolute;left:50%%;transform:translateX(-50%%);bottom:60px;height:48px;display:flex;
  align-items:center;gap:16px}
.sig svg{width:170px;height:48px;display:block}
.obj{position:absolute;left:0;top:0}
"""

# eine ekg-zacke, duenn, sonst flach.
PULS = "M0,30 L60,30 L80,30 L92,10 L106,44 L118,4 L130,34 L140,30 L230,30"


def esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace(" utc", "\u00a0utc"))


def zahlgroesse(z):
    """Nie unter 200 (Feed). Was dort nicht passt, bekommt die Einheit
    kleiner daneben (zahl_teilen), die Ziffern bleiben gross."""
    n = len(zahl_teilen(z)[0])
    return 240 if n <= 6 else 220 if n <= 7 else 200


def zahl_teilen(z):
    """("344.5", "PH/s") fuer eine Zahl mit Einheit aus Buchstaben, sonst
    (z, ""). Prozent und ein x bleiben an der Zahl."""
    m = re.match(r"^([+\-]?[\d.,]+[%x]?)\s+([A-Za-z/][A-Za-z/ ]*)$", z)
    return (m.group(1), m.group(2)) if m else (z, "")


# Zonen: Zahl ab 146, Objekt darunter bis Y_OBJ_ENDE, Bedeutung ab Y_BED
# (hoechstens zwei Zeilen), die Datumszeile von unten ueber der Fusszeile
# (hoechstens drei Zeilen). Das Objekt hat bei allen Formen dieselbe Zone.
Y_BED, Y_OBJ_ENDE = 962, 922
OBJ = (RAND, 380, 1080 - 2 * RAND, Y_OBJ_ENDE - 380)


def objektzone(zg, zahl_im_objekt=False):
    x, _, w, _ = OBJ
    if zahl_im_objekt:
        return x, 160, w, Y_OBJ_ENDE - 160
    y = 146 + zg * 0.86 + 44
    return x, y, w, Y_OBJ_ENDE - y


def html(s, look=None):
    if look:
        look_setzen(look)
    import look_takt
    import wortmarke
    zg = zahlgroesse(s["zahl"])
    x, y, w, h = objektzone(zg, s.get("zahl_im_objekt"))
    if s.get("zahl_im_objekt"):
        zahl = ""
    else:
        ziffern, einheit = zahl_teilen(s["zahl"])
        zahl = ("<div class='zahl' data-rolle='zahl' style='font-size:%dpx'>%s%s</div>"
                % (zg, esc(ziffern), "<span class='einheit' data-rolle='einheit'>%s</span>" % esc(einheit)
                   if einheit else ""))
    obj = s["objekt"](x, y, w, h)
    # keine pulslinie mehr neben der marke: ein ornament, das wie daten aussieht (Ben, 29.10.2026)
    sig = "<div class='sig' data-rolle='fuss'>%s</div>" % wortmarke.html()
    css = (look_takt.schriften_css() + CSS % {
        "grund": BG, "text": WEISS, "text2": TEXT2, "akzent": AK,
        # look v2: in D-dunkel steht die grosse zahl in #49EACB (Ben, 28.10.2026)
        "zahlfarbe": ZAHL}
        + wortmarke.css(look=LOOK))
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'><style>%s</style></head><body data-look='%s'>"
            "<div class='kopf' data-rolle='titel'>%s</div>%s"
            "<svg class='obj' width='1080' height='1350' viewBox='0 0 1080 1350' "
            "font-family=\"%s\">%s</svg>"
            "<div class='bed%s' style='top:%dpx'>%s</div>"
            "<div class='datum'>%s</div>%s</body></html>") % (
        css, LOOK, esc(s["kopf"]), zahl, HAUS, obj,
        " fett" if s.get("bedeutung_fett") else "", Y_BED, esc(s["bedeutung"]),
        esc(s["datumszeile"]), sig)


def chromium_start(p):
    launch = {}
    for c in ("/opt/pw-browsers/chromium-1194/chrome-linux/chrome",
              "/opt/pw-browsers/chromium/chrome-linux/chrome"):
        if os.path.exists(c):
            launch["executable_path"] = c
            break
    return p.chromium.launch(**launch)


LAYOUT_JS = """() => {
  const r = s => { const e = document.querySelector(s); return e ? e.getBoundingClientRect() : null; };
  const bed = r('.bed'), dat = r('.datum'), sig = r('.sig'), zahl = r('.zahl');
  const f = [];
  if (bed && dat && bed.bottom > dat.top - 14) f.push('bedeutung stoesst an die datumszeile');
  if (dat && sig && dat.bottom > sig.top - 8) f.push('datumszeile stoesst an die signatur');
  if (zahl && zahl.right > %(rechts)d) f.push('zahl laeuft rechts hinaus (' + Math.round(zahl.right) + ' px)');
  for (const [sel, name] of [['.bed', 'bedeutung'], ['.datum', 'datumszeile'], ['.kopf', 'kopf']]) {
    const e = document.querySelector(sel);
    if (!e) continue;
    const rg = document.createRange(); rg.selectNodeContents(e);
    const rs = [...rg.getClientRects()];
    const rechts = Math.max(...rs.map(q => q.right));
    const zeilen = new Set(rs.map(q => Math.round(q.top))).size;
    window.__mass = (window.__mass || []).concat([name + ' ' + zeilen + ' zeile(n), rechts ' + Math.round(rechts) + ' px']);
    if (rechts > %(rechts)d + 2) f.push(name + ' laeuft rechts hinaus (' + Math.round(rechts) + ' px)');
    if (name == 'kopf' && zeilen > 1) f.push('kopf bricht um');
  }
  for (const t of document.querySelectorAll('svg.obj text')) {
    const q = t.getBoundingClientRect();
    if (q.left < %(rand)d - 2 || q.right > %(rechts)d + 2) f.push('beschriftung "' + t.textContent + '" ausserhalb des rands');
  }
  return f; }""" % {"rechts": 1080 - RAND, "rand": RAND}


def rendern(seite, out, vorschau=VORSCHAU, browser=None, kanal="instagram"):
    """Rendert eine Seite. vorschau=0 laesst die kleine Vorschau weg. Mit
    browser wird ein offener Chromium genutzt (Kontaktbogen, mehrere Kanaele).
    Nach dem Screenshot misst content_wache das Bild fuer den Kanal, ein
    Verstoss stoppt den Lauf."""
    if browser is None:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = chromium_start(p)
            try:
                return rendern(seite, out, vorschau, b, kanal)
            finally:
                b.close()
    out = Path(out)
    tmp = out.with_suffix(".html")
    tmp.write_text(seite, encoding="utf-8")
    vpfad = out.with_name(out.stem + "-vorschau-%d.png" % vorschau) if vorschau else None
    pg = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
    try:
        pg.goto(tmp.resolve().as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(200)
        import hintergrund
        hintergrund.warten(pg)
        kollision = pg.evaluate(LAYOUT_JS)
        print("layout %s, %s" % (out.name, "; ".join(pg.evaluate("window.__mass || []"))))
        if kollision:
            raise Stop("layout, %s. text kuerzen" % ", ".join(kollision))
        ueber = pg.evaluate("Math.max(0, document.body.scrollHeight - %d)" % H)
        breit = pg.evaluate("Math.max(0, document.body.scrollWidth - %d)" % W)
        if ueber or breit:
            raise Stop("inhalt ist %d px zu hoch und %d px zu breit, text kuerzen" % (ueber, breit))
        pg.screenshot(path=str(out))
        import content_wache
        verstoesse = content_wache.pruefe_seite(pg, kanal, out)
        if verstoesse:
            raise Stop("wache %s, %s" % (out.name, "; ".join(verstoesse)))
    finally:
        pg.close()
    if vpfad:
        v = browser.new_page(viewport={"width": vorschau, "height": round(vorschau * H / W)},
                             device_scale_factor=1)
        v.set_content("<html><body style='margin:0;background:#000'><img src='data:image/png;base64,%s'"
                      " style='width:%dpx;display:block'></body></html>"
                      % (base64.b64encode(out.read_bytes()).decode(), vorschau))
        v.wait_for_timeout(200)
        v.screenshot(path=str(vpfad))
        v.close()
    tmp.unlink()
    return out, vpfad


# ------------------------------------------------------------ rotation

# Kollision mit der Zahl des Tages (Ben, 30.09.2026, v5). Welche Kennzahl
# zeigt number_of_day heute, und welche Formen tragen dieselbe? Die Zahl des
# Tages entsteht erst um 08:42 UTC, die Tagesgrafik um 05:30. Deshalb liest die
# Rotation den heutigen Eintrag aus data/number-of-day-log.json, und wenn es
# ihn noch nicht gibt, rechnet sie die Wahl mit number_of_day_data.choose()
# selbst vorab, mit denselben Live-Daten.
NOTD_KENNZAHL = {
    "cut_today": "reward_cut", "cut_countdown": "reward_cut",
    "mined_left": "mined", "whale_weight": "entity_x",
    "emission_vs_btc": "emission", "blocks_per_day": "blocks",
    "hashrate_move": "hashrate", "hashrate_consequence": "hashrate",
    "tvl_move": "tvl", "weekly_line": "price", "sats_divergence": "price",
}
FORM_KENNZAHL = {
    1: set(),                  # montags fest; bei hashrate nimmt messen_1 die adressen
    2: {"entity_x"}, 3: {"reward_cut"}, 4: {"blocks"}, 5: {"emission"},
    6: {"blocks"}, 7: set(), 8: {"hashrate"}, 9: {"addresses"}, 10: {"mined"},
    11: {"dormant"},
}
GESPERRTE_KENNZAHLEN = set()   # vom zeitplanlauf gesetzt, messen_1 liest es
# Dieselbe Zahl hoechstens einmal pro Tag auf Instagram (Ben, 28.10.2026): an
# diesen Tagen traegt ein Sonder-Karussell die Kennzahl, die Tagesgrafik nicht.
# 6.11.2026 Schalter-Karussell zum Reward Cut mit der Hashrate (Ben, 30.10.2026).
KARUSSELL_KENNZAHL = {"2026-11-06": "hashrate"}


def karussell_sperre(heute):
    """(kennzahl, formen) fuer diesen Berliner Tag, sonst (None, set())."""
    k = KARUSSELL_KENNZAHL.get(str(heute))
    return k, {f for f, ks in FORM_KENNZAHL.items() if k and k in ks}


def notd_heute(now, log_pfad=None):
    """(kandidat, woher) der Zahl des Tages fuer den UTC-Tag von now, oder
    (None, grund), wenn weder Log noch Vorabwahl etwas liefern."""
    import number_of_day_data as nod
    log = nod.load_json(log_pfad or nod.LOG_PATH, [])
    heute = now.date().isoformat()
    for r in reversed(log or []):
        if str(r.get("date")) == heute and r.get("candidate"):
            return r["candidate"], "aus dem log"
    try:
        name, _, _ = nod.choose(nod.build_context(now.timestamp()), log)
        return name, "vorab gerechnet"
    except Exception as exc:                        # noqa: BLE001
        return None, "vorabwahl gescheitert (%s)" % exc


def kollision(kandidat):
    """Formen, die dieselbe Kennzahl tragen wie die Zahl des Tages."""
    k = NOTD_KENNZAHL.get(kandidat)
    return {f for f, ks in FORM_KENNZAHL.items() if k and k in ks}


def lade_log():
    try:
        return json.loads(LOG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"laeufe": []}


def berlin_tag(ts):
    from zoneinfo import ZoneInfo
    return dt.datetime.fromtimestamp(ts, ZoneInfo("Europe/Berlin")).date()


def cut_lage(heute, tage_bis, nxt_ts, prev_ts, log):
    """Reward-Senkung in der Rotation (Ben, 03.10.2026). heute ist ein date
    in Berlin, tage_bis die Tage bis zur naechsten Senkung, prev_ts die
    letzte Senkung. Gibt (ereignis_cut, cut_tag, gesperrt, text) zurueck.

    Form 3 kommt genau einmal je Senkung, beim ersten Lauf mit hoechstens
    CUT_EREIGNIS_TAGE Tagen Rest. Steht sie fuer diese Senkung schon im Log,
    ist sie bis nach der Senkung gesperrt. Am Tag der Senkung (Berlin) kommt
    Form 10; bis dahin ist Form 10 im Fenster und in der Woche der Senkung
    fuer diesen Tag reserviert."""
    tag_senkung = berlin_tag(nxt_ts)
    cut_tag = berlin_tag(prev_ts) == heute or tag_senkung == heute
    im_fenster = 0 < tage_bis <= CUT_EREIGNIS_TAGE and not cut_tag
    # seit 23.11.2026 (Ben): das countdown-bild kommt an tag 10, 7 und 3 vor
    # dem schritt, gerechnet aus dem daa-score am morgen, an keinem anderen tag
    ct = None if cut_tag else countdown_tag(tage_bis)
    schon = [e["datum"] for e in log.get("laeufe", []) if e["form"] == 3 and e["datum"] == heute.isoformat()]
    gesperrt, text = set(), []
    if cut_tag:
        text.append("tag der reward-senkung")
    if ct and not schon:
        text.append("countdown, tag %d vor dem schritt am %s" % (ct, tag_senkung))
    else:
        gesperrt.add(3)
    if not cut_tag and heute < tag_senkung and (
            im_fenster or heute.isocalendar()[:2] == tag_senkung.isocalendar()[:2]):
        gesperrt.add(10)
        text.append("form 10 fuer den %s reserviert" % tag_senkung)
    return bool(ct) and not schon, cut_tag, gesperrt, ", ".join(text)


COUNTDOWN_TAGE = (10, 7, 3)


def countdown_tag(tage_bis):
    """10, 7 oder 3, wenn heute (gerundet) so viele Tage vor dem Schritt liegt."""
    r = int(round(tage_bis))
    return r if tage_bis > 0 and r in COUNTDOWN_TAGE else None


def countdown_plan(nxt_ts, uhrzeit=(7, 30)):
    """Die drei Tage in Berlin, an denen der Lauf um uhrzeit Form 3 waehlt."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Berlin")
    aus = []
    for n in COUNTDOWN_TAGE:
        d = (dt.datetime.fromtimestamp(nxt_ts, tz) - dt.timedelta(days=n + 1)).date()
        for k in range(3):
            lauf = dt.datetime.combine(d + dt.timedelta(days=k), dt.time(*uhrzeit), tz)
            if countdown_tag((nxt_ts - lauf.timestamp()) / 86400) == n:
                aus.append((n, lauf.date()))
                break
    return aus


# Das Geruest je Form (Ben, 15.10.2026). Zwei Diagramme nie nebeneinander:
# nach einem Diagramm-Tag nimmt die Rotation keins, und am Sonntag auch
# nicht, weil montags Form 1 fest kommt. Ereignisse und der Montag gehen vor.
GERUEST = {1: "diagramm", 2: "zahl", 3: "countdown", 4: "vergleich", 5: "diagramm",
           6: "zahl", 7: "frage", 8: "diagramm", 9: "diagramm", 10: "zahl", 11: "zahl",
           13: "zahl"}


def waehle_form(heute, log, ereignis_cut=False, ereignis_ex=False, verfuegbar=None, cut_tag=False):
    """Gibt (form, grund) zurueck. heute ist ein date in Berlin. Ereignisse
    halten die Wochenregel wie die Rotation (Ben, 03.10.2026)."""
    verfuegbar = set(verfuegbar or FREIGESCHALTET)
    woche = heute.isocalendar()[:2]
    laeufe = [(dt.date.fromisoformat(e["datum"]), e["form"]) for e in log.get("laeufe", [])]
    diese_woche = {f for d, f in laeufe if d.isocalendar()[:2] == woche and d < heute}
    frei = verfuegbar - diese_woche
    if cut_tag and 10 in frei:
        return 10, "tag der reward-senkung"
    if ereignis_cut and 3 in verfuegbar:
        # der countdown-tag geht vor, auch wenn form 3 diese woche schon lief
        return 3, "countdown vor der reward-senkung"
    # alltag am dienstag und freitag (Ben, 07.12.2026): vor entity x und plan,
    # nach dem reward-schritt und dem countdown
    zr = alltag_tag(heute)
    if zr and 4 in verfuegbar:
        return 4, "alltag am %s, %s" % ("dienstag" if heute.weekday() == 1 else "freitag",
                                        ALLTAG_ZEITRAUM[zr][2])
    if ereignis_ex and 2 in frei:
        return 2, "entity-x-bewegung ab %s KAS in 24 h" % ganz(EX_EREIGNIS)
    if heute.weekday() == 0 and 1 in verfuegbar:
        return 1, "montag"
    kand = [f for f in sorted(verfuegbar) if f != 1 and f not in diese_woche]
    if not kand:
        kand = [f for f in sorted(verfuegbar) if f != 1]
    vortag = [f for d, f in laeufe if d == heute - dt.timedelta(days=1)]
    if (vortag and GERUEST.get(vortag[-1]) == "diagramm") or heute.weekday() == 6:
        ohne = [f for f in kand if GERUEST.get(f) != "diagramm"]
        kand = ohne or kand
    monat = heute - dt.timedelta(days=30)

    def rang(f):
        n = sum(1 for d, g in laeufe if g == f and monat <= d < heute)
        letzte = max([d for d, g in laeufe if g == f and d < heute], default=dt.date(2000, 1, 1))
        return (n, letzte, f)
    f = min(kand, key=rang)
    return f, "rotation, %d laeufe in 30 tagen" % rang(f)[0]


def variante(log, form):
    return sum(1 for e in log.get("laeufe", []) if e["form"] == form)


# ------------------------------------------------------------ ops

def _oeffnen(req, timeout=60):
    """urlopen, im Selbsttest abgefangen."""
    return (OEFFNER or urllib.request.urlopen)(req, timeout=timeout)


def _ohne_url(text):
    """Eine Fehlermeldung ohne Adressen. Eine Webhook-Adresse traegt den
    Token; sie darf in keine Meldung und in kein Log geraten."""
    return re.sub(r"https?://\S+", "<adresse entfernt>", str(text))


def _mehrteilig(hook, inhalt, bilder):
    """Ein Discord-Post mit Text und Bildern. Gibt den HTTP-Status zurueck.

    bilder ist eine Liste von Pfaden, in dieser Reihenfolge als files[0..n].
    allowed_mentions bleibt leer, es wird nie jemand angepingt."""
    grenze = "----tg" + uuid.uuid4().hex
    teile = []

    def feld(name, wert, dateiname=None, typ=None):
        kopf = 'Content-Disposition: form-data; name="%s"' % name
        if dateiname:
            kopf += '; filename="%s"' % dateiname
        teile.append(("--%s\r\n%s\r\n%s\r\n" % (grenze, kopf,
                      "Content-Type: %s\r\n" % typ if typ else "")).encode() + wert + b"\r\n")
    feld("payload_json", json.dumps({"content": inhalt, "allowed_mentions": {"parse": []}}).encode(),
         typ="application/json")
    for i, b in enumerate(bilder):
        feld("files[%d]" % i, Path(b).read_bytes(), Path(b).name, "image/png")
    body = b"".join(teile) + ("--%s--\r\n" % grenze).encode()
    req = urllib.request.Request(hook, data=body, headers={
        "Content-Type": "multipart/form-data; boundary=%s" % grenze, "User-Agent": UA})
    with _oeffnen(req) as r:
        return r.status


def oeffentlich_senden(s, bild, hook=None):
    """Der Discord-Text und das Discord-Bild nach #daily-graphic, oeffentlich.

    Genau der Text, den Ben heute um 09:00 von Hand postet (s["discord"]),
    und genau ein Bild, das im Discord-Look. Nichts aus der Kontrolle: kein
    X-Text, keine Antwort, keine Selbstpruefung, keine Instagram-Caption,
    keine Vorschau.

    Gibt eine Zeile fuer #moderator-only zurueck und wirft nie. Fehlt das
    Secret oder scheitert der Versand, steht das in der Zeile; die Grafik
    liegt dann trotzdem schon in der Kontrolle (Ben, 21.10.2026)."""
    import look_takt
    if look_takt.trockenlauf():
        return "ZIEL=moderator, nichts nach #daily-graphic geschickt"
    hook = hook if hook is not None else os.environ.get(ENV_OEFFENTLICH, "").strip()
    if not hook:
        return ("kein %s, nichts nach #daily-graphic geschickt. "
                "#moderator-only bleibt die kontrolle" % ENV_OEFFENTLICH)
    if not bild or not Path(bild).exists():
        return "kein discord-bild gerendert, nichts nach #daily-graphic geschickt"
    try:
        status = _mehrteilig(hook, s["discord"], [bild])
    except Exception as exc:                                   # noqa: BLE001
        return ("#daily-graphic fehlgeschlagen, %s. die grafik steht oben in "
                "der kontrolle, bitte von hand posten" % _ohne_url(exc))
    return "oeffentlich nach #daily-graphic geschickt, http %s" % status


def ops_senden(png, vorschau, s, form, grund, kanalbilder=None, looks=None):
    """kanalbilder: {kanal: png} fuer threads, x und discord, je im eigenen
    Look. png ist das Instagram-Bild.

    Zwei Nachrichten (Ben, 28.10.2026, scripts/ops_melden.py):
    log   die Kontrolle mit allen Bildern nach #ops-log
    hand  der X-Post um 17:00, den Ben von Hand setzt, nach #moderator-only,
          mit Text, Antwort und dem X-Bild. Im Trockenlauf nicht."""
    import look_takt
    import ops_melden
    kanalbilder = kanalbilder or {}
    looks = looks or {}
    trocken = look_takt.trockenlauf()
    weitere = ["bild %d %s (%s)" % (i + 3, k, looks.get(k, "?")) for i, k in enumerate(kanalbilder)]
    inhalt = ("%stagesgrafik %s, form %d %s (%s)\nkontrolle. der discord-text und das "
              "discord-bild gehen automatisch nach #daily-graphic, x um %s von hand (eigene nachricht in "
              "#moderator-only).\nbild 1 instagram (%s), 1080x1350. bild 2, 390 px breit, nur zur kontrolle. "
              "%s.\n\nDISCORD\n```\n%s\n```\nselbstpruefung, wuerde ein halter das reposten, um anzugeben? %s" % (
                  "TROCKENLAUF (ZIEL=moderator), heute nichts posten.\n" if trocken else "",
                  s["datum"], form, FORMEN[form][0], grund, X_ZEIT, looks.get("instagram", "?"),
                  ", ".join(weitere) or "keine weiteren bilder", s["discord"], s["pruefung"]))
    # dieselbe reihenfolge wie bisher: bild 1 instagram, bild 2 vorschau,
    # dann je kanal eines
    bilder = [png, vorschau] + [kanalbilder[k] for k in kanalbilder]
    ops_melden.log(inhalt, bilder, "tagesgrafik-kontrolle")
    if not trocken:
        rest = ("X-Text, %d zeichen\n```\n%s\n```\nANTWORT unter dem X-Post\n```\n%s\n```\n"
                "bild im anhang (x-look %s)" % (len(s["x"]), s["x"], s["antwort"], looks.get("x", "?")))
        ops_melden.hand(ops_melden.hand_text("heute %s Berlin" % X_ZEIT, "X",
                                             "tagesgrafik %s posten" % s["datum"],
                                             "https://x.com/compose/post", rest),
                        [kanalbilder["x"]] if kanalbilder.get("x") else [png], "x-tagesgrafik")
    if s.get("instagram"):
        ops_text("INSTAGRAM, caption fuer den post um 12:30, nach discord (nur wenn IG_MODUS "
                 "scharf, stoppen mit der variable IG_STOPP=%s)\n```\n%s\n```" % (
                     heute_iso(s), s["instagram"]), "instagram-caption")


def ops_text(text, was="meldung", art="log"):
    """Eine reine Textzeile, zur Info nach #ops-log, mit art="hand" nach
    #moderator-only."""
    import ops_melden
    ops_melden.senden(art, text, None, was)


def heute_iso(s):
    """Das Datum der Seite als JJJJ-MM-TT, fuer den Stopp-Hinweis."""
    d, mon, j = s["datum"].split()
    return "%s-%02d-%02d" % (j, MONATE.index(mon) + 1, int(d))


# ------------------------------------------------------------ ablauf

def seite_bauen(form, werte, messzeit, log=None, stand=None, tag_iso=None):
    _, _, vorlage = FORMEN[form]
    s = vorlage(werte, messzeit)
    s = texte(s, form, messzeit, stand, tag_iso)
    s["datum"] = tag(messzeit.date())
    fehler = textpruefung(s, form)
    if fehler:
        raise Stop("textpruefung form %d, %s" % (form, "; ".join(fehler)))
    return s


def messen(form, now):
    _, m, _ = FORMEN[form]
    werte = m(now)
    return {"form": form, "messzeit_utc": now.isoformat(timespec="seconds"), "werte": werte}


# Welche gemessenen Werte je Form mit ins Tageslog gehen (Ben, 10.10.2026,
# fuer das Cheat Sheet). Bisher stand im Log nur, WELCHE Form lief, nie WAS
# sie gemessen hat. Die Werte lagen damit allein im Artefakt des Laufs, und
# das haelt 14 Tage - nach zwei Wochen war keine Zahl mehr belegbar.
#
# Nur Rohwerte, nichts Gerechnetes und kein Text. Die Verhaeltniszahl der
# Gebuehrenreihe ist die eine Ausnahme, weil genau sie veroeffentlicht wird
# und sonst niemand sie nachrechnen kann, ohne beide Rohwerte zu haben.
#
# Form 5 steht hier nicht mehr (Ben, 11.10.2026): ihre Rohwerte sind die
# Gebuehrenreihe, und die messen wir jeden Tag, siehe gebuehren_reihe. Sie
# steht unter "gebuehren" im Eintrag, an form-5-Tagen wie an allen anderen.
LOG_MESSWERTE = {}


def messwerte_fuer_log(form, w, geb=None):
    """Die gemessenen Werte dieses Laufs, so weit sie belegbar sind."""
    if not isinstance(w, dict):
        return {}
    aus = {k: w[k] for k in LOG_MESSWERTE.get(form, ()) if w.get(k) is not None}
    # Die Blockrate wird je Lauf BLOCKRATE_SEK lang gemessen und von jeder
    # Form genutzt, die sie braucht. Gemessen ist gemessen, also kommt sie
    # ins Log, egal welche Form gelaufen ist. Aus einer gespeicherten
    # Messung (--aus) steht sie in w, aus einem frischen Lauf im
    # Zwischenspeicher.
    bps = w.get("bps") if w.get("bps") is not None else _BLOCKRATE.get("bps")
    daa = w.get("daa") if w.get("daa") is not None else _BLOCKRATE.get("daa")
    if bps is not None:
        aus["bps"] = bps
        aus["blockrate_sek"] = BLOCKRATE_SEK
    if daa is not None:
        aus["daa"] = daa
    if bps is not None and w.get("bps") is None and _ROH:
        aus.update(_ROH)
    if geb:
        aus["gebuehren"] = geb
    return aus


# --------------------------------------------------- die gebuehrenreihe
#
# "Neue Coins zu Gebuehren" ist eine der acht Zahlen im Cheat Sheet. Gemessen
# hat sie bisher nur Form 5, und Form 5 ist eine von elf Formen in der
# Rotation, zuletzt ein Lauf in 30 Tagen. Der Monatsbau nimmt aber keinen
# Wert, der aelter als GEB_FRIST_TAGE ist. Also messen wir die Reihe jeden
# Tag, unabhaengig davon, welche Form heute das Bild bekommt.
#
# Die Messung kostet einen Abruf bei kaspalytics, die neuen Coins kommen aus
# dem Emissionsplan, also ohne Netz. An form-5-Tagen rechnen wir nichts
# zweimal, da liegen die Werte schon vor.

def gebuehren_reihe(now, werte=None):
    """Die Gebuehrenreihe fuer das Tageslog, entweder die Rohwerte oder der
    Grund des Bruchs. Wirft nie: eine gebrochene Reihe darf den Lauf nicht
    rot machen, sie soll im Log stehen und gemeldet werden."""
    if isinstance(werte, dict) and werte.get("fees") and werte.get("emission"):
        w = werte
    else:
        try:
            w = messen_5(now)
        except Stop as exc:
            return {"ausfall": str(exc)}
        except Exception as exc:                   # noqa: BLE001
            return {"ausfall": "%s, %s" % (type(exc).__name__, exc)}
    aus = {k: w[k] for k in ("tage", "von", "bis", "fees", "emission")}
    aus["verhaeltnis"] = round(w["emission"] / w["fees"], 2)
    return aus


def gebuehren_bruch(log, heute, geb, frist=GEB_FRIST_TAGE, erinnern=GEB_ERINNERUNG_TAGE):
    """Eine Zeile nach #moderator-only, am Tag des Bruchs (Ben, 11.10.2026),
    und eine einzige Erinnerung `erinnern` Tage nach dem letzten guten Wert
    (Ben, 12.10.2026). Dazwischen und danach still. Beides liest das
    Tageslog selbst aus, es braucht keinen eigenen Zustand daneben."""
    if not geb.get("ausfall"):
        return ""
    mit = [e for e in sorted(log.get("laeufe", []), key=lambda e: e["datum"])
           if e["datum"] <= heute.isoformat()
           and isinstance((e.get("messwerte") or {}).get("gebuehren"), dict)]
    gut = [e for e in mit if not e["messwerte"]["gebuehren"].get("ausfall")]
    letzte, letzter_gut = (mit[-1] if mit else None), (gut[-1] if gut else None)
    if letzte is None or not letzte["messwerte"]["gebuehren"].get("ausfall"):
        return gebuehren_bruch_text(geb, letzter_gut, frist)
    # Der Bruch steht schon im Log, gemeldet ist er auch. Einmal noch, wenn
    # die Frist in Sicht kommt. Ohne guten Wert im Log gibt es keine Frist,
    # dann sagt die Zeile vom Tag des Bruchs schon alles.
    if letzter_gut is None:
        return ""
    gut_tag = dt.date.fromisoformat(letzter_gut["datum"])
    alter = (heute - gut_tag).days
    vorher = [e for e in mit if e["datum"] < heute.isoformat()]
    gestern = (dt.date.fromisoformat(vorher[-1]["datum"]) - gut_tag).days if vorher else 0
    if alter < erinnern or gestern >= erinnern:
        return ""                                  # noch zu frueh, oder schon erinnert
    rest, frist_tag = frist - alter, (gut_tag + dt.timedelta(days=frist)).isoformat()
    if rest <= 0:
        return ("gebuehrenreihe seit %d tagen gebrochen, die frist am %s ist vorbei,"
                " der monatsbau bricht ab." % (alter, frist_tag))
    return ("gebuehrenreihe seit %d tagen gebrochen, noch %d tage bis zur frist am %s."
            % (alter, rest, frist_tag))


def gebuehren_bruch_text(geb, letzter_gut, frist=GEB_FRIST_TAGE):
    """Die Zeile am Tag des Bruchs, mit dem letzten guten Wert und der Frist."""
    text = "gebuehrenreihe gebrochen, %s." % geb["ausfall"]
    if letzter_gut is None:
        return text + " im tageslog steht noch kein guter wert."
    g = letzter_gut["messwerte"]["gebuehren"]
    bis = dt.date.fromisoformat(letzter_gut["datum"]) + dt.timedelta(days=frist)
    return text + (" letzter guter wert im tageslog %s, %sx, fenster bis %s."
                   " der monatsbau nimmt keinen wert, der aelter als %d tage ist,"
                   " frisch gebraucht bis %s." % (letzter_gut["datum"], ganz(g["verhaeltnis"]),
                                                  tag(g["bis"]), frist, bis.isoformat()))


def kanaele_rendern(s, png, heute, speicher=None):
    """Ein Bild je Kanal, jedes im Look aus seinem Takt. Das Instagram-Bild
    behaelt den alten Namen (instagram.py holt es so aus dem Artefakt), die
    anderen tragen den Kanal im Namen. Bis die eigenen Formate kommen, sind
    alle 1080x1350. Gibt (png, vorschau, {kanal: png}, {kanal: look})."""
    import look_takt
    from playwright.sync_api import sync_playwright
    sp = look_takt.lesen() if speicher is None else speicher
    looks = look_takt.looks_fuer(sp, "tagesgrafik", heute)
    # instagram steht im gemeinsamen raster mit dem karussell (Ben, 18.10.2026)
    looks["instagram"] = look_takt.raster_faellig(sp, "tagesgrafik", heute)[1]
    # das motiv wechselt mit dem look (Ben, 25.10.2026): instagram aus dem
    # raster, die anderen kanaele ruecken mit dem datum weiter
    import hintergrund as hg
    motive = {k: hg.motiv_datum(heute, hg.KANAL_VERSATZ[k]) for k in look_takt.KANAELE}
    motive["instagram"] = look_takt.raster_motiv(sp, "tagesgrafik", heute)
    if not hg.aktiv(heute):
        motive = {k: None for k in motive}

    def mit(seite, k):
        return hg.setzen(seite, motive[k], looks[k]) if motive[k] else seite
    png = Path(png)
    kanalbilder = {}
    with sync_playwright() as p:
        b = chromium_start(p)
        try:
            png, vpng = rendern(mit(html(s, looks["instagram"]), "instagram"), png, VORSCHAU, b, "instagram")
            for k in look_takt.KANAELE:
                if k == "instagram":
                    continue
                kanalbilder[k], _ = rendern(mit(html(s, looks[k]), k),
                                            png.with_name("%s-%s.png" % (png.stem, k)), 0, b, k)
        finally:
            b.close()
            look_setzen("dunkel")
    return png, vpng, kanalbilder, looks


def kontaktbogen_bilder(ziel, browser, looks=("dunkel", "hell", "teal")):
    """Alle Formen aus dem Selbsttest in allen Looks, fuer den Kontaktbogen.
    Gibt [(beschriftung, png)]. Eine Form, die die Layoutpruefung nicht
    besteht, steht als Fehler in der Liste statt als Bild."""
    aus = []
    Path(ziel).mkdir(parents=True, exist_ok=True)
    for f in sorted(FAKE):
        werte = FAKE[f]
        if f == 7:
            # das fixture traegt "@PLATZHALTER", das stoppt die wache zu recht.
            # fuer den bogen steht der kanal statt eines namens da.
            werte = json.loads(json.dumps(werte))
            werte["eintrag"]["name"] = "#data-requests"
        s = seite_bauen(f, werte, FAKE_NOW, {"laeufe": []})
        for lk in looks:
            name = "tagesgrafik f%d %s %s" % (f, GERUEST.get(f, ""), lk)
            try:
                png, _ = rendern(html(s, lk), Path(ziel) / ("tg-f%02d-%s.png" % (f, lk)), 0, browser)
                aus.append((name, png))
            except Stop as exc:
                aus.append((name + " FEHLER " + str(exc), None))
    look_setzen("dunkel")
    return aus


def log_eintragen(log, eintrag):
    """Ein Eintrag je Tag. Liefert ein Handlauf nach dem Cron noch einmal,
    zaehlt die spaetere Lieferung, sonst steht der Tag doppelt in der
    Rotation (Ben, 01.10.2026: der Handlauf schreibt das Log wie der Cron)."""
    laeufe = [e for e in log.get("laeufe", []) if e["datum"] != eintrag["datum"]]
    laeufe.append(eintrag)
    log["laeufe"] = laeufe
    return log


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="graphics/tagesgrafik")
    ap.add_argument("--form", type=int)
    ap.add_argument("--messen", action="store_true", help="nur messen, json auf stdout")
    ap.add_argument("--aus", help="aus einer gespeicherten messung rendern")
    ap.add_argument("--senden", action="store_true",
                    help="kontrolle nach #ops-log, x-post nach #moderator-only und, wenn das secret "
                         "DISCORD_WEBHOOK_DAILY_GRAPHIC steht, oeffentlich nach #daily-graphic")
    ap.add_argument("--zeitplan", action="store_true",
                    help="geplanter lauf, nur ab 07:00 Berlin und einmal am tag")
    ap.add_argument("--log-schreiben", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selbsttest()

    log = lade_log()
    b = berlin_jetzt()
    heute = b.date()
    if a.zeitplan:
        if b.hour < 7 or b.hour >= 12:
            print("geplanter lauf um %s Berlin, geliefert wird zwischen 07:00 und 12:00. nichts zu tun"
                  % b.strftime("%H:%M"))
            return 0
        if any(e["datum"] == heute.isoformat() for e in log.get("laeufe", [])):
            print("heute (%s) schon geliefert, nichts zu tun" % heute)
            return 0

    if a.aus:
        m = json.loads(Path(a.aus).read_text(encoding="utf-8"))
        form, grund = m["form"], m.get("grund", "aus gespeicherter messung")
        messzeit = dt.datetime.fromisoformat(m["messzeit_utc"])
    else:
        now = jetzt_utc()
        if a.form:
            form, grund = a.form, "von hand"
            if form not in FREIGESCHALTET and not a.messen:
                raise SystemExit("form %d ist nicht freigeschaltet" % form)
            m = messen(form, now)
        else:
            cut = messen_3(now)
            ereignis_cut, cut_tag, cut_sperre, cut_text = cut_lage(
                heute, cut_tage(cut, now), cut["nxt_ts"], cut["nxt_ts"] - reward_plan().STEP, log)
            if cut_text:
                print(cut_text)
            ereignis_ex = False
            try:
                ereignis_ex = bool(ex_24h({"bewegungen": m_entityx_bewegungen(2)}, now))
            except Stop as exc:
                print("entity-x-pruefung fuer die rotation fehlgeschlagen: %s" % exc)
            notd, woher = notd_heute(now)
            ausgeschl = kollision(notd)
            GESPERRTE_KENNZAHLEN.clear()
            if notd in NOTD_KENNZAHL:
                GESPERRTE_KENNZAHLEN.add(NOTD_KENNZAHL[notd])
            k_kar, f_kar = karussell_sperre(heute)
            if k_kar:
                GESPERRTE_KENNZAHLEN.add(k_kar)
                ausgeschl |= f_kar
                print("%s steht heute im karussell, formen %s gesperrt" % (k_kar, sorted(f_kar)))
            print("zahl des tages %s (%s), uebersprungen %s" % (notd, woher, sorted(ausgeschl) or "keine"))
            m = None
            ausfall = []
            while m is None:
                verf = FREIGESCHALTET - ausgeschl - cut_sperre
                if not verf:
                    raise SystemExit("ABBRUCH keine form heute belegbar")
                form, grund = waehle_form(heute, log, ereignis_cut, ereignis_ex, verf, cut_tag)
                if cut_text and cut_text != grund:
                    grund += ", " + cut_text
                if notd:
                    grund += ", zahl des tages %s (%s)%s" % (
                        notd, woher, ", uebersprungen %s" % sorted(ausgeschl) if ausgeschl else "")
                if ausfall:
                    grund += ", " + ", ".join(ausfall)
                try:
                    m = messen(form, now)
                except Stop as exc:
                    print("form %d faellt heute aus: %s" % (form, exc))
                    ausfall.append("form %d faellt aus (%s)" % (form, exc))
                    ausgeschl.add(form)
        m["grund"] = grund
        messzeit = dt.datetime.fromisoformat(m["messzeit_utc"])
        if a.messen:
            print(json.dumps(m, ensure_ascii=False))
            return 0

    # stimm-regel (Ben, 07.11.2026): der tagesstand der bauplaene, gemerkt
    # wird nur mit --log-schreiben, eine probe aendert ihn nicht
    import stimme
    stimm_stand = stimme.lesen()
    s = seite_bauen(form, m["werte"], messzeit, log, stimm_stand, heute.isoformat())
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    png, vpng, kanalbilder, looks = kanaele_rendern(
        s, out / ("tagesgrafik-%s-form%02d.png" % (messzeit.date().isoformat(), form)),
        heute)
    (out / (png.stem + ".txt")).write_text(
        "BAUPLAENE %s\n\nDISCORD\n%s\n\nX (%d zeichen)\n%s\n\nANTWORT unter dem X-Post\n%s\n\n"
        "THREADS\n%s\n\nSELBSTPRUEFUNG\nwuerde ein halter das reposten, um anzugeben? %s\n" % (
            ", ".join("%s %s" % kv for kv in sorted(s["bauplaene"].items())),
            s["discord"], len(s["x"]), s["x"], s["antwort"], s["threads"], s["pruefung"]), encoding="utf-8")
    (out / (png.stem + ".json")).write_text(json.dumps(m, ensure_ascii=False, indent=1),
                                            encoding="utf-8")
    # fuer den instagram-job um 09:00, der die datei aus dem artefakt holt
    (out / (png.stem + "-instagram.json")).write_text(json.dumps({
        "datum": heute.isoformat(), "form": form, "messzeit_utc": m["messzeit_utc"],
        "caption": s["instagram"], "bauplan": s["bauplaene"]["instagram"],
        "zahl": s["zahl"], "zahl_text": s["ig_zahl"], "tag": s["ig_stand"],
        "herkunft": s["datumszeile"].split(" \u00b7 ")[-1]}, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(out / (png.stem + ".txt"), "a", encoding="utf-8") as fh:
        fh.write("\nINSTAGRAM, %d zeichen\n%s\n" % (len(s["instagram"]), s["instagram"]))
    # fuer den threads-job um 17:10 (Ben, 17.10.2026): seit der stimm-regel
    # (Ben, 07.11.2026) ein eigener text im eigenen bauplan, nicht mehr der
    # x-text, und das bild im threads-look
    (out / (png.stem + "-threads.json")).write_text(json.dumps({
        "datum": heute.isoformat(), "form": form, "messzeit_utc": m["messzeit_utc"],
        "text": s["threads"], "bauplan": s["bauplaene"]["threads"],
        "bild": Path(kanalbilder["threads"]).name}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print("form %d (%s), %s\n%s\n%s" % (form, grund, png, vpng, (out / (png.stem + ".txt")).read_text()))
    # die gebuehrenreihe nur, wenn dieser lauf auch etwas damit tut. eine
    # probe (ohne senden, ohne log) ruft nichts ab und meldet nichts.
    geb = gebuehren_reihe(messzeit, m.get("werte")) if (a.senden or a.log_schreiben) else {}
    if geb.get("ausfall"):
        print("gebuehrenreihe gebrochen, %s" % geb["ausfall"])
    bruch = gebuehren_bruch(log, heute, geb)
    if a.senden:
        ops_senden(png, vpng, s, form, grund, kanalbilder, looks)
        # zweiter versand, oeffentlich nach #daily-graphic (Ben, 21.10.2026).
        # Er haengt an denselben sperren wie die kontrolle: --zeitplan laesst
        # nur zwischen 07:00 und 12:00 Berlin und nur einmal am tag durch.
        # Scheitert er, bleibt der lauf gruen, die kontrolle hat die grafik
        # schon, und die zeile sagt warum.
        meldung = oeffentlich_senden(s, kanalbilder.get("discord"))
        print(meldung)
        ops_text(meldung, "daily-graphic")
        if bruch:
            ops_text(bruch, "gebuehren-bruch")
    elif bruch:
        print("meldung nach ops (nicht geschickt, kein --senden): %s" % bruch)
    if a.log_schreiben:
        eintrag = {"datum": heute.isoformat(), "form": form,
                   "grund": grund, "messzeit_utc": m["messzeit_utc"], "looks": looks}
        import look_takt
        sp = look_takt.lesen()
        for k in look_takt.KANAELE:
            if k != "instagram":
                look_takt.merken(sp, "tagesgrafik", k, heute)
        look_takt.raster_merken(sp, "tagesgrafik", heute)
        look_takt.schreiben(sp)
        stimme.schreiben(stimm_stand, heute=heute)
        mw = messwerte_fuer_log(form, m["werte"], geb)
        if mw:
            eintrag["messwerte"] = mw
            print("messwerte ins log: %s" % json.dumps(mw, ensure_ascii=False))
        log_eintragen(log, eintrag)
        LOG.write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


# ------------------------------------------------------------ selbsttest

FAKE_NOW = dt.datetime(2026, 9, 29, 14, 8, 21, tzinfo=dt.timezone.utc)
_T8 = ["2026-09-%02d" % d for d in range(21, 29)]
FAKE = {
    1: {"kandidaten": [{"was": "holders", "tage": _T8,
                        "reihe": [796711, 797000, 797300, 797800, 798200, 798600, 799128, 799332]},
                       {"was": "hashrate", "tage": _T8,
                        "reihe": [332.5, 335.1, 338.0, 340.2, 339.9, 341.7, 356.6, 342.9]}]},
    2: {"circ": 27728255870.82, "bal": 1521367293.63,
        "bewegungen": [{"zeit_utc": "2026-09-28T12:26:15+00:00", "tx": "65f1", "netto": -6377600.99},
                       {"zeit_utc": "2026-09-29T08:03:36+00:00", "tx": "5e66", "netto": 1769298.16}]},
    3: {"cur": 2.18268, "nxt": 2.06017, "nxt_ts": 1791170144,
        "stufen": [2.60, 2.4499, 2.3124, 2.1827, 2.1827, 2.1827, 2.06017]},
    4: {"bps": 9.750743698561694, "daa": 552706543},
    5: {"tage": 30, "von": "2026-08-30", "bis": "2026-09-28", "fees": 73020.31,
        "emission": 57213980.47},
    6: {"daa": 552706543},
    7: {"eintrag": {"frage": "how many addresses hold at least 100 KAS?", "zahl": "293,501",
                    "antwort": "addresses held at least 100 KAS", "name": "@PLATZHALTER",
                    "stand": "2026-09-28", "offen": True,
                    "quelle": "source kaspalytics address thresholds",
                    "objekt": {"art": "zwei", "a": {"wert": 558856, "text": "at least 1 KAS, 558,856"},
                               "b": {"wert": 293501, "text": "at least 100 KAS, 293,501"}}}},
    8: {"ph": 344.5, "reihe": [300 + i * 0.5 for i in range(90)], "von": "2026-07-01",
        "bis": "2026-09-28", "neu": 1885832.45, "neu_tag": "2026-09-28"},
    9: {"d1": "2026-09-28", "d0": "2026-09-21",
        "tage": {"2026-09-%02d" % d: v for d, v in zip(range(21, 29), (
            293153, 293190, 293241, 293260, 293302, 293371, 293430, 293501))}},
    10: {"circ": 27728257200.07, "max": 28704035605.0},
    11: {"stichtag": "2026-09-28", "p1": 50.57806049611307, "p2": 25.751732530896824},
}


def _asof(c):
    """Der Block der Caption mit dem Stichtag, beim Bauplan datum_voran
    ("On 6 Nov 2026, ...") umgeschrieben auf "As of 6 Nov 2026, ..."."""
    for b in c.split("\n\n"):
        if b.lower().startswith("as of "):
            return b
        if b.startswith("On "):
            return "As of " + b[3:]
    return ""


def selbsttest():
    fehler = 0

    def ok(name, bed):
        nonlocal fehler
        print("%-4s %s" % ("ok" if bed else "FEHL", name))
        fehler += 0 if bed else 1

    import content_wache
    # der selbsttest laeuft mit dem x-label (ohne X_LINKANTWORT), wie der workflow
    alt_linkantwort = os.environ.pop("X_LINKANTWORT", None)
    log = {"laeufe": []}
    for f in sorted(FAKE):
        try:
            s = seite_bauen(f, FAKE[f], FAKE_NOW, log)
            ok("form %d vorlage und textpruefung gruen" % f, True)
            ok("form %d x-text unter 240 (%d)" % (f, len(s["x"])), len(s["x"]) < 240)
        except Stop as exc:
            ok("form %d, %s" % (f, exc), False)
    # instagram-caption (Ben, 08.10.2026)
    for f in sorted(FAKE):
        s = seite_bauen(f, FAKE[f], FAKE_NOW, log)
        c = s["instagram"]
        ok("form %d instagram gruen, %d zeichen, ohne x-termin, mit datum" % (f, len(c)),
           not ig_pruefung(c, f, s, s["bauplaene"]["instagram"]) and "it goes on x" not in c.lower()
           and DATUM.search(_asof(c)))
        # stimm-regel (Ben, 07.11.2026): keine pflichtfrage, eine frage nur beim bauplan frage
        ok("form %d instagram in 4 oder 5 bloecken, frage nur beim bauplan frage (%s)" % (
            f, s["bauplaene"]["instagram"]), len(c.split("\n\n")) in (4, 5)
           and c.count("?") == (1 if s["bauplaene"]["instagram"] == "frage" else 0))
    for f in (1, 5, 7, 8, 9, 11):
        c = _asof(seite_bauen(f, FAKE[f], FAKE_NOW, log)["instagram"])
        ok("instagram form %d mit dem stichtag der quelle, %s" % (f, c), c.startswith("As of 28 Sep 2026, "))
    for f in (2, 3, 4, 6, 10):
        c = _asof(seite_bauen(f, FAKE[f], FAKE_NOW, log)["instagram"])
        # form 6 liest den daa score von der api, ihr stichtag ist der tag der messung
        ok("instagram form %d mit dem messtag" % f, c.startswith("As of 29 Sep 2026, "))
    # zahl mit einheit und datum fuer kommentar-entwuerfe (Ben, 09.10.2026)
    for f in sorted(FAKE):
        s = seite_bauen(f, FAKE[f], FAKE_NOW, log)
        z = s["ig_zahl"]
        ok("form %d zahl mit einheit, %r" % (f, z), re.sub(r"[^0-9.,+%]", "", s["zahl"]) in z)
        ok("form %d zahl mit einheit haelt die regeln" % f, z and not pruefe_eine(z, f, "ig_zahl")
           and z.strip() != s["zahl"].strip())
        ok("form %d datum der zahl wie in der caption, %s" % (f, s["ig_stand"]),
           _asof(s["instagram"]).lower().startswith("as of %s, " % s["ig_stand"]))
        ok("form %d caption nennt die zahl genau einmal" % f,
           len(_ig_zahlmuster(s["zahl"]).findall(s["instagram"])) == 1)
        ok("form %d caption nennt die quelle genau einmal" % f,
           s["instagram"].lower().count(s["herkunft"].rstrip(" .")) == 1)
    try:
        ig_stichtag({"herkunft": "source x", "x1": "a", "x2": "b"}, FAKE_NOW)
        ok("fremde quelle ohne datum wird nicht geraten", False)
    except Stop:
        ok("fremde quelle ohne datum wird nicht geraten", True)
    ok("stichtag ueber den jahreswechsel", ig_stichtag({"herkunft": "source x", "x2": "30 dec, source x"},
                                                      dt.datetime(2027, 1, 2, tzinfo=dt.timezone.utc))
       == dt.date(2026, 12, 30))
    # instagram im bauplan zahl_zuerst, datum_voran ist am tag schon vergeben
    s = seite_bauen(2, FAKE[2], FAKE_NOW, log, {"tage": {"2026-09-29": {"meme": "datum_voran"}}})
    ok("instagram fuehrt mit der zahl samt einheit (%s)" % s["bauplaene"]["instagram"],
       s["instagram"].lower().startswith(s["ig_zahl"].rstrip(" .").lower()))
    ok("instagram mit quelle, newsletter-zeile, 3 hashtags",
       "counted by Kaspa Pulse.\n\n%s\n\n#kaspa #kas #blockdag" % IG_ZEILE_BIO in s["instagram"])
    ok("instagram form 8 mit 4 hashtags", seite_bauen(8, FAKE[8], FAKE_NOW, log)["instagram"].endswith(
        "#kaspa #kas #blockdag #proofofwork"))
    ok("instagram faengt link, kaufwort, x-termin und zu viele tags", all(ig_pruefung(t, 2) for t in (
        s["instagram"].replace(IG_ZEILE_BIO, "see https://kaspapulse.com"),
        s["instagram"] + "\nthe wallet bought more",
        s["instagram"] + " #a #b #c")))
    # Messwerte im Tageslog (Ben, 10.10.2026)
    _BLOCKRATE.clear()
    # Die Gebuehrenreihe, jeden Tag ins Log (Ben, 11.10.2026)
    geb_ok = {"tage": 30, "von": "2026-08-30", "bis": "2026-09-28", "fees": 73020.31,
           "emission": 57213980.47, "verhaeltnis": 783.54}
    ok("an form-5-tagen wird die reihe nicht zweimal gemessen",
       gebuehren_reihe(FAKE_NOW, FAKE[5]) == geb_ok)
    ok("die reihe liegt unter gebuehren, auch wenn eine andere form lief",
       messwerte_fuer_log(3, FAKE[3], geb_ok)["gebuehren"] == geb_ok)
    ok("ohne reihe steht kein leerer schluessel im log",
       "gebuehren" not in messwerte_fuer_log(3, FAKE[3], {}))
    echt_5 = messen_5
    try:
        globals()["messen_5"] = lambda now: (_ for _ in ()).throw(
            Stop("nur 18 von 30 tagen mit gebuehr, 25 gebraucht"))
        ok("eine gebrochene reihe wirft nicht, sie wird zum ausfall",
           gebuehren_reihe(FAKE_NOW) == {"ausfall": "nur 18 von 30 tagen mit gebuehr, 25 gebraucht"})
        bruch = gebuehren_reihe(FAKE_NOW)
        globals()["messen_5"] = lambda now: 1 / 0
        ok("auch ein fehler beim abruf wird zum ausfall, nicht zum abbruch",
           gebuehren_reihe(FAKE_NOW).get("ausfall", "").startswith("ZeroDivisionError, "))
    finally:
        globals()["messen_5"] = echt_5
    heil = {"laeufe": [{"datum": "2026-10-05", "form": 9, "messwerte": {"gebuehren": geb_ok}}]}
    ok("heile reihe, keine meldung", gebuehren_bruch(heil, dt.date(2026, 10, 6), geb_ok) == "")
    meldung = gebuehren_bruch(heil, dt.date(2026, 10, 6), bruch)
    ok("am tag des bruchs eine meldung mit frist und letztem wert",
       meldung.startswith("gebuehrenreihe gebrochen, nur 18 von 30 tagen")
       and "784x" in meldung and "fenster bis 28 sep 2026" in meldung
       and "frisch gebraucht bis 2026-10-15" in meldung)
    schon = {"laeufe": heil["laeufe"] + [{"datum": "2026-10-06", "form": 4,
                                          "messwerte": {"gebuehren": bruch}}]}
    ok("am tag danach keine zweite meldung",
       gebuehren_bruch(schon, dt.date(2026, 10, 7), bruch) == "")
    ok("ein spaeterer eintrag zaehlt nicht fuer heute",
       "2026-10-15" in gebuehren_bruch(
           {"laeufe": heil["laeufe"] + [{"datum": "2026-10-20", "form": 4,
                                         "messwerte": {"gebuehren": bruch}}]},
           dt.date(2026, 10, 6), bruch))
    ok("ohne guten wert im log sagt die meldung genau das",
       gebuehren_bruch({"laeufe": [{"datum": "2026-10-05", "form": 9}]},
                       dt.date(2026, 10, 6), bruch).endswith("noch kein guter wert."))
    # Eine einzige Erinnerung, Tag 7 des Bruchs (Ben, 12.10.2026)
    def gebrochen(bis_tag, ab_tag=6):
        return {"laeufe": heil["laeufe"] + [
            {"datum": "2026-10-%02d" % d, "form": 4, "messwerte": {"gebuehren": bruch}}
            for d in range(ab_tag, bis_tag + 1)]}
    ok("tag 6 des bruchs, noch keine erinnerung",
       gebuehren_bruch(gebrochen(10), dt.date(2026, 10, 11), bruch) == "")
    ok("tag 7 des bruchs, eine erinnerung mit frist",
       gebuehren_bruch(gebrochen(11), dt.date(2026, 10, 12), bruch)
       == "gebuehrenreihe seit 7 tagen gebrochen, noch 3 tage bis zur frist am 2026-10-15.")
    ok("tag 8, keine zweite erinnerung",
       gebuehren_bruch(gebrochen(12), dt.date(2026, 10, 13), bruch) == "")
    ok("fehlende logtage holen die erinnerung nach, ohne negative frist",
       gebuehren_bruch(gebrochen(6), dt.date(2026, 10, 16), bruch)
       == "gebuehrenreihe seit 11 tagen gebrochen, die frist am 2026-10-15 ist vorbei,"
          " der monatsbau bricht ab.")
    ok("ohne guten wert im log keine erinnerung",
       gebuehren_bruch({"laeufe": [{"datum": "2026-10-06", "form": 4,
                                    "messwerte": {"gebuehren": bruch}}]},
                       dt.date(2026, 10, 20), bruch) == "")
    ok("form 4 legt die blockrate samt messfenster ab",
       messwerte_fuer_log(4, FAKE[4]) == {"bps": FAKE[4]["bps"], "blockrate_sek": BLOCKRATE_SEK,
                                          "daa": FAKE[4]["daa"]})
    ok("eine form ohne messwert legt nichts ab", messwerte_fuer_log(7, FAKE[7]) == {})
    ok("die blockrate kommt auch aus dem zwischenspeicher", (
        _BLOCKRATE.update({"bps": 10.16, "daa": 553000000}),
        messwerte_fuer_log(10, {"circ": 1, "max": 2}) == {"bps": 10.16, "daa": 553000000,
                                                          "blockrate_sek": BLOCKRATE_SEK})[1])
    _BLOCKRATE.clear()
    _BLOCKRATE.update({"bps": 9.962, "daa": 571410020})
    _ROH.update({"daa_start": 571404042, "daa_zuwachs": 5978, "fenster_sek": 600.074})
    ok("frischer lauf legt die rohzahl samt echtem fenster ab",
       messwerte_fuer_log(10, {"circ": 1, "max": 2}) == {
           "bps": 9.962, "daa": 571410020, "blockrate_sek": BLOCKRATE_SEK,
           "daa_start": 571404042, "daa_zuwachs": 5978, "fenster_sek": 600.074})
    ok("gespeicherte messung (--aus) bekommt keine fremde rohzahl",
       "daa_zuwachs" not in messwerte_fuer_log(4, FAKE[4]))
    _BLOCKRATE.clear()
    _ROH.clear()
    ok("nichts gemessen, nichts im log", messwerte_fuer_log(10, {"circ": 1, "max": 2}) == {})
    ok("ein eintrag mit messwerten bleibt einer je tag", (lambda lg: (
        log_eintragen(lg, {"datum": "2026-10-10", "form": 5, "messwerte": {"fees": 1.0}}),
        len(lg["laeufe"]) == 1 and lg["laeufe"][0]["messwerte"] == {"fees": 1.0})[1])(
            {"laeufe": [{"datum": "2026-10-10", "form": 4}]}))
    ok("instagram faengt die doppelte zahl", any("genau einmal" in f for f in ig_pruefung(
        s["instagram"] + "\n\n%s again" % s["zahl"], 2, s)))
    ok("instagram faengt die doppelte quelle", any("quelle" in f for f in ig_pruefung(
        s["instagram"] + "\n\n%s" % s["herkunft"], 2, s)))
    ok("instagram faengt das datum im zweiten block", any("bloecken" in f for f in ig_pruefung(
        s["instagram"] + "\n\nmeasured 29 sep 2026", 2, s)))
    ok("instagram faengt die fehlende newsletter-zeile", any("newsletter" in f for f in ig_pruefung(
        s["instagram"].replace(IG_ZEILE_BIO, "link in bio"), 2)))
    ok("instagram faengt zwei fragen", any("frage" in f for f in ig_pruefung(
        s["instagram"].replace(IG_ZEILE_BIO, "what? why? " + IG_ZEILE_BIO), 2)))
    ok("instagram faengt zu wenige bloecke", any("bloecke" in f for f in ig_pruefung(
        "\n\n".join(s["instagram"].split("\n\n")[1:]), 2)))
    ok("zahlmuster trennt 553 von 15530", len(_ig_zahlmuster("553M").findall("553 million, 15530")) == 1)
    ok("stopp-datum aus der seite", heute_iso({"datum": "9 oct 2026"}) == "2026-10-09")
    # die regeln selbst
    probe = lambda t, form=None: pruefe_eine(t, form, "probe")    # noqa: E731
    ok("wortliste sold", bool(probe("entity x sold coins")))
    ok("wortliste bought", bool(probe("the wallet bought more")))
    ok("wortliste whale", bool(probe("a whale moved")))
    ok("pfeil", bool(probe("2.18 \u2192 2.06")))
    ok("doppelpunkt", bool(probe("reward: 2.18")))
    ok("uhrzeit erlaubt", not probe("as of 29 sep 2026, 07:31 utc"))
    ok("domain", bool(probe("see kaspapulse.com")))
    ok("gate.io als label erlaubt", not probe("passed on to a gate.io labelled address"))
    ok("percent", bool(probe("30 percent above")))
    ok("zahlwort", bool(probe("twelve cuts a year")))
    ok("dollar", bool(probe("worth $50M")))
    ok("never ohne zeitraum", bool(probe("never this high")))
    ok("never mit zeitraum", not probe("the highest in our log since 13 aug 2026"))
    ok("record ohne zeitraum", bool(probe("a new record")))
    ok("angriff in form 8", bool(probe("an attacker would need 51 of the hashrate", 8)))
    s = seite_bauen(2, FAKE[2], FAKE_NOW, log)
    ok("form 2 ereignis bei 1.77M in 24 h", s["kopf"] == "ENTITY X MOVED")
    ok("andere chain faellt", bool(probe("48 blocks for bitcoin in the same time")))
    ok("echtzeit-wort faellt", bool(probe("sealed by proof of work, around the clock")))
    ok("echtzeit live faellt", bool(probe("tracked live")))
    # der threads-post vom 20.10. 17:10, wortgleich (Ben, 21.10.2026)
    ok("echtzeit now faellt", bool(probe("294,512 kaspa addresses now hold at least 100 KAS.")))
    ok("known faellt nicht, now steckt nur drin", not probe("a known address on 16 oct"))
    ok("nowhere faellt nicht, now steckt nur drin", not probe("the heap went nowhere on 16 oct"))
    ok("now faellt auch in der instagram-caption",
       any("echtzeit" in f for f in ig_pruefung("294,512 kaspa addresses now hold at least 100 KAS.", 9)))
    ok("form 9 traegt kein now mehr",
       not [k for k, v in seite_bauen(9, FAKE[9], FAKE_NOW, log).items()
            if isinstance(v, str) and re.search(r"\bnow\b", v)])
    s4 = seite_bauen(4, FAKE[4], FAKE_NOW, log)
    ok("form 4 heartbeat aus der blockrate", s4["bedeutung"] == "10 blocks for every heartbeat while you slept"
       and "resting pulse 60 assumed" in s4["datumszeile"])
    s9 = seite_bauen(9, FAKE[9], FAKE_NOW, log)
    ok("kaspalytics-form ohne counted by", "counted by" not in s9["datumszeile"]
       and "source kaspalytics" in s9["datumszeile"])
    s8 = seite_bauen(8, FAKE[8], FAKE_NOW, log)
    ok("form 8 ohne around the clock", "around the clock" not in json.dumps(s8, default=str))
    ok("eine rechnung fuer neue kas", abs(neue_kas("2026-09-28", "2026-09-28")[0]
                                          - emission_am_tag("2026-09-28")) < 1e-6)
    ok("form 2 ohne dollar", "$" not in json.dumps(s, default=str))
    ok("form 2, 'worth' mit wert faellt weiter",
       any("dollarwert" in f for f in textpruefung(dict(s, bedeutung="a wallet worth millions"), 2)))
    # objekt-regeln vom 30.09.2026
    ok("form 2, 1.77M von 1.52B ist unter 3 px, kein streifen", not s["streifen"]
       and "strip" not in s["bedeutung"] and "1.77M KAS came in" in s["bedeutung"])
    gross = dict(FAKE[2], bewegungen=[{"zeit_utc": "2026-09-29T08:03:36+00:00", "tx": "x",
                                       "netto": 300e6}])
    s2g = seite_bauen(2, gross, FAKE_NOW, log)
    ok("form 2, 300M gibt einen streifen", s2g["streifen"] and "bright strip" in s2g["bedeutung"])
    o9 = s9["objekt"](*objektzone(zahlgroesse(s9["zahl"])))
    ok("form 9, ein punkt je neuer adresse (348)", o9.count("<circle") == 348)
    ok("form 9, sieben spalten beschriftet", o9.count("<text") == 7)
    fall = dict(FAKE[9], tage=dict(FAKE[9]["tage"], **{"2026-09-23": 293031}))
    s9f = seite_bauen(9, fall, FAKE_NOW, log)
    o9f = s9f["objekt"](*objektzone(zahlgroesse(s9f["zahl"])))
    ok("form 9, tag mit rueckgang unter der linie im resteton",
       o9f.count("fill='%s'/>" % RESTTON) >= 159 and "below the line" in s9f["datumszeile"])
    s1 = seite_bauen(1, FAKE[1], FAKE_NOW, log)
    o1 = s1["objekt"](*objektzone(zahlgroesse(s1["zahl"])))
    ok("form 1, zwei saeulen, 21 sep und 28 sep beschriftet, die rechte hell",
       o1.count("<rect") == 2 and ">21 sep<" in o1 and ">28 sep<" in o1
       and o1.index(RESTTON) < o1.index(AK))
    # v4, texte (Ben, 30.09.2026)
    for f in sorted(FAKE):
        sf = seite_bauen(f, FAKE[f], FAKE_NOW, log)
        z = sf["x"].split("\n")
        ok("form %d, x in drei zeilen, zeile 1 ohne dezimalstelle, zeile 3 eine frage" % f,
           len(z) == 3 and not re.search(r"\d\.\d", z[0]) and z[2].endswith("?"))
        bp = sf["bauplaene"]["threads"]
        ok("form %d, threads mit eigenem text, frage nur beim bauplan frage (%s)" % (f, bp),
           sf["threads"] != sf["x"] and sf["threads"].count("?") == (1 if bp == "frage" else 0))
        ok("form %d, kein link und keine domain, auch nicht in der antwort (x-label)" % f,
           all("kaspapulse" not in sf[k] and "http" not in sf[k]
               for k in ("x", "discord", "bedeutung", "datumszeile", "kopf", "zahl", "antwort"))
           and not content_wache.LINK_ODER_DOMAIN.search(sf["antwort"]))
        ok("form %d, antwort wiederholt keine zahl aus bild oder post" % f,
           not (content_wache.kennzahlen(sf["antwort"]) & content_wache.kennzahlen(" ".join(bild_texte(sf)))))
        ok("form %d, discord ohne x-termin und ohne aufforderung zum teilen, mail-satz am ende" % f,
           not DISCORD_KOEDER.search(sf["discord"])
           and sf["discord"].endswith(__import__("stimme").schreibung(MAIL_SATZ)))
        ok("form %d, drei kanaele, drei bauplaene (%s)" % (f, sf["bauplaene"]),
           len(set(sf["bauplaene"].values())) == 3 and set(sf["bauplaene"]) == set(KANAL_FOLGE))
    kaputt = dict(seite_bauen(4, FAKE[4], FAKE_NOW, log))
    kaputt["x"] = "kaspa added 281,000.5 blocks.\n8 hours, 29 sep.\nhow many."
    fk = textpruefung(kaputt, 4)
    ok("dezimalstelle in zeile 1 faellt", any("dezimalstelle" in f for f in fk))
    ok("zeile 3 ohne fragezeichen faellt", any("fragezeichen" in f for f in fk))
    # stimm-regel (Ben, 07.11.2026): eine frage ohne den bauplan frage faellt
    kaputt = dict(seite_bauen(4, FAKE[4], FAKE_NOW, log))
    kaputt["threads"] += "\nHow many?"
    kaputt["bauplaene"] = dict(kaputt["bauplaene"], threads="pointe")
    ok("frage ohne bauplan frage faellt", any("frage ohne bauplan" in f for f in textpruefung(kaputt, 4)))
    kaputt = dict(seite_bauen(4, FAKE[4], FAKE_NOW, log))
    kaputt["discord"] = kaputt["discord"].lower()
    ok("kleingeschriebener discord-text faellt", any("klein" in f for f in textpruefung(kaputt, 4)))
    kaputt = dict(seite_bauen(4, FAKE[4], FAKE_NOW, log))
    kaputt["bauplaene"] = dict(kaputt["bauplaene"], discord=kaputt["bauplaene"]["threads"])
    ok("derselbe bauplan zweimal am tag faellt", any("selben tag" in f for f in textpruefung(kaputt, 4)))
    # stimm-regel ueber 14 tage und alle formen (Ben, 07.11.2026): je tag drei
    # verschiedene bauplaene, keine alte schlussfrage, hoechstens ein
    # methoden-wort, normale schreibung, und mit karussell und meme danach
    # bleibt fuer beide ein bauplan frei
    import stimme
    gesehen, fehlt = set(), []
    for i in range(14):
        jetzt = FAKE_NOW + dt.timedelta(days=i)
        for f in sorted(FAKE):
            st = {"tage": {}}
            try:
                sf = seite_bauen(f, FAKE[f], jetzt, log, st, jetzt.date().isoformat())
                for k in ("karussell", "meme"):
                    stimme.waehlen(jetzt.date(), k, lambda b: "Kaspa on %s." % tag(jetzt.date()) if b not in (
                        "frage", "vergleich", "beobachtung") or k == "meme" and b == "beobachtung" else
                        ("Who? On %s" % tag(jetzt.date()) if b == "frage" else None), st)
            except (Stop, stimme.StimmeStopp) as exc:
                fehlt.append("form %d am %s, %s" % (f, jetzt.date(), exc))
                continue
            gesehen |= set(sf["bauplaene"].values())
            alle = " ".join(sf[k] for k in KANAL_FOLGE).lower()
            for q in stimme.ALTE_FRAGEN:
                if q in alle:
                    fehlt.append("form %d am %s, alte frage %r" % (f, jetzt.date(), q))
            if stimme.tag_verstoesse(st["tage"][jetzt.date().isoformat()]):
                fehlt.append("form %d am %s, bauplan doppelt" % (f, jetzt.date()))
    ok("14 tage, alle formen, fuenf kanaele ohne doppelten bauplan%s" % (
        "" if not fehlt else ", " + "; ".join(fehlt[:3])), not fehlt)
    ok("die tagesgrafik nutzt ueber 14 tage mindestens 5 bauplaene (%s)" % ", ".join(sorted(gesehen)),
       len(gesehen) >= 5)
    ok("ohne bitcoin-zahl nie der bauplan vergleich", "vergleich" not in gesehen)
    # bauplan vergleich mit einer datierten bitcoin-zahl (nur probe, die datei gibt es noch nicht)
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        bpfad = Path(td) / "b.json"
        bpfad.write_text(json.dumps({"zahlen": [{"kennzahl": "blocks_8h", "datum": "2026-09-29",
                                                  "satz": "bitcoin targets 48 blocks in 8 hours, "
                                                          "protocol rule, as of 29 sep 2026"}]}))
        alt_b, stimme.BITCOIN = stimme.BITCOIN, bpfad
        try:
            # x hat vergleich schon am selben tag (zweiter lauf), der bauplan bleibt
            st = {"tage": {"2026-09-29": {"karussell": "zahl_zuerst", "meme": "datum_voran",
                                          "threads": "vergleich"}}}
            sv = seite_bauen(4, FAKE[4], FAKE_NOW, log, st, "2026-09-29")
            ok("bauplan vergleich mit datierter bitcoin-zahl haelt alle wachen (%s)" % sv["bauplaene"]["threads"],
               sv["bauplaene"]["threads"] == "vergleich" and "Bitcoin targets 48 blocks" in sv["threads"]
               and not textpruefung(sv, 4))
        finally:
            stimme.BITCOIN = alt_b
    kaputt = dict(seite_bauen(4, FAKE[4], FAKE_NOW, log))
    kaputt["discord"] += " " + antwort_link(4)
    ok("link im discord-text faellt", bool(textpruefung(kaputt, 4)))
    # x-label (Ben, 31.10.2026): kein link, keine domain, keine zahl doppelt
    s2 = seite_bauen(2, FAKE[2], FAKE_NOW, log)
    for zusatz in (" https://kaspapulse.com/x", " kaspapulse.com/x", " see kaspapulse.com"):
        kaputt = dict(s2, antwort=s2["antwort"] + zusatz)
        ok("x-label, %r in der antwort faellt" % zusatz.strip(),
           any("domain" in f for f in textpruefung(kaputt, 2)))
    kaputt = dict(s2, antwort="that is %s of all KAS. %s" % (s2["zahl"], MAIL_SATZ))
    ok("x-label, die zahl aus dem bild (%s) in der antwort faellt" % s2["zahl"],
       any("wiederholt" in f for f in textpruefung(kaputt, 2)))
    # der fall vom 31.10.2026: 5.55 % im bild, die antwort nannte sie noch einmal
    w2 = json.loads(json.dumps(FAKE[2]))
    w2["bal"] = w2["circ"] * 0.0555
    s555 = seite_bauen(2, w2, FAKE_NOW, log)
    ok("x-label, form 2 mit 5.55%% im bild, die antwort nennt sie nicht (%s)" % s555["zahl"],
       s555["zahl"] == "5.55%" and "5.55" not in s555["antwort"] and "kaspapulse" not in s555["antwort"]
       and s2["zahl"].rstrip("%") not in s2["antwort"])
    os.environ["X_LINKANTWORT"] = "an"
    try:
        mit = seite_bauen(4, FAKE[4], FAKE_NOW, log)
        ok("ohne x-label traegt die antwort den kurzlink genau einmal",
           mit["antwort"].endswith(" https://kaspapulse.com/x") and mit["antwort"].count("kaspapulse") == 1
           and "utm_" not in mit["antwort"])
        kaputt = dict(mit, antwort="about 10 per heartbeat.")
        ok("ohne x-label faellt eine antwort ohne link", any("link" in f for f in textpruefung(kaputt, 4)))
        lang = dict(mit)
        lang["antwort"] = "a" * 260 + " " + antwort_link(4)
        ok("antwort ueber 280 nach x-zaehlung faellt", any("280" in f for f in textpruefung(lang, 4)))
    finally:
        os.environ.pop("X_LINKANTWORT", None)
    ok("form 8, eine hashrate, als tageswert gekennzeichnet",
       "daily hashrate 28 sep" in s8["datumszeile"] and "measured" not in json.dumps(s8, default=str)
       and abs(FAKE[8]["ph"] - FAKE[8]["reihe"][-1]) < 1e-9)
    o4 = s4["objekt"](*objektzone(zahlgroesse(s4["zahl"])))
    ok("form 4, zwei balken ab null, bloecke hell, beide beschriftet, keine ekg-linie",
       o4.count("<rect") == 2 and "<path" not in o4 and ">your heartbeats, 28,800<" in o4
       and ">blocks, 281,000<" in o4 and o4.index(RESTTON) < o4.index(AK))
    s6 = seite_bauen(6, FAKE[6], FAKE_NOW, log)
    o6 = s6["objekt"](*objektzone(zahlgroesse(s6["zahl"])))
    k6 = ("datumszeile", "x", "threads", "discord", "instagram")
    ok("form 6, daa score mit source kaspa rest api, nirgends counted (Ben, 13.11.2026)",
       s6["herkunft"] == QUELLE_DAA and s6["datumszeile"].endswith(QUELLE_DAA)
       and all("counted" not in s6[k].lower() for k in k6 if s6.get(k))
       and all("source kaspa rest api" in s6[k].lower() for k in k6 if s6.get(k)))
    ok("form 6, zeile 1 rundet wie das bild", ("about %s million blocks" % s6["zahl"][:-1]) in s6["x"]
       and all(("%s million" % s6["zahl"][:-1]) in s6[k] for k in ("threads", "discord", "instagram") if s6.get(k)))
    ok("form 6, stichtag ist der tag der messung", s6["ig_stand"] == tag(FAKE_NOW.date()))
    ok("form 6, lineal vor und nach crescendo", ">may 2025<" in o6 and "80% of them since may 2025"
       in s6["bedeutung"])
    s7 = seite_bauen(7, FAKE[7], FAKE_NOW, log)
    o7 = s7["objekt"](*objektzone(zahlgroesse(s7["zahl"])))
    ok("form 7, zwei groessen im selben massstab", o7.count("<rect") == 2)
    # gegen was? jede form zeigt eine zweite groesse, einen rest oder vorher/nachher
    for f in sorted(FAKE):
        sf = seite_bauen(f, FAKE[f], FAKE_NOW, log)
        of = sf["objekt"](*objektzone(zahlgroesse(sf["zahl"])))
        farben = {c for c in (AK, RESTTON, AK_DUNKEL, TEXT2) if c in of}
        ok("form %d, gegen was, mindestens zwei toene im objekt" % f, len(farben) >= 2)
    # form 3 (Ben, 02.10.2026): die beiden letzten stufen tragen ihren wert,
    # die datumszeile bleibt kurz
    s3 = seite_bauen(3, FAKE[3], FAKE_NOW, log)
    o3 = s3["objekt"](*objektzone(zahlgroesse(s3["zahl"]), True))
    st3 = FAKE[3]["stufen"]
    ok("form 3, helle stufe und die davor beschriftet",
       (">%.2f</text>" % st3[-1]) in o3 and (">%.2f</text>" % st3[-2]) in o3)
    # seit 9.11.2026 (Ben) "computed by kaspa pulse from the emission schedule",
    # die zeile bricht damit auf zwei zeilen um, gerendert ohne ueberlappung
    ok("form 3, datumszeile ohne die werte, hoechstens zwei zeilen lang, computed aus dem emissionsplan",
       len(s3["datumszeile"]) <= 95 and "after" not in s3["datumszeile"]
       and s3["datumszeile"].endswith(RECHNUNG))
    ok("form 3 mit counted statt computed faellt auf",
       any("form 3 kommt aus dem emissionsplan" in f for f in textpruefung(
           dict(s3, datumszeile=s3["datumszeile"].replace(RECHNUNG, SELBST)), 3)))
    ok("form 3, caption, threads und discord nennen computed aus dem emissionsplan",
       all(RECHNUNG in s3[k].lower() for k in ("instagram", "threads", "discord") if s3.get(k))
       and all("counted" not in s3[k].lower() for k in ("instagram", "threads", "discord") if s3.get(k)))
    # die naechste stufe nur als schaetzung, ohne uhrzeit (Ben, 12.11.2026)
    import stufe_schaetzung
    k3 = ("bedeutung", "x", "threads", "discord", "instagram", "antwort")
    o3 = s3["objekt"](*objektzone(zahlgroesse(s3["zahl"])))
    ok("form 3, tage bis zur stufe als schaetzung in bild, caption, threads, discord und x (Ben, 20.11.2026)",
       ">about<" in o3 and ">estimate<" in o3
       and s3["ig_zahl"] == "about 6 days to the next block reward cut, around 5 oct, an estimate, "
                            "the step is set by daa score"
       and all("about 6 days" in s3[k].lower() and "around 5 oct, an estimate, the step is set by daa score"
               in s3[k].lower() for k in ("x", "threads", "discord", "instagram")))
    ok("form 3, instagram mit frage (bauplan frage zuerst, Ben, 23.11.2026)",
       s3["bauplaene"]["instagram"] == "frage" and s3["instagram"].count("?") == 1)
    ok("form 3, naechste stufe nur mit around und estimate, ohne uhrzeit",
       all(not stufe_schaetzung.verstoesse(s3[k], FAKE_NOW.date()) for k in k3 if s3.get(k))
       and "around 5 oct, an estimate" in s3["x"].lower() and "03:15" not in " ".join(s3.get(k, "") for k in k3))
    for k in k3:
        if s3.get(k) and stufe_schaetzung.verstoesse(s3[k], FAKE_NOW.date()):
            print("     %s, %s" % (k, stufe_schaetzung.verstoesse(s3[k], FAKE_NOW.date())))
    ok("datumszeile ueber %d zeichen wird abgelehnt" % DATUMSZEILE_MAX,
       any("hoechstens %d" % DATUMSZEILE_MAX in f for f in
           textpruefung(dict(s3, datumszeile=s3["datumszeile"] + " ·" + " x" * 80), 3)))
    # kollision mit der zahl des tages
    ok("zahl des tages blocks_per_day sperrt form 4 und 6", kollision("blocks_per_day") == {4, 6})
    ok("zahl des tages hashrate sperrt form 8", kollision("hashrate_move") == {8})
    ok("zahl des tages kurs sperrt nichts", kollision("weekly_line") == set())
    ok("schalter-karussell am 6.11. sperrt die hashrate, form 8",
       karussell_sperre(dt.date(2026, 11, 6)) == ("hashrate", {8}))
    ok("an anderen tagen keine karussell-sperre", karussell_sperre(dt.date(2026, 11, 5)) == (None, set()))
    woche = {"laeufe": [{"datum": "2026-10-06", "form": 2}, {"datum": "2026-10-07", "form": 3}]}
    tag_x = dt.date(2026, 10, 8)
    ohne, _ = waehle_form(tag_x, woche)
    mit, _ = waehle_form(tag_x, woche, verfuegbar=FREIGESCHALTET - kollision("blocks_per_day"))
    ok("heute waere form 4 dran, mit blocks_per_day kommt eine andere", ohne == 4 and mit not in (4, 6))
    lg2 = {"laeufe": [{"datum": "2026-10-01", "form": 3}]}
    log_eintragen(lg2, {"datum": "2026-10-01", "form": 2})
    log_eintragen(lg2, {"datum": "2026-10-02", "form": 4})
    ok("handlauf nach dem cron, ein eintrag je tag, die spaetere lieferung zaehlt",
       [(e["datum"], e["form"]) for e in lg2["laeufe"]] == [("2026-10-01", 2), ("2026-10-02", 4)])
    tmp = Path("/tmp/tagesgrafik-selbsttest-notd.json")
    tmp.write_text(json.dumps([{"date": "2026-09-30", "candidate": "blocks_per_day"}]))
    ok("zahl des tages aus dem log gelesen",
       notd_heute(dt.datetime(2026, 9, 30, 5, 30, tzinfo=dt.timezone.utc), tmp) == ("blocks_per_day", "aus dem log"))
    tmp.unlink()
    GESPERRTE_KENNZAHLEN.add("hashrate")
    alt_reihe = globals()["m_kl_reihe"]
    globals()["m_kl_reihe"] = lambda pfad, name, art: {"2026-09-%02d" % d: 796000.0 + d for d in range(20, 30)}
    try:
        w1 = messen_1(FAKE_NOW)
        ok("montags mit hashrate als zahl des tages nimmt form 1 die adressen",
           [k["was"] for k in w1["kandidaten"]] == ["holders"])
    finally:
        globals()["m_kl_reihe"] = alt_reihe
        GESPERRTE_KENNZAHLEN.clear()
    ok("form 4, blockrate ueber 10 minuten", BLOCKRATE_SEK == 600)
    # rotation
    mo = dt.date(2026, 10, 5)
    ok("montag gibt form 1", waehle_form(mo, log)[0] == 1)
    ok("reward-senkung schlaegt montag", waehle_form(mo, log, ereignis_cut=True)[0] == 3)
    ok("entity x schlaegt montag", waehle_form(mo, log, ereignis_ex=True)[0] == 2)
    # entity x mit 0 KAS (12.12.2026): form 2 faellt mit namen aus, keine division
    _alt = (globals()["m_supply"], globals()["m_balance"], globals()["m_entityx_bewegungen"])
    globals()["m_supply"] = lambda: (27.85e9, 28.7e9)
    globals()["m_balance"] = lambda adr: 0.0
    globals()["m_entityx_bewegungen"] = lambda tage=7: [{"zeit_utc": "2026-12-12T07:39:00+00:00",
                                                        "netto": -1585601888.0}]
    try:
        messen_2(dt.datetime(2026, 12, 15, 6, 30, tzinfo=dt.timezone.utc))
        ok("form 2 bei kontostand 0 faellt aus", False)
    except Stop as exc:
        ok("form 2 bei kontostand 0 faellt aus, mit namen", "entity x kontostand 0" in str(exc))
    except ZeroDivisionError:
        ok("form 2 bei kontostand 0 ohne division durch null", False)
    finally:
        globals()["m_supply"], globals()["m_balance"], globals()["m_entityx_bewegungen"] = _alt
    di = dt.date(2026, 10, 6)
    log2 = {"laeufe": [{"datum": "2026-10-05", "form": 1}, {"datum": "2026-10-02", "form": 2}]}
    f, _ = waehle_form(di, log2)
    ok("rotation nimmt keine form 1 am dienstag", f != 1)
    woche = {"laeufe": [{"datum": "2026-10-0%d" % (5 + i), "form": g} for i, g in enumerate((1, 2, 3, 4))]}
    f, _ = waehle_form(dt.date(2026, 10, 9), woche)
    ok("keine form zweimal in derselben woche", f not in (2, 3, 4))
    # countdown an tag 10, 7 und 3 vor dem schritt (Ben, 23.11.2026), der schritt
    # um den 5.12.2026 00:29 utc, wie am 23.11. aus dem daa-score geschaetzt
    nxt = dt.datetime(2026, 12, 5, 0, 29, tzinfo=dt.timezone.utc).timestamp()
    prev = nxt - reward_plan().STEP
    nach = nxt + reward_plan().STEP

    def tage(berlin):
        return (nxt - dt.datetime.fromisoformat(berlin).timestamp()) / 86400
    ok("countdown-plan 25.11., 28.11. und 2.12.", countdown_plan(nxt) == [
        (10, dt.date(2026, 11, 25)), (7, dt.date(2026, 11, 28)), (3, dt.date(2026, 12, 2))])
    w47 = {"laeufe": [{"datum": "2026-11-23", "form": 1}, {"datum": "2026-11-24", "form": 5}]}
    e, ct, sp, txt = cut_lage(dt.date(2026, 11, 25), tage("2026-11-25T07:30:00+01:00"), nxt, prev, w47)
    ok("25.11. tag 10 gibt form 3", e and not ct and 3 not in sp and "tag 10" in txt
       and waehle_form(dt.date(2026, 11, 25), w47, e, False, FREIGESCHALTET - sp)[0] == 3)
    w47["laeufe"].append({"datum": "2026-11-25", "form": 3})
    e, ct, sp, _ = cut_lage(dt.date(2026, 11, 26), tage("2026-11-26T07:30:00+01:00"), nxt, prev, w47)
    f, _ = waehle_form(dt.date(2026, 11, 26), w47, e, False, FREIGESCHALTET - sp)
    ok("26.11. kein countdown-tag, form 3 gesperrt, rotation waehlt %d" % f, not e and 3 in sp and f != 3)
    w47["laeufe"].append({"datum": "2026-11-26", "form": f})
    e, ct, sp, _ = cut_lage(dt.date(2026, 11, 28), tage("2026-11-28T07:30:00+01:00"), nxt, prev, w47)
    ok("28.11. tag 7 gibt form 3, auch in derselben woche wie der 25.11.", e
       and waehle_form(dt.date(2026, 11, 28), w47, e, False, FREIGESCHALTET - sp)[0] == 3)
    e, ct, sp, _ = cut_lage(dt.date(2026, 12, 2), tage("2026-12-02T07:30:00+01:00"), nxt, prev, w47)
    ok("2.12. tag 3 gibt form 3", e and 3 not in sp)
    e, ct, sp, _ = cut_lage(dt.date(2026, 12, 2), tage("2026-12-02T07:30:00+01:00"), nxt, prev,
                            {"laeufe": [{"datum": "2026-12-02", "form": 3}]})
    ok("am selben tag kein zweites mal", not e and 3 in sp)
    e, ct, sp, _ = cut_lage(dt.date(2026, 12, 5), 30.2, nach, nxt, w47)
    ok("5.12. tag der senkung gibt form 10", ct and not e
       and waehle_form(dt.date(2026, 12, 5), w47, e, False, FREIGESCHALTET - sp, ct)[0] == 10)
    e, ct, sp, _ = cut_lage(dt.date(2026, 12, 6), 29.2, nach, nxt, w47)
    ok("6.12. nach der senkung kein countdown, form 3 gesperrt", not e and not ct and sp == {3})
    e, ct, sp, _ = cut_lage(dt.date(2026, 11, 30), tage("2026-11-30T07:30:00+01:00"), nxt, prev, w47)
    ok("woche der senkung haelt form 10 frei", 10 in sp and not e)
    e, ct, sp, _ = cut_lage(dt.date(2026, 11, 20), tage("2026-11-20T07:30:00+01:00"), nxt, prev, w47)
    ok("20.11. (15 tage) kein countdown-bild mehr in der rotation", not e and 3 in sp)
    gezaehlt = {}
    lg = {"laeufe": []}
    d = dt.date(2026, 10, 1)
    for _ in range(90):
        f, _ = waehle_form(d, lg, verfuegbar=FREIGESCHALTET - {7})
        lg["laeufe"].append({"datum": d.isoformat(), "form": f})
        gezaehlt[f] = gezaehlt.get(f, 0) + 1
        d += dt.timedelta(days=1)
    pro_monat = {f: n / 3 for f, n in gezaehlt.items()}
    ok("90 tage, jede form etwa dreimal im monat %s" % {f: round(v, 1) for f, v in sorted(pro_monat.items())},
       all(2 <= v <= 5 for v in pro_monat.values()))
    doppelt = False
    for e in lg["laeufe"]:
        dd = dt.date.fromisoformat(e["datum"])
        # form 4 am dienstag und freitag ist ab 11.12. gewollt zweimal die
        # woche (Ben, 07.12.2026), sie zaehlt hier nicht
        gleich = [x for x in lg["laeufe"] if x["form"] == e["form"] and x["form"] != 1
                  and not (x["form"] == 4 and alltag_tag(dt.date.fromisoformat(x["datum"])))
                  and dt.date.fromisoformat(x["datum"]).isocalendar()[:2] == dd.isocalendar()[:2]]
        doppelt |= len(gleich) > 1
    ok("90 tage ohne doppelte form in einer woche", not doppelt)
    # alltag am dienstag und freitag ab fr 11.12.2026 (Ben, 07.12.2026)
    ok("fr 11.12. und di 15.12. nehmen form 4, fr 4.12. und di 8.12. noch nicht",
       waehle_form(dt.date(2026, 12, 11), {"laeufe": []})[0] == 4
       and waehle_form(dt.date(2026, 12, 15), {"laeufe": [{"datum": "2026-12-11", "form": 4}]})[0] == 4
       and alltag_tag(dt.date(2026, 12, 4)) is None and alltag_tag(dt.date(2026, 12, 8)) is None)
    ok("mittwoch 16.12. ist kein alltagstag", alltag_tag(dt.date(2026, 12, 16)) is None
       and waehle_form(dt.date(2026, 12, 16), {"laeufe": [{"datum": "2026-12-15", "form": 4}]})[0] != 4)
    ok("alltag schlaegt entity x, countdown und reward-tag schlagen alltag",
       waehle_form(dt.date(2026, 12, 18), {"laeufe": []}, ereignis_ex=True)[0] == 4
       and waehle_form(dt.date(2026, 12, 18), {"laeufe": []}, ereignis_cut=True)[0] == 3
       and waehle_form(dt.date(2026, 12, 18), {"laeufe": []}, cut_tag=True)[0] == 10)
    ok("ohne form 4 (zahl des tages blocks) geht die rotation weiter",
       waehle_form(dt.date(2026, 12, 18), {"laeufe": []}, verfuegbar=FREIGESCHALTET - {4})[0] != 4)
    di = dt.datetime(2026, 12, 15, 7, 30, tzinfo=dt.timezone.utc)
    fr = dt.datetime(2026, 12, 11, 7, 30, tzinfo=dt.timezone.utc)
    sdi = seite_bauen(4, dict(FAKE[4], zeitraum="mittag"), di, log)
    sfr = seite_bauen(4, dict(FAKE[4], zeitraum="schlaf"), fr, log)
    ok("dienstag: mittagspause im ersten satz, auf 30 minuten umgerechnet (%s)" % sdi["ig_zahl"],
       sdi["ig_zahl"] == "17,600 blocks during your lunch break" and sdi["kopf"] == "YOUR LUNCH BREAK"
       and sdi["instagram"].startswith("17,600 blocks during your lunch break")
       and "the same 30 minutes" in sdi["datumszeile"] and "counted by kaspa pulse" in sdi["datumszeile"])
    ok("freitag: die nacht im ersten satz, auf 8 stunden umgerechnet (%s)" % sfr["ig_zahl"],
       sfr["ig_zahl"] == "281,000 blocks while you slept"
       and sfr["instagram"].startswith("281,000 blocks while you slept")
       and "counted by kaspa pulse" in sfr["datumszeile"])
    ok("alltag ohne echtzeit, kurs und fremde chain",
       not any(f for t in (sdi, sfr) for f in ig_pruefung(t["instagram"], 4, t))
       and not re.search(r"(?i)\b(now|live|price|\$|bitcoin|ethereum)\b", sdi["instagram"] + sfr["instagram"]))
    ok("form 13 (nodes) gesperrt", 13 not in FREIGESCHALTET and 12 not in FORMEN)
    s11 = seite_bauen(11, FAKE[11], FAKE_NOW, log)
    o11 = s11["objekt"](*objektzone(zahlgroesse(s11["zahl"])))
    ok("form 11, kopf, zahl und bedeutung", s11["kopf"] == "SLEEPING COINS" and s11["zahl"] == "50.58%"
       and s11["bedeutung"] == "half of all KAS has not moved in a year")
    ok("form 11, balken hell, darin dunkel, rest im dritten ton",
       o11.count("<rect") == 6 and AK in o11 and AK_DUNKEL in o11 and RESTTON in o11)
    ok("form 11, datumszeile nur mit quelle, ohne counted by",
       s11["datumszeile"].endswith("source kaspalytics, age estimated by daa score, 28 sep 2026")
       and SELBST not in s11["datumszeile"])
    ok("form 11, die 2-jahres-zahl steht in der legende, die antwort wiederholt sie nicht",
       "25.75%" not in s11["antwort"] and "50.58%" not in s11["antwort"] and "kaspapulse" not in s11["antwort"])
    for wort in ("dormant", "hodl", "diamond hands"):
        ok("form 11, %r faellt" % wort, bool(pruefe_eine("the %s coins stay put" % wort, 11)))
    ok("form 11, motiv faellt", bool(pruefe_eine("holders are waiting deliberately", 11)))
    ok("form 11 laeuft in der rotation", 11 in FREIGESCHALTET)
    alt_reihe = globals()["m_kl_reihe"]
    globals()["m_kl_reihe"] = lambda pfad, name, art: (
        {"2026-09-28": 50.58, "2026-09-29": 50.6, "2026-09-30": 50.53} if "1year" in pfad
        else {"2026-09-28": 25.75, "2026-09-29": 25.77, "2026-09-30": 25.79})
    try:
        w11 = messen_11(dt.datetime(2026, 9, 30, 18, 26, tzinfo=dt.timezone.utc))
        ok("form 11 liest nie den laufenden tag", w11["stichtag"] == "2026-09-29")
    finally:
        globals()["m_kl_reihe"] = alt_reihe
    # zeitplan-sperre, ohne netz: vor 07:00 Berlin und nach einer lieferung
    alt = os.environ.get("TG_JETZT")
    os.environ["TG_JETZT"] = "2026-10-01T06:30:00+02:00"
    ok("zeitplan vor 07:00 Berlin liefert nicht", main(["--zeitplan", "--out", "/tmp"]) == 0)
    global LOG
    alt_log, LOG = LOG, Path("/tmp/tagesgrafik-selbsttest-log.json")
    LOG.write_text(json.dumps({"laeufe": [{"datum": "2026-10-01", "form": 4}]}))
    os.environ["TG_JETZT"] = "2026-10-01T08:30:00+02:00"
    ok("zweiter termin am selben tag liefert nicht", main(["--zeitplan", "--out", "/tmp"]) == 0)
    LOG.unlink()
    LOG = alt_log
    if alt is None:
        os.environ.pop("TG_JETZT", None)
    else:
        os.environ["TG_JETZT"] = alt
    ok("selbstpruefung muss mit ja oder nein beginnen",
       any("selbstpruefung" in f for f in textpruefung(dict(seite_bauen(3, FAKE[3], FAKE_NOW, log),
                                                             pruefung="vielleicht"), 3)))
    ok("emission am tag mit senkung geteilt",
       abs(emission_am_tag("2026-10-05") - (2.18268 * 10 * 11744 + 2.06023 * 10 * (86400 - 11744)))
       < 20000)
    # form 7 nie mit platzhalter (Ben, 17.10.2026)
    global COMMUNITY
    alt_comm = COMMUNITY
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        COMMUNITY = Path(td) / "c.json"
        COMMUNITY.write_text(json.dumps({"fragen": []}))
        try:
            messen_7(FAKE_NOW)
            ok("form 7 ohne offene frage faellt aus", False)
        except Stop:
            ok("form 7 ohne offene frage faellt aus", True)
        COMMUNITY.write_text(json.dumps({"fragen": [FAKE[7]["eintrag"]]}))
        try:
            messen_7(FAKE_NOW)
            ok("form 7 mit @PLATZHALTER faellt aus", False)
        except Stop as exc:
            ok("form 7 mit @PLATZHALTER faellt aus", "platzhalter" in str(exc))
        echt = dict(FAKE[7]["eintrag"], name="#data-requests")
        COMMUNITY.write_text(json.dumps({"fragen": [echt]}))
        ok("form 7 mit echter frage laeuft", messen_7(FAKE_NOW)["eintrag"]["name"] == "#data-requests")
    COMMUNITY = alt_comm
    ok("die echte community-datei hat keine offene frage mit platzhalter",
       not any(isinstance(v, str) and "platzhalter" in v.lower()
               for e in json.loads(COMMUNITY.read_text()).get("fragen", []) if e.get("offen")
               for v in e.values()))
    # threads-text ist der x-text, er muss die threads-wache halten (Ben, 17.10.2026)
    import threads
    for f in sorted(FAKE):
        bef = threads.wache(seite_bauen(f, FAKE[f], FAKE_NOW, log)["x"])
        ok("form %d, x-text haelt die threads-wache%s" % (f, "" if not bef else ", " + "; ".join(bef)), not bef)
    # look-takt und geruest (Ben, 15.10.2026)
    nach_diagramm = {"laeufe": [{"datum": "2026-10-06", "form": 8}]}
    f, _ = waehle_form(dt.date(2026, 10, 7), nach_diagramm)
    ok("nach einem diagramm kein diagramm (form %d)" % f, GERUEST[f] != "diagramm")
    f, _ = waehle_form(dt.date(2026, 10, 11), {"laeufe": []})
    ok("sonntag kein diagramm, montag kommt form 1 (form %d)" % f, GERUEST[f] != "diagramm")
    ok("montag bleibt form 1 auch nach einem diagramm",
       waehle_form(dt.date(2026, 10, 12), {"laeufe": [{"datum": "2026-10-11", "form": 9}]})[0] == 1)
    ok("jede freigeschaltete form hat ein geruest", FREIGESCHALTET <= set(GERUEST))
    ok("zahl mit einheit wird geteilt", zahl_teilen("344.5 PH/s") == ("344.5", "PH/s")
       and zahl_teilen("96.60%") == ("96.60%", "") and zahl_teilen("6 days") == ("6", "days"))
    ok("grosse zahl nie unter 200", all(zahlgroesse(z) >= 200 for z in
                                        ("1", "293,501", "1,234,567,890", "344.5 PH/s")))
    for lk in ("dunkel", "hell", "teal"):
        h = html(seite_bauen(8, FAKE[8], FAKE_NOW, log), lk)
        import look_takt
        import wortmarke
        ok("html im look %s, grund und schriften eingebettet" % lk,
           look_takt.LOOKS[lk]["grund"] in h and "@font-face" in h and "fonts.googleapis" not in h)
        # Marken-Umstellung (Ben, 21.10.2026): kein falke mehr, die wortmarke
        # aus scripts/wortmarke.py steht im fuss, je look in seinen farben
        ok("look %s traegt die wortmarke und kein bild" % lk,
           wortmarke.html() in h and "<img" not in h
           and all(f in h for f in wortmarke.farben(lk)))
    look_setzen("dunkel")
    try:
        import playwright  # noqa: F401
        import tempfile
        import look_takt
        with tempfile.TemporaryDirectory() as td:
            sp = {"kanaele": {"tagesgrafik/x": [{"datum": "2026-09-28", "schritt": 0, "look": "dunkel"}]}}
            png, vpng, kb, looks = kanaele_rendern(seite_bauen(8, FAKE[8], FAKE_NOW, log),
                                                   Path(td) / "tagesgrafik-2026-09-29-form08.png",
                                                   dt.date(2026, 9, 29), sp)
            ok("vier kanaele gerendert, instagram unter dem alten namen",
               png.name == "tagesgrafik-2026-09-29-form08.png" and sorted(kb) == ["discord", "threads", "x"]
               and all(Path(q).exists() for q in kb.values()) and vpng.exists())
            ok("jeder kanal aus seinem takt (x %s)" % looks["x"],
               looks["x"] == "hell" and looks["instagram"] == "dunkel")
    except ImportError:
        print("     playwright fehlt, render-probe uebersprungen")
    # ------------------------------------------------ #daily-graphic (21.10.2026)
    # Der zweite, oeffentliche Versand. Nichts geht ins Netz: OEFFNER faengt
    # die Anfrage ab, und der Haken prueft, WAS genau rausgegangen waere.
    import tempfile as _tf
    gesendet = []

    class _Antwort:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def _faenger(req, timeout=60):
        gesendet.append(req)
        return _Antwort()

    def _teile(req):
        """(text, dateinamen) aus einem mehrteiligen Rumpf."""
        roh = req.data
        kopf, _, rest = roh.partition(b'name="payload_json"')
        txt = rest.split(b"\r\n\r\n", 1)[1].split(b"\r\n--", 1)[0]
        namen = re.findall(rb'name="(files\[\d+\])"; filename="([^"]+)"', roh)
        return json.loads(txt.decode()), [n[1].decode() for n in namen]

    sd = seite_bauen(9, FAKE[9], FAKE_NOW, log)
    alt_oeffner, alt_ziel = globals()["OEFFNER"], os.environ.get("ZIEL")
    alt_secret = os.environ.get(ENV_OEFFENTLICH)
    try:
        globals()["OEFFNER"] = _faenger
        os.environ.pop("ZIEL", None)
        os.environ.pop(ENV_OEFFENTLICH, None)
        with _tf.TemporaryDirectory() as td:
            bild = Path(td) / "tagesgrafik-discord.png"
            bild.write_bytes(b"\x89PNG\r\n\x1a\nnicht echt")
            # 4. fehlt das secret, wird nur protokolliert, ohne abbruch
            gesendet.clear()
            zeile = oeffentlich_senden(sd, bild)
            ok("ohne secret nur eine zeile, kein versand, kein abbruch",
               ENV_OEFFENTLICH in zeile and not gesendet)
            # 3. ZIEL=moderator haelt den oeffentlichen versand weiter an
            os.environ["ZIEL"] = "moderator"
            gesendet.clear()
            zeile = oeffentlich_senden(sd, bild, hook="https://discord.test/hook/geheim")
            ok("ZIEL=moderator postet nichts oeffentlich",
               "ZIEL=moderator" in zeile and not gesendet)
            os.environ.pop("ZIEL", None)
            # kein bild, kein versand
            gesendet.clear()
            zeile = oeffentlich_senden(sd, Path(td) / "gibtsnicht.png",
                                       hook="https://discord.test/hook/geheim")
            ok("ohne discord-bild kein versand", "kein discord-bild" in zeile and not gesendet)
            # 2. mit secret geht genau der discord-text und genau ein bild raus
            os.environ[ENV_OEFFENTLICH] = "https://discord.test/hook/geheim"
            gesendet.clear()
            zeile = oeffentlich_senden(sd, bild)
            ok("mit secret genau ein versand", len(gesendet) == 1 and "http 200" in zeile)
            nutz, namen = _teile(gesendet[0])
            ok("oeffentlich steht genau der discord-text", nutz["content"] == sd["discord"])
            ok("oeffentlich haengt genau das discord-bild dran", namen == [bild.name])
            ok("oeffentlich pingt niemanden", nutz["allowed_mentions"] == {"parse": []})
            fremd = [w for w in ("selbstpruefung", "kontrolle", "ANTWORT", "INSTAGRAM",
                                 "#daily-graphic",
                                 sd["antwort"].replace(__import__("stimme").schreibung(MAIL_SATZ), "").strip(),
                                 sd["instagram"], sd["pruefung"])
                     if w and w in nutz["content"]]
            ok("nichts aus der kontrolle im oeffentlichen post", not fremd)
            ok("der oeffentliche text ist schon durch die wache",
               not pruefe_eine(sd["discord"].replace(MAIL_SATZ, ""), 9, "discord"))
            # ein fehler im versand bricht nicht ab und nennt keine adresse
            def _kaputt(req, timeout=60):
                raise urllib.error.HTTPError("https://discord.test/hook/geheim", 404,
                                             "Not Found", None, None)
            globals()["OEFFNER"] = _kaputt
            zeile = oeffentlich_senden(sd, bild)
            ok("ein fehler bricht nicht ab und nennt keine adresse",
               "fehlgeschlagen" in zeile and "discord.test" not in zeile and "geheim" not in zeile)
            # 1. die kontrolle geht nach #ops-log, der x-post als von hand
            import ops_melden
            gesendet_ops = []
            alt_post = ops_melden._post
            ops_melden._post = lambda url, body, typ, timeout=60: gesendet_ops.append((url, body)) or 204
            alt_hooks = {k: os.environ.get(k) for k in ("DISCORD_WEBHOOK_OPS", "DISCORD_WEBHOOK_LOG")}
            os.environ["DISCORD_WEBHOOK_OPS"] = "https://discord.test/hook/hand"
            os.environ["DISCORD_WEBHOOK_LOG"] = "https://discord.test/hook/log"
            try:
                kb = {"threads": bild, "x": bild, "discord": bild}
                ops_senden(bild, bild, dict(sd, instagram=""), 9, "probe", kb, {})
                ziele = [u.rsplit("/", 1)[1] for u, _ in gesendet_ops]
                ok("kontrolle nach ops-log, x-post nach moderator-only", ziele == ["log", "hand"])
                ok("die kontrolle schickt weiter fuenf bilder", gesendet_ops[0][1].count(b'filename="') == 5)
                ok("der x-post beginnt mit von hand, nennt 17:00, x und den text",
                   all(w.encode() in gesendet_ops[1][1] for w in ("VON HAND", X_ZEIT, "X.",
                                                                  "x.com/compose")))
                gesendet_ops.clear()
                os.environ["ZIEL"] = "moderator"
                ops_senden(bild, bild, dict(sd, instagram=""), 9, "probe", kb, {})
                ok("im trockenlauf kein von hand", [u.rsplit("/", 1)[1] for u, _ in gesendet_ops] == ["log"])
                os.environ.pop("ZIEL", None)
            finally:
                ops_melden._post = alt_post
                for k, v in alt_hooks.items():
                    os.environ.pop(k, None)
                    if v is not None:
                        os.environ[k] = v
    finally:
        globals()["OEFFNER"] = alt_oeffner
        for k, v in ((ENV_OEFFENTLICH, alt_secret), ("ZIEL", alt_ziel)):
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v
    ok("eine adresse wird aus jeder meldung entfernt",
       "geheim" not in _ohne_url("kaputt bei https://discord.com/api/webhooks/1/geheim jetzt"))
    if alt_linkantwort is not None:
        os.environ["X_LINKANTWORT"] = alt_linkantwort
    print("%d fehler" % fehler)
    return 1 if fehler else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as exc:
        print("ABBRUCH %s" % exc)
        sys.exit(1)
