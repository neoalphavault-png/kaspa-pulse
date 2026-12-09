#!/usr/bin/env python3
"""karussell_post.py, Karussell und Meme automatisch auf Instagram (Ben, 25.10.2026).

Bis zum 24.10.2026 baute karussell.yml nur Entwuerfe nach #moderator-only,
gepostet hat sie niemand. Ab jetzt laeuft jeder Termin in zwei Schritten:

  entwurf   2 Stunden vor dem Post. Baut die Seiten im Look aus dem
            gemeinsamen Instagram-Raster (data/look-takt.json), prueft Texte
            und Caption, schickt Bilder und Caption nach #moderator-only mit
            dem Satz "geht um HH:MM raus, Veto: karussell-stopp" und legt
            alles als Artefakt ab (karussell-entwurf-<art>-<datum>), mit
            einer Pruefsumme je Bild.
  posten    zum Postzeitpunkt. Holt GENAU die Bilder aus dem Entwurf (nichts
            wird neu gebaut, das Meme misst sonst eine andere Blockrate),
            macht JPEGs daraus, legt sie kurz als Release-Anhang in
            neoalphavault-png/kaspapulse-media ab (wie die Reels), legt die
            Container an (Karussell bis 10 Seiten, Einzelbild fuer eine
            Seite) und veroeffentlicht nur, wenn alles gruen ist. Danach
            sind die Anhaenge wieder weg, auch wenn vorher etwas scheitert.
  probe     beides in einem Lauf, nie veroeffentlicht, nichts gemerkt. Der
            Vorschau-Lauf, nach dem Ben KARUSSELL_LIVE setzt.

TERMINE (karussell.POSTZEIT): woche Mo 19:00 (seit 23.11.2026, vorher Sa 13:00), story Mi 18:00, meme Sa 15:00,
einmalig schalter Fr 6.11.2026 11:00 (Reward Cut), Entwurf jeweils 2 Stunden vorher. Der Takt kommt von c2.

SCHARF nur, wenn alles zusammenkommt:
  - der Lauf kommt vom Takt (--start takt). Von Hand ist immer trocken.
  - die Variable KARUSSELL_LIVE steht auf true (auch ja, yes, 1).
  - kein Stopp: KARUSSELL_STOPP steht weder auf dem Postdatum noch auf
    "immer" (Notbremse wie IG_STOPP bei der Tagesgrafik).
  - der Takt liegt im Fenster, 15 Minuten vor bis 90 Minuten nach der
    Postzeit, und das Postdatum ist heute in Berlin.
  - dieser Termin ist noch nicht gepostet (data/karussell-log.json).
Trocken heisst: Container anlegen und pruefen, nicht veroeffentlichen.

MEME. Ein Motiv geht nur einmal raus. Ist das Motiv aus meme_wahr.MOTIV schon
gepostet, kommt kein Entwurf, nur eine Zeile nach #moderator-only, dass ein
neues Motiv fehlt. Kein Meme ist besser als dasselbe Meme jede Woche.

TOP 5 WALLETS (Ben, 08.12.2026). An einem Samstag in wallets_woche.FREIGABE
(nur Sa 12.12.2026) baut der Meme-Takt statt des Memes das Karussell
"largest balance changes of the week" aus scripts/wallets_woche.py. Art und
Takt bleiben "meme", die Meme-Sperre gilt an dem Tag nicht.

GEHEIMNISSE nur aus der Umgebung: INSTAGRAM_PAGE_TOKEN, MEDIA_REPO_TOKEN,
DISCORD_WEBHOOK_LOG, GITHUB_TOKEN. Jede Ausgabe laeuft durch sauber().

    python3 scripts/karussell_post.py entwurf --art woche [--fuer 2026-10-31] --out out/k [--probe]
    python3 scripts/karussell_post.py posten --art woche [--fuer 2026-10-31] [--quelle out/k] --start takt
    python3 scripts/karussell_post.py --selbsttest
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

LOG = REPO / "data" / "karussell-log.json"
MEDIA_REPO = "neoalphavault-png/kaspapulse-media"
MEDIA_BRANCH = "main"
ABLAGE_TAG = "karussell-ablage"
UPLOADS = "https://uploads.github.com"
VORLAUF = dt.timedelta(hours=2)
FENSTER = (dt.timedelta(minutes=-15), dt.timedelta(minutes=90))
MAX_SEITEN = 10
ARTEN = ("woche", "story", "meme", "schalter")
UA = "kaspa-pulse-karussell"
# Zweite Ablage (Ben, 28.10.2026): ohne MEDIA_REPO_TOKEN legt der Lauf die
# JPEGs mit GITHUB_TOKEN unter ig/karussell/ in dieses Repo, wie die Story und
# die Tagesgrafik unter ig/. kaspapulse.com liefert sie dann aus. Sie bleiben
# liegen, wie alle Bilder unter ig/. Geht nur vom Branch main, nur den baut
# GitHub Pages.
SEITE = "https://kaspapulse.com"
SEITEN_ORDNER = "ig/karussell"


class Stopp(Exception):
    """Ein Grund, nicht weiterzumachen. Der Text nennt ihn."""


class NichtFaellig(Exception):
    """Kein Fehler, nur nicht dran (Stopp gesetzt, schon gepostet, kein Motiv)."""


# ------------------------------------------------------------ helfer

def ig():
    import instagram
    return instagram


def sauber(text):
    t = ig().sauber(text)
    w = os.environ.get("MEDIA_REPO_TOKEN", "")
    return t.replace(w, "***") if len(w) >= 8 else t


def sag(*teile):
    print(sauber(" ".join(str(t) for t in teile)))


def berlin_jetzt(now=None):
    return ig().berlin(now or dt.datetime.now(dt.timezone.utc))


def heute(now=None):
    return berlin_jetzt(now).date().isoformat()


def postzeit(art, fuer):
    """Die Postzeit als Berlin-Zeitpunkt (mit Zone)."""
    import karussell
    hh, mm = map(int, karussell.POSTZEIT[art][1].split(":"))
    from zoneinfo import ZoneInfo
    return dt.datetime.combine(dt.date.fromisoformat(fuer), dt.time(hh, mm), ZoneInfo("Europe/Berlin"))


def termin_pruefen(art, fuer):
    import karussell
    if art == "schalter":
        import look_motor
        if fuer != look_motor.SCHALTER_TAG:
            raise Stopp("das schalter-karussell gibt es nur am %s, nicht am %s" % (look_motor.SCHALTER_TAG, fuer))
    tag = karussell.POSTZEIT[art][0]
    if dt.date.fromisoformat(fuer).weekday() != tag:
        raise Stopp("%s postet am %s, der %s ist ein anderer wochentag"
                    % (art, ("montag", "dienstag", "mittwoch", "donnerstag", "freitag", "samstag",
                             "sonntag")[tag], fuer))


def stopp_gesetzt(fuer):
    s = os.environ.get("KARUSSELL_STOPP", "").strip().lower()
    return s in (fuer, "immer")


def live():
    return os.environ.get("KARUSSELL_LIVE", "").strip().lower() in ("true", "ja", "yes", "1")


def sha(pfad):
    return hashlib.sha256(Path(pfad).read_bytes()).hexdigest()


def log_lesen(pfad=None):
    return ig().json_laden(pfad or LOG, {"posts": []})


def schon_gepostet(log, art, fuer=None, motiv=None):
    for p in log.get("posts", []):
        if p.get("modus") != "scharf" or not p.get("media"):
            continue
        if fuer and p.get("art") == art and p.get("fuer") == fuer:
            return p
        if motiv and p.get("motiv") == motiv:
            return p
    return None


def meme_sperre(log, fuer=None):
    """Ein Meme-Motiv geht nur einmal raus. Ist das Motiv aus meme_wahr schon
    an einem anderen Tag gepostet, ist das Meme nicht dran (NichtFaellig, kein
    Fehler). Am 7.11.2026 lief dieser Fall rot, weil main() NichtFaellig nach
    dem allgemeinen except abfing (Ben, 7.11.2026)."""
    import karussell
    import meme_wahr
    alt = schon_gepostet(log, "meme", motiv=meme_wahr.MOTIV)
    if alt and alt.get("fuer") != fuer:
        raise NichtFaellig("meme, but true: das motiv %s ging am %s raus, ein neues fehlt. "
                           "sa %s bleibt ohne meme." % (meme_wahr.MOTIV, alt.get("fuer"),
                                                        karussell.POSTZEIT["meme"][1]))


def faellig(art, fuer, start, log, now=None):
    """None, wenn dran, sonst der Grund. Von Hand gibt es kein Fenster."""
    if stopp_gesetzt(fuer):
        return "KARUSSELL_STOPP steht auf %s" % os.environ.get("KARUSSELL_STOPP", "").strip()
    p = schon_gepostet(log, art, fuer=fuer)
    if p:
        return "%s fuer %s ist schon gepostet (%s)" % (art, fuer, p.get("permalink") or p.get("media"))
    if start == "hand":
        return None
    jetzt = berlin_jetzt(now)
    if jetzt.date().isoformat() != fuer:
        return "postdatum %s ist nicht heute (%s)" % (fuer, jetzt.date().isoformat())
    pz = postzeit(art, fuer)
    if not pz + FENSTER[0] <= jetzt <= pz + FENSTER[1]:
        return "%s berlin liegt nicht im fenster um %s" % (jetzt.strftime("%H:%M"), pz.strftime("%H:%M"))
    return None


def fuer_aufloesen(art, fuer, now=None):
    """Ohne Datum: der Termin dieser Art heute oder der naechste."""
    if fuer:
        return fuer
    import karussell
    d = berlin_jetzt(now).date()
    while d.weekday() != karussell.POSTZEIT[art][0]:
        d += dt.timedelta(days=1)
    return d.isoformat()


# ------------------------------------------------------------ entwurf

def bauen(art, fuer, out, look, motiv=None, speicher=None, merken=False):
    """(seiten-texte, caption, bilder, motiv) im Look aus dem Raster."""
    import karussell
    if wallets(art, fuer):
        # top 5 wallets statt meme, einmal freigegeben (Ben, 08.12.2026), scripts/wallets_woche.py
        import wallets_woche
        try:
            ss, cap, bilder = wallets_woche.bauen(fuer, out, speicher, merken=merken)
        except wallets_woche.Stopp as exc:
            raise Stopp("wallets, %s" % exc)
        fehler = karussell.caption_pruefen(cap) + karussell.deckblatt_pruefen(ss)
        motiv = ""
    elif art == "meme":
        import meme_wahr
        ss, cap, bilder = meme_wahr.bauen(fuer, out, "messung", (look,), motiv)
        fehler = meme_wahr.pruefen(ss, cap) + karussell.caption_pruefen(cap) + karussell.deckblatt_pruefen(ss)
        motiv = meme_wahr.MOTIV
    else:
        # eine probe darf beim schalter einen laufenden utc-tag nehmen, gemerkt wird dann nichts
        ss, cap = karussell.vorbereiten(art, fuer, teiltag=not merken) if art == "schalter" \
            else karussell.vorbereiten(art, fuer)
        bilder = karussell.rendern(art, fuer, ss, (look,), out, motiv, speicher=speicher, merken=merken)
        fehler = karussell.deckblatt_pruefen(ss)
        motiv = ""
    if fehler:
        raise Stopp("wache, %s" % "; ".join(fehler))
    if not 1 <= len(bilder) <= MAX_SEITEN:
        raise Stopp("%d seiten, instagram nimmt 1 bis %d" % (len(bilder), MAX_SEITEN))
    return ss, cap, bilder, motiv


def meme_wahr_bauen():
    import meme_wahr
    return meme_wahr.bauen


def wallets(art, fuer):
    """Am freigegebenen Samstag laeuft im Meme-Takt das Karussell "largest
    balance changes of the week" statt des Memes (Ben, 08.12.2026)."""
    if art != "meme":
        return False
    import wallets_woche
    return wallets_woche.dran(fuer)


