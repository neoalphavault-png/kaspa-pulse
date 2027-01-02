#!/bin/sh
# ausloesen.sh - die Zuordnung Takt -> Workflow. Eine Stelle, an der
# steht, was wann ausgeloest wird. Keine Werte, nur Namen.
set -eu
HIER="$(dirname "$0")"
case "$1" in
  tagesgrafik)
    # ACHTUNG, hier lag der Fehler am 10.10.2026: ein Takt OHNE Eingaben
    # nimmt die Vorbelegungen von tagesgrafik.yml - und senden steht dort
    # absichtlich auf false. Lauf 37 hat die Grafik gebaut und das Artefakt
    # hochgeladen, aber nichts nach #moderator-only geschickt und nichts ins
    # Log geschrieben. Darum stehen alle drei Eingaben ausdruecklich da,
    # genau wie bei Bens Handstart:
    #   senden=true     Kontrolle nach #ops-log, X-Post als VON HAND nach #moderator-only
    #   form=           leer heisst Rotation, keine Form von Hand
    #   instagram=aus   der Instagram-Job laeuft zu seiner eigenen Zeit
    #
    # senden geht als Text "true" raus, nicht als JSON-Wahrheitswert. Beide
    # Wege waeren richtig, aber den Text prueft der Workflow ohnehin genau
    # so ([ "$SENDEN" = "true" ]), und diese Form hat der Dispatch schon
    # verschickt. Ein 422 morgen um 07:30 waere teurer als die Eleganz.
    "$HIER/takt.sh" "$REPO_PULSE" tagesgrafik.yml senden=true form= instagram=aus
    ;;
  instagram-bild)
    # Der Job "instagram" in tagesgrafik.yml. scharf steuert IG_LIVE hier,
    # der zweite Schalter ist die Repository-Variable IG_MODUS. trocken
    # laeuft als Handstart (ohne Zeitfenster, ohne Tagessperre, nie
    # scharf), scharf als Takt (Fenster und Tagessperre gelten).
    "$HIER/takt.sh" "$REPO_PULSE" tagesgrafik.yml "instagram=${IG_LIVE:-trocken}"
    ;;
  threads)
    # threads.yml (Ben, 17.10.2026). scharf steuert THREADS_LIVE hier, der
    # zweite Schalter ist die Repository-Variable THREADS_LIVE. trocken legt
    # nur den Container an und veroeffentlicht nie.
    "$HIER/takt.sh" "$REPO_PULSE" threads.yml "modus=${THREADS_LIVE:-trocken}"
    ;;
  # Karussell und Meme (Ben, 25.10.2026): je Termin zwei Takte. Der Entwurf
  # 2 Stunden vorher nach #ops-log, zum Termin der Posten-Lauf.
  # start=takt erlaubt scharf, aber nur mit der Variable KARUSSELL_LIVE=true
  # auf GitHub, im Fenster um die Postzeit und ohne KARUSSELL_STOPP. fuer
  # bleibt leer: der Lauf nimmt den Termin dieser Art von heute.
  karussell-woche-entwurf)
    "$HIER/takt.sh" "$REPO_PULSE" karussell.yml art=woche schritt=entwurf fuer= start=takt
    ;;
  karussell-woche)
    "$HIER/takt.sh" "$REPO_PULSE" karussell.yml art=woche schritt=posten fuer= start=takt
    ;;
  karussell-story-entwurf)
    "$HIER/takt.sh" "$REPO_PULSE" karussell.yml art=story schritt=entwurf fuer= start=takt
    ;;
  karussell-story)
    "$HIER/takt.sh" "$REPO_PULSE" karussell.yml art=story schritt=posten fuer= start=takt
    ;;
  karussell-meme-entwurf)
    # "Meme, but true", die Blockrate wird im Entwurf am Posttag gemessen
    "$HIER/takt.sh" "$REPO_PULSE" karussell.yml art=meme schritt=entwurf fuer= start=takt
    ;;
  story-vorlage)
    # story-vorlage.yml (Ben, 24.10.2026), Mo bis Sa 07:45. Nur Vorlage und
    # Anleitung nach #moderator-only, Ben postet von Hand. senden=true wie
    # bei der Tagesgrafik ausdruecklich, die Vorbelegung ist false.
    "$HIER/takt.sh" "$REPO_PULSE" story-vorlage.yml datum= senden=true
    ;;
  ig-story-auto)
    # ig-story-auto.yml (Ben, 27.10.2026), Di und Do 17:30. Scharf entscheidet
    # der Workflow selbst (IG_STORY_AUTO_LIVE, Zeitfenster, Merkdatei).
    "$HIER/takt.sh" "$REPO_PULSE" ig-story-auto.yml modus=takt
    ;;
  karussell-meme)
    "$HIER/takt.sh" "$REPO_PULSE" karussell.yml art=meme schritt=posten fuer= start=takt
    ;;
  # Schalter-Karussell zum Reward Cut, einmalig Fr 6.11.2026 (Ben, 30.10.2026).
  # fuer steht fest, karussell_post.py nimmt die Art schalter nur an diesem Tag.
  karussell-schalter-entwurf)
    "$HIER/takt.sh" "$REPO_PULSE" karussell.yml art=schalter schritt=entwurf fuer=2026-11-06 start=takt
    ;;
  karussell-schalter)
    "$HIER/takt.sh" "$REPO_PULSE" karussell.yml art=schalter schritt=posten fuer=2026-11-06 start=takt
    ;;
  reel)
    # Leere Eingaben: der Lauf nimmt den Short, der jetzt faellig ist.
    # live steuert die Variable REELS_LIVE, nicht der Takt.
    "$HIER/takt.sh" "$REPO_STUDIO" instagram-reel.yml "live=${REEL_LIVE:-false}"
    ;;
  weeklynumbers)
    # ACHTUNG: dry_run steht auf GitHub auf true. Ein Takt ohne dieses
    # Feld rechnet nur und postet nicht. Scharf wird er ueber WN_DRY_RUN
    # in takt.conf, bewusst und an einer Stelle.
    "$HIER/takt.sh" "$REPO_PULSE" weeklynumbers.yml "dry_run=${WN_DRY_RUN:-true}"
    ;;
  cheat-sheet)
    # Einmal im Monat, am 1. um 09:00 Berlin. start=takt sagt dem Workflow,
    # dass der Monatslauf kommt (Ben, 02.01.2027). Veroeffentlicht wird nur,
    # wenn zusaetzlich die Variable CHEAT_SHEET_LIVE auf "scharf" steht, heute
    # der 1. ist und der Monat noch keine Ausgabe hat. Sonst baut der Lauf
    # und schickt PDF und Deckblatt VON HAND nach #moderator-only. Bis
    # Januar gab der Takt nichts mit, und der Workflow verlangte von einem
    # Dispatch zusaetzlich veroeffentlichen, das der Takt nie setzte.
    "$HIER/takt.sh" "$REPO_PULSE" cheat-sheet.yml start=takt
    ;;
  number-of-day)
    "$HIER/takt.sh" "$REPO_PULSE" number-of-day.yml
    ;;
  tn14-zaehlung)
    # Testnet-14, Zaehlung des Vortags (UTC). Ohne Eingabe zaehlt der Lauf
    # gestern, wie ein Handstart mit leerem Feld "tag".
    "$HIER/takt.sh" "$REPO_PULSE" tn14-zaehlung.yml
    ;;
  shorts-nachtrag)
    # Mittwochs 10:30 und, falls noetig, 11:00. Der Workflow sucht sich
    # Woche und Schluessel selbst (die laufende Woche, Schluessel "mi")
    # und bricht ab, wenn number-of-day.json noch nicht von heute ist.
    # Keine Eingaben: shorts-nachtrag.yml hat keine, die zaehlt.
    "$HIER/takt.sh" "$REPO_STUDIO" shorts-nachtrag.yml
    ;;
  uhrwerk)
    # Reichweiten-Uhrwerk, alle 6 Stunden. Der Takt kommt von hier, die
    # Zahlen holt der Lauf auf GitHub, weil dort die Tokens liegen und
    # nirgends sonst. modus steuert UHRWERK_LIVE in takt.conf: trocken
    # schreibt die Schnappschuesse und meldet nur nach #ops-log.
    "$HIER/takt.sh" "$REPO_PULSE" uhrwerk.yml "modus=${UHRWERK_LIVE:-trocken}"
    ;;
  uhrwerk-trichter)
    # Montags: Anmeldungen je Kanal aus Brevo, dazu die Rohtabelle.
    "$HIER/takt.sh" "$REPO_PULSE" uhrwerk.yml "modus=${UHRWERK_LIVE:-trocken}" trichter=true
    ;;
  *)
    echo "unbekannter takt: $1" >&2
    exit 1
    ;;
esac
