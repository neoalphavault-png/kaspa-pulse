# Instagram-Test 14. bis 27.12.: Takt ruhen lassen, /whales, Kurzlinks, Vorschläge

Auftrag von Ben vom 10.12.2026. Geändert ist nur Punkt 3 (`scripts/kurzlinks.py` und zwei Weiterleitungen). Selbst-Merge nach der Regel vom 26.10., keine Workflow- oder `deploy/`-Datei. Alles andere steht hier als Weg oder Vorschlag, gebaut wird es nach Rückfrage.

**Bedarf** (für alle vier Punkte):

- **Für wen:** Kaspa Pulse, für den Instagram-Test vom 14. bis 27.12. Den Kanal führt in dieser Zeit ein anderer Ablauf (Ben, 9.12.).
- **Beleg:** Instagram bringt +9 Follower und 2 Newsletter-Anmeldungen je Woche. Zwei Bilder mit über 2,000 Zuschauern brachten 0 gespeicherte Beiträge und 0 Follower.
- **Zahlungsbereitschaft:** keine, der Zweck ist strategisch.
- **Ergebnis:** Follower und Anmeldungen je Woche, gelesen am So 27.12.

## 1. Eigener Instagram-Takt ruht vom Mo 14.12. 00:00 bis So 27.12.

**Was heute auf Instagram postet**, alle Zeiten Berlin:

| Lauf | Termin | Notbremse (Repository-Variable) |
| --- | --- | --- |
| Tagesbild (`tagesgrafik.yml`, Job `instagram`) | täglich 12:30, Fenster 12:25 bis 14:30 | `IG_STOPP` |
| Wochen-Karussell (`karussell.yml`, art=woche) | Mo 19:00, Entwurf 18:50 | `KARUSSELL_STOPP` |
| Mittwochs-Story (`karussell.yml`, art=story) | Mi 18:00, Entwurf 16:00 | `KARUSSELL_STOPP` |
| Meme-Platz am Samstag, am 12.12. „Top 5 wallets“ | Sa 15:00, Entwurf 13:00 | `KARUSSELL_STOPP` |
| einfache Story (`ig-story-auto.yml`) | Di und Do 17:30 | `IG_STORY_AUTO_STOPP` |

Jede Variable kennt zwei Werte: ein Datum (`JJJJ-MM-TT`, stoppt nur diesen Tag) oder `immer`.

**Kleinster Weg:** drei Variablen auf `immer`, ohne Datei und ohne PR. Einzutragen in GitHub unter Settings, Secrets and variables, Actions, Reiter Variables.

1. **Wann:** am So 13.12. abends. Das Tagesbild vom 13.12. ist dann durch (das Fenster schließt um 14:30), Top 5 wallets lief am Sa 12.12. um 15:00. Der nächste Termin wäre Mo 14.12. um 12:30 (Tagesbild), das ist also früh genug.
2. **Setzen:**
   - `IG_STOPP` = `immer`
   - `KARUSSELL_STOPP` = `immer` (das stoppt Woche, Story und Meme, auch die Entwürfe)
   - `IG_STORY_AUTO_STOPP` = `immer`
3. **Bleibt unverändert:** Threads (`THREADS_LIVE`), Discord, X, Telegram, Newsletter und Zahl des Tages.

**Wieder anschalten am Mo 28.12.:** Alle drei Variablen leeren oder löschen, und zwar **vor 12:25**, damit das Tagesbild um 12:30 wieder geht. Danach läuft alles zu den gewohnten Terminen: Karussell Mo 28.12. um 19:00, Story Di und Do 17:30, Mittwochs-Story Mi 30.12. um 18:00. Nachgeholt wird nichts, weil jeder Lauf nur in seinem Fenster postet. Auf c2 ist nichts zu tun, die Timer laufen weiter und landen an der Variable.

**Nicht in deiner Liste, bitte entscheiden:**

- **Reel:** Der Reel (`takt-reel`, Di bis So 15:30 und Mo 17:00, Workflow in pulse-studio) postet ebenfalls auf Instagram. Er hängt an `REEL_LIVE` in `takt.conf` auf c2 und an der Variable `REELS_LIVE` in pulse-studio. Soll er mit ruhen, ist das kleinste: `REELS_LIVE` in pulse-studio leeren und am 28.12. wieder setzen.
- **instagram-pflege.yml:** liest nur Insights und Kommentare und schickt Antwort-Entwürfe nach #moderator-only. Es postet nichts. Für die Messung am 27.12. lasse ich das laufen.

**Mit kleiner Code-Änderung (nicht gebaut):** Die drei Stopp-Variablen könnten einen Zeitraum `2026-12-14..2026-12-27` verstehen. Dann setzt du sie einmal, und am 28.12. geht der Takt von selbst wieder an. Das sind drei Stellen in `scripts/` mit Selbsttest, etwa eine Stunde Arbeit. Ohne dein Ja baue ich das nicht.

## 2. /whales und Cheat Sheet auf die Dezember-Ausgabe

**Stand:**

