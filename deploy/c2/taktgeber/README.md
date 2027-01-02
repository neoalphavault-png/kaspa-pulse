# Taktgeber auf c2

> **Die vollständige Schrittliste zum Einrichten steht in [../EINRICHTUNG.md](../EINRICHTUNG.md)** — in der Reihenfolge, in der sie
> abgearbeitet wird, mit `setup.sh`, Deploy Key, `server-secrets.yml` und dem
> Token von Hand. Die Abschnitte hier erklären das Warum.

**Der Server gibt den Takt, der Code bleibt auf GitHub.** c2 löst die
Workflows per `workflow_dispatch` zur festen Uhrzeit aus; gerechnet,
gebaut und gepostet wird weiter in den Actions-Läufen.

## Warum

GitHubs geplante Läufe kommen in diesem Konto **durchgehend sechs bis
sieben Stunden zu spät**. Gemessen am 09.10.2026 über vier Workflows:

| Workflow | cron (UTC) | tatsächlich | Verzug |
| --- | --- | --- | --- |
| tagesgrafik | 05:30 / 06:30 | 12:06 / 13:27 | +6:36 / +6:57 |
| kas-candles | 03:10 | 10:24 | +7:14 |
| number-of-day | 08:12 / 09:42 | 15:33 / 16:57 | +7:21 / +7:15 |
| richlist-log | So 03:15 | So 09:17 | +6:02 |

Alles mit einem Zeitfenster läuft damit ins Leere: die Tagesgrafik
liefert nur zwischen 07:00 und 12:00 Berlin, der Instagram-Job nur
zwischen 12:25 und 14:30 (bis 5.11.2026 09:25 bis 11:30), der Reel nur
±20 Minuten um seinen Termin.
Die Grafiken der letzten Woche kamen deshalb alle aus Handläufen, und im
Log steht es am 01.10. wörtlich: *„kein cron im fenster"*.

## Der Zeitplan

| Takt | wann (Berlin) | löst aus |
| --- | --- | --- |
| `takt-tagesgrafik` | täglich 07:30 | `tagesgrafik.yml` in kaspa-pulse |
| `takt-instagram-bild` | täglich 12:30 (bis 5.11.2026 09:30) | `tagesgrafik.yml`, Eingabe `instagram=trocken` |
| `takt-reel` | Di–So 15:30, Mo 17:00 (bis 5.11.2026 Di–So 12:00) | `instagram-reel.yml` in pulse-studio |
| `takt-weeklynumbers` | Mo 18:40 | `weeklynumbers.yml` in kaspa-pulse |
| `takt-cheat-sheet` | am 1. im Monat 09:00 | `cheat-sheet.yml` in kaspa-pulse |
| `takt-number-of-day` | täglich 08:12 und 09:42 UTC (Berlin im Winter 09:12 und 10:42, im Sommer 10:12 und 11:42) | `number-of-day.yml` in kaspa-pulse |
| `takt-tn14-zaehlung` | täglich 00:20 und 02:20 UTC (Berlin im Winter 01:20 und 03:20) | `tn14-zaehlung.yml` in kaspa-pulse, ohne Eingabe, zählt den Vortag. Muss vor etwa 06:00 UTC zählen, danach fehlt dem frischen Knoten der Anfang des Tages |
| `takt-story-vorlage` | Mo–Sa 07:45 | `story-vorlage.yml` in kaspa-pulse, `senden=true`, nur nach #moderator-only |
| `takt-ig-story-auto` | Di und Do 17:30 | `ig-story-auto.yml` in kaspa-pulse, `modus=takt`, scharf nur mit `IG_STORY_AUTO_LIVE=true` |
| `takt-karussell-woche-entwurf` | Mo 18:50 (bis 23.11.2026 Sa 11:00) | `karussell.yml`, `art=woche schritt=entwurf start=takt` |
| `takt-karussell-woche` | Mo 19:00 (bis 23.11.2026 Sa 13:00) | `karussell.yml`, `art=woche schritt=posten start=takt` |
| `takt-karussell-story-entwurf` | Mi 16:00 | `karussell.yml`, `art=story schritt=entwurf start=takt` |
| `takt-karussell-story` | Mi 18:00 | `karussell.yml`, `art=story schritt=posten start=takt` |
| `takt-karussell-meme-entwurf` | Sa 13:00 | `karussell.yml`, `art=meme schritt=entwurf start=takt` |
| `takt-karussell-meme` | Sa 15:00 | `karussell.yml`, `art=meme schritt=posten start=takt` |
| `takt-karussell-schalter-entwurf` | einmalig Fr 6.11.2026 09:00 | `karussell.yml`, `art=schalter schritt=entwurf fuer=2026-11-06 start=takt` |
| `takt-karussell-schalter` | einmalig Fr 6.11.2026 11:00 | `karussell.yml`, `art=schalter schritt=posten fuer=2026-11-06 start=takt` |

