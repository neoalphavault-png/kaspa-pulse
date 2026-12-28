#!/usr/bin/env python3
"""Kaspa Pulse, Testnet-14: Ablage eines Tageslaufs (Ben, 27.12.2026).

Macht aus dem Ergebnis von kp-tn14 (tn14-zaehlung.json, tn14-stunden.csv)
die Ablage auf dem Branch claude/ablage-tn14, Ordner ablage/:

    ablage/<tag>-tn14.md     Kopf "FÜR DAS FENSTER", nur Summen
    ablage/<tag>-tn14.json   dieselben Zahlen maschinenlesbar
    ablage/<tag>-tn14-stunden.csv

Ohne Ergebnis schreibt es eine Ablage mit ABBRUCH und dem Grund, aber nie
ueber eine Ablage desselben Tages, die schon ein Ergebnis traegt. Kein Lauf-
Link und keine Uhrzeit des Laufs in den Dateien: ein zweiter Lauf fuer
denselben Tag mit denselben Zahlen aendert nichts (der Link steht in der
Commit-Nachricht).

    python3 scripts/tn14_ablage.py --aus DIR --tag 2026-12-28 --ablage DIR [--grund TEXT] [--version V]
    python3 scripts/tn14_ablage.py --selbsttest

Exit 0: ok, Exit 1: Ergebnis fehlt oder nicht lueckenlos (Ablage mit ABBRUCH
geschrieben, falls erlaubt), Exit 2: verbotener Inhalt gefunden, nichts geschrieben.
"""
import argparse
import csv
import io
import json
import os
import re
import sys

KOPF = "FÜR DAS FENSTER"
VERBOTEN = [
    (re.compile(r"\b[0-9a-f]{64}\b"), "hash oder tx-id"),
    (re.compile(r"kaspa(test)?:[a-z0-9]{40,}"), "adresse"),
    (re.compile(r"\b(\d{1,3}\.){3}\d{1,3}\b"), "ip"),
]


def zahl(x):
    """Tausender mit Komma, Kommazahlen mit Punkt."""
    if x is None:
        return "keine"
    if isinstance(x, float):
        ganz, _, rest = ("%.4f" % x).rstrip("0").rstrip(".").partition(".")
        return "{:,}".format(int(ganz)) + ("." + rest if rest else "")
    return "{:,}".format(x)


def verboten(text):
    return [name for muster, name in VERBOTEN if muster.search(text)]


def stunden_lesen(text):
    return list(csv.DictReader(io.StringIO(text))) if text else []


def mangel(erg):
    """Gruende, aus denen ein Ergebnis nicht als lueckenloser Tag gilt."""
    g = []
    if erg.get("kettenbloecke_ohne_daten"):
        g.append("%s kettenbloecke ohne daten" % erg["kettenbloecke_ohne_daten"])
    if erg.get("eingaenge_ohne_vorgaenger"):
        g.append("%s eingaenge ohne vorgaenger" % erg["eingaenge_ohne_vorgaenger"])
    if erg.get("minuten_mit_bloecken") != erg.get("minuten_im_fenster"):
        g.append("%s von %s minuten mit bloecken" % (erg.get("minuten_mit_bloecken"), erg.get("minuten_im_fenster")))
    if not (erg.get("pruefung") or {}).get("lueckenlos"):
        g.append("pruefung lueckenlos nicht erfuellt")
    return g


def werte_zeile(name, w):
    if not w or not w.get("anzahl"):
        return "| %s | 0 | | | | |" % name
    return "| %s | %s | %s | %s | %s | %s |" % (
        name, zahl(w["anzahl"]), zahl(w["groesse_bytes"]["median"]), zahl(w["groesse_bytes"]["max"]),
        zahl(w["compute_masse"]["median"]), zahl(w["storage_masse"]["median"]))


