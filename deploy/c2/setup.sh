#!/bin/sh
# setup.sh - c2 einrichten: Entity-X-Alarm und Taktgeber.
#
# IN DIESER DATEI STEHT KEIN WERT. Kein Token, kein Webhook, keine IP,
# kein Hostname. Namen ja, Werte nein.
#
# Jeder Schritt ist wiederholbar. Ein zweiter Lauf aendert nichts, was
# schon richtig steht, und bricht ab, statt etwas zu ueberschreiben.
#
#   sudo ./setup.sh grundlage         Pakete, Nutzer, Ordner, Deploy-Key erzeugen
#   sudo ./setup.sh klonen            Repo nach /opt/kaspa-pulse holen
#   sudo ./setup.sh runner DATEI      oeffentlichen Actions-Schluessel eintragen
#   sudo ./setup.sh hostkey           die Zeile fuer SERVER_HOST_KEY zeigen
#   sudo ./setup.sh haerten           sshd: keine Passwoerter, kein root-Login
#   sudo ./setup.sh units             Units verlinken und starten
#   sudo ./setup.sh nachziehen        Update holen, neu einlesen, neu starten
#   sudo ./setup.sh pruefen           Gegenprobe, zeigt keine Werte
#   sudo ./setup.sh wache [KETTE]     Upgrade-Wache einrichten und starten (Standard zcash-mainnet)
#   sudo ./setup.sh wache-aus [KETTE] Upgrade-Wache nach dem Fenster anhalten
#   sudo ./setup.sh bch-lauscher      zweiten BCH-Tempnet-Zuhoerer einrichten und starten
#   sudo ./setup.sh bch-lauscher-aus  ihn vor dem Tempnet-Ende anhalten
#   sudo ./setup.sh bchn              BCHN geprunt einrichten (Start erst nach dem 15.11. 12:00 UTC)
#   sudo ./setup.sh bchn-stand        Hoehe und Fortschritt des Knotens
#   sudo ./setup.sh bchn-aus          Knoten anhalten
#
# Reihenfolge: grundlage, Deploy Key auf GitHub eintragen, klonen,
# runner, hostkey, haerten, dann die Secrets (server-secrets.yml und
# systemd-ask-password), zuletzt units. Die ganze Liste steht in
# deploy/c2/EINRICHTUNG.md.
set -eu

ZIEL=/opt/kaspa-pulse
REPO_SSH="git@github.com:neoalphavault-png/kaspa-pulse.git"
DIENSTNUTZER=kpbot          # laesst die Dienste laufen, haelt den Deploy Key
UEBERTRAGER=kpdeploy        # nimmt die Secrets von den Actions an, nichts sonst
CRED=/etc/credstore.encrypted
# Veroeffentlicht von GitHub, docs.github.com -> "GitHub's SSH key
# fingerprints". Stimmt die Gegenprobe nicht, ist etwas zwischen uns und
# GitHub - dann nicht weitermachen.
GITHUB_ED25519="SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU"

# Die Takte an EINER Stelle (Ben, 12.10.2026). Vorher stand die Liste
# dreimal da, und ein neuer Takt fehlte genau in nachziehen - also dort, wo
# er auf c2 ankommen muesste. Wer einen Takt hinzufuegt, legt die
# .timer-Datei unter taktgeber/ ab und schreibt den Namen hier hin.
TAKTE="tagesgrafik instagram-bild reel weeklynumbers number-of-day cheat-sheet shorts-nachtrag story-vorlage ig-story-auto
karussell-woche-entwurf karussell-woche karussell-story-entwurf karussell-story
karussell-meme-entwurf karussell-meme
karussell-schalter-entwurf karussell-schalter
tn14-zaehlung"
ALARM_UNITS="entity-x-alarm.service entity-x-sync.service entity-x-sync.timer"

meldung() { printf '\n== %s\n' "$*"; }
hinweis() { printf '   %s\n' "$*"; }
warnung() { printf '   ACHTUNG: %s\n' "$*" >&2; }

# Kennt systemd diese Unit schon? Nur so laesst sich ein neuer Timer von
# einem bestehenden unterscheiden, und nur das entscheidet, ob er verlinkt
# und aktiviert oder einfach neu gestartet wird.
bekannt() { systemctl cat "$1" >/dev/null 2>&1; }

