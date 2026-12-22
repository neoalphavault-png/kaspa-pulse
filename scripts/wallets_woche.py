#!/usr/bin/env python3
"""wallets_woche.py, Karussell "largest balance changes of the week" (Ben, 08.12.2026).

Einmal freigegeben fuer Sa 12.12.2026 15:00, im bestehenden Takt des Memes
(karussell.yml art=meme, Entwurf Sa 13:00). An einem Samstag in FREIGABE
baut scripts/karussell_post.py dieses Karussell statt "meme, but true".
Ausgewertet wird es im Wochenrueckblick am So 13.12.2026. Ein weiterer
Samstag braucht Bens Freigabe und einen Eintrag in FREIGABE.

DIE QUELLE (Ben, 08.12.2026, Weg A)
Das Ranglisten-Archiv aus scripts/richlist_log.py, data/richlist/<datum>.top.json.gz,
der woechentliche Abzug der Top 10.000 aus GET api.kaspa.org/addresses/top
(ganze KAS, abgeschnitten). Ben hat das Archiv fuer dieses Karussell
geoeffnet. Verglichen werden die zwei letzten Sonntags-Abzuege vor dem
Posttag, Sonntag auf Sonntag. Gezeigt wird die Netto-Aenderung des
Kontostands zwischen den Abzuegen, nicht die bewegte Menge: wer 10 Mio.
raus- und 9 Mio. zurueckschickt, steht mit 1 Mio. drin. Deshalb heisst es
"balance change" und nie "moved". Gewertet werden nur Adressen, die in
beiden Abzuegen stehen. Wer neu in die Liste kam oder herausfiel, hat
keinen bekannten Stand auf der anderen Seite.

WAS NIE IM BILD ODER IN DER CAPTION STEHT (Ben, 08.12.2026)
Keine Adresse, kein Label, kein Boersenname, keine Vermutung, wem eine
Wallet gehoert. Die Wallets heissen "wallet 1" bis "wallet 5", nach der
Groesse der Aenderung. Die Adressen werden nur fuer den Abgleich der zwei
Abzuege gelesen und verlassen rangliste() nicht. Der Selbsttest prueft
jeden Text auf "kaspa:" und auf die Labels aus dem Verzeichnis.

SEITEN, Look v2 aus look_motor, 7 Seiten
  1   Titel, die zwei Stichtage
  2-6 wallet 1 bis 5, je die Aenderung in KAS, mehr oder weniger, Stichtage, Quelle
  7   Newsletter mit der Cheat-Sheet-Zeile

    python3 scripts/wallets_woche.py --fuer 2026-12-12 --out /tmp/w
    python3 scripts/wallets_woche.py --selbsttest
"""
import argparse
import datetime as dt
import gzip
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

ARCHIV = REPO / "data" / "richlist"
FREIGABE = {"2026-12-12"}
TITEL = "largest balance changes of the week"
QUELLE = "source kaspa rest api"
LISTE = "top 10,000 wallets by balance"
ANZAHL = 5
LOOKS = ("D-dunkel", "D-hell")
MONATE = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")


class Stopp(Exception):
    pass


def dran(fuer):
    return str(fuer) in FREIGABE


def tag(d, jahr=True):
    d = dt.date.fromisoformat(str(d)[:10])
    return "%d %s%s" % (d.day, MONATE[d.month - 1], " %d" % d.year if jahr else "")


def ganz(n):
    return "{:,}".format(int(n))


def stichtage(fuer, ordner=None):
    """(alt, neu): der letzte Sonntags-Abzug vor dem Posttag und der eine
    Woche davor. Beide muessen im Archiv liegen."""
    ordner = Path(ordner or ARCHIV)
    neu = dt.date.fromisoformat(str(fuer)) - dt.timedelta(days=1)
    while neu.weekday() != 6:
        neu -= dt.timedelta(days=1)
    alt = neu - dt.timedelta(days=7)
    for d in (alt, neu):
        if not (ordner / ("%s.top.json.gz" % d.isoformat())).exists():
            raise Stopp("abzug %s fehlt in %s" % (d.isoformat(), ordner.name))
    return alt.isoformat(), neu.isoformat()


