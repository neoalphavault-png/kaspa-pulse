#!/usr/bin/env python3
"""karussell.py, Instagram-Karussell zweimal die Woche (Ben, 18.10.2026).

Dieses Skript baut die Seiten und die Caption. Gepostet wird seit dem
25.10.2026 von scripts/karussell_post.py: Entwurf 2 Stunden vor dem Termin
nach #moderator-only, zum Termin ueber die Graph API, scharf nur mit der
Variable KARUSSELL_LIVE=true (Ben, 25.10.2026). Karussells gehen ohne Musik raus, die
Graph API kann keine anhaengen; bei Handposts darf Ben Pixabay-Musik dazulegen.

ZWEI FORMATE
  woche   Mo 19:00 "The week in numbers", 4 Seiten, Entwurf Mo 18:50, nach dem
          Daten-Update der Weekly Numbers um 18:40 (seit 23.11.2026, Ben, vorher
          Sa 13:00, Entwurf Sa 11:00)
          (bis 5.11.2026 Sa 11:00, Ben: nach den Instagram-Insights, 13:00
          statt 12:30, damit die Tagesgrafik um 12:30 immer zuerst kommt).
          Seite 1 ein Haken-Satz und die staerkste Zahl der Woche, die stolz
          macht. Seite 2 und 3 je eine weitere Wochenzahl mit einem Satz und
          zwei Balken, Vorwoche gegen Woche, ab null, jeder Wert am Balken.
          Seite 4 der Abbinder. Die Zahlen kommen aus der Montagsausgabe der
          Weekly Numbers (data/weekly-history.json), jede Seite traegt
          "week to <samstag>" und die Quelle.
  story   Mi 18:00 "The story of ...", 4 bis 5 Seiten, Entwurf Mi 16:00.
          Thema ist der Donnerstags-Erklaerer der Vorwoche. Die Routine
          "Donnerstags-Erklaerer vorbereiten" schreibt danach
          data/karussell-story.json, geschrieben ueber
          "python3 scripts/karussell.py story-setzen <datei> [--force]". Eine
          Datei mit gesetzter "vorlage" fuer einen Mittwoch ab heute wird
          ohne --force nicht ersetzt (Ben, 20.11.2026):
            {"mittwoch": "JJJJ-MM-TT", "stand": "JJJJ-MM-TT", "titel": "the story of ...",
             "seiten": [{"kopf": "...", "satz": "ein gedanke",
                         "zahl": "optional", "datum": "16 oct 2026",
                         "quelle": "source ... | counted by kaspa pulse"}, ...],
             "frage": "die frage am ende der caption?"}
          3 oder 4 Inhaltsseiten, dazu der Abbinder. Eine Seite mit Zahl
          braucht Datum und Quelle, jede andere traegt "as of <stand>"
          (Stand der Fakten im Erklaerer). "full explainer on YouTube" steht auf
          der Titelseite und in der Caption nur, wenn die Datei ein Feld
          "video" mit einer YouTube-Adresse traegt, sonst fehlt der Satz ganz
          (Ben, 07.12.2026). Die Adresse selbst steht nie in der Caption.

CAPTION (Ben, 25.10.2026), fuenf Bloecke: Haken mit Zahl, ein Satz mit
Stichtag und Quelle, eine Frage, "Weekly Kaspa numbers in our newsletter,
link in bio.", hoechstens fuenf Hashtags. Kein Link (caption_pruefen).

LOOK. Ein gemeinsamer Takt fuer alle Instagram-Posts (look_takt.RASTER), das
Karussell nimmt den Schritt nach der Tagesgrafik desselben Tages. Im
teal-Look tragen die Balken den Restton #178270 statt #9AF5E3 (Ben,
18.10.2026), in allen Looks steht jeder Wert als Text am Balken.

REGELN, vor dem Rendern und am gerenderten Bild erzwungen
  jede Seite 1080x1350, Groessen der Feed-Zeile (content_wache misst jede
  Seite), jede Zahl mit Datum und Quelle, "counted" nur bei eigener Zaehlung,
  fremde Reihen "source ...", kein Echtzeit-Wort, "%" statt "percent", kein
  Kursziel, kein Versprechen ueber die Zahl hinaus, Caption nach den
  Content-Regeln, Seite 1 ohne Diagramm (im Profilraster steht sie neben der
  Tagesgrafik, nie zwei Diagramme nebeneinander).

    python3 scripts/karussell.py woche --out /tmp/k [--fuer 2026-10-24] [--alle-looks]
    python3 scripts/karussell.py story --out /tmp/k [--story datei.json]
    python3 scripts/karussell.py woche --fuer 2026-10-24 --senden      Entwurf nach ops, Takt merken
    python3 scripts/karussell.py --selbsttest
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

HISTORY = REPO / "data" / "weekly-history.json"
# Adressen ab 100 KAS (Ben, 28.10.2026). Die Reihe "holders" in weekly-history
# ist Kaspalytics address/count/meaningful-balance, ihre Schwelle ist nirgends
# belegt (808,128 liegt sogar ueber der Zaehlung ab 0.01 KAS). Belegt ist die
# Schwelle der Reihe distribution/kas-threshold/100+, die steht im Pfad. Unser
# Schwellen-Log fuehrt sie taeglich als holders_100kas, dieselbe Zahl wie auf
# kaspapulse.com.
SCHWELLEN_LOG = REPO / "data" / "address-thresholds-log.json"
SCHWELLE_KAS = 100
STORY = REPO / "data" / "karussell-story.json"
ABBINDER = ("One number like this every day.", "Follow @kaspapulse")
MONATE = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
BALKEN_REST = {"teal": "#178270"}          # sonst der restton des looks
# die balken enden ueber der datumszeile, auch wenn sie zwei zeilen hat
# (unterkante 1218, zwei zeilen mono 34 sind 87 px)
BALKEN_UNTEN = 1100
# Posttermine (Ben, 25.10.2026): der Entwurf kommt 2 Stunden vorher nach
# #moderator-only, zum Termin postet scripts/karussell_post.py. Wochentag
# 0 = montag.
# schalter: einmalig Fr 6.11.2026 zum Reward Cut (Ben, 29.10.2026), look_motor.SCHALTER_TAG
# woche seit 23.11.2026 montags 19:00 nach dem daten-update der weekly numbers
# (18:40), vorher sa 13:00; am 21.11. zeigte es noch die vorwoche (Ben)
POSTZEIT = {"woche": (0, "19:00"), "story": (2, "18:00"), "meme": (5, "15:00"), "schalter": (4, "11:00")}
UHRZEIT = {a: "%s %s" % (("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")[t], hm) for a, (t, hm) in POSTZEIT.items()}
# Die Caption nach den Content-Regeln (Ben, 25.10.2026): fuenf Bloecke,
# Haken mit Zahl, ein Satz, eine Frage, die Newsletter-Zeile, hoechstens
# fuenf Hashtags, kein Link.
ZEILE_BIO = "Weekly Kaspa numbers in our newsletter, link in bio."
TAGS = "#kaspa #kas #blockdag"
MAX_TAGS = 5
UA = "kaspa-pulse-bot (+https://kaspapulse.com)"


class Stopp(Exception):
    pass


def tag(iso):
    j, m, d = str(iso).split("-")
    return "%d %s %s" % (int(d), MONATE[int(m) - 1], j)


def tag_kurz(iso):
    return " ".join(tag(iso).split()[:2])


def ganz(n):
    return "{:,}".format(int(round(n)))


# ------------------------------------------------------------ woche, zahlen

def stichtag(woche):
    """Die Weekly Numbers einer Ausgabe (Montag) stehen auf dem Samstag davor."""
    return (dt.date.fromisoformat(woche) - dt.timedelta(days=2)).isoformat()


def ausgaben_fuer(history, fuer):
    """Die Montagsausgabe derselben Woche wie der Posttag und die davor. Seit
    23.11.2026 ist der Posttag der Montag selbst, bis dahin der Samstag.
    Ohne passende Ausgabe kein Entwurf, eine alte Woche waere ein falsches
    Datum im Bild."""
    d = dt.date.fromisoformat(fuer)
    montag = (d - dt.timedelta(days=d.weekday())).isoformat()
    davor = (dt.date.fromisoformat(montag) - dt.timedelta(days=7)).isoformat()
    for i, e in enumerate(history):
        if e.get("week") == montag and i > 0:
            # die texte sagen "than a week before" und "in a week". fehlt die
            # ausgabe davor (9.11.2026: push der history gescheitert), waere der
            # vergleich zwei wochen lang und die aussage falsch (Ben, 17.11.2026)
            if history[i - 1].get("week") != davor:
                raise Stopp("keine montagsausgabe %s vor der ausgabe %s in weekly-history.json (davor "
                            "steht %s), ein wochenvergleich waere falsch"
                            % (davor, montag, history[i - 1].get("week")))
            return e, history[i - 1]
    raise Stopp("keine montagsausgabe %s in weekly-history.json (letzte %s)"
                % (montag, history[-1].get("week") if history else "-"))


def ab_100_kas(tag, log=None):
    """Adressen mit mindestens 100 KAS am Stichtag, aus dem Schwellen-Log."""
    if log is None:
        try:
            log = json.loads(Path(SCHWELLEN_LOG).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
    e = next((x for x in log.get("tage", []) if x.get("datum") == tag), None)
    return e.get("holders_100kas") if e else None


def kandidaten(jetzt, vorher, schwellen=None):
    """Die Wochenzahlen als Seiten. Keine davon ist unsere eigene Zaehlung,
    also traegt jede "source ...". werte ist (vorher, jetzt) fuer die Balken."""
    s, s0 = stichtag(jetzt["week"]), stichtag(vorher["week"])
    k = []
    if jetzt.get("hashrate") and vorher.get("hashrate"):
        d = 100 * (jetzt["hashrate"] / vorher["hashrate"] - 1)
        k.append({"id": "hashrate", "kopf": "HASHRATE", "zahl": "%.0f PH/s" % jetzt["hashrate"],
                  "satz": "network hashrate, %+.1f%% against the week to %s" % (d, tag_kurz(s0)),
                  "quelle": "source kaspa rest api", "gewicht": abs(d), "stolz": d > 0,
                  "werte": (vorher["hashrate"], jetzt["hashrate"]), "fmt": lambda v: "%.0f PH/s" % v})
    h1, h0 = ab_100_kas(s, schwellen), ab_100_kas(s0, schwellen)
    if h1 and h0:
        n = h1 - h0
        k.append({"id": "holders", "kopf": "ADDRESSES", "zahl": ganz(h1),
                  "satz": "addresses with at least %d KAS, %s%s in a week"
                          % (SCHWELLE_KAS, "+" if n >= 0 else "", ganz(n)),
                  "quelle": "source kaspalytics address counts",
                  "gewicht": abs(100 * n / h0), "stolz": n > 0,
                  "werte": (h0, h1), "fmt": ganz})
    if jetzt.get("dormant_pct") and vorher.get("dormant_pct"):
        k.append({"id": "dormant", "kopf": "SLEEPING COINS", "zahl": "%.1f%%" % jetzt["dormant_pct"],
                  "satz": "of all KAS has not moved in a year",
                  "quelle": "source kaspalytics",
                  "gewicht": abs(jetzt["dormant_pct"] - vorher["dormant_pct"]), "stolz": True,
                  "werte": (vorher["dormant_pct"], jetzt["dormant_pct"]), "fmt": lambda v: "%.2f%%" % v})
    # Keine TVL-Seite (28.10.2026): TVL ist ein Dollarbetrag, und die Textwache
    # sperrt "$" und "usd" auf jeder Seite, zu Recht (keine Preise). Die erste
    # Probe nach dem Merge von #144 stoppte genau daran ("$0.98M").
    for x in k:
        x["woche"], x["woche_vorher"] = s, s0
        x["datum"] = "week to %s · %s" % (tag(s), x["quelle"])
    return k


def waehle(kand, anzahl=3):
    """Seite 1 ist die staerkste Zahl, die stolz macht, Seite 2 und 3 die
    naechsten. Eine fallende Zahl steht nie auf Seite 1."""
    stolz = sorted([x for x in kand if x["stolz"]], key=lambda x: -x["gewicht"])
    rest = sorted([x for x in kand if not x["stolz"]], key=lambda x: -x["gewicht"])
    return (stolz + rest)[:anzahl]


def haken(erste):
    """Der Haken-Satz ueber der groessten Zahl. Kein Versprechen ueber die
    Zahl hinaus: "than ever" waere ein Rekord, belegt ist nur die Vorwoche;
    gezaehlt werden Adressen, nicht Menschen."""
    return {"hashrate": "more work secured kaspa than a week before",
            "holders": "more addresses hold at least %d KAS than a week ago" % SCHWELLE_KAS,
            "dormant": "half of all KAS has not moved in a year",
            "tvl": "more money sits on kaspa layer 2 than a week ago"}[erste["id"]]


def seiten_woche(jetzt, vorher, schwellen=None):
    k = waehle(kandidaten(jetzt, vorher, schwellen))
    if len(k) < 3:
        raise Stopp("weniger als drei wochenzahlen in der ausgabe %s" % jetzt["week"])
    s = [dict(k[0], art="haken", haken=haken(k[0]))]
    s += [dict(x, art="zahl", balken=True) for x in k[1:3]]
    s.append({"art": "abbinder", "datum": "week to %s" % tag(stichtag(jetzt["week"]))})
    for i, x in enumerate(s):
        x["seite"], x["von"] = i + 1, len(s)
    return s


# ------------------------------------------------------------ story

ERKLAERER = "full explainer on YouTube"
YOUTUBE = re.compile(r"^https://(www\.youtube\.com/(watch\?v=|shorts/|live/)|youtu\.be/)[\w-]{6,}")


def video_url(st):
    """Die YouTube-Adresse aus dem Feld "video" der Story-Datei, sonst "".
    Ohne sie gibt es kein Erklaervideo, also auch keinen Satz dazu (Ben,
    07.12.2026: zum Reward-Schritt am 5.12. gibt es keins)."""
    v = str(st.get("video") or "").strip()
    return v if YOUTUBE.match(v) else ""


def zahl_im_satz(zahl, satz):
    """True, wenn jede Ziffernfolge der grossen Zahl schon im Satz steht,
    etwa "63 s" in "missed by 63 seconds". Dann haengt der Haken die Zahl
    nicht noch einmal an (Ben, 07.12.2026)."""
    teile = re.findall(r"\d+(?:[.,]\d+)*", zahl or "")
    return bool(teile) and all(re.search(r"(?<![\d.,])%s(?![\d,]|\.\d)" % re.escape(t), satz) for t in teile)


def seiten_story(st, fuer=None):
    """Seiten aus der Story-Datei. Prueft, dass sie fuer diesen Mittwoch ist
    und dass jede Zahl Datum und Quelle traegt."""
    if fuer and st.get("mittwoch") != fuer:
        raise Stopp("story-datei ist fuer %s, nicht fuer %s" % (st.get("mittwoch"), fuer))
    inhalt = st.get("seiten") or []
    if not 3 <= len(inhalt) <= 4:
        raise Stopp("story braucht 3 oder 4 inhaltsseiten, hat %d" % len(inhalt))
    if not str(st.get("titel", "")).lower().startswith("the story of"):
        raise Stopp("titel beginnt nicht mit 'the story of'")
    try:
        stand = "as of %s" % tag(dt.date.fromisoformat(st.get("stand", "")).isoformat())
    except ValueError:
        raise Stopp("story-datei ohne gueltigen stand (JJJJ-MM-TT)")
    s = [{"art": "titel", "kopf": "THE STORY OF", "satz": st["titel"][len("the story of"):].strip(),
          "datum": stand + (" \u00b7 " + ERKLAERER if video_url(st) else "")}]
    for x in inhalt:
        if x.get("zahl") and not (x.get("datum") and x.get("quelle")):
            raise Stopp("story-seite %r hat eine zahl ohne datum oder quelle" % x.get("kopf"))
        teile = [t for t in (x.get("datum", "") or stand, x.get("quelle", "")) if t]
        s.append({"art": "gedanke", "kopf": x["kopf"].upper(), "satz": x["satz"], "zahl": x.get("zahl", ""),
                  "datum": " · ".join(teile), "quelle": x.get("quelle", "")})
    # schluss ist die newsletter-folie wie im wochen-karussell (Ben, 28.10.2026, teil 2 punkt 7)
    s.append(newsletter_seite())
    for i, x in enumerate(s):
        x["seite"], x["von"] = i + 1, len(s)
    return s


def newsletter_seite():
    """Die Newsletter-Schlussfolie, dieselben Texte wie in look_motor
    (Wochen-Karussell): ohne Engagement-Koeder, mit dem Kurzlink."""
    import look_motor
    n = look_motor.newsletter_inhalt()
    return {"art": "newsletter", "kopf": n["kicker"].upper(), "satz": n["titel"], "link": n["link"],
            "datum": n["label"]}


# ------------------------------------------------------------ html

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;background:%(grund)s;position:relative;overflow:hidden;color:%(text)s;
  font-family:'IBM Plex Sans',sans-serif;-webkit-font-smoothing:antialiased;font-feature-settings:'tnum' 1}
.kopf{position:absolute;left:60px;top:66px;font-family:'Archivo',sans-serif;font-weight:800;font-size:64px;
  line-height:1;letter-spacing:1px;white-space:nowrap}
.nr{position:absolute;right:60px;top:78px;font-family:'IBM Plex Mono',monospace;font-size:34px;color:%(text2)s}
.haken{position:absolute;left:60px;right:60px;top:190px;font-family:'Archivo',sans-serif;font-weight:800;
  font-size:76px;line-height:1.04;color:%(akzent)s}
.zahl{position:absolute;left:60px;font-family:'Archivo',sans-serif;font-weight:900;line-height:0.86;
  letter-spacing:-4px;white-space:nowrap}
.zahl .einheit{font-size:0.36em;font-weight:800;letter-spacing:0;margin-left:18px}
.satz{position:absolute;left:60px;right:60px;font-weight:500;font-size:48px;line-height:1.2;color:%(akzent)s}
.gedanke{position:absolute;left:60px;right:60px;font-family:'Archivo',sans-serif;font-weight:800;
  font-size:80px;line-height:1.06}
.datum{position:absolute;left:60px;right:60px;bottom:132px;font-family:'IBM Plex Mono',monospace;
  font-size:34px;line-height:1.28;color:%(text2)s;letter-spacing:-0.5px}
.gross{position:absolute;left:60px;right:60px;top:420px;font-family:'Archivo',sans-serif;font-weight:900;
  font-size:104px;line-height:1.02}
.folgen{position:absolute;left:60px;right:60px;top:800px;font-family:'Archivo',sans-serif;font-weight:800;
  font-size:72px;color:%(akzent)s}
.obj{position:absolute;left:0;top:0}
.sig{position:absolute;left:50%%;transform:translateX(-50%%);bottom:60px;height:48px;display:flex;
  align-items:center;gap:16px}
.sig svg{width:170px;height:48px;display:block}
"""


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace(" utc", " utc")