def ablage_text(tag, erg, stunden, version):
    m = mangel(erg)
    z = [KOPF, "", "# Testnet-14, Tageszählung %s (UTC)" % tag, ""]
    z.append("Fenster %s bis %s, %s, eigener Knoten %s. Alle Zahlen counted. Nur Summen, keine Adressen, keine Tx-IDs."
             % (erg["fenster_utc"][0], erg["fenster_utc"][1], erg.get("netz", "testnet-14"), version))
    z.append("")
    z.append("**Stand:** %s" % ("lückenlos" if not m else "NICHT LÜCKENLOS, " + "; ".join(m)))
    z += ["", "## 1. Blöcke und angenommene Tx", "",
          "| | Wert |", "|---|---|",
          "| Blöcke im Fenster | %s |" % zahl(erg["bloecke"]),
          "| Blöcke je Sekunde | %s |" % zahl(erg["bloecke_je_sekunde"]),
          "| Minuten mit Blöcken | %s von %s |" % (zahl(erg["minuten_mit_bloecken"]), zahl(erg["minuten_im_fenster"])),
          "| Kettenblöcke im Fenster | %s |" % zahl(erg["kettenbloecke_im_fenster"]),
          "| Angenommene Tx ohne Coinbase | %s |" % zahl(erg["angenommene_tx_ohne_coinbase"]),
          "| Coinbase-Tx | %s |" % zahl(erg["coinbase_tx"]),
          "", "## 2. Tx mit den neuen Opcodes", "",
          "| | Wert |", "|---|---|",
          "| Tx mit OpSphincs oder OpWotsC | %s |" % zahl(erg["tx_mit_neuem_opcode"]),
          "| davon mit OpSphincs | %s |" % zahl(erg["tx_mit_opsphincs"]),
          "| davon mit OpWotsC | %s |" % zahl(erg["tx_mit_opwotsc"]),
          "| Anteil an allen angenommenen Tx | %s %% |" % zahl(erg["anteil_neuer_opcode_prozent"]),
          "| Outputs, deren Skript einen neuen Opcode direkt trägt | %s |" % zahl(erg["outputs_mit_neuem_opcode_im_skript"]),
          "",
          "Gezählt beim Ausgeben: ein Eingang gibt ein Skript mit dem Opcode frei. Untergrenze, gesperrte und noch nicht ausgegebene Outputs sind nicht zu sehen.",
          "", "## 3. Größe und Masse", "",
          "| | Tx | Größe Median (Bytes) | Größe Max | Compute-Masse Median | Storage-Masse Median |",
          "|---|---|---|---|---|---|",
          werte_zeile("mit neuem Opcode", erg.get("tx_mit_neuem_opcode_werte")),
          werte_zeile("normal", erg.get("normale_tx_werte")),
          ""]
    if stunden:
        z += ["## Je Stunde", "", "| Stunde (UTC) | Blöcke | angenommene Tx | Tx mit neuem Opcode |", "|---|---|---|---|"]
        for s in stunden:
            z.append("| %s | %s | %s | %s |" % (s["stunde_utc"][11:16], zahl(int(s["bloecke"])), zahl(int(s["angenommene_tx"])),
                                               zahl(int(s["tx_mit_neuem_opcode"]))))
        z.append("")
    return "\n".join(z)


def abbruch_text(tag, grund, version):
    return "\n".join([KOPF, "", "# Testnet-14, Tageszählung %s (UTC)" % tag, "",
                      "**ABBRUCH.** %s" % (grund or "kein Ergebnis, Grund unbekannt"), "",
                      "Knoten %s. Für diesen Tag gibt es keine Zahlen. Der Lauf zählt nie still weiter." % version, ""])


def schon_ergebnis(pfad):
    try:
        with open(pfad, encoding="utf-8") as fh:
            t = fh.read()
    except OSError:
        return False
    return "**ABBRUCH.**" not in t