def lesen(datum, ordner=None):
    """(zeitpunkt utc, {adresse: ganze kas}) aus einem Abzug."""
    roh = json.loads(gzip.open(Path(ordner or ARCHIV) / ("%s.top.json.gz" % datum)).read().decode("utf-8"))
    eintrag = roh[0] if isinstance(roh, list) else roh
    ranking = eintrag.get("ranking") or []
    if len(ranking) < 1000:
        raise Stopp("abzug %s hat nur %d eintraege" % (datum, len(ranking)))
    werte = {}
    for r in ranking:
        a, k = r.get("address"), r.get("amount")
        if not isinstance(a, str) or not isinstance(k, int) or k < 0:
            raise Stopp("abzug %s, eintrag ohne adresse oder betrag" % datum)
        werte[a] = k
    zeit = dt.datetime.fromtimestamp(eintrag["timestamp"] / 1000, dt.timezone.utc)
    return zeit, werte


def rangliste(alt, neu, n=ANZAHL):
    """Die n groessten Aenderungen zwischen zwei Abzuegen, nur Adressen in
    beiden. Gibt [{"wallet", "aenderung"}] und die Zaehlung zurueck, ohne
    Adressen."""
    beide = set(alt) & set(neu)
    if len(beide) < 1000:
        raise Stopp("nur %d adressen in beiden abzuegen" % len(beide))
    sortiert = sorted(beide, key=lambda a: (-abs(neu[a] - alt[a]), a))
    top = [{"wallet": i + 1, "aenderung": neu[a] - alt[a]} for i, a in enumerate(sortiert[:n])]
    if any(x["aenderung"] == 0 for x in top):
        raise Stopp("unter den top %d ist eine aenderung von 0" % n)
    return top, {"beide": len(beide), "nur_alt": len(set(alt) - beide), "nur_neu": len(set(neu) - beide)}


def kurz(n):
    """Die grosse Zahl auf der Seite: ab 1 Mio. in Mio. mit 2 Stellen, die
    volle Zahl steht im Label darunter (die achtstellige passt nicht in die
    Breite, look_motor FIT_JS)."""
    n = abs(int(n))
    return "%.2fM" % (n / 1e6) if n >= 10 ** 6 else ganz(n)


def richtung(x):
    return "more" if x["aenderung"] > 0 else "less"


def seiten(top, z_alt, z_neu):
    """Die Seiten als [(look, inhalt, art)] fuer look_motor."""
    import look_motor
    zeit = z_neu.strftime("%H:%M utc")
    zeitraum = "%s to %s" % (tag(z_alt, jahr=z_alt.year != z_neu.year), tag(z_neu))
    plan = [("A-papier", {
        "kicker": "the week in wallets", "titel": TITEL, "zahl": "top %d" % len(top),
        "label": "the %d wallets whose balance changed most, %s" % (len(top), zeitraum),
        "paar": (("snapshot", "%s %s" % (tag(z_alt, jahr=False), zeit)), ("snapshot", "%s %s" % (tag(z_neu, jahr=False), zeit))),
        "quelle": "%s, weekly snapshots, %s" % (LISTE, QUELLE)}, "titel")]
    for i, x in enumerate(top):
        plan.append((LOOKS[i % 2], {
            "kicker": "wallet %d of %d" % (x["wallet"], len(top)),
            "zahl": kurz(x["aenderung"]),
            "label": "%s KAS %s on %s than on %s" % (ganz(abs(x["aenderung"])), richtung(x), tag(z_neu), tag(z_alt)),
            "quelle": "balance change between 2 weekly snapshots, %s" % QUELLE}, "wallet"))
    plan.append(("A-papier", look_motor.newsletter_inhalt(cheat=True), "newsletter"))
    return plan


def bausteine(top, z_alt, z_neu):
    x = top[0]
    weg = "less" if x["aenderung"] < 0 else "more"
    return {"zahl_zuerst": "%s KAS %s in one wallet after a week" % (ganz(abs(x["aenderung"])), weg),
            "beobachtung": "one wallet ended the week with %s KAS %s" % (ganz(abs(x["aenderung"])), weg),
            "satz": "the %d largest balance changes among the %s from %s to %s, %s"
                    % (len(top), LISTE, tag(z_alt, jahr=z_alt.year != z_neu.year), tag(z_neu), QUELLE),
            "einordnung": "a balance change is the difference between 2 snapshots, not a single transfer",
            "pointe": "%d wallets, %d numbers, no names" % (len(top), len(top)),
            "frage": "which of these changes would you have guessed?"}


def caption(top, z_alt, z_neu, fuer=None, stand=None):
    import karussell
    b = bausteine(top, z_alt, z_neu)
    if fuer is None:
        return "zahl_zuerst", karussell.caption(b["zahl_zuerst"], b["satz"])
    return karussell.caption_nach_bauplan("meme", fuer, b, stand)