root_sein() {
  [ "$(id -u)" = "0" ] || { echo "setup.sh braucht sudo" >&2; exit 1; }
}

hier() { CDPATH='' cd -- "$(dirname -- "$0")" && pwd; }

# ---------------------------------------------------------------- grundlage
grundlage() {
  root_sein

  meldung "Pakete"
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  # Mehr braucht c2 nicht: entity_x_alert.py und takt.sh kommen mit der
  # Standardbibliothek und curl aus, nichts wird nachinstalliert.
  apt-get install -y -qq git curl python3 ca-certificates openssh-client
  hinweis "python3 $(python3 -V 2>&1 | cut -d' ' -f2), git $(git --version | cut -d' ' -f3)"

  meldung "Nutzer"
  if id "$DIENSTNUTZER" >/dev/null 2>&1; then
    hinweis "$DIENSTNUTZER gibt es schon"
  else
    useradd --system --create-home --shell /bin/bash "$DIENSTNUTZER"
    hinweis "$DIENSTNUTZER angelegt, kein Passwort, kein Fernzugang"
  fi
  if id "$UEBERTRAGER" >/dev/null 2>&1; then
    hinweis "$UEBERTRAGER gibt es schon"
  else
    # /bin/sh, weil der erzwungene Befehl in authorized_keys eine Shell
    # braucht. Ein Terminal bekommt dieser Nutzer trotzdem nie, dafuer
    # sorgt restrict in der authorized_keys.
    useradd --system --create-home --shell /bin/sh "$UEBERTRAGER"
    hinweis "$UEBERTRAGER angelegt, nimmt nur Credentials an"
  fi
  passwd -l "$DIENSTNUTZER" >/dev/null 2>&1 || true
  passwd -l "$UEBERTRAGER" >/dev/null 2>&1 || true

  meldung "Ordner"
  install -d -o root -g root -m 0700 "$CRED"
  install -d -o "$DIENSTNUTZER" -g "$DIENSTNUTZER" -m 0755 /var/lib/kaspa-pulse
  hinweis "$CRED (700, root) und /var/lib/kaspa-pulse ($DIENSTNUTZER)"

  meldung "Schreibhilfen fuer die Credentials"
  QUELLE="$(hier)/credstore"
  install -o root -g root -m 0755 "$QUELLE/kp-credstore-put" /usr/local/sbin/kp-credstore-put
  install -o root -g root -m 0755 "$QUELLE/kp-credstore-ssh" /usr/local/sbin/kp-credstore-ssh
  TMP="$(mktemp)"
  {
    echo "# Kaspa Pulse: der Uebertrager darf genau zwei Befehle als root,"
    echo "# beide zeigen keinen Wert. Angelegt von deploy/c2/setup.sh."
    echo "$UEBERTRAGER ALL=(root) NOPASSWD: /usr/local/sbin/kp-credstore-put, /usr/bin/ls -l --time-style=long-iso $CRED"
  } > "$TMP"
  chmod 0440 "$TMP"
  visudo -c -f "$TMP" >/dev/null
  install -o root -g root -m 0440 "$TMP" /etc/sudoers.d/kaspa-pulse-credstore
  rm -f "$TMP"
  visudo -c >/dev/null
  hinweis "/etc/sudoers.d/kaspa-pulse-credstore geprueft"

  meldung "github.com als bekannter Host"
  SSHDIR="$(getent passwd "$DIENSTNUTZER" | cut -d: -f6)/.ssh"
  install -d -o "$DIENSTNUTZER" -g "$DIENSTNUTZER" -m 0700 "$SSHDIR"
  ssh-keyscan -t ed25519 github.com > "$SSHDIR/known_hosts.neu" 2>/dev/null
  FP="$(ssh-keygen -lf "$SSHDIR/known_hosts.neu" | awk '{print $2}')"
  if [ "$FP" != "$GITHUB_ED25519" ]; then
    rm -f "$SSHDIR/known_hosts.neu"
    echo "ABBRUCH: github.com zeigt $FP, erwartet $GITHUB_ED25519." >&2
    echo "Vergleichen mit docs.github.com, 'GitHub's SSH key fingerprints'." >&2
    exit 1
  fi
  mv "$SSHDIR/known_hosts.neu" "$SSHDIR/known_hosts"
  chown "$DIENSTNUTZER:$DIENSTNUTZER" "$SSHDIR/known_hosts"
  chmod 0600 "$SSHDIR/known_hosts"
  hinweis "Fingerabdruck stimmt: $FP"

  meldung "Deploy Key"
  if [ -f "$SSHDIR/id_ed25519" ]; then
    hinweis "gibt es schon, bleibt wie er ist"
  else
    sudo -u "$DIENSTNUTZER" ssh-keygen -q -t ed25519 -N "" \
      -C "c2 deploy key kaspa-pulse" -f "$SSHDIR/id_ed25519"
    hinweis "neu erzeugt, der private Teil verlaesst diesen Rechner nicht"
  fi
  echo
  echo "Diesen oeffentlichen Teil auf GitHub eintragen:"
  echo "  Settings -> Deploy keys -> Add deploy key, 'Allow write access' AN"
  echo
  cat "$SSHDIR/id_ed25519.pub"
  echo
  hinweis "Danach: sudo ./setup.sh klonen"
}