def balken(x, y, w, h, s, lk, look):
    """Zwei Balken ab null, Vorwoche im Restton, Woche im Akzent, jeder Wert
    darueber, das Datum darunter. Massstab ab null, damit +2.2% nicht nach
    Sprung aussieht."""
    vorher, jetzt = s["werte"]
    rest = BALKEN_REST.get(look, lk["rest"])
    oben, unten, bw, gap = 64, 52, 300, 120
    x0 = x + (w - 2 * bw - gap) / 2
    hi = max(vorher, jetzt)
    teile = []
    for i, (v, farbe, wann) in enumerate(((vorher, rest, s["woche_vorher"]), (jetzt, lk["akzent"], s["woche"]))):
        hs = max((h - oben - unten) * v / hi, 4)
        bx = x0 + i * (bw + gap)
        by = y + h - unten - hs
        textfarbe = lk["text2"] if i == 0 else lk["text"]
        teile.append("<rect x='%.1f' y='%.1f' width='%d' height='%.1f' rx='4' fill='%s'/>" % (bx, by, bw, hs, farbe))
        teile.append("<text x='%.1f' y='%.1f' fill='%s' font-size='40' font-weight='600' text-anchor='middle'>%s</text>"
                     % (bx + bw / 2, by - 16, textfarbe, esc(s["fmt"](v))))
        teile.append("<text x='%.1f' y='%.1f' fill='%s' font-size='34' text-anchor='middle'>week to %s</text>"
                     % (bx + bw / 2, y + h - 10, lk["text2"], esc(tag_kurz(wann))))
    return "".join(teile)