def texte(plan, cap=""):
    import look_motor
    return look_motor.texte(plan) + ([cap] if cap else [])


def namen(ordner=None, daten=("",)):
    """Alle Labels aus den Verzeichnissen des Archivs, fuer die Wache."""
    aus = set()
    for p in Path(ordner or ARCHIV).glob("*.names.json"):
        try:
            for e in json.loads(p.read_text(encoding="utf-8")):
                n = str(e.get("name") or "").strip()
                if len(n) >= 3 and not n.startswith("sha256:"):
                    aus.add(n.lower())
        except (ValueError, AttributeError):
            continue
    return aus


def wache(plan, cap, ordner=None):
    """Keine Adresse, kein Label, die Textregeln aus karussell."""
    import karussell
    alles = texte(plan, cap)
    # die newsletter-seite ist bens feste abschlussseite mit kurzlink, sie
    # geht durch die wachen von look_motor, nicht durch die textregeln hier
    innen = [x for x in plan if x[2] != "newsletter"]
    fehler = []
    for t in alles:
        if re.search(r"kaspa:[a-z0-9]{8,}|\bq[a-z0-9]{40,}\b", t, re.I):
            fehler.append("adresse im text")
        low = t.lower()
        for n in namen(ordner):
            if re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(n), low):
                fehler.append("label %r im text" % n[:3])
        if t in texte(plan[-1:]) and plan[-1][2] == "newsletter":
            pass
        elif re.search(r"\bmoved\b|\btransfer(?:red|s)?\b(?!,)", low) and "not a single transfer" not in low:
            fehler.append("bewegt statt kontostand in %r" % t[:40])
    fehler += karussell.text_pruefen(texte(innen)) + karussell.caption_pruefen(cap)
    return fehler


def vorbereiten(fuer, ordner=None, stand=None):
    import stimme
    if not dran(fuer):
        raise Stopp("%s ist nicht freigegeben (FREIGABE %s)" % (fuer, ", ".join(sorted(FREIGABE))))
    stand = stimme.lesen() if stand is None else stand
    alt, neu = stichtage(fuer, ordner)
    z_alt, w_alt = lesen(alt, ordner)
    z_neu, w_neu = lesen(neu, ordner)
    top, zaehlung = rangliste(w_alt, w_neu)
    plan = seiten(top, z_alt, z_neu)
    bauplan, cap = caption(top, z_alt, z_neu, fuer, stand)
    fehler = wache(plan, cap, ordner)
    if fehler:
        raise Stopp("wache, %s" % "; ".join(sorted(set(fehler))))
    vorbereiten.info = {"alt": alt, "neu": neu, "zaehlung": zaehlung, "bauplan": bauplan,
                        "aenderungen": [x["aenderung"] for x in top]}
    vorbereiten.stimm_stand = stand
    return plan, cap, bauplan


def bauen(fuer, out, speicher=None, merken=False, ordner=None, stand=None):
    """(seiten, caption, pngs) im Look v2. Gibt ss als Liste von Dicts fuer
    das Manifest zurueck, ohne Adressen."""
    import look_motor
    import look_takt
    import tagesgrafik as tg
    from playwright.sync_api import sync_playwright
    plan, cap, bauplan = vorbereiten(fuer, ordner, stand)
    bauen.bauplan, bauen.stimm_stand = bauplan, vorbereiten.stimm_stand
    sp = speicher if speicher is not None else look_takt.lesen()
    if not merken:
        sp = json.loads(json.dumps(sp))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    pngs, info = [], []
    with sync_playwright() as p:
        b = tg.chromium_start(p)
        try:
            for i, (look, inh, art) in enumerate(plan, 1):
                png = out / ("karussell-wallets-%s-%d-%s.png" % (fuer, i, look))
                try:
                    variante, _ = look_motor.seite_rendern(b, look, inh, png, sp, "karussell")
                except look_motor.Stopp as exc:
                    raise Stopp("look v2, seite %d, %s" % (i, exc))
                pngs.append(png)
                info.append({"seite": i, "look": look, "art": art, "logo": variante})
        finally:
            b.close()
    if merken and speicher is not None:
        speicher.clear()
        speicher.update(sp)
    bauen.info = {"seiten": info}
    ss = [dict(inh, art=art, seite=i) for i, (_, inh, art) in enumerate(plan, 1)]
    return ss, cap, pngs


# ------------------------------------------------------------ selbsttest