Die Uhrzeiten stehen in Ortszeit, als Anhang an der Kalenderzeile:

```
OnCalendar=*-*-* 07:30:00 Europe/Berlin
```

systemd rechnet die Zeitumstellung selbst. Kein zweiter Termin je
Jahreszeit mehr.

> **Nicht `Timezone=`.** Die erste Fassung hatte eine eigene Zeile
> `Timezone=Europe/Berlin` im Abschnitt `[Timer]`. **Diesen Schlüssel gibt
> es nicht.** systemd überliest ihn mit „Unknown key name 'Timezone' in
> section 'Timer', ignoring" und rechnet weiter in UTC — alle fünf Takte
> liefen am 09.10.2026 auf c2 zwei Stunden zu spät. Die Zeitzone gehört an
> die Kalenderzeile (`systemd-analyze calendar` zeigt, was gilt).

## Eingaben: ein Takt ohne Eingaben ist nicht derselbe Lauf

**Ein `workflow_dispatch` ohne Eingaben nimmt die Vorbelegungen aus der
Workflow-Datei — und die sind absichtlich zurückhaltend.** Am 10.10.2026
hat Lauf 37 die Tagesgrafik gebaut und das Artefakt hochgeladen, aber
nichts nach #moderator-only geschickt und nichts ins Log geschrieben:
`senden` steht in `tagesgrafik.yml` auf `false`, damit ein versehentlicher
Handstart nicht sendet.

Was jeder Takt deshalb ausdrücklich mitschickt:

| Takt | Eingaben |
| --- | --- |
| `tagesgrafik` | `senden=true`, `form=` (leer = Rotation), `instagram=aus` |
| `instagram-bild` | `instagram=` aus `IG_LIVE` in `takt.conf` |
| `reel` | `live=` aus `REEL_LIVE` in `takt.conf` |
| `weeklynumbers` | `dry_run=` aus `WN_DRY_RUN` in `takt.conf` |
| `number-of-day` | keine, der Workflow hat keine, die zählt |
| `shorts-nachtrag` | keine. Der Workflow nimmt die laufende Woche und den Schlüssel `mi` selbst |

Wer einen Takt dazunimmt, liest zuerst den `workflow_dispatch`-Abschnitt
des Zielworkflows und schickt jede Eingabe mit, die der Lauf braucht.
`ausloesen.sh` ist die eine Stelle dafür.

**`Persistent=true`** holt einen verpassten Takt nach — außer bei zwei:
beim Reel, weil ein Reel zwei Stunden nach seinem Termin zu spät ist und
das Fälligkeitsfenster im Skript es ohnehin abweisen würde, und beim Mittwochs-Nachtrag, weil ein Bild nach 12:00 niemand mehr
abholt. Der Nachtrag hat dafür zwei Termine, 10:30 und 11:00.