def seite_html(s, look):
    import look_takt
    import tagesgrafik as tg
    import wortmarke
    lk = look_takt.look(look)
    css = (look_takt.schriften_css()
           + CSS % {"grund": lk["grund"], "text": lk["text"], "text2": lk["text2"],
                    "akzent": lk["akzent"]}
           + wortmarke.css(look=look))
    # keine pulslinie mehr neben der marke: ein ornament, das wie daten aussieht (Ben, 29.10.2026)
    sig = "<div class='sig' data-rolle='fuss'>%s</div>" % wortmarke.html()
    nr = "<div class='nr'>%d/%d</div>" % (s["seite"], s["von"])
    datum = "<div class='datum'>%s</div>" % esc(s["datum"]) if s.get("datum") else ""

    def zahl_html(top):
        ziffern, einheit = tg.zahl_teilen(s["zahl"])
        zg = tg.zahlgroesse(s["zahl"])
        return zg, ("<div class='zahl' data-rolle='zahl' style='top:%dpx;font-size:%dpx'>%s%s</div>"
                    % (top, zg, esc(ziffern),
                       "<span class='einheit' data-rolle='einheit'>%s</span>" % esc(einheit) if einheit else ""))
    if s["art"] == "newsletter":
        # ohne seitenzahl: eine ziffer ohne datum stoppt die wache, und die folie traegt keine zahl
        innen = ("<div class='kopf' data-rolle='titel'>%s</div>"
                 "<div class='gross' style='top:300px;font-size:96px'>%s</div>"
                 "<div class='folgen' style='top:760px'>%s</div>%s"
                 % (esc(s["kopf"]), esc(s["satz"]), esc(s["link"]), datum))
    elif s["art"] == "abbinder":
        innen = ("<div class='kopf' data-rolle='titel'>KASPA PULSE</div>%s"
                 "<div class='gross'>%s</div><div class='folgen'>%s</div>%s"
                 % (nr, esc(ABBINDER[0]), esc(ABBINDER[1]), datum))
    elif s["art"] == "titel":
        innen = ("<div class='kopf' data-rolle='titel'>THE STORY OF</div>%s"
                 "<div class='gross' style='top:300px;color:%s'>%s</div>%s"
                 % (nr, lk["akzent"], esc(s["satz"]), datum))
    elif s["art"] == "gedanke":
        innen = "<div class='kopf' data-rolle='titel'>%s</div>%s" % (esc(s["kopf"]), nr)
        top = 220
        if s.get("zahl"):
            zg, z = zahl_html(200)
            innen += z
            top = 200 + int(zg * 0.86) + 70
        innen += "<div class='gedanke' style='top:%dpx'>%s</div>%s" % (top, esc(s["satz"]), datum)
    else:
        top_zahl = 470 if s["art"] == "haken" else 200
        zg, z = zahl_html(top_zahl)
        top_satz = top_zahl + int(zg * 0.86) + 56
        innen = ("<div class='kopf' data-rolle='titel'>%s</div>%s%s%s<div class='satz' style='top:%dpx'>%s</div>%s"
                 % ("THE WEEK IN NUMBERS" if s["art"] == "haken" else esc(s["kopf"]), nr,
                    "<div class='haken'>%s</div>" % esc(s["haken"]) if s["art"] == "haken" else "",
                    z, top_satz, esc(s["satz"]), datum))
        if s.get("balken"):
            y = top_satz + 150
            innen += ("<svg class='obj' width='1080' height='1350' viewBox='0 0 1080 1350' "
                      "font-family='IBM Plex Sans'>%s</svg>" % balken(60, y, 960, BALKEN_UNTEN - y, s, lk, look))
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'><style>%s</style></head>"
            "<body data-look='%s'>%s%s</body></html>" % (css, look, innen, sig))