def _probe_archiv(ordner):
    """Zwei kleine Abzuege mit erfundenen Adressen, nie veroeffentlicht."""
    import random
    r = random.Random(7)
    adr = ["kaspa:q%s" % "".join(r.choice("acdefghjklmnpqrstuvwxyz023456789") for _ in range(60)) for _ in range(1300)]
    alt = {a: r.randint(1000, 10 ** 7) for a in adr[:1200]}
    neu = dict(alt)
    for a in adr[:1200]:
        neu[a] += r.randint(-500, 500)
    groesse = [-7000000, 5000000, -3000000, 2000000, -1000000]
    for a, d in zip(adr[10:15], groesse):
        neu[a] = alt[a] + d if alt[a] + d > 0 else alt[a] - d
    del neu[adr[20]]                                 # faellt heraus
    for a in adr[1200:1250]:                         # kommt neu dazu, mit riesigem stand
        neu[a] = 9 * 10 ** 8
    for d, werte, ts in (("2026-11-29", alt, 1795952209000), ("2026-12-06", neu, 1796557414000)):
        rk = [{"rank": i, "address": a, "amount": k}
              for i, (a, k) in enumerate(sorted(werte.items(), key=lambda x: -x[1]))]
        with gzip.open(Path(ordner) / ("%s.top.json.gz" % d), "wt", encoding="utf-8") as f:
            json.dump([{"timestamp": ts, "ranking": rk}], f)
    (Path(ordner) / "2026-12-06.names.json").write_text(
        json.dumps([{"address": adr[10], "name": "Probebörse"}, {"address": adr[11], "name": "sha256:ab"}]),
        encoding="utf-8")
    return adr, alt, neu, groesse


