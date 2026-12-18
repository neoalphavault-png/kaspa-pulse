FÜR DAS FENSTER

# Erklärer Do 24.12.2026: Hörprüfung, Render, Uploadpaket

**Head:** pulse-studio 196c2e0 (auf origin/main d90248d, mit dem Ton-Fix aus pulse-studio #79)
**Branch:** pulse-studio claude/vigilant-dirac-nw7b8p (gepusht, kein PR)
**Stand:** 18.12.2026

## Ergebnis

**Aufnahmen:** Alle sechs Blöcke sind da und brauchbar. Keiner fehlt und keiner muss neu aufgenommen werden.

**Hörprüfung Wort für Wort:** Alle Sätze sind vorhanden, keiner ist doppelt, und nichts wurde geschnitten. Geschnitten wurde nur ein Knackser nach dem Ende von Block 2 und Block 5, mit Blende. Die Wortzahl der Zwangszuordnung stimmt in jedem Block mit dem Sprechtext überein (89, 143, 165, 148, 171, 78).
- **Block 2, Satz „On the september day …“:** Das „the“ fehlt wahrscheinlich oder ist stark verschluckt.
- **Block 4, Satz „… a little, and fewer“:** Das „and“ nach der Pause ist wahrscheinlich verschluckt.
- **Block 3, „about eight thousand nine hundred“:** Die volle Erkennung hört „eighty“, die Lautanalyse zeigt aber „eight“ (kein „ee“ am Ende). Der Wert stimmt.
- **Alle übrigen Zahlen** sind in drei Fenstern bestätigt.
- **Hörausschnitte:** Für die drei Stellen gibt es Hörausschnitte.

**Render und Mix:**
- **Grundlage:** Stand nach dem Ton-Fix (stil_mix).
- **Master:** 291,3 s, −16,1 LUFS, Spitze −1,5 dBFS.
- **Sync an jedem Blockanfang:** +0,01 s (Grenze 0,2 s).
- **Kapitel:** 0:00, 0:30, 1:25, 2:24, 3:20 und 4:20; alle sechs tragen Stimme.
- **Stilregeln 1 bis 7:** Das längste Standbild dauert 3,7 s. 45 von 46 Zuständen kommen ohne Karte aus.
- **Untertitel:** 89, eingebrannt. „Kaspa REST API“ ist per Ersatzliste korrigiert.

**Bild-Ton-Prüfung an drei Stellen (Master):**

| Stelle | Abstand Bild − Ton |
|---|---|
| Anfang, „anyone“ | −0,01 s |
| Mitte, „together“ | +0,06 s |
| Ende, „did“ | +0,01 s |

An allen drei Stellen zeigt das Standbild den richtigen Untertitel zur richtigen Grafik. Es gibt keinen Versatz.

**Paket:**
- **Titel und Tags:** Titel A mit 56 Zeichen, dazu die B- und C-Titel für den Test. 14 Tags.
- **Pin:** 150 Zeichen, mit Newsletter-Aufruf.
- **Beschreibung:** 2971 Zeichen. Kurswerte in Cent, ohne Dollarzeichen. Der Erklärer vom 17.12. ist verlinkt.
- **Telegram und Discord:** Texte stehen.
- **Prüfungen:** Die Paketprüfung meldet 0 Befunde, die Uploadpaket-Wache „sauber“.
- **Rangliste:** Es bleibt bei der vom 13.12.2026; eine zweite Fassung gibt es nicht.
- **Veröffentlichung:** geplant für Do 24.12.2026, 16:00 Berlin.

**Sicherheit:** Secret-Scan ohne Fund. Keine Adresse und kein Hostname in Repo oder Bericht, keine Änderung an Workflows.

## Offene Fragen

1. **Neu aufnehmen?** Ben entscheidet, ob Block 2 („On the september day“) und/oder Block 4 („a little, and fewer“) neu eingesprochen werden. Das Video ist mit den jetzigen Aufnahmen fertig. Eine Neuaufnahme heißt: Block neu schneiden, neu rendern, neu mischen.
2. **Nach dem Upload:** die Video-ID in docs/kanal-links.md eintragen. Der Short vom 31.12. braucht sie.