- Der Lauf am 1.12. ([46603032672](https://github.com/neoalphavault-png/kaspa-pulse/actions/runs/46603032672)) hat Ausgabe 3 gebaut, aber nicht veröffentlicht. Er meldete: „die datei der webseite ist unveraendert. zum ersetzen die variable CHEAT_SHEET_LIVE auf scharf stellen“. Deshalb zeigen /whales und das PDF noch Ausgabe 2 vom 1.11. mit „around 5 dec“.
- Die Probe vom 1.12. ist nicht mehr verwendbar. Zahl 5 steht dort auf „around 5 dec“, und am 13.12. wären die Stichtage 12 bis 14 Tage alt, über der Frist von 10 Tagen.

**Ein frischer Lauf am Sa 12.12. oder So 13.12. vor 12:00** löst beides. Es ist keine Datei zu ändern.

1. Variable `CHEAT_SHEET_LIVE` = `scharf` setzen.
2. Actions, `cheat sheet`, Run workflow:
   - `veroeffentlichen` = an
   - `edition` leer (ergibt 3, weil der Dezember noch keine Ausgabe im Log hat)
   - `aus_probe` aus
   - `whales_probe` aus
3. Der Lauf misst frisch und baut PDF und /whales. Er committet `kaspa-pulse-cheat-sheet.pdf`, `whales/index.html`, `data/whales-stand.json` und `data/cheat-sheet-log.json`. Zahl 5 kommt aus `stufe_schaetzung` und lautet dann „around 4 jan, estimate“. Im PDF steht dazu „… because the step is set by DAA score“.
4. Wer erst sehen will: denselben Lauf zuerst mit `whales_probe` = an starten. Die Vorschau bei 390 px geht dann nach #ops-log, und nichts wird geschrieben.

Von hier aus kann ich die Probe nicht selbst rechnen, weil `api.kaspa.org` in dieser Arbeitsumgebung gesperrt ist.

**Rückfrage, bevor gebaut wird:** Du schreibst, die Zahlen 3, 5, 6 und 8 bleiben hinter der Anmeldung. Heute sind auf /whales und im Teaser aber die Zahlen **1 und 5 offen** und die anderen sechs gesperrt (`whales_seite.OFFEN = (1, 5)`, `cheat_sheet.TEASER_OFFEN = (1, 5)`). Gleichzeitig nennst du für die Seite „around 4 Jan, an estimate“, das ist Zahl 5. Welche Zahlen sollen offen sein?

- **a)** Unverändert 1 und 5 offen. Dann ist der Lauf oben alles.
- **b)** 1, 2, 4 und 7 offen, 3, 5, 6 und 8 gesperrt. Dann zeigt die Seite „around 4 jan“ nicht. Das sind zwei Konstanten, Wache und Selbsttest in `scripts/` und etwa 30 Minuten vor dem Lauf.

## 3. Zwei gemessene Kurzlinks für Instagram

| Kurzlink | wofür | Ziel |
| --- | --- | --- |
| `kaspapulse.com/sub` | Profil (Biografie) | `/?utm_source=instagram&utm_medium=bio&utm_campaign=ig-test-dez#subscribe` |
| `kaspapulse.com/sub-story` | Link-Sticker in Stories | `/?utm_source=instagram&utm_medium=story&utm_campaign=ig-test-dez#subscribe` |

- Beide führen direkt zum Anmeldebereich der Startseite.
- Sie haben eine eigene Kampagne `ig-test-dez` und sind damit getrennt von `/ig` (Kampagne cheatsheet), `/story` (story, ohne Anmelde-Anker) und `/nl` (karussell).
- Gebaut von `scripts/kurzlinks.py`, wie alle Kurzlinks: Weiterleitung ohne JavaScript, noindex, nicht in der Sitemap.

**Ablesen je Woche:** in Brevo, Kontakte, Filter nach den Kontaktattributen.

- Profil: `UTM_CAMPAIGN` = `ig-test-dez` und `UTM_MEDIUM` = `bio`
- Story: `UTM_CAMPAIGN` = `ig-test-dez` und `UTM_MEDIUM` = `story`
- Dazu jeweils das Datum der Anmeldung in der Woche Mo bis So.

**Zwei Einschränkungen:**

- Die Zuordnung klappt nur, wenn die Attribute `UTM_SOURCE`, `UTM_MEDIUM` und `UTM_CAMPAIGN` in Brevo angelegt und im Formular als versteckte Felder eingetragen sind (`scripts/utm_fields.py`, „EINE HAND MUSS BEN ANLEGEN“). Brevo konnte ich von hier nicht öffnen, der Zugang ist nicht angemeldet. Bitte einmal prüfen: Steht bei einer Anmeldung aus `/nl` in Brevo `UTM_CAMPAIGN = karussell`? Wenn ja, misst auch der Test.
- Klicks ohne Anmeldung zählt keine Stelle je Link. Cloudflare Web Analytics wertet keine UTM-Parameter aus, und die Weiterleitung selbst trägt keinen Zähler. Gemessen wird also nur die Anmeldung, und das ist ja die Zielgröße.