# ------------------------------------------------------------ caption, texte

FRAGEN = ("which of these numbers would you have guessed?",
          "which number should we follow next week?",
          "did any of these surprise you?")


def caption(haken, satz, dritter="", tags=TAGS):
    """Die Bloecke in Bens Reihenfolge: Haken, Satz, je nach Bauplan ein
    dritter Satz oder die Frage, Newsletter-Zeile, Hashtags. Seit der
    Stimm-Regel (Ben, 07.11.2026) ohne Pflichtfrage und mit normaler
    Schreibung."""
    import stimme
    bloecke = [haken.rstrip(" .") + ".", satz.rstrip(" .") + "."]
    d = (dritter or "").strip()
    if d:
        bloecke.append(d if d.endswith("?") else d.rstrip(" .") + ".")
    return stimme.schreibung("\n\n".join(bloecke + [ZEILE_BIO, tags]))


def caption_nach_bauplan(plattform, fuer, b, stand=None):
    """Waehlt den Bauplan der Caption nach der Stimm-Regel und baut sie.

    b sind die Bausteine: "zahl_zuerst" (Haken mit der Zahl vorn; "haken"
    ersetzt ihn vor einem dritten Satz, wenn gesetzt),
    "beobachtung" (Haken mit dem Satz vorn), "satz" (Datum und Quelle),
    "datum_voran" ((Haken, Satz) mit dem Datum vorn), "einordnung",
    "pointe", "frage". Was fehlt, geht fuer diese Caption nicht. stand ist
    der Tagesstand aus data/stimme-stand.json; er wird hier nur ergaenzt,
    geschrieben wird beim Entwurf. Gibt (bauplan, caption)."""
    import stimme

    def bauen(plan):
        if plan in ("beobachtung", "zahl_zuerst"):
            return caption(b[plan], b["satz"]) if b.get(plan) else ""
        if plan == "datum_voran":
            return caption(*b[plan]) if b.get(plan) else ""
        if plan in ("einordnung", "pointe", "frage"):
            return caption(b.get("haken") or b["zahl_zuerst"], b["satz"], b[plan]) if b.get(plan) else ""
        return ""
    stand = stimme.lesen() if stand is None else stand
    return stimme.waehlen(fuer, plattform, bauen, stand, lambda t, plan: caption_pruefen(t))


def _quellen(zeilen):
    quellen = []
    for x in zeilen:
        q = "kaspalytics" if "kaspalytics" in x["quelle"] else x["quelle"].replace("source ", "")
        if q not in quellen:
            quellen.append(q)
    return quellen


def bausteine_woche(ss, nummer=0):
    zeilen = [x for x in ss if x["art"] in ("haken", "zahl")]
    quellen = _quellen(zeilen)
    erste = zeilen[0]
    weitere = " and ".join(x["kopf"].lower() for x in zeilen[1:])
    innen = ", with %s inside" % weitere if weitere else ""
    vorher = erste["fmt"](erste["werte"][0]) if erste.get("fmt") and erste.get("werte") else ""
    return {"zahl_zuerst": "%s %s" % (erste["zahl"], erste["satz"]),
            "beobachtung": "%s, %s" % (haken(erste), erste["zahl"]),
            "satz": "the week in numbers%s, week to %s, source %s" % (innen, tag(erste["woche"]),
                                                                     " and ".join(quellen)),
            "datum_voran": ("in the week to %s, %s %s" % (tag(erste["woche"]), erste["zahl"], erste["satz"]),
                            "the week in numbers%s, source %s" % (innen, " and ".join(quellen))),
            "einordnung": ("in the week to %s it was %s" % (tag(erste["woche_vorher"]), vorher)
                           if vorher and erste.get("woche_vorher") else ""),
            "pointe": "week against week, every bar from zero",
            "frage": FRAGEN[nummer % len(FRAGEN)]}


def caption_woche(ss, nummer=0, fuer=None, stand=None, mit_plan=False):
    """Die Caption des Wochen-Karussells. Ohne fuer der Bauplan
    zahl_zuerst (Probe und Selbsttest), mit fuer die Wahl nach der Stimm-Regel."""
    b = bausteine_woche(ss, nummer)
    if fuer is None:
        erg = ("zahl_zuerst", caption(b["zahl_zuerst"], b["satz"]))
    else:
        erg = caption_nach_bauplan("karussell", fuer, b, stand)
    return erg if mit_plan else erg[1]


def bausteine_story(st, ss):
    # der haken traegt die erste zahl der story mit ihrer quelle
    gedanken = [x for x in ss if x["art"] == "gedanke"]
    mit_zahl = [x for x in gedanken if x.get("zahl")]
    ohne_zahl = [x for x in gedanken if not x.get("zahl")]
    titel = st["titel"][len("the story of"):].strip()
    b = {"frage": st.get("frage") or "what would you add to this story?",
         "pointe": st.get("pointe") or "the whole story in %d pages" % len(gedanken),
         "einordnung": ohne_zahl[0]["satz"] if ohne_zahl else ""}
    yt = ", " + ERKLAERER if video_url(st) else ""
    if mit_zahl:
        x = mit_zahl[0]
        datum, _, quelle = x["datum"].partition(" \u00b7 ")
        # die grosse zahl nur anhaengen, wenn der satz sie nicht schon nennt
        doppelt = zahl_im_satz(x["zahl"], x["satz"])
        b["zahl_zuerst"] = x["satz"] if doppelt else "%s, %s" % (x["zahl"], x["satz"])
        b["beobachtung"] = x["satz"] if doppelt else "%s, %s" % (x["satz"], x["zahl"])
        # das datum nur einmal: steht tag und monat schon im titel, nennt
        # der satz nur die quelle
        tag_monat = " ".join(datum.split()[:2]).lower()
        im_titel = bool(tag_monat) and re.search(r"\b%s\b" % re.escape(tag_monat), titel.lower())
        if im_titel:
            b["satz"] = "the story of %s%s%s" % (titel, ", " + quelle if quelle else "", yt)
        else:
            b["satz"] = "the story of %s, %s%s" % (titel, x["datum"].replace(" \u00b7 ", ", "), yt)
        # auch der dritte satz nennt das datum nicht noch einmal
        if tag_monat and re.search(r"\b%s\b" % re.escape(tag_monat), b["einordnung"].lower()):
            b["einordnung"] = ""
        if quelle and not im_titel:
            b["datum_voran"] = ("on %s, %s" % (datum, b["zahl_zuerst"]),
                                "the story of %s, %s%s" % (titel, quelle, yt))
    else:
        b["zahl_zuerst"] = st["titel"]
        b["satz"] = "%s%s" % (ss[0]["datum"].split(" \u00b7 ")[0], yt)
    return b


def caption_story(st, ss, fuer=None, stand=None, mit_plan=False):
    b = bausteine_story(st, ss)
    if fuer is None:
        erg = ("frage", caption(b["zahl_zuerst"], b["satz"], b["frage"]))
    else:
        erg = caption_nach_bauplan("karussell", fuer, b, stand)
    return erg if mit_plan else erg[1]