# ------------------------------------------------------------------- klonen
klonen() {
  root_sein
  if [ -d "$ZIEL/.git" ]; then
    meldung "Repo steht schon, hole den neuesten Stand"
    sudo -u "$DIENSTNUTZER" git -C "$ZIEL" pull --ff-only
  else
    meldung "Gegenprobe: erreicht der Deploy Key das Repo?"
    # GitHub antwortet auf ssh -T immer mit Code 1, der Text zaehlt.
    AUS="$(sudo -u "$DIENSTNUTZER" ssh -o BatchMode=yes -T git@github.com 2>&1 || true)"
    case "$AUS" in
      *"successfully authenticated"*) hinweis "$AUS" ;;
      *) echo "ABBRUCH: $AUS" >&2
         echo "Der Deploy Key ist noch nicht eingetragen, oder ohne Schreibrecht." >&2
         exit 1 ;;
    esac
    meldung "Klonen nach $ZIEL"
    install -d -o "$DIENSTNUTZER" -g "$DIENSTNUTZER" -m 0755 "$ZIEL"
    sudo -u "$DIENSTNUTZER" git clone --quiet "$REPO_SSH" "$ZIEL"
  fi
  chown -R "$DIENSTNUTZER:$DIENSTNUTZER" "$ZIEL"
  hinweis "Stand: $(sudo -u "$DIENSTNUTZER" git -C "$ZIEL" log --oneline -1)"
}

# ------------------------------------------------------------------- runner
runner() {
  root_sein
  DATEI="${1:?Datei mit dem oeffentlichen Actions-Schluessel fehlt}"
  [ -f "$DATEI" ] || { echo "$DATEI gibt es nicht" >&2; exit 1; }
  ssh-keygen -lf "$DATEI" >/dev/null || { echo "$DATEI ist kein Schluessel" >&2; exit 1; }
  case "$(cat "$DATEI")" in
    *PRIVATE*) echo "ABBRUCH: das ist der PRIVATE Teil. Nur .pub eintragen." >&2; exit 1 ;;
  esac
  SSHDIR="$(getent passwd "$UEBERTRAGER" | cut -d: -f6)/.ssh"
  install -d -o "$UEBERTRAGER" -g "$UEBERTRAGER" -m 0700 "$SSHDIR"
  [ "$(wc -l < "$DATEI")" -le 1 ] || { echo "ABBRUCH: $DATEI hat mehr als eine Zeile" >&2; exit 1; }
  # restrict: kein Terminal, kein Forwarding, kein Agent. command: nur
  # kp-credstore-ssh, also put und liste - nie eine Shell.
  #
  # Uebernommen werden NUR Art und Schluessel ($1 und $2), der Kommentar
  # wird selbst gesetzt. Sonst koennte ein Kommentar mit Zeilenumbruch
  # eine zweite, unbeschraenkte Zeile einschmuggeln.
  printf 'restrict,command="/usr/local/sbin/kp-credstore-ssh" %s %s github-actions-server-secrets\n' \
    "$(awk 'NR==1{print $1}' "$DATEI")" "$(awk 'NR==1{print $2}' "$DATEI")" \
    > "$SSHDIR/authorized_keys"
  chown "$UEBERTRAGER:$UEBERTRAGER" "$SSHDIR/authorized_keys"
  chmod 0600 "$SSHDIR/authorized_keys"
  meldung "Actions-Schluessel eingetragen"
  hinweis "$(ssh-keygen -lf "$DATEI")"
  hinweis "Dieser Schluessel kann nur 'put <name>' und 'liste', keine Shell."
}