def bauer(art, fuer):
    """Die Funktion, die bauplan und stimm_stand des Entwurfs traegt."""
    import karussell
    if wallets(art, fuer):
        import wallets_woche
        return wallets_woche.bauen
    return meme_wahr_bauen() if art == "meme" else karussell.vorbereiten


def entwurf(art, fuer, out, probe=False, log_pfad=None, speicher_pfad=None, senden=True, stimme_pfad=None):
    """Baut den Entwurf, legt das Manifest ab und schickt ihn nach ops.
    Gibt das Manifest zurueck, oder None, wenn nichts dran ist."""
    import karussell
    import look_takt
    termin_pruefen(art, fuer)
    log = log_lesen(log_pfad)
    if art == "meme" and not wallets(art, fuer):
        meme_sperre(log, fuer)
    sp = look_takt.lesen(speicher_pfad)
    serie = "meme" if art == "meme" else "karussell"
    look = look_takt.raster_faellig(sp, serie, fuer)[1]
    import hintergrund
    motiv = look_takt.raster_motiv(sp, serie, fuer) if hintergrund.aktiv(fuer) else None
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    if karussell.v2(art, fuer) or wallets(art, fuer):
        motiv = None                      # look v2 traegt keine generativen hintergruende
    ss, cap, bilder, motiv_meme = bauen(art, fuer, out, look, motiv, speicher=sp, merken=not probe)
    if karussell.v2(art, fuer) or wallets(art, fuer):
        import wallets_woche
        info = (getattr(wallets_woche.bauen, "info", {}) if wallets(art, fuer)
                else getattr(karussell.rendern, "info", {})) or {}
        look = "v2 " + "/".join(x["look"] for x in info.get("seiten", []))
    m = {"art": art, "fuer": fuer, "postzeit": postzeit(art, fuer).isoformat(), "look": look,
         "caption": cap, "bauplan": getattr(bauer(art, fuer), "bauplan", ""), "motiv": motiv_meme, "hintergrund": motiv, "probe": probe,
         "bilder": [{"datei": Path(b).name, "sha256": sha(b)} for b in bilder],
         "zahlen": zahlen_aus(ss)}
    (out / "manifest.json").write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    sag("entwurf %s fuer %s, look %s, %d seiten" % (art, fuer, look, len(bilder)))
    if senden:
        vor = "PROBE, geht nicht raus. " if probe else ""
        teil = (getattr(karussell.vorbereiten, "schalter", None) or {}).get("teiltag") if art == "schalter" else None
        if teil:
            vor += "VORLAEUFIG, %s ist in utc noch nicht vorbei, der entwurf am posttag rechnet neu. " % ", ".join(teil)
        if stopp_gesetzt(fuer):
            vor += "STOPP GESETZT (KARUSSELL_STOPP), geht nicht raus. "
        karussell.ops_senden(art, fuer, look, bilder, cap, vor=vor)
        if probe and art == "story" and karussell.story_vorlage(art, fuer) == "kaspa-is":
            zweite_variante(fuer, ss, cap, out, sp)
    if not probe:
        look_takt.raster_merken(sp, serie, fuer)
        look_takt.schreiben(sp, speicher_pfad)
        # stimm-regel (Ben, 07.11.2026): der bauplan der caption gilt ab jetzt
        # fuer den tag, die naechsten kanaele sehen ihn in data/stimme-stand.json
        stimm_stand = getattr(bauer(art, fuer), "stimm_stand", None)
        if stimm_stand is not None:
            import stimme
            stimme.schreiben(stimm_stand, stimme_pfad, heute=fuer)
    return m


def zweite_variante(fuer, ss, cap, out, speicher, sender=None):
    """Bei einer Probe von "kaspa is" auch die andere Variante bauen und nach
    #ops-log schicken, damit Ben beide nebeneinander sieht (Ben, 25.11.2026).
    Gepostet wird weiter nur die Variante aus der Story-Datei."""
    import json as _json
    import karussell
    import kaspa_ist
    jetzt = ss[0].get("variante") or "v2"
    andere = "zweifarbig" if jetzt == "v2" else "v2"
    ss2 = [dict(x, variante=andere) for x in ss]
    bilder2, _ = kaspa_ist.bilder(fuer, ss2, Path(out) / andere, _json.loads(_json.dumps(speicher)), merken=False)
    (sender or karussell.ops_senden)("story", fuer, andere, bilder2, cap,
                                     vor="PROBE, VARIANTE %s ZUM VERGLEICH, geht nicht raus. " % andere.upper())
    return bilder2


# ------------------------------------------------------------ artefakt

def artefakt_holen(art, fuer, ziel):
    """Das Artefakt des Entwurfs aus einem Lauf von karussell.yml."""
    import io
    import zipfile
    name = "karussell-entwurf-%s-%s" % (art, fuer)
    tag0 = (dt.date.fromisoformat(fuer) - dt.timedelta(days=1)).isoformat()
    runs = ig().gh("actions/workflows/karussell.yml/runs?per_page=30&created=%%3E%%3D%s" % tag0)
    for run in runs.get("workflow_runs", []):
        for a in ig().gh("actions/runs/%d/artifacts" % run["id"]).get("artifacts", []):
            if a.get("name") != name or a.get("expired"):
                continue
            z = zipfile.ZipFile(io.BytesIO(ig().gh("actions/artifacts/%d/zip" % a["id"], roh=True)))
            Path(ziel).mkdir(parents=True, exist_ok=True)
            for n in z.namelist():
                if n.endswith((".png", "manifest.json")):
                    (Path(ziel) / Path(n).name).write_bytes(z.read(n))
            if (Path(ziel) / "manifest.json").exists():
                sag("entwurf aus lauf %d" % run["id"])
                return Path(ziel)
    raise Stopp("kein artefakt %s gefunden, ohne entwurf geht nichts raus" % name)


