FÜR DAS FENSTER

# Entity X: Heartbeat still bei leer, Stand statt "now" (#382 Frage 2)

- Head: 8ef66b3
- Branch: fix/entity-x-heartbeat-leer (kaspa-pulse)
- PR: https://github.com/neoalphavault-png/kaspa-pulse/pull/383 (neu, gegen main)

## Ergebnis
- Die Adresse hält nicht genau 0 KAS:
  - Seit dem 13.12., etwa 08:07 UTC, liegen dort laut Alert-Zustand 0.95 bis 0.97 KAS. Am 12.12. um 11:07 waren es 0.0.
  - Die vier kleinen Abgänge vom 13.12. sind in den Daten: netto 9.1, 91.15, 8.20 und 1.82 KAS.
  - Danach kamen kleine Zugänge: 822 statt 820 Transaktionen, die Abgänge bleiben bei 43.
  - Live geprüft ist das nicht, die API ist aus der Sitzung nicht erreichbar.
- Deshalb gilt "leer" = unter 1 KAS (NOISE_KAS). Bei "genau 0" wäre der Heartbeat nie still geworden.
- Heartbeat:
  - Leer gegen leer: kein Post, der Stand wird gespeichert, eine Logzeile wird geschrieben.
  - "at this check the wallet held X KAS" statt "now holds".
- Alert: "balance at this check X KAS, before Y KAS", beim Abfluss und beim Zufluss.
- Beim leeren Stand fallen Dollarwert und Umlaufanteil weg. Werte unter 1 KAS stehen mit zwei Stellen da (0.95, nicht "1 KAS").
- Beide Selbsttests laufen grün, der Secret-Scan ist sauber.
- Keine Workflow-, c2- oder Zustandsdatei wurde geändert.

## Offene Fragen
1. Passt "unter 1 KAS" als leer zu Bens Absicht? Wenn ihr streng 0 wollt, postet der Heartbeat bei 0.95 gegen 0.97 weiter täglich.
2. Der Alert-Zustand wechselt bei jedem Jobende zwischen 0.95 und 0.97 KAS, etwa alle 5 Stunden. Vermutlich wirkt dabei Jobende und Persist zusammen. Ich habe nur beobachtet und nichts angefasst, weil Workflow und c2 tabu sind.
3. Der Heartbeat-Zustand (entity_x_daily.json) hat seit dem 13.12. 05:34 UTC keinen Commit mehr. Läuft der tägliche Job noch?
4. Im Footer des Heartbeat-Posts steht weiter der KAS-Kurs. Das ist kein Bestandswert, darum bleibt er drin, außer ihr wollt ihn weg.
