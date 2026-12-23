# Entity X Cost Basis seit 14.12. rot

Stand Mi 23.12.2026. Workflow `entityxcostbasis.yml`, Läufe am 14.12. (49361859051) und 21.12. (50776725793).

## 1. Ursache

- **Wo es abbricht:** Die Berechnung selbst läuft durch. `scripts/entity_x_costbasis.py` schreibt die Datei, beide Läufe melden „belastbar ja“. Danach bricht der Schritt „seite stempeln“ ab (`scripts/entity_x_page.py`). Prüfung, Sitemap und Commit werden übersprungen. Datei und Seite bleiben deshalb gemeinsam auf dem Stand vom 7.12., wie im Workflow vorgesehen.
- **Die Meldung, beide Läufe:** `KOPF-WACHE: diese gestempelten werte stehen auch im kopf oder im ld+json, dort friert der stempel sie ein: ['29', '8']`
- **Die 8:** Sie stand bis zum 22.12. im Kopf der Seite („left it in 8 transactions“). Seit #394 steht dort „seven transactions“ in Worten. Damit war dieser Teil schon behoben.
- **Die 29: ein Fehlalarm der Kopf-Wache.** Der gestempelte Wert `oRealN` (Zahl der echten Abflüsse) ist seit dem 12.12. 29. Die Kopf-Wache fand die 29 in den Sekunden des Zeitstempels `"datePublished": "2026-07-28T07:26:29+00:00"` im ld+json. Ein Zeitstempel ist kein gestempelter Wert. Vor dem 12.12. war `oRealN` kleiner und traf nichts, deshalb fiel das erst jetzt auf.

## 2. Fix (PR, nur scripts/)

- **Kopf-Wache:** Zeitstempel im ISO-Format werden vor der Suche aus dem Kopf entfernt. Ein Wert neben einem Zeitstempel fällt weiter auf.
- **Selbsttest:** zwei neue Fälle, zusammen 58. Alle grün.
- **Geprüft mit frischen Daten:** Berechnung, Stempel und Prüfung im Browser laufen lokal durch. 21 Stellen und 45 Tabellenzeilen sind zeichengleich zum Browser, die Kopf-Wache sucht 87 Werte und findet keinen. Die lokal berechnete Datei und Seite sind nicht im PR, das schreibt der Workflow selbst.
- **Keine Workflow-Änderung.**

## 3. Nach dem Merge

- Ich starte den Workflow einmal von Hand, statt bis Montag 04:00 zu warten. Dann prüfe ich die Seite auf kaspapulse.com/entity-x.
- **Nebenbefund, nicht geändert:** Nach dem letzten Abfluss ist mehr Kaspa abgeflossen als gekauft wurde, rund 138 KAS. Das liegt an Zuflüssen unter der Staubgrenze, die nicht als Kauf zählen. Die Seite zeigt deshalb den Rest als „-0.00%“. Ob das so stehen bleiben soll, entscheidest du. Ich ändere die Anzeige nur auf Auftrag.
