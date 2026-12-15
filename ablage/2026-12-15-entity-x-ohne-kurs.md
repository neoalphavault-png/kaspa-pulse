FÜR DAS FENSTER

# Entity X: kein Kurs, Heartbeat-Pause, Springen 0.95/0.97

- Head: 029291e
- Branch: fix/entity-x-ohne-kurs (kaspa-pulse)
- PR: https://github.com/neoalphavault-png/kaspa-pulse/pull/384 (Folge-PR zu #383)

## Ergebnis

### 1. Leer
Unter 1 KAS gilt als leer. Bestätigt, so ist es mit #383 schon umgesetzt.

### 2. Springen zwischen 0.95 und 0.97 KAS
Die Ursache liegt nicht in einer Rundung. Es gibt zwei Quellen.
- Den Stand in scripts/entity_x_state.json schreiben zwei Stellen:
  - der GitHub-Job entity-x-alert am Jobende,
  - der stündliche sync auf c2.
- Beide führen einen eigenen Vergleichsstand. Der GitHub-Lauf hat 0.97 KAS gemessen, der Server 0.95 KAS.
- Der eigene Stand wird nur neu geschrieben, wenn sich der Betrag um mindestens 1 KAS (NOISE_KAS) ändert. 0.02 KAS liegen darunter, also bleibt jede Seite bei ihrer Zahl.
- festschreiben() setzt den eigenen Stand auf main durch ("der eigene Vergleichsstand ist der neueste, er gewinnt"). Deshalb überschreiben sich die beiden abwechselnd:
  - c2 zur Minute :07 mit 0.95,
  - GitHub am Jobende mit 0.97.
- Folgen hat das keine. Für einen Alarm braucht es mindestens 1.000 KAS Abfluss oder 500.000 KAS Zufluss. Nichts gebaut.

### 3. Heartbeat seit 13.12. ohne Commit
- Die Ursache liegt nicht im Workflow. Die Datei committet entity_x_daily.json bei jedem Lauf, weil checked_utc sich jedes Mal ändert.
- Der Workflow entity-x-heartbeat steht in GitHub auf "disabled_manually", seit dem 13.12. um 08:58 UTC.
- Der letzte Lauf war der 13.12. um 05:34 UTC, erfolgreich. Alle Läufe davor waren ebenfalls erfolgreich.
- Das passt zur Pausenliste in berichte/2026-12-12-cheat-sheet-zahl-1.md ("Actions, Disable workflow"). Andere Entity-X-Workflows sind aktiv.
- Es gibt keinen Workflow-PR, weil an der Datei nichts zu ändern ist. Das Wiedereinschalten ist Bens Klick unter Actions → "Enable workflow". Ich habe nichts eingeschaltet.

### 4. Kein Kurs
PR #384 setzt die Regel aus der Entscheidung zu #154 um.
- Heartbeat:
  - ohne Kurs in der Fußzeile,
  - ohne alle Dollarwerte, auch bei vollem Stand,
  - ohne Preisabruf (fünf externe Quellen weniger).
- kursregel() fängt "$" und "usd" ab, auch "USDT". send_embed bricht dann vor dem Senden ab.
- Der Alert nannte schon keinen Kurs. assert_text fängt jetzt ebenfalls "$" und "usd" ab.
- Für beide gibt es Selbsttests, beide sind grün. Der Secret-Scan ist sauber.
- Keine Workflow-, c2- oder Zustandsdatei geändert.

## Offene Fragen
1. Heartbeat wieder einschalten? Nach dem Merge von #384 sendet er bei leer nichts und nennt nie einen Dollarwert. Das Einschalten ist Bens Entscheidung.
2. Soll das Springen 0.95/0.97 irgendwann verschwinden? Möglich wäre, dass festschreiben() bei einer Abweichung unter NOISE_KAS den Stand auf main stehen lässt. Das wäre eine Änderung, die auch den Lauf auf c2 betrifft, deshalb nur als Vorschlag.