**Die cron-Einträge auf GitHub bleiben stehen**, mit einer Ausnahme. Sie
sind der Rückfall, und ihre Verspätung ist harmlos: jeder Lauf prüft sein
eigenes Zeitfenster und endet grün ohne Lieferung, wenn er zu spät kommt.

Die Ausnahme ist `instagram-reel.yml`: seit der Reel scharf läuft, kann
sein eigener `schedule` nichts mehr leisten. Ein `schedule`-Lauf hat keine
Eingaben, `live` ist dort also leer, und der Lauf geht immer trocken —
er baut im Fenster um 12:00 einen zweiten Container und eine zweite
Ops-Meldung, ohne je zu veröffentlichen. Die vier `cron`-Zeilen kommen
deshalb in einem eigenen PR in `pulse-studio` heraus. Der Reel hängt
danach allein am Takt von c2.

## Wochen-Karussell am Montag (Ben, 23.11.2026)

Das Karussell „the week in numbers“ zeigte am Sa 21.11. noch die Vorwoche,
weil die neue Ausgabe erst am Montag 18:40 kommt (`takt-weeklynumbers`). Ab
dem 30.11.2026:

| Takt | vorher | jetzt |
| --- | --- | --- |
| `takt-karussell-woche-entwurf` | Sa 11:00 | Mo 18:50 |
| `takt-karussell-woche` | Sa 13:00 | Mo 19:00 (`karussell.POSTZEIT`) |

Auf c2 nach dem Merge: `cd /opt/kaspa-pulse && git pull && cd deploy/c2 && sudo ./setup.sh units`.

## Instagram-Zeiten nach den Insights (Ben, 5.11.2026)

Die Follower sind Mo bis Sa 12 bis 18 Uhr und So 15 bis 18 Uhr aktiv. Die
Feed-Bilder liefen um 09:30, bevor jemand da war. Seit dem 5.11.2026 gilt:

| Takt | vorher | jetzt |
| --- | --- | --- |
| `takt-instagram-bild` | täglich 09:30 | täglich 12:30, Fenster in `instagram.py` 12:25 bis 14:30 |
| `takt-reel` | Di–So 12:00, Mo 17:00 | Di–So 15:30, Mo 17:00 |
| `takt-karussell-woche-entwurf` | Sa 09:00 | Sa 11:00 |
| `takt-karussell-woche` | Sa 11:00 | Sa 13:00 (`karussell.POSTZEIT`), nicht gleichzeitig mit der Tagesgrafik 12:30 |

Der Discord-Post der Tagesgrafik bleibt 07:30. Der YouTube-Short bleibt
Di–So 12:00: **der Reel ist ab jetzt von der Short-Zeit entkoppelt.** Sein
Fälligkeitsfenster steht in `pulse-studio`. Die passende Änderung macht dort
die Sitzung „shorts builder“. Der neue Reel-Timer darf auf c2 erst nach
deren Merge aktiv werden. Reihenfolge und Befehle stehen in
`berichte/2026-11-05-instagram-zeiten.md`. Das Schalter-Karussell Fr 6.11.
bleibt bei 09:00 und 11:00.

## Drei Schalter, die scharf stellen

Jeder wird einzeln umgelegt:

| Schalter | wo | Wirkung |
| --- | --- | --- |
| `REEL_LIVE` | `takt.conf` auf c2 | **steht seit 13.10.2026 auf `true`.** `false` schickt den Reel-Lauf wieder trocken los. Zusätzlich muss die Repository-Variable `REELS_LIVE` gesetzt sein — zwei Schalter, wie abgesprochen. Erkannt werden dort `ja`, `yes`, `true` und `1` (`instagram_reel.py`, `lauf()`) |
| `IG_LIVE` | `takt.conf` auf c2 | **steht seit 14.10.2026 auf `scharf`.** Schickt `instagram=scharf` an `tagesgrafik.yml`, der Lauf gilt dann als Takt und nicht als Handstart: Zeitfenster 12:25 bis 14:30 Berlin und Tagessperre gelten weiter. Zusätzlich muss die Repository-Variable `IG_MODUS` auf `scharf` stehen |
| `WN_DRY_RUN` | `takt.conf` auf c2 | `true` lässt Weekly Numbers nur rechnen. Auf GitHub ist `dry_run` ebenfalls auf `true` vorbelegt, ein Takt ohne dieses Feld postet also nie |