# ------------------------------------------------------------------ hostkey
hostkey() {
  root_sein
  IP="$(ip -4 route get 1.1.1.1 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i=="src") print $(i+1); exit}')"
  [ -n "$IP" ] || IP="$(hostname -I 2>/dev/null | awk '{print $1}')"
  [ -n "$IP" ] || { echo "IPv4 nicht gefunden, bitte von Hand einsetzen" >&2; exit 1; }
  meldung "Diese eine Zeile ist der Wert fuer das Secret SERVER_HOST_KEY"
  hinweis "Sie enthaelt die IP. Nur ins Secret einsetzen, nicht in einen Chat."
  echo
  awk -v ip="$IP" '{print ip, $1, $2}' /etc/ssh/ssh_host_ed25519_key.pub
  echo
  hinweis "Fingerabdruck zum Vergleich mit dem Mac:"
  hinweis "$(ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub)"
}

# ------------------------------------------------------------------ haerten
haerten() {
  root_sein
  install -d -m 0755 /etc/ssh/sshd_config.d
  cat > /etc/ssh/sshd_config.d/10-kaspa-pulse.conf <<'KONF'
# Kaspa Pulse c2. Nur Schluessel, kein Passwort, kein root-Login.
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin prohibit-password
X11Forwarding no
AllowAgentForwarding no
MaxAuthTries 3
KONF
  chmod 0644 /etc/ssh/sshd_config.d/10-kaspa-pulse.conf
  sshd -t
  meldung "sshd-Einstellung geprueft, lade neu"
  systemctl reload ssh 2>/dev/null || systemctl reload sshd
  hinweis "Die offene Sitzung bleibt. Vor dem Abmelden eine zweite Sitzung oeffnen."
}

# -------------------------------------------------------------------- units
units() {
  root_sein
  FEHLT=""
  for n in discord_webhook telegram_bot_token telegram_chat_id gh_dispatch_token; do
    [ -s "$CRED/$n" ] || FEHLT="$FEHLT $n"
  done
  if [ -n "$FEHLT" ]; then
    echo "ABBRUCH: diese Credentials fehlen noch:$FEHLT" >&2
    echo "discord_webhook, telegram_* kommen mit server-secrets.yml," >&2
    echo "gh_dispatch_token von Hand, siehe deploy/c2/taktgeber/README.md." >&2
    exit 1
  fi
  A="$ZIEL/deploy/c2/entity-x-alarm"
  T="$ZIEL/deploy/c2/taktgeber"
  meldung "Units verlinken"
  for u in $ALARM_UNITS; do
    systemctl link "$A/$u"
  done
  systemctl link "$T/takt@.service"
  for t in $TAKTE; do
    systemctl link "$T/takt-$t.timer"
  done
  systemctl daemon-reload
  meldung "Starten"
  systemctl enable --now entity-x-alarm.service entity-x-sync.timer
  for t in $TAKTE; do
    systemctl enable --now "takt-$t.timer"
  done
  hinweis "journalctl -u entity-x-alarm -f  zeigt jede Minute eine Zeile"
}

