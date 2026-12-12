#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""richlist_log.py, der woechentliche Schnappschuss der Rangliste.

STUFE 1, die Uhr starten. Ab dem 24.09.2026 wird jede Woche einmal
festgehalten, wer wie viel haelt und welche Adressen ein Label tragen.
Veroeffentlicht wird davon nichts: kein Post, keine Seite, kein Eintrag im
Dashboard. Die Reihe soll erst lang werden, bevor jemand sie liest.

    GET https://api.kaspa.org/addresses/top     die rangliste
    GET https://api.kaspa.org/addresses/names   das label-verzeichnis
    GET https://api.kaspa.org/info/coinsupply   circ_supply, dieselbe
                                                quelle wie dashboard_weekly

DIE ZWEI ERSTEN SIND EXPERIMENTELL
Beide sind ausdruecklich als "EXPECT BREAKING CHANGES" markiert und lassen
sich auf der Gegenseite per Umgebungsvariable abschalten, dann antworten
sie mit http 503. Deshalb gilt hier Bot-Regel 10 ohne Ausnahme: jede
Antwort faellt durch eine Formpruefung und ein Plausibilitaetsfenster, und
wenn irgendetwas nicht passt, bricht der Lauf ab und schreibt NICHTS. Eine
Luecke im Log ist ehrlich, eine falsche Zeile nicht.

DIE EINHEIT, GEMESSEN UND NICHT ANGENOMMEN
Am 24.09.2026 im Runner nachgesehen (Lauf 36016758837):

    /addresses/top      rang 0 "amount": 1524392806
    /addresses/{adr}/balance        152439280677607262

Die Rangliste nennt ganze KAS, abgeschnitten, der Kontostand nennt Sompi.
Dieselbe API, zwei Einheiten. Wer eine davon voraussetzt, liegt bei der
anderen um den Faktor hundert Millionen daneben. Deshalb wird Rang 0 jede
Woche gegen seinen eigenen Kontostand gestellt, gelesen ueber den stabilen
/balance-Endpunkt. Weicht er um mehr als ein Prozent ab, bricht der Lauf
ab. Passt er nur, wenn man durch 1e8 teilt, hat die Quelle ihre Einheit
gewechselt, und auch dann bricht er ab und sagt genau das.

Bis zum 12.12.2026 war der Anker Entity X auf Rang 0. An dem Tag ging ihr
Kontostand auf 0 KAS, Rang 0 wechselte, und der Lauf haette am 13.12.
abgebrochen. Seitdem prueft er Rang 0 gegen dessen eigenen Kontostand,
wie Zahl 1 im Cheat Sheet (Ben, 12.12.2026). Keine Meldung, keine
Abbruchzeile und keine neue Zeile im Log nennt dabei eine Adresse; die
Zeile traegt nur das Label von Rang 0, falls es eines gibt.

WO DIE ROHDATEN LIEGEN
Die Rangliste hat 10.000 Eintraege und ist 1,1 MB gross. In einer einzigen
Logdatei, die jede Woche neu geschrieben wird, wuerde das Repo quadratisch
wachsen: Woche n schreibt n MB, nach einem Jahr laegen weit ueber ein
Gigabyte an Versionen in der Historie. Deshalb:

    data/richlist-log.json                  eine zeile je woche, klein
    data/richlist/JJJJ-MM-TT.top.json.gz    die rangliste, byte fuer byte
    data/richlist/JJJJ-MM-TT.names.json     das verzeichnis, labels mit vorwurf maskiert

Jede Zeile nennt beide Dateien und ihre sha256. Entpackt ergibt die
.gz-Datei exakt die Antwort der API (top_sha256 ueber diese Bytes).

LABELS MIT VORWURF (Ben, 07.10.2026)
Das Repo ist oeffentlich. Ein Label, das einen Vorwurf enthaelt (Muster
VORWURF unten, etwa "Scam" oder "Laundering"), wird vor dem Ablegen ersetzt
und erscheint weder in der Datei noch im Log des Laufs. Die Methode:

    1. die API-Antwort als JSON lesen
    2. jedes "name", auf das VORWURF passt, ersetzen durch
       "sha256:" + sha256(name als utf-8).hexdigest()
    3. kompakt zurueckschreiben, json.dumps(..., ensure_ascii=False,
       separators=(",", ":")), utf-8. Genau so liefert die API ihre Antwort,
       ohne Treffer ist die Datei also byte fuer byte die Antwort.

Getrennt dokumentiert stehen in der Zeile:
    names_sha256_api, names_bytes_api      ueber die unveraenderte API-Antwort
    names_sha256_datei, names_bytes_datei  ueber die abgelegte, maskierte Datei
    names_maskiert                         wie viele eintraege ersetzt sind
Wer die Antwort der API zu einem spaeteren Zeitpunkt selbst holt, kann sie
mit names_sha256_api vergleichen, ohne dass der Klartext hier liegen muss.
Die Zeilen vom 27.09. und 04.10.2026 wurden am 07.10.2026 mit
--maskiere-bestand nachtraeglich so umgestellt; ihr alter names_sha256 steht
jetzt als names_sha256_api da. Die Git-Historie davor ist nicht umgeschrieben.