## 4. Vorschlag: Dashboard-Tiefe für Abonnenten (Entity X), nicht gebaut

**Was es ist:** eine weiche Sperre, kein Schutz. Die Tiefe liegt auf einer eigenen Seite unter einer nicht verlinkten Adresse, zum Beispiel `kaspapulse.com/entity-x/tiefe-<zufall>/`. Sie hat noindex, steht nicht in der Sitemap und wird nirgends öffentlich verlinkt. Wer den Link aus der Willkommensmail hat, kommt hinein, und wer ihn weitergibt, gibt den Zugang weiter. `entity-x.html` bleibt genau, wie es ist, und nichts Öffentliches wird gesperrt.

**Neue Tiefe**, nur aus Daten, die im Repo liegen:

1. **Längerer Verlauf:** der Saldo von Entity X ab Beginn der Aufzeichnung. Er kommt aus dem Tracker-Stand, der Abdeckung und `data/entity-x-costbasis.json`.
2. **Vollständige Listen:**
   - alle 30 erkannten Abflüsse (`data/entity-x-outflows.json`)
   - alle 136 Absender (`data/entity-x-inflows.json`)
   - Grenze: Bei den Zuflüssen speichern wir heute nur die ersten und letzten 50, nicht alle. Eine vollständige Zuflussliste braucht einen neuen Sammellauf (+0,5 bis 1 Tag, braucht `api.kaspa.org`).
3. **Downloads:** je eine CSV-Datei für Verlauf, Abflüsse und Absender, mit Stichtag und Quelle in der ersten Zeile.

**Aufwand:**

| Schritt | Aufwand | wer |
| --- | --- | --- |
| Generator `scripts/entity_x_tiefe.py` mit Seite, CSV, Wachen und Selbsttest. Läuft im bestehenden Kostenlauf `entityxcostbasis.yml` mit, der `entity_x_page.py` aufruft. Kann ohne Workflow-Änderung ins Skript gehängt werden. | etwa 1 Tag | Claude |
| Link in die Willkommensmail | 10 Minuten | Ben in Brevo |
| Messung: Anmeldungen je Woche gegen zuletzt 2, dazu Aufrufe der Tiefe-Seite in Cloudflare (Pfad) | keiner extra | lesen am So 27.12. |

**Ausgangswerte November** (Search Console): `entity-x.html` 27 Klicks, `kaspa-wallets.html` 24 Klicks.

## Vorschlag: Sammeldatei mit geprüften Zahlen, zweimal je Woche, nicht gebaut

**Ja, das geht.** Ein Lauf liest unsere Datendateien:

- `tagesgrafik-log.json`
- `weekly-history.json`
- `address-thresholds-log.json`
- Covenants-Log
- Entity-X-Dateien
- `kas-candles.json`
- Emissionsplan

Daraus schreibt er `data/sammel.json`. Je Zahl stehen dort `value`, `unit`, `as_of`, `label` (counted, source oder computed), `source` und `chart_data`.

**Regeln wie beim Cheat Sheet:**

- Jede Zahl trägt ihren Stichtag.
- Ist einer älter als die Frist, fehlt die Zahl, statt alt dazustehen.
- `label` folgt den bestehenden Wachen: counted nur bei eigener Zählung, source bei fremden Reihen, computed nur aus festen Protokollregeln.
- Die Reward-Stufe steht nur als Schätzung.

**Aufwand:**

- Skript mit Selbsttest: etwa 1 Tag.
- Termine So 15:00 und Mi 18:00: zwei Timer auf c2 und ein Workflow. Das liegt in `deploy/` und `.github/` und geht damit über dich.
- Für die zwei Wochen von Hand kann ich vorher ein leeres Muster mit Feldbeschreibung und eine Prüfung liefern, die eine von Hand geschriebene Datei gegen die Regeln testet (etwa 2 Stunden).

## Prüfungen

| Prüfung | Ergebnis |
| --- | --- |
| `kurzlinks.py --selbsttest` | 0 Fehler, neu: die zwei Test-Links mit Ziel und Kampagne |
| `kurzlinks.py --pruefen` | alle 9 stimmen |
| `web_analytics.py --pruefen` | grün |
| `seo_pruefung.py --gegen origin/main` | 0 Fehler, 0 Warnungen |
| `preis_wache.py` | 61 Seiten, 0 Verstöße |
| Secret-Scan auf die vorgemerkten Änderungen | siehe Commit |

## Offen

- **Punkt 1:** Ben setzt am So 13.12. abends die drei Variablen und leert sie am Mo 28.12. vor 12:25. Dazu deine Entscheidung zum Reel.
- **Punkt 2:** deine Antwort a oder b, dann setzt du `CHEAT_SHEET_LIVE` und startest den Lauf bis So 13.12. 12:00.
- **Punkt 3:** prüfen, ob die UTM-Attribute in Brevo ankommen.
- **Punkt 4 und die Sammeldatei:** warten auf dein Ja.