# --------------------------------------------------------------- nachziehen
# Ein Update aus dem Repo uebernehmen: holen, NEUE Units einrichten, neu
# einlesen, starten, Kontrolle zeigen. Ein Befehl, damit nichts vergessen
# wird.
#
# DIE REIHENFOLGE IST DER GANZE PUNKT (Ben, 12.10.2026). Vorher hat
# nachziehen die Timer sofort neu gestartet. Ein Timer, der mit dem Update
# NEU dazukam, war systemd aber nie bekannt gemacht worden - systemctl
# restart antwortete "Unit takt-cheat-sheet.timer not found", und weil das
# Skript mit "set -e" laeuft, war danach Schluss: der Alarm wurde nicht neu
# gestartet und die Kontrolle lief nicht mehr.
#
# Darum jetzt: erst verlinken, was neu ist, dann einmal einlesen, dann
# starten. Und kein einzelner Fehlschlag beendet den Lauf mehr. Was nicht
# anlief, steht am Ende gesammelt da, und der Rueckgabewert bleibt rot.
nachziehen() {
  root_sein
  A="$ZIEL/deploy/c2/entity-x-alarm"
  T="$ZIEL/deploy/c2/taktgeber"
  FEHLER=""
  NEU=""
  OHNE=""

  meldung "Stand holen"
  sudo -u "$DIENSTNUTZER" git -C "$ZIEL" pull --ff-only
  hinweis "$(sudo -u "$DIENSTNUTZER" git -C "$ZIEL" log --oneline -1)"

  meldung "Neue Units einrichten"
  for u in $ALARM_UNITS takt@.service; do
    d="$A/$u"
    [ -f "$d" ] || d="$T/$u"
    if [ ! -f "$d" ]; then
      FEHLER="$FEHLER $u(fehlt im repo)"
      continue
    fi
    bekannt "$u" && continue
    hinweis "$u ist neu, wird verlinkt"
    systemctl link "$d" || FEHLER="$FEHLER $u(link)"
  done
  for t in $TAKTE; do
    d="$T/takt-$t.timer"
    if [ ! -f "$d" ]; then
      # Steht der Name in TAKTE, fehlt die Datei aber, ist der Verweis
      # eines Updates kaputt. Dann auch nicht starten versuchen, sonst
      # steht derselbe Timer zweimal im Fehlerbericht.
      FEHLER="$FEHLER takt-$t.timer(fehlt im repo)"
      OHNE="$OHNE $t"
      continue
    fi
    bekannt "takt-$t.timer" && continue
    hinweis "takt-$t.timer ist neu, wird verlinkt"
    if systemctl link "$d"; then
      NEU="$NEU $t"
    else
      FEHLER="$FEHLER takt-$t.timer(link)"
    fi
  done
  [ -n "$NEU" ] || hinweis "keine neue Unit in diesem Update"

  meldung "Units neu einlesen"
  systemctl daemon-reload

  meldung "Timer starten"
  # Einzeln aufgezaehlt, nicht als Muster: ein Muster trifft nur Units,
  # die systemd gerade geladen hat. Ein neuer Timer wird aktiviert, ein
  # bekannter neu gestartet.
  for t in $TAKTE; do
    case " $OHNE " in
      *" $t "*) continue ;;
    esac
    case " $NEU " in
      *" $t "*)
        systemctl enable --now "takt-$t.timer" || FEHLER="$FEHLER takt-$t.timer(enable)"
        ;;
      *)
        systemctl restart "takt-$t.timer" || FEHLER="$FEHLER takt-$t.timer(restart)"
        ;;
    esac
  done

  # Laeuft auch, wenn oben ein Timer gemeckert hat: der Alarm ist der
  # Dienst, auf den es im Minutentakt ankommt.
  meldung "Alarm neu starten"
  # Setzt die 24-Stunden-Schleife zurueck, das ist in Ordnung: der Stand
  # liegt in /var/lib/kaspa-pulse und wird nicht neu angefangen.
  systemctl restart entity-x-alarm.service || FEHLER="$FEHLER entity-x-alarm.service"
  systemctl restart entity-x-sync.timer || FEHLER="$FEHLER entity-x-sync.timer"

  meldung "Kontrolle: naechste Zeitpunkte"
  systemctl list-timers 'takt-*' 'entity-x-*' --no-pager || true
  echo
  hinweis "list-timers schreibt in der Zeitzone des Servers. Zum Vergleich"
  hinweis "in Ortszeit, so wie die Timer es jetzt rechnen:"
  for e in "*-*-* 07:30:00" "*-*-* 12:30:00" "Tue..Sun *-*-* 15:30:00" "Mon *-*-* 17:00:00" \
           "Mon *-*-* 18:40:00" "*-*-01 09:00:00"; do
    printf '   %-28s -> ' "$e"
    systemd-analyze calendar "$e Europe/Berlin" | awk -F': +' '/Next elapse/ {print $2}'
  done
  # die zahl des tages laeuft seit 19.11.2026 in utc (takt-number-of-day.timer)
  for e in "*-*-* 08:12:00" "*-*-* 09:42:00"; do
    printf '   %-28s -> ' "$e UTC"
    systemd-analyze calendar "$e UTC" | awk -F': +' '/Next elapse/ {print $2}'
  done

  meldung "Kontrolle: zeigt der Alarm jede Minute eine Zeile?"
  hinweis "journalctl -u entity-x-alarm -f  (die erste Zeile kommt binnen"
  hinweis "einer Minute, nicht erst nach zwei Stunden)"

  if [ -n "$FEHLER" ]; then
    echo >&2
    warnung "diese Units liefen nicht an:$FEHLER"
    warnung "alles andere ist durch. Einzeln nachsehen mit"
    warnung "systemctl status <unit> und journalctl -u <unit> -n 30"
    return 1
  fi
  meldung "nachziehen fertig, nichts offen"
}

