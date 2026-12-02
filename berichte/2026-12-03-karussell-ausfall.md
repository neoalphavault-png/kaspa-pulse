# Bericht 03.12.2026: Wochen-Karussell vom Mo 30.11. nicht veröffentlicht

Auftrag von Ben vom 02.12.2026. Ich habe nur gelesen. Nichts ist nachgeholt, gepostet oder geändert. Die Logs sind über die Actions-API gelesen. Secrets, Hostnamen und IPs stehen nicht in diesem Bericht.

## Kurz
Es gab keinen Entwurf. Der Entwurf um 18:50 Berlin brach ab, weil die Montagsausgabe vom 30.11. in `data/weekly-history.json` fehlt. Der Post um 19:00 fand deshalb kein Entwurfs-Artefakt und stoppte, so wie er soll.

Die Ausgabe fehlt, weil weekly numbers die History am 30.11. nicht pushen konnte. Am 23.11. war es genauso. Der Fehler sitzt in `history_sichern()` in `scripts/weekly_numbers.py`. Der Wochenpost von weekly numbers selbst ging an beiden Tagen raus, nur die History fehlt.

## Die Kette am 30.11.
1. **weekly numbers, Lauf 63, 17:40 UTC (18:40 Berlin), Schritt „rechnen und posten“, rot.**
   - Gepostet, „history fortgeschrieben, 15 wochen“.
   - Versuch 1 abgelehnt, Push zurückgewiesen. main war seit dem Checkout weiter.
   - Versuch 2 abgelehnt, `fatal: empty ident name … not allowed`. Das Rebase brauchte eine Committer-Identität, und es gab keine.
   - Versuche 3 bis 5 abgelehnt, `error: Please commit or stash them.` Das abgebrochene Rebase hat den Arbeitsbaum schmutzig hinterlassen.
   - Am Ende: „ABBRUCH history nach 5 versuchen nicht gepusht, der post ist raus. woche 2026-11-30 fehlt in data/weekly-history.json“. Diese Meldung ging an #ops-log.
2. **karussell, Lauf 60, 17:50 UTC (18:50 Berlin), Schritt „entwurf“, rot.**
   - `karussell.Stopp: keine montagsausgabe 2026-11-30 in weekly-history.json (letzte 2026-11-16)`, ausgelöst in `karussell.ausgaben_fuer()`.
   - upload-artifact und posten wurden übersprungen. „rot nach ops-log“ lief.
3. **karussell, Lauf 61, 18:00 UTC (19:00 Berlin), Schritt „posten“, rot.**
   - Die Umgebung war richtig gesetzt: KARUSSELL_LIVE true, KARUSSELL_STOPP leer, Art woche, für 2026-11-30, Start takt.
   - Meldung: „STOPP kein artefakt karussell-entwurf-woche-2026-11-30 gefunden, ohne entwurf geht nichts raus“.
   - Danach gingen „karussell von hand“ an #moderator-only und „kaspa community“ an #ops-log. Das ist der Eintrag `art "log"` um 18:00:24 UTC unter `community`.
   - Ein Eintrag unter `posts` fehlt, weil nichts gepostet wurde.
4. **weekly numbers, Läufe 64 und 65, 01.12. morgens (GitHub-Cron, verspätet).** Beide grün mit „kein post“ und „history unveraendert“. Kein späterer Lauf trägt die Woche nach.

## Der Fehler in `history_sichern()`
- Der Commit bekommt die Bot-Identität über `git -c user.name=… -c user.email=… commit`. Das anschließende `git pull --rebase origin main` läuft ohne diese Angaben. Sobald main zwischen Checkout und Push weitergerückt ist, schreibt das Rebase den Commit neu und braucht dafür einen Committer. Auf dem Runner ist keiner gesetzt, also endet es mit „empty ident name“.
- Das Rebase bleibt halb stehen. Ein `git rebase --abort` fehlt, und das Pull läuft ohne `--autostash`. Deshalb scheitert jeder weitere Versuch mit „Please commit or stash them“.
- Der Selbsttest ersetzt git durch eine Attrappe. Er prüft „push abgelehnt, zweiter versuch klappt“, kann diesen Fehler also nicht sehen.
- Der Code kam am 17.11. mit `fe71ccc0` („history sofort sichern“). Seitdem gibt es zwei Montagsläufe, und beide scheitern so:
  - 23.11., Lauf 60: dieselben fünf Versuche, gleicher Ablauf.
  - 30.11., Lauf 63: wie oben beschrieben.
  - Am 16.11. (Lauf 57) war die Ursache eine andere: die Sprungbremse bei tvl_total. Die Woche wurde am 17.11. von Hand gesichert.
