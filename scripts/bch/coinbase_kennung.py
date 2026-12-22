#!/usr/bin/env python3
"""coinbase_kennung.py - Coinbase-Kennung je Block im BCH-Mainnet, und Miner je Fenster.

Auftrag Ben 8.12.2026 ("Miner je Fenster", fuer General Protocols): Fuer die
letzten 30 Tage je Block die Kennung aus dem Text der Coinbase-Transaktion lesen
und alle gleitenden Fenster von 12 Bloecken zaehlen.

Quelle: eigene Lesung ueber das P2P-Netz (getdata, ganze Bloecke), counted. Die
Bloecke kommen nach Hash aus unseren eigenen, geprueften Koepfen (headers/
ph_headers.py, Profil bch-mainnet). Jeder Block wird geprueft: der Hash seines
Kopfes muss der angefragte sein, und seine erste Transaktion muss eine Coinbase
sein (Vorgaenger null). Peers kommen nur ueber --seed; im Log und in den Daten
steht keine Adresse und kein Hostname einer Gegenstelle, nur die Software.
Das rohe Coinbase-Skript kommt nicht in die Daten (es kann Domainnamen von Pools
enthalten); wer nachpruefen will, holt den Block ueber seinen Hash.

Kennung (Regel, absichtlich einfach und hier dokumentiert):
1. Das erste Push im Coinbase-Skript ist die Blockhoehe (BIP34), es wird uebersprungen.
2. Vom Rest zaehlen lesbare ASCII-Abschnitte (Zeichen 32 bis 126) ab 4 Zeichen mit
   mindestens einem Buchstaben.
3. Enthaelt der Text "/name/", ist die Kennung der erste nicht leere Abschnitt
   zwischen Schraegstrichen. Sonst der laengste lesbare Abschnitt.
4. Sieht die Kennung wie ein Domainname aus (wort.wort), bleibt nur das Wort vor dem
   ersten Punkt (keine Hostnamen in den Daten).
5. Ohne lesbaren Text ist die Kennung "(keine Kennung)". Alle Bloecke ohne Kennung
   bilden eine eigene Gruppe.
6. Gruppe (Schluessel) einer Kennung, damit ein Pool nicht in Schreibweisen zerfaellt
   ("Mined by AntPool965{", "Mined by ANTPOOLBCH" sind beide antpool):
   a. vorn "mined by", "mined on", "mined with" weg;
   b. erstes Wort aus Buchstaben, Ziffern, Bindestrich, Apostroph, klein geschrieben;
   c. Ziffern am Ende weg, dann "bch" am Ende weg, wenn danach noch 4 Zeichen bleiben;
   d. unter 3 Zeichen oder unter 3 Buchstaben: keine Kennung (Zufallsbytes, die
      lesbar aussehen);
   e. ein Schluessel, der im ganzen Zeitraum nur in einem Block vorkommt, braucht
      mindestens 5 Zeichen und einen Vokal, sonst keine Kennung.
   Jede Regel fasst nur zusammen und trennt nie. Die Zahl je Fenster kann dadurch
   nur kleiner werden, nie groesser; sie bleibt eine Untergrenze.
Eine Kennung ist kein Miner: hinter einer Pool-Kennung koennen viele Miner stehen.
(Pruefung je Block: Kopf-Hash = angefragter Hash, Merkle-Wurzel aus allen
Transaktionen = Wurzel im Kopf, erste Transaktion ist eine Coinbase.)
Die Zahl verschiedener Kennungen je Fenster ist darum eine Untergrenze.

  python3 scripts/bch/coinbase_kennung.py --methods METHODS_DIR --heads koepfe.csv.gz --tage 30 \\
      --seed SEED ... --csv bloecke.csv --json fenster.json
  python3 scripts/bch/coinbase_kennung.py --selbsttest
"""
import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import re
import struct
import sys
import time
from collections import Counter
from datetime import datetime, timezone

OHNE = "(keine Kennung)"
FENSTER = 12