# ------------------------------------------------------------------ pruefen
pruefen() {
  root_sein
  meldung "Credentials, nur Namen und Groessen"
  ls -l --time-style=long-iso "$CRED" || true
  for n in discord_webhook telegram_bot_token telegram_chat_id gh_dispatch_token; do
    if [ -s "$CRED/$n" ]; then
      L="$(systemd-creds decrypt --name="$n" "$CRED/$n" - 2>/dev/null | wc -c || echo "?")"
      printf '   %-20s lesbar, %s zeichen\n' "$n" "$L"
    else
      printf '   %-20s FEHLT\n' "$n"
    fi
  done
  meldung "Dienste"
  systemctl is-active entity-x-alarm.service entity-x-sync.timer || true
  meldung "Naechste Takte, Ortszeit"
  systemctl list-timers 'takt-*' 'entity-x-*' --no-pager || true
  meldung "Repo"
  sudo -u "$DIENSTNUTZER" git -C "$ZIEL" log --oneline -1 2>/dev/null || echo "   kein Repo"
  meldung "Abdeckung heute und gestern"
  sudo -u "$DIENSTNUTZER" env ABDECKUNG_FILE=/var/lib/kaspa-pulse/entity-x-abdeckung.json \
    python3 "$ZIEL/scripts/entity_x_alert.py" --abdeckung 2>/dev/null || echo "   noch keine"
}

# Upgrade-Wache (Ben, 29.10.2026, deploy/c2/upgrade-wache/README.md).
# Eigener Schritt, damit Alarm und Takte davon unberuehrt bleiben. Erneuert
# die Credstore-Skripte (neuer erlaubter Name discord_webhook_log), prueft das
# Credential, verlinkt die Units und startet die Instanz. Wiederholbar.
wache() {
  root_sein
  KETTE="${1:-zcash-mainnet}"
  W="$ZIEL/deploy/c2/upgrade-wache"
  case "$KETTE" in *[!a-z0-9-]*|'') echo "kette unklar" >&2; exit 1 ;; esac
  [ -f "$ZIEL/scripts/wache/ketten/$KETTE.json" ] || { echo "keine konfiguration fuer $KETTE" >&2; exit 1; }

  meldung "Stand holen"
  sudo -u "$DIENSTNUTZER" git -C "$ZIEL" pull --ff-only
  hinweis "$(sudo -u "$DIENSTNUTZER" git -C "$ZIEL" log --oneline -1)"

  meldung "Schreibhilfen fuer die Credentials erneuern"
  install -o root -g root -m 0755 "$(hier)/credstore/kp-credstore-put" /usr/local/sbin/kp-credstore-put
  install -o root -g root -m 0755 "$(hier)/credstore/kp-credstore-ssh" /usr/local/sbin/kp-credstore-ssh
  hinweis "discord_webhook_log ist jetzt ein erlaubter Name"

  if [ ! -s "$CRED/discord_webhook_log" ]; then
    echo >&2
    echo "HALT: discord_webhook_log fehlt noch." >&2
    echo "Auf GitHub server-secrets mit was=nur-wache starten," >&2
    echo "danach diesen Schritt noch einmal: sudo ./setup.sh wache $KETTE" >&2
    exit 1
  fi
  hinweis "discord_webhook_log vorhanden ($(wc -c < "$CRED/discord_webhook_log") byte verschluesselt)"

  meldung "Units verlinken"
  for u in upgrade-wache@.service upgrade-wache-sync@.service upgrade-wache-sync@.timer; do
    if bekannt "$u"; then hinweis "$u schon bekannt"; else systemctl link "$W/$u"; fi
  done
  systemctl daemon-reload

  meldung "Starten"
  systemctl enable --now "upgrade-wache-sync@$KETTE.timer"
  systemctl enable "upgrade-wache@$KETTE.service"
  systemctl restart "upgrade-wache@$KETTE.service"
  sleep 5
  systemctl is-active "upgrade-wache@$KETTE.service" "upgrade-wache-sync@$KETTE.timer" || true
  hinweis "journalctl -u upgrade-wache@$KETTE -n 20  zeigt Fenster und Zustand"
  hinweis "vor dem Fenster steht dort stuendlich eine Zeile 'ruht'"
}