- **Folge:** `data/weekly-history.json` endet bei 2026-11-16. Es fehlen 2026-11-23 und 2026-11-30.
  - Am 23.11. blieb das ohne Folgen fürs Karussell. Das lief noch samstags und postete am 21.11. die Woche bis 16.11.
  - Der 30.11. war der erste Montagstakt nach #351 und hat die Lücke sichtbar gemacht.

## Was am Mo 7.12. passiert, wenn nichts geändert wird
Rückt main zwischen 18:40 und dem Push weiter, wiederholt sich alles: Die History fehlt, und das Karussell um 19:00 fällt wieder aus. Um 18:40 Berlin laufen oft auch andere Bots, das Risiko ist also hoch.

Ein Fix braucht zwei Teile:
- **History-Push reparieren:**
  - Die Bot-Identität auch beim Pull mitgeben, oder `GIT_COMMITTER_NAME` und `GIT_COMMITTER_EMAIL` im Schritt setzen.
  - `--autostash` beim Pull ergänzen.
  - Nach einem gescheiterten Pull `git rebase --abort` ausführen.
  - Ein Selbsttest mit einem echten Wegwerf-Repo, in dem main zwischen Commit und Push weiterrückt.
- **Die Wochen 2026-11-23 und 2026-11-30 in `data/weekly-history.json` nachtragen:** Ohne die Woche vom 30.11. nennt der Entwurf am 7.12. die Ausgabe 30.11. als „vorher“ und findet sie nicht. Das Nachtragen ist ein Nachholen und braucht deinen Auftrag.

`scripts/weekly_numbers.py` ist ein Skript, `weeklynumbers.yml` muss sich dafür nicht ändern. Die Datei-Regel lässt also einen Selbst-Merge zu. Ich mache den Fix aber erst, wenn du ihn beauftragst.

## Die zwei Karussell-Takte ohne nächsten Termin
Das sind `takt-karussell-schalter-entwurf.timer` und `takt-karussell-schalter.timer` in `deploy/c2/taktgeber/`.
- Beide sind einmalig angelegt: `OnCalendar=2026-11-06 09:00:00` und `2026-11-06 11:00:00 Europe/Berlin`. Das war das Schalter-Karussell zum Reward Cut vom 6.11. Der Post steht im Log mit `art schalter`, `fuer 2026-11-06`, FINISHED.
- Nach dem Termin hat systemd keinen nächsten Lauf. **So ist es gewollt.**
- Zur Kenntnis: Für den nächsten Schritt, um den 5. Dezember (Schätzung), gibt es keinen neuen Termin. Soll es dazu wieder ein Schalter-Karussell geben, braucht das ein neues Datum in beiden Timern. Das ist eine c2-Änderung, also ein PR an dich.
- Die anderen sechs Karussell-Takte sind wöchentlich:
  - Woche: Mo 18:50 Entwurf, 19:00 posten.
  - Story: Mi 16:00 Entwurf, 18:00 posten.
  - Meme: Sa 13:00 Entwurf, 15:00 posten.

## Nebenbefund, nicht beauftragt
Am Mi 02.12. waren beide Story-Läufe von karussell.yml rot:
- 15:00 UTC, Lauf 62, Entwurf: `story-datei ist fuer 2026-11-25, nicht fuer 2026-12-02`.
- 17:00 UTC, Lauf 63, posten: ohne Entwurf, gestoppt.

Das ist der Wächter aus `karussell.py story-setzen`, so gewollt. Für den 2.12. war keine Story gesetzt, also ging nichts raus. Ich nenne es nur, damit es nicht mit dem Montagsausfall verwechselt wird.

## Kopf
Gelesen auf main `f8cea4f7`. Dieser Bericht liegt als eigener Commit darauf. Es gibt keine Code-Änderung.