def text_pruefen(texte):
    """Dieselben Wachen wie ueberall: pruefe_eine aus der Tagesgrafik und die
    Textregeln der content_wache (Echtzeit, %, Pfeile, Kursziele)."""
    import content_wache
    import tagesgrafik as tg
    fehler = []
    for t in texte:
        # der handle auf dem abbinder ist bens vorgabe, kein link
        for f in tg.pruefe_eine(t.replace("@kaspapulse", "@handle"), None, "karussell"):
            fehler.append("%s in %r" % (f, t[:50]))
        for f in content_wache.text_verstoesse(t):
            fehler.append("%s in %r" % (f, t[:50]))
        if re.search(r"\bcounted\b", t, re.I) and re.search(r"\bsource ", t, re.I):
            fehler.append("counted bei einer fremden quelle in %r" % t[:50])
        if re.search(r"\b(?:than ever|ever before|all.time|record|people)\b", t, re.I):
            fehler.append("versprechen ueber die zahl hinaus in %r" % t[:50])
    return fehler


def caption_pruefen(c):
    """Content-Regeln fuer die Caption (Ben, 25.10.2026). Jeder Block geht
    einzeln durch die Textwachen, damit "counted" in einem Block und eine
    fremde Quelle in einem anderen nicht verwechselt werden."""
    import content_wache
    bloecke = c.split("\n\n")
    fehler = []
    for b in bloecke[:3]:
        fehler += text_pruefen([b])
    if re.search(r"https?://|www\.|\.com\b|\.org\b|youtu\.be|youtube\.com", c, re.I):
        fehler.append("link in der caption")
    # stimm-regel (Ben, 07.11.2026): der dritte block (satz oder frage) haengt
    # am bauplan, eine pflichtfrage gibt es nicht mehr
    if len(bloecke) not in (4, 5):
        return fehler + ["caption hat %d bloecke, richtig sind 4 oder 5 (haken, satz, [dritter satz "
                         "oder frage], newsletter, hashtags)" % len(bloecke)]
    haken, satz, bio, tags = bloecke[0], bloecke[1], bloecke[-2], bloecke[-1]
    if not re.search(r"\d", haken):
        fehler.append("haken ohne zahl")
    if haken.count(". ") or satz.count(". "):
        fehler.append("haken und satz sind je ein satz")
    if c.count("?") > 1:
        fehler.append("mehr als eine frage in der caption")
    if len(bloecke) == 5 and "?" in bloecke[2] and not bloecke[2].endswith("?"):
        fehler.append("block 3 ist keine saubere frage")
    if bio != ZEILE_BIO:
        fehler.append("block 4 ist nicht die newsletter-zeile")
    t = tags.split()
    if not 1 <= len(t) <= MAX_TAGS or not all(re.fullmatch(r"#[a-z0-9]+", x) for x in t):
        fehler.append("block 5 hat %d hashtags oder anderes, erlaubt 1 bis %d" % (len(t), MAX_TAGS))
    if "#" in " ".join(bloecke[:-1]):
        fehler.append("hashtag ausserhalb des letzten blocks")
    if not content_wache.DATUM.search(haken + " " + satz):
        fehler.append("caption ohne datum")
    if not re.search(r"\bsource\b|counted by kaspa pulse", haken + " " + satz, re.I):
        fehler.append("caption ohne quelle")
    import stimme
    if len(stimme.METHODE.findall(c)) > 1:
        fehler.append("mehr als ein methoden-wort (counted, computed, source)")
    if len(c) > 2200:
        fehler.append("caption hat %d zeichen, erlaubt 2200" % len(c))
    return fehler


def seiten_texte(ss):
    return [x[k] for x in ss for k in ("haken", "satz", "datum", "zahl", "kopf") if x.get(k)] + list(ABBINDER)


# ------------------------------------------------------------ bauen, senden

def naechster(wochentag, heute=None):
    """Das naechste Datum mit diesem Wochentag (0 = montag), ab morgen."""
    heute = heute or dt.date.today()
    d = heute + dt.timedelta(days=1)
    while d.weekday() != wochentag:
        d += dt.timedelta(days=1)
    return d.isoformat()


def vorbereiten(art, fuer, history=None, story=None, teiltag=False, stand=None):
    """Seiten und Caption. Die Caption waehlt ihren Bauplan nach der
    Stimm-Regel (Ben, 07.11.2026) gegen den Tagesstand; stand ist der aus
    data/stimme-stand.json (ohne: die Datei). Der gewaehlte Bauplan steht
    danach in vorbereiten.bauplan, der ergaenzte Stand in
    vorbereiten.stimm_stand, geschrieben wird er erst beim Entwurf."""
    import stimme
    stand = stimme.lesen() if stand is None else stand
    vorbereiten.stimm_stand = stand
    if art == "schalter":
        import look_motor
        try:
            z = look_motor.schalter_zahlen(teiltag=teiltag)
        except look_motor.Stopp as exc:
            raise Stopp("schalter, %s" % exc)
        ss = look_motor.schalter_seiten(z)
        vorbereiten.bauplan, cap = look_motor.schalter_caption(z, ss, fuer=fuer, stand=stand, mit_plan=True)
        fehler = text_pruefen(seiten_texte(ss) + look_motor.texte([(None, x["inhalt"], None) for x in ss]))
        fehler += caption_pruefen(cap)
        if fehler:
            raise Stopp("textpruefung, %s" % "; ".join(fehler))
        vorbereiten.schalter = z
        return ss, cap
    if art == "woche":
        h = json.loads(Path(history or HISTORY).read_text(encoding="utf-8"))
        jetzt, vorher = ausgaben_fuer(h, fuer)
        ss = seiten_woche(jetzt, vorher)
        if v2(art, fuer):
            # dieselbe zahl hoechstens einmal pro tag auf instagram: was die
            # tagesgrafik heute zeigt, faellt aus karussell und caption raus
            import look_motor
            schon = look_motor.tagesgrafik_zahlen(fuer)
            rest = [x for x in ss if x["art"] not in ("haken", "zahl") or x.get("id") not in schon]
            if any(x["art"] in ("haken", "zahl") for x in rest):
                ss = rest
        vorbereiten.bauplan, cap = caption_woche(ss, fuer=fuer, stand=stand, mit_plan=True)
    else:
        st = json.loads(Path(story or STORY).read_text(encoding="utf-8"))
        if st.get("vorlage") == "kaspa-is":
            # "kaspa is ___" (Ben, 19.11.2026), zahlen frisch, look v2, scripts/kaspa_ist.py
            import kaspa_ist
            try:
                ss, cap, vorbereiten.bauplan = kaspa_ist.vorbereiten(st, fuer, stand=stand)
            except kaspa_ist.Stopp as exc:
                raise Stopp("kaspa is, %s" % exc)
            fehler = text_pruefen(kaspa_ist.texte(ss)) + caption_pruefen(cap) + deckblatt_pruefen(ss)
            if fehler:
                raise Stopp("textpruefung, %s" % "; ".join(fehler))
            return ss, cap
        ss = seiten_story(st, fuer)
        vorbereiten.bauplan, cap = caption_story(st, ss, fuer=fuer, stand=stand, mit_plan=True)
    fehler = text_pruefen(seiten_texte(ss)) + caption_pruefen(cap) + deckblatt_pruefen(ss)
    if fehler:
        raise Stopp("textpruefung, %s" % "; ".join(fehler))
    return ss, cap


# Look v2 (Ben, 28.10.2026): ab Sa 31.10.2026 baut look_motor das
# Wochen-Karussell, mit A, B und D, der Logo-Regel und der Newsletter-Folie.
LOOK_V2_AB = "2026-10-31"


def v2(art, fuer):
    return art == "schalter" or (art == "woche" and str(fuer) >= LOOK_V2_AB) or story_vorlage(art, fuer) == "kaspa-is"


