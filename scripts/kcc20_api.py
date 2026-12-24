#!/usr/bin/env python3
"""Kaspa Pulse, Transaktionen fuer die KCC-20-Zaehlung nachladen (Ben, 23.10.2026).

Der eigene Knoten haelt Transaktionen nur ab seinem Pruning-Punkt (rund 30 bis
42 Stunden). Fuer zwei Faelle kommen Transaktionen deshalb von api.kaspa.org:

  1. die erzeugende Tx eines lebenden Covenant-Outputs, die aelter ist als der
     Pruning-Punkt. Die Menge wird danach trotzdem per Blake2b-Hash gegen das
     Skript des Outputs bewiesen, die Quelle kann also nichts unterschieben.
  2. KCC-20-Transaktionen zwischen --seit und dem Pruning-Punkt, gefunden
     ueber die Vorfahren bekannter KCC-20-Transaktionen (Eingaenge rueckwaerts,
     solange die Tx nach --seit liegt). Grenze: eine Kette, die vor dem
     Pruning-Punkt endete (zum Beispiel ein Burn ohne Fortsetzung), wird so nicht
     gefunden. Diese Transaktionen tragen "quelle": "api.kaspa.org".

Ausgabe im Format von kp-stichzeit KP_TX=1 (eine JSON-Zeile je Tx). Druckt nur
Zahlen und Feldnamen, keine Adressen.

    python3 scripts/kcc20_api.py --bestand bestand.csv --tx tx.jsonl --seit 2026-10-21T00:00:00Z --out api-tx.jsonl
    python3 scripts/kcc20_api.py --probe
    python3 scripts/kcc20_api.py --selbsttest
"""
import argparse
import csv
import datetime as dt
import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.request

REST = "https://api.kaspa.org"
UA = "kaspa-pulse-kcc20 (+https://kaspapulse.com)"
# 23.12.2026: 500 statt 50 tx je anfrage. Die api drosselt nach rund 45 anfragen
# auf eine anfrage alle 27 s (zweiter nachholauf 22.12., lauf 51287394688: 11,850
# von 22,290 tx in 5400 s). Eine anfrage mit 1,000 ids dauerte 1.5 s. Mit 500 je
# anfrage reichen rund 45 anfragen fuer den ganzen abruf.
BATCH = 500
# scheitert ein grosses paket (nicht 429), erst in teile zu TEIL, dann einzeln
TEIL = 50
TAGS = ("0479c71c23", "04fd3ef14a")
# AUSFALL 18. BIS 21.12.2026 (Ben, 22.12.2026). Vier Laeufe in Folge brachen in
# holen() ab: ein Paket von /transactions/search kam viermal mit HTTPError
# zurueck, und eine einzige Tx, die die API nicht liefern konnte, hielt die
# ganze Zaehlung an. Jetzt wird ein gescheitertes Paket halbiert, bis die
# einzelne Tx feststeht; nur sie faellt weg und steht in meta
# ("api_nicht_abrufbar"). Die Zaehlung fuehrt den lebenden Output dann wie
# bisher unter lebende_outputs_ohne_erzeugende_tx. Faellt die API ganz aus
# (mehr als EINZELN_MAX einzelne Tx scheitern), bricht der Lauf weiter ab.
# Die Meldung nennt jetzt den HTTP-Code, vorher stand dort nur "HTTPError".
EINZELN_MAX = 20
# NACHHOLLAUF 21.12. (lauf 51075147152, 22.12.2026). Mit dem fix von #393 brach
# der abruf nicht mehr ab, lief aber 4 h 45 min ohne eine zeile ausgabe, bis der
# job an seiner zeitgrenze von 355 minuten abgebrochen wurde. Ein gescheitertes
# paket kostete mit vier versuchen zu je bis zu 60 s und dem halbieren pro
# fehlender tx eine halbe stunde und mehr. Deshalb jetzt:
#   - 5xx und zeitueberschreitung nur zweimal versuchen, 429 bis zu viermal;
#   - ein gescheitertes paket gleich einzeln abfragen, nicht halbieren;
#   - eine zeitgrenze fuer den ganzen abruf (ZEIT_MAX). Danach wird nichts mehr
#     geholt, die zaehlung laeuft mit dem, was da ist, und fuehrt die fehlenden
#     outputs wie vorgesehen als unbewiesen. Geschaetzt wird nichts;
#   - fortschritt sofort ins log (flush), nur zahlen, keine tx-ids.
# 23.12.: 5400 statt 3600 s, damit die pausen bei 429 nicht die halbe zeit fressen.
# 23.12. nachmittags: 12600 s. Der dritte nachhollauf 22.12. (lauf 51324114890) zeigt,
# dass api.kaspa.org nach der zahl der tx drosselt, nicht nach anfragen: mit 500 je
# anfrage kam nach jedem zweiten paket 429 mit Retry-After 120. Ueber den ganzen lauf
# rund 2.5 tx/s, mit 50 je anfrage 2.2 tx/s. 22,290 tx brauchen also rund 2.5 h.
# Vor dem abruf vergehen rund 55 min, danach namen hoechstens 20 min: zusammen rund
# 290 der 355 minuten des jobs.
ZEIT_MAX = 12600
# 23.12. abends: die zeitgrenze zaehlt ab dem start des abrufs, der job aber hat
# 355 minuten ab seinem eigenen start. Dauert die synchronisierung laenger (vierter
# nachhollauf 22.12.: ueber 85 statt rund 35 minuten), liefe der abruf in die
# zeitgrenze des jobs, und die zaehlung danach fiele ganz aus. Deshalb endet der
# abruf spaetestens JOB_MIN - RESERVE_MIN minuten nach dem start des jobs. Der
# start ist die zeit von .git/description im arbeitsverzeichnis: git init im
# checkout, der zweite schritt des jobs, danach fasst sie niemand mehr an.
# Tageslauf 23.12. (51412478056): die ereignisdatei (GITHUB_EVENT_PATH) taugt
# dafuer nicht, der runner schreibt sie vor jedem schritt neu. Das log zeigte
# "job laeuft seit 2 min" nach 51 minuten job, die grenze griff nicht.
JOB_MIN = 355
RESERVE_MIN = 35
FORTSCHRITT_JE = 40
# NACHHOLLAUF 22.12. (lauf 51260119666, 23.12.2026). api.kaspa.org antwortete
# nach rund 45 paketen mit HTTP 429 (zu viele anfragen). Das einzelne abfragen
# eines solchen pakets machte aus einer anfrage 50 und verschaerfte die sperre,
# jedes paket kostete rund 100 s. In 3600 s kamen 8,339 von 22,290 tx. Jetzt:
#   - bei 429 wird dasselbe paket nach einer pause wiederholt, nicht zerlegt;
#     die pause folgt Retry-After, sonst 15, 30, 60 s, hoechstens RATE_VERSUCHE mal;
#   - nach jedem 429 wird der abstand zwischen den paketen verdoppelt (bis
#     PAUSE_MAX) und bei erfolg langsam wieder kleiner.
RATE_VERSUCHE = 6
RATE_WARTEN = (15, 30, 60)
PAUSE_MAX = 5.0