def manifest_lesen(quelle, art, fuer):
    q = Path(quelle)
    m = json.loads((q / "manifest.json").read_text(encoding="utf-8"))
    if (m.get("art"), m.get("fuer")) != (art, fuer):
        raise Stopp("der entwurf ist %s fuer %s, nicht %s fuer %s" % (m.get("art"), m.get("fuer"), art, fuer))
    bilder = []
    for b in m["bilder"]:
        p = q / b["datei"]
        if not p.exists() or sha(p) != b["sha256"]:
            raise Stopp("bild %s fehlt oder weicht vom entwurf ab" % b["datei"])
        bilder.append(p)
    import karussell
    fehler = karussell.caption_pruefen(m["caption"])
    if fehler:
        raise Stopp("caption nicht gruen, %s" % "; ".join(fehler))
    if not 1 <= len(bilder) <= MAX_SEITEN:
        raise Stopp("%d seiten, instagram nimmt 1 bis %d" % (len(bilder), MAX_SEITEN))
    return m, bilder


# ------------------------------------------------------------ ablage

def media_token():
    t = os.environ.get("MEDIA_REPO_TOKEN", "")
    if not t:
        raise Stopp("kein MEDIA_REPO_TOKEN, die bilder haben keinen oeffentlichen ort")
    return t


def gh_media(methode, pfad, rumpf=None, daten=None, typ=None, basis="https://api.github.com"):
    kopf = {"Authorization": "Bearer " + media_token(), "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": UA}
    body = None
    if rumpf is not None:
        body = json.dumps(rumpf).encode()
        kopf["Content-Type"] = "application/json"
    if daten is not None:
        body = daten
        kopf["Content-Type"] = typ or "application/octet-stream"
    status, roh, _ = ig().http(methode, basis + pfad, None, kopf, timeout=120) if body is None else \
        _roh(methode, basis + pfad, body, kopf)
    if status >= 400:
        raise Stopp(sauber("github %s %s, http %s" % (methode, pfad.split("?")[0], status)))
    return json.loads(roh.decode("utf-8")) if roh else {}


def _roh(methode, url, body, kopf):
    req = urllib.request.Request(url, data=body, headers=kopf, method=methode)
    try:
        with ig()._oeffnen(req, timeout=300) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, b"", {}


def ablage_id():
    try:
        return gh_media("GET", "/repos/%s/releases/tags/%s" % (MEDIA_REPO, ABLAGE_TAG))["id"]
    except Stopp as exc:
        if "http 404" not in str(exc):
            raise
    sag("lege die ablage an:", ABLAGE_TAG)
    return gh_media("POST", "/repos/%s/releases" % MEDIA_REPO, {
        "tag_name": ABLAGE_TAG, "name": "Karussell-Ablage", "target_commitish": MEDIA_BRANCH,
        "prerelease": True, "body": "Zwischenablage fuer Karussell und Meme. Jede Datei liegt hier nur "
                                    "die Minuten, die Instagram zum Abholen braucht."})["id"]


def hochladen(jpeg, rid):
    name = "%s-%s.jpg" % (Path(jpeg).stem, uuid.uuid4().hex[:8])
    a = gh_media("POST", "/repos/%s/releases/%d/assets?%s" % (MEDIA_REPO, rid, urllib.parse.urlencode(
        {"name": name})), daten=Path(jpeg).read_bytes(), typ="image/jpeg", basis=UPLOADS)
    if not a.get("browser_download_url"):
        raise Stopp("anhang %s ohne browser_download_url" % name)
    return a["id"], a["browser_download_url"]


def seiten_ablage(jpegs, frist=600, takt=15):
    """Committet die JPEGs ueber die GitHub-API nach ig/karussell/ auf main und
    gibt je Seite die Adresse zurueck, unter der das Bild mit genau seiner
    Laenge ausgeliefert wird. Seit dem 7.11.2026 (Ben) zuerst die raw-Adresse
    des Commits, den die API fuer jede Seite zurueckgibt, 120 s, wie bei
    Threads (#273) und der Tagesgrafik (#275). kaspapulse.com ist nur der
    Rueckfall mit frist. seiten_ablage.quelle nennt danach raw oder pages."""
    import base64
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    gt = os.environ.get("GITHUB_TOKEN", "")
    zweig = os.environ.get("GITHUB_REF_NAME", "main")
    if not repo or not gt:
        raise Stopp("weder MEDIA_REPO_TOKEN noch GITHUB_TOKEN, die bilder haben keinen oeffentlichen ort")
    if zweig != "main":
        raise Stopp("ablage unter ig/ nur vom branch main, nicht von %s" % zweig)
    kopf = {"Authorization": "Bearer " + gt, "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": UA, "Content-Type": "application/json"}
    abgelegt = []
    for j in jpegs:
        name = "%s-%s.jpg" % (Path(j).stem, uuid.uuid4().hex[:8])
        pfad = "%s/%s" % (SEITEN_ORDNER, name)
        body = json.dumps({"message": "karussell ablage %s [bot]" % name, "branch": "main",
                           "content": base64.b64encode(Path(j).read_bytes()).decode()}).encode()
        status, roh, _ = _roh("PUT", "https://api.github.com/repos/%s/contents/%s" % (repo, pfad), body, kopf)
        if status not in (200, 201):
            raise Stopp(sauber("ablage %s, github http %s" % (pfad, status)))
        try:
            sha = str((json.loads(roh.decode("utf-8") or "{}").get("commit") or {}).get("sha", ""))
        except ValueError:
            sha = ""
        sag("abgelegt", pfad, sha[:7] or "ohne commit")
        abgelegt.append((j, pfad, sha if re.fullmatch(r"[0-9a-f]{40}", sha) else ""))
    urls, quellen = [], []
    for j, pfad, sha in abgelegt:
        try:
            url, quelle = ig().bild_bereit(j, raw=True, pages_frist=frist, sha=sha, ziel=pfad)
        except Exception as exc:                      # noqa: BLE001
            raise Stopp(sauber(str(exc)))
        urls.append((url, Path(j).stat().st_size))
        quellen.append(quelle)
    seiten_ablage.quelle = "raw" if quellen and all(q == "raw" for q in quellen) else "pages"
    return [u for u, _ in urls]


def abholbar(url, soll):
    """GET mit einem Byte, wie bei den Reels. Instagram holt die Datei selbst."""
    req = urllib.request.Request(url, headers={"Range": "bytes=0-0", "User-Agent": UA})
    try:
        with ig()._oeffnen(req, timeout=60) as r:
            bereich = r.headers.get("Content-Range") or ""
            r.read(1)
    except Exception as exc:                          # noqa: BLE001
        raise Stopp(sauber("ablage %s nicht abholbar, %s" % (url, exc)))
    gesamt = bereich.rsplit("/", 1)[-1]
    if gesamt.isdigit() and int(gesamt) != soll:
        raise Stopp("ablage %s hat %s bytes, die datei %d" % (url, gesamt, soll))


def entfernen(ids):
    for i in ids:
        try:
            gh_media("DELETE", "/repos/%s/releases/assets/%d" % (MEDIA_REPO, i))
            sag("anhang %d entfernt" % i)
        except Exception as exc:                      # noqa: BLE001
            sag("anhang %d nicht entfernt, %s" % (i, exc))


# ------------------------------------------------------------ graph

def warten(cid, takt=5, frist=300):
    ende, status = time.time() + frist, ""
    while time.time() < ende:
        status = ig().graph("GET", cid, {"fields": "status_code"}).get("status_code", "")
        if status in ("FINISHED", "ERROR", "EXPIRED", "PUBLISHED"):
            break
        time.sleep(takt)
    if status != "FINISHED":
        raise Stopp("container %s endet mit status %s" % (cid, status or "-"))
    return status


def container(urls, caption, takt=5):
    """Ein Einzelbild oder ein Karussell. Gibt die id des Containers zurueck."""
    u = ig().ig_user()
    if len(urls) == 1:
        cid = str(ig().graph("POST", "%s/media" % u, {"image_url": urls[0], "caption": caption}).get("id", ""))
    else:
        kinder = []
        for url in urls:
            k = str(ig().graph("POST", "%s/media" % u, {"image_url": url, "is_carousel_item": "true"}).get("id", ""))
            if not re.fullmatch(r"\d+", k):
                raise Stopp("seite ohne container-id")
            warten(k, takt)
            kinder.append(k)
        cid = str(ig().graph("POST", "%s/media" % u, {"media_type": "CAROUSEL", "children": ",".join(kinder),
                                                      "caption": caption}).get("id", ""))
    if not re.fullmatch(r"\d+", cid):
        raise Stopp("container ohne id")
    warten(cid, takt)
    return cid


def veroeffentlichen(cid, caption):
    """media_publish mit Pause und Nachfassen bei code 9007 aus instagram.py
    (Ben, 5.11.2026), ein schon veroeffentlichter Container geht nicht doppelt raus."""
    u = ig().ig_user()
    media = ig().veroeffentlichen(u, cid, caption)
    try:
        link = ig().graph("GET", media, {"fields": "permalink"}).get("permalink", "")
    except Exception as exc:                          # noqa: BLE001
        sag("permalink nicht gelesen, %s" % exc)
        link = ""
    return media, link


