#!/usr/bin/env python3
"""
baut das cheat sheet "the 8 kaspa numbers whales watch" aus unseren reihen

Edition 1 (Oktober 2026) hat Ben von Hand gebaut, mit CSV-Dateien, die ich
ihm geliefert hatte, und Schriften aus node_modules. Das laeuft einmal.
Monatlich laeuft es nur, wenn die Zahlen aus denselben Reihen kommen, aus
denen auch die Seiten und die Tagesgrafik leben, und wenn ein Lauf abbricht,
statt eine alte Zahl mit neuem Datum zu zeigen.

Die Texte stehen hier so, wie Ben sie in Fassung 2 freigegeben hat. Geaendert
wird daran nichts, auch keine Wortstellung. Was sich jeden Monat aendert,
sind die Zahlen darin, und die stehen als Platzhalter.

DIE REGEL, DIE DEN GANZEN BAU TRAEGT
Jede Zahl bringt ihren Stichtag mit. Ist ein Stichtag aelter als
FRIST_TAGE, bricht der Lauf ab und nennt die Zahl beim Namen. Kein
stillschweigendes Weiterverwenden: ein PDF mit "edition 2 - november" und
einem Gebuehrenwert vom September waere eine Luege mit Datum.

ACHSEN UND ABGELEITETE ZAHLEN
In Edition 1 standen die Achsengrenzen, die Quadratzahl im Gebuehrenraster,
der aktuelle Reward und das 7-Tage-Mittel als Zahl im Quelltext. Hier wird
alles gerechnet, siehe achse() und die vorlagen. Der Selbsttest baut mit den
Daten vom 11.10.2026 und prueft, dass dieselben Zahlen herauskommen wie in
Fassung 2.1, der veroeffentlichten Ausgabe.

AUFRUFE
    --probe [--aus datei]   nur messen, probe als json auf stdout
    --bauen [--aus datei]   html und pdf nach graphics/cheat-sheet/
    --selbsttest            mit scripts/cheat-sheet-probe.json, ohne netz
    --edition N             ausgabe-nummer erzwingen (sonst log + 1)
    --stand JJJJ-MM-TT      als dieser tag rechnen (frist, "x days from")
"""
import argparse
import base64
import datetime as dt
import json
import math
import os
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

REPO = Path(__file__).resolve().parent.parent
SCHRIFTEN = REPO / "graphics" / "fonts"
AUS = REPO / "graphics" / "cheat-sheet"
PROBE_FEST = REPO / "scripts" / "cheat-sheet-probe.json"
LOG = REPO / "data" / "cheat-sheet-log.json"
WEBSEITE = REPO / "kaspa-pulse-cheat-sheet.pdf"

FRIST_TAGE = 10                      # aelterer Stichtag, dann Abbruch
SEITE_PX = (1080, 1350)
TITEL = "The 8 Kaspa numbers whales watch"

BG, SURF, LINE = "#080B0F", "#0E1418", "#1B252B"
# INK3 von #6F7E7B (4.6:1) auf #96A5A2: 7.7:1 auf BG, 7.2:1 auf SURF, die
# Grafik-Regel 7:1 (Ben, 25.10.2026). Nur die Farbe, kein Satz geaendert.
INK, INK2, INK3 = "#F2F5F4", "#A9B7B4", "#96A5A2"
ACC, ACCD, ACCF = "#49EACB", "#1F6B5D", "#123D36"

MONATE = ["jan", "feb", "mar", "apr", "may", "jun",
          "jul", "aug", "sep", "oct", "nov", "dec"]
MONATE_LANG = ["january", "february", "march", "april", "may", "june", "july",
               "august", "september", "october", "november", "december"]


def _stufe():
    import stufe_schaetzung
    return stufe_schaetzung


class Abbruch(Exception):
    """Eine Zahl fehlt oder ist zu alt. Lieber kein PDF als ein falsches."""


# ------------------------------------------------------------------ werkzeug

def fmt(n, d=0):
    return "{:,.{}f}".format(float(n), d)


def tag_lang(d):
    """2026-10-10 -> "10 oct 2026"."""
    d = dt.date.fromisoformat(str(d)[:10])
    return "%d %s %d" % (d.day, MONATE[d.month - 1], d.year)


def tag_kurz(d):
    """2026-07-19 -> "19 jul"."""
    d = dt.date.fromisoformat(str(d)[:10])
    return "%d %s" % (d.day, MONATE[d.month - 1])


def tag_monat(d):
    """2026-06-30 -> "30 june", mit ausgeschriebenem Monat und ohne Jahr."""
    d = dt.date.fromisoformat(str(d)[:10])
    return "%d %s" % (d.day, MONATE_LANG[d.month - 1])


def spanne(von, bis, lang=True):
    """"4 to 10 oct 2026" im selben Monat, sonst "28 sep to 4 oct 2026"."""
    a = dt.date.fromisoformat(str(von)[:10])
    b = dt.date.fromisoformat(str(bis)[:10])
    ende = tag_lang(b) if lang else tag_kurz(b)
    if (a.year, a.month) == (b.year, b.month):
        return "%d to %s" % (a.day, ende)
    return "%s to %s" % (tag_kurz(a), ende)


def mio(v):
    """56765432 -> "56.77 million"."""
    return "%.2f million" % (float(v) / 1e6)


def alter(stichtag, heute):
    return (heute - dt.date.fromisoformat(str(stichtag)[:10])).days


# ------------------------------------------------------------------- achsen
#
# Edition 1 hatte 13.4 bis 14.4, 290 bis 380 und 0 bis 300000 im Quelltext.
# Hier dieselbe Rechnung fuer alle drei Diagramme:
#
#   schritt  die groesste "runde" Zahl (1, 2, 2.5, 5 mal Zehnerpotenz),
#            die hoechstens ein Drittel der Spanne ist. Ein Drittel, weil
#            line_chart vier Hilfslinien in Dritteln zieht.
#   grenzen  Spanne um ein Fuenftel polstern, dann nach aussen auf ein
#            Vielfaches des Schritts runden. Sonst klebt die Linie am Rahmen.
#
# Eine kumulierte Reihe faengt bei null an und endet auf ihrem Hoechstwert.
# Die polstert nicht, sie laeuft von 0 bis zum naechsten Schritt ueber dem
# letzten Punkt.
POLSTER = 0.2
NETT = (1.0, 2.0, 2.5, 5.0)


def kontrast_hex(a, b):
    """WCAG-Kontrast zweier Farben in #RRGGBB."""
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def nett_schritt(hoechstens):
    """Groesste runde Zahl <= hoechstens."""
    if hoechstens <= 0:
        raise Abbruch("achse ohne spanne")
    p = math.floor(math.log10(hoechstens))
    best = None
    for k in (p - 1, p, p + 1):
        for n in NETT:
            s = n * 10 ** k
            if s <= hoechstens + 1e-12 and (best is None or s > best):
                best = s
    return best