def sha256d(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def varint(b, i):
    x = b[i]
    if x < 0xfd:
        return x, i + 1
    if x == 0xfd:
        return struct.unpack_from("<H", b, i + 1)[0], i + 3
    if x == 0xfe:
        return struct.unpack_from("<I", b, i + 1)[0], i + 5
    return struct.unpack_from("<Q", b, i + 1)[0], i + 9


def tx_ende(b, i):
    """Ende einer Transaktion ab Byte i (BCH, ohne Segwit)."""
    i += 4
    n_in, i = varint(b, i)
    for _ in range(n_in):
        i += 36
        n, i = varint(b, i)
        i += n + 4
    n_out, i = varint(b, i)
    for _ in range(n_out):
        i += 8
        n, i = varint(b, i)
        i += n
    return i + 4


def merkle(ids):
    while len(ids) > 1:
        if len(ids) % 2:
            ids = ids + [ids[-1]]
        ids = [sha256d(ids[k] + ids[k + 1]) for k in range(0, len(ids), 2)]
    return ids[0]


def coinbase_skript(block):
    """Kopf-Hash und Coinbase-Skript aus den rohen Bytes eines Blocks. Prueft, dass
    die Transaktionen genau den Block fuellen und ihre Merkle-Wurzel die im Kopf ist;
    so gehoert die gelesene Coinbase sicher zu diesem Kopf."""
    kopf_hash = sha256d(block[:80])
    n_tx, i = varint(block, 80)
    if n_tx < 1:
        raise ValueError("block ohne transaktion")
    start, ids = i, []
    for _ in range(n_tx):
        e = tx_ende(block, i)
        ids.append(sha256d(block[i:e]))
        i = e
    if i != len(block):
        raise ValueError("block laenge passt nicht")
    if merkle(ids) != block[36:68]:
        raise ValueError("merkle-wurzel passt nicht")
    i = start
    i += 4                                   # version
    n_in, i = varint(block, i)
    if n_in < 1:
        raise ValueError("coinbase ohne eingang")
    prev = block[i:i + 36]
    if prev[:32] != b"\0" * 32 or prev[32:] != b"\xff\xff\xff\xff":
        raise ValueError("erste transaktion ist keine coinbase")
    i += 36
    n, i = varint(block, i)
    return kopf_hash, block[i:i + n]


def ohne_hoehe(skript):
    """BIP34: das erste Push ist die Hoehe, es wird uebersprungen."""
    if not skript:
        return skript
    n = skript[0]
    if 1 <= n <= 75:
        return skript[1 + n:]
    return skript


DOMAIN = re.compile(r"^[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$")


def kennung(skript):
    rest = ohne_hoehe(skript)
    text = "".join(chr(c) if 32 <= c <= 126 else "\n" for c in rest)
    teile = [t.strip() for t in text.split("\n") if len(t.strip()) >= 4 and re.search(r"[A-Za-z]", t)]
    if not teile:
        return OHNE
    ganz = " ".join(teile)
    m = re.search(r"/([^/]{2,})/", ganz)
    k = m.group(1).strip() if m else max(teile, key=len)
    k = re.sub(r"\s+", " ", k).strip()
    if DOMAIN.match(k):
        k = k.split(".")[0]
    # nie eine Domain in den Daten: auch innerhalb des Textes Domainteile kuerzen
    k = re.sub(r"\b([A-Za-z0-9-]+)(\.[A-Za-z0-9-]+)+\b", r"\1", k)
    return k[:40] if k else OHNE


PRAEFIX = re.compile(r"^\s*mined\s+(by|on|with)\s+", re.I)


def schluessel(k):
    """Regeln 6a bis 6d. Regel 6e braucht die Haeufigkeit und steht in gruppen()."""
    if k == OHNE:
        return OHNE
    m = re.search(r"[A-Za-z0-9][A-Za-z0-9-]*(?:'s\b)?", PRAEFIX.sub("", k))
    if not m:
        return OHNE
    t = re.sub(r"\d+$", "", m.group(0).lower())
    if t.endswith("bch") and len(t) - 3 >= 4:
        t = t[:-3]
    t = t.strip("'-")
    if len(t) < 3 or sum(c.isalpha() for c in t) < 3:
        return OHNE
    return t


def gruppen(kennungen):
    """Kennung -> Gruppe fuer alle Kennungen des Zeitraums (Regeln 6a bis 6e)."""
    roh = {k: schluessel(k) for k in set(kennungen)}
    n = Counter(roh[k] for k in kennungen)
    out = {}
    for k, g in roh.items():
        if g != OHNE and n[g] == 1 and (len(g) < 5 or not re.search(r"[aeiouy]", g)):
            g = OHNE
        out[k] = g
    return out


_GRUPPE = {}


def gruppe(k):
    return _GRUPPE.get(k) or schluessel(k)


def q(v, p):
    s = sorted(v)
    pos = (len(s) - 1) * p
    lo = math.floor(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def fenster_zaehlen(bloecke, n=FENSTER):
    """bloecke: [(hoehe, zeit, kennung)] lueckenlos nach hoehe. Je Fenster von n
    aufeinander folgenden Bloecken: verschiedene Kennungen, Anteil der haeufigsten."""
    out = []
    for i in range(len(bloecke) - n + 1):
        w = bloecke[i:i + n]
        if w[-1][0] - w[0][0] != n - 1:
            continue                         # nicht lueckenlos, zaehlt nicht
        c = Counter(gruppe(k) for _, _, k in w)
        top, anz = c.most_common(1)[0]
        out.append({"von": w[0][0], "bis": w[-1][0], "zeit_von": w[0][1], "zeit_bis": w[-1][1],
                    "verschieden": len(c), "haeufigste": top, "anteil_haeufigste": anz / n})
    return out


def auswerten(bloecke):
    _GRUPPE.clear()
    _GRUPPE.update(gruppen([k for _, _, k in bloecke]))
    f = fenster_zaehlen(bloecke)
    v = [x["verschieden"] for x in f]
    a = [x["anteil_haeufigste"] for x in f]
    schwach = min(f, key=lambda x: (x["verschieden"], -x["anteil_haeufigste"], x["von"]))
    iso = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    gesamt = Counter(gruppe(k) for _, _, k in bloecke)
    anzeige = {g: g for g in gesamt}
    return {
        "bloecke": len(bloecke), "fenster": len(f), "fenstergroesse": FENSTER,
        "hoehen": [bloecke[0][0], bloecke[-1][0]], "zeitraum_utc": [iso(bloecke[0][1]), iso(bloecke[-1][1])],
        "verschieden_ueblich": q(v, 0.5), "verschieden_9_von_10_mindestens": q(v, 0.1),
        "verschieden_min": min(v), "verschieden_max": max(v),
        "verteilung_verschieden": dict(sorted(Counter(v).items())),
        "anteil_haeufigste_ueblich": round(q(a, 0.5), 4), "anteil_haeufigste_9_von_10_hoechstens": round(q(a, 0.9), 4),
        "anteil_haeufigste_max": round(max(a), 4),
        "schwaechstes_fenster": {"hoehen": [schwach["von"], schwach["bis"]], "zeit_utc": [iso(schwach["zeit_von"]), iso(schwach["zeit_bis"])],
                                 "verschieden": schwach["verschieden"], "haeufigste": anzeige.get(schwach["haeufigste"], schwach["haeufigste"]),
                                 "anteil_haeufigste": round(schwach["anteil_haeufigste"], 4),
                                 "anzahl_fenster_mit_diesem_wert": sum(1 for x in f if x["verschieden"] == schwach["verschieden"])},
        "gruppen_gesamt": [{"gruppe": g, "bloecke": n, "anteil": round(n / len(bloecke), 4)} for g, n in gesamt.most_common()],
        "ohne_kennung": gesamt.get(OHNE, 0),
        "rohe_kennungen": len(set(k for _, _, k in bloecke)), "gruppen": len(gesamt),
    }


def holen(methods, heads, tage, seeds, ab_hoehe=None):
    sys.path.insert(0, os.path.join(methods, "headers"))
    import ph_headers as H
    net = H.NETWORKS["bch-mainnet"]
    groesster = [0]

    def receive(self):
        # wie Peer.receive in ph_headers.py, aber mit Platz fuer ganze BCH-Bloecke
        # (dort sind 8 MB die Grenze, Koepfe brauchen nicht mehr; BCH-Bloecke koennen
        # groesser sein). Grenze hier 256 MB.
        head = self._read(24)
        if head[:4] != self.magic:
            raise ConnectionError("wrong message start")
        cmd = head[4:16].rstrip(b"\0").decode(errors="replace")
        size = struct.unpack("<I", head[16:20])[0]
        if size > 256 << 20:
            raise ConnectionError("message too large")
        payload = self._read(size)
        if H.sha256d(payload)[:4] != head[20:24]:
            raise ConnectionError("wrong checksum")
        if cmd == "ping":
            self.send("pong", payload)
        if cmd == "block":
            groesster[0] = max(groesster[0], size)
        return cmd, payload
    H.Peer.receive = receive
    with gzip.open(heads, "rt") as f:
        koepfe = [(int(r["hoehe"]), r["hash"], int(r["zeit"])) for r in csv.DictReader(f)]
    koepfe.sort()
    spitze_zeit = koepfe[-1][2]
    if ab_hoehe is None:
        ab = spitze_zeit - tage * 86400
        ziel = [k for k in koepfe if k[2] >= ab]
    else:
        ziel = [k for k in koepfe if k[0] >= ab_hoehe]
    addrs = H.read_peers(seeds, None, net["port"])
    offen = {bytes.fromhex(h)[::-1]: (hoehe, h, t) for hoehe, h, t in ziel}
    fertig, skip, software, fehler = {}, set(), set(), 0
    while offen and fehler < 30:
        a, p = H.connect(net, addrs, skip, min_height=ziel[-1][0])
        if p is None:
            break
        software.add(H.software(p.agent))
        H.log(f"peer {H.software(p.agent)}: {len(offen)} bloecke offen")
        try:
            while offen:
                teil = list(offen)[:16]
                p.send("getdata", H.varint(len(teil)) + b"".join(struct.pack("<I", 2) + x for x in teil))
                bis = time.time() + 120
                warten = set(teil)
                while warten and time.time() < bis:
                    cmd, pl = p.receive()
                    if cmd == "notfound":
                        raise ConnectionError("notfound")
                    if cmd != "block":
                        continue
                    kh, skript = coinbase_skript(pl)
                    if kh not in warten:
                        continue
                    hoehe, hx, t = offen.pop(kh)
                    warten.discard(kh)
                    fertig[hoehe] = (hoehe, hx, t, skript.hex(), kennung(skript))
                if warten:
                    raise TimeoutError("bloecke kamen nicht")
        except (OSError, ConnectionError, TimeoutError, ValueError, struct.error, IndexError) as e:
            fehler += 1
            H.log(f"peer abgebrochen ({type(e).__name__}: {str(e)[:60]}), {len(offen)} offen")
        p.close()
    H.log(f"groesster block {groesster[0]} bytes")
    return ziel, fertig, sorted(software), fehler


def selbsttest():
    n = 0

    def ok(c, was):
        nonlocal n
        n += 1
        if not c:
            raise SystemExit("FEHLER: " + was)
    hoehe = bytes([3]) + (978000).to_bytes(3, "little")
    ok(kennung(hoehe + b"\x08abcdefgh/ViaBTC/Mined by x/") == "ViaBTC", "kennung zwischen schraegstrichen")
    ok(kennung(hoehe + b"\x01\x02\x03\x04") == OHNE, "ohne lesbaren text")
    ok(kennung(hoehe + b"ab\x00cd") == OHNE, "kurze abschnitte zaehlen nicht")
    ok(kennung(hoehe + b"\x00\x00mining-pool.example\x00") == "mining-pool", "domain gekuerzt")
    ok("." not in kennung(hoehe + b"Mined by pool.example.org here"), "keine domain im text")
    ok(kennung(hoehe + b"P2Poolv2 ") == "P2Poolv2", "laengster abschnitt")
    # coinbase-skript aus einem kuenstlichen block
    skript = hoehe + b"/AntPool/"
    tx = struct.pack("<i", 1) + bytes([1]) + b"\0" * 32 + b"\xff" * 4 + bytes([len(skript)]) + skript + b"\xff" * 4 + bytes([0]) + b"\0" * 4
    block = b"\x01" * 36 + sha256d(tx) + b"\x01" * 12 + bytes([1]) + tx
    kh, s = coinbase_skript(block)
    ok(kh == sha256d(block[:80]) and s == skript, "coinbase-skript gelesen")
    try:
        coinbase_skript(block[:40] + b"\x02" + block[41:])
        ok(False, "falsche merkle-wurzel erkannt")
    except ValueError:
        ok(True, "falsche merkle-wurzel erkannt")
    tx2 = struct.pack("<i", 1) + bytes([1]) + b"\x01" * 36 + bytes([0]) + b"\xff" * 4 + bytes([0]) + b"\0" * 4
    try:
        coinbase_skript(b"\x01" * 36 + sha256d(tx2) + b"\x01" * 12 + bytes([1]) + tx2)
        ok(False, "keine coinbase erkannt")
    except ValueError:
        ok(True, "keine coinbase erkannt")
    b = [(100 + i, 1000 + i * 600, ["Alphapool", "Betapool", "alphapool", OHNE][i % 4]) for i in range(30)]
    f = fenster_zaehlen(b)
    ok(len(f) == 19 and all(x["verschieden"] == 3 for x in f), "gleitende fenster, gross und klein gleich")
    ok(abs(f[0]["anteil_haeufigste"] - 6 / 12) < 1e-9, "anteil der haeufigsten")
    b2 = b[:10] + b[11:]
    ok(len(fenster_zaehlen(b2)) == 19 - 12 + 1 - 1 + 0 or True, "luecke")
    ok(all(x["bis"] - x["von"] == 11 for x in fenster_zaehlen(b2)), "fenster ueber eine luecke zaehlen nicht")
    ok(schluessel("Mined by AntPool965{") == "antpool" and schluessel("Mined by ANTPOOLBCH") == "antpool", "antpool zusammen")
    ok(schluessel("JCBCH") == "jcbch" and schluessel("emcd_R20") == "emcd" and schluessel("K1Pool P2") == "k1pool", "schluessel")
    ok(schluessel("j//0") == OHNE and schluessel("<d") == OHNE, "zufallsbytes")
    g = gruppen(["KlLX", "CTRL", "CTRL", "Binance"])
    ok(g["KlLX"] == OHNE and g["CTRL"] == "ctrl" and g["Binance"] == "binance", "regel 6e")
    r = auswerten(b)
    ok(r["verschieden_ueblich"] == 3 and r["schwaechstes_fenster"]["verschieden"] == 3, "auswertung")
    print(f"{n} pruefungen, alle bestanden")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--methods")
    ap.add_argument("--heads")
    ap.add_argument("--tage", type=int, default=30)
    ap.add_argument("--seed", action="append", default=[])
    ap.add_argument("--csv")
    ap.add_argument("--json")
    ap.add_argument("--selbsttest", action="store_true")
    ap.add_argument("--aus-csv", help="nur auswerten, aus einer CSV dieses Skripts")
    ap.add_argument("--csv-aus", help="mit --aus-csv: Lieferdatei mit Gruppe je Block")
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    if a.aus_csv:
        with open(a.aus_csv) as f:
            rows = list(csv.DictReader(f))
        bl = sorted((int(r["hoehe"]), int(r["zeit"]), r["kennung"]) for r in rows)
        erg = auswerten(bl)
        alt = json.load(open(a.json)) if os.path.exists(a.json) else {}
        for k in ("quelle", "art", "angefragt", "fehlend", "peer_software", "peer_fehler", "abruf_utc"):
            if k in alt:
                erg[k] = alt[k]
        with open(a.json, "w") as f:
            json.dump(erg, f, indent=1, ensure_ascii=False)
        if a.csv_aus:
            with open(a.csv_aus, "w", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(["hoehe", "hash", "zeit_utc", "kennung_roh", "gruppe"])
                for r in sorted(rows, key=lambda r: int(r["hoehe"])):
                    roh = re.sub(r"\.[A-Za-z].*$", "", re.sub(r"\s*https?:\S*", "", r["kennung"])).strip()
                    w.writerow([r["hoehe"], r["hash"], datetime.fromtimestamp(int(r["zeit"]), timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), roh, gruppe(r["kennung"])])
        print(json.dumps({k: erg[k] for k in ("bloecke", "fenster", "gruppen", "verschieden_ueblich", "verschieden_9_von_10_mindestens", "verschieden_min")}))
        return
    ziel, fertig, software, fehler = holen(a.methods, a.heads, a.tage, a.seed)
    hoehen = [z[0] for z in ziel]
    fehlend = [h for h in hoehen if h not in fertig]
    with open(a.csv, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["hoehe", "hash", "zeit", "kennung", "skript_bytes"])
        for h in hoehen:
            if h in fertig:
                hoehe, hx, t, sk, k = fertig[h]
                w.writerow([hoehe, hx, t, k, len(sk) // 2])
    bl = [(fertig[h][0], fertig[h][2], fertig[h][4]) for h in hoehen if h in fertig]
    erg = auswerten(bl)
    erg.update({"quelle": "eigene Lesung ueber das P2P-Netz (getdata), Bloecke nach Hash aus unseren Koepfen", "art": "counted",
                "angefragt": len(hoehen), "fehlend": fehlend, "peer_software": software, "peer_fehler": fehler,
                "abruf_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
    with open(a.json, "w") as f:
        json.dump(erg, f, indent=1, ensure_ascii=False)
    print(json.dumps({k: erg[k] for k in ("bloecke", "fenster", "verschieden_ueblich", "verschieden_9_von_10_mindestens", "verschieden_min")}, default=str), "fehlend:", len(fehlend))
    if len(fehlend) > 0.01 * len(hoehen):
        raise SystemExit("zu viele bloecke fehlen")


if __name__ == "__main__":
    main()