EINE ZEILE JE WOCHE
Schluessel ist die ISO-Woche. Laeuft der Job in derselben Woche zweimal,
etwa von Hand am Donnerstag und planmaessig am Sonntag, ersetzt der
spaetere Lauf den frueheren, und die ersetzten Rohdateien verschwinden
mit. Die Zeile nennt dann, wessen Stelle sie eingenommen hat.

    python3 scripts/richlist_log.py             holen, pruefen, schreiben
    python3 scripts/richlist_log.py --trocken   holen, pruefen, nichts schreiben
    python3 scripts/richlist_log.py --selftest  ohne netz
    python3 scripts/richlist_log.py --maskiere-bestand   vorhandene names-dateien maskieren
"""

import argparse
import datetime as dt
import gzip
import hashlib
import json
import os
import re
import sys
import tempfile
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
LOG = os.path.join(REPO, "data", "richlist-log.json")
ROH_ORDNER = os.path.join(REPO, "data", "richlist")

API = "https://api.kaspa.org"
PFAD_TOP = "/addresses/top"
PFAD_NAMES = "/addresses/names"
# dasselbe muster wie in scripts/kohorte.py
VORWURF = re.compile(r"scam|launder|fraud|hack|exploit|stolen|theft|phish|ponzi", re.I)
PFAD_SUPPLY = "/info/coinsupply"
PFAD_BAL = "/addresses/%s/balance"     # kontostand von rang 0, in sompi

SOMPI = 100_000_000
TIMEOUT = 60
VERSUCHE = 3

# Bot-Regel 10, die fenster. Beobachtet am 24.09.2026 in klammern.
FENSTER_RANGLISTE = (100, 100_000)       # (10.000 eintraege)
FENSTER_NAMES = (1, 10_000)              # (138 labels)
FENSTER_UMLAUF_KAS = (2.0e10, 2.9e10)    # (27.718.894.232, max 28.704.035.605)
TOLERANZ_EINHEIT = 0.01                  # rang 0 gegen seinen kontostand, ein prozent
MAX_ALTER_TAGE = 8                       # zeitstempel der rangliste
MAX_ZUKUNFT_STUNDEN = 1


class Abbruch(Exception):
    """Etwas passt nicht. Der Lauf schreibt dann nichts."""


# ------------------------------------------------------------------ holen

def hole_roh(pfad):
    """Rohe Bytes einer Antwort. Drei Versuche, dann ehrlich scheitern.
    503 heisst: die Gegenseite hat den Endpunkt abgeschaltet. Das wird
    beim Namen genannt und nicht wiederholt."""
    url = API + pfad
    letzter = None
    for _ in range(VERSUCHE):
        try:
            req = urllib.request.Request(url, headers={
                "Accept": "application/json",
                "User-Agent": "kaspa-pulse-bot (+https://kaspapulse.com)",
            })
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 503:
                raise Abbruch("%s antwortet 503, der endpunkt ist auf der "
                              "gegenseite abgeschaltet" % pfad)
            letzter = "http %s" % e.code
        except Exception as exc:      # noqa: BLE001
            letzter = exc
    raise Abbruch("%s nicht erreichbar, %s" % (pfad, letzter))


def als_json(roh, pfad):
    try:
        return json.loads(roh.decode("utf-8"))
    except Exception as exc:          # noqa: BLE001
        raise Abbruch("%s liefert kein JSON, %s" % (pfad, exc))


# ------------------------------------------------------------------ pruefen

def pruefe_rangliste(d):
    """Die Form der Rangliste, wie sie am 24.09.2026 war:

        [ {"timestamp": <ms>, "ranking": [ {"rank": 0, "address": "kaspa:...",
                                            "amount": <ganze KAS>}, ... ]} ]

    Weicht die Form ab, ist das eine Formaenderung auf der Gegenseite, und
    dann wird nicht geraten, wie sie gemeint sein koennte."""
    if not isinstance(d, list) or len(d) != 1 or not isinstance(d[0], dict):
        raise Abbruch("rangliste hat nicht mehr die form [ {timestamp, ranking} ]")
    kopf = d[0]
    if "timestamp" not in kopf or "ranking" not in kopf:
        raise Abbruch("rangliste ohne timestamp oder ranking, schluessel sind %s"
                      % sorted(kopf))
    ts, liste = kopf["timestamp"], kopf["ranking"]
    if not isinstance(ts, int):
        raise Abbruch("timestamp ist keine ganze zahl, sondern %s" % type(ts).__name__)
    if not isinstance(liste, list):
        raise Abbruch("ranking ist keine liste")
    lo, hi = FENSTER_RANGLISTE
    if not lo <= len(liste) <= hi:
        raise Abbruch("rangliste hat %d eintraege, erwartet %d bis %d"
                      % (len(liste), lo, hi))
    vorher = None
    for i, e in enumerate(liste):
        if not isinstance(e, dict):
            raise Abbruch("eintrag %d ist kein objekt" % i)
        if e.get("rank") != i:
            raise Abbruch("eintrag %d traegt rank %r" % (i, e.get("rank")))
        adr, betrag = e.get("address"), e.get("amount")
        if not isinstance(adr, str) or not adr.startswith("kaspa:"):
            raise Abbruch("eintrag %d hat keine kaspa-adresse" % i)
        if not isinstance(betrag, int) or betrag < 0:
            raise Abbruch("eintrag %d hat keinen betrag als ganze zahl >= 0" % i)
        if vorher is not None and betrag > vorher:
            raise Abbruch("rangliste nicht absteigend, rang %d haelt mehr als rang %d"
                          % (i, i - 1))
        vorher = betrag
    return ts, liste


def pruefe_names(d):
    if not isinstance(d, list):
        raise Abbruch("label-verzeichnis ist keine liste")
    lo, hi = FENSTER_NAMES
    if not lo <= len(d) <= hi:
        raise Abbruch("label-verzeichnis hat %d eintraege, erwartet %d bis %d"
                      % (len(d), lo, hi))
    zuordnung = {}
    for i, e in enumerate(d):
        if not isinstance(e, dict):
            raise Abbruch("label %d ist kein objekt" % i)
        adr, name = e.get("address"), e.get("name")
        if not isinstance(adr, str) or not adr.startswith("kaspa:"):
            raise Abbruch("label %d hat keine kaspa-adresse" % i)
        if not isinstance(name, str) or not name.strip():
            raise Abbruch("label %d hat keinen namen" % i)
        zuordnung[adr] = name
    return zuordnung


def pruefe_umlauf(d):
    try:
        sompi = int(d["circulatingSupply"])
    except Exception as exc:          # noqa: BLE001
        raise Abbruch("coinsupply ohne circulatingSupply, %s" % exc)
    kas = sompi / SOMPI
    lo, hi = FENSTER_UMLAUF_KAS
    if not lo <= kas <= hi:
        raise Abbruch("circ_supply %.0f KAS liegt ausserhalb %.2g bis %.2g" % (kas, lo, hi))
    return sompi, kas


def pruefe_einheit(liste, referenz_kas):
    """Der Betrag von Rang 0 muss auf ein Prozent an seinem eigenen
    Kontostand liegen. Die Richtung des Fehlers wird benannt: passt der
    Betrag erst nach Division durch 1e8, stehen die Betraege jetzt in Sompi,
    und das ist eine Einheitenaenderung, keine Rundung. Keine Adresse in
    der Meldung."""
    betrag = liste[0]["amount"]
    if not referenz_kas > 0:
        raise Abbruch("rang 0 hat laut /balance einen kontostand von %s KAS" % referenz_kas)
    abw = betrag / referenz_kas - 1
    if abs(abw) <= TOLERANZ_EINHEIT:
        return abw
    if abs(betrag / SOMPI / referenz_kas - 1) <= TOLERANZ_EINHEIT:
        raise Abbruch("einheit gewechselt: rang 0 passt erst durch 1e8 geteilt. "
                      "die rangliste nennt jetzt sompi statt KAS")
    raise Abbruch("rang 0 haelt laut rangliste %d, sein kontostand steht bei %.0f KAS, "
                  "abweichung %+.2f%%, erlaubt sind %.0f%%" % (betrag, referenz_kas, abw * 100,
                                                             TOLERANZ_EINHEIT * 100))


def pruefe_zeit(ts_ms, jetzt):
    t = dt.datetime.fromtimestamp(ts_ms / 1000, dt.timezone.utc)
    if t > jetzt + dt.timedelta(hours=MAX_ZUKUNFT_STUNDEN):
        raise Abbruch("zeitstempel %s liegt in der zukunft" % t.isoformat())
    if t < jetzt - dt.timedelta(days=MAX_ALTER_TAGE):
        raise Abbruch("zeitstempel %s ist aelter als %d tage, die rangliste "
                      "wird nicht mehr nachgefuehrt" % (t.isoformat(), MAX_ALTER_TAGE))
    return t


def referenz(holer, adresse):
    """Der Kontostand von Rang 0, live ueber /balance (Sompi). Faellt der
    aus, bricht der Lauf ab: einen gespeicherten Stand gibt es nur fuer
    Entity X, und die ist seit dem 12.12.2026 nicht mehr Rang 0. Die
    Adresse wird in jeder Meldung durch "{rang 0}" ersetzt."""
    pfad = PFAD_BAL % adresse
    try:
        d = als_json(holer(pfad), pfad)
        if d.get("address") != adresse:
            raise Abbruch("balance-antwort fuer eine andere adresse")
        return int(d["balance"]) / SOMPI, "live /addresses/{rang 0}/balance"
    except Exception as exc:          # noqa: BLE001
        raise Abbruch("kontostand von rang 0 nicht abrufbar, %s"
                      % str(exc).replace(adresse, "{rang 0}"))


# ------------------------------------------------------------------ bauen

def maske(name):
    """Ein label mit vorwurf wird zu seinem hash, alle anderen bleiben."""
    if VORWURF.search(name or ""):
        return "sha256:" + hashlib.sha256(name.encode("utf-8")).hexdigest()
    return name


def maskiere_names(roh):
    """(bytes fuer die datei, anzahl ersetzt). Ohne treffer die rohen bytes."""
    d = json.loads(roh.decode("utf-8"))
    n = 0
    for e in d:
        m = maske(e.get("name"))
        if m != e.get("name"):
            e["name"] = m
            n += 1
    if not n:
        return roh, 0
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode("utf-8"), n


def schnappschuss(holer=None, jetzt=None):
    """Alles holen und pruefen. Gibt (zeile, roh_top, roh_names) zurueck
    oder wirft Abbruch. Geschrieben wird hier nichts."""
    holer = holer or hole_roh
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc).replace(microsecond=0)

    roh_top = holer(PFAD_TOP)
    ts_ms, liste = pruefe_rangliste(als_json(roh_top, PFAD_TOP))
    roh_names_api = holer(PFAD_NAMES)
    labels = {a: maske(n) for a, n in pruefe_names(als_json(roh_names_api, PFAD_NAMES)).items()}
    roh_names, maskiert = maskiere_names(roh_names_api)
    umlauf_sompi, umlauf_kas = pruefe_umlauf(als_json(holer(PFAD_SUPPLY), PFAD_SUPPLY))
    ref_kas, ref_quelle = referenz(holer, liste[0]["address"])
    abw = pruefe_einheit(liste, ref_kas)
    t = pruefe_zeit(ts_ms, jetzt)

    summe = sum(e["amount"] for e in liste)
    if summe > umlauf_kas * 1.001:
        raise Abbruch("die rangliste haelt %.0f KAS, mehr als im umlauf sind (%.0f)"
                      % (summe, umlauf_kas))

    mit_label = sum(1 for e in liste if e["address"] in labels)
    iso = t.isocalendar()
    datum = t.date().isoformat()
    zeile = {
        "woche": "%d-W%02d" % (iso[0], iso[1]),
        "datum": datum,
        "timestamp": ts_ms,
        "timestamp_utc": t.isoformat(),
        "abgerufen_utc": jetzt.isoformat(),
        "adressen": len(liste),
        "mit_label": mit_label,
        "labels_im_verzeichnis": len(labels),
        "summe_rangliste_kas": summe,
        "circ_supply_kas": round(umlauf_kas),
        "circ_supply_sompi": str(umlauf_sompi),
        "anteil_rangliste_pct": round(100.0 * summe / umlauf_kas, 4),
        "einheit": "ganze KAS, abgeschnitten",
        "einheitspruefung": {
            # seit 12.12.2026 ohne adresse, nur das label von rang 0 (oder null)
            "rang0_label": labels.get(liste[0]["address"]),
            "rang0_betrag": liste[0]["amount"],
            "referenz_kas": round(ref_kas, 2),
            "referenz_quelle": ref_quelle,
            # die abweichung in KAS ist lesbarer als in prozent: am 24.09.
            # waren es -0,78 KAS, genau die nachkommastelle, die die
            # rangliste abschneidet. in prozent waere das -0,00000005.
            "abweichung_kas": round(liste[0]["amount"] - ref_kas, 2),
            "abweichung_pct": round(abw * 100, 6) + 0.0 if abs(abw) >= 5e-9 else 0.0,
            "toleranz_pct": TOLERANZ_EINHEIT * 100,
        },
        "roh": {
            "top": "data/richlist/%s.top.json.gz" % datum,
            "names": "data/richlist/%s.names.json" % datum,
            "top_bytes": len(roh_top),
            "top_sha256": hashlib.sha256(roh_top).hexdigest(),
            "names_bytes_api": len(roh_names_api),
            "names_sha256_api": hashlib.sha256(roh_names_api).hexdigest(),
            "names_bytes_datei": len(roh_names),
            "names_sha256_datei": hashlib.sha256(roh_names).hexdigest(),
            "names_maskiert": maskiert,
        },
    }
    return zeile, roh_top, roh_names, liste, labels


def lade(pfad):
    if not os.path.exists(pfad):
        return {"wochen": []}
    with open(pfad, encoding="utf-8") as fh:
        return json.load(fh)


HINWEIS = ("stufe 1, nur archiv. nichts davon ist veroeffentlicht. "
           "die rangliste nennt ganze KAS, abgeschnitten; der "
           "kontostand-endpunkt nennt sompi. rohdaten liegen je woche "
           "unter data/richlist/, die rangliste byte fuer byte, im verzeichnis "
           "sind labels mit vorwurf durch ihren sha256 ersetzt. sha256 der "
           "api-antwort und der datei getrennt in der zeile, methode im kopf "
           "von scripts/richlist_log.py.")


def maskiere_bestand(log_pfad=LOG, repo=REPO):
    """Einmalig fuer die zeilen vor dem 07.10.2026: die names-datei gegen
    ihren alten sha256 pruefen (sie ist dann genau die api-antwort),
    maskieren, beide hashes getrennt eintragen. Wiederholbar: zeilen mit
    names_sha256_api werden nicht noch einmal angefasst."""
    log = lade(log_pfad)
    geaendert = []
    for w in log.get("wochen", []):
        r = w["roh"]
        if "names_sha256_api" in r:
            continue
        p = os.path.join(repo, r["names"])
        with open(p, "rb") as fh:
            roh = fh.read()
        if hashlib.sha256(roh).hexdigest() != r["names_sha256"]:
            raise Abbruch("%s: die names-datei ist nicht mehr die api-antwort, nichts geaendert" % w["datum"])
        datei, n = maskiere_names(roh)
        neu = {}
        for k, v in r.items():
            if k == "names_bytes":
                neu["names_bytes_api"] = v
            elif k == "names_sha256":
                neu["names_sha256_api"] = v
                neu["names_bytes_datei"] = len(datei)
                neu["names_sha256_datei"] = hashlib.sha256(datei).hexdigest()
                neu["names_maskiert"] = n
            else:
                neu[k] = v
        w["roh"] = neu
        with open(p, "wb") as fh:
            fh.write(datei)
        geaendert.append((w["datum"], n))
    if geaendert:
        log["hinweis"] = HINWEIS
        with open(log_pfad, "w", encoding="utf-8") as fh:
            json.dump(log, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
    return geaendert


def eintragen(zeile, roh_top, roh_names, log_pfad=LOG, repo=REPO):
    """Die Zeile ins Log, die Rohdaten daneben. Eine Zeile je ISO-Woche; ein
    spaeterer Lauf derselben Woche ersetzt den frueheren samt Rohdateien."""
    log = lade(log_pfad)
    wochen = log.get("wochen", [])
    alt = next((w for w in wochen if w["woche"] == zeile["woche"]), None)
    if alt is not None:
        zeile["ersetzt"] = alt["abgerufen_utc"]
        for k in ("top", "names"):
            p = os.path.join(repo, alt["roh"][k])
            if alt["roh"][k] != zeile["roh"][k] and os.path.exists(p):
                os.remove(p)
        wochen = [w for w in wochen if w["woche"] != zeile["woche"]]
    wochen.append(zeile)
    wochen.sort(key=lambda w: w["woche"])

    os.makedirs(os.path.join(repo, "data", "richlist"), exist_ok=True)
    # mtime=0, damit dieselben bytes dieselbe datei ergeben
    with open(os.path.join(repo, zeile["roh"]["top"]), "wb") as fh:
        fh.write(gzip.compress(roh_top, compresslevel=9, mtime=0))
    with open(os.path.join(repo, zeile["roh"]["names"]), "wb") as fh:
        fh.write(roh_names)

    log["quelle"] = "api.kaspa.org, experimentell"
    log["endpunkte"] = {"top": API + PFAD_TOP, "names": API + PFAD_NAMES,
                        "circ_supply": API + PFAD_SUPPLY,
                        "referenz_rang0": API + PFAD_BAL % "{rang 0}"}
    log["hinweis"] = HINWEIS
    log["wochen"] = wochen
    os.makedirs(os.path.dirname(log_pfad), exist_ok=True)
    with open(log_pfad, "w", encoding="utf-8") as fh:
        json.dump(log, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    return alt is not None


# ------------------------------------------------------------------ selftest

EX_SOMPI_2409 = 152439280677607262          # /balance am 24.09.2026, echt
# die adressen im selbsttest sind marker, keine echten (Ben, 12.12.2026)
ADR0 = "kaspa:qprobe0" + "a" * 50
ADR_NEU = "kaspa:qprobeneu" + "e" * 48
EX_KAS_2109 = 1523915192                    # Bens zahl vom 21.09.2026
TS_2409 = 1790259907000                     # rangliste am 24.09.2026, echt
JETZT_2409 = dt.datetime(2026, 9, 24, 15, 0, tzinfo=dt.timezone.utc)


def _stub(**aenderung):
    """Die Antworten vom 24.09.2026 in klein. aenderung verbiegt einzelne
    Teile, damit jeder Abbruchgrund einzeln geprueft werden kann."""
    ranking = [{"rank": 0, "address": ADR0, "amount": 1524392806},
               {"rank": 1, "address": "kaspa:qpzpfw" + "a" * 50, "amount": 845900885},
               {"rank": 2, "address": "kaspa:qrvum2" + "b" * 50, "amount": 759425168}]
    # der rest klein und absteigend, zusammen weit unter dem umlauf
    ranking += [{"rank": i, "address": "kaspa:q%05d" % i + "c" * 50,
                 "amount": 10_000_000 - i * 1000} for i in range(3, 150)]
    top = [{"timestamp": TS_2409, "ranking": ranking}]
    names = [{"address": "kaspa:qrvum2" + "b" * 50, "name": "Bybit"},
             {"address": "kaspa:qqywx2" + "d" * 50, "name": "Bitget"},
             {"address": "kaspa:q00005" + "c" * 50, "name": "Probe Scam (Laundering 1)"}]
    supply = {"circulatingSupply": "2771889423183447277", "maxSupply": "2870403560500000000"}
    balance = {"address": ADR0, "balance": EX_SOMPI_2409}
    antworten = {PFAD_TOP: top, PFAD_NAMES: names, PFAD_SUPPLY: supply, PFAD_BAL % ADR0: balance}
    antworten.update(aenderung.get("json", {}))

    def holer(pfad):
        if pfad in aenderung.get("fehler", {}):
            raise aenderung["fehler"][pfad]
        if pfad == PFAD_NAMES:
            # so kompakt, wie die api ihr verzeichnis liefert
            return json.dumps(antworten[pfad], ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        return json.dumps(antworten[pfad]).encode("utf-8")
    return holer


def run_selftest():
    fails = []

    gezaehlt = []

    def check(name, ist, soll):
        gezaehlt.append(name)
        if ist != soll:
            fails.append("%s\n    ist  %r\n    soll %r" % (name, ist, soll))

    def bricht_ab(name, holer, wort, jetzt=JETZT_2409):
        try:
            schnappschuss(holer=holer, jetzt=jetzt)
            fails.append("%s\n    kein abbruch" % name)
        except Abbruch as exc:
            gezaehlt.append(name)
            if "kaspa:" in str(exc):
                fails.append("%s\n    abbruchzeile nennt eine adresse" % name)
            if wort not in str(exc):
                fails.append("%s\n    abbruch, aber '%s' fehlt in: %s" % (name, wort, exc))

    # ---- die einheitspruefung, festgehalten an den echten zahlen

    zeile, _, _, liste, labels = schnappschuss(holer=_stub(), jetzt=JETZT_2409)
    check("24.09., rang 0 gegen live /balance passt", zeile["einheitspruefung"]["rang0_betrag"],
          1524392806)
    check("die abweichung ist die abgeschnittene nachkommastelle",
          zeile["einheitspruefung"]["abweichung_kas"], -0.78)
    check("und in prozent steht keine negative null",
          str(zeile["einheitspruefung"]["abweichung_pct"]), "0.0")
    check("die einheit steht in der zeile", zeile["einheit"], "ganze KAS, abgeschnitten")

    # Bens zahl vom 21.09. als referenz: drei tage alt, 0,03 prozent weg,
    # muss durchgehen
    abw = pruefe_einheit(liste, EX_KAS_2109)
    check("21.09. als referenz liegt im prozent", abs(abw) < TOLERANZ_EINHEIT, True)
    check("und zwar um rund 0,03 prozent", round(abw * 100, 2), 0.03)

    # nennt die rangliste ploetzlich sompi, faellt das als einheitswechsel auf
    sompi_ranking = [dict(e, amount=e["amount"] * SOMPI) for e in liste]
    try:
        pruefe_einheit(sompi_ranking, EX_SOMPI_2409 / SOMPI)
        fails.append("sompi in der rangliste\n    kein abbruch")
    except Abbruch as exc:
        check("sompi in der rangliste heisst einheitswechsel", "einheit gewechselt" in str(exc), True)

    # zwei prozent daneben ist zu viel
    try:
        pruefe_einheit(liste, 1524392806 / 1.02)
        fails.append("zwei prozent daneben\n    kein abbruch")
    except Abbruch as exc:
        check("zwei prozent daneben bricht ab", "abweichung" in str(exc), True)
    # knapp unter einem prozent geht durch
    check("0,9 prozent geht durch",
          abs(pruefe_einheit(liste, 1524392806 / 1.009)) < TOLERANZ_EINHEIT, True)

    # ---- die form, jede abweichung ein abbruch

    top = json.loads(_stub()(PFAD_TOP))
    bricht_ab("503 auf der rangliste",
              _stub(fehler={PFAD_TOP: Abbruch("/addresses/top antwortet 503, der endpunkt ist "
                                              "auf der gegenseite abgeschaltet")}), "503")
    bricht_ab("leere rangliste",
              _stub(json={PFAD_TOP: [{"timestamp": TS_2409, "ranking": []}]}), "eintraege")
    bricht_ab("leere antwort", _stub(json={PFAD_TOP: []}), "form")
    bricht_ab("ranking fehlt",
              _stub(json={PFAD_TOP: [{"timestamp": TS_2409, "rows": top[0]["ranking"]}]}),
              "ranking")
    bricht_ab("betrag als text",
              _stub(json={PFAD_TOP: [{"timestamp": TS_2409, "ranking":
                    [dict(e, amount=str(e["amount"])) for e in top[0]["ranking"]]}]}),
              "betrag")
    kaputt = json.loads(json.dumps(top))
    kaputt[0]["ranking"][5]["amount"] = 999999999
    bricht_ab("nicht absteigend", _stub(json={PFAD_TOP: kaputt}), "absteigend")
    # rang 0 wechselt (12.12.2026): eine andere adresse fuehrt, ihr eigener
    # kontostand ist der anker, und weder zeile noch meldung nennen sie
    fremd = json.loads(json.dumps(top))
    fremd[0]["ranking"][0]["address"] = ADR_NEU
    neu_bal = {PFAD_BAL % ADR_NEU: {"address": ADR_NEU, "balance": 152439300000000000}}
    zw, _, _, _, _ = schnappschuss(holer=_stub(json=dict(neu_bal, **{PFAD_TOP: fremd})), jetzt=JETZT_2409)
    check("rang 0 wechselt, der lauf schreibt seine zeile", zw["einheitspruefung"]["rang0_betrag"], 1524392806)
    check("rang 0 wechselt, anker ist der eigene kontostand", zw["einheitspruefung"]["referenz_kas"], 1524393000.0)
    check("rang 0 wechselt, keine adresse in der zeile", "kaspa:" in json.dumps(zw), False)
    check("rang 0 ohne label steht als null", zw["einheitspruefung"]["rang0_label"], None)
    mit_label = [{"address": ADR_NEU, "name": "Probe Label"}]
    zl, _, _, _, _ = schnappschuss(holer=_stub(json=dict(neu_bal, **{PFAD_TOP: fremd, PFAD_NAMES: mit_label})),
                                   jetzt=JETZT_2409)
    check("rang 0 mit label nennt nur das label", zl["einheitspruefung"]["rang0_label"], "Probe Label")
    leer = {PFAD_BAL % ADR_NEU: {"address": ADR_NEU, "balance": 0}}
    bricht_ab("rang 0 wechselt, kontostand 0", _stub(json=dict(leer, **{PFAD_TOP: fremd})), "kontostand von 0")
    daneben = {PFAD_BAL % ADR_NEU: {"address": ADR_NEU, "balance": 140000000000000000}}
    bricht_ab("rang 0 wechselt, kontostand passt nicht zur rangliste",
              _stub(json=dict(daneben, **{PFAD_TOP: fremd})), "abweichung")
    bricht_ab("kontostand von rang 0 nicht abrufbar",
              _stub(json={PFAD_TOP: fremd}), "nicht abrufbar")
    bricht_ab("503 auf /balance",
              _stub(fehler={PFAD_BAL % ADR0: Abbruch("%s antwortet 503" % (PFAD_BAL % ADR0))}), "nicht abrufbar")
    bricht_ab("label ohne namen",
              _stub(json={PFAD_NAMES: [{"address": ADR0, "name": ""}]}), "namen")
    bricht_ab("umlauf unplausibel",
              _stub(json={PFAD_SUPPLY: {"circulatingSupply": "5"}}), "circ_supply")
    bricht_ab("zeitstempel veraltet", _stub(),
              "aelter", jetzt=JETZT_2409 + dt.timedelta(days=9))
    bricht_ab("zeitstempel in der zukunft", _stub(),
              "zukunft", jetzt=JETZT_2409 - dt.timedelta(hours=3))
    groesser = json.loads(json.dumps(top))
    groesser[0]["ranking"][1]["amount"] = 1524392806
    groesser[0]["ranking"].append({"rank": 150, "address": "kaspa:qriese" + "f" * 50,
                                   "amount": 0})
    for e in groesser[0]["ranking"][2:150]:
        e["amount"] = 1524392806
    bricht_ab("mehr in der rangliste als im umlauf", _stub(json={PFAD_TOP: groesser}),
              "mehr als im umlauf")

    # ---- das log: eine zeile je woche, rohdaten byte fuer byte

    tmp = tempfile.mkdtemp()
    log = os.path.join(tmp, "data", "richlist-log.json")
    zeile, roh_top, roh_names, _, _ = schnappschuss(holer=_stub(), jetzt=JETZT_2409)
    check("erster eintrag ersetzt nichts", eintragen(zeile, roh_top, roh_names, log, tmp), False)
    gz = os.path.join(tmp, zeile["roh"]["top"])
    with open(gz, "rb") as fh:
        zurueck = gzip.decompress(fh.read())
    check("die rangliste kommt byte fuer byte zurueck", zurueck, roh_top)
    check("und ihr sha256 stimmt", hashlib.sha256(zurueck).hexdigest(),
          zeile["roh"]["top_sha256"])
    with open(os.path.join(tmp, zeile["roh"]["names"]), "rb") as fh:
        datei = fh.read()
    check("das verzeichnis liegt maskiert ab", datei, roh_names)
    check("kein label mit vorwurf in der datei", bool(VORWURF.search(datei.decode("utf-8"))), False)
    api = _stub()(PFAD_NAMES)
    check("sha256 der api-antwort getrennt", zeile["roh"]["names_sha256_api"], hashlib.sha256(api).hexdigest())
    check("sha256 der datei getrennt", zeile["roh"]["names_sha256_datei"], hashlib.sha256(datei).hexdigest())
    check("ein eintrag maskiert", zeile["roh"]["names_maskiert"], 1)
    check("maske ist der hash des labels",
          ("sha256:" + hashlib.sha256("Probe Scam (Laundering 1)".encode("utf-8")).hexdigest()).encode() in datei, True)
    check("sonst byte fuer byte wie die api",
          datei.replace(b"sha256:" + hashlib.sha256("Probe Scam (Laundering 1)".encode("utf-8")).hexdigest().encode(),
                        b"Probe Scam (Laundering 1)"), api)
    ohne = json.dumps([{"address": "a", "name": "Bybit"}], ensure_ascii=False, separators=(",", ":")).encode()
    check("ohne treffer bleiben die bytes unveraendert", maskiere_names(ohne), (ohne, 0))
    _, _, _, _, lab = schnappschuss(holer=_stub(), jetzt=JETZT_2409)
    check("auch die ausgabe im log nennt den vorwurf nicht",
          any(VORWURF.search(v) for v in lab.values()), False)
    # bestand: alte zeile mit names_sha256 ueber die rohe antwort
    btmp = tempfile.mkdtemp()
    os.makedirs(os.path.join(btmp, "data", "richlist"))
    with open(os.path.join(btmp, "data", "richlist", "x.names.json"), "wb") as fh:
        fh.write(api)
    blog = os.path.join(btmp, "data", "richlist-log.json")
    with open(blog, "w") as fh:
        json.dump({"wochen": [{"datum": "x", "roh": {"names": "data/richlist/x.names.json",
                                                     "names_bytes": len(api),
                                                     "names_sha256": hashlib.sha256(api).hexdigest()}}]}, fh)
    check("bestand wird maskiert", maskiere_bestand(blog, btmp), [("x", 1)])
    r = lade(blog)["wochen"][0]["roh"]
    check("bestand: alter hash steht als api-hash da", r["names_sha256_api"], hashlib.sha256(api).hexdigest())
    check("bestand: zweiter lauf aendert nichts", maskiere_bestand(blog, btmp), [])
    check("woche 39", lade(log)["wochen"][0]["woche"], "2026-W39")

    # derselbe lauf am sonntag derselben woche ersetzt die zeile
    sonntag = JETZT_2409 + dt.timedelta(days=3)
    ts_so = TS_2409 + 3 * 86400 * 1000
    top_so = json.loads(json.dumps(top))
    top_so[0]["timestamp"] = ts_so
    z2, r2, n2, _, _ = schnappschuss(holer=_stub(json={PFAD_TOP: top_so}), jetzt=sonntag)
    check("sonntag ersetzt donnerstag", eintragen(z2, r2, n2, log, tmp), True)
    wochen = lade(log)["wochen"]
    check("eine zeile je woche", len(wochen), 1)
    check("die zeile nennt, wen sie ersetzt hat", wochen[0]["ersetzt"],
          JETZT_2409.isoformat())
    check("die alte rohdatei ist weg", os.path.exists(gz), False)

    # die naechste woche haengt an
    naechste = sonntag + dt.timedelta(days=7)
    top_n = json.loads(json.dumps(top))
    top_n[0]["timestamp"] = ts_so + 7 * 86400 * 1000
    z3, r3, n3, _, _ = schnappschuss(holer=_stub(json={PFAD_TOP: top_n}), jetzt=naechste)
    eintragen(z3, r3, n3, log, tmp)
    check("zwei wochen, zwei zeilen", [w["woche"] for w in lade(log)["wochen"]],
          ["2026-W39", "2026-W40"])

    # bei abbruch wird nichts geschrieben
    vorher = open(log, encoding="utf-8").read()
    try:
        schnappschuss(holer=_stub(json={PFAD_TOP: []}), jetzt=JETZT_2409)
    except Abbruch:
        pass
    check("ein abbruch laesst das log unberuehrt", open(log, encoding="utf-8").read(), vorher)

    if fails:
        print("selftest FEHLGESCHLAGEN")
        for f in fails:
            print("  " + f)
        return 1
    print("selftest ok, %d faelle" % len(gezaehlt))
    return 0


# ------------------------------------------------------------------ main

def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trocken", action="store_true",
                    help="holen und pruefen, nichts schreiben")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--maskiere-bestand", action="store_true",
                    help="vorhandene names-dateien maskieren, beide sha256 eintragen")
    a = ap.parse_args(argv)
    if a.selftest:
        return run_selftest()
    if a.maskiere_bestand:
        try:
            for datum, n in maskiere_bestand():
                print("%s, %d label(s) maskiert" % (datum, n))
        except Abbruch as exc:
            print("ABBRUCH %s" % exc)
            return 1
        return 0

    try:
        zeile, roh_top, roh_names, liste, labels = schnappschuss()
    except Abbruch as exc:
        print("ABBRUCH, nichts geschrieben: %s" % exc)
        return 1

    e = zeile["einheitspruefung"]
    print("richlist, schnappschuss vom %s" % zeile["timestamp_utc"])
    print("  adressen         %d" % zeile["adressen"])
    print("  mit label        %d  (von %d labels im verzeichnis)"
          % (zeile["mit_label"], zeile["labels_im_verzeichnis"]))
    print("  einheit          %s" % zeile["einheit"])
    print("  rang 0           %s" % (e["rang0_label"] or "ohne label"))
    print("                   %d KAS gegen %.2f KAS (%s)"
          % (e["rang0_betrag"], e["referenz_kas"], e["referenz_quelle"]))
    print("                   abweichung %+.2f KAS (%+.6f%%), erlaubt %.0f%%"
          % (e["abweichung_kas"], e["abweichung_pct"], e["toleranz_pct"]))
    print("  rangliste haelt  %d KAS, %.2f%% des umlaufs (%d KAS)"
          % (zeile["summe_rangliste_kas"], zeile["anteil_rangliste_pct"],
             zeile["circ_supply_kas"]))
    print("\n  die ersten zehn:")
    for x in liste[:10]:
        print("    %2d  %15s KAS  %s" % (x["rank"], "{:,}".format(x["amount"]),
                                      labels.get(x["address"], "-")))
    print("\n  gelabelt in der rangliste, nach rang:")
    for x in liste:
        if x["address"] in labels:
            print("    %5d  %15s KAS  %s" % (x["rank"], "{:,}".format(x["amount"]),
                                          labels[x["address"]]))

    if a.trocken:
        print("\ntrocken, nichts geschrieben. die zeile waere:")
        print(json.dumps(zeile, indent=2, ensure_ascii=False))
        return 0
    ersetzt = eintragen(zeile, roh_top, roh_names)
    print("\n%s, woche %s" % ("ersetzt" if ersetzt else "eingetragen", zeile["woche"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