## Einrichtung

### 1. Repo und Nutzer

Wie beim Entity-X-Alarm: Repo nach `/opt/kaspa-pulse`, Besitzer `kpbot`.
Steht der Alarm schon, ist dieser Schritt erledigt.

### 2. Secrets — die Schrittliste

**In diesem Ordner steht kein Wert.** Übertragen wird wie beim
Entity-X-Alarm, mit `systemd-creds` an den Rechner gebunden verschlüsselt
und über `LoadCredentialEncrypted` gelesen.

| Name | Art | Umfang | liegt danach |
| --- | --- | --- | --- |
| `gh_dispatch_token` | fine-grained PAT | **nur** `neoalphavault-png/kaspa-pulse` und `neoalphavault-png/pulse-studio`, **nur** Permission *Actions: Read and write* | `/etc/credstore.encrypted/gh_dispatch_token` |

Mehr braucht der Taktgeber nicht. Er liest keine Inhalte, schreibt nichts
ins Repo und postet nirgends — er drückt einen Knopf.

Schritt für Schritt:

1. Auf GitHub unter *Settings → Developer settings → Fine-grained tokens*
   ein Token anlegen. **Resource owner** `neoalphavault-png`, **Repository
   access** nur die beiden genannten Repos, **Repository permissions**
   ausschließlich *Actions: Read and write*. Ablaufdatum notieren.
2. Den Wert **einmal** auf c2 eingeben, nie in eine Datei, nie in einen
   Chat, nie in eine Umgebungsvariable einer Shell-History:
   ```
   sudo systemd-ask-password "gh_dispatch_token:" \
     | sudo systemd-creds encrypt --name=gh_dispatch_token - \
       /etc/credstore.encrypted/gh_dispatch_token
   sudo chmod 600 /etc/credstore.encrypted/gh_dispatch_token
   ```
3. Gegenprobe, ohne den Wert zu zeigen:
   ```
   sudo systemd-creds decrypt --name=gh_dispatch_token \
     /etc/credstore.encrypted/gh_dispatch_token - | wc -c
   ```
   Die Zeichenzahl muss zur Länge des Tokens passen. Mehr wird nicht
   ausgegeben.
4. **Ablaufdatum in den Kalender.** Läuft das Token ab, steht jeder Takt
   still, und zwar leise: `takt.sh` meldet `http 401` ins Journal.

### 3. Units verlinken und starten

```
cd /opt/kaspa-pulse/deploy/c2/taktgeber
sudo systemctl link "$PWD/takt@.service"
for t in tagesgrafik instagram-bild reel weeklynumbers number-of-day; do
  sudo systemctl link "$PWD/takt-$t.timer"
done
sudo systemctl enable --now takt-tagesgrafik.timer takt-instagram-bild.timer \
  takt-reel.timer takt-weeklynumbers.timer takt-number-of-day.timer
```

### 4. Erste Probe, von Hand

```
sudo systemctl start takt@tagesgrafik.service
journalctl -u takt@tagesgrafik.service -n 20 --no-pager
```
Erwartet: `takt: neoalphavault-png/kaspa-pulse tagesgrafik.yml ausgeloest (main)`.
Auf GitHub muss binnen Sekunden ein Lauf vom Typ `workflow_dispatch`
erscheinen — nicht in sieben Stunden.