class ApiFehler(RuntimeError):
    """Ein Abruf ist endgueltig gescheitert. code ist der HTTP-Code oder der
    Name der Ausnahme."""
    def __init__(self, pfad, code, warten=None):
        self.code = code
        self.warten = warten
        super().__init__("api.kaspa.org %s nicht erreichbar (%s)" % (pfad.split("?")[0], code))


def hole(pfad, daten=None, versuche=4, oeffnen=None, schlafen=time.sleep):
    """Ein Abruf mit Wiederholung: 429 bis zu versuche-mal, 5xx und andere
    Fehler (Zeitueberschreitung) hoechstens zweimal, 4xx sonst gar nicht."""
    url = REST + pfad
    oeffnen = oeffnen or urllib.request.urlopen
    letzter = None
    langsam = 0
    warten = None
    for i in range(versuche):
        try:
            body = json.dumps(daten).encode() if daten is not None else None
            req = urllib.request.Request(url, data=body, headers={
                "User-Agent": UA, "Accept": "application/json",
                **({"Content-Type": "application/json"} if body else {})})
            with oeffnen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            letzter = "HTTP %s" % exc.code
            warten = retry_after(exc)
            # eine abgelehnte anfrage wird durch wiederholen nicht besser, ausser 429
            if 400 <= exc.code < 500 and exc.code != 429:
                break
            if exc.code != 429:
                langsam += 1
        except Exception as exc:                    # noqa: BLE001
            letzter = type(exc).__name__
            langsam += 1
        if langsam >= 2 or i == versuche - 1:
            break
        schlafen(min(max(warten or 0, 2 * (i + 1)), 60))
    raise ApiFehler(pfad, letzter, warten if letzter == "HTTP 429" else None)


def retry_after(exc):
    """Sekunden aus dem Kopf Retry-After, sonst None."""
    try:
        w = (exc.headers or {}).get("Retry-After")
        return max(0.0, min(float(w), 120.0)) if w is not None else None
    except (TypeError, ValueError, AttributeError):
        return None


def ms(text):
    return int(dt.datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp() * 1000)


def normal(t):
    """api-Tx in das Zeilenformat von kp-stichzeit."""
    ein = []
    for x in sorted(t.get("inputs") or [], key=lambda x: int(x.get("index") or 0)):
        ein.append(["%s:%s" % (x.get("previous_outpoint_hash"), x.get("previous_outpoint_index")),
                    x.get("signature_script") or ""])
    aus = []
    for o in sorted(t.get("outputs") or [], key=lambda o: int(o.get("index") or 0)):
        spk = o.get("script_public_key") or ""
        ver = 0
        if len(spk) >= 4 and len(spk) % 2 == 0 and spk.startswith("0000"):
            ver, spk = 0, spk[4:]           # manche api-versionen stellen die version voran
        cov = o.get("covenant_id")
        auth = o.get("covenant_authorizing_input")
        aus.append([int(o.get("amount") or 0), ver, spk, cov or None, auth if cov else None])
    zeit = t.get("block_time") or t.get("accepting_block_time")
    return {"id": t.get("transaction_id"), "t": int(zeit) if zeit else None, "in": ein, "out": aus,
            "payload": t.get("payload") or "", "quelle": "api.kaspa.org"}


def relevant(t):
    return any(o[3] for o in t["out"]) or any(any(g in s for g in TAGS) for _p, s in t["in"])


ZEIT = "zeitgrenze"


class Abbruch(RuntimeError):
    """zu viele einzelne tx nicht lieferbar, die api gilt als ausgefallen."""