def selbsttest():
    import tempfile
    fehler = []

    def ok(name, bed, *mehr):
        print("%-4s %s%s" % ("ok" if bed else "FEHL", name, (" " + repr(mehr)) if mehr and not bed else ""))
        if not bed:
            fehler.append(name)

    with tempfile.TemporaryDirectory() as tmp:
        adr, alt, neu, groesse = _probe_archiv(tmp)
        ok("nur der 12.12. ist freigegeben", dran("2026-12-12") and not dran("2026-12-19") and not dran("2026-12-05"))
        ok("stichtage sonntag auf sonntag vor dem posttag", stichtage("2026-12-12", tmp) == ("2026-11-29", "2026-12-06"))
        ok("fehlt ein abzug, stopp", _wirft(lambda: stichtage("2026-12-19", tmp)))
        z_alt, w_alt = lesen("2026-11-29", tmp)
        z_neu, w_neu = lesen("2026-12-06", tmp)
        ok("zeitpunkt aus dem abzug, 11:43 utc", z_neu.strftime("%H:%M") == "11:43" and z_neu.tzinfo is not None)
        top, zl = rangliste(w_alt, w_neu)
        erwartet = []
        for a, d in zip(adr[10:15], groesse):
            erwartet.append(neu[a] - alt[a])
        ok("die 5 groessten aenderungen in der richtigen folge", [x["aenderung"] for x in top] == erwartet,
           [x["aenderung"] for x in top], erwartet)
        ok("wallet 1 bis 5", [x["wallet"] for x in top] == [1, 2, 3, 4, 5])
        ok("neu dazugekommene und herausgefallene zaehlen nicht mit",
           zl == {"beide": 1199, "nur_alt": 1, "nur_neu": 50} and all(abs(x["aenderung"]) < 9 * 10 ** 8 for x in top), zl)
        ok("kurz, 70.06M und 999,999", kurz(-70061738) == "70.06M" and kurz(999999) == "999,999")
        ok("rangliste traegt keine adresse", "kaspa:" not in json.dumps(top))
        plan = seiten(top, z_alt, z_neu)
        ok("7 seiten, titel, 5 wallets, newsletter",
           [x[2] for x in plan] == ["titel"] + ["wallet"] * 5 + ["newsletter"])
        ok("keine zwei gleichen looks hintereinander", all(a[0] != b[0] for a, b in zip(plan, plan[1:])))
        ok("seite 1 ohne diagramm, titel steht drauf", plan[0][1]["titel"] == TITEL and not plan[0][1].get("balken"))
        w1 = plan[1][1]
        ok("wallet-seite: rang, betrag in KAS, datum, quelle",
           w1["kicker"] == "wallet 1 of 5" and w1["zahl"] == "%.2fM" % (abs(erwartet[0]) / 1e6) and w1["label"].startswith("%s KAS " % ganz(abs(erwartet[0])))
           and "6 dec 2026" in w1["label"] and "29 nov 2026" in w1["label"] and w1["quelle"].endswith(QUELLE), w1)
        ok("weniger und mehr in worten, kein minuszeichen",
           all((" KAS less " if d < 0 else " KAS more ") in plan[i + 1][1]["label"] for i, d in enumerate(erwartet))
           and {d < 0 for d in erwartet} == {True, False}
           and not any(re.search(r"[−-]\d", t) for t in texte(plan)))
        ok("letzte seite newsletter mit cheat sheet", plan[-1][1].get("link") == "kaspapulse.com/nl"
           and "cheat sheet" in plan[-1][1].get("label2", ""))
        _, cap = caption(top, z_alt, z_neu)
        import karussell
        ok("caption besteht die regeln", not karussell.caption_pruefen(cap), karussell.caption_pruefen(cap))
        ok("caption mit stichtagen und quelle", "29 Nov" in cap and "6 Dec 2026" in cap and "Kaspa REST API" in cap, cap)
        ok("wache gruen", not wache(plan, cap, tmp), wache(plan, cap, tmp))
        import stimme
        b = bausteine(top, z_alt, z_neu)
        for pl in ("zahl_zuerst", "beobachtung"):
            c = karussell.caption(b[pl], b["satz"])
            ok("bauplan %s haelt die regeln" % pl, not karussell.caption_pruefen(c), karussell.caption_pruefen(c), c)
        for pl in ("einordnung", "pointe", "frage"):
            c = karussell.caption(b["zahl_zuerst"], b["satz"], b[pl])
            ok("bauplan %s haelt die regeln" % pl, not karussell.caption_pruefen(c), karussell.caption_pruefen(c), c)
        pl, c = karussell.caption_nach_bauplan("meme", "2026-12-12", b, {})
        ok("die stimm-regel waehlt einen der 5 bauplaene", pl in b and not karussell.caption_pruefen(c), pl)
        # die wache faengt, was nie drin stehen darf
        boese = [(lk, dict(inh, label=inh["label"] + " " + adr[10]), a) if a == "wallet" else (lk, inh, a)
                 for lk, inh, a in plan]
        ok("adresse im bild faellt auf", any("adresse" in f for f in wache(boese, cap, tmp)))
        boese = [(lk, dict(inh, kicker="probebörse"), a) if a == "wallet" else (lk, inh, a) for lk, inh, a in plan]
        ok("label im bild faellt auf", any("label" in f for f in wache(boese, cap, tmp)))
        ok("label in der caption faellt auf", any("label" in f for f in wache(plan, cap.replace("one wallet", "Probebörse"), tmp)))
        ok("maskierte labels zaehlen nicht", "sha256:ab" not in namen(tmp) and "probebörse" in namen(tmp))
        boese = [(lk, dict(inh, label="moved " + inh["label"]), a) if a == "wallet" else (lk, inh, a) for lk, inh, a in plan]
        ok("moved statt balance change faellt auf", any("bewegt" in f for f in wache(boese, cap, tmp)))
        ok("nicht freigegebener tag stoppt vor dem lesen", _wirft(lambda: vorbereiten("2026-12-19", tmp, {})))
        p2, c2, bp = vorbereiten("2026-12-12", tmp, {})
        ok("vorbereiten am 12.12. mit probe-archiv", len(p2) == 7 and c2 and vorbereiten.info["zaehlung"]["beide"] == 1199)
    # das echte archiv: gleiche form, labels geladen
    if (ARCHIV / "2026-12-06.top.json.gz").exists():
        ok("echtes archiv, stichtage fuer den 12.12.", stichtage("2026-12-12") == ("2026-11-29", "2026-12-06"))
        ok("echtes verzeichnis hat labels fuer die wache", len(namen()) >= 10)
    print("%d fehler" % len(fehler))
    return 1 if fehler else 0


def _wirft(fn):
    try:
        fn()
    except Stopp:
        return True
    return False


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--fuer", default="2026-12-12")
    ap.add_argument("--out", default="graphics/karussell")
    ap.add_argument("--selbsttest", "--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selbsttest:
        return selbsttest()
    try:
        ss, cap, pngs = bauen(a.fuer, a.out)
    except Stopp as exc:
        print("ABBRUCH %s" % exc)
        return 1
    print("wallets %s, %s auf %s, bauplan %s\n%s\n\nCAPTION\n%s"
          % (a.fuer, vorbereiten.info["alt"], vorbereiten.info["neu"], bauen.bauplan,
             "\n".join(map(str, pngs)), cap))
    return 0


if __name__ == "__main__":
    sys.exit(main())