def story_vorlage(art, fuer, pfad=None):
    """Die Vorlage der Story-Datei fuer diesen Mittwoch, sonst None."""
    if art != "story":
        return None
    try:
        st = json.loads(Path(pfad or STORY).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return st.get("vorlage") if st.get("mittwoch") == str(fuer) else None


def rendern(art, fuer, ss, looks, out, motiv=None, speicher=None, merken=False):
    """motiv: das Hintergrundmotiv aus dem Raster (look_takt.raster_motiv),
    alle Seiten eines Karussells tragen dasselbe. Ab LOOK_V2_AB geht die
    Woche an look_motor, looks und motiv gelten dort nicht."""
    if v2(art, fuer):
        import look_motor
        try:
            if art == "schalter":
                bilder, info = look_motor.karussell_schalter(fuer, ss, out, speicher, merken=merken)
            elif art == "story":
                import kaspa_ist
                try:
                    bilder, info = kaspa_ist.bilder(fuer, ss, out, speicher, merken=merken)
                except kaspa_ist.Stopp as exc:
                    raise Stopp("kaspa is, %s" % exc)
            else:
                bilder, info = look_motor.karussell_woche(fuer, ss, out, speicher, merken=merken)
        except look_motor.Stopp as exc:
            raise Stopp("look v2, %s" % exc)
        rendern.info = info
        return bilder
    import hintergrund
    import tagesgrafik as tg
    from playwright.sync_api import sync_playwright
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    bilder = []
    with sync_playwright() as p:
        b = tg.chromium_start(p)
        try:
            for lk in looks:
                for s in ss:
                    png = out / ("karussell-%s-%s-%d-%s.png" % (art, fuer, s["seite"], lk))
                    seite = seite_html(s, lk)
                    if motiv:
                        seite = hintergrund.setzen(seite, motiv, lk)
                    tg.rendern(seite, png, 0, b, "instagram")
                    bilder.append(png)
        finally:
            b.close()
    return bilder


def veto_satz(art, fuer):
    """Der Satz im Entwurf (Ben, 25.10.2026). Das Veto ist die Variable
    KARUSSELL_STOPP, wie IG_STOPP bei der Tagesgrafik."""
    return ("geht um %s raus, Veto: karussell-stopp (Variable KARUSSELL_STOPP auf %s oder immer)"
            % (POSTZEIT[art][1], fuer))


def deckblatt_pruefen(ss):
    """Nie zwei Diagramme nebeneinander (Ben, 25.10.2026). Im Profilraster
    steht nur Seite 1, neben der Tagesgrafik, die oft ein Diagramm ist.
    Seite 1 traegt deshalb nie ein Diagramm, und keine Seite mehr als eins."""
    fehler = []
    if ss and ss[0].get("balken"):
        fehler.append("seite 1 traegt ein diagramm, im raster stuende es neben der tagesgrafik")
    return fehler


def ops_senden(art, fuer, look, bilder, cap, vor=""):
    """Der Entwurf zur Info nach #ops-log (Art "log" in scripts/ops_melden.py),
    Text und alle Seiten in einer Nachricht. Gepostet wird automatisch, Ben
    muss nichts tun, er kann mit dem Veto-Satz stoppen."""
    import look_takt
    import ops_melden
    inhalt = (vor + "%sENTWURF karussell %s fuer %s, look %s, %d seiten in der reihenfolge der bilder, ohne musik.\n"
              "%s\n\nCAPTION\n```\n%s\n```"
              % ("TROCKENLAUF (ZIEL=moderator). " if look_takt.trockenlauf() else "",
                 art, fuer, look, len(bilder), veto_satz(art, fuer), cap))
    return ops_melden.log(inhalt, [(b, "image/png") for b in bilder[:10]], "karussell-entwurf")


def entwurf(art, fuer, out, senden=False, alle_looks=False, look="", speicher_pfad=None):
    """Baut den Entwurf im Look aus dem Raster-Takt. Mit senden geht er nach
    #ops-log und der Takt wird gemerkt (die Bilder tragen diesen Look,
    Ben postet genau sie)."""
    import look_takt
    ss, cap = vorbereiten(art, fuer)
    sp = look_takt.lesen(speicher_pfad)
    lk = look or look_takt.raster_faellig(sp, "karussell", fuer)[1]
    looks = ("dunkel", "hell", "teal") if alle_looks else (lk,)
    import hintergrund
    bilder = rendern(art, fuer, ss, looks, out,
                     look_takt.raster_motiv(sp, "karussell", fuer) if hintergrund.aktiv(fuer) else None)
    Path(out, "karussell-%s-%s-caption.txt" % (art, fuer)).write_text(cap + "\n", encoding="utf-8")
    if senden:
        ops_senden(art, fuer, lk, [b for b in bilder if b.stem.endswith("-" + lk)], cap)
        look_takt.raster_merken(sp, "karussell", fuer)
        look_takt.schreiben(sp, speicher_pfad)
        import stimme
        stimme.schreiben(vorbereiten.stimm_stand, heute=fuer)
    return ss, cap, bilder, lk


# ------------------------------------------------------------ selbsttest

PROBE_STORY = {
    # nur fuer den selbsttest und den kontaktbogen, nie veroeffentlicht
    "mittwoch": "2026-10-28", "stand": "2026-10-22", "titel": "the story of the monthly reward cut",
    "seiten": [
        {"kopf": "every month", "satz": "kaspa pays miners a little less each month, by design"},
        {"kopf": "the step", "satz": "the reward per block fell to this on 5 oct", "zahl": "2.06 KAS",
         "datum": "5 oct 2026", "quelle": "counted by kaspa pulse from the emission schedule"},
        {"kopf": "half in a year", "satz": "a year of steps leaves the reward at half of what it was"},
        {"kopf": "why it matters", "satz": "new supply shrinks on a fixed path that anyone can check"}],
    "frage": "did you know the cut comes every month?",
    "video": "https://youtu.be/probe-nur-selbsttest"}


def selbsttest():
    fehler = 0

    def ok(name, bed):
        nonlocal fehler
        print("%-4s %s" % ("ok" if bed else "FEHL", name))
        fehler += 0 if bed else 1

    a = {"week": "2026-10-05", "hashrate": 354.49, "holders": 800919.0, "dormant_pct": 50.62,
         "tvl_total": 1386405.34}
    b = {"week": "2026-10-12", "hashrate": 362.36, "holders": 802817.0, "dormant_pct": 51.3,
         "tvl_total": 1244205.59}
    sl = {"tage": [{"datum": "2026-10-03", "holders_100kas": 292500, "holders_mean": 800919},
                   {"datum": "2026-10-10", "holders_100kas": 293978, "holders_mean": 802817}]}
    ss = seiten_woche(b, a, sl)
    ok("vier seiten, die letzte ist der abbinder", len(ss) == 4 and ss[-1]["art"] == "abbinder")
    adr = next(x for x in ss if x["id"] == "holders")
    ok("adressen-folie nur mit schwelle, ab 100 KAS aus dem schwellen-log",
       adr["zahl"] == "293,978" and "at least 100 KAS" in adr["satz"] and "at least 100 KAS" in haken(adr))
    ok("ohne schwellen-log keine adressen-folie",
       all(x.get("id") != "holders" for x in kandidaten(b, a, {"tage": []})))
    import content_wache
    ok("keine ungenauen mengenwoerter in den texten",
       not any(content_wache.ungenau(t) for t in seiten_texte(ss) + [haken(adr)]))
    ok("seite 1 ist eine zahl, die stolz macht (%s)" % ss[0]["id"], ss[0]["stolz"] and ss[0]["id"] != "tvl")
    ok("jede seite traegt week to 10 oct 2026", all("week to 10 oct 2026" in x["datum"] for x in ss))
    ok("seite 2 und 3 mit balken, vorwoche gegen woche",
       all(x.get("balken") and len(x["werte"]) == 2 for x in ss[1:3]))
    ok("stichtag ist der samstag vor der ausgabe", stichtag("2026-10-12") == "2026-10-10")
    ok("ausgabe fuer sa 17.10. ist die vom 12.10.",
       ausgaben_fuer([a, b], "2026-10-17")[0]["week"] == "2026-10-12")
    try:
        ausgaben_fuer([a, b], "2026-10-24")
        ok("ohne montagsausgabe der woche kein entwurf", False)
    except Stopp:
        ok("ohne montagsausgabe der woche kein entwurf", True)
    # der fall vom 14.11.2026: am 9.11. ging der post raus, die history nicht
    h14 = [{"week": "2026-10-26"}, {"week": "2026-11-02"}]
    try:
        ausgaben_fuer(h14, "2026-11-14")
        ok("14.11., ausgabe 9.11. fehlt in der history, kein entwurf", False)
    except Stopp as exc:
        ok("14.11., ausgabe 9.11. fehlt in der history, kein entwurf",
           "keine montagsausgabe 2026-11-09" in str(exc))
    try:
        ausgaben_fuer(h14 + [{"week": "2026-11-16"}], "2026-11-21")
        ok("21.11. mit luecke davor, kein zwei-wochen-vergleich als wochenvergleich", False)
    except Stopp as exc:
        ok("21.11. mit luecke davor, kein zwei-wochen-vergleich als wochenvergleich",
           "keine montagsausgabe 2026-11-09 vor der ausgabe 2026-11-16" in str(exc))
    j, v = ausgaben_fuer(h14 + [{"week": "2026-11-09"}, {"week": "2026-11-16"}], "2026-11-21")
    ok("21.11. mit beiden ausgaben, 16.11. gegen 9.11.", (j["week"], v["week"]) == ("2026-11-16", "2026-11-09"))
    ok("texte halten die wachen", not text_pruefen(seiten_texte(ss)))
    c = caption_woche(ss)
    ok("caption nach den content-regeln (%s)" % "; ".join(caption_pruefen(c)), not caption_pruefen(c))
    bl = c.split("\n\n")
    ok("vier bloecke ohne frage, haken mit zahl, newsletter, hashtags",
       len(bl) == 4 and re.search(r"\d", bl[0]) and "?" not in c and bl[2] == ZEILE_BIO
       and bl[3].startswith("#"))
    # stimm-regel (Ben, 07.11.2026): bauplan je tag, keiner zweimal, frage nur beim bauplan frage
    import stimme
    belegt = {"instagram": "zahl_zuerst", "x": "einordnung", "threads": "beobachtung", "discord": "pointe"}
    for fuer in ("2026-11-07", "2026-11-14", "2026-11-21", "2026-11-28"):
        st = {"tage": {fuer: dict(belegt)}}
        plan, cw = caption_woche(ss, fuer=fuer, stand=st, mit_plan=True)
        ok("woche %s, bauplan %s frei und gruen (%s)" % (fuer, plan, "; ".join(caption_pruefen(cw) +
                                                                      stimme.regel_verstoesse(cw, plan))),
           plan not in belegt.values() and not caption_pruefen(cw) and not stimme.regel_verstoesse(cw, plan)
           and cw.count("?") == (1 if plan == "frage" else 0))
    alle = set()
    for plan in stimme.BAUPLAENE:
        # alle anderen bauplaene sind am tag schon vergeben, nur plan ist frei
        st = {"tage": {"2026-11-07": {"k%d" % i: p for i, p in enumerate(stimme.BAUPLAENE) if p != plan}}}
        try:
            alle.add(caption_woche(ss, fuer="2026-11-07", stand=st, mit_plan=True)[0])
        except stimme.StimmeStopp:
            pass
    ok("die woche kann mindestens 5 bauplaene (%s)" % ", ".join(sorted(alle)), len(alle) >= 5)
    ok("caption mit zwei methoden-woertern faellt auf",
       bool(caption_pruefen(c.replace(ZEILE_BIO, "Counted by Kaspa Pulse. " + ZEILE_BIO))))
    ok("caption ist gross geschrieben", not stimme.klein_verstoesse(c))
    ok("sechs hashtags fallen auf", bool(caption_pruefen(c.replace(TAGS, TAGS + " #a #b #c"))))
    ok("caption ohne quelle faellt auf", bool(caption_pruefen(c.replace("source ", "from "))))
    ok("deckblatt ohne diagramm", not deckblatt_pruefen(ss) and bool(deckblatt_pruefen(ss[1:])))
    ok("entwurf nennt postzeit und veto", veto_satz("woche", "2026-11-02")
       .startswith("geht um 19:00 raus, Veto: karussell-stopp"))
    ok("montags-karussell nimmt die ausgabe desselben montags", ausgaben_fuer(
        [{"week": "2026-11-09"}, {"week": "2026-11-16"}, {"week": "2026-11-23"}], "2026-11-23")[0]["week"] == "2026-11-23")
    ok("caption mit link faellt auf", bool(caption_pruefen(c + " kaspapulse.com/ig")))
    ok("echtzeit faellt auf", bool(text_pruefen(["hashrate right now at 360 PH/s on 10 oct"])))
    ok("counted bei fremder quelle faellt auf", bool(text_pruefen(["week to 10 oct, counted · source defillama"])))
    ok("than ever faellt auf", bool(text_pruefen(["more work than ever on 10 oct"])))
    ok("kein haken verspricht einen rekord", not text_pruefen([haken(x) for x in kandidaten(b, a)]))
    st = seiten_story(PROBE_STORY, "2026-10-28")
    ok("story mit titel, vier gedanken und newsletter-folie", len(st) == 6 and st[0]["art"] == "titel"
       and st[-1]["art"] == "newsletter" and st[-1]["link"] == "kaspapulse.com/nl")
    ok("jede story-seite mit zahl traegt ein datum", all(re.search(r"\d{1,2} [a-z]{3} \d{4}", x["datum"])
                                                         for x in st if x["art"] != "newsletter"))
    ok("newsletter-folie ohne engagement-koeder", not re.search(
        r"(?i)\b(follow|like|share|comment|tag a)\b", " ".join(str(v) for v in st[-1].values())))
    ok("story-texte halten die wachen", not text_pruefen(seiten_texte(st)))
    cs = caption_story(PROBE_STORY, st)
    ok("story-caption nennt das video ohne link (%s)" % "; ".join(caption_pruefen(cs)),
       "full explainer on YouTube" in cs and not caption_pruefen(cs))
    # ohne "video" kein erklaervideo, weder auf der titelseite noch in der
    # caption (Ben, 07.12.2026)
    for name, ohne in (("ohne video", {k: v for k, v in PROBE_STORY.items() if k != "video"}),
                       ("video ohne youtube-adresse", dict(PROBE_STORY, video="https://example.com/v"))):
        so = seiten_story(ohne, "2026-10-28")
        co = caption_story(ohne, so)
        ok("story %s nennt kein erklaervideo, titel %r %s" % (name, so[0]["datum"], caption_pruefen(co)),
           "youtube" not in (so[0]["datum"] + co).lower() and "explainer" not in (so[0]["datum"] + co).lower()
           and so[0]["datum"] == "as of 22 oct 2026" and not caption_pruefen(co))
    ok("die video-adresse steht nie in der caption", "youtu" not in cs.replace("YouTube", ""))
    # keine doppelten angaben im haken und im satz (Ben, 07.12.2026, story 9.12.)
    doppel = dict({k: v for k, v in PROBE_STORY.items() if k != "video"},
                  titel="the story of the reward step on 5 dec", stand="2026-12-05",
                  seiten=[{"kopf": "the step", "satz": "the reward step landed on 5 dec at 00:32 UTC and 31 seconds",
                           "datum": "5 dec 2026", "quelle": "counted on our own node"},
                          {"kopf": "7 days out", "satz": "our forecast from 7 days out missed by 63 seconds",
                           "zahl": "63 s", "datum": "5 dec 2026", "quelle": "counted by kaspa pulse"},
                          {"kopf": "the band", "satz": "2 of 4 forecasts landed inside their band",
                           "zahl": "2 of 4", "datum": "5 dec 2026", "quelle": "counted by kaspa pulse"}])
    bd = bausteine_story(doppel, seiten_story(doppel))
    ok("haken haengt die zahl nicht an, wenn der satz sie nennt (%r)" % bd["zahl_zuerst"],
       bd["zahl_zuerst"] == bd["beobachtung"] == "our forecast from 7 days out missed by 63 seconds")
    ok("datum nur einmal, wenn der titel es traegt (%r)" % bd["satz"],
       bd["satz"] == "the story of the reward step on 5 dec, counted by kaspa pulse" and "datum_voran" not in bd)
    ok("einordnung faellt weg, wenn sie das datum wiederholt", bd["einordnung"] == "")
    cd = caption_story(doppel, seiten_story(doppel))
    ok("caption ohne doppelte angaben haelt die regeln (%s)" % "; ".join(caption_pruefen(cd)),
       not caption_pruefen(cd) and ", 63 s" not in cd and cd.lower().count("5 dec") == 1)
    ok("zahl im satz erkennt 1.84 nicht in 1.849 und 63 nicht in 630",
       zahl_im_satz("63 s", "missed by 63 seconds") and not zahl_im_satz("63 s", "missed by 630 seconds")
       and not zahl_im_satz("1.84 KAS", "pays 1.849 KAS") and zahl_im_satz("2 of 4", "2 of 4 landed")
       and not zahl_im_satz("2.06 KAS", "the reward per block fell to this on 5 oct"))
    bp = bausteine_story(PROBE_STORY, st)
    ok("ohne doppel bleibt die zahl am haken und das datum im satz",
       bp["zahl_zuerst"].startswith("2.06 KAS, ") and "5 oct 2026" in bp["satz"] and "datum_voran" in bp)
    for name, kaputt in (("falscher mittwoch", dict(PROBE_STORY, mittwoch="2026-10-21")),
                         ("zahl ohne quelle", dict(PROBE_STORY, seiten=[dict(PROBE_STORY["seiten"][1], quelle="")]
                                                   + PROBE_STORY["seiten"][:3])),
                         ("zu viele seiten", dict(PROBE_STORY, seiten=PROBE_STORY["seiten"] * 2)),
                         ("fehlender stand", dict(PROBE_STORY, stand=""))):
        try:
            seiten_story(kaputt, "2026-10-28")
            ok("story stoppt bei %s" % name, False)
        except Stopp:
            ok("story stoppt bei %s" % name, True)
    ok("naechster samstag nach freitag 23.10. ist der 24.10.",
       naechster(5, dt.date(2026, 10, 23)) == "2026-10-24")
    # schutz der story-datei (Ben, 20.11.2026)
    import tempfile as _tf
    sp = Path(_tf.mkdtemp(prefix="story-")) / "karussell-story.json"
    sp.write_text(json.dumps({"mittwoch": "2026-11-25", "vorlage": "kaspa-is"}), encoding="utf-8")
    neu = {"mittwoch": "2026-11-25", "titel": "the story of something else"}
    try:
        story_schreiben(neu, sp, heute=dt.date(2026, 11, 20))
        geschuetzt = False
    except Stopp:
        geschuetzt = True
    ok("vorlage fuer einen kommenden mittwoch wird nicht ersetzt", geschuetzt
       and json.loads(sp.read_text())["vorlage"] == "kaspa-is")
    ok("am mittwoch selbst auch nicht", _wirft(lambda: story_schreiben(neu, sp, heute=dt.date(2026, 11, 25))))
    story_schreiben(neu, sp, heute=dt.date(2026, 11, 26))
    ok("nach dem mittwoch darf die naechste story kommen", json.loads(sp.read_text())["titel"].endswith("else"))
    sp.write_text(json.dumps({"mittwoch": "2026-11-25", "vorlage": "kaspa-is"}), encoding="utf-8")
    story_schreiben(neu, sp, force=True, heute=dt.date(2026, 11, 20))
    ok("mit force geht es", "vorlage" not in json.loads(sp.read_text()))
    sp.write_text(json.dumps({"mittwoch": "2026-11-25", "titel": "the story of x"}), encoding="utf-8")
    story_schreiben(neu, sp, heute=dt.date(2026, 11, 20))
    ok("eine story ohne vorlage darf ersetzt werden", json.loads(sp.read_text())["titel"].endswith("else"))
    print("%d fehler" % fehler)
    return 1 if fehler else 0


def _wirft(fn):
    try:
        fn()
        return False
    except Stopp:
        return True


def story_schreiben(daten, pfad=None, force=False, heute=None):
    """Schreibt data/karussell-story.json, aber nie ueber eine Datei mit
    gesetzter "vorlage" fuer einen Mittwoch, der heute oder spaeter liegt,
    ausser mit force (Ben, 20.11.2026). So ersetzt die Routine
    "Donnerstags-Erklaerer vorbereiten" die Vorlage "kaspa is" fuer den
    25.11. nicht. Gibt den Pfad zurueck."""
    pfad = Path(pfad or STORY)
    heute = heute or dt.datetime.now(dt.timezone.utc).date()
    try:
        alt = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        alt = {}
    if alt.get("vorlage") and not force:
        try:
            mi = dt.date.fromisoformat(str(alt.get("mittwoch", "")))
        except ValueError:
            mi = None
        if mi and mi >= heute:
            raise Stopp("story-datei traegt die vorlage %r fuer mittwoch %s, das ist heute oder spaeter. "
                        "nicht ueberschrieben, mit --force geht es trotzdem" % (alt["vorlage"], mi))
    pfad.write_text(json.dumps(daten, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return pfad


def main(argv=None):
    ap = argparse.ArgumentParser()
    if argv is None:
        argv = sys.argv[1:]
    if argv[:1] == ["story-setzen"]:
        # python3 scripts/karussell.py story-setzen neue-story.json [--force]
        sp = argparse.ArgumentParser(prog="karussell.py story-setzen")
        sp.add_argument("datei")
        sp.add_argument("--force", action="store_true")
        b = sp.parse_args(argv[1:])
        try:
            ziel = story_schreiben(json.loads(Path(b.datei).read_text(encoding="utf-8")), force=b.force)
        except Stopp as exc:
            print("ABBRUCH %s" % exc)
            return 1
        print("story-datei geschrieben, %s" % ziel)
        return 0
    ap.add_argument("art", nargs="?", choices=["woche", "story"])
    ap.add_argument("--fuer", default="", help="post-datum JJJJ-MM-TT, ohne: der naechste sa bzw. mi")
    ap.add_argument("--out", default="graphics/karussell")
    ap.add_argument("--look", default="", help="ohne: der look aus dem raster-takt")
    ap.add_argument("--alle-looks", action="store_true", help="fuer den kontaktbogen")
    ap.add_argument("--story", default="", help="story-datei, ohne: data/karussell-story.json")
    ap.add_argument("--senden", action="store_true", help="entwurf nach #moderator-only, takt merken")
    ap.add_argument("--selbsttest", "--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selbsttest:
        return selbsttest()
    if not a.art:
        ap.print_help()
        return 2
    global STORY
    if a.story:
        STORY = Path(a.story)
    fuer = a.fuer or naechster(5 if a.art == "woche" else 2)
    try:
        ss, cap, bilder, lk = entwurf(a.art, fuer, a.out, a.senden, a.alle_looks, a.look)
    except Exception as exc:                      # Stopp hier, Stop aus der bild-wache
        if type(exc).__name__ not in ("Stopp", "Stop"):
            raise
        print("ABBRUCH %s" % exc)
        return 1
    print("karussell %s fuer %s, look %s\n%s\n\nCAPTION\n%s" % (a.art, fuer, lk, "\n".join(map(str, bilder)), cap))
    return 0


if __name__ == "__main__":
    sys.exit(main())