# ------------------------------------------------------------ kaspa community
#
# Der Instagram-Broadcast-Kanal "Kaspa Community" geht nicht per API (Ben,
# 28.10.2026). Nach dem Samstags-Karussell "the week in numbers" kommt eine
# Aufforderung "📤 VON HAND" nach #moderator-only, mit Permalink und einem
# Satz zum Kopieren. Nur Kaspa-Kern: Memes und Token-Themen sperren. Ohne
# gepostetes Karussell nur eine Zeile nach #ops-log. Hoechstens eine
# Aufforderung je Woche, gemerkt in data/karussell-log.json unter "community".

COMMUNITY_AB = dt.timedelta(minutes=15)
SPERRE = re.compile(r"\b(?:krc-?20|kcc-?20|tokens?|memes?|memecoins?|nfts?)\b", re.I)
SATZ_ANFANG = {"hashrate": "more work secured kaspa than a week before",
               "holders": "more addresses hold at least 100 kas than a week ago",
               "dormant": "half of all kas has not moved in a year"}


def zahlen_aus(ss):
    """Die Wochenzahlen der Seiten fuer das Manifest, ohne Funktionen."""
    return [{k: x[k] for k in ("id", "kopf", "zahl", "satz", "quelle", "woche") if k in x}
            for x in ss if x.get("art") in ("haken", "zahl")]


def community_sperre(m):
    """Grund, warum dieser Beitrag nicht in Kaspa Community gehoert, sonst ""."""
    if m.get("art") != "woche":
        return "das ist kein wochen-karussell, sondern %s" % m.get("art")
    if m.get("motiv"):
        return "das karussell traegt ein meme-motiv (%s)" % m["motiv"]
    texte = [m.get("caption", "")] + [" ".join(str(v) for v in z.values()) for z in m.get("zahlen") or []]
    for t in texte:
        treffer = SPERRE.search(t)
        if treffer:
            return "token- oder meme-thema im text (%r)" % treffer.group(0)
    return ""


def community_satz(m):
    """Ein Satz Englisch zum Kopieren: klein, die staerkste Wochenzahl mit
    Datum und source (keine davon ist unsere eigene Zaehlung), keine Links,
    keine Hashtags. Leer, wenn er die Textregeln nicht besteht."""
    import karussell
    import content_wache
    z = (m.get("zahlen") or [None])[0]
    if not z or z.get("id") not in SATZ_ANFANG or not z.get("woche"):
        return ""
    satz = "%s, %s in the week to %s, %s." % (SATZ_ANFANG[z["id"]], z["zahl"], karussell.tag(z["woche"]),
                                              z["quelle"])
    satz = satz.lower()
    if (content_wache.text_verstoesse(satz) or re.search(r"https?://|www\.|\.com|#", satz)
            or "counted" in satz):
        return ""
    return satz


def community_eintrag(log, fuer, art):
    return next((c for c in log.get("community", []) if c.get("woche") == fuer and c.get("art") == art), None)