def lauf(aus, tag, ablage, grund, version):
    os.makedirs(os.path.join(ablage, "ablage"), exist_ok=True)
    basis = os.path.join(ablage, "ablage", "%s-tn14" % tag)
    jpfad = os.path.join(aus, "tn14-zaehlung.json")
    erg = None
    if os.path.exists(jpfad):
        with open(jpfad, encoding="utf-8") as fh:
            erg = json.load(fh)
    if erg is None:
        if schon_ergebnis(basis + ".md"):
            print("kein ergebnis, aber fuer %s liegt schon eine ablage mit zahlen, sie bleibt" % tag)
            return 1
        text = abbruch_text(tag, grund, version)
        if verboten(text):
            print("verbotener inhalt im abbruchtext: %s, nichts geschrieben" % verboten(text))
            return 2
        with open(basis + ".md", "w", encoding="utf-8") as fh:
            fh.write(text)
        print(text)
        return 1
    stext = ""
    spfad = os.path.join(aus, "tn14-stunden.csv")
    if os.path.exists(spfad):
        with open(spfad, encoding="utf-8") as fh:
            stext = fh.read()
    text = ablage_text(tag, erg, stunden_lesen(stext), version)
    jtext = json.dumps(dict(erg, knoten_version=version), indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    funde = verboten(text) + verboten(jtext) + verboten(stext)
    if funde:
        print("verbotener inhalt gefunden (%s), nichts geschrieben" % ", ".join(sorted(set(funde))))
        return 2
    for pfad, inhalt in ((basis + ".md", text), (basis + ".json", jtext), (basis + "-stunden.csv", stext)):
        with open(pfad, "w", encoding="utf-8") as fh:
            fh.write(inhalt)
    print(text)
    return 1 if mangel(erg) else 0


# ------------------------------------------------------------------ selbsttest

def beispiel():
    werte = {"anzahl": 3, "groesse_bytes": {"median": 9000, "mittel": 9100.0, "max": 30000, "summe": 27300},
             "compute_masse": {"median": 12000, "mittel": 1.0, "max": 1, "summe": 1},
             "storage_masse": {"median": 0, "mittel": 0.0, "max": 0, "summe": 0}}
    return {"netz": "testnet-14", "fenster_utc": ["2026-12-28T00:00:00Z", "2026-12-29T00:00:00Z"],
            "quelle": "counted by kaspa pulse, eigener knoten", "bloecke": 864012, "bloecke_je_sekunde": 10.0,
            "minuten_im_fenster": 1440, "minuten_mit_bloecken": 1440, "kettenbloecke_im_fenster": 400000,
            "kettenbloecke_ohne_daten": 0, "angenommene_tx_ohne_coinbase": 1234567, "coinbase_tx": 864000,
            "tx_mit_neuem_opcode": 3, "tx_mit_opsphincs": 2, "tx_mit_opwotsc": 1, "anteil_neuer_opcode_prozent": 0.0002,
            "outputs_mit_neuem_opcode_im_skript": 0, "eingaenge_ohne_vorgaenger": 0,
            "tx_mit_neuem_opcode_werte": werte, "normale_tx_werte": dict(werte, anzahl=1234564),
            "pruefung": {"fenster_nach_pruning_punkt": True, "kettenspitze_nach_fensterende": True, "lueckenlos": True}}


def selbsttest():
    import tempfile
    fehler = []

    def ok(name, bed, ist=None):
        if not bed:
            fehler.append(name)
            print("FEHLER", name, ist)
    ok("zahl tausender", zahl(1234567) == "1,234,567", zahl(1234567))
    ok("zahl komma", zahl(10.0) == "10" and zahl(9.987) == "9.987" and zahl(0.0002) == "0.0002" and zahl(0.0) == "0", (zahl(10.0), zahl(9.987)))
    ok("zahl gross mit komma", zahl(12345.5) == "12,345.5", zahl(12345.5))
    ok("verboten hash", verboten("a" * 64) == ["hash oder tx-id"])
    ok("verboten ip", verboten("x 10.1.2.3 y") == ["ip"])
    ok("verboten adresse", verboten("kaspatest:" + "q" * 61) == ["adresse"])
    ok("zeit ist keine ip", verboten("2026-12-28T00:00:00Z 10.0 je sekunde") == [])
    e = beispiel()
    ok("beispiel lueckenlos", mangel(e) == [], mangel(e))
    e2 = dict(e, minuten_mit_bloecken=1439)
    ok("fehlende minute erkannt", mangel(e2) == ["1439 von 1440 minuten mit bloecken"], mangel(e2))
    e3 = dict(e, kettenbloecke_ohne_daten=2, pruefung={"lueckenlos": False})
    ok("daten fehlen erkannt", len(mangel(e3)) == 2, mangel(e3))
    t = ablage_text("2026-12-28", e, [{"stunde_utc": "2026-12-28T00:00:00Z", "bloecke": "36000", "angenommene_tx": "5",
                                       "tx_mit_neuem_opcode": "0"}], "v2.3.0-tn14.1")
    ok("kopf in der ersten zeile", t.splitlines()[0] == KOPF, t.splitlines()[0])
    ok("zahlen mit komma", "864,012" in t and "1,234,567" in t and "36,000" in t)
    ok("kein verbotener inhalt", verboten(t) == [], verboten(t))
    with tempfile.TemporaryDirectory() as d:
        aus, abl = os.path.join(d, "aus"), os.path.join(d, "abl")
        os.makedirs(aus)
        r = lauf(aus, "2026-12-28", abl, "knoten nicht synchron", "v2.3.0-tn14.1")
        md = os.path.join(abl, "ablage", "2026-12-28-tn14.md")
        ok("ohne ergebnis: abbruch, exit 1", r == 1 and "**ABBRUCH.** knoten nicht synchron" in open(md).read())
        with open(os.path.join(aus, "tn14-zaehlung.json"), "w") as fh:
            json.dump(e, fh)
        with open(os.path.join(aus, "tn14-stunden.csv"), "w") as fh:
            fh.write("stunde_utc,bloecke,kettenbloecke,angenommene_tx,tx_mit_neuem_opcode\n2026-12-28T00:00:00Z,36000,1,5,0\n")
        r = lauf(aus, "2026-12-28", abl, "", "v2.3.0-tn14.1")
        erst = {f: open(os.path.join(abl, "ablage", f)).read() for f in sorted(os.listdir(os.path.join(abl, "ablage")))}
        ok("mit ergebnis: exit 0, drei dateien", r == 0 and len(erst) == 3, (r, list(erst)))
        r = lauf(aus, "2026-12-28", abl, "", "v2.3.0-tn14.1")
        zweit = {f: open(os.path.join(abl, "ablage", f)).read() for f in sorted(os.listdir(os.path.join(abl, "ablage")))}
        ok("zweiter lauf aendert nichts", erst == zweit)
        os.remove(os.path.join(aus, "tn14-zaehlung.json"))
        r = lauf(aus, "2026-12-28", abl, "spaeter abbruch", "v2.3.0-tn14.1")
        ok("abbruch ueberschreibt kein ergebnis", r == 1 and open(md).read() == erst["2026-12-28-tn14.md"])
        with open(os.path.join(aus, "tn14-zaehlung.json"), "w") as fh:
            json.dump(dict(e, netz="a" * 64), fh)
        r = lauf(aus, "2026-12-28", abl, "", "v2.3.0-tn14.1")
        ok("verbotener inhalt: exit 2, nichts geschrieben", r == 2 and open(md).read() == erst["2026-12-28-tn14.md"])
    print("%d fehler" % len(fehler))
    return 1 if fehler else 0


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--aus")
    a.add_argument("--tag")
    a.add_argument("--ablage")
    a.add_argument("--grund", default="")
    a.add_argument("--version", default="v2.3.0-tn14.1")
    a.add_argument("--selbsttest", action="store_true")
    x = a.parse_args()
    if x.selbsttest:
        return selbsttest()
    if not (x.aus and x.tag and x.ablage and re.fullmatch(r"\d{4}-\d{2}-\d{2}", x.tag)):
        a.error("--aus, --tag (JJJJ-MM-TT) und --ablage noetig")
    return lauf(x.aus, x.tag, x.ablage, x.grund, x.version)


if __name__ == "__main__":
    sys.exit(main())
