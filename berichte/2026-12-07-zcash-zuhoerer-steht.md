# Zcash-Zuhörer steht bewusst (Entscheidung Ben 7.12.2026)

**Kopf:** Die Kette des Zcash-Zuhörers (`zcash-mainnet-lauscher.yml`, Serie „dauer“) steht seit Sa 5.12.2026 06:23:39 UTC (07:23 Berlin) **bewusst**. Ben hat am 7.12. entschieden: kein Neustart, Zcash läuft aus, der 30-Tage-Bericht PH-UR-2026-002 ist veröffentlicht. Für Wachen und Prüfungen: Ein fehlender Zcash-Zuhörer-Lauf ab dem 5.12. ist **kein Fehler** und wird nicht als rot geführt.

<!-- discord -->
Der Zcash-Zuhörer steht bewusst seit 5.12. 06:23 UTC, Entscheidung Ben vom 7.12., kein Neustart. Fehlende Zcash-Zuhörer-Läufe ab dann sind kein Fehler. Kein Wert im 30-Tage-Bericht hängt von Zuhörer-Daten nach dem Abbruch ab. Bericht berichte/2026-12-07-zcash-zuhoerer-steht.md
<!-- /discord -->

## Stand

- **Letzter gesicherter Lauf:** s99 der Serie „dauer“, 4.12. 19:58:47 bis 5.12. 01:28:47 UTC, auf `messung/zcash-mainnet` unter `data/zcash-mainnet/lauscher-dauer/`.
- **Abgebrochener Lauf:** s100, Start 5.12. 01:20 UTC, abgebrochen 5.12. 06:23:39 UTC. Er hat keine Daten gesichert und keinen Folgelauf gestartet.
- **Daten:** Alles bis zum Abbruch Gesicherte bleibt unverändert. Es wird nichts gelöscht (Ben 7.12.).
- **Neustart:** keiner. Ich starte die Kette nicht neu, auch nicht per workflow_dispatch.
- **Für Sitzungs-Wachen und tägliche Prüfungen:**
  - Die Zcash-Zuhörer-Kette gilt ab dem 5.12. 06:23:39 UTC als absichtlich beendet und wird nicht als rot geführt.
  - Rote Läufe des Zuhörers davor (1.12. und 4.12., Schritt „kette danach abrufen“) haben keine Daten gekostet und brauchen keine Nacharbeit (Ben 6.12.: keine Wiederholung, kein Workflow-PR).
  - Die Konfiguration `scripts/zcash/lauscher_ketten.json` nennt für „dauer“ weiter ein Ende am 31.1.2027. Das ist ohne Wirkung, solange niemand die Kette startet. Ich habe sie nicht geändert, weil das eine Änderung am Ablauf wäre.

## Hängt ein Wert in PH-UR-2026-002 von den Daten nach dem Abbruch ab?

Nein. Die Werte aus dem Zuhörer (verwaiste Blöcke, Zweige, Tiefe) nutzen nur Daten bis 5.12. 01:28:47 UTC. Die Zeit danach steht auf der Seite nur als benannte Lücke (25 h 5 min 15 s bis zum Fensterende) und als fehlende vierte Probe. Die Werte aus den Köpfen (Abstände, Wartezeiten, M6, M7) stammen aus dem Header-Client, nicht aus dem Zuhörer. Die Köpfe decken das ganze Fenster ab.

## Zur Frage, wer den Lauf abgebrochen hat

Bens Antwort kam mit der unausgefüllten Vorlage „[ja, ich habe den Lauf abgebrochen / nein, ich habe nichts abgebrochen]“. Die Frage bleibt darum offen. Für den Stand oben spielt sie keine Rolle mehr, weil die Kette nicht wieder läuft.

## Was weiterläuft

- **Tageslauf der Zcash-Köpfe:** `zcash-mainnet.yml` läuft weiter nach Plan, er ist nicht Teil dieser Entscheidung. Ich habe nichts daran geändert.

## PR-Nummern

- dieser Bericht

## Offene Fragen an Ben

1. Wer hat den Lauf abgebrochen? Deine Antwort kam als unausgefüllte Vorlage. Nur für die Akte, ohne Folgen für den Stand.
2. Soll auch der Tageslauf der Zcash-Köpfe (`zcash-mainnet.yml`) auslaufen? Dafür müsste der Zeitplan im Workflow raus, also ein eigener PR an dich.

## Was Ben tun muss

- Die zwei Fragen beantworten, wenn es passt.