def community_melden(fuer, eintrag=None, manifest=None, grund_kein="", probe=False, log_pfad=None, log=None):
    """Nach dem Posten der Woche. eintrag ist der Log-Eintrag aus posten(),
    manifest das Manifest des Entwurfs. Gibt die Art zurueck, die gemeldet
    wurde ("hand", "log"), oder None, wenn schon gemeldet."""
    import ops_melden
    log = log if log is not None else log_lesen(log_pfad)
    if community_eintrag(log, fuer, "hand"):
        sag("kaspa community fuer %s schon gemeldet" % fuer)
        return None
    gepostet = bool(eintrag and eintrag.get("modus") == "scharf" and eintrag.get("permalink"))
    ab = ig().berlin(postzeit("woche", fuer) + COMMUNITY_AB)
    # der wochentag aus der postzeit, seit 23.11.2026 montag statt samstag
    kopf = "%s %s ab %s, Instagram-App, Kanal Kaspa Community." % (
        ops_melden.VON_HAND, ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")[ab.weekday()], ab.strftime("%H:%M"))
    if not gepostet:
        if community_eintrag(log, fuer, "log"):
            return None
        text = "kein Beitrag fuer Kaspa Community diese Woche (%s), %s" % (
            fuer, grund_kein or "das karussell wurde nicht veroeffentlicht")
        art = "log"
    else:
        grund = community_sperre(manifest or {})
        satz = community_satz(manifest or {}) if not grund else ""
        if grund:
            text = "%s Diese Woche nicht in Kaspa Community teilen, Grund %s.\n%s" % (
                kopf, grund, eintrag["permalink"])
        elif not satz:
            text = ("%s Diesen Beitrag teilen, ohne Satz, er bestand die Textregeln nicht.\n%s"
                    % (kopf, eintrag["permalink"]))
        else:
            text = "%s Diesen Beitrag teilen\n%s\nText zum Kopieren\n```\n%s\n```" % (
                kopf, eintrag["permalink"], satz)
        art = "hand"
    if probe:
        ops_melden.log("PROBE, kaspa community, nicht ausfuehren.\n" + text, was="kaspa community")
        return "log"
    ops_melden.senden(art, text, was="kaspa community")
    log.setdefault("community", []).append({"woche": fuer, "art": art,
                                            "zeit_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
    ig().json_schreiben(log_pfad or LOG, log)
    return art


# ------------------------------------------------------------ posten

def posten(art, fuer, quelle=None, start="hand", probe=False, log_pfad=None, now=None, takt=5):
    """Holt den Entwurf und postet ihn, scharf nur wenn alles stimmt.
    Gibt den Log-Eintrag zurueck."""
    termin_pruefen(art, fuer)
    log = log_lesen(log_pfad)
    grund = faellig(art, fuer, start, log, now)
    if grund:
        raise NichtFaellig(grund)
    if art == "meme" and not wallets(art, fuer):
        meme_sperre(log, fuer)
    if quelle is None:
        quelle = artefakt_holen(art, fuer, tempfile.mkdtemp(prefix="karussell-"))
    m, bilder = manifest_lesen(quelle, art, fuer)
    posten.stand = {"manifest": m, "bilder": list(bilder)}
    import look_takt
    scharf = start == "takt" and live() and not probe and not look_takt.trockenlauf()
    sag("%s fuer %s, %d seiten, %s" % (art, fuer, len(bilder), "SCHARF" if scharf else "trocken"))
    jpegs = [ig().jpeg(b, Path(quelle) / "jpg") for b in bilder]
    posten.stand["bilder"] = list(jpegs)
    ids, urls = [], []
    eintrag = {"art": art, "fuer": fuer, "modus": "scharf" if scharf else "trocken", "start": start,
               "seiten": len(bilder), "look": m["look"], "motiv": m.get("motiv", ""),
               "caption_sha": hashlib.sha256(m["caption"].encode()).hexdigest()[:12]}
    try:
        if os.environ.get("MEDIA_REPO_TOKEN"):
            rid = ablage_id()
            for j in jpegs:
                i, url = hochladen(j, rid)
                ids.append(i)
                abholbar(url, Path(j).stat().st_size)
                urls.append(url)
        else:
            urls = seiten_ablage(jpegs)
            eintrag["ablage"] = "ig"
            eintrag["quelle"] = getattr(seiten_ablage, "quelle", "pages")
        cid = container(urls, m["caption"], takt)
        eintrag.update(container=cid, status="FINISHED")
        if scharf:
            media, link = veroeffentlichen(cid, m["caption"])
            eintrag.update(media=media, permalink=link)
            sag("veroeffentlicht", media, link)
        else:
            sag("trocken, container %s bleibt unveroeffentlicht" % cid)
    finally:
        entfernen(ids)
    eintrag["zeit_utc"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    if not probe:
        log.setdefault("posts", []).append(eintrag)
        ig().json_schreiben(log_pfad or LOG, log)
    posten.manifest = m
    return eintrag


# ------------------------------------------------------------ von hand

def von_hand_text(art, fuer, grund, caption=None):
    """Die Meldung nach #moderator-only, wenn posten rot endet (Ben,
    19.11.2026): Uhrzeit, Plattform, was zu tun ist, die Caption als
    Codeblock zum Kopieren. Die Seiten haengen als Bilder an."""
    import karussell
    import ops_melden
    zeit = "%s %s Berlin" % (fuer, karussell.POSTZEIT[art][1] if art in karussell.POSTZEIT else "")
    was = ("karussell %s fuer %s ging nicht raus (%s). bitte die seiten in dieser reihenfolge von hand "
           "posten" % (art, fuer, ops_melden.sauber(grund)[:300]))
    rest = ("CAPTION\n```\n%s\n```" % caption) if caption else "kein entwurf lesbar, die seiten fehlen"
    return ops_melden.hand_text(zeit.strip(), "instagram", was, rest=rest)


def von_hand_melden(art, fuer, grund, stand=None, sender=None):
    """Schickt die Meldung mit den Seiten als Bilder. Passt die Caption nicht
    in die Nachricht, haengt sie zusaetzlich als caption.txt an. Gibt den
    Text zurueck."""
    import ops_melden
    stand = stand or {}
    m = stand.get("manifest") or {}
    bilder = [Path(b) for b in stand.get("bilder") or [] if Path(b).exists()]
    text = von_hand_text(art, fuer, grund, m.get("caption"))
    dateien = [(b, "image/jpeg" if b.suffix.lower() in (".jpg", ".jpeg") else "image/png") for b in bilder]
    if m.get("caption") and len(text) > ops_melden.GRENZE - len(ops_melden.VON_HAND) - 2:
        cap = Path(tempfile.mkdtemp(prefix="karussell-cap-")) / "caption.txt"
        cap.write_text(m["caption"] + "\n", encoding="utf-8")
        text = von_hand_text(art, fuer, grund).replace("kein entwurf lesbar, die seiten fehlen",
                                                        "die caption haengt als caption.txt an")
        dateien = dateien[:ops_melden.MAX_DATEIEN - 1] + [(cap, "text/plain")]
    (sender or ops_melden.hand)(text, dateien[:ops_melden.MAX_DATEIEN], was="karussell von hand")
    return text


# ------------------------------------------------------------ selbsttest

def _stoppt(fn):
    try:
        fn()
        return False
    except Stopp:
        return True


def selbsttest():
    import karussell
    import instagram
    fehler = 0

    def ok(name, bed):
        nonlocal fehler
        print("%-4s %s" % ("ok" if bed else "FEHL", name))
        fehler += 0 if bed else 1

    tmp = Path(tempfile.mkdtemp(prefix="kpost-"))
    os.environ.pop("KARUSSELL_STOPP", None)
    os.environ.pop("KARUSSELL_LIVE", None)
    utc = dt.timezone.utc
    # das wochen-karussell montags 19:00 berlin (seit 23.11.2026, Ben)
    sa_1300 = dt.datetime(2026, 11, 2, 18, 0, tzinfo=utc)        # mo 19:00 berlin, winterzeit
    ok("postzeiten woche mo 19:00, story mi 18:00, meme sa 15:00, schalter fr 11:00",
       karussell.POSTZEIT == {"woche": (0, "19:00"), "story": (2, "18:00"), "meme": (5, "15:00"),
                              "schalter": (4, "11:00")})
    ok("schalter fr 6.11. 11:00 berlin ist 10:00 utc",
       postzeit("schalter", "2026-11-06").astimezone(utc) == dt.datetime(2026, 11, 6, 10, 0, tzinfo=utc))
    try:
        termin_pruefen("schalter", "2026-11-13")
        ok("schalter nur am 6.11.", False)
    except Stopp:
        ok("schalter nur am 6.11.", True)
    ok("schalter ohne datum ist der naechste freitag",
       fuer_aufloesen("schalter", "", dt.datetime(2026, 11, 5, 17, 0, tzinfo=utc)) == "2026-11-06")
    ok("woche mo 2.11. 19:00 berlin ist 18:00 utc", postzeit("woche", "2026-11-02").astimezone(utc) == sa_1300)
    ok("woche: 18:40 berlin, das daten-update der weekly numbers, ist nicht im fenster",
       "fenster" in (faellig("woche", "2026-11-02", "takt", {"posts": []},
                             dt.datetime(2026, 11, 2, 17, 40, tzinfo=utc)) or ""))
    ok("woche: der alte samstag ist nicht mehr der posttag",
       _stoppt(lambda: termin_pruefen("woche", "2026-10-31")))
    ok("entwurf 2 stunden vorher", VORLAUF == dt.timedelta(hours=2))
    leer = {"posts": []}
    ok("im fenster faellig", faellig("woche", "2026-11-02", "takt", leer, sa_1300) is None)
    ok("zu frueh nicht faellig", "fenster" in (faellig("woche", "2026-11-02", "takt", leer,
                                                     sa_1300 - dt.timedelta(minutes=30)) or ""))
    ok("zwei stunden zu spaet nicht faellig", "fenster" in (faellig("woche", "2026-11-02", "takt", leer,
                                                                  sa_1300 + dt.timedelta(hours=2)) or ""))
    ok("anderer tag nicht faellig", "nicht heute" in (faellig("woche", "2026-11-02", "takt", leer,
                                                            sa_1300 - dt.timedelta(days=1)) or ""))
    ok("von hand ohne fenster", faellig("woche", "2026-11-02", "hand", leer, sa_1300 - dt.timedelta(days=3)) is None)
    os.environ["KARUSSELL_STOPP"] = "2026-11-02"
    ok("stopp mit datum greift", "STOPP" in (faellig("woche", "2026-11-02", "takt", leer, sa_1300) or ""))
    os.environ["KARUSSELL_STOPP"] = "immer"
    ok("stopp immer greift, auch von hand", bool(faellig("woche", "2026-11-02", "hand", leer, sa_1300)))
    os.environ["KARUSSELL_STOPP"] = "2026-10-24"
    ok("stopp fuer einen anderen tag greift nicht", faellig("woche", "2026-11-02", "takt", leer, sa_1300) is None)
    os.environ.pop("KARUSSELL_STOPP")
    gepostet = {"posts": [{"art": "woche", "fuer": "2026-11-02", "modus": "scharf", "media": "1", "permalink": "p"},
                          {"art": "meme", "fuer": "2026-10-31", "modus": "scharf", "media": "2",
                           "motiv": "kaspa-chemie"},
                          {"art": "story", "fuer": "2026-11-04", "modus": "trocken"}]}
    ok("schon gepostet nicht noch einmal", "schon gepostet" in (faellig("woche", "2026-11-02", "takt",
                                                                       gepostet, sa_1300) or ""))
    ok("ein trockener eintrag sperrt nicht", schon_gepostet(gepostet, "story", fuer="2026-11-04") is None)
    ok("ein meme-motiv nur einmal", schon_gepostet(gepostet, "meme", motiv="kaspa-chemie") is not None)
    for wert, soll in (("true", True), ("JA", True), ("1", True), ("false", False), ("", False), ("scharf", False)):
        os.environ["KARUSSELL_LIVE"] = wert
        ok("KARUSSELL_LIVE=%r ist %s" % (wert, "scharf" if soll else "trocken"), live() is soll)
    os.environ.pop("KARUSSELL_LIVE")
    try:
        termin_pruefen("woche", "2026-10-30")
        ok("woche an einem freitag stoppt", False)
    except Stopp:
        ok("woche an einem freitag stoppt", True)
    ok("ohne datum der naechste samstag", fuer_aufloesen("meme", "", dt.datetime(2026, 10, 25, 12, tzinfo=utc))
       == "2026-10-31")
    ok("am posttag selbst heute", fuer_aufloesen("woche", "", sa_1300) == "2026-11-02")
    os.environ["MEDIA_REPO_TOKEN"] = "ghp_" + "x" * 30
    ok("sauber verbirgt den media-token", "ghp_" not in sauber("fehler bei " + os.environ["MEDIA_REPO_TOKEN"]))

    # ein ganzer posten-lauf gegen eine nachgebaute api: drei seiten werden
    # ein karussell, eine seite ein einzelbild, trocken wird nie veroeffentlicht,
    # die anhaenge sind danach weg, auch wenn graph scheitert
    from PIL import Image
    quelle = tmp / "entwurf"
    quelle.mkdir()
    bilder = []
    for i in range(3):
        p = quelle / ("karussell-woche-2026-11-02-%d-hell.png" % (i + 1))
        Image.new("RGB", (1080, 1350), (238, 243, 241)).save(p)
        bilder.append(p)
    ss = karussell.seiten_woche(*reversed(json.loads((REPO / "data" / "weekly-history.json")
                                                     .read_text(encoding="utf-8"))[-2:]))
    cap = karussell.caption_woche(ss)
    (quelle / "manifest.json").write_text(json.dumps({
        "art": "woche", "fuer": "2026-11-02", "look": "hell", "caption": cap, "motiv": "",
        "bilder": [{"datei": b.name, "sha256": sha(b)} for b in bilder]}), encoding="utf-8")
    aufrufe = []
    zustand = {"asset": 0, "geloescht": [], "graph_kaputt": False}

    def gh_falsch(methode, pfad, rumpf=None, daten=None, typ=None, basis=""):
        aufrufe.append(("gh", methode, pfad))
        if methode == "GET" and "/releases/tags/" in pfad:
            return {"id": 7}
        if methode == "POST" and "/assets?" in pfad:
            zustand["asset"] += 1
            return {"id": zustand["asset"], "browser_download_url": "https://ablage/%d.jpg" % zustand["asset"]}
        if methode == "DELETE":
            zustand["geloescht"].append(int(pfad.rsplit("/", 1)[1]))
            return {}
        return {}

    def graph_falsch(methode, pfad, params=None, versuche=3):
        aufrufe.append(("graph", methode, pfad, dict(params or {})))
        if zustand["graph_kaputt"] and methode == "POST":
            raise Stopp("graph kaputt")
        if methode == "POST" and pfad.endswith("/media"):
            return {"id": str(100 + len(aufrufe))}
        if methode == "POST" and pfad.endswith("/media_publish"):
            return {"id": "999"}
        if "permalink" in (params or {}).get("fields", ""):
            return {"permalink": "https://www.instagram.com/p/x/"}
        return {"status_code": "FINISHED"}

    alt = (globals()["gh_media"], globals()["abholbar"], instagram.graph, instagram._schlafen)
    globals()["gh_media"], globals()["abholbar"] = gh_falsch, lambda url, soll: True
    instagram.graph, instagram._schlafen = graph_falsch, lambda s: None
    os.environ["IG_USER_ID"] = "17841400000000000"
    try:
        logp = tmp / "log.json"
        e = posten("woche", "2026-11-02", quelle=quelle, start="hand", log_pfad=logp, takt=0)
        g = [a for a in aufrufe if a[0] == "graph"]
        kinder = [a for a in g if a[3].get("is_carousel_item") == "true"]
        haupt = [a for a in g if a[3].get("media_type") == "CAROUSEL"]
        ok("drei seiten werden drei kinder und ein karussell-container", len(kinder) == 3 and len(haupt) == 1
           and len(haupt[0][3]["children"].split(",")) == 3)
        ok("die caption haengt am karussell, nicht an den seiten",
           haupt[0][3]["caption"] == cap and not any("caption" in a[3] for a in kinder))
        ok("von hand trocken, kein media_publish", e["modus"] == "trocken"
           and not any(a[2].endswith("media_publish") for a in g))
        ok("alle anhaenge danach entfernt", sorted(zustand["geloescht"]) == [1, 2, 3])
        ok("trockener lauf steht im log", log_lesen(logp)["posts"][-1]["modus"] == "trocken")
        # vom takt, live, im fenster: veroeffentlicht
        os.environ["KARUSSELL_LIVE"] = "true"
        aufrufe.clear()
        e = posten("woche", "2026-11-02", quelle=quelle, start="takt", log_pfad=logp, now=sa_1300, takt=0)
        ok("takt plus KARUSSELL_LIVE veroeffentlicht", e["modus"] == "scharf" and e["media"] == "999"
           and any(a[0] == "graph" and a[2].endswith("media_publish") for a in aufrufe))
        try:
            posten("woche", "2026-11-02", quelle=quelle, start="takt", log_pfad=logp, now=sa_1300, takt=0)
            ok("zweiter lauf am selben termin postet nicht", False)
        except NichtFaellig:
            ok("zweiter lauf am selben termin postet nicht", True)
        # probe: nie scharf, nichts im log
        logp2 = tmp / "log2.json"
        e = posten("woche", "2026-11-02", quelle=quelle, start="takt", probe=True, log_pfad=logp2,
                   now=sa_1300, takt=0)
        ok("probe ist nie scharf und schreibt kein log", e["modus"] == "trocken" and not logp2.exists())
        os.environ.pop("KARUSSELL_LIVE")
        # eine seite: einzelbild
        einzel = tmp / "einzel"
        einzel.mkdir()
        b1 = einzel / "meme-wahr-2026-10-31-1-hell.png"
        Image.new("RGB", (1080, 1350), (8, 11, 15)).save(b1)
        import meme_wahr
        mcap = meme_wahr.caption(meme_wahr.seiten("2026-10-31"))
        (einzel / "manifest.json").write_text(json.dumps({
            "art": "meme", "fuer": "2026-10-31", "look": "hell", "caption": mcap, "motiv": "kaspa-chemie",
            "bilder": [{"datei": b1.name, "sha256": sha(b1)}]}), encoding="utf-8")
        aufrufe.clear()
        posten("meme", "2026-10-31", quelle=einzel, start="hand", log_pfad=tmp / "log3.json", takt=0)
        g = [a for a in aufrufe if a[0] == "graph" and a[1] == "POST"]
        ok("eine seite wird ein einzelbild mit caption", len(g) == 1 and g[0][3].get("caption") == mcap
           and "media_type" not in g[0][3])
        # graph scheitert: anhaenge trotzdem weg
        zustand["geloescht"].clear()
        zustand["graph_kaputt"] = True
        try:
            posten("woche", "2026-11-02", quelle=quelle, start="hand", log_pfad=tmp / "log4.json", takt=0)
            ok("graph-fehler stoppt", False)
        except Stopp:
            ok("graph-fehler stoppt, anhaenge trotzdem entfernt", len(zustand["geloescht"]) == 3)
        zustand["graph_kaputt"] = False
        # ein veraendertes bild wird nicht gepostet
        Image.new("RGB", (1080, 1350), (0, 0, 0)).save(bilder[1])
        try:
            manifest_lesen(quelle, "woche", "2026-11-02")
            ok("ein bild, das vom entwurf abweicht, stoppt", False)
        except Stopp:
            ok("ein bild, das vom entwurf abweicht, stoppt", True)
        try:
            manifest_lesen(einzel, "woche", "2026-11-02")
            ok("ein entwurf fuer eine andere art stoppt", False)
        except Stopp:
            ok("ein entwurf fuer eine andere art stoppt", True)
    finally:
        globals()["gh_media"], globals()["abholbar"], instagram.graph, instagram._schlafen = alt
        os.environ.pop("MEDIA_REPO_TOKEN", None)

    # ohne MEDIA_REPO_TOKEN: ablage unter ig/karussell/ auf main
    gesetzt, gewartet = [], []

    def roh_falsch(methode, url, body, kopf):
        gesetzt.append((methode, url, json.loads(body.decode())))
        return 201, b"{}", {}

    alt2 = (globals()["_roh"], instagram.url_warten, instagram.graph)
    globals()["_roh"] = roh_falsch
    instagram.url_warten = lambda url, laenge, frist=600, takt=15: gewartet.append((url, laenge)) or True
    instagram.graph = graph_falsch
    for k, v in (("GITHUB_REPOSITORY", "neoalphavault-png/kaspa-pulse"), ("GITHUB_TOKEN", "x"),
                 ("GITHUB_REF_NAME", "main")):
        os.environ[k] = v
    try:
        Image.new("RGB", (1080, 1350), (238, 243, 241)).save(bilder[1])
        (quelle / "manifest.json").write_text(json.dumps({
            "art": "woche", "fuer": "2026-11-02", "look": "hell", "caption": cap, "motiv": "",
            "bilder": [{"datei": b.name, "sha256": sha(b)} for b in bilder]}), encoding="utf-8")
        aufrufe.clear()
        e = posten("woche", "2026-11-02", quelle=quelle, start="hand", probe=True, log_pfad=tmp / "log5.json",
                   takt=0)
        bilder_urls = [a[3].get("image_url") for a in aufrufe if a[0] == "graph" and a[3].get("image_url")]
        ok("ohne media-token drei bilder unter ig/karussell auf main", len(gesetzt) == 3
           and all(g[0] == "PUT" and "/contents/ig/karussell/" in g[1] and g[2]["branch"] == "main"
                   for g in gesetzt))
        ok("instagram holt die bilder von kaspapulse.com, erst nach dem warten",
           len(gewartet) == 3 and bilder_urls == [u for u, _ in gewartet]
           and all(u.startswith("https://kaspapulse.com/ig/karussell/") for u in bilder_urls))
        ok("probe mit ablage unter ig bleibt trocken", e["modus"] == "trocken" and e.get("ablage") == "ig")
        ok("ohne commit in der antwort rueckfall auf kaspapulse.com", e.get("quelle") == "pages")
        # raw-adresse des ablage-commits (Ben, 7.11.2026)
        sha_neu = "b1e22f68b65e258ee1bb78d11dd327fcf7765587"
        gesetzt.clear()
        gewartet.clear()
        globals()["_roh"] = lambda m, u, body, k: (gesetzt.append((m, u)) or
                                                   (201, json.dumps({"commit": {"sha": sha_neu}}).encode(), {}))
        fristen = []
        instagram.url_warten = lambda url, laenge, frist=600, takt=15: (gewartet.append((url, laenge))
                                                                        or fristen.append(frist) or True)
        aufrufe.clear()
        e = posten("woche", "2026-11-02", quelle=quelle, start="hand", probe=True, log_pfad=tmp / "log7.json",
                   takt=0)
        bilder_urls = [a[3].get("image_url") for a in aufrufe if a[0] == "graph" and a[3].get("image_url")]
        ok("instagram holt die seiten ueber die raw-adresse des ablage-commits, 120 s",
           e.get("quelle") == "raw" and len(bilder_urls) == 3 and fristen == [120, 120, 120]
           and all(u.startswith("https://raw.githubusercontent.com/neoalphavault-png/kaspa-pulse/%s/ig/karussell/"
                                % sha_neu) for u in bilder_urls)
           and [u for u, _ in gewartet] == bilder_urls)
        globals()["_roh"] = roh_falsch
        os.environ["GITHUB_REF_NAME"] = "fix/x"
        try:
            posten("woche", "2026-11-02", quelle=quelle, start="hand", probe=True, log_pfad=tmp / "log6.json",
                   takt=0)
            ok("ablage unter ig nur von main", False)
        except Stopp as exc:
            ok("ablage unter ig nur von main", "branch main" in str(exc))
    finally:
        globals()["_roh"], instagram.url_warten, instagram.graph = alt2
        for k in ("GITHUB_REPOSITORY", "GITHUB_TOKEN", "GITHUB_REF_NAME"):
            os.environ.pop(k, None)

    # meme ohne neues motiv: kein entwurf, nur nicht faellig
    logm = tmp / "logm.json"
    logm.write_text(json.dumps(gepostet), encoding="utf-8")
    try:
        entwurf("meme", "2026-11-07", tmp / "m", log_pfad=logm, senden=False)
        ok("dasselbe meme-motiv kommt kein zweites mal", False)
    except NichtFaellig as exc:
        ok("dasselbe meme-motiv kommt kein zweites mal", "neues fehlt" in str(exc))
    import meme_wahr
    log_meme = {"posts": [{"art": "meme", "fuer": "2026-10-31", "modus": "scharf", "media": "2",
                           "motiv": meme_wahr.MOTIV}]}
    try:
        meme_sperre(log_meme, "2026-11-07")
        ok("meme-sperre am 7.11. fuer das motiv vom 31.10.", False)
    except NichtFaellig as exc:
        ok("meme-sperre am 7.11. fuer das motiv vom 31.10.", "neues fehlt" in str(exc))
    ok("meme-sperre nicht am tag des posts selbst", meme_sperre(log_meme, "2026-10-31") is None)
    alt_entwurf, alt_ops = globals()["entwurf"], ig().ops
    gemeldet = []

    def entwurf_nicht_dran(*a, **k):
        raise NichtFaellig("meme, but true: das motiv x ging am 2026-10-31 raus, ein neues fehlt.")
    globals()["entwurf"] = entwurf_nicht_dran
    ig().ops = lambda text, *a, **k: gemeldet.append(text)
    alt_out = os.environ.pop("GITHUB_OUTPUT", None)
    try:
        rc = main(["entwurf", "--art", "meme", "--fuer", "2026-11-07"])
    finally:
        globals()["entwurf"], ig().ops = alt_entwurf, alt_ops
        if alt_out is not None:
            os.environ["GITHUB_OUTPUT"] = alt_out
    ok("nicht dran ist gruen (exit 0) mit meldung, nicht rot", rc == 0 and len(gemeldet) == 1
       and "nicht dran" in gemeldet[0] and "neues fehlt" in gemeldet[0])

    # top 5 wallets im meme-takt, nur am freigegebenen samstag (Ben, 08.12.2026)
    ok("wallets nur meme am 12.12., nicht am 19.12., nicht woche",
       wallets("meme", "2026-12-12") and not wallets("meme", "2026-12-19") and not wallets("woche", "2026-12-12"))
    alt_bauen = globals()["bauen"]
    gebaut = []

    def bauen_attrappe(art, fuer, out, look, motiv=None, speicher=None, merken=False):
        gebaut.append((art, fuer, motiv))
        png = Path(out) / "w.png"
        png.write_bytes(b"x")
        return [], "cap", [png], ""
    globals()["bauen"] = bauen_attrappe
    try:
        try:
            mw = entwurf("meme", "2026-12-12", tmp / "w", probe=True, log_pfad=logm, senden=False)
        except NichtFaellig as exc:
            mw = str(exc)
        ok("am 12.12. haelt die meme-sperre die wallets nicht auf, ohne hintergrundmotiv",
           isinstance(mw, dict) and mw["art"] == "meme" and gebaut == [("meme", "2026-12-12", None)])
        try:
            entwurf("meme", "2026-12-19", tmp / "w2", probe=True, log_pfad=logm, senden=False)
            ok("am 19.12. gilt wieder die meme-sperre", False)
        except NichtFaellig as exc:
            ok("am 19.12. gilt wieder die meme-sperre", "neues fehlt" in str(exc))
    finally:
        globals()["bauen"] = alt_bauen
    import contextlib
    import io
    import wallets_woche
    with contextlib.redirect_stdout(io.StringIO()) as wo:
        rc_w = wallets_woche.selbsttest()
    ok("selbsttest wallets_woche (%s)" % wo.getvalue().strip().splitlines()[-1], rc_w == 0)

    # kaspa community (Ben, 28.10.2026), ohne netz, _post ist eine attrappe
    import io
    import contextlib
    import ops_melden
    gesendet = []
    echt_post = ops_melden._post
    alt_env = {k: os.environ.get(k) for k in ops_melden.ARTEN.values()}
    ops_melden._post = lambda url, body, typ, timeout=60: gesendet.append(
        (url.rsplit("/", 1)[1], json.loads(body)["content"])) or 204
    basis = "https://discord.com/api/" + "webhooks/"
    os.environ["DISCORD_WEBHOOK_OPS"] = basis + "1/hand"
    os.environ["DISCORD_WEBHOOK_LOG"] = basis + "2/log"
    mk = {"art": "woche", "motiv": "", "caption": "the week in numbers, week to 24 oct 2026",
          "zahlen": [{"id": "hashrate", "kopf": "HASHRATE", "zahl": "369 PH/s",
                      "satz": "network hashrate, +3.2% against the week to 17 oct", "quelle": "source kaspa rest api",
                      "woche": "2026-10-24"}]}
    ep = {"modus": "scharf", "permalink": "https://www.instagram.com/p/abc/"}

    def lauf(**kw):
        with contextlib.redirect_stdout(io.StringIO()):
            return community_melden("2026-11-02", log_pfad=tmp / "logc.json", **kw)
    try:
        satz = community_satz(mk)
        ok("satz klein, mit zahl, datum und source", satz ==
           "more work secured kaspa than a week before, 369 ph/s in the week to 24 oct 2026, source kaspa rest api.",
           ) if satz else ok("satz klein, mit zahl, datum und source", False)
        import content_wache
        ok("satz besteht die textregeln, ohne link und hashtag",
           content_wache.text_verstoesse(satz) == [] and "http" not in satz and "#" not in satz)
        ok("probe nur nach log", lauf(eintrag=ep, manifest=mk, probe=True) == "log"
           and [g[0] for g in gesendet] == ["log"] and "PROBE" in gesendet[-1][1])
        ok("probe merkt nichts", not (tmp / "logc.json").exists())
        gesendet.clear()
        ok("gepostet, von hand nach moderator-only", lauf(eintrag=ep, manifest=mk) == "hand"
           and [g[0] for g in gesendet] == ["hand"])
        t = gesendet[-1][1]
        ok("nennt zeit, plattform, permalink und satz",
           t.startswith("📤 VON HAND Mo ab 19:15, Instagram-App, Kanal Kaspa Community.")
           and "https://www.instagram.com/p/abc/" in t and satz in t)
        ok("hoechstens eine aufforderung je woche", lauf(eintrag=ep, manifest=mk) is None and len(gesendet) == 1)
        (tmp / "logc.json").unlink()
        gesendet.clear()
        ok("nicht gepostet, nur nach ops-log", lauf(eintrag={"modus": "trocken"}, manifest=mk,
                                                     grund_kein="KARUSSELL_LIVE ist nicht gesetzt") == "log"
           and [g[0] for g in gesendet] == ["log"] and "kein Beitrag fuer Kaspa Community" in gesendet[-1][1])
        ok("kein-beitrag auch nur einmal", lauf(grund_kein="x") is None and len(gesendet) == 1)
        ok("spaeter gepostet geht trotzdem von hand", lauf(eintrag=ep, manifest=mk) == "hand")
        (tmp / "logc.json").unlink()
        gesendet.clear()
        for name, mm in (("token", dict(mk, caption="kcc-20 tokens this week")),
                         ("meme", dict(mk, motiv="block-espresso")),
                         ("krc", dict(mk, zahlen=[dict(mk["zahlen"][0], satz="krc-20 mints")]))):
            if (tmp / "logc.json").exists():
                (tmp / "logc.json").unlink()
            lauf(eintrag=ep, manifest=mm)
            ok("sperre %s, nicht teilen mit grund" % name, "Diese Woche nicht in Kaspa Community teilen, Grund"
               in gesendet[-1][1] and "Text zum Kopieren" not in gesendet[-1][1])
        ok("kaspa-kern ohne sperre", community_sperre(mk) == "")
    finally:
        ops_melden._post = echt_post
        for k, v in alt_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    # rot im schritt posten: VON-HAND-meldung mit den seiten und der caption
    # als codeblock (Ben, 19.11.2026). ein roter fall wie am 14.11.
    from PIL import Image
    seiten = []
    for i in range(3):
        b = tmp / ("vh-%d.jpg" % i)
        Image.new("RGB", (108, 135), (240, 240, 230)).save(b)
        seiten.append(b)
    cap = "295,043 addresses hold at least 100 KAS.\n\nSource kaspalytics, 15 Nov 2026.\n\n#kaspa"
    gemeldet = []
    import ops_melden as _om
    # nichts davon darf in das echte log schreiben (20.11.2026: der test schrieb
    # einen community-eintrag fuer sa 21.11. in data/karussell-log.json). LOG
    # zeigt auf tmp, community_melden ist ersetzt, und das datum ist ein samstag,
    # den es im betrieb nie gibt
    alt_hand, alt_posten, alt_ausgabe = _om.hand, globals()["posten"], globals()["ausgabe_datei"]
    alt_log, alt_community = globals()["LOG"], globals()["community_melden"]
    globals()["LOG"] = tmp / "karussell-log-test.json"
    community = []
    globals()["community_melden"] = lambda *a, **k: community.append((a, k))
    SA_TEST = "1999-01-02"

    def rot(*a, **k):
        rot.stand = {"manifest": {"caption": cap}, "bilder": seiten}
        raise Stopp("bild nicht oeffentlich, http 404")
    _om.hand = lambda text, dateien=None, was="meldung": gemeldet.append((text, list(dateien or [])))
    globals()["posten"], globals()["ausgabe_datei"] = rot, (lambda **k: None)
    try:
        r = main(["posten", "--art", "woche", "--fuer", SA_TEST, "--start", "takt"])
        t, d = gemeldet[-1] if gemeldet else ("", [])
        ok("posten rot, exit 1 und eine meldung", r == 1 and len(gemeldet) == 1)
        ok("meldung beginnt mit VON HAND und nennt den grund", t.startswith(_om.VON_HAND)
           and "bild nicht oeffentlich, http 404" in t and "instagram" in t and "19:00 Berlin" in t)
        ok("caption als codeblock", "```\n%s\n```" % cap in t)
        ok("die seiten als bilder, in der reihenfolge", [x[0] for x in d] == seiten
           and all(x[1] == "image/jpeg" for x in d))
        gemeldet.clear()
        rot2 = lambda *a, **k: (_ for _ in ()).throw(Stopp("kein entwurf"))
        rot2.stand = None
        globals()["posten"] = rot2
        main(["posten", "--art", "woche", "--fuer", SA_TEST, "--start", "takt"])
        ok("ohne entwurf trotzdem eine meldung, ohne bilder",
           len(gemeldet) == 1 and gemeldet[0][1] == [] and "die seiten fehlen" in gemeldet[0][0])
        gemeldet.clear()
        main(["posten", "--art", "woche", "--fuer", SA_TEST, "--start", "takt", "--probe"])
        ok("eine probe meldet nichts", gemeldet == [])
        lang = von_hand_melden("woche", SA_TEST, "x", {"manifest": {"caption": "y" * 2100},
                                                          "bilder": seiten}, sender=lambda t, d, was: gemeldet.append((t, d)))
        ok("lange caption als caption.txt dazu", len(lang) <= _om.GRENZE and gemeldet[-1][1][-1][0].name == "caption.txt")
        ok("community_melden lief nur ersetzt, nie gegen das echte log", len(community) >= 1)
        spur = tmp / "spur.json"
        spur.write_text("{}")

        def schreibt():
            spur.write_text('{"x": 1}')
            return 0
        with contextlib.redirect_stdout(io.StringIO()):     # die absichtliche FEHL-zeile nicht ins log
            neg = selbsttest_ohne_spuren([spur], schreibt)
        ok("ein test, der ins log schreibt, ist rot und wird zurueckgesetzt", neg == 1 and spur.read_text() == "{}")
    finally:
        _om.hand = alt_hand
        globals()["posten"], globals()["ausgabe_datei"] = alt_posten, alt_ausgabe
        globals()["LOG"], globals()["community_melden"] = alt_log, alt_community
    print("%d fehler" % fehler)
    return 1 if fehler else 0


# ------------------------------------------------------------ main

def ausgabe_datei(**werte):
    p = os.environ.get("GITHUB_OUTPUT", "")
    if p:
        with open(p, "a", encoding="utf-8") as fh:
            for k, v in werte.items():
                fh.write("%s=%s\n" % (k, v))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("schritt", nargs="?", choices=["entwurf", "posten", "datum"])
    ap.add_argument("--art", choices=ARTEN)
    ap.add_argument("--fuer", default="")
    ap.add_argument("--out", default="graphics/karussell")
    ap.add_argument("--quelle", default="", help="ordner mit manifest.json, ohne: artefakt des entwurfs")
    ap.add_argument("--start", choices=["hand", "takt"], default="hand")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--selbsttest", "--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selbsttest:
        return selbsttest_ohne_spuren()
    if not a.schritt or not a.art:
        ap.error("schritt und --art fehlen")
    fuer = fuer_aufloesen(a.art, a.fuer)
    ausgabe_datei(fuer=fuer)
    if a.schritt == "datum":
        print(fuer)
        return 0
    try:
        if a.schritt == "entwurf":
            entwurf(a.art, fuer, a.out, probe=a.probe)
        else:
            e = posten(a.art, fuer, quelle=a.quelle or None, start=a.start, probe=a.probe)
            text = ("karussell %s fuer %s %s%s" % (
                a.art, fuer, "veroeffentlicht " + e.get("permalink", "") if e["modus"] == "scharf"
                else "trocken durchgelaufen, container %s, nicht veroeffentlicht" % e.get("container"),
                " (probe)" if a.probe else ""))
            sag(text)
            ig().ops(text)
            if a.art == "woche" and (a.start == "takt" or a.probe):
                community_melden(fuer, e, getattr(posten, "manifest", None),
                                 grund_kein="KARUSSELL_LIVE ist nicht gesetzt, nur trocken" if e["modus"] != "scharf"
                                 else "", probe=a.probe)
    except Stopp as exc:
        sag("STOPP %s" % exc)
        if a.schritt == "posten" and not a.probe:
            _von_hand_sicher(a.art, fuer, "stopp, %s" % sauber(exc))
        if a.schritt == "posten" and a.art == "woche" and a.start == "takt" and not a.probe:
            community_melden(fuer, grund_kein="der posten-lauf stoppte, %s" % sauber(exc))
        return 1
    except NichtFaellig as exc:
        # VOR dem allgemeinen except: NichtFaellig ist eine Exception und lief
        # sonst als Fehler durch (7.11.2026, meme entwurf und posten rot)
        sag("nicht dran, %s" % exc)
        ig().ops("karussell %s fuer %s nicht dran, %s" % (a.art, fuer, exc))
        ausgabe_datei(gebaut="0")
        return 0
    except Exception as exc:                               # noqa: BLE001
        if a.schritt == "posten" and not a.probe:
            _von_hand_sicher(a.art, fuer, "%s, %s" % (type(exc).__name__, sauber(exc)))
        if a.schritt == "posten" and a.art == "woche" and a.start == "takt" and not a.probe:
            try:
                community_melden(fuer, grund_kein="der posten-lauf brach ab, %s" % type(exc).__name__)
            except Exception:                              # noqa: BLE001
                pass
        raise
    ausgabe_datei(gebaut="1")
    return 0


def selbsttest_ohne_spuren(pfade=None, test=None):
    """Der Selbsttest, danach die Pruefung: data/karussell-log.json ist
    byte-gleich wie vorher (Ben, 20.11.2026). Sonst wird die Datei
    zurueckgesetzt und der Test ist rot."""
    pfade = [Path(p) for p in (pfade or [LOG])]
    vorher = {p: (p.read_bytes() if p.exists() else None) for p in pfade}
    r = (test or selbsttest)()
    geaendert = [p for p in pfade if (p.read_bytes() if p.exists() else None) != vorher[p]]
    for p in geaendert:
        if vorher[p] is None:
            p.unlink()
        else:
            p.write_bytes(vorher[p])
    print("%-4s selbsttest laesst %s byte-gleich" % ("ok" if not geaendert else "FEHL",
                                                     ", ".join(p.name for p in pfade)))
    if geaendert:
        print("     geaendert und zurueckgesetzt: %s" % ", ".join(str(p) for p in geaendert))
        return 1
    return r


def _von_hand_sicher(art, fuer, grund):
    """Die VON-HAND-Meldung, ohne dass ihr Scheitern den roten Lauf verdeckt."""
    try:
        von_hand_melden(art, fuer, grund, getattr(posten, "stand", None))
    except Exception as exc:                               # noqa: BLE001
        sag("von-hand-meldung gescheitert, %s" % type(exc).__name__)


if __name__ == "__main__":
    sys.exit(main())