def achse(werte, polster=POLSTER):
    w = [v for v in werte if v is not None]
    lo, hi = min(w), max(w)
    spanne = hi - lo
    if spanne <= 0:
        raise Abbruch("achse ohne spanne, alle werte gleich")
    s = nett_schritt(spanne / 3)
    unten = math.floor((lo - polster * spanne) / s) * s
    oben = math.ceil((hi + polster * spanne) / s) * s
    # vier gitterlinien teilen die achse in drei teile. ist die zahl der
    # schritte kein vielfaches von drei, stehen dort krumme werte wie 333
    # und 367 (probelauf 28.10.2026). dann oben auf das naechste vielfache.
    n = round((oben - unten) / s)
    n3 = -(-n // 3) * 3
    return unten, round(unten + n3 * s, 10)


def achse_kumuliert(werte):
    w = [v for v in werte if v is not None]
    spanne = max(w) - min(w)
    if spanne <= 0:
        raise Abbruch("achse ohne spanne")
    # drei glatte schritte von 0 bis oben, der kleinste, der den hoechsten
    # wert traegt. sonst stuenden dort 133k und 267k (316,522 covenants am
    # 25.10.2026 ergaben 0 bis 400k), aufgerundet auf 600k haenge die linie
    # in der unteren haelfte. 292,292 aus Edition 1 bleibt 0 bis 300k.
    oben = max(w)
    k = math.floor(math.log10(oben / 3))
    schritte = sorted(n * 10 ** e for e in (k, k + 1) for n in (1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0))
    s = next(x for x in schritte if 3 * x >= oben)
    return 0.0, round(3 * s, 10)


# -------------------------------------------------------------- datenschicht
#
# Eine Funktion je Zahl. Jede liefert ein dict mit "stichtag" und den
# Rohwerten, nichts Formatiertes und keinen Text. Alles, was Netz braucht,
# geht ueber tagesgrafik, damit die Mitternachtsregel und die
# Plausibilitaetsfenster nur an einer Stelle stehen.

EX_MELDESCHWELLE = 100000             # KAS, ab hier nennen wir einen Abfluss
WOCHEN_PUNKTE = 12                    # punkte in der boersen-wochenreihe
HASH_FENSTER = 7                      # tage im hashrate-mittel
HASH_REIHE_TAGE = 59                  # tage im hashrate-diagramm


def _tg():
    import tagesgrafik
    return tagesgrafik


def _json(pfad):
    return json.loads(Path(pfad).read_text(encoding="utf-8"))


# zahl 1 ab 12.12.2026 (Ben): die groesste wallet wird gemessen, nicht mehr
# fest verdrahtet. rang 1 der eigenen rangliste (dieselben endpunkte und
# pruefungen wie scripts/richlist_log.py), kontostand und umlauf im selben
# lauf, also mit gemeinsamem stichtag. keine adresse im skript, in der probe,
# im log oder in einer meldung. traegt rang 1 bei der quelle ein etikett aus
# diesen kategorien (data/label-kategorien.json) oder ein unbekanntes, haelt
# der lauf an und Ben entscheidet.
# Zahl 1 ab Januar 2027 (Ben, 02.01.2027): die groesste adresse ohne boersen-,
# pool-, miner-, brueckengetikett oder verwahrer-etikett. Solche raenge werden
# uebersprungen. Ein unbekanntes etikett oder "offen" davor haelt an, denn
# dann ist nicht klar, ob der rang zaehlt.
ZAHL1_UEBERSPRINGEN = ("boerse", "pool", "miner", "bruecke", "verwahrer")
ZAHL1_HALT = ("offen",)
ZAHL1_TIEFE = 50                      # so tief wird in der rangliste gesucht
ZAHL1_REGEL_AB = "2027-01-01"         # erste ausgabe mit dieser regel
ZAHL1_EINHEIT = 0.01                  # rang 1 laut liste gegen seinen kontostand, ein prozent
ZAHL1_LISTE_TAGE = 2                  # so alt darf die rangliste hoechstens sein
# der bruch vom 12.12.2026, gezaehlt aus der kaspa rest api: 7 abgaenge in
# 0.84 sekunden leerten den ganzen bestand, 1,585,601,886.59 KAS, gerundet
# 1,585,601,887, kontostand danach 0. die karte nennt ihn, solange die
# vorausgabe noch die alte wallet zeigte.
# BERICHTIGT 23.12.2026 (Ben). Bis dahin stand hier 8 abgaenge und "netto"
# 1,585,601,888. Die achte tx war 1 KAS, das 4 sekunden nach dem leeren kam und
# um 10:22 utc weiterging; brutto waren es 1,585,601,887.59 KAS, netto
# 1,585,601,886.59 (ablage/2026-12-30-d1-entity-x-daten.md, abschnitt 1).
BRUCH = {"tag": "2026-12-12", "etikett": "entity x", "kas": 1585601887, "tx": 7,
         "spanne": "within one second"}


def _rangliste_live():
    import richlist_log as rl
    ts, liste = rl.pruefe_rangliste(rl.als_json(rl.hole_roh(rl.PFAD_TOP), rl.PFAD_TOP))
    names = rl.pruefe_names(rl.als_json(rl.hole_roh(rl.PFAD_NAMES), rl.PFAD_NAMES))
    return ts, liste, names


def _vorausgabe_stichtag(heute, log_pfad=None):
    """Stichtag von zahl 1 in der letzten ausgabe vor diesem monat, oder None."""
    pfad = Path(log_pfad) if log_pfad else LOG
    try:
        ed = _json(pfad).get("editionen", [])
    except FileNotFoundError:
        return None
    monat = heute.isoformat()[:7]
    vor = [e for e in ed if e.get("monat", "") < monat]
    if not vor:
        return None
    return max(vor, key=lambda e: e["n"]).get("stichtage", {}).get("entityx")


def z_entityx(heute, rangliste=None, jetzt=None, log_pfad=None):
    """Zahl 1, die groesste wallet. Schluessel "entityx" bleibt wegen log und
    frischepruefung. Rang 1 aus der rangliste, kontostand live ueber
    /addresses/{adr}/balance, umlauf live ueber /info/coinsupply, beides im
    selben lauf. Abbruch, wenn die rangliste nicht lesbar ist, rang 1 ein
    boersen-, pool-, miner- oder brueckenetikett traegt, die einheit nicht
    passt oder der kontostand leer ist."""
    import richlist_log as rl
    import kohorte
    tg = _tg()
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    try:
        ts, liste, names = (rangliste or _rangliste_live)()
        stand = rl.pruefe_zeit(ts, jetzt)
    except rl.Abbruch as exc:
        raise Abbruch("zahl 1, rangliste nicht lesbar, %s" % exc)
    if (jetzt - stand).days >= ZAHL1_LISTE_TAGE:
        raise Abbruch("zahl 1, rangliste vom %s ist aelter als %d tage"
                      % (stand.date().isoformat(), ZAHL1_LISTE_TAGE))
    tabelle = kohorte.lade_tabelle()
    wahl = None
    for i, e in enumerate(liste[:ZAHL1_TIEFE]):
        label = names.get(e["address"])
        etikett = None
        if label is not None:
            kat, bekannt = kohorte.kategorie(rl.maske(label), tabelle)
            if not bekannt or kat in ZAHL1_HALT:
                raise Abbruch("zahl 1, rang %d traegt bei der quelle das etikett %s (kategorie %s), "
                              "Ben entscheidet" % (i + 1, kohorte.zeige_label(label), kat or "unbekannt"))
            if kat in ZAHL1_UEBERSPRINGEN:
                continue
            if kat == "entity_x":
                etikett = "entity x"
        wahl = (i, e, etikett)
        break
    if wahl is None:
        raise Abbruch("zahl 1, unter den ersten %d adressen keine ohne boersen-, pool-, brueckengetikett "
                      "oder verwahrer-etikett" % ZAHL1_TIEFE)
    i, erster, etikett = wahl
    rang = i + 1
    adr = erster["address"]
    bal = tg.m_balance(adr)
    # ein leerer kontostand ist keine zahl fuer die karte (Ben, 12.12.2026)
    if not bal > 0:
        raise Abbruch("zahl 1, kontostand von rang %d ist %s KAS laut kaspa rest api" % (rang, fmt(bal)))
    abw = erster["amount"] / bal - 1
    if abs(abw) > ZAHL1_EINHEIT:
        raise Abbruch("zahl 1, rang %d laut rangliste %s KAS, kontostand %s KAS, abweichung %+.2f%%"
                      % (rang, fmt(erster["amount"]), fmt(bal), 100 * abw))
    if len(liste) > i + 1 and bal < liste[i + 1]["amount"]:
        raise Abbruch("zahl 1, rang %d haelt live weniger als rang %d laut rangliste" % (rang, rang + 1))
    circ = tg.m_supply()[0]
    vor = _vorausgabe_stichtag(heute, log_pfad)
    bruch = dict(BRUCH) if (vor and vor < BRUCH["tag"] <= heute.isoformat()
                            and etikett != BRUCH["etikett"]) else None
    # die erste ausgabe mit der neuen regel nennt den bruch zur vorausgabe
    if not bruch and vor and vor < ZAHL1_REGEL_AB <= heute.isoformat() and rang != 1:
        bruch = {"art": "regel", "tag": vor}
    return {"stichtag": heute.isoformat(), "balance": bal, "umlauf": circ,
            "umlauf_stichtag": heute.isoformat(), "rangliste_stand": stand.date().isoformat(),
            "rang": rang, "etikett": etikett, "bruch": bruch,
            "regel": ("ohne boerse, pool, bruecke, verwahrer"
                      if heute.isoformat() >= ZAHL1_REGEL_AB or rang != 1 else None)}


def umlauf_je_tag(tage, jetzt=None, umlauf_jetzt=None, emission=None):
    """Umlauf am Ende jedes Tages, zurueckgerechnet vom heutigen Umlauf aus
    api.kaspa.org/info/coinsupply, wie in tagesgrafik und weekly_numbers,
    minus der Emission seitdem aus dem Emissionsplan (computed).

    Eine Kaspalytics-Reihe "supply/circulating" gibt es nicht, der erste
    Probelauf mit echten Daten am 28.10.2026 bekam HTTP 404. Der Fehler
    durch Netzzeit und Rundung liegt unter 1 zu 100.000, weit unter der
    ersten Nachkommastelle des Anteils."""
    if not tage:
        return {}
    if umlauf_jetzt is None:
        tg = _tg()
        jetzt = dt.datetime.now(dt.timezone.utc)
        umlauf_jetzt = tg.m_supply()[0]
        emission = tg.emission_am_tag
    heute = jetzt.date()
    teil = (jetzt - dt.datetime.combine(heute, dt.time(), dt.timezone.utc)).total_seconds() / 86400.0
    # was nach dem ende von tag d dazukam: die vollen tage danach plus der angebrochene heute
    nach = {}
    summe = emission(heute.isoformat()) * teil
    d = heute - dt.timedelta(days=1)
    erster = dt.date.fromisoformat(tage[0])
    while d >= erster:
        nach[d.isoformat()] = summe
        summe += emission(d.isoformat())
        d -= dt.timedelta(days=1)
    return {t: umlauf_jetzt - nach[t] for t in tage if t in nach}


def z_boersen(heute):
    """KAS in Boersen-Wallets, Anteil am Umlauf. Wochenreihe aus derselben
    Quelle, ein Punkt je Montag, Stichtag der letzte volle Tag davor.
    Die Art "moment" ordnet ab dem 30.11.2026 einen Stempel kurz vor
    Mitternacht dem Folgetag zu (kaspalytics.stichtag, Ben 12.12.2026)."""
    tg = _tg()
    bestand = tg.m_kl_reihe("supply/exchange-holdings", "Balance", "moment")
    heute_iso = heute.isoformat()
    umlauf = umlauf_je_tag(sorted(d for d in bestand if d < heute_iso))
    tage = sorted(d for d in set(bestand) & set(umlauf) if d < heute_iso)
    if not tage:
        raise Abbruch("boersen, kein gemeinsamer stichtag mit dem umlauf")
    reihe = []
    for d in tage:
        tg_d = dt.date.fromisoformat(d)
        if tg_d.weekday() == 6:                     # sonntag, der stand vor montag
            reihe.append([d, bestand[d], 100.0 * bestand[d] / umlauf[d]])
    reihe = reihe[-WOCHEN_PUNKTE:]
    if len(reihe) < 4:
        raise Abbruch("boersen, nur %d wochenpunkte" % len(reihe))
    d = reihe[-1][0]
    return {"stichtag": d, "kas": reihe[-1][1], "pct": reihe[-1][2], "reihe": reihe}


# Die Woerter "half" und "a quarter" auf Seite 3 stehen nur, solange die
# Anteile dazu passen. Dieselben Fenster wie in tagesgrafik.vorlage_11.
HALB = (45.0, 55.0)
# Seite 3 sagt "logged by us every week since <monat>". Gemeint sind unsere
# Wochenstaende seit Edition 1 (erster Sonntag 26.07.2026). Kaspalytics
# liefert die Reihe ab 2023, ohne diese Grenze stuende dort "since august"
# mit einer Spanne von 14.1% bis 51.3% (Probelauf 28.10.2026).
UNBEWEGT_SEIT = "2026-07-26"
VIERTEL = (20.0, 30.0)


def woerter_pruefen(p1, p2):
    """Seite 3 sagt "half" und "a quarter". Passen die Anteile nicht mehr
    dazu, bricht der Lauf ab, statt ein falsches Wort zu drucken. Den Text
    aendert Ben, nicht der Generator."""
    if not HALB[0] <= p1 <= HALB[1]:
        raise Abbruch('unbewegt, %.1f%% traegt das wort "half" auf seite 3 nicht mehr' % p1)
    if not VIERTEL[0] <= p2 <= VIERTEL[1]:
        raise Abbruch('unbewegt, %.1f%% traegt das wort "a quarter" auf seite 3 nicht mehr' % p2)
    return True


def z_unbewegt(heute):
    """Anteil des Umlaufs, der seit 1 bzw. 2 Jahren nicht bewegt wurde.
    Beide Werte vom selben Stichtag, sonst keine Zahl, wie in Form 11.
    Dazu die Spanne der Wochenstaende, also der Sonntage, seit Beginn."""
    tg = _tg()
    eins = tg.m_kl_reihe("supply/inactive?minAge=1year", "CSPERCENT", "bestand")
    zwei = tg.m_kl_reihe("supply/inactive?minAge=2years", "CSPERCENT", "bestand")
    heute_iso = heute.isoformat()
    tage = sorted(d for d in set(eins) & set(zwei) if d < heute_iso)
    if not tage:
        raise Abbruch("unbewegt, kein gemeinsamer stichtag fuer 1 und 2 jahre")
    d = tage[-1]
    p1, p2 = eins[d], zwei[d]
    if not 0 < p2 <= p1 < 100:
        raise Abbruch("unbewegt, anteile unplausibel, 1 jahr %s, 2 jahre %s" % (p1, p2))
    woerter_pruefen(p1, p2)
    sonntage = [[x, eins[x]] for x in tage
                if dt.date.fromisoformat(x).weekday() == 6 and x >= UNBEWEGT_SEIT]
    if len(sonntage) < 4:
        raise Abbruch("unbewegt, nur %d wochenstaende" % len(sonntage))
    return {"stichtag": d, "p1": p1, "p2": p2, "wochen_von": sonntage[0][0],
            "wochen_min": min(x[1] for x in sonntage),
            "wochen_max": max(x[1] for x in sonntage)}


def z_halter(heute):
    """Adressen ab 100 KAS, die beiden kleineren Schwellen fuer den Trichter
    und die Veraenderung ueber 7, 30 und 90 Tage."""
    tage = {e["datum"]: e for e in _json(REPO / "data" / "address-thresholds-log.json")["tage"]}
    if not tage:
        raise Abbruch("halter, leeres schwellenlog")
    d = max(tage)
    e = tage[d]
    aus = {"stichtag": d, "k100": e["holders_100kas"], "k1": e["holders_1kas"],
           "k001": e["holders_001kas"], "alle": e["holders_all"]}
    bezug = dt.date.fromisoformat(d)
    for n in (7, 30, 90):
        frueher = tage.get((bezug - dt.timedelta(days=n)).isoformat())
        if not frueher:
            raise Abbruch("halter, kein wert %d tage vor %s" % (n, d))
        aus["d%d" % n] = e["holders_100kas"] - frueher["holders_100kas"]
    return aus


def z_senkung(heute):
    """Naechste Reward-Senkung und die Treppe der naechsten 24 Stufen. Reine
    Rechnung aus dem Emissionsplan, kein Netz."""
    nod = _tg().reward_plan()
    jetzt = dt.datetime.combine(heute, dt.time(12), dt.timezone.utc).timestamp()
    cur, nxt, nxt_ts = nod.reward_state(jetzt)
    stufen = []
    for k in range(24):
        ts = nxt_ts + k * nod.STEP
        stufen.append([dt.datetime.fromtimestamp(ts, dt.timezone.utc).isoformat(
            timespec="seconds").replace("+00:00", "Z"), nod.reward_state(ts + 1)[0]])
    return {"stichtag": heute.isoformat(), "jetzt": cur, "naechste": nxt,
            "zeit_utc": dt.datetime.fromtimestamp(nxt_ts, dt.timezone.utc).isoformat(
                timespec="seconds").replace("+00:00", "Z"), "stufen": stufen}


def z_gebuehren(heute):
    """Neue Coins gegen Gebuehren, aus dem Tageslog. Dort steht die Reihe
    jeden Tag, seit PR #78. Gemessen wird sie hier nicht neu: das Tageslog
    ist die Quelle, die auch die Grafik des Tages belegt."""
    log = _json(REPO / "data" / "tagesgrafik-log.json")
    mit = sorted((e for e in log.get("laeufe", [])
                  if isinstance((e.get("messwerte") or {}).get("gebuehren"), dict)
                  and not e["messwerte"]["gebuehren"].get("ausfall")),
                 key=lambda e: e["datum"])
    if not mit:
        raise Abbruch("gebuehren, keine heile reihe im tageslog")
    e = mit[-1]
    g = dict(e["messwerte"]["gebuehren"])
    g["stichtag"] = e["datum"]
    return g


def z_hashrate(heute):
    """Hashrate, Tagesmittel je Tag aus api.kaspa.org. Das Mittel der
    letzten HASH_FENSTER Tage ist die Zahl, einzelne Tage springen um ein
    Zehntel."""
    tage = _tg().m_hashrate_tage()
    heute_iso = heute.isoformat()
    hab = sorted(d for d in tage if d < heute_iso)
    if len(hab) < HASH_FENSTER:
        raise Abbruch("hashrate, nur %d tage mit wert" % len(hab))
    letzt = hab[-1]
    von = dt.date.fromisoformat(letzt) - dt.timedelta(days=HASH_REIHE_TAGE - 1)
    reihe = []
    for k in range(HASH_REIHE_TAGE):
        d = (von + dt.timedelta(days=k)).isoformat()
        reihe.append([d, round(tage[d] / 1000.0, 6) if d in tage else None])
    fenster = [p for p in reihe if p[1] is not None][-HASH_FENSTER:]
    frueh = [p for p in reihe if p[1] is not None][:HASH_FENSTER]
    hoch = max(fenster, key=lambda p: p[1])
    return {"stichtag": letzt, "mittel": statistics.mean(p[1] for p in fenster),
            "von": fenster[0][0], "bis": fenster[-1][0],
            "hoch": hoch[1], "hoch_tag": hoch[0],
            "frueh_mittel": statistics.mean(p[1] for p in frueh),
            "frueh_von": frueh[0][0], "reihe": reihe}


def z_covenants(heute):
    """Covenant-Ausgaenge, erzeugt seit Toccata und noch unverbraucht, aus
    unserem Tageslog."""
    c = _json(REPO / "data" / "covenants-log.json")
    seit = c["toccata_aktiv_seit"]
    tage = [t for t in c["tage"] if t["datum"] >= seit and t.get("outputs_created") is not None]
    if not tage:
        raise Abbruch("covenants, keine tage ab %s im log" % seit)
    reihe, summe = [], 0
    for t in tage:
        summe += t["outputs_created"]
        reihe.append([t["datum"], summe])
    letzt = tage[-1]
    return {"stichtag": letzt["datum"], "seit": seit, "erzeugt": summe,
            "unverbraucht": letzt["utxo_count"], "reihe": reihe}


ZAHLEN = (("entityx", z_entityx), ("boersen", z_boersen), ("unbewegt", z_unbewegt),
          ("halter", z_halter), ("senkung", z_senkung), ("gebuehren", z_gebuehren),
          ("hashrate", z_hashrate), ("covenants", z_covenants))


def probe(heute):
    """Alle acht Zahlen holen. Faellt eine aus, bricht der Lauf ab und nennt
    sie beim Namen."""
    aus = {"gebaut_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "stand": heute.isoformat(), "zahlen": {}}
    for name, f in ZAHLEN:
        try:
            aus["zahlen"][name] = f(heute)
        except Abbruch:
            raise
        except Exception as exc:                   # noqa: BLE001
            raise Abbruch("%s, %s: %s" % (name, type(exc).__name__, exc))
    return aus


def stufe_vorbei(p, heute):
    """Nennt die Probe als naechste Reward-Stufe einen Tag, der heute schon
    erreicht ist? Dann sagen Sheet und /whales "next" zu einem vergangenen
    Schritt, wie am 13.11.2026 mit "4 nov" (Ben). Gibt den Tag zurueck oder
    None."""
    t = dt.datetime.fromisoformat(p["zahlen"]["senkung"]["zeit_utc"].replace("Z", "+00:00")).date()
    return t if t <= heute else None


def frische_pruefen(p, heute, frist=FRIST_TAGE):
    """Jeder Stichtag hoechstens frist Tage alt, sonst Abbruch mit Namen."""
    alt = []
    for name, _ in ZAHLEN:
        z = p["zahlen"].get(name)
        if not z:
            alt.append("%s fehlt ganz" % name)
            continue
        a = alter(z["stichtag"], heute)
        if a > frist:
            alt.append("%s, stichtag %s ist %d tage alt" % (name, z["stichtag"], a))
    extra = p["zahlen"].get("entityx", {}).get("umlauf_stichtag")
    if extra and alter(extra, heute) > frist:
        alt.append("entityx umlauf, stichtag %s ist %d tage alt"
                   % (extra, alter(extra, heute)))
    if alt:
        raise Abbruch("zu alt oder fehlend, frist %d tage: %s" % (frist, "; ".join(alt)))
    return True


# ----------------------------------------------------------------- diagramme
#
# Geometrie und Farben wie in Fassung 2. Was dort als Zahl im Quelltext
# stand, kommt hier aus der Probe: die Achsen aus achse(), die Quadratzahl
# aus dem Verhaeltnis, das Mittel aus der Reihe.

W = 952                               # Innenbreite der Seite


def svg(h, body):
    return ('<svg viewBox="0 0 %d %d" preserveAspectRatio="xMidYMid meet" '
            'xmlns="http://www.w3.org/2000/svg">%s</svg>' % (W, h, body))


def txt(x, y, s, size=30, fill=INK2, anchor="start", weight=500, fam="Plex"):
    return ('<text x="%s" y="%s" font-family="%s" font-size="%s" font-weight="%s" '
            'fill="%s" text-anchor="%s">%s</text>' % (x, y, fam, size, weight, fill, anchor, s))


def grund(x, y, s, size, anchor="start", rand=8):
    """Eine Flaeche in der Grundfarbe unter einer Beschriftung, grob so breit
    wie der Text (Plex, etwa 0.6 em je Zeichen)."""
    w = 0.6 * size * len(s) + 2 * rand
    x0 = x - rand if anchor == "start" else (x - w + rand if anchor == "end" else x - w / 2)
    return ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="6" fill="%s"/>'
            % (x0, y - size * 0.95, w, size * 1.3, BG))


def g_coins(eins_von):
    """Ein Kreis je Anteil, der erste leuchtet. eins_von kommt aus 100/pct."""
    n, cols, r, gap, zeile = eins_von, 9, 38, 22, 30
    if n > 18:
        # ab januar 2027 kann zahl 1 "one in 45" heissen (Ben, 02.01.2027). bis 18
        # bleibt das bild wie in den ausgaben 1 bis 3, darueber drei reihen mit
        # kleineren muenzen, damit nichts unter die bildzeile laeuft
        cols = -(-n // 3)
        gap, zeile = 12, 14
        r = min(38, (W - (cols - 1) * gap) / (2 * cols))
    out = []
    x0 = (W - (cols * 2 * r + (cols - 1) * gap)) / 2 + r
    for i in range(n):
        cx = x0 + (i % cols) * (2 * r + gap)
        cy = 50 + (i // cols) * (2 * r + zeile)
        if i == 0:
            out.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (cx, cy, r, ACC))
            out.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" '
                       'stroke-width="3" opacity=".45"/>' % (cx, cy, r - 12 if r == 38 else r * 0.68, BG))
        else:
            out.append('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" '
                       'stroke-width="3"/>' % (cx, cy, r - 1.5, SURF, LINE))
    out.append(txt(x0 - r, 290, "one coin lit = the share of all KAS in this one wallet", 30, INK3))
    return svg(310, "".join(out))


def line_chart(pts, h, ymin, ymax, labfmt, start_lab, end_lab, xlabels,
               start_below=False, mean=None):
    """pts: Liste (i, wert oder None), x gleichmaessig verteilt."""
    pl, pr, pt, pb = 8, 150, 40, 56
    n = len(pts)
    def X(i):
        return pl + (W - pl - pr) * i / (n - 1)
    def Y(v):
        return pt + (h - pt - pb) * (1 - (v - ymin) / (ymax - ymin))
    out = []
    for gv in [ymin + (ymax - ymin) * k / 3 for k in range(4)]:
        out.append('<line x1="%s" x2="%s" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="2"/>'
                   % (pl, W - pr + 20, Y(gv), Y(gv), LINE))
        if mean and abs(Y(gv) - Y(mean[0])) < 30:
            continue                  # die beschriftung "mean" steht dort
        out.append(txt(W - pr + 32, Y(gv) + 10, labfmt(gv), 26, INK3, weight=400, fam="PlexMono"))
    segs, cur = [], []
    for i, v in pts:
        if v is None:
            if cur:
                segs.append(cur)
                cur = []
        else:
            cur.append((X(i), Y(v)))
    if cur:
        segs.append(cur)
    if not segs:
        raise Abbruch("diagramm ohne einen einzigen wert")
    allp = [p for sg in segs for p in sg]
    d_all = "M" + " L".join("%.1f %.1f" % (x, y) for x, y in allp)
    out.append('<path d="%s L%.1f %s L%.1f %s Z" fill="%s" opacity=".10"/>'
               % (d_all, allp[-1][0], h - pb, allp[0][0], h - pb, ACC))
    for a, b in zip(segs, segs[1:]):
        (x1, y1), (x2, y2) = a[-1], b[0]
        out.append('<path d="M%.1f %.1f L%.1f %.1f" fill="none" stroke="%s" stroke-width="3" '
                   'stroke-dasharray="4 8" stroke-linecap="round" opacity=".7"/>'
                   % (x1, y1, x2, y2, ACC))
        out.append(txt((x1 + x2) / 2, min(y1, y2) - 18, "no reading", 22, INK3,
                       "middle", 400, "PlexMono"))
    for sgm in segs:
        if len(sgm) > 1:
            d = "M" + " L".join("%.1f %.1f" % (x, y) for x, y in sgm)
            out.append('<path d="%s" fill="none" stroke="%s" stroke-width="4" '
                       'stroke-linejoin="round" stroke-linecap="round"/>' % (d, ACC))
    if mean:
        mv, mi = mean
        out.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="3" '
                   'stroke-dasharray="2 7" stroke-linecap="round"/>'
                   % (X(mi), W - pr + 24, Y(mv), Y(mv), INK))
        out.append(txt(W - pr + 32, Y(mv) + 10, "mean %.0f" % mv, 26, INK, "start", 600, "PlexMono"))
    fx, fy = segs[0][0]
    lx, ly = segs[-1][-1]
    out.append('<circle cx="%.1f" cy="%.1f" r="8" fill="%s" stroke="%s" stroke-width="3"/>'
               % (fx, fy, BG, INK2))
    out.append('<circle cx="%.1f" cy="%.1f" r="11" fill="%s" stroke="%s" stroke-width="4"/>'
               % (lx, ly, ACC, BG))
    # anfangs- und endmarke stehen an der linie. mit echten daten laeuft die
    # teal-linie sonst unter der schrift durch, 1.4:1 statt 7:1 (probelauf
    # 28.10.2026). eine flaeche in der grundfarbe darunter haelt den kontrast.
    # die marke weicht der linie aus: ueber (oder unter) jedem punkt, der
    # unter ihrer breite liegt, damit weder die schrift auf der linie steht
    # noch die flaeche einen wert verdeckt
    def frei(x0, x1, y, oben, size):
        unter = [py for px, py in allp if x0 - 8 <= px <= x1 + 8]
        if oben:
            return max(pt + size, min([y] + [py - 18 for py in unter]))
        return min(h - pb - 6, max([y] + [py + size + 12 for py in unter]))
    sw, ew = 0.6 * 28 * len(start_lab), 0.6 * 30 * len(end_lab)
    sy = frei(fx + 4, fx + 4 + sw, fy + (44 if start_below else -22), not start_below, 28)
    ey = frei(lx - 6 - ew, lx - 6, ly - 24, True, 30)
    out.append(grund(fx + 4, sy, start_lab, 28))
    out.append(txt(fx + 4, sy, start_lab, 28, INK2))
    out.append(grund(lx - 6, ey, end_lab, 30, "end"))
    out.append(txt(lx - 6, ey, end_lab, 30, INK, "end", 600))
    for i, s in xlabels:
        out.append(txt(X(i), h - 12, s, 26, INK3,
                       "middle" if 0 < i < n - 1 else ("start" if i == 0 else "end"),
                       400, "PlexMono"))
    return svg(h, "".join(out))


def xmarken(tage, n=3):
    """Erste, mittlere und letzte Marke einer Tagesreihe."""
    k = len(tage) - 1
    stellen = sorted({0, round(k / 2), k}) if n == 3 else sorted({0, k})
    return [(i, tag_kurz(tage[i])) for i in stellen]


def g_boersen(z):
    pct = [p[2] for p in z["reihe"]]
    lo, hi = achse(pct)
    tage = [p[0] for p in z["reihe"]]
    return line_chart(list(enumerate(pct)), 360, lo, hi, lambda v: "%.1f%%" % v,
                      "%.1f%% · %s" % (pct[0], tag_kurz(tage[0])), "%.1f%%" % pct[-1],
                      xmarken(tage))


