# Bericht 08.12.2026: Wochen-Karussell, letzte Seite mit Cheat-Sheet-Zeile

Auftrag von Ben vom 08.12.2026, Punkt 3. Ziel: mehr als 2 Anmeldungen in der Woche nach dem Karussell vom Mo 14.12., gelesen in der Wochenbilanz vom So 20.12.

## Offene Fragen
Keine.

## Was sich ändert
- **Die neue Zeile:** Die letzte Seite des Wochen-Karussells hat unter „dated and sourced, one short email a week.“ eine zweite Zeile, „cheat sheet delivered after email confirmation.“
- **Wortlaut:** Das ist die Zeile unter dem Anmeldeknopf der Startseite, auf die kaspapulse.com/nl weiterleitet (`index.html`, `#subscribe`). Sie ist klein geschrieben, in derselben Schrift und Größe wie das Label darüber.
- **Seite und Layout:** Es gibt keine neue Seite und kein neues Layout. Die Zeile sitzt im selben Textblock wie das Label, 14 px darunter.
- **Nur das Wochen-Karussell:** Die Zeile kommt über `newsletter_inhalt(cheat=True)` in `scripts/look_motor.py`. Nur `plan_woche` ruft sie so auf. Story, Meme und Schalter bleiben unverändert.
- **Kein Workflow geändert.** Der Lauf am Mo 14.12. um 19:00 trägt die Zeile, wenn der PR vorher gemergt ist.

## Prüfung
- **Selbsttest `look_motor.py`,** fünf neue Fälle, 0 Fehler:
  - Die letzte Seite trägt die Zeile, das Label bleibt gleich.
  - Die Zeile ist wortgleich mit der Anmeldeseite und klein geschrieben.
  - Ohne `cheat` bleibt die Seite wie vorher.
  - Die Zeile steht in beiden Looks der letzten Seite (A-papier und D-hell) genau einmal unter dem Label.
  - Es gibt weiter genau eine Newsletter-Seite.
- **Selbsttest `karussell.py`:** 0 Fehler.
- **Probelauf:** `karussell.py woche --fuer 2026-12-07` gebaut, ohne Senden, nichts gemerkt. Alle Wachen am Bild (Größen, Logo-Kontrast, Textregeln) waren grün.
- **Zwei Bilder der letzten Seite,** je nach dem Look der Seite davor:
  - `berichte/bilder/2026-12-08-woche-letzte-seite-D-hell.png`
  - `berichte/bilder/2026-12-08-woche-letzte-seite-A-papier.png`
- **Secret-Scan:** `python3 scripts/secret_scan.py --bereich origin/main..HEAD` ohne Fund.

## Kopf
Die Änderung steht in `38a8af13` auf main `d9ef5c2c`. Dieser Bericht liegt als eigener Commit darauf.