def holen(ids, abruf, nicht=None, pause=0.2, frist=None, name="holen", uhr=time.monotonic, weich=None,
          schlafen=time.sleep):
    """Holt die Tx in Paketen zu BATCH. Scheitert ein Paket, werden seine Tx
    einzeln abgefragt. Eine Tx, die auch einzeln scheitert, landet in nicht
    (HTTP-Code je Tx) und faellt weg. Mehr als EINZELN_MAX solche Tx heisst:
    die API ist weg, Abbruch. Ist frist (uhr()-Zeit) erreicht, wird nichts mehr
    geholt; die restlichen Tx stehen in nicht mit dem Code ZEIT. Ist weich eine
    Liste, endet ein Ausfall der API nicht mit einer Ausnahme: der Grund kommt in
    weich, und zurueck kommt, was bis dahin geholt war. Bei HTTP 429 wird das
    Paket nach einer Pause wiederholt und nicht zerlegt."""
    aus = {}
    nicht = {} if nicht is None else nicht
    ids = sorted(set(ids))
    start = uhr()

    def fehler(tid, exc):
        nicht[tid] = str(getattr(exc, "code", None) or type(exc).__name__)
        echt = sum(1 for c in nicht.values() if c != ZEIT)
        if echt > EINZELN_MAX:
            raise Abbruch("api.kaspa.org liefert %d einzelne tx nicht (zuletzt %s), "
                          "das ist kein einzelfall mehr" % (echt, nicht[tid]))

    def nimm(antwort):
        for t in antwort or []:
            n = normal(t)
            if n["id"]:
                aus[n["id"]] = n

    def abgelaufen():
        return frist is not None and uhr() >= frist

    pakete = [ids[i:i + BATCH] for i in range(0, len(ids), BATCH)]
    try:
        _pakete(pakete, ids, abruf, nicht, pause, name, uhr, start, fehler, nimm, abgelaufen, aus, schlafen)
    except Abbruch as exc:
        if weich is None:
            raise
        weich.append(str(exc))
        print("%s: abruf beendet, %s. weiter mit %d geholten tx" % (name, exc, len(aus)), flush=True)
    return aus


def _gedrosselt(exc):
    return str(getattr(exc, "code", "")) == "HTTP 429"


def _pakete(pakete, ids, abruf, nicht, pause, name, uhr, start, fehler, nimm, abgelaufen, aus,
            schlafen=time.sleep):
    basis = pause
    sperren = 0
    pfad = "/transactions/search?resolve_previous_outpoints=no"
    for k, teil in enumerate(pakete):
        if abgelaufen():
            for tid in ids[k * BATCH:]:
                nicht.setdefault(tid, ZEIT)
            print("%s: zeitgrenze erreicht, %d von %d tx nicht mehr geholt"
                  % (name, len(ids) - k * BATCH, len(ids)), flush=True)
            break
        exc = None
        for j in range(RATE_VERSUCHE + 1):
            try:
                nimm(abruf(pfad, {"transactionIds": teil}))
                exc = None
                pause = max(basis, pause * 0.9)
                break
            except RuntimeError as e:
                exc = e
                if not _gedrosselt(e) or j == RATE_VERSUCHE or abgelaufen():
                    break
                sperren += 1
                pause = min(max(pause * 2, 1.0), PAUSE_MAX)
                w = max(getattr(e, "warten", None) or 0, RATE_WARTEN[min(j, len(RATE_WARTEN) - 1)])
                print("%s: paket %d von %d gedrosselt (HTTP 429), %d s pause, dann dasselbe paket nochmal"
                      % (name, k + 1, len(pakete), w), flush=True)
                schlafen(w)
        if exc is not None and _gedrosselt(exc) and abgelaufen():
            for tid in teil:
                nicht.setdefault(tid, ZEIT)
        elif exc is not None and _gedrosselt(exc):
            # auch nach den pausen gesperrt: einzeln abfragen hilft dann nicht,
            # die tx gelten als nicht abrufbar (zu viele davon: abbruch wie vorgesehen)
            print("%s: paket %d von %d bleibt gesperrt (HTTP 429)" % (name, k + 1, len(pakete)), flush=True)
            for tid in teil:
                fehler(tid, exc)
        elif exc is not None:
            print("%s: paket %d von %d gescheitert (%s), in teilen weiter"
                  % (name, k + 1, len(pakete), getattr(exc, "code", None) or type(exc).__name__), flush=True)
            if len(teil) == 1:
                fehler(teil[0], exc)
            else:
                teile = [teil[i:i + TEIL] for i in range(0, len(teil), TEIL)] if len(teil) > TEIL else [teil]
                for stueck in teile:
                    if len(teile) > 1:
                        if abgelaufen():
                            for tid in stueck:
                                nicht.setdefault(tid, ZEIT)
                            continue
                        try:
                            nimm(abruf(pfad, {"transactionIds": stueck}))
                            continue
                        except RuntimeError:
                            pass
                    for tid in stueck:
                        if abgelaufen():
                            nicht.setdefault(tid, ZEIT)
                            continue
                        try:
                            nimm(abruf(pfad, {"transactionIds": [tid]}))
                        except RuntimeError as exc1:
                            fehler(tid, exc1)
        schlafen(pause)
        if (k + 1) % FORTSCHRITT_JE == 0:
            print("%s: %d von %d pakete, %d tx, %d nicht abrufbar, %d mal gedrosselt, abstand %.1f s, %d s"
                  % (name, k + 1, len(pakete), len(aus), len(nicht), sperren, pause, uhr() - start), flush=True)