def g_unbewegt(z):
    a, b = z["p2"], z["p1"] - z["p2"]
    c = 100 - z["p1"]
    x, out, H = 0, [], 96
    segs = [(a, ACC, "%.1f%%" % a, "2+ years"),
            (b, ACCD, "%.1f%%" % b, "1 to 2 yrs"),
            (c, SURF, "%.1f%%" % c, "moved this year")]
    for i, (p, col, lab, cap) in enumerate(segs):
        w = W * p / 100 - (4 if i < 2 else 0)
        out.append('<rect x="%.1f" y="40" width="%.1f" height="%s" rx="6" fill="%s" '
                   'stroke="%s" stroke-width="2"/>'
                   % (x, w, H, col, LINE if col == SURF else col))
        out.append(txt(x + 4, 200, lab, 44, INK if i < 2 else INK2, weight=600, fam="Archivo"))
        out.append(txt(x + 4, 244, cap, 28, INK3))
        x += W * p / 100
    hx = W * z["p1"] / 100
    out.append('<line x1="%.1f" x2="%.1f" y1="22" y2="152" stroke="%s" stroke-width="3" '
               'stroke-dasharray="6 6"/>' % (hx, hx, INK))
    out.append(txt(hx, 18, "half", 26, INK, "middle", 600))
    return svg(270, "".join(out))


def g_trichter(z):
    data = [("0.01 KAS or more", z["k001"]), ("1 KAS or more", z["k1"]),
            ("100 KAS or more", z["k100"])]
    out, mx = [], data[0][1]
    for i, (lab, v) in enumerate(data):
        y = 20 + i * 92
        w = (W - 260) * v / mx
        letzt = i == len(data) - 1
        out.append('<rect x="0" y="%s" width="%.1f" height="64" rx="6" fill="%s"/>'
                   % (y, w, ACC if letzt else ACCF))
        # INK auf ACCF 11:1, auf ACCD waeren es nur 5.8:1 (Grafik-Regel 7:1)
        out.append(txt(20, y + 43, lab, 30, BG if letzt else INK, weight=600))
        out.append(txt(w + 20, y + 44, fmt(v), 34, INK if letzt else INK2, weight=600, fam="PlexMono"))
    return svg(300, "".join(out))


def g_stufen(z):
    vals = [z["jetzt"]] + [s[1] for s in z["stufen"]]
    n, H, pb = len(vals), 330, 50
    # ein Prozent Luft, dann auf das naechste Zehntel: 2.060172 -> 2.1, wie
    # in Fassung 2, und ein Reward von glatt 2.0 klebt nicht am Rand
    obergrenze = math.ceil(max(vals) * 1.01 * 10) / 10
    bw = W / n
    hoch = H - pb - 50
    def hy(v):
        return H - pb - hoch * v / obergrenze
    out = []
    for i, v in enumerate(vals):
        col = INK2 if i == 0 else (ACC if i == 1 else ACCF)
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="%s"/>'
                   % (i * bw + 3, hy(v), bw - 6, hoch * v / obergrenze, col))
    # Ben, 28.10.2026: "until <tag der senkung>" statt "now"
    out.append(txt(2, hy(z["jetzt"]) - 14, "%.2f until around %s" % (z["jetzt"], tag_kurz(z["zeit_utc"])),
                   28, INK2, weight=600))
    out.append(txt(2 * bw + 11, hy(z["naechste"]) + 34,
                   "%.2f around %s" % (z["naechste"], tag_kurz(z["zeit_utc"])), 30, INK, weight=600))
    # die stufe in einem jahr und die letzte im fenster, als anker
    for k, anchor in ((11, "middle"), (len(z["stufen"]) - 1, "end")):
        s = z["stufen"][k]
        x = (k + 1) * bw + bw / 2 if anchor == "middle" else W - 2
        out.append(txt(x, hy(s[1]) - 14, "%.2f · %s %s" % (
            s[1], MONATE[int(s[0][5:7]) - 1], s[0][:4]), 26, INK, anchor))   # steht auf ACCF, 11:1
    out.append(txt(2, H - 12, "KAS per block · one bar per monthly step", 26, INK3,
                   weight=400, fam="PlexMono"))
    return svg(H, "".join(out))