wache_aus() {
  root_sein
  KETTE="${1:-zcash-mainnet}"
  case "$KETTE" in *[!a-z0-9-]*|'') echo "kette unklar" >&2; exit 1 ;; esac
  meldung "Upgrade-Wache $KETTE anhalten"
  systemctl disable --now "upgrade-wache@$KETTE.service" "upgrade-wache-sync@$KETTE.timer" || true
  hinweis "letztes Log ins Repo:"
  systemctl start "upgrade-wache-sync@$KETTE.service" || true
}

# Zweiter BCH-Tempnet-Zuhoerer (Ben, 09.11.2026, deploy/c2/bch-lauscher/README.md).
# Eigener Schritt wie die Wache, ohne Credential. Wiederholbar.
bch_lauscher() {
  root_sein
  B="$ZIEL/deploy/c2/bch-lauscher"
  meldung "Stand holen"
  sudo -u "$DIENSTNUTZER" git -C "$ZIEL" pull --ff-only
  hinweis "$(sudo -u "$DIENSTNUTZER" git -C "$ZIEL" log --oneline -1)"
  meldung "Units verlinken"
  for u in bch-lauscher.service bch-lauscher-sync.service bch-lauscher-sync.timer; do
    if bekannt "$u"; then hinweis "$u schon bekannt"; else systemctl link "$B/$u"; fi
  done
  systemctl daemon-reload
  meldung "Starten"
  systemctl enable --now bch-lauscher-sync.timer
  systemctl restart bch-lauscher.service
  sleep 5
  systemctl is-active bch-lauscher.service bch-lauscher-sync.timer || true
  hinweis "journalctl -u bch-lauscher -n 20  zeigt den laufenden Lauf"
}

bch_lauscher_aus() {
  root_sein
  meldung "BCH-Tempnet-Zuhoerer anhalten"
  systemctl disable --now bch-lauscher.service bch-lauscher-sync.timer || true
  hinweis "fertige Laeufe ins Repo:"
  systemctl start bch-lauscher-sync.service || true
}