```
systemctl list-timers 'takt-*' --no-pager
```
zeigt die nächsten Zeitpunkte. `systemctl list-timers` schreibt sie in der
Zeitzone des Servers (hier UTC) — das ist richtig, solange die Differenz
stimmt: 07:30 Berlin steht dort im Sommer als 05:30 UTC, im Winter als
06:30 UTC. Wer die Ortszeit sehen will:

```
systemd-analyze calendar '*-*-* 07:30:00 Europe/Berlin'
```

## Wenn etwas nicht geht

| Bild | Ursache |
| --- | --- |
| `http 401` | Token abgelaufen oder falscher Umfang |
| `http 403` | Token hat *Actions: Read and write* nicht, oder das Repo ist nicht in seiner Liste |
| `http 404` | Workflow-Datei heißt anders, oder sie liegt nicht auf `main`. GitHub kennt `workflow_dispatch` nur vom Default-Branch |
| `http 422` | Eine Eingabe, die der Workflow nicht hat |
| `Unit takt-X.timer not found` beim Nachziehen | Der Takt ist neu und war systemd nie bekannt gemacht. `setup.sh nachziehen` verlinkt neue Timer seit dem 12.10.2026 selbst, vorher brach es an dieser Stelle ab |

## Karussell und Meme einspielen (Ben, 25.10.2026)

Seit dem 25.10.2026 postet `karussell.yml` selbst. Je Termin gibt es zwei
Takte: den Entwurf 2 Stunden vorher nach #moderator-only und den
Posten-Lauf zum Termin. Scharf wird der Posten-Lauf nur mit der
Repository-Variable `KARUSSELL_LIVE=true`. Das Veto ist die Variable
`KARUSSELL_STOPP` (`JJJJ-MM-TT` oder `immer`).

Auf c2, nach dem Merge:

```
cd /opt/kaspa-pulse/deploy/c2
# der einmalige meme-timer vom 25.10. ist aus dem repo verschwunden
sudo systemctl disable --now takt-karussell-meme-2026-10-25.timer 2>/dev/null || true
sudo ./setup.sh nachziehen
# die sechs karussell-takte sicher aktivieren, auch wenn woche und story
# schon von hand verlinkt waren (nachziehen startet bekannte timer nur neu)
for t in karussell-woche-entwurf karussell-woche karussell-story-entwurf \
         karussell-story karussell-meme-entwurf karussell-meme; do
  sudo systemctl enable --now "takt-$t.timer"
done
systemctl list-timers 'takt-karussell*' --no-pager
```

Erwartet: sechs Zeilen. Die nächsten Termine stehen in UTC, im Winter eine
Stunde vor Berlin (Sa 13:00 Berlin = 12:00 UTC).

Probe von Hand, ohne Takt (immer trocken, nichts wird veröffentlicht):
Actions, `karussell`, Run workflow, `schritt=probe`.

## Einen Takt hinzufügen

Drei Stellen, in dieser Reihenfolge:

1. `takt-<name>.timer` hier ablegen, mit `OnCalendar=... Europe/Berlin`.
2. Den Namen in `ausloesen.sh` eintragen, mit den Eingaben, die auch ein
   Handstart setzen würde. Ein Takt ohne Eingaben ist nicht derselbe Lauf,
   siehe oben.
3. Den Namen in `TAKTE` in `deploy/c2/setup.sh` eintragen. Das ist die eine
   Liste, aus der `units` und `nachziehen` arbeiten.

Nach dem Merge auf c2 einmal `sudo ./setup.sh nachziehen`. Der Lauf
verlinkt und aktiviert den neuen Timer selbst und zeigt ihn danach in
`list-timers`.

## Zurück auf GitHub

Die cron-Einträge stehen die ganze Zeit. Es reicht,
`sudo systemctl disable --now 'takt-*.timer'` zu setzen — dann läuft
wieder alles über GitHub, nur eben sechs bis sieben Stunden zu spät. Für
alles mit Zeitfenster heißt das: wieder von Hand.