def g_raster(verhaeltnis):
    """Ein Quadrat je Vielfachem, das letzte leuchtet: die Gebuehren."""
    cols, sz, gp = 46, 15, 4
    teile = round(verhaeltnis)
    n = teile + 1
    out = []
    w = cols * (sz + gp) - gp
    x0 = (W - w) / 2
    for i in range(n):
        x = x0 + (i % cols) * (sz + gp)
        y = (i // cols) * (sz + gp)
        out.append('<rect x="%.1f" y="%s" width="%s" height="%s" rx="3" fill="%s"/>'
                   % (x, y, sz, sz, ACC if i == n - 1 else ACCF))
    hy = math.ceil(n / cols) * (sz + gp) + 34
    out.append(txt(x0, hy, "%s squares new coins" % fmt(teile), 28, INK2))
    out.append(txt(x0 + w, hy, "1 bright square fees", 28, INK, "end", 600))
    return svg(hy + 10, "".join(out))


def g_hashrate(z):
    werte = [p[1] for p in z["reihe"]]
    lo, hi = achse(werte)
    tage = [p[0] for p in z["reihe"]]
    mi = tage.index(z["von"])
    da = list(enumerate(werte))
    erst = next(p for p in z["reihe"] if p[1] is not None)
    letzt = next(p for p in reversed(z["reihe"]) if p[1] is not None)
    return line_chart(da, 360, lo, hi, lambda v: "%.0f" % v,
                      "%.0f · %s" % (erst[1], tag_kurz(erst[0])),
                      "%.0f on %s" % (letzt[1], tag_kurz(letzt[0])),
                      xmarken(tage), start_below=True, mean=(z["mittel"], mi))


def g_covenants(z):
    werte = [p[1] for p in z["reihe"]]
    lo, hi = achse_kumuliert(werte)
    tage = [p[0] for p in z["reihe"]]
    return line_chart(list(enumerate(werte)), 360, lo, hi, lambda v: "%.0fk" % (v / 1000),
                      tag_kurz(tage[0]), fmt(werte[-1]), xmarken(tage))


# ------------------------------------------------------------------- texte
#
# Jeder Satz steht hier so, wie Ben ihn in Fassung 2 freigegeben hat. Was
# sich monatlich aendert, ist eine Einsetzung. Wo ein Satz nur mit einem
# bestimmten Vorzeichen stimmt ("slipped", "added", "more"), waehlt eine
# kleine Funktion das Wort, statt es stehen zu lassen und falsch zu werden.

def richtung(delta, faellt, steigt, flach, schwelle=0.0):
    if abs(delta) <= schwelle:
        return flach
    return steigt if delta > 0 else faellt


def monatsteil(d):
    """"mid august" aus 2026-08-13."""
    d = dt.date.fromisoformat(str(d)[:10])
    teil = "early" if d.day <= 10 else ("mid" if d.day <= 20 else "late")
    return "%s %s" % (teil, MONATE_LANG[d.month - 1])


def vorzeichen(n):
    return "%s%s" % ("+" if n > 0 else ("−" if n < 0 else ""), fmt(abs(n)))


def fast(n, stufe=100000):
    """"almost 300,000" oder "just over 300,000"."""
    ziel = round(n / stufe) * stufe
    return "%s %s" % ("almost" if n < ziel else "just over", fmt(ziel))


def karte_1(ex, ex_pct, ex_eins_von):
    """Zahl 1. Ausgaben bis november 2026 (fest verdrahtete wallet, mit
    abfluss im log) behalten ihren text, damit /whales und alte proben sich
    nicht still aendern. Ab dezember 2026 rang 1 der rangliste (Ben, 12.12.2026)."""
    kopf = dict(n=1, tag="whales", q="how much does the biggest wallet hold?",
                big="%.1f%%" % ex_pct, unit="of all KAS in circulation",
                date="%s KAS · %s" % (fmt(ex["balance"]), tag_lang(ex["stichtag"])),
                chart=g_coins(ex_eins_von))
    if "rangliste_stand" not in ex:
        return dict(kopf,
                    plain="one wallet holds about one in every %d KAS. explorers call it entity x. "
                          "it has never been named." % ex_eins_von,
                    nerd="its address is public. we check it several times a day. last move of %s KAS "
                         "or more, %s, %s KAS left." % (fmt(EX_MELDESCHWELLE), tag_lang(ex["abfluss_tag"]),
                                                        fmt(ex["abfluss_kas"])),
                    signal="large amounts leaving it, and where they land.",
                    src="counted by kaspa pulse · supply as of %s" % tag_lang(ex["umlauf_stichtag"]))
    if ex.get("regel"):
        # ab januar 2027 (Ben, 02.01.2027), die regel in einem satz, kein name
        plain = ("the biggest wallet without an exchange, pool, bridge or custodian label holds about one "
                 "in every %d KAS, rank %d of the 10,000 largest addresses on %s."
                 % (ex_eins_von, ex.get("rang", 1), tag_lang(ex["stichtag"])))
    else:
        plain = ("the biggest wallet holds about one in every %d KAS. it is rank 1 of the 10,000 "
                 "largest addresses on %s." % (ex_eins_von, tag_lang(ex["stichtag"])))
    if ex.get("etikett") == "entity x":
        plain += " explorers call it entity x."
    b = ex.get("bruch")
    if b and b.get("art") == "regel":
        nerd = ("the last edition counted rank 1 of the list on %s. this edition leaves out addresses with an "
                "exchange, pool, bridge or custodian label, so this number does not continue it."
                % tag_lang(b["tag"]))
    elif b:
        nerd = ("until %s this was the address labelled %s. that day its whole balance of %s KAS went "
                "out of it in %d transactions%s. since then a different address is rank 1, so this "
                "number does not continue the last edition."
                % (tag_lang(b["tag"]), b["etikett"], fmt(b["kas"]), b["tx"],
                   (" " + b["spanne"]) if b.get("spanne") else ""))
    elif ex.get("regel"):
        nerd = ("we read the list of the 10,000 largest addresses, leave out labelled exchanges, pools, "
                "bridges and custodians, and read the balance of the first address after them and the "
                "supply on the same day.")
    else:
        nerd = ("we read the list of the 10,000 largest addresses, the balance of rank 1 and the "
                "supply on the same day. rank 1 can be a different address in the next edition.")
    return dict(kopf, plain=plain, nerd=nerd,
                signal=("large amounts leaving it, or a different address at the top." if ex.get("regel")
                        else "large amounts leaving it, or a new address at rank 1."),
                # so lang wie bisher, laenger laeuft die zeile in die domain (probe 12.12.2026)
                src="counted by kaspa pulse · supply as of %s" % tag_lang(ex["umlauf_stichtag"]))


def karten(p):
    """Die acht Seiten als dicts, Zahlen aus der Probe eingesetzt."""
    z = p["zahlen"]
    heute = dt.date.fromisoformat(p["stand"])

    ex = z["entityx"]
    ex_pct = 100.0 * ex["balance"] / ex["umlauf"]
    ex_eins_von = round(100.0 / ex_pct)

    bo = z["boersen"]
    bo_erst = bo["reihe"][0]
    bo_eins_von = round(100.0 / bo["pct"])

    ub = z["unbewegt"]

    ha = z["halter"]
    ha_schwelle = max(1, round(abs(ha["k100"]) * 0.01))

    se = z["senkung"]
    se_zeit = dt.datetime.fromisoformat(se["zeit_utc"].replace("Z", "+00:00"))
    # die tage zaehlen ab dem stichtag der senkung, nicht ab dem stand: in
    # einer korrektur (Ben, 17.11.2026) ist die senkung neuer als die ausgabe
    se_ab = dt.date.fromisoformat(se.get("stichtag") or heute.isoformat())
    se_tage = (se_zeit.date() - se_ab).days

    ge = z["gebuehren"]
    ge_x = ge["emission"] / ge["fees"]

    hs = z["hashrate"]
    hs_delta = 100.0 * (hs["mittel"] / hs["frueh_mittel"] - 1)
    hs_sprung = max(abs(100.0 * (b[1] / a[1] - 1))
                    for a, b in zip(hs["reihe"], hs["reihe"][1:])
                    if a[1] and b[1])

    co = z["covenants"]

    return [
        karte_1(ex, ex_pct, ex_eins_von),
        dict(n=2, tag="whales", q="how much KAS sits on exchanges?",
             big="%.1f%%" % bo["pct"], unit="of all KAS, about one in %s" % wort(bo_eins_von),
             date="%s KAS · %s" % (fmt(bo["kas"]), tag_lang(bo["stichtag"])),
             chart=g_boersen(bo),
             plain="coins on exchanges can be sold fast. that share has %s from %.1f%% in %s to "
                   "%.1f%% on %s." % (richtung(bo["pct"] - bo_erst[2], "slipped", "risen",
                                               "barely moved", 0.05),
                                      bo_erst[2], MONATE_LANG[int(bo_erst[0][5:7]) - 1], bo["pct"],
                                      tag_kurz(bo["stichtag"])),
             nerd="share of all KAS in wallets labelled as exchanges. one snapshot at midnight "
                  "utc, logged by us every week since %s. a falling share means coins left "
                  "exchange wallets." % MONATE_LANG[int(bo_erst[0][5:7]) - 1],
             signal="rising share, more coins within reach of a sale, often read as selling "
                    "pressure. falling share, coins leave for private wallets.",
             src="source kaspalytics · checked by kaspa pulse"),
        dict(n=3, tag="holders", q="how much KAS has not moved in a year?",
             big="%.1f%%" % ub["p1"], unit="of all KAS, untouched for 1 year or more",
             date="%s · %.1f%% untouched for 2 years" % (tag_lang(ub["stichtag"]), ub["p2"]),
             chart=g_unbewegt(ub),
             plain="half of all KAS has not moved in a year. a quarter has not moved in two.",
             nerd="the age of each coin comes from the daa score of its last move. logged by us "
                  "every week since %s, the share sat between %.1f%% and %.1f%%."
                  % (MONATE_LANG[int(ub["wochen_von"][5:7]) - 1], ub["wochen_min"], ub["wochen_max"]),
             signal="a sudden drop. that is old coins waking up.",
             src="source kaspalytics · checked by kaspa pulse"),
        dict(n=4, tag="holders", q="how many wallets hold a real stake?",
             big=fmt(ha["k100"]), unit="addresses with 100 KAS or more",
             date="%s · %s in 7 days · %s in 30 · %s in 90" % (
                 tag_lang(ha["stichtag"]), vorzeichen(ha["d7"]), vorzeichen(ha["d30"]),
                 vorzeichen(ha["d90"])),
             chart=g_trichter(ha),
             plain="%s wallets hold 100 KAS or more. the last month %s about %s, the last 90 days "
                   "are %s %s." % (
                       fast(ha["k100"]),
                       richtung(ha["d30"], "lost", "added", "held", 0),
                       fmt(round(abs(ha["d30"]), -3)),
                       richtung(abs(ha["d90"]) - ha_schwelle, "slightly", "clearly", "slightly"),
                       richtung(ha["d90"], "negative", "positive", "flat", 0)),
             nerd="one exchange address can hold thousands of users, one person can hold many "
                  "addresses. %.1f million addresses hold something, almost all of it dust below "
                  "0.01 KAS." % (ha["alle"] / 1e6),
             signal="the 30 day direction of the 100+ line.",
             src="source kaspalytics · checked by kaspa pulse"),
        # die naechste stufe nur als schaetzung, ohne uhrzeit (Ben, 12.11. und
        # 17.11.2026), beide formen aus scripts/stufe_schaetzung.py
        dict(n=5, tag="miners", q="when do miners get paid less again?",
             big="around %s" % tag_kurz(se_zeit.date()),
             unit="next block reward cut, estimate",
             date="%.2f to %.2f KAS per block · about %d days from %s" % (
                 se["jetzt"], se["naechste"], se_tage, tag_kurz(se_ab)),
             chart=g_stufen(se),
             plain="every month kaspa pays a little less per block. twelve steps halve the "
                   "reward. the next one is %s." % _stufe().lang(se_zeit),
             nerd="factor 0.5 to the power 1/12 per step, one step every 365.25 / 12 days, 10 "
                  "blocks per second. the cut lands on a DAA score, not on a clock time, so the "
                  "day is an estimate.",
             signal="whether fees grow while the reward shrinks. see number 6.",
             src="computed from the emission schedule"),
        dict(n=6, tag="miners", q="what actually pays the miners?",
             big="%sx" % fmt(ge_x), unit="more KAS from new coins than from fees",
             date="%d days, %s to %s" % (ge["tage"], tag_kurz(ge["von"]), tag_lang(ge["bis"])),
             chart=g_raster(ge_x),
             plain="for every 1 KAS miners earned in fees, they got %s KAS in new coins. "
                   "the network is paid by issuance." % fmt(ge_x),
             nerd="%s KAS new coins against %s KAS fees, the same %d full utc days for both. a "
                  "day without a fee value drops out of both sides." % (
                      mio(ge["emission"]), fmt(ge["fees"]), ge["tage"]),
             signal="the ratio falling because fees rise.",
             src="fees source kaspalytics · issuance by kaspa pulse"),
        dict(n=7, tag="security", q="how much computing power guards kaspa?",
             big="%.0f" % hs["mittel"], unit="PH/s, mean of the last %d days" % HASH_FENSTER,
             date="%s · single day %.0f on %s" % (
                 spanne(hs["von"], hs["bis"]), hs["hoch"], tag_kurz(hs["hoch_tag"])),
             chart=g_hashrate(hs),
             plain="%.0f quadrillion guesses every second protect the chain. about %.0f%% %s than "
                   "in %s." % (hs["mittel"], abs(hs_delta),
                               richtung(hs_delta, "less", "more", "the same as"),
                               monatsteil(hs["frueh_von"])),
             nerd="one reading a day from api.kaspa.org, no smoothing. single days jump by %.0f%%, "
                  "so we show the %d day mean. gaps are days without a reading." % (
                      round(hs_sprung, -1), HASH_FENSTER),
             signal="a drop that lasts for weeks.",
             src="data api.kaspa.org · logged daily by kaspa pulse"),
        dict(n=8, tag="adoption", q="are kaspa smart contracts being used?",
             big=fmt(co["erzeugt"]),
             unit="covenant outputs created since %s" % tag_monat(co["seit"]),
             date="%s · %s still unspent" % (tag_lang(co["stichtag"]), fmt(co["unverbraucht"])),
             chart=g_covenants(co),
             plain="since the toccata upgrade launched on %s, covenants have been created %s "
                   "times. they come in waves." % (tag_monat(co["seit"]), fmt(co["erzeugt"])),
             nerd="covenant outputs created per day, summed. most are spent again soon, tests and "
                  "bots count too.",
             signal="the unspent stock. it grows steady, the traffic comes in waves.",
             src="source kaspalytics · logged daily by kaspa pulse"),
    ]


ZAHLWORT = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven",
            8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve"}


def wort(n):
    """"one in seven" statt "one in 7"."""
    return ZAHLWORT.get(n, fmt(n))


# Bens Regel (16.10.2026): Kaspalytics-Reihen tragen immer "source kaspalytics",
# "counted" steht nur bei eigenen Zaehlungen. Das Deckblatt nennt die Quelle
# deshalb in der Zeile selbst, nicht erst auf der Karte.
KL = " · source kaspalytics"


def uebersicht(p, k):
    """Die acht Zeilen auf dem Deckblatt, in derselben Reihenfolge."""
    z = p["zahlen"]
    return [
        ("biggest wallet, share of supply", "%s · %s"
         % ("rank %d, counted" % z["entityx"].get("rang", 1) if "rangliste_stand" in z["entityx"] else "entity x",
            tag_kurz(z["entityx"]["stichtag"])), k[0]["big"]),
        ("KAS on exchanges", tag_kurz(z["boersen"]["stichtag"]) + KL, k[1]["big"]),
        ("untouched for a year or more", tag_kurz(z["unbewegt"]["stichtag"]) + KL, k[2]["big"]),
        ("addresses with 100 KAS or more", tag_kurz(z["halter"]["stichtag"]) + KL, k[3]["big"]),
        ("next block reward cut", "estimate · set by DAA score", k[4]["big"]),
        ("new coins vs fees, %d days" % z["gebuehren"]["tage"],
         "to %s · fees source kaspalytics" % tag_kurz(z["gebuehren"]["bis"]), k[5]["big"]),
        ("hashrate, %d day mean" % HASH_FENSTER,
         spanne(z["hashrate"]["von"], z["hashrate"]["bis"], lang=False),
         "%s PH/s" % k[6]["big"]),
        ("covenant outputs since %s" % tag_monat(z["covenants"]["seit"]),
         tag_kurz(z["covenants"]["stichtag"]) + KL, k[7]["big"]),
    ]


# -------------------------------------------------------------------- seite

SCHNITTE = (("Archivo", "archivo-latin-600-normal.woff2", 600),
            ("Archivo", "archivo-latin-800-normal.woff2", 800),
            ("Archivo", "archivo-latin-900-normal.woff2", 900),
            ("Plex", "ibm-plex-sans-latin-400-normal.woff2", 400),
            ("Plex", "ibm-plex-sans-latin-500-normal.woff2", 500),
            ("Plex", "ibm-plex-sans-latin-600-normal.woff2", 600),
            ("PlexMono", "ibm-plex-mono-latin-400-normal.woff2", 400),
            ("PlexMono", "ibm-plex-mono-latin-500-normal.woff2", 500))


def schriften(ordner=SCHRIFTEN):
    """Die Schnitte aus dem Repo, als data-url eingebettet. Nichts aus einem
    CDN und nichts aus node_modules, siehe graphics/fonts/README.md."""
    aus = []
    for fam, datei, gewicht in SCHNITTE:
        p = Path(ordner) / datei
        if not p.exists():
            raise Abbruch("schrift fehlt, %s" % p)
        b = base64.b64encode(p.read_bytes()).decode()
        aus.append("@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) "
                   "format('woff2');font-weight:%d;font-style:normal;font-display:block}"
                   % (fam, b, gewicht))
    return "".join(aus)


def marke_css():
    """Die Wortmarke steht in scripts/wortmarke.py. Groesse und Sperrung
    bleiben beim Kopf (.mark setzt sie in em), nur Schnitt und Farben kommen
    von dort. INK und ACC sind hier schon #F2F5F4 und #49EACB, also genau
    die Marke (Ben, 21.10.2026)."""
    import wortmarke
    return wortmarke.css("wm", groesse=None, sperrung=None, kaspa=INK, pulse=ACC)


def css(fonts):
    return """
%s
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:%s}
body{font-family:Plex,sans-serif;color:%s;-webkit-font-smoothing:antialiased}
.pg{width:%dpx;height:%dpx;position:relative;overflow:hidden;background:%s;padding:56px 64px 0;page-break-after:always;display:flex;flex-direction:column}
.pg:before{content:"";position:absolute;inset:0;background:radial-gradient(900px 520px at 88%% -8%%,rgba(73,234,203,.09),transparent 70%%);pointer-events:none}
.top{display:flex;justify-content:space-between;align-items:center;font-family:PlexMono;font-size:26px;letter-spacing:.14em;text-transform:uppercase;color:%s;padding-bottom:22px;border-bottom:2px solid %s}
.mark{display:flex;align-items:center;gap:14px;color:%s;font-family:Archivo;font-weight:800;letter-spacing:.2em}
.mark i{width:16px;height:16px;border-radius:50%%;background:%s;box-shadow:0 0 0 6px rgba(73,234,203,.15)}
.tag{margin-top:32px;font-family:PlexMono;font-size:26px;letter-spacing:.18em;text-transform:uppercase;color:%s}
.q{margin-top:10px;font-family:Archivo;font-weight:800;font-size:46px;line-height:1.08;letter-spacing:-.01em;text-wrap:balance}
.big{margin-top:20px;display:flex;align-items:baseline;gap:26px}
.big b{font-family:Archivo;font-weight:900;font-size:150px;line-height:.86;letter-spacing:-.035em;font-variant-numeric:tabular-nums}
.big span{font-size:34px;color:%s;max-width:360px;line-height:1.2;font-weight:500}
.date{margin-top:16px;font-family:PlexMono;font-size:28px;color:%s}
.chart{margin-top:22px;flex:1 1 0;min-height:0;display:flex;align-items:center}
.chart svg{width:100%%;height:100%%;max-height:420px}
.plain{margin-top:22px;font-size:34px;line-height:1.28;font-weight:500;text-wrap:pretty}
.duo{margin-top:22px;display:grid;grid-template-columns:1.35fr 1fr;gap:22px}
.box{background:%s;border:2px solid %s;border-radius:14px;padding:18px 20px}
.box h4{font-family:PlexMono;font-weight:500;font-size:24px;letter-spacing:.16em;text-transform:uppercase;color:%s;margin-bottom:10px}
.box p{font-size:25px;line-height:1.34;color:%s}
.box.nerd p{font-family:PlexMono;font-size:22.5px;line-height:1.42}
.box.sig{border-color:%s}
.box.sig h4{color:%s}
.box.sig p{color:%s}
.foot{margin:22px -64px 0;padding:20px 64px 28px;border-top:2px solid %s;display:flex;justify-content:space-between;font-family:PlexMono;font-size:24px;color:%s}
.foot b{color:%s;font-weight:500}
/* cover */
.cv h1{margin-top:40px;font-family:Archivo;font-weight:900;font-size:96px;line-height:.92;letter-spacing:-.035em;text-wrap:balance}
.cv h1 em{font-style:normal;color:%s}
.cv .sub{margin-top:22px;font-size:32px;color:%s;font-weight:500}
.list{margin-top:auto;margin-bottom:0;border-top:2px solid %s}
.row{display:grid;grid-template-columns:56px 1fr auto;align-items:baseline;gap:16px;padding:9px 0;border-bottom:2px solid %s}
.row .i{font-family:PlexMono;font-size:24px;color:%s}
.row .t{font-size:28px;font-weight:500;color:%s}
.row .t small{display:block;font-size:22px;color:%s;font-family:PlexMono;margin-top:2px}
.row .v{font-family:Archivo;font-weight:800;font-size:40px;font-variant-numeric:tabular-nums;text-align:right}
/* back */
.bk h2{margin-top:36px;font-family:Archivo;font-weight:900;font-size:80px;line-height:.95;letter-spacing:-.03em}
.rules{margin-top:34px;display:grid;gap:12px}
.rule{display:grid;grid-template-columns:58px 1fr;gap:14px;font-size:30px;line-height:1.28}
.rule i{font-style:normal;font-family:PlexMono;font-size:26px;color:%s;padding-top:6px}
.rule span b{font-weight:600}
.rule span{color:%s}
.subcta{display:block;text-decoration:none;margin-top:auto;background:%s;color:%s;border-radius:22px;padding:34px 36px 30px}
.sub-k{font-family:PlexMono;font-size:24px;letter-spacing:.16em;text-transform:uppercase;opacity:.75}
.sub-h{margin-top:12px;font-family:Archivo;font-weight:800;font-size:46px;line-height:1.08;letter-spacing:-.01em;text-wrap:balance}
.sub-b{margin-top:24px;display:flex;flex-direction:column;gap:10px}
.sub-b span{display:inline-block;align-self:flex-start;background:%s;color:%s;font-family:Archivo;font-weight:800;font-size:34px;padding:16px 26px;border-radius:12px}
.sub-b i{font-style:normal;font-family:PlexMono;font-size:23px;opacity:.8}
.links{margin-top:20px;display:grid;grid-template-columns:1fr 1fr;gap:10px}
.links a{text-decoration:none;color:inherit}
.links>a,.links>div{border:2px solid %s;background:%s;border-radius:14px;padding:14px 18px;display:flex;flex-direction:column;gap:4px}
.links b{font-size:26px;font-weight:600;color:%s}
.links span,.links span a{font-family:PlexMono;font-size:22px;color:%s}
""" % (fonts, BG, INK, SEITE_PX[0], SEITE_PX[1], BG, INK3, LINE, INK, ACC, ACC, INK2, INK2,
       SURF, LINE, INK3, INK2, ACCD, ACC, INK, LINE, INK3, INK2, ACC, INK2, LINE, LINE,
       ACC, INK, INK3, ACC, INK2, ACC, BG, BG, ACC, LINE, SURF, INK, ACC) + marke_css()


def top(rechts):
    import wortmarke
    return ('<div class="top"><div class="mark"><i></i>%s</div><div>%s</div></div>'
            % (wortmarke.html("wm"), rechts))


def seite(c):
    return """<section class="pg">%s
<div class="tag">%s</div>
<div class="q">%s</div>
<div class="big"><b>%s</b><span>%s</span></div>
<div class="date">%s</div>
<div class="chart">%s</div>
<div class="plain">%s</div>
<div class="duo"><div class="box nerd"><h4>how to read it</h4><p>%s</p></div>
<div class="box sig"><h4>signal to watch</h4><p>%s</p></div></div>
<div class="foot"><span>%s</span><b>kaspapulse.com</b></div></section>""" % (
        top("%02d / 08" % c["n"]), c["tag"], c["q"], c["big"], c["unit"], c["date"],
        c["chart"], c["plain"], c["nerd"], c["signal"], c["src"])


def deckblatt(zeilen, marke):
    rws = "".join('<div class="row"><div class="i">%02d</div><div class="t">%s<small>%s</small>'
                  '</div><div class="v">%s</div></div>' % (i + 1, a, b, v)
                  for i, (a, b, v) in enumerate(zeilen))
    return """<section class="pg cv">%s
<h1>the 8 kaspa numbers <em>whales watch</em></h1>
<div class="sub">dated and sourced. updated every month.</div>
<div class="list">%s</div>
<div class="foot"><span>one number per page, with how to read it</span><b>kaspapulse.com</b>
</div></section>""" % (top(marke), rws)


def rueckseite(marke, utm):
    return """<section class="pg bk">%s
<h2>every number<br>has a date.</h2>
<div class="rules">
<div class="rule"><i>01</i><span><b style="color:%s">a date and a source on every number.</b> so you can check each one.</span></div>
<div class="rule"><i>02</i><span><b style="color:%s">sourced, not guessed.</b> what we count ourselves says counted, the rest names its source.</span></div>
<div class="rule"><i>03</i><span><b style="color:%s">plain words first.</b> the detail for the nerds right below.</span></div>
<div class="rule"><i>04</i><span><b style="color:%s">we keep the history.</b> logged by us, checked for breaks, sources named so you can check us.</span></div>
</div>
<a class="subcta" href="https://kaspapulse.com/?utm_source=cheatsheet&amp;utm_medium=pdf&amp;utm_campaign=%s#subscribe">
<div class="sub-k">got this forwarded?</div>
<div class="sub-h">get next month's edition first, plus the numbers that moved, every monday.</div>
<div class="sub-b"><span>subscribe free at kaspapulse.com</span><i>one short email a week · unsubscribe anytime</i></div>
</a>
<div class="links">
<a href="https://kaspapulse.com/?utm_source=cheatsheet&amp;utm_medium=pdf&amp;utm_campaign=%s"><b>the dashboard</b><span>kaspapulse.com</span></a>
<a href="https://discord.gg/h33JBhrPP7"><b>entity x alerts</b><span>discord, free</span></a>
<a href="https://www.youtube.com/channel/UCLheLoijZUZOE79vRtJtJ9Q"><b>explained weekly</b><span>youtube</span></a>
<div><b>one number a day</b><span><a href="https://x.com/gokugalax">x @gokugalax</a> · <a href="https://instagram.com/kaspapulse">ig @kaspapulse</a></span></div>
</div>
<div class="foot"><span>%s · not financial advice</span><b>kaspapulse.com</b></div></section>""" % (
        top("how we count"), INK, INK, INK, INK, utm, utm, marke)


def html(p, edition, fonts=None):
    k = karten(p)
    monat = dt.date.fromisoformat(p["stand"])
    marke = "edition %d · %s %d" % (edition, MONATE_LANG[monat.month - 1], monat.year)
    utm = "edition%d" % edition
    return ("<!doctype html><html><head><meta charset='utf-8'><title>%s</title><style>%s</style>"
            "</head><body>%s%s%s</body></html>" % (
                TITEL, css(fonts if fonts is not None else schriften()),
                deckblatt(uebersicht(p, k), marke), "".join(seite(c) for c in k),
                rueckseite(marke, utm)))


# --------------------------------------------------------------------- bau

def edition_log(pfad=LOG):
    try:
        return _json(pfad)
    except (OSError, ValueError):
        return {"editionen": []}


def naechste_edition(log, monat):
    """Ausgabe-Nummer fuer diesen Monat. Ein zweiter Lauf im selben Monat
    traegt dieselbe Nummer, sonst zaehlt es eine hoch."""
    eds = log.get("editionen", [])
    schon = [e for e in eds if e["monat"] == monat]
    if schon:
        return schon[-1]["n"]
    return max([e["n"] for e in eds], default=0) + 1


def rendern(seiten_html, ziel):
    """Chromium druckt die Seiten. width/height in px ergeben genau die
    MediaBox 810 x 1013.04 pt der veroeffentlichten Ausgabe."""
    from playwright.sync_api import sync_playwright
    launch = {}
    for c in ("/opt/pw-browsers/chromium-1194/chrome-linux/chrome",
              "/opt/pw-browsers/chromium/chrome-linux/chrome"):
        if os.path.exists(c):
            launch["executable_path"] = c
            break
    ziel = Path(ziel)
    ziel.parent.mkdir(parents=True, exist_ok=True)
    tmp = ziel.with_suffix(".html")
    tmp.write_text(seiten_html, encoding="utf-8")
    deck = ziel.with_name(ziel.stem + "-deckblatt.png")
    with sync_playwright() as p:
        b = p.chromium.launch(**launch)
        pg = b.new_page(viewport={"width": SEITE_PX[0], "height": SEITE_PX[1]},
                        device_scale_factor=1)
        pg.goto(tmp.resolve().as_uri())
        pg.wait_for_timeout(600)
        pg.pdf(path=str(ziel), width="%dpx" % SEITE_PX[0], height="%dpx" % SEITE_PX[1],
               print_background=True,
               margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        pg.locator("section.pg").first.screenshot(path=str(deck))
        pngs, kontrast = seiten_png(pg, ig_ordner(ziel))
        b.close()
    rendern.letzte = {"pngs": pngs, "kontrast": kontrast}
    return ziel, deck, tmp


def ig_ordner(pdf):
    return Path(pdf).with_name(Path(pdf).stem + "-instagram")


def seiten_png(pg, ordner):
    """Jede Seite einzeln als PNG 1080x1350 fuer das Instagram-Karussell
    (Ben, 28.10.2026), in der Reihenfolge des PDF. Dazu der Kontrast 7:1 je
    Seite, gemessen im fertigen Bild wie bei allen anderen Grafiken."""
    import hintergrund
    ordner.mkdir(parents=True, exist_ok=True)
    for alt in ordner.glob("seite-*.png"):
        alt.unlink()
    n = pg.locator("section.pg").count()
    pngs, kontrast = [], []
    for i in range(n):
        pg.evaluate("(i) => document.querySelectorAll('section.pg').forEach("
                    "(e, k) => e.style.display = (k === i ? 'flex' : 'none'))", i)
        pfad = ordner / ("seite-%02d.png" % (i + 1))
        pg.screenshot(path=str(pfad))
        pngs.append(pfad)
        kontrast += ["seite %d, %s" % (i + 1, v) for v in hintergrund.kontrast_verstoesse(pg)]
    pg.evaluate("() => document.querySelectorAll('section.pg').forEach(e => e.style.display = '')")
    return pngs, kontrast


def bauen(p, edition, ziel=None):
    ziel = Path(ziel) if ziel else (AUS / ("kaspa-pulse-cheat-sheet-edition-%d.pdf" % edition))
    return rendern(html(p, edition), ziel)


# ---------------------------------------------------------------- teaser

# Teaser statt vollem Karussell (Ben, 01.11.2026). Das volle Karussell und das
# Deckblatt zeigten alle 8 Zahlen, damit war der Inhalt verschenkt, fuer den
# man sich anmelden soll (ad1-whales-v3: 0 Anmeldungen). Gleiche Logik wie
# kaspapulse.com/whales: 2 Zahlen offen, 6 gesperrt. Die gesperrten Werte sind
# ein unscharfer Block ohne Ziffer, im HTML steht keine echte Zahl.
#   seite 1  titel, alle 8 fragen, die werte in TEASER_OFFEN offen, die anderen gesperrt
#   seite 2  zahl 1 (biggest wallet) voll, wie im pdf
#   seite 3  zahl 2 (exchanges) voll, wie im pdf. bis 11.12.2026 war es zahl 5
#   seite 4  "4 more numbers, dated and sourced, in the cheat sheet. free by email, link in bio."
# Dazu das Titelmotiv als Anzeigenbild 1080x1350 und 1080x1920, unten frei,
# dort liegt der Button von Instagram.
# wie /whales: offen 1, 2, 4 und 7, gesperrt 3, 5, 6 und 8 (Ben, 11.12.2026)
TEASER_OFFEN = (1, 2, 4, 7)
TEASER_VOLL = (1, 2)            # die zwei zahlen, die im teaser eine ganze seite bekommen
TEASER_SCHLUSS = ("%d more numbers, dated and sourced, in the cheat sheet." % (8 - len(TEASER_OFFEN)),
                  "free by email, link in bio.")
ANZEIGE_FREI_UNTEN = {1350: 230, 1920: 380}      # px ohne text, dort liegt der instagram-button
ANZEIGE_FREI_OBEN = {1350: 0, 1920: 250}         # story: profilzeile oben

TEASER_CSS = """
.row .zu,.lk .zu{display:inline-flex;gap:5px;align-items:flex-end;filter:blur(5px)}
.row .zu i,.lk .zu i{display:block;width:22px;height:30px;border-radius:5px;background:%s;opacity:.6}
.row .zu i:nth-child(2),.lk .zu i:nth-child(2){height:26px}
.row .zu i:nth-child(3),.lk .zu i:nth-child(3){width:9px;height:9px}
.cv.tz h1{font-size:88px}
.cv.tz .row .t{font-size:27px}
.cv.tz .row{padding:8px 0}
.cv.tz.anz h1{margin-top:30px;font-size:78px}
.cv.tz.anz .sub{margin-top:14px;font-size:30px}
.cv.tz.anz .row{padding:6px 0}
.tz-ende h2{margin-top:44px;font-family:Archivo;font-weight:900;font-size:78px;line-height:.98;letter-spacing:-.03em;text-wrap:balance}
.tz-ende .lks{margin-top:34px;border-top:2px solid %s}
.tz-ende .lk{display:grid;grid-template-columns:56px 1fr auto;align-items:center;gap:16px;padding:12px 0;border-bottom:2px solid %s}
.tz-ende .lk .i{font-family:PlexMono;font-size:24px;color:%s}
.tz-ende .lk .t{font-size:28px;font-weight:500;color:%s}
.tz-ende .cta{margin-top:auto;margin-bottom:40px;background:%s;color:%s;border-radius:22px;padding:30px 36px}
.tz-ende .cta b{display:block;font-family:Archivo;font-weight:800;font-size:46px;line-height:1.08}
""" % (ACC, LINE, LINE, INK3, INK, ACC, BG)


def teaser_datum(p, n):
    """Das Datum zur offenen Zahl in der Zeile des Titels. Die Senkung traegt
    ihren Zeitpunkt, alle anderen ihren Stichtag."""
    name = ZAHLEN[n - 1][0]
    if name == "senkung":
        t = dt.datetime.fromisoformat(p["zahlen"]["senkung"]["zeit_utc"].replace("Z", "+00:00"))
        return _stufe().kurz(t)
    return "as of %s" % tag_lang(p["zahlen"][name]["stichtag"])


def zu_block():
    return '<span class="zu" aria-hidden="true"><i></i><i></i><i></i><i></i></span>'


def teaser_titel(p, k, edition, h=SEITE_PX[1], fuss=True):
    """Das Titelmotiv: alle 8 Fragen, nur die Werte in TEASER_OFFEN offen."""
    marke = edition_marke(p, edition)
    zeilen = []
    for c in k:
        if c["n"] in TEASER_OFFEN:
            klein = "%s · %s" % (teaser_datum(p, c["n"]), c["src"].split(" · ")[0])
            wert = c["big"]
        else:
            klein, wert = "in the cheat sheet", zu_block()
        zeilen.append('<div class="row"><div class="i">%02d</div><div class="t">%s<small>%s</small></div>'
                      '<div class="v">%s</div></div>' % (c["n"], c["q"], klein, wert))
    frei_o, frei_u = ANZEIGE_FREI_OBEN.get(h, 0), (0 if fuss else ANZEIGE_FREI_UNTEN.get(h, 0))
    stil = "height:%dpx;padding-top:%dpx;padding-bottom:%dpx" % (h, 56 + frei_o, frei_u)
    fusszeile = ('<div class="foot"><span>%d of 8 open · %s</span><b>kaspapulse.com</b></div>'
                 % (len(TEASER_OFFEN), marke)
                 if fuss else "")
    return """<section class="pg cv tz%s" style="%s">%s
<h1>the 8 kaspa numbers <em>whales watch</em></h1>
<div class="sub">%s. dated and sourced.</div>
<div class="list">%s</div>%s</section>""" % ("" if fuss else " anz", stil, top(marke), marke, "".join(zeilen),
                                             fusszeile)


def teaser_ende(k, edition, p):
    zu = "".join('<div class="lk"><div class="i">%02d</div><div class="t">%s</div>%s</div>'
                 % (c["n"], c["q"], zu_block()) for c in k if c["n"] not in TEASER_OFFEN)
    return """<section class="pg tz-ende">%s
<h2>%s</h2>
<div class="lks">%s</div>
<div class="cta"><b>%s</b></div></section>""" % (top(edition_marke(p, edition)), TEASER_SCHLUSS[0], zu,
                                                  TEASER_SCHLUSS[1])


def edition_marke(p, edition):
    monat = dt.date.fromisoformat(p["stand"])
    return "edition %d · %s %d" % (edition, MONATE_LANG[monat.month - 1], monat.year)


def teaser_seiten(p, edition):
    """[(name, breite, hoehe, section-html)] in der Reihenfolge des Karussells,
    dann die beiden Anzeigenbilder."""
    k = karten(p)
    nach_n = {c["n"]: c for c in k}
    return [("teaser-1-titel", 1080, 1350, teaser_titel(p, k, edition)),
            ("teaser-2-zahl-%d" % TEASER_VOLL[0], 1080, 1350, seite(nach_n[TEASER_VOLL[0]])),
            ("teaser-3-zahl-%d" % TEASER_VOLL[1], 1080, 1350, seite(nach_n[TEASER_VOLL[1]])),
            ("teaser-4-schluss", 1080, 1350, teaser_ende(k, edition, p)),
            ("anzeige-1080x1350", 1080, 1350, teaser_titel(p, k, edition, 1350, fuss=False)),
            ("anzeige-1080x1920", 1080, 1920, teaser_titel(p, k, edition, 1920, fuss=False))]


def teaser_pruefen(p, edition, seiten=None):
    """Was im Teaser nicht stehen darf: keine Ziffer in einem gesperrten Wert,
    keiner der 6 gesperrten Werte irgendwo, Textregeln fuer alle Texte, unten
    in den Anzeigen kein Text (das misst teaser_rendern im Bild)."""
    import content_wache
    k = karten(p)
    seiten = seiten or teaser_seiten(p, edition)
    fehler = []
    alles = " ".join(h for _, _, _, h in seiten)
    for z in re.findall(r'<span class="zu"[^>]*>.*?</span>', alles):
        if re.search(r"\d", re.sub(r"<[^>]+>", "", z)):
            fehler.append("ziffer in einem gesperrten wert")
    for c in k:
        if c["n"] in TEASER_OFFEN:
            continue
        for feld in ("big", "date"):
            # die frage darf stehen, der wert und sein datum nicht
            if c[feld] and re.search(r"(?<![\w.,])%s(?![\w.,])" % re.escape(c[feld]), alles):
                fehler.append("zahl %d, %s %r steht im teaser" % (c["n"], feld, c[feld]))
    texte = [re.sub(r"\s+", " ", t).strip() for t in re.findall(r">([^<>]+)<", alles)]
    for t in texte:
        if t:
            fehler += ["%s in %r" % (v, t[:50]) for v in content_wache.text_verstoesse(t)]
    return fehler


def teaser_caption(p, edition):
    """Ohne Engagement-Koeder, mit Edition und Monat (Ben, 01.11.2026)."""
    monat = dt.date.fromisoformat(p["stand"])
    return ("the 8 kaspa numbers whales watch, edition %d, %s %d. %s of them in this post, the biggest "
            "wallet, kas on exchanges, wallets with 100 kas or more and the hashrate, each with its date and "
            "source. the other %s are in the cheat sheet, free by email, link in bio.\n\n#kaspa #kas #blockdag"
            % (edition, MONATE_LANG[monat.month - 1], monat.year, wort_klein(len(TEASER_OFFEN)),
               wort_klein(8 - len(TEASER_OFFEN))))


def wort_klein(n):
    return {2: "two", 4: "four", 6: "six"}.get(n, str(n))


def teaser_rendern(p, edition, ordner):
    """Rendert Teaser und Anzeigen als PNG. Gibt (karussell, anzeigen, fehler)
    zurueck, fehler mit Kontrast unter 7:1 und Text im freien Bereich."""
    import hintergrund
    from playwright.sync_api import sync_playwright
    seiten = teaser_seiten(p, edition)
    fehler = teaser_pruefen(p, edition, seiten)
    ordner = Path(ordner)
    ordner.mkdir(parents=True, exist_ok=True)
    launch = {}
    for c in ("/opt/pw-browsers/chromium-1194/chrome-linux/chrome",
              "/opt/pw-browsers/chromium/chrome-linux/chrome"):
        if os.path.exists(c):
            launch["executable_path"] = c
            break
    fonts = schriften()
    pngs = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(**launch)
        try:
            for name, w, h, sec in seiten:
                pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
                pg.set_content("<!doctype html><html><head><meta charset='utf-8'><style>%s%s"
                               ".pg{width:%dpx;height:%dpx}</style></head><body>%s</body></html>"
                               % (css(fonts), TEASER_CSS, w, h, sec))
                pg.wait_for_timeout(400)
                ziel = ordner / ("%s.png" % name)
                pg.screenshot(path=str(ziel))
                fehler += ["%s, %s" % (name, v) for v in hintergrund.kontrast_verstoesse(pg)]
                frei = ANZEIGE_FREI_UNTEN.get(h, 0) if name.startswith("anzeige") else 0
                if frei:
                    tief = pg.evaluate("() => Math.max(0, ...[...document.querySelectorAll('section *')]"
                                       ".filter(e => e.childNodes.length && [...e.childNodes].some("
                                       "n => n.nodeType === 3 && n.textContent.trim()))"
                                       ".map(e => e.getBoundingClientRect().bottom))")
                    if tief > h - frei:
                        fehler.append("%s, text reicht bis %d px, frei bleiben die unteren %d px"
                                      % (name, tief, frei))
                pg.close()
                pngs.append(ziel)
        finally:
            b.close()
    return pngs[:4], pngs[4:], fehler


# ---------------------------------------------------------------- monatslauf
#
# WER AM 1. VEROEFFENTLICHT (Ben, 02.01.2027). Bis Januar veroeffentlichte am
# 1. keiner der drei Wege von selbst: der Takt von c2 gab "veroeffentlichen"
# nicht mit, und die zwei Crons bauten nur genau um 09:00 Berlin, kamen aber
# 6 bis 20 Stunden zu spaet. Jetzt entscheidet monatslauf() an einer Stelle:
#   takt (c2, am 1. 09:00)   veroeffentlicht, wenn CHEAT_SHEET_LIVE scharf ist,
#                            heute der 1. in Berlin ist und der Monat noch keine
#                            Ausgabe hat
#   schedule (GitHub, Ersatz) nur am 1. in Berlin und nur, wenn der Monat noch
#                            keine Ausgabe hat, sonst still ohne Bau. Dann wie der Takt
#   von hand                 veroeffentlicht nur mit veroeffentlichen und scharf
# Ohne scharf baut jeder Weg nur und schickt das Paket VON HAND, wie bisher.
# Eine zweite Ausgabe am selben Berliner Tag gibt es nie, auch nicht von Hand,
# und festschreiben() prueft das ein zweites Mal.

def berlin(t):
    from zoneinfo import ZoneInfo
    return t.astimezone(ZoneInfo("Europe/Berlin"))


def ausgabe_des_monats(log, monat):
    return [e for e in (log or {}).get("editionen", []) if e.get("monat") == monat]


def heute_schon_veroeffentlicht(log, jetzt):
    """Die Ausgabe, die am selben Berliner Tag wie jetzt festgeschrieben wurde, oder None."""
    tag = berlin(jetzt).date()
    for e in (log or {}).get("editionen", []):
        g = e.get("gebaut_utc")
        if g and berlin(dt.datetime.fromisoformat(g.replace("Z", "+00:00"))).date() == tag:
            return e
    return None


def monatslauf(ereignis, start, veroeffentlichen, live, jetzt, log, probe=False):
    """{"dran": bool, "scharf": bool, "grund": str}. dran=False heisst: still
    und gruen enden, nichts bauen, nichts melden."""
    b = berlin(jetzt)
    monat = b.strftime("%Y-%m")
    erster = b.day == 1
    schon_monat = ausgabe_des_monats(log, monat)
    schon_heute = heute_schon_veroeffentlicht(log, jetzt)
    scharf_ok = live == "scharf"
    if ereignis == "schedule":
        if not erster:
            return {"dran": False, "scharf": False,
                    "grund": "ersatzlauf am %s berlin, nachgeholt wird nur am 1." % b.date().isoformat()}
        if schon_monat:
            return {"dran": False, "scharf": False,
                    "grund": "ausgabe %d fuer %s steht schon im log, nichts nachzuholen"
                             % (schon_monat[-1]["n"], monat)}
        scharf = scharf_ok
        grund = "ersatzlauf am 1., noch keine ausgabe fuer %s" % monat
    elif start == "takt":
        scharf = scharf_ok and erster and not schon_monat
        grund = ("takt am 1., noch keine ausgabe fuer %s" % monat if erster and not schon_monat
                 else "takt, aber %s" % ("nicht der 1." if not erster else "der monat hat schon eine ausgabe"))
    else:
        scharf = scharf_ok and bool(veroeffentlichen)
        grund = "von hand, veroeffentlichen %s" % ("an" if veroeffentlichen else "aus")
    if probe:
        scharf, grund = False, grund + ", probe veroeffentlicht nie"
    if scharf and schon_heute:
        scharf = False
        grund += ", aber ausgabe %d ist heute schon veroeffentlicht" % schon_heute["n"]
    if not scharf_ok:
        grund += ", CHEAT_SHEET_LIVE ist nicht scharf"
    return {"dran": True, "scharf": scharf, "grund": grund}


def festschreiben(p, edition, pdf, log=None, pfad=LOG, jetzt=None):
    """Die Ausgabe in das Log eintragen und das Datei unter der Adresse der
    Webseite ersetzen. Nur hier, nie beim bloßen Bauen: ein Probelauf darf
    keine Nummer verbrauchen und die Seite nicht anfassen."""
    log = log if log is not None else edition_log(pfad)
    schon = heute_schon_veroeffentlicht(log, jetzt or dt.datetime.now(dt.timezone.utc))
    if schon:
        raise Abbruch("ausgabe %d ist heute schon veroeffentlicht, eine zweite am selben tag gibt es nicht"
                      % schon["n"])
    monat = p["stand"][:7]
    eds = [e for e in log.get("editionen", []) if e["monat"] != monat]
    eds.append({"n": edition, "monat": monat,
                "gebaut_utc": p["gebaut_utc"], "stand": p["stand"],
                "stichtage": {k: p["zahlen"][k]["stichtag"] for k, _ in ZAHLEN},
                "herkunft": "scripts/cheat_sheet.py"})
    log["editionen"] = sorted(eds, key=lambda e: e["monat"])
    Path(pfad).write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    WEBSEITE.write_bytes(Path(pdf).read_bytes())
    whales_festschreiben(p, edition)
    return WEBSEITE


KORREKTUR_GRUND = ("zahl 5 korrigiert (Ben, 17.11.2026): die naechste reward-stufe nur als "
                   "schaetzung ohne uhrzeit, aus scripts/stufe_schaetzung.py. die anderen sieben "
                   "zahlen und stichtage unveraendert, ausgabe-nummer bleibt")


def korrektur_senkung(p, heute, jetzt=None):
    """Eine korrigierte Fassung derselben Ausgabe: nur Zahl 5 (die Senkung) neu
    gerechnet fuer heute, alles andere bleibt Zeichen fuer Zeichen. Die
    Frist gilt hier nicht fuer die sieben alten Zahlen, die sind die der
    veroeffentlichten Ausgabe, und genau die sollen stehen bleiben."""
    neu = json.loads(json.dumps(p))
    alt = neu["zahlen"]["senkung"]
    neu["zahlen"]["senkung"] = z_senkung(heute)
    neu["korrektur"] = {"utc": (jetzt or dt.datetime.now(dt.timezone.utc)).isoformat(timespec="seconds"),
                        "zahl": 5, "name": "senkung", "grund": KORREKTUR_GRUND,
                        "vorher": {"stichtag": alt.get("stichtag"), "zeit_utc": alt.get("zeit_utc")}}
    return neu


def korrektur_festschreiben(p, edition, pdf, log=None, pfad=LOG):
    """Wie festschreiben, aber die Ausgabe behaelt ihre Zeile im Log und
    bekommt einen Eintrag unter "korrekturen"."""
    log = log if log is not None else edition_log(pfad)
    monat = p["stand"][:7]
    treffer = [e for e in log.get("editionen", []) if e["monat"] == monat and e["n"] == edition]
    if not treffer:
        raise Abbruch("keine ausgabe %d im %s im log, eine korrektur braucht die veroeffentlichte ausgabe"
                      % (edition, monat))
    e = treffer[0]
    k = p["korrektur"]
    e.setdefault("korrekturen", []).append({
        "utc": k["utc"], "zahl": k["zahl"], "name": k["name"], "grund": k["grund"],
        "stichtag_vorher": e["stichtage"].get(k["name"]), "stichtag_neu": p["zahlen"][k["name"]]["stichtag"],
        "zeit_vorher": k["vorher"].get("zeit_utc"), "zeit_neu": p["zahlen"][k["name"]]["zeit_utc"]})
    e["stichtage"][k["name"]] = p["zahlen"][k["name"]]["stichtag"]
    Path(pfad).write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    WEBSEITE.write_bytes(Path(pdf).read_bytes())
    whales_festschreiben(p, edition)
    return WEBSEITE


def whales_festschreiben(p, edition):
    """Die Landingpage /whales zeigt ab Edition 2 die 2 offenen
    Zahlen dieser Ausgabe (Ben, 29.10.2026). Sie geht mit dem PDF live, im
    selben Commit. Scheitert ihre Wache, bleibt die alte Seite stehen und das
    PDF geht trotzdem raus: die Meldung steht im Lauf und in #ops-log."""
    try:
        import whales_seite
        ziel = whales_seite.festschreiben(p, edition)
        print("whales-seite edition %d geschrieben, %s" % (edition, ziel))
        return ziel
    except (Exception, SystemExit) as exc:  # noqa: BLE001
        text = "whales-seite NICHT neu gebaut, die alte bleibt stehen. grund %s" % exc
        print(text)
        try:
            import ops_melden
            ops_melden.log(text, was="whales")
        except Exception:  # noqa: BLE001
            pass
        return None


# ---------------------------------------------------------------------- ops

def ops_text(p, edition, pdf, scharf):
    monat = dt.date.fromisoformat(p["stand"])
    zeilen = ["cheat sheet edition %d, %s %d, %d seiten, %s byte" % (
        edition, MONATE_LANG[monat.month - 1], monat.year, len(karten(p)) + 2,
        fmt(pdf.stat().st_size))]
    zeilen.append("nicht oeffentlich. bild 1 ist das deckblatt, die pdf haengt dran.")
    for name, _ in ZAHLEN:
        z = p["zahlen"][name]
        a = alter(z["stichtag"], monat)
        zeilen.append("  %-10s stichtag %s, %d %s alt"
                      % (name, z["stichtag"], a, "tag" if a == 1 else "tage"))
    zeilen.append("die datei der webseite ist %s" % (
        "ersetzt, CHEAT_SHEET_LIVE steht auf scharf" if scharf
        else "unveraendert. zum ersetzen die variable CHEAT_SHEET_LIVE auf scharf stellen"))
    return "\n".join(zeilen)


IG_CAPTION = ("the 8 kaspa numbers whales watch. edition %d, %s %d. every number dated, with its "
              "source. save it for later. the full cheat sheet arrives by email, link in bio. "
              "#kaspa #kas #blockdag")
WORKFLOW_URL = "https://github.com/neoalphavault-png/kaspa-pulse/actions/workflows/cheat-sheet.yml"
VARIABLEN_URL = "https://github.com/neoalphavault-png/kaspa-pulse/settings/variables/actions"


def ig_caption(p, edition):
    """Bens Caption vom 28.10.2026, ohne Engagement-Koeder. Edition und Monat
    kommen aus dem Lauf, sonst kein Wort anders."""
    monat = dt.date.fromisoformat(p["stand"])
    return IG_CAPTION % (edition, MONATE_LANG[monat.month - 1], monat.year)


def probe_lauf():
    """Ein Lauf von einem anderen Branch als main ist immer eine Probe: alles
    nach #ops-log, nichts zum Freigeben und nichts zum Posten nach
    #moderator-only. Lokal (ohne GITHUB_REF_NAME) gilt das nicht."""
    ref = os.environ.get("GITHUB_REF_NAME", "")
    return bool(ref) and ref != "main"


def schon_gemeldet(heute, holer=None):
    """Am 1. kommen zwei Laeufe zur selben Stunde, der c2-Takt und der Cron
    als Ersatz (im Winter trifft 08:00 UTC genau 09:00 Berlin). Ein Cron-Lauf
    meldet nicht, wenn heute schon ein Lauf dieses Workflows den Schritt
    "bauen und melden" gruen beendet hat. Ein Lauf von Hand meldet immer.
    Geht die Abfrage nicht, wird gemeldet: lieber doppelt als gar nicht."""
    if os.environ.get("GITHUB_EVENT_NAME") != "schedule":
        return None
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    selbst = os.environ.get("GITHUB_RUN_ID", "")
    if not repo:
        return None
    import urllib.request

    def holen(url):
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                   "User-Agent": "kaspa-pulse-cheat-sheet"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    holen = holer or holen
    basis = "https://api.github.com/repos/%s/actions" % repo
    try:
        laeufe = holen("%s/workflows/cheat-sheet.yml/runs?created=%s&per_page=20"
                       % (basis, heute.isoformat()))["workflow_runs"]
        for r in laeufe:
            if str(r["id"]) == selbst or r.get("head_branch") != "main":
                continue
            for j in holen("%s/runs/%s/jobs" % (basis, r["id"]))["jobs"]:
                for st in j.get("steps") or []:
                    if st.get("name") == "bauen und melden" and st.get("conclusion") == "success":
                        return r["id"]
    except Exception as exc:  # noqa: BLE001
        print("abfrage der laeufe ging nicht (%s), es wird gemeldet" % type(exc).__name__)
    return None


def ops_schicken(text, dateien, scharf, ig=None):
    """Text, Deckblatt und PDF in einem Aufruf ueber scripts/ops_melden.py.
    Ersetzt der Lauf die Datei der Webseite, ist es eine Info nach #ops-log.
    Sonst entscheidet Ben, ob er die Edition freigibt, das ist eine Handlung
    und geht als "📤 VON HAND" nach #moderator-only.

    ig ist das Upload-Paket fuer das Instagram-Karussell, (pngs, caption,
    kontrast). Posten tut Ben von Hand, also immer "📤 VON HAND", in einer
    eigenen Nachricht mit den 10 Seiten. Verletzt eine Seite den Kontrast,
    geht kein Paket raus, nur die Liste nach #ops-log.

    Ein Probelauf (probe_lauf) schickt alles nach #ops-log."""
    import ops_melden
    probe = probe_lauf()
    if probe:
        text = ("PROBE vom branch %s, nicht freigeben, nicht posten.\n" % os.environ.get("GITHUB_REF_NAME", "")
                + text)
    if scharf or probe:
        ops_melden.log(text, dateien, "cheat-sheet")
    else:
        kopf = ops_melden.hand_text(
            "wenn du die edition freigibst", "GitHub",
            "1. variable CHEAT_SHEET_LIVE auf scharf stellen, 2. cheat-sheet mit veroeffentlichen=true "
            "starten. deckblatt und pdf haengen dran",
            VARIABLEN_URL + "\n" + WORKFLOW_URL)
        ops_melden.hand(kopf + "\n\n" + text, dateien, "cheat-sheet")
    if not ig:
        return
    pngs, caption, kontrast = ig[:3]
    anzeigen = list(ig[3]) if len(ig) > 3 else []
    if kontrast:
        ops_melden.log("cheat sheet, instagram-paket NICHT geschickt, kontrast unter 7:1\n"
                       + "\n".join(kontrast[:20]), was="cheat-sheet instagram")
        return
    paket = ("%d seiten in dieser reihenfolge als karussell hochladen, 1080x1350, ohne musik, "
             "caption kopieren\n```\n%s\n```" % (len(pngs), caption))
    if anzeigen:
        # teaser (Ben, 01.11.2026): das volle karussell geht nicht mehr raus
        paket = ("TEASER, 2 von 8 zahlen offen. " + paket +
                 "\ndazu %d anzeigenbilder (1080x1350 feed, 1080x1920 story und reels), nicht ins "
                 "karussell. unten bleibt der bereich fuer den instagram-button frei." % len(anzeigen))
    pngs = list(pngs) + anzeigen
    if probe:
        ops_melden.log("PROBE, instagram-paket, nicht posten.\n" + paket,
                       [(x, "image/png") for x in pngs], "cheat-sheet instagram")
        return
    ops_melden.hand(ops_melden.hand_text("nach deiner freigabe", "Instagram Karussell",
                                         "cheat sheet als karussell posten",
                                         "https://www.instagram.com/kaspapulse/", paket),
                    [(x, "image/png") for x in pngs], "cheat-sheet instagram")


# --------------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true", help="nur messen, json auf stdout")
    ap.add_argument("--bauen", action="store_true", help="html und pdf bauen")
    ap.add_argument("--veroeffentlichen", action="store_true",
                    help="bauen, ins log eintragen und die datei der webseite ersetzen")
    ap.add_argument("--aus", help="werte aus einer gespeicherten probe")
    ap.add_argument("--edition", type=int)
    ap.add_argument("--stand", help="als dieser tag rechnen (JJJJ-MM-TT)")
    ap.add_argument("--ziel")
    ap.add_argument("--melden", action="store_true",
                    help="pdf und deckblatt melden, scharf nach #ops-log, sonst VON HAND nach #moderator-only")
    ap.add_argument("--selbsttest", action="store_true")
    ap.add_argument("--monatslauf", action="store_true",
                    help="nur entscheiden, ob gebaut und veroeffentlicht wird (EREIGNIS, START, "
                         "VEROEFFENTLICHEN, CHEAT_SHEET_LIVE, PROBE aus der umgebung), schreibt dran= und "
                         "scharf= nach GITHUB_OUTPUT")
    ap.add_argument("--korrektur-senkung", action="store_true",
                    help="korrigierte fassung einer veroeffentlichten ausgabe (--aus, --edition): nur zahl 5 "
                         "neu fuer heute (oder --stand), pdf, log mit korrektur, /whales")
    ap.add_argument("--teaser", help="nur den teaser aus --aus bauen (eine probe oder data/whales-stand.json), "
                                     "in diesen ordner, nichts senden")
    a = ap.parse_args(argv)
    if a.selbsttest:
        return selbsttest()
    if a.monatslauf:
        env = os.environ
        e = monatslauf(env.get("EREIGNIS", ""), env.get("START", "hand"),
                       env.get("VEROEFFENTLICHEN", "") == "true", env.get("CHEAT_SHEET_LIVE", ""),
                       dt.datetime.now(dt.timezone.utc), edition_log(),
                       probe=env.get("PROBE", "") == "true")
        print("monatslauf, dran %s, scharf %s, %s" % ("ja" if e["dran"] else "nein",
                                                     "ja" if e["scharf"] else "nein", e["grund"]))
        if env.get("GITHUB_OUTPUT"):
            with open(env["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
                fh.write("dran=%d\nscharf=%s\n" % (1 if e["dran"] else 0, "ja" if e["scharf"] else "nein"))
        return 0
    if a.teaser:
        p = _json(a.aus or PROBE_FEST)
        if "probe" in p and "zahlen" not in p:
            # data/whales-stand.json: der veroeffentlichte stand, mit seiner edition
            a.edition = a.edition or int(p.get("edition", 1))
            p = p["probe"]
        k_, an_, f_ = teaser_rendern(p, a.edition or 1, a.teaser)
        print("\n".join(str(x) for x in k_ + an_))
        print("\n".join(f_) or "alle pruefungen gruen")
        print(teaser_caption(p, a.edition or 1))
        return 1 if f_ else 0
    heute = dt.date.fromisoformat(a.stand) if a.stand else dt.datetime.now(dt.timezone.utc).date()
    if a.korrektur_senkung:
        if not (a.aus and a.edition):
            raise Abbruch("--korrektur-senkung braucht --aus (die probe der ausgabe) und --edition")
        p = korrektur_senkung(_json(a.aus), heute)
        pdf, deck, roh = bauen(p, a.edition, a.ziel)
        ziel = korrektur_festschreiben(p, a.edition, pdf)
        Path(a.aus).write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("korrektur edition %d, %s, %d byte, festgeschrieben %s und %s"
              % (a.edition, pdf, pdf.stat().st_size, LOG, ziel))
        return 0
    p = _json(a.aus) if a.aus else probe(heute)
    if a.stand:
        p["stand"] = heute.isoformat()
    # Die Frist gilt gegen den Stand der Probe. Eine gespeicherte Probe darf
    # damit nachgebaut werden, aber nie veroeffentlicht, wenn sie selbst alt
    # ist: sonst traegt die Datei der Webseite einen neuen Monat und alte
    # Zahlen, genau das, was der Generator verhindern soll.
    stand = dt.date.fromisoformat(p["stand"])
    frische_pruefen(p, stand)
    if a.veroeffentlichen and alter(stand, heute) > FRIST_TAGE:
        raise Abbruch("die probe ist vom %s, %d tage alt, damit wird nichts veroeffentlicht"
                      % (stand, alter(stand, heute)))
    if a.probe or not (a.bauen or a.veroeffentlichen):
        print(json.dumps(p, ensure_ascii=False, indent=1))
        return 0
    log = edition_log()
    edition = a.edition or naechste_edition(log, p["stand"][:7])
    pdf, deck, roh = bauen(p, edition, a.ziel)
    print("edition %d, %s, %d byte\n%s\n%s" % (edition, pdf, pdf.stat().st_size, deck, roh))
    if a.veroeffentlichen:
        ziel = festschreiben(p, edition, pdf, log)
        print("festgeschrieben, %s und %s" % (LOG, ziel))
    roh_json = pdf.with_name(pdf.stem + "-probe.json")
    roh_json.write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # auch ins job-log, eine zeile: das artefakt ist nicht ueberall abrufbar
    print("PROBE-JSON " + json.dumps(p, ensure_ascii=False, separators=(",", ":")))
    info = getattr(rendern, "letzte", {"pngs": [], "kontrast": []})
    print("instagram, %d seiten unter %s, kontrast %s" % (
        len(info["pngs"]), ig_ordner(pdf), "; ".join(info["kontrast"]) or "alle ab 7:1"))
    # gepostet wird der teaser, nicht mehr das volle karussell (Ben, 01.11.2026)
    t_karussell, t_anzeigen, t_fehler = teaser_rendern(p, edition, pdf.with_name(pdf.stem + "-teaser"))
    print("teaser, %d seiten und %d anzeigen, %s" % (len(t_karussell), len(t_anzeigen),
                                                      "; ".join(t_fehler) or "alle pruefungen gruen"))
    if a.melden:
        text = ops_text(p, edition, pdf, a.veroeffentlichen)
        print(text)
        frueher = schon_gemeldet(heute)
        if frueher:
            print("heute schon gemeldet, lauf %s. nichts doppelt" % frueher)
            return 0
        ops_schicken(text, [(deck, "image/png"), (pdf, "application/pdf")], a.veroeffentlichen,
                     (t_karussell, teaser_caption(p, edition), t_fehler, t_anzeigen) if t_karussell else None)
    return 0



# -------------------------------------------------------------- selbsttest

def selbsttest():
    fehler = []

    def ok(name, bedingung, *mehr):
        print("%s %s%s" % ("ok  " if bedingung else "FEHL", name,
                           (" " + " ".join(str(m) for m in mehr)) if mehr and not bedingung else ""))
        if not bedingung:
            fehler.append(name)

    # die achsen, die in Edition 1 noch als zahl im quelltext standen
    ok("schritt ist die groesste runde zahl darunter",
       (nett_schritt(0.202), nett_schritt(19.42), nett_schritt(97415.3)) == (0.2, 10.0, 50000.0),
       nett_schritt(0.202), nett_schritt(19.42), nett_schritt(97415.3))
    p = _json(PROBE_FEST)
    bo = [x[2] for x in p["zahlen"]["boersen"]["reihe"]]
    hs = [x[1] for x in p["zahlen"]["hashrate"]["reihe"]]
    co = [x[1] for x in p["zahlen"]["covenants"]["reihe"]]
    # Edition 1 hatte 13.4 bis 14.4, also teilstriche bei 13.7 und 14.1.
    # seit 28.10.2026 drei glatte schritte: 13.4, 13.8, 14.2, 14.6
    ok("boersen-achse in drei glatten schritten", achse(bo) == (13.4, 14.6), achse(bo))
    ok("hashrate-achse 300 bis 420 statt krummer 333 und 367",
       achse([314.96, 381.46]) == (300, 420), achse([314.96, 381.46]))
    ok("hashrate-achse wie in Edition 1", achse(hs) == (290.0, 380.0), achse(hs))
    ok("covenants-achse wie in Edition 1", achse_kumuliert(co) == (0.0, 300000.0),
       achse_kumuliert(co))
    ok("covenants-achse in drei glatten schritten, 0 bis 450k statt 400k",
       achse_kumuliert([46, 316522]) == (0.0, 450000.0), achse_kumuliert([46, 316522]))

    # die kleinen wortschalter
    ok("zeitspanne im selben monat nennt ihn einmal",
       spanne("2026-10-04", "2026-10-10") == "4 to 10 oct 2026", spanne("2026-10-04", "2026-10-10"))
    ok("zeitspanne ueber den monat nennt beide",
       spanne("2026-09-28", "2026-10-04") == "28 sep to 4 oct 2026")
    ok("toccata-datum ausgeschrieben", tag_monat("2026-06-30") == "30 june")
    ok("monatsteil aus dem tag", (monatsteil("2026-08-13"), monatsteil("2026-08-03"),
                                  monatsteil("2026-08-25")) == ("mid august", "early august",
                                                                "late august"))
    ok("fast und knapp darueber", (fast(293978), fast(301000)) == ("almost 300,000",
                                                                  "just over 300,000"))
    ok("vorzeichen mit minuszeichen, nicht bindestrich",
       (vorzeichen(520), vorzeichen(-718)) == ("+520", "−718"))
    ok("richtung waehlt das wort",
       (richtung(-0.6, "slipped", "risen", "barely moved", 0.05),
        richtung(0.6, "slipped", "risen", "barely moved", 0.05),
        richtung(0.01, "slipped", "risen", "barely moved", 0.05))
       == ("slipped", "risen", "barely moved"))
    ok("zahlwort fuer kleine zahlen", (wort(7), wort(18)) == ("seven", "18"))

    # die schriften liegen im repo, nicht in node_modules
    f = schriften()
    ok("acht schnitte aus dem repo eingebettet", f.count("@font-face") == 8,
       f.count("@font-face"))
    ok("keine schrift aus dem netz", "http" not in f)

    # der ganze bau aus den daten vom 11.10.2026 muss Fassung 2.1 ergeben
    s = html(p, 1, fonts="")
    import stufe_schaetzung
    ok("zahl 5 ohne uhrzeit, keine kuenftige stufe ohne schaetzung (stand 11.10.)",
       "13:45" not in s and stufe_schaetzung.verstoesse(
           " ".join(re.sub(r"<[^>]+>", " ", s).split()), dt.date(2026, 10, 11)) == [],
       stufe_schaetzung.verstoesse(" ".join(re.sub(r"<[^>]+>", " ", s).split()), dt.date(2026, 10, 11))[:3])
    ok("teaser-datum zahl 5 als schaetzung", teaser_datum(p, 5) == "around 4 nov, estimate", teaser_datum(p, 5))
    # die korrektur vom 17.11.2026: ausgabe 2 vom 1.11. behaelt sieben zahlen, nur zahl 5 neu
    p2 = json.loads(json.dumps(p))
    p2["stand"] = "2026-11-01"
    kp = korrektur_senkung(p2, dt.date(2026, 11, 17), jetzt=dt.datetime(2026, 11, 17, 18, 0, tzinfo=dt.timezone.utc))
    k5 = karten(kp)[4]
    ok("korrektur, zahl 5 around 5 dec, estimate, ohne uhrzeit",
       (k5["big"], k5["unit"]) == ("around 5 dec", "next block reward cut, estimate")
       and "around 5 December 2026, an estimate, because the step is set by DAA score" in k5["plain"]
       and ":" not in k5["big"] + k5["unit"] + k5["date"], (k5["big"], k5["unit"], k5["date"]))
    # kein vergangener schritt als "next" (Ben, 13.11.2026)
    p_alt = json.loads(json.dumps(p2))
    p_alt["zahlen"]["senkung"]["zeit_utc"] = "2026-11-04T13:45:00Z"
    ok("vergangener schritt als next faellt auf, 4 nov am 13.11.",
       stufe_vorbei(p_alt, dt.date(2026, 11, 13)) == dt.date(2026, 11, 4)
       and stufe_vorbei(p_alt, dt.date(2026, 11, 3)) is None)
    ok("korrektur nennt einen kuenftigen schritt, 5 dec am 17.11.",
       stufe_vorbei(kp, dt.date(2026, 11, 17)) is None
       and "next" in k5["unit"] and "4 nov" not in " ".join(str(v) for v in k5.values()))
    ok("korrektur, 1.94 to 1.84 ab dem stichtag der senkung", k5["date"]
       == "1.94 to 1.84 KAS per block · about 18 days from 17 nov", k5["date"])
    ok("korrektur, die anderen sieben zahlen zeichengleich", all(
       kp["zahlen"][n] == p2["zahlen"][n] for n, _ in ZAHLEN if n != "senkung")
       and [k["big"] for i, k in enumerate(karten(kp)) if i != 4]
       == [k["big"] for i, k in enumerate(karten(p2)) if i != 4] and kp["stand"] == "2026-11-01")
    import tempfile as _tf
    with _tf.TemporaryDirectory() as td:
        lp = Path(td) / "log.json"
        lp.write_text(json.dumps({"editionen": [{"n": 2, "monat": "2026-11", "stand": "2026-11-01",
                                                 "stichtage": {n: "2026-11-01" for n, _ in ZAHLEN}}]}))
        alt_web, alt_wh = globals()["WEBSEITE"], globals()["whales_festschreiben"]
        globals()["WEBSEITE"], globals()["whales_festschreiben"] = Path(td) / "web.pdf", lambda p_, e_: None
        try:
            (Path(td) / "x.pdf").write_bytes(b"%PDF")
            korrektur_festschreiben(kp, 2, Path(td) / "x.pdf", pfad=lp)
        finally:
            globals()["WEBSEITE"], globals()["whales_festschreiben"] = alt_web, alt_wh
        lg = json.loads(lp.read_text())
        e2 = lg["editionen"][0]
        ok("korrektur im log, nummer bleibt 2, eine ausgabe, ein korrektur-eintrag",
           len(lg["editionen"]) == 1 and e2["n"] == 2 and len(e2.get("korrekturen", [])) == 1
           and e2["korrekturen"][0]["zahl"] == 5 and e2["stichtage"]["senkung"] == "2026-11-17"
           and e2["stichtage"]["hashrate"] == "2026-11-01", e2)
    ok("zehn seiten", s.count('<section class="pg') == 10, s.count('<section class="pg'))
    muss = [
        "edition 1 · october 2026", "the 8 kaspa numbers <em>whales watch</em>",
        # 1 entity x
        "<b>5.5%</b>", "1,527,589,469 KAS · 10 oct 2026",
        "one wallet holds about one in every 18 KAS",
        "last move of 100,000 KAS or more, 1 oct 2026, 4,517,808 KAS left",
        "supply as of 5 oct 2026",
        # 2 boersen
        "<b>13.6%</b>", "of all KAS, about one in seven", "3,781,925,849 KAS · 4 oct 2026",
        "that share has slipped from 14.2% in july to 13.6% on 4 oct",
        "logged by us every week since july",
        # 3 unbewegt
        "<b>50.7%</b>", "6 oct 2026 · 26.1% untouched for 2 years",
        "the share sat between 50.5% and 51.0%",
        # 4 halter
        "<b>293,978</b>", "+520 in 7 days", "+2,061 in 30",
        "almost 300,000 wallets hold 100 KAS or more",
        "the last month added about 2,000, the last 90 days are slightly negative",
        "54.9 million addresses hold something",
        # 5 senkung, seit 17.11.2026 nur als schaetzung (stufe_schaetzung), ohne uhrzeit
        "<b>around 4 nov</b>", "next block reward cut, estimate",
        "2.06 to 1.94 KAS per block · about 24 days from 11 oct",
        "the next one is around 4 November 2026, an estimate, because the step is set by DAA score",
        "2.06 until around 4 nov", "1.94 around 4 nov", "estimate · set by DAA score",
        "1.03 · oct 2027", "0.52 · oct 2028",
        # 6 gebuehren
        "<b>765x</b>", "30 days, 3 sep to 2 oct 2026", "they got 765 KAS in new coins",
        "56.77 million KAS new coins against 74,187 KAS fees", "765 squares new coins",
        # 7 hashrate
        "<b>339</b>", "PH/s, mean of the last 7 days",
        "4 to 10 oct 2026 · single day 362 on 10 oct",
        "339 quadrillion guesses every second protect the chain. about 4% more than in mid august",
        "single days jump by 10%", "mean 339",
        # 8 covenants
        "<b>292,292</b>", "covenant outputs created since 30 june",
        "9 oct 2026 · 13,936 still unspent",
        "launched on 30 june, covenants have been created 292,292 times",
        # deckblatt und rueckseite
        "KAS on exchanges", "hashrate, 7 day mean", "4 to 10 oct",
        "covenant outputs since 30 june", "utm_campaign=edition1",
        "youtube.com/channel/UCLheLoijZUZOE79vRtJtJ9Q",
        "edition 1 · october 2026 · not financial advice",
    ]
    fehlt = [m for m in muss if m not in s]
    ok("jeder satz und jede zahl aus Fassung 2.1 steht in der seite", not fehlt, fehlt)
    # Ben, 28.10.2026: vier saetze ohne echtzeit-wort
    for alt in ("13.6% now", "2.06 now", "today the network", "went live"):
        ok("kein %r mehr" % alt, alt not in s)
    ok("gebuehren-satz ohne today", "they got 765 KAS in new coins. the network is paid by issuance." in s)
    # streng gegen den 90. tag, wie in Fassung 2.1. Fassung 2 stand auf
    # -637, gezaehlt gegen den 07.07. und damit gegen 89 tage; die
    # veroeffentlichte datei ist am 12.10.2026 nachgezogen worden
    ok("90-tage-differenz streng gegen den 90. tag", "−718 in 90" in s
       and "−637" not in s)
    ok("kein platzhalter und kein None in der seite",
       "None" not in s and "%s" not in s and "{" not in s.split("<style>")[0])

    # die frist, der ganze sinn des generators
    try:
        frische_pruefen(p, dt.date(2026, 10, 25))
        ok("alter stichtag bricht ab", False)
    except Abbruch as exc:
        ok("alter stichtag bricht ab und nennt die zahl",
           "boersen" in str(exc) and "21 tage alt" in str(exc), exc)
    try:
        frische_pruefen({"zahlen": {}}, dt.date(2026, 10, 11))
        ok("fehlende zahl bricht ab", False)
    except Abbruch as exc:
        ok("fehlende zahl bricht ab und nennt sie", "entityx fehlt ganz" in str(exc), exc)
    ok("frische daten gehen durch", frische_pruefen(p, dt.date(2026, 10, 11)))

    # die woerter "half" und "a quarter" tragen nur passende anteile
    ok("passende anteile tragen die woerter", woerter_pruefen(50.7, 26.1))
    for a, b, wort_ in ((41.0, 26.1, "half"), (50.7, 18.0, "a quarter")):
        try:
            woerter_pruefen(a, b)
            ok("%s %s bricht ab" % (wort_, a if wort_ == "half" else b), False)
        except Abbruch as exc:
            ok("%s traegt %s nicht mehr" % (a if wort_ == "half" else b, wort_),
               wort_ in str(exc), exc)

    # Bens Regel 16.10.2026: Kaspalytics-Reihen tragen "source kaspalytics",
    # "counted" nur bei eigenen zaehlungen
    kk = karten(p)
    zl = uebersicht(p, kk)
    seiten = html(p, 1)
    ok("jede kaspalytics-karte nennt source kaspalytics",
       all("source kaspalytics" in c["src"] for c in kk if "kaspalytics" in c["src"]))
    ok("deckblatt nennt die quelle in den kaspalytics-zeilen",
       all("source kaspalytics" in zl[i][1] for i in (1, 2, 3, 5, 7)), [z[1] for z in zl])
    ok("kein 'counted on chain' und kein 'counted, not guessed'",
       "counted on chain" not in seiten and "counted, not guessed" not in seiten)

    # Edition 2 (Ben, 28.10.2026): linktext, utm, caption
    p2 = dict(p, stand="2026-11-01")
    s2 = html(p2, 2, fonts="")
    ok("rueckseite sagt the dashboard, nicht live numbers",
       "<b>the dashboard</b>" in s2 and "live numbers" not in s2)
    ok("pdf-links tragen utm_campaign=edition2", s2.count("utm_campaign=edition2") == 2
       and "edition1" not in s2, s2.count("utm_campaign=edition2"))
    ok("caption wortgleich mit Bens text", ig_caption(p2, 2) ==
       "the 8 kaspa numbers whales watch. edition 2, november 2026. every number dated, with its source. "
       "save it for later. the full cheat sheet arrives by email, link in bio. #kaspa #kas #blockdag",
       ig_caption(p2, 2))
    import content_wache
    ok("caption besteht die textregeln", content_wache.text_verstoesse(ig_caption(p2, 2)) == [],
       content_wache.text_verstoesse(ig_caption(p2, 2)))
    # teaser (Ben, 01.11.2026)
    ts = teaser_seiten(p2, 2)
    ok("teaser, 4 karussellseiten und 2 anzeigen in 1350 und 1920",
       [(w, h) for _, w, h, _ in ts] == [(1080, 1350)] * 5 + [(1080, 1920)])
    ok("teaser, pruefung gruen", teaser_pruefen(p2, 2, ts) == [], teaser_pruefen(p2, 2, ts))
    k2 = karten(p2)
    titel = ts[0][3]
    ok("teaser, alle 8 fragen auf dem titel", all(c["q"] in titel for c in k2))
    ok("teaser offen wie /whales, 1, 2, 4 und 7 (Ben, 11.12.2026)", TEASER_OFFEN == (1, 2, 4, 7)
       and ts[1][0] == "teaser-2-zahl-1" and ts[2][0] == "teaser-3-zahl-2")
    ok("teaser, zahl 5 (reward cut) nirgends im teaser", not re.search(
       r"(?<![\w.,])%s(?![\w.,])" % re.escape(k2[4]["big"]), " ".join(x[3] for x in ts))
       and k2[4]["date"] not in " ".join(x[3] for x in ts))
    ok("teaser, werte 1, 2, 4 und 7 offen mit datum", all(k2[n - 1]["big"] in titel for n in TEASER_OFFEN)
       and "as of %s" % tag_lang(p2["zahlen"]["entityx"]["stichtag"]) in titel)
    ok("teaser, 4 werte gesperrt, im html keine echte zahl",
       titel.count('class="zu"') == 4 and not any(
           re.search(r"(?<![\w.,])%s(?![\w.,])" % re.escape(c["big"]), " ".join(x[3] for x in ts))
           for c in k2 if c["n"] not in TEASER_OFFEN))
    ok("teaser, schlussseite mit bens satz", TEASER_SCHLUSS[0] in ts[3][3] and TEASER_SCHLUSS[1] in ts[3][3])
    kaputt = [(n, w, h, x.replace('<span class="zu" aria-hidden="true">', '<span class="zu" aria-hidden="true">13.4%', 1))
              for n, w, h, x in ts]
    ok("teaser, ein wert im gesperrten block faellt auf", teaser_pruefen(p2, 2, kaputt) != [])
    tc = teaser_caption(p2, 2)
    ok("teaser-caption mit edition und monat, ohne koeder", "edition 2, november 2026" in tc
       and content_wache.text_verstoesse(tc) == []
       and not re.search(r"(?i)\b(comment|like|share|tag a|save this|follow)\b", tc), tc)
    ok("fusszeile seite 6, computed statt counted",
       karten(p2)[4]["src"] == "computed from the emission schedule")
    ok("INK3 traegt 7:1 auf grund und flaeche", kontrast_hex(INK3, BG) >= 7 and kontrast_hex(INK3, SURF) >= 7,
       kontrast_hex(INK3, BG), kontrast_hex(INK3, SURF))

    # wohin die meldungen gehen. gesendet wird nichts, _post ist eine
    # attrappe; ihre ausgabe "an #moderator-only, http 204" bleibt stumm,
    # damit sie im lauf-log niemand fuer echt haelt
    import contextlib
    import io
    import ops_melden
    def leise(*a):
        with contextlib.redirect_stdout(io.StringIO()):
            return ops_schicken(*a)
    gesendet = []
    echt_post = ops_melden._post
    alt_env = {k: os.environ.get(k) for k in list(ops_melden.ARTEN.values()) + ["GITHUB_REF_NAME"]}
    ops_melden._post = lambda url, body, typ, timeout=60: gesendet.append((url.rsplit("/", 1)[1], body)) or 204
    basis = "https://discord.com/api/" + "webhooks/"
    try:
        os.environ["DISCORD_WEBHOOK_OPS"] = basis + "1/hand"
        os.environ["DISCORD_WEBHOOK_LOG"] = basis + "2/log"
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            bild = Path(td) / "seite-01.png"
            bild.write_bytes(b"\x89PNG\r\n")
            pngs = [bild] * 10
            os.environ["GITHUB_REF_NAME"] = "main"
            leise("t", [(bild, "image/png")], False, (pngs, ig_caption(p2, 2), []))
            ok("sonntag, freigabe und instagram-paket als von hand",
               [g[0] for g in gesendet] == ["hand", "hand"]
               and all(b"VON HAND" in g[1] for g in gesendet), [g[0] for g in gesendet])
            ok("paket traegt 10 seiten und die caption",
               gesendet[-1][1].count(b'name="files[') == 10 and b"edition 2, november 2026" in gesendet[-1][1])
            ok("freigabe nennt variable und veroeffentlichen=true",
               b"CHEAT_SHEET_LIVE" in gesendet[0][1] and b"veroeffentlichen=true" in gesendet[0][1])
            gesendet.clear()
            leise("t", [], True, (pngs, ig_caption(p2, 2), []))
            ok("scharf, info nach log, paket trotzdem von hand",
               [g[0] for g in gesendet] == ["log", "hand"], [g[0] for g in gesendet])
            gesendet.clear()
            os.environ["GITHUB_REF_NAME"] = "cheat/edition2"
            ok("anderer branch ist eine probe", probe_lauf())
            leise("t", [], False, (pngs, ig_caption(p2, 2), []))
            ok("probe, alles nach log, nichts nach moderator-only",
               [g[0] for g in gesendet] == ["log", "log"] and b"PROBE" in gesendet[0][1], [g[0] for g in gesendet])
            gesendet.clear()
            os.environ["GITHUB_REF_NAME"] = "main"
            leise("t", [], False, (pngs, ig_caption(p2, 2), ["seite 5, kontrast 5.8:1"]))
            ok("kontrast unter 7:1, kein paket, liste nach log",
               [g[0] for g in gesendet] == ["hand", "log"] and b"NICHT" in gesendet[-1][1], [g[0] for g in gesendet])
            # teaser (Ben, 01.11.2026): 4 seiten und 2 anzeigen in einer von-hand-nachricht
            gesendet.clear()
            leise("t", [], False, (pngs[:4], "cap", [], pngs[:2]))
            ok("teaser, 4 seiten und 2 anzeigen von hand",
               [g[0] for g in gesendet] == ["hand", "hand"]
               and gesendet[-1][1].count(b'name="files[') == 6 and b"TEASER" in gesendet[-1][1])
    finally:
        ops_melden._post = echt_post
        for k_, v_ in alt_env.items():
            if v_ is None:
                os.environ.pop(k_, None)
            else:
                os.environ[k_] = v_

    # zwei laeufe am 1., der cron meldet nicht doppelt
    alt_env = {k_: os.environ.get(k_) for k_ in ("GITHUB_EVENT_NAME", "GITHUB_REPOSITORY", "GITHUB_RUN_ID")}
    try:
        os.environ.update(GITHUB_EVENT_NAME="schedule", GITHUB_REPOSITORY="o/r", GITHUB_RUN_ID="9")

        def holer(url, schritt="success"):
            if "/jobs" in url:
                return {"jobs": [{"steps": [{"name": "bauen und melden", "conclusion": schritt}]}]}
            return {"workflow_runs": [{"id": 9, "head_branch": "main"}, {"id": 7, "head_branch": "main"}]}
        tag = dt.date(2026, 11, 1)
        ok("cron nach gruenem takt-lauf meldet nicht", schon_gemeldet(tag, holer) == 7)
        ok("cron nach uebersprungenem lauf meldet",
           schon_gemeldet(tag, lambda u: holer(u, "skipped")) is None)

        def kaputt(url):
            raise OSError("kein netz")
        ok("ohne abfrage wird gemeldet", schon_gemeldet(tag, kaputt) is None)
        os.environ["GITHUB_EVENT_NAME"] = "workflow_dispatch"
        ok("ein lauf von hand meldet immer", schon_gemeldet(tag, holer) is None)
    finally:
        for k_, v_ in alt_env.items():
            if v_ is None:
                os.environ.pop(k_, None)
            else:
                os.environ[k_] = v_

    # unbewegt: die wochenspanne zaehlt erst ab unserem ersten sonntag
    global _tg
    echt_tg = _tg

    class FalschTG:
        @staticmethod
        def m_kl_reihe(pfad, name, art):
            tage = [dt.date(2023, 8, 27) + dt.timedelta(days=7 * k) for k in range(170)]
            return {t.isoformat(): (14.0 if t.isoformat() < UNBEWEGT_SEIT else
                                    (51.0 if "1year" in pfad else 26.0)) for t in tage}
    _tg = lambda: FalschTG  # noqa: E731
    try:
        ub = z_unbewegt(dt.date(2026, 11, 1))
        ok("unbewegt-spanne erst ab 26.07.2026, nicht ab 2023",
           ub["wochen_von"] == UNBEWEGT_SEIT and ub["wochen_min"] == 51.0, ub)
    finally:
        _tg = echt_tg

    # boersen, die stunde vor mitternacht (Ben, 12.12.2026). die sechs stempel
    # aus der echten reihe, gelesen nach dem abbruch von lauf 13, davor ein
    # stempel kurz nach mitternacht je tag wie bis zum 29.11.
    import kaspalytics as _kl
    sechs = ["2026-11-30T00:00:01.398Z", "2026-11-30T23:59:57.437Z",
             "2026-12-05T00:00:01.300Z", "2026-12-05T23:59:57.786Z",
             "2026-12-07T00:00:00.398Z", "2026-12-07T23:59:58.432Z"]
    vorher = ["%sT00:00:05.000Z" % (dt.date(2026, 9, 1) + dt.timedelta(days=k)).isoformat()
              for k in range(90)]
    labels = vorher + sechs[:2] + ["2026-12-02T00:00:00.805Z", "2026-12-03T00:00:01.446Z",
                                   "2026-12-04T00:00:01.109Z"] + sechs[2:] + \
        ["2026-12-09T00:00:01.728Z", "2026-12-10T00:00:01.422Z", "2026-12-11T00:00:01.117Z",
         "2026-12-12T00:00:01.562Z"]
    wert = {lab: 3.7e9 - 1e6 * i for i, lab in enumerate(labels)}

    def reihe_mit(lesen):
        class BoersenTG:
            @staticmethod
            def m_kl_reihe(pfad, name, art):
                aus = {}
                for lab in labels:
                    aus[lesen(lab, art).isoformat()] = wert[lab]
                return aus

            @staticmethod
            def m_supply():
                return 27.9e9, 28.7e9

            @staticmethod
            def emission_am_tag(d):
                return 1.68e6
        return BoersenTG
    _tg = lambda: reihe_mit(_kl.stichtag)  # noqa: E731
    try:
        zb = z_boersen(dt.date(2026, 12, 12))
    finally:
        _tg = echt_tg
    _tg = lambda: reihe_mit(lambda lab, art: _kl.tag_von(lab))  # noqa: E731
    try:
        zalt = z_boersen(dt.date(2026, 12, 12))
    finally:
        _tg = echt_tg
    ok("boersen, der sonntag 06.12. ist der stichtag am 12.12.", zb["stichtag"] == "2026-12-06", zb["stichtag"])
    ok("boersen, 06.12. ist die messung 2026-12-05T23:59:57.786Z",
       zb["kas"] == wert["2026-12-05T23:59:57.786Z"], zb["kas"])
    ok("boersen, ohne regel endete die reihe am 29.11. (der abbruch von lauf 13)",
       zalt["stichtag"] == "2026-11-29")
    ok("boersen, die wochenpunkte bis 29.11. bleiben gleich",
       [x[:2] for x in zb["reihe"] if x[0] <= "2026-11-29"]
       == [x[:2] for x in zalt["reihe"] if x[0] <= "2026-11-29"][-len([x for x in zb["reihe"] if x[0] <= "2026-11-29"]):])
    ok("boersen, jeder wochenpunkt ein sonntag, keiner doppelt",
       all(dt.date.fromisoformat(x[0]).weekday() == 6 for x in zb["reihe"])
       and len({x[0] for x in zb["reihe"]}) == len(zb["reihe"]))
    ok("boersen, die zehn-tage-wache laesst den 06.12. am 12.12. durch",
       alter(zb["stichtag"], dt.date(2026, 12, 12)) == 6 <= FRIST_TAGE
       and alter(zalt["stichtag"], dt.date(2026, 12, 12)) == 13 > FRIST_TAGE)

    # zahl 1 aus der rangliste, rang 1 wechselt (Ben, 12.12.2026). keine echte
    # adresse im test: die proben-adressen tragen nur "kaspa:probe" plus nummer.
    import richlist_log as _rl
    import tempfile as _tf1
    jetzt1 = dt.datetime(2026, 12, 12, 14, tzinfo=dt.timezone.utc)
    ts1 = int((jetzt1 - dt.timedelta(hours=1)).timestamp() * 1000)

    def liste_mit(erste, betraege=None):
        betraege = betraege or [1591076403, 762709855, 711245534]
        adr = [erste] + ["kaspa:probe%d" % i for i in range(1, 200)]
        bt = betraege + [700000000 - i for i in range(len(betraege), 200)]
        return [{"rank": i, "address": adr[i], "amount": bt[i]} for i in range(200)]

    def tg_mit(konten):
        class ZTG:
            @staticmethod
            def m_balance(adr):
                return konten.get(adr, 0.0)

            @staticmethod
            def m_supply():
                return 27.857e9, 28.7e9
        return ZTG

    with _tf1.TemporaryDirectory() as td1:
        lg1 = Path(td1) / "log.json"
        lg1.write_text(json.dumps({"editionen": [{"n": 2, "monat": "2026-11", "stichtage": {"entityx": "2026-11-01"}}]}))
        lg2 = Path(td1) / "log2.json"
        lg2.write_text(json.dumps({"editionen": [{"n": 3, "monat": "2026-12", "stichtage": {"entityx": "2026-12-12"}}]}))
        konten = {"kaspa:probe-alt": 1585601886.59, "kaspa:probe-neu": 1591076403.2}

        def lauf(erste, names, log, heute=dt.date(2026, 12, 12), konto=None, quelle=None):
            _tg_alt = globals()["_tg"]
            globals()["_tg"] = lambda: tg_mit(konto or konten)
            try:
                return z_entityx(heute, rangliste=quelle or (lambda: (ts1, liste_mit(erste), names)),
                                 jetzt=jetzt1, log_pfad=log)
            finally:
                globals()["_tg"] = _tg_alt

        def abbruch(name, wort, *arg, **kw):
            try:
                lauf(*arg, **kw)
                ok(name, False, "kein abbruch")
            except Abbruch as exc:
                ok(name, wort in str(exc) and "kaspa:" not in str(exc), exc)

        # vorher: rang 1 ist die wallet mit dem etikett entity x
        z_vor = lauf("kaspa:probe-alt", {"kaspa:probe-alt": "Entity X"}, lg1,
                     konto={"kaspa:probe-alt": 1591076403.2})
        k_vor = karte_1(z_vor, 100.0 * z_vor["balance"] / z_vor["umlauf"], 18)
        ok("zahl 1, rang 1 mit etikett entity x heisst so, kein bruch",
           z_vor["etikett"] == "entity x" and z_vor["bruch"] is None
           and "explorers call it entity x" in k_vor["plain"], z_vor, k_vor)
        # rang 1 wechselt: eine andere adresse ohne etikett fuehrt die liste
        z_neu = lauf("kaspa:probe-neu", {"kaspa:probe-alt": "Entity X"}, lg1)
        k_neu = karte_1(z_neu, 100.0 * z_neu["balance"] / z_neu["umlauf"], 18)
        ok("zahl 1, rang 1 wechselt, wert und stichtag von der neuen adresse, umlauf im selben lauf",
           z_neu["balance"] == 1591076403.2 and z_neu["stichtag"] == z_neu["umlauf_stichtag"] == "2026-12-12"
           and z_neu["umlauf"] == 27.857e9 and z_neu["etikett"] is None, z_neu)
        ok("zahl 1, rang 1 wechselt, die karte nennt den bruch vom 12.12., nur gezaehltes",
           "until 12 dec 2026 this was the address labelled entity x" in k_neu["nerd"]
           and "its whole balance of 1,585,601,887 KAS went out of it in 7 transactions within one second"
           in k_neu["nerd"] and "1,585,601,888" not in k_neu["nerd"] and "8 transactions" not in k_neu["nerd"]
           and "a different address is rank 1" in k_neu["nerd"]
           and "does not continue the last edition" in k_neu["nerd"]
           and "entity x" not in k_neu["plain"], k_neu)
        ok("zahl 1, keine adresse in ergebnis und karte",
           "kaspa:" not in json.dumps(z_neu) + json.dumps(k_neu) + json.dumps(z_vor) + json.dumps(k_vor))
        ok("zahl 1, karte ohne doppelpunkt, gedankenstrich, pfeil",
           not re.search(r"[:\u2013\u2014\u2192]| - ", k_neu["plain"] + k_neu["nerd"] + k_neu["signal"]), k_neu)
        # in der ausgabe danach (vorausgabe schon mit neuer wallet) kein bruch mehr
        z_jan = lauf("kaspa:probe-neu", {}, lg2, heute=dt.date(2027, 1, 1))
        ok("zahl 1, januar-ausgabe ohne bruchzeile", z_jan["bruch"] is None
           and "does not continue" not in karte_1(z_jan, 5.7, 18)["nerd"], z_jan)
        # anhalten
        # rang 1 mit boersen-etikett wird seit 02.01.2027 uebersprungen, nicht mehr angehalten
        z_b = lauf("kaspa:probe-neu", {"kaspa:probe-neu": "Bitget"}, lg1,
                   konto={"kaspa:probe1": 762709855.0})
        ok("zahl 1, rang 1 mit boersen-etikett wird uebersprungen, rang 2 zaehlt",
           z_b["rang"] == 2 and z_b["balance"] == 762709855.0 and z_b["regel"], z_b)

        # januar 2027 (Ben, 02.01.2027): rang 1 ein verwahrer, rang 2 bis 5 boersen, rang 6 ohne etikett
        bt_jan = [1591076437, 762797620, 740872239, 688021548, 674898517, 615527852, 592902415]
        nm_jan = {"kaspa:probe-neu": "unlost.money", "kaspa:probe1": "Gate.io", "kaspa:probe2": "Kraken",
                  "kaspa:probe3": "Kraken", "kaspa:probe4": "Bybit"}
        q_jan = lambda: (ts1, liste_mit("kaspa:probe-neu", bt_jan), nm_jan)        # noqa: E731
        z_v = lauf("kaspa:probe-neu", nm_jan, lg2, heute=dt.date(2027, 1, 4),
                   konto={"kaspa:probe5": 615527852.4}, quelle=q_jan)
        k_v = karte_1(z_v, 100.0 * z_v["balance"] / z_v["umlauf"], round(z_v["umlauf"] / z_v["balance"]))
        ok("zahl 1, verwahrer und boersen uebersprungen, die groesste adresse ohne solches etikett",
           z_v["rang"] == 6 and z_v["balance"] == 615527852.4 and z_v["etikett"] is None and z_v["regel"], z_v)
        ok("zahl 1, die karte sagt die regel in einem satz",
           "the biggest wallet without an exchange, pool, bridge or custodian label holds about one in every"
           in k_v["plain"] and "rank 6 of the 10,000 largest addresses on 4 jan 2027" in k_v["plain"]
           and k_v["plain"].count(". ") == 0 and k_v["plain"].endswith("."), k_v["plain"])
        ok("zahl 1, bruch zur dezember-ausgabe in einer zeile mit datum",
           z_v["bruch"] == {"art": "regel", "tag": "2026-12-12"}
           and k_v["nerd"] == ("the last edition counted rank 1 of the list on 12 dec 2026. this edition leaves "
                               "out addresses with an exchange, pool, bridge or custodian label, so this number "
                               "does not continue it."), k_v["nerd"])
        ok("zahl 1, kein name des verwahrers, keine adresse, keine textzeichen",
           not any(w in json.dumps(z_v) + json.dumps(k_v) for w in ("unlost", "kaspa:", "Gate", "Kraken", "Bybit"))
           and not re.search(r"[:\u2013\u2014\u2192]| - ", k_v["plain"] + k_v["nerd"] + k_v["signal"]), k_v)
        import content_wache as _cw
        for n_ in (18, 45, 60):
            g_ = g_coins(n_)
            ys = [float(y) + float(rr) for y, rr in re.findall(r'cy="([\d.]+)" r="([\d.]+)"', g_)]
            ok("muenzbild %d, alle muenzen ueber der bildzeile und im bild" % n_,
               g_.count("<circle") == n_ + 1 and max(ys) < 262, max(ys))
        p_jan = _json(PROBE_FEST)
        p_jan["stand"] = "2027-01-04"
        p_jan["zahlen"]["entityx"] = z_v
        ok("deckblatt nennt den gezaehlten rang, nicht rang 1", uebersicht(p_jan, karten(p_jan))[0][1]
           == "rank 6, counted · 4 jan", uebersicht(p_jan, karten(p_jan))[0])
        ok("pdf und teaser ohne namen des verwahrers", "unlost" not in html(p_jan, 4, fonts="").lower()
           and not any("unlost" in h.lower() for _, _, _, h in teaser_seiten(p_jan, 4)))
        ok("zahl 1, karte besteht die textregeln", not any(
            _cw.text_verstoesse(t) for t in (k_v["plain"], k_v["nerd"], k_v["signal"])),
           [_cw.text_verstoesse(t) for t in (k_v["plain"], k_v["nerd"], k_v["signal"])])
        lg3 = Path(td1) / "log3.json"
        lg3.write_text(json.dumps({"editionen": [{"n": 4, "monat": "2027-01", "stichtage": {"entityx": "2027-01-04"}}]}))
        z_f = lauf("kaspa:probe-neu", nm_jan, lg3, heute=dt.date(2027, 2, 1),
                   konto={"kaspa:probe5": 615527852.4}, quelle=q_jan)
        k_f = karte_1(z_f, 2.2, 45)
        ok("zahl 1, februar ohne bruchzeile, regel bleibt", z_f["bruch"] is None and z_f["rang"] == 6
           and "does not continue" not in k_f["nerd"] and "leave out labelled exchanges" in k_f["nerd"], k_f)
        abbruch("zahl 1, unbekanntes etikett vor der ersten passenden adresse haelt an, mit rang",
                "rang 2 traegt bei der quelle das etikett", "kaspa:probe-neu", {}, lg2,
                heute=dt.date(2027, 1, 4), quelle=lambda: (ts1, liste_mit("kaspa:probe-neu", bt_jan),
                                                          {"kaspa:probe-neu": "unlost.money",
                                                           "kaspa:probe1": "Neues Etikett"}))
        abbruch("zahl 1, nur boersen unter den ersten 50, abbruch", "keine ohne",
                "kaspa:probe-neu", {}, lg2, heute=dt.date(2027, 1, 4),
                quelle=lambda: (ts1, liste_mit("kaspa:probe-neu"),
                                dict([("kaspa:probe-neu", "Kraken")] + [("kaspa:probe%d" % i, "Kraken")
                                                                        for i in range(1, 60)])))
        abbruch("zahl 1, rang 1 mit unbekanntem etikett haelt an", "kategorie unbekannt",
                "kaspa:probe-neu", {"kaspa:probe-neu": "Neues Etikett"}, lg1)

        def kaputt():
            raise _rl.Abbruch("/addresses/top antwortet 503, der endpunkt ist auf der gegenseite abgeschaltet")
        abbruch("zahl 1, rangliste nicht lesbar bricht sauber ab", "rangliste nicht lesbar",
                "kaspa:probe-neu", {}, lg1, quelle=kaputt)
        abbruch("zahl 1, alte rangliste bricht ab", "aelter als",
                "kaspa:probe-neu", {}, lg1,
                quelle=lambda: (ts1 - 3 * 86400000, liste_mit("kaspa:probe-neu"), {}))
        abbruch("zahl 1, kontostand 0 bricht sauber ab, keine division durch null", "kontostand von rang 1 ist 0",
                "kaspa:probe-neu", {}, lg1, konto={"kaspa:probe-neu": 0.0})
        abbruch("zahl 1, einheit passt nicht, abbruch", "abweichung",
                "kaspa:probe-neu", {}, lg1, konto={"kaspa:probe-neu": 15.9})
        abbruch("zahl 1, live unter rang 2, abbruch", "weniger als rang 2",
                "kaspa:probe-neu", {}, lg1, quelle=lambda: (ts1, liste_mit(
                    "kaspa:probe-neu", [700000000, 699000000, 698000000]), {}),
                konto={"kaspa:probe-neu": 698500000.0})

    # umlauf je tag, zurueckgerechnet (28.10.2026)
    jetzt = dt.datetime(2026, 10, 28, 6, tzinfo=dt.timezone.utc)
    u = umlauf_je_tag(["2026-10-25", "2026-10-26", "2026-10-27"], jetzt, 26_000_000_000.0,
                      lambda d: 100.0)
    ok("umlauf am ende des vortags ohne die emission von heute frueh",
       abs(u["2026-10-27"] - (26e9 - 25.0)) < 1e-6, u)
    ok("je tag weiter zurueck eine tagesemission weniger",
       abs(u["2026-10-25"] - (26e9 - 225.0)) < 1e-6 and abs(u["2026-10-26"] - (26e9 - 125.0)) < 1e-6, u)
    ok("ohne tage nichts", umlauf_je_tag([], jetzt, 1.0, lambda d: 0.0) == {})

    # die ausgabe-nummer
    lg = {"editionen": [{"n": 1, "monat": "2026-10"}]}
    ok("der naechste monat zaehlt hoch", naechste_edition(lg, "2026-11") == 2)
    ok("derselbe monat behaelt seine nummer", naechste_edition(lg, "2026-10") == 1)
    ok("ohne log faengt es bei eins an", naechste_edition({}, "2026-10") == 1)

    # monatslauf (Ben, 02.01.2027): veroeffentlicht nur mit scharf, nachholen nur einmal
    utc = dt.timezone.utc
    t1 = dt.datetime(2027, 2, 1, 8, 0, tzinfo=utc)              # 09:00 berlin am 1.2.
    leer = {"editionen": [{"n": 4, "monat": "2027-01", "gebaut_utc": "2027-01-04T10:00:00+00:00"}]}
    mit_feb = {"editionen": leer["editionen"] + [{"n": 5, "monat": "2027-02",
                                                   "gebaut_utc": "2027-02-01T08:03:00+00:00"}]}
    ok("takt am 1. mit scharf veroeffentlicht", monatslauf("workflow_dispatch", "takt", False, "scharf", t1, leer)
       == {"dran": True, "scharf": True, "grund": "takt am 1., noch keine ausgabe fuer 2027-02"})
    ok("takt am 1. ohne scharf baut nur", monatslauf("workflow_dispatch", "takt", False, "", t1, leer)["scharf"]
       is False and monatslauf("workflow_dispatch", "takt", False, "trocken", t1, leer)["dran"] is True)
    ok("takt am 2. (nachgeholt von c2) baut nur", monatslauf(
        "workflow_dispatch", "takt", False, "scharf", t1 + dt.timedelta(days=1), leer)["scharf"] is False)
    ok("ersatz-cron am 1. 17:18 berlin holt nach, wenn der monat leer ist",
       monatslauf("schedule", "", False, "scharf", dt.datetime(2027, 2, 1, 16, 18, tzinfo=utc), leer)
       == {"dran": True, "scharf": True, "grund": "ersatzlauf am 1., noch keine ausgabe fuer 2027-02"})
    ok("ersatz-cron ohne scharf baut nur", monatslauf(
        "schedule", "", False, "", dt.datetime(2027, 2, 1, 16, 18, tzinfo=utc), leer)["scharf"] is False)
    e2 = monatslauf("schedule", "", False, "scharf", dt.datetime(2027, 2, 1, 16, 18, tzinfo=utc), mit_feb)
    ok("nachholen nur einmal, ersatz-cron nach der ausgabe endet still", e2["dran"] is False
       and "steht schon" in e2["grund"], e2)
    ok("ersatz-cron am 2. 00:30 berlin endet still", monatslauf(
        "schedule", "", False, "scharf", dt.datetime(2027, 2, 1, 23, 30, tzinfo=utc), leer)["dran"] is False)
    ok("23:59 berlin am 1. holt noch nach", monatslauf(
        "schedule", "", False, "scharf", dt.datetime(2027, 2, 1, 22, 59, tzinfo=utc), leer)["scharf"] is True)
    e3 = monatslauf("workflow_dispatch", "hand", True, "scharf", dt.datetime(2027, 2, 1, 15, 0, tzinfo=utc), mit_feb)
    ok("zweite ausgabe am selben tag auch von hand nicht", e3["scharf"] is False and "heute schon" in e3["grund"], e3)
    ok("von hand am 4.1. mit veroeffentlichen und scharf", monatslauf(
        "workflow_dispatch", "hand", True, "scharf", dt.datetime(2027, 1, 4, 9, 0, tzinfo=utc),
        {"editionen": [{"n": 3, "monat": "2026-12", "gebaut_utc": "2026-12-12T13:00:00+00:00"}]})["scharf"] is True)
    ok("von hand ohne veroeffentlichen oder ohne scharf nie", not monatslauf(
        "workflow_dispatch", "hand", False, "scharf", t1, leer)["scharf"]
       and not monatslauf("workflow_dispatch", "hand", True, "", t1, leer)["scharf"])
    ok("probe veroeffentlicht nie", not monatslauf("workflow_dispatch", "hand", True, "scharf", t1, leer,
                                                   probe=True)["scharf"])
    import tempfile as _tf2
    with _tf2.TemporaryDirectory() as td:
        try:
            festschreiben({"stand": "2027-02-01"}, 5, Path(td) / "x.pdf", log=mit_feb, pfad=Path(td) / "l.json",
                          jetzt=dt.datetime(2027, 2, 1, 19, 0, tzinfo=utc))
            ok("festschreiben verweigert die zweite ausgabe am selben tag", False)
        except Abbruch as exc:
            ok("festschreiben verweigert die zweite ausgabe am selben tag", "heute schon" in str(exc))

    print("%d fehler" % len(fehler))
    return 1 if fehler else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Abbruch as exc:
        print("ABBRUCH %s" % exc)
        sys.exit(2)