# BCHN geprunt (Ben, 09.11.2026, deploy/c2/bchn/README.md). Paket aus dem
# signierten PPA von Bitcoin Cash Node; der Fingerabdruck des Schluessels
# steht hier und wird vor dem Eintragen geprueft. Start erst nach dem Ende
# des BCH Tempnet (15.11.2026 12:00 UTC), das prueft auch die Unit selbst.
BCHN_FPR=535B997250F23C9CD17B00ECF21A055668D26A91
BCHN_START=1794744000
bchn() {
  root_sein
  B="$ZIEL/deploy/c2/bchn"
  meldung "Stand holen"
  sudo -u "$DIENSTNUTZER" git -C "$ZIEL" pull --ff-only
  hinweis "$(sudo -u "$DIENSTNUTZER" git -C "$ZIEL" log --oneline -1)"

  meldung "Platz pruefen"
  FREI=$(df --output=avail -BG /var/lib | tail -1 | tr -dc 0-9)
  hinweis "frei unter /var/lib: ${FREI} GB"
  [ "$FREI" -ge 20 ] || { echo "weniger als 20 GB frei, abgebrochen" >&2; exit 1; }

  meldung "Paketquelle mit geprueftem Schluessel"
  install -d -m 0755 /etc/apt/keyrings
  K=/etc/apt/keyrings/bitcoin-cash-node.gpg
  if [ ! -s "$K" ]; then
    T=$(mktemp)
    curl -fsS "https://keyserver.ubuntu.com/pks/lookup?op=get&options=mr&search=0x$BCHN_FPR" | gpg --dearmor > "$T"
    GEFUNDEN=$(gpg --show-keys --with-colons "$T" | awk -F: '$1=="fpr"{print $10; exit}')
    if [ "$GEFUNDEN" != "$BCHN_FPR" ]; then
      rm -f "$T"; echo "fingerabdruck stimmt nicht, abgebrochen" >&2; exit 1
    fi
    install -m 0644 "$T" "$K"; rm -f "$T"
  fi
  hinweis "schluessel $BCHN_FPR geprueft"
  . /etc/os-release
  printf 'Types: deb\nURIs: https://ppa.launchpadcontent.net/bitcoin-cash-node/ppa/ubuntu\nSuites: %s\nComponents: main\nSigned-By: %s\n' \
    "$VERSION_CODENAME" "$K" > /etc/apt/sources.list.d/bitcoin-cash-node.sources
  apt-get update -qq
  apt-get install -y -qq bitcoind
  if ! /usr/bin/bitcoind -version | head -1 | grep -q "Bitcoin Cash Node"; then
    echo "installiertes bitcoind ist nicht Bitcoin Cash Node, abgebrochen" >&2; exit 1
  fi
  hinweis "$(/usr/bin/bitcoind -version | head -1)"

  meldung "Nutzer und Unit"
  id bchn >/dev/null 2>&1 || useradd --system --home /var/lib/bchn --shell /usr/sbin/nologin bchn
  if bekannt bchn.service; then hinweis "bchn.service schon bekannt"; else systemctl link "$B/bchn.service"; fi
  systemctl daemon-reload
  systemctl enable bchn.service
  if [ "$(date +%s)" -ge "$BCHN_START" ]; then
    systemctl restart bchn.service
    sleep 5
    systemctl is-active bchn.service || true
    hinweis "sudo ./setup.sh bchn-stand  zeigt Hoehe und Fortschritt"
  else
    hinweis "eingerichtet, nicht gestartet: Start erst ab 15.11.2026 12:00 UTC (sudo systemctl start bchn)"
  fi
}

bchn_stand() {
  root_sein
  sudo -u bchn /usr/bin/bitcoin-cli -conf="$ZIEL/deploy/c2/bchn/bitcoin.conf" -datadir=/var/lib/bchn getblockchaininfo \
    | python3 -c 'import json,sys;d=json.load(sys.stdin);print("hoehe", d["blocks"], "koepfe", d["headers"], "fortschritt", round(100*d["verificationprogress"],2), "%", "geprunt", d.get("pruned"))'
  du -sh /var/lib/bchn 2>/dev/null | awk '{print "platz", $1}'
}

bchn_aus() {
  root_sein
  meldung "BCHN anhalten"
  systemctl disable --now bchn.service || true
}

BEFEHL="${1:-}"
# shift ist ein special builtin: ohne Argumente beendet es die Shell
# sofort, auch mit "|| true". Darum die Abfrage.
if [ $# -gt 0 ]; then shift; fi
case "$BEFEHL" in
  grundlage) grundlage ;;
  klonen)    klonen ;;
  runner)    runner "${1:-}" ;;
  hostkey)   hostkey ;;
  haerten)   haerten ;;
  units)     units ;;
  nachziehen) nachziehen ;;
  pruefen)   pruefen ;;
  wache)     wache "${1:-}" ;;
  wache-aus) wache_aus "${1:-}" ;;
  bch-lauscher)     bch_lauscher ;;
  bch-lauscher-aus) bch_lauscher_aus ;;
  bchn)       bchn ;;
  bchn-stand) bchn_stand ;;
  bchn-aus)   bchn_aus ;;
  *) sed -n '2,29p' "$0"; exit 1 ;;
esac