def zeit_bis_jobende(pfad=None, jetzt=time.time, job_min=JOB_MIN, reserve_min=RESERVE_MIN):
    """Sekunden, bis der abruf enden muss, damit zaehlung, namen und hochladen
    noch in den job passen. None ausserhalb von github actions oder wenn der
    start des jobs nicht plausibel ist (dann gilt nur ZEIT_MAX)."""
    if pfad is not None:
        p = pfad
    else:
        ws = os.environ.get("GITHUB_WORKSPACE")
        p = os.path.join(ws, ".git", "description") if ws else None
    if not p or not os.path.exists(p):
        return None
    start = os.stat(p).st_mtime
    alter = jetzt() - start
    if not 0 <= alter <= job_min * 60:
        return None
    return max(0.0, start + (job_min - reserve_min) * 60 - jetzt())


def laufen(bestand, tx_pfade, seit_ms, out, abruf=hole, budget=40000, zeit_max=ZEIT_MAX, uhr=time.monotonic):
    eigen = {}
    for p in tx_pfade:
        if os.path.exists(p):
            for z in open(p, encoding="utf-8"):
                t = json.loads(z)
                eigen[t["id"]] = t
    eigen_von = min((t["t"] for t in eigen.values() if t.get("t")), default=None)
    fehlt = set()
    with open(bestand, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["covenant_id"]:
                txid = r["outpoint"].split(":")[0]
                if txid not in eigen:
                    fehlt.add(txid)
    nicht = {}
    frist = uhr() + zeit_max
    print("erzeugende tx: %d gesucht ueber die api, zeitgrenze %d s" % (len(fehlt), zeit_max), flush=True)
    # ein ausfall der api haelt die zaehlung nicht an (23.12.2026): der abruf
    # endet, die zaehlung laeuft mit dem, was da ist, meta nennt den grund
    weich = []
    geholt = holen(fehlt, abruf, nicht, frist=frist, name="erzeugende tx", uhr=uhr, weich=weich)
    meta = {"lebend_erzeugende_tx_gesucht": len(fehlt), "lebend_erzeugende_tx_gefunden": len(geholt)}
    # vorfahren ab den fruehesten bekannten kcc20-tx, solange nach seit_ms
    bekannt = dict(geholt)
    rand = {t["id"] for t in list(eigen.values()) + list(geholt.values()) if relevant(t)}
    gesehen, runden = set(eigen) | set(geholt), 0
    while rand and len(bekannt) < budget:
        runden += 1
        eltern = set()
        for txid in rand:
            t = eigen.get(txid) or bekannt.get(txid)
            if not t or not t.get("t") or t["t"] < seit_ms:
                continue
            for p, s in t["in"]:
                ptx = p.split(":")[0]
                if ptx not in gesehen and (any(g in s for g in TAGS) or len(s) > 400):
                    eltern.add(ptx)
        if not eltern:
            break
        if uhr() >= frist:
            print("vorfahren: zeitgrenze erreicht nach %d runden" % runden, flush=True)
            break
        if weich:
            print("vorfahren: abruf nach einem ausfall der api beendet", flush=True)
            break
        neu = holen(eltern, abruf, nicht, frist=frist, name="vorfahren runde %d" % runden, uhr=uhr, weich=weich)
        gesehen |= eltern
        rand = set()
        for txid, t in neu.items():
            if relevant(t) and t.get("t") and t["t"] >= seit_ms:
                bekannt[txid] = t
                rand.add(txid)
    meta.update({"vorfahren_runden": runden, "api_tx": len(bekannt), "eigen_tx": len(eigen),
                 "eigen_ab_utc": dt.datetime.fromtimestamp(eigen_von / 1000, dt.timezone.utc).isoformat()
                 if eigen_von else None, "budget_erreicht": len(bekannt) >= budget,
                 # nur anzahl und codes, keine tx-ids im log
                 "api_nicht_abrufbar": sum(1 for c in nicht.values() if c != ZEIT),
                 "api_nicht_abrufbar_codes": dict(sorted(
                     {c: list(nicht.values()).count(c) for c in set(nicht.values()) if c != ZEIT}.items())),
                 "api_zeitgrenze_erreicht": uhr() >= frist,
                 "api_abbruch": weich[0][:200] if weich else None,
                 "api_wegen_zeitgrenze_nicht_geholt": sum(1 for c in nicht.values() if c == ZEIT)})
    with open(out, "w", encoding="utf-8") as fh:
        for t in sorted(bekannt.values(), key=lambda x: (x.get("t") or 0, x["id"])):
            fh.write(json.dumps(t) + "\n")
    print(json.dumps(meta), flush=True)
    return meta


def probe():
    """Feldnamen und Erreichbarkeit, nur Schluessel und Zahlen im Log."""
    aus = {}
    try:
        info = hole("/info/blockdag", versuche=2)
        aus["blockdag_felder"] = sorted(info)[:20]
        tip = (info.get("tipHashes") or [None])[0]
        b = hole("/blocks/%s?includeTransactions=true" % tip, versuche=2) if tip else {}
        txs = b.get("transactions") or []
        if txs:
            tid = (txs[-1].get("verboseData") or {}).get("transactionId")
            t = hole("/transactions/search?resolve_previous_outpoints=no", {"transactionIds": [tid]})[0]
            aus["tx_felder"] = sorted(t)
            aus["input_felder"] = sorted((t.get("inputs") or [{}])[0])
            aus["output_felder"] = sorted((t.get("outputs") or [{}])[0])
    except Exception as exc:                        # noqa: BLE001
        aus["api_fehler"] = str(exc)[:200]
    for name, url in (("kcc20_info", "https://kcc20.info/"), ("kasplex", "https://api.kasplex.org/v1/info")):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read()
            aus[name] = {"http": 200, "bytes": len(body), "typ": r.headers.get("Content-Type", "")[:40]}
        except Exception as exc:                    # noqa: BLE001
            aus[name] = {"fehler": type(exc).__name__}
    print(json.dumps(aus, indent=1))
    return 0


def seite_text(html):
    """sichtbarer Text einer HTML-Seite, ohne Skripte und Stile, Leerraum zusammengefasst."""
    import re
    api = re.findall(r"""["'`](/(?:api|v\d)[/\w.{}:$-]*)""", html)
    links = sorted(set(re.findall(r'(?i)(?:href|src)="(/[^"#?]*|[^"]*\.json)"', html)) | set(api))
    html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", "\n", html)
    for a, b in (("&amp;", "&"), ("&nbsp;", " "), ("&#x27;", "'"), ("&quot;", '"')):
        text = text.replace(a, b)
    zeilen = [" ".join(z.split()) for z in text.split("\n")]
    return [z for z in zeilen if z], links


def kcc20info(url="https://kcc20.info/"):
    """Zahlen von kcc20.info, nur als 'source kcc20.info'. Druckt Textzeilen mit
    Ziffern oder Stichwoertern und die Pfade der Seite (fuer eine moegliche API)."""
    import re
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        html = r.read().decode("utf-8", "replace")
    zeilen, links = seite_text(html)
    wort = re.compile(r"(?i)token|utxo|covenant|holder|transfer|mint|supply|kcc|krc|stand|updated|as of")
    treffer = [z for z in zeilen if (re.search(r"\d", z) or wort.search(z)) and len(z) <= 160]
    print(json.dumps({"quelle": "source kcc20.info", "url": url, "zeilen": treffer[:250],
                      "pfade": [l for l in links if not re.search(r"\.(css|png|svg|ico|woff2?|jpg|webp)$", l)][:80]},
                     indent=1, ensure_ascii=False))
    return 0


OHNE = ("address", "owner", "deployer", "wallet", "creator", "minter", "recipient", "sender", "avatar", "image",
        "logo", "icon", "url", "link", "website", "twitter", "telegram", "discord")


def sauber(d, tiefe=0):
    """nur Skalarfelder und kleine Unterobjekte, ohne Adressen und Links."""
    if isinstance(d, dict):
        aus = {}
        for k, v in d.items():
            if any(w in k.lower() for w in OHNE):
                continue
            if isinstance(v, (dict, list)):
                if tiefe < 2:
                    aus[k] = sauber(v, tiefe + 1)
            elif not (isinstance(v, str) and ("kaspa:" in v or "://" in v or len(v) > 120)):
                aus[k] = v
        return aus
    if isinstance(d, list):
        return [sauber(x, tiefe + 1) for x in d[:5]] + (["... %d mehr" % (len(d) - 5)] if len(d) > 5 else [])
    return d


def kcc20info_api(basis="https://kcc20.info", ids=None, cursor=None):
    """/v1/status und /v1/tokens von kcc20.info, nur als 'source kcc20.info'."""
    def get(pfad):
        req = urllib.request.Request(basis + pfad, headers={"User-Agent": UA, "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    aus = {"quelle": "source kcc20.info", "abgerufen_utc": dt.datetime.now(dt.timezone.utc).isoformat()}
    for pfad in ("/v1/status", "/v1/stats/timeseries"):
        try:
            aus[pfad] = sauber(get(pfad))
        except Exception as exc:                    # noqa: BLE001
            aus[pfad] = {"fehler": type(exc).__name__}
    for tid in (ids or []):
        for pfad in ("/v1/tokens/%s" % tid, "/v1/tokens/%s/holders?limit=3" % tid):
            try:
                aus[pfad] = sauber(get(pfad))
            except Exception as exc:                # noqa: BLE001
                aus[pfad] = {"fehler": type(exc).__name__}
    if cursor:
        try:
            aus["/v1/tokens?cursor"] = sauber(get("/v1/tokens?limit=500&cursor=%s" % cursor))
        except Exception as exc:                    # noqa: BLE001
            aus["/v1/tokens?cursor"] = {"fehler": type(exc).__name__}
    try:
        t = get("/v1/tokens?limit=500")
        liste = t if isinstance(t, list) else next((v for v in t.values() if isinstance(v, list)), [])
        aus["/v1/tokens"] = {"rahmen": sauber({k: v for k, v in t.items() if not isinstance(v, list)})
                             if isinstance(t, dict) else None, "anzahl": len(liste),
                             "tokens": [sauber(x, 1) for x in liste]}
    except Exception as exc:                        # noqa: BLE001
        aus["/v1/tokens"] = {"fehler": type(exc).__name__}
    print(json.dumps(aus, indent=1, ensure_ascii=False))
    return 0


def kcc20info_zeitraum(basis, von, bis):
    """Summen der Zeitreihe von kcc20.info (token_actions, covenant_events) fuer
    Buckets mit Beginn in [von, bis). Gilt fuer die dort indizierten Tokens,
    nur als 'source kcc20.info'."""
    von_ms, bis_ms = ms(von), ms(bis)
    aus = {"quelle": "source kcc20.info", "von": von, "bis": bis, "abgerufen_utc": dt.datetime.now(dt.timezone.utc).isoformat()}
    for rng in ("7d", "30d"):
        req = urllib.request.Request(basis + "/v1/stats/timeseries?range=" + rng,
                                     headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.loads(r.read().decode("utf-8"))
        except Exception as exc:                    # noqa: BLE001
            aus[rng] = {"fehler": type(exc).__name__}
            continue
        pts = [x for x in d.get("points") or [] if isinstance(x, dict) and "timestamp" in x]
        drin = [x for x in pts if von_ms <= int(x["timestamp"]) < bis_ms]
        summe = {}
        for x in drin:
            for k, v in x.items():
                if k != "timestamp" and isinstance(v, (int, float)):
                    summe[k] = summe.get(k, 0) + v
        aus[rng] = {"range": d.get("range"), "time_basis": d.get("time_basis"), "bucket_seconds": d.get("bucket_seconds"),
                    "punkte": len(pts), "buckets_im_zeitraum": len(drin),
                    "erster_bucket_utc": dt.datetime.fromtimestamp(int(drin[0]["timestamp"]) / 1000, dt.timezone.utc).isoformat() if drin else None,
                    "letzter_bucket_utc": dt.datetime.fromtimestamp(int(drin[-1]["timestamp"]) / 1000, dt.timezone.utc).isoformat() if drin else None,
                    "summen": summe}
    print(json.dumps(aus, indent=1))
    return 0


def selbsttest():
    fehler = []

    def ok(name, bed, ist=None):
        if not bed:
            fehler.append(name)
            print("FEHLER", name, ist)
    seit = ms("2026-10-21T00:00:00Z")
    tag_sig = "aa" + TAGS[0] + "bb"

    def api_tx(tid, t, eltern, cov=True):
        return {"transaction_id": tid, "block_time": t,
                "inputs": [{"index": i, "previous_outpoint_hash": p, "previous_outpoint_index": 0,
                            "signature_script": tag_sig} for i, p in enumerate(eltern)],
                "outputs": [{"index": 0, "amount": 100, "script_public_key": "aa20" + "11" * 32 + "87",
                             "covenant_id": "c0" * 32 if cov else None, "covenant_authorizing_input": 0}]}
    kette = {"t3": api_tx("t3", seit + 3000, ["t2"]), "t2": api_tx("t2", seit + 2000, ["t1"]),
             "t1": api_tx("t1", seit - 1000, ["t0"]), "t0": api_tx("t0", seit - 2000, [])}
    rufe = []

    def abruf(pfad, daten):
        rufe.append(len(daten["transactionIds"]))
        return [kette[i] for i in daten["transactionIds"] if i in kette]
    with tempfile.TemporaryDirectory() as d:
        bp, tp, op = os.path.join(d, "b.csv"), os.path.join(d, "tx.jsonl"), os.path.join(d, "api.jsonl")
        with open(bp, "w", encoding="utf-8") as fh:
            fh.write("outpoint,sompi,block_daa_score,is_coinbase,covenant_id,klasse,adresse,spk_version,spk_hex\n")
            fh.write("t3:0,100,1,false,%s,p2sh,,0,aa\n" % ("c0" * 32))
        open(tp, "w").close()
        meta = laufen(bp, [tp], seit, op, abruf=abruf)
        ids = [json.loads(z)["id"] for z in open(op, encoding="utf-8")]
    ok("erzeugende tx geholt, vorfahren bis vor seit verfolgt, t1 nicht mehr behalten", ids == ["t2", "t3"], ids)
    ok("t0 nicht mehr geholt (t1 liegt vor seit)", meta["lebend_erzeugende_tx_gefunden"] == 1 and len(rufe) == 3, rufe)
    n = normal(kette["t3"])
    ok("normalform wie kp-stichzeit", n["in"][0] == ["t2:0", tag_sig] and n["out"][0][3] == "c0" * 32
       and n["out"][0][2] == "aa20" + "11" * 32 + "87", n)
    # AUSFALL 18. BIS 21.12.2026: eine tx, die die api nicht liefert, haelt die
    # zaehlung nicht mehr an. gescheitertes paket wird halbiert, nur sie faellt weg.
    rufe2 = []

    def abruf_kaputt(pfad, daten):
        teil = daten["transactionIds"]
        rufe2.append(len(teil))
        if "kaputt" in teil:
            raise ApiFehler(pfad, "HTTP 500")
        return [kette[i] for i in teil if i in kette]
    with tempfile.TemporaryDirectory() as d:
        bp, tp, op = os.path.join(d, "b.csv"), os.path.join(d, "tx.jsonl"), os.path.join(d, "api.jsonl")
        with open(bp, "w", encoding="utf-8") as fh:
            fh.write("outpoint,sompi,block_daa_score,is_coinbase,covenant_id,klasse,adresse,spk_version,spk_hex\n")
            fh.write("t3:0,100,1,false,%s,p2sh,,0,aa\n" % ("c0" * 32))
            fh.write("kaputt:0,100,1,false,%s,p2sh,,0,aa\n" % ("c1" * 32))
            for k in range(60):
                fh.write("x%02d:0,100,1,false,%s,p2sh,,0,aa\n" % (k, "c2" * 32))
        open(tp, "w").close()
        try:
            meta2 = laufen(bp, [tp], seit, op, abruf=abruf_kaputt)
            ids2 = [json.loads(z)["id"] for z in open(op, encoding="utf-8")]
        except RuntimeError as exc:
            meta2, ids2 = {"abbruch": str(exc)}, []
    ok("eine nicht lieferbare tx haelt den lauf nicht an (ausfall 18.12.2026)",
       ids2 == ["t2", "t3"] and meta2.get("lebend_erzeugende_tx_gefunden") == 1, meta2)
    ok("sie steht mit code in meta, ohne tx-id", meta2.get("api_nicht_abrufbar") == 1
       and meta2.get("api_nicht_abrufbar_codes") == {"HTTP 500": 1}, meta2)
    ok("ein gescheitertes paket wird in teilen abgefragt, nur der kaputte teil einzeln",
       rufe2[0] == 62 and rufe2[1] == TEIL and rufe2[2:TEIL + 2] == [1] * TEIL and rufe2[TEIL + 2] == 12, rufe2)

    # NACHHOLLAUF 21.12.: zeitgrenze fuer den ganzen abruf, danach zaehlen mit dem, was da ist
    nz = {}
    r_z = holen(["a%03d" % k for k in range(120)], abruf_kaputt, nz, pause=0, frist=0.0, uhr=lambda: 1.0)
    ok("nach der zeitgrenze wird nichts mehr geholt, kein abbruch",
       r_z == {} and len(nz) == 120 and set(nz.values()) == {ZEIT}, (len(r_z), len(nz)))
    with tempfile.TemporaryDirectory() as d:
        bp, tp, op = os.path.join(d, "b.csv"), os.path.join(d, "tx.jsonl"), os.path.join(d, "api.jsonl")
        with open(bp, "w", encoding="utf-8") as fh:
            fh.write("outpoint,sompi,block_daa_score,is_coinbase,covenant_id,klasse,adresse,spk_version,spk_hex\n")
            fh.write("t3:0,100,1,false,%s,p2sh,,0,aa\n" % ("c0" * 32))
        open(tp, "w").close()
        m_z = laufen(bp, [tp], seit, op, abruf=abruf, zeit_max=0)
        ok("laufen schreibt auch nach der zeitgrenze eine datei und meldet sie in meta",
           os.path.exists(op) and m_z["api_zeitgrenze_erreicht"] is True
           and m_z["api_wegen_zeitgrenze_nicht_geholt"] == 1 and m_z["api_nicht_abrufbar"] == 0, m_z)

    # wiederholen: 5xx und zeitueberschreitung hoechstens zweimal, 429 viermal, 4xx einmal
    def zaehle(fehler):
        n = [0]

        def oeffnen(req, timeout=60):
            n[0] += 1
            raise fehler
        try:
            hole("/x", oeffnen=oeffnen, schlafen=lambda s: None)
        except ApiFehler:
            pass
        return n[0]
    import io
    def http(code):
        return urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(b""))
    ok("504 wird nur zweimal versucht", zaehle(http(504)) == 2, zaehle(http(504)))
    ok("zeitueberschreitung wird nur zweimal versucht", zaehle(TimeoutError()) == 2)
    ok("429 wird viermal versucht", zaehle(http(429)) == 4, zaehle(http(429)))
    ok("400 wird nicht wiederholt", zaehle(http(400)) == 1, zaehle(http(400)))

    # NACHHOLLAUF 22.12.: bei 429 dasselbe paket nach einer pause nochmal, nicht zerlegen
    rufe3, pausen = [], []
    sperre = [20, None, None]           # das zweite paket: dreimal 429, einmal mit Retry-After

    def abruf_429(pfad, daten):
        teil = daten["transactionIds"]
        rufe3.append(len(teil))
        if teil[0] == "b%05d" % BATCH and sperre:
            raise ApiFehler(pfad, "HTTP 429", sperre.pop(0))
        return [{"transaction_id": i, "block_time": 1, "inputs": [], "outputs": []} for i in teil]
    n3 = {}
    r3 = holen(["b%05d" % k for k in range(3 * BATCH)], abruf_429, n3, pause=0, schlafen=pausen.append)
    ok("nach 429 wird dasselbe paket wiederholt, nicht einzeln abgefragt",
       len(r3) == 3 * BATCH and n3 == {} and rufe3 == [BATCH] * 6, (len(r3), n3, rufe3))
    ok("die pause folgt Retry-After, sonst 30 und 60 s", [p for p in pausen if p >= 15] == [20, 30, 60], pausen)
    ok("nach 429 wird der abstand zwischen den paketen groesser und danach wieder kleiner",
       pausen[0] == 0 and pausen[-2] > pausen[-1] > 0 and max(pausen[-2:]) <= PAUSE_MAX, pausen)

    def abruf_immer_429(pfad, daten):
        raise ApiFehler(pfad, "HTTP 429")
    w4 = []
    n4 = {}
    holen(["d%03d" % k for k in range(80)], abruf_immer_429, n4, pause=0, schlafen=lambda s: None, weich=w4)
    ok("bleibt die api gesperrt, endet der abruf weich mit grund und code",
       w4 and "kein einzelfall" in w4[0] and set(n4.values()) == {"HTTP 429"}, (w4, set(n4.values())))
    n5 = {}
    uhr5 = iter([0.0] + [0.0] * 3 + [100.0] * 500)
    holen(["e%03d" % k for k in range(80)], abruf_immer_429, n5, pause=0, frist=50.0,
          uhr=lambda: next(uhr5), schlafen=lambda s: None, weich=[])
    ok("laeuft waehrend der sperre die zeitgrenze ab, stehen die tx unter zeitgrenze",
       set(n5.values()) == {ZEIT} and len(n5) == 80, set(n5.values()))
    try:
        hole("/x", oeffnen=lambda req, timeout=60: (_ for _ in ()).throw(
            urllib.error.HTTPError("u", 429, "x", {"Retry-After": "7"}, io.BytesIO(b""))), schlafen=lambda s: None)
    except ApiFehler as exc:
        ok("hole gibt Retry-After weiter", exc.warten == 7.0 and exc.code == "HTTP 429", (exc.code, exc.warten))

    # 23.12. abends: zeitgrenze richtet sich nach dem ende des jobs
    with tempfile.NamedTemporaryFile() as ev:
        st0 = os.stat(ev.name).st_mtime
        r60 = zeit_bis_jobende(ev.name, jetzt=lambda: st0 + 60 * 60)
        r_alt = zeit_bis_jobende(ev.name, jetzt=lambda: st0 + 400 * 60)
        r_spaet = zeit_bis_jobende(ev.name, jetzt=lambda: st0 + 330 * 60)
    ok("nach 60 min job bleiben 260 min fuer den abruf", r60 is not None and abs(r60 - 260 * 60) < 1, r60)
    ok("unplausibler jobstart wird nicht verwendet", r_alt is None, r_alt)
    ok("nach der reserve-grenze bleibt 0", r_spaet == 0, r_spaet)
    ok("ohne ereignisdatei keine jobgrenze", zeit_bis_jobende("/gibt/es/nicht") is None)
    alt_ws = os.environ.get("GITHUB_WORKSPACE")
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, ".git"))
        desc = os.path.join(d, ".git", "description")
        open(desc, "w").close()
        st1 = time.time() - 51 * 60
        os.utime(desc, (st1, st1))
        os.environ["GITHUB_WORKSPACE"] = d
        try:
            r_ws = zeit_bis_jobende()
        finally:
            if alt_ws is None:
                os.environ.pop("GITHUB_WORKSPACE", None)
            else:
                os.environ["GITHUB_WORKSPACE"] = alt_ws
    ok("jobstart aus .git/description im arbeitsverzeichnis", r_ws is not None and abs(r_ws - 269 * 60) < 5, r_ws)

    def abruf_weg(pfad, daten):
        raise ApiFehler(pfad, "HTTP 503")
    try:
        holen(["a%03d" % k for k in range(80)], abruf_weg, pause=0)
        weg = False
    except RuntimeError as exc:
        weg = "kein einzelfall" in str(exc)
    ok("faellt die api ganz aus, bricht der lauf weiter ab", weg)
    with tempfile.TemporaryDirectory() as d:
        bp, tp, op = os.path.join(d, "b.csv"), os.path.join(d, "tx.jsonl"), os.path.join(d, "api.jsonl")
        with open(bp, "w", encoding="utf-8") as fh:
            fh.write("outpoint,sompi,block_daa_score,is_coinbase,covenant_id,klasse,adresse,spk_version,spk_hex\n")
            for k in range(80):
                fh.write("y%02d:0,100,1,false,%s,p2sh,,0,aa\n" % (k, "c3" * 32))
        open(tp, "w").close()
        try:
            m_w = laufen(bp, [tp], seit, op, abruf=abruf_weg)
        except Exception as exc:                    # noqa: BLE001
            m_w = {"ausnahme": str(exc)}
        ok("faellt die api in laufen ganz aus, laeuft die zaehlung weiter und meta nennt den grund",
           os.path.exists(op) and (m_w.get("api_abbruch") or "").find("kein einzelfall") >= 0
           and m_w.get("lebend_erzeugende_tx_gefunden") == 0, m_w)
    try:
        raise ApiFehler("/transactions/search?x=1", "HTTP 500")
    except RuntimeError as exc:
        ok("die meldung nennt den http-code", str(exc) == "api.kaspa.org /transactions/search nicht erreichbar (HTTP 500)", str(exc))
    z, l = seite_text('<html><style>x{}</style><a href="/api/tokens">97</a><p>KCC20 Tokens</p><script>fetch("/api/v1/stats")</script></html>')
    ok("seitentext ohne skript und stil, pfade", z == ["97", "KCC20 Tokens"] and l == ["/api/tokens", "/api/v1/stats"],
       (z, l))
    sx = sauber({"ticker": "ABC", "deployer_address": "kaspa:qq", "supply": 5, "x": "kaspa:qz", "logo_url": "a",
                 "liste": [{"holders": 3, "owner": "o"}]})
    ok("sauber ohne adressen und links", sx == {"ticker": "ABC", "supply": 5, "liste": [{"holders": 3}]}, sx)
    print("%d fehler" % len(fehler))
    return 1 if fehler else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bestand")
    ap.add_argument("--tx", action="append", default=[])
    ap.add_argument("--seit", default="2026-10-21T00:00:00Z")
    ap.add_argument("--out", default="api-tx.jsonl")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--kcc20info", nargs="?", const="https://kcc20.info/")
    ap.add_argument("--kcc20info-api", nargs="?", const="https://kcc20.info")
    ap.add_argument("--token-id", action="append", default=[])
    ap.add_argument("--cursor")
    ap.add_argument("--zeitraum", nargs=2, metavar=("VON", "BIS"))
    ap.add_argument("--selbsttest", action="store_true")
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    if a.probe:
        return probe()
    if a.kcc20info:
        return kcc20info(a.kcc20info)
    if a.kcc20info_api and a.zeitraum:
        return kcc20info_zeitraum(a.kcc20info_api, *a.zeitraum)
    if a.kcc20info_api:
        return kcc20info_api(a.kcc20info_api, a.token_id, a.cursor)
    rest = zeit_bis_jobende()
    zeit_max = ZEIT_MAX if rest is None else min(ZEIT_MAX, rest)
    if rest is not None:
        print("abruf: job laeuft seit %d min, zeitgrenze des abrufs %d s"
              % ((JOB_MIN - RESERVE_MIN) - rest / 60, zeit_max), flush=True)
    laufen(a.bestand, a.tx, ms(a.seit), a.out, zeit_max=zeit_max)
    return 0


if __name__ == "__main__":
    sys.exit(main())
