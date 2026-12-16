# FÜR DAS FENSTER

**Zcash NU8, Aktivierung bei Höhe 3.685.000, festgehalten mit den Skripten der NU7-Zählung**

**Stand: Mi 16.12.2026 17:30 UTC, vor der Aktivierung. Die Zahlen folgen Do 17.12. früh in dieser Datei.**

## Bedingung des Auftrags

Der Auftrag gilt nur, wenn der Mainnet-Knoten oder der Zuhörer ohnehin läuft. Beides läuft nicht:
- **Eigener Zcash-Knoten:** keiner (Zebra erst nach Bewilligung, Bericht vom 13.11.).
- **Zuhörer `zcash-mainnet-lauscher.yml`:** Er steht. Der letzte Lauf war am 5.12. und wurde abgebrochen, der Zuhörer bleibt auf Bens Wunsch vom 7.12. aus.

**Was ohnehin läuft:** der tägliche Header-Lauf `zcash-mainnet.yml`, der bis 30.12. weiterläuft (Ben, 8.12.).
- Er holt alle Köpfe ab Höhe 3.490.000 über P2P und prüft Verkettung, Hash ≤ Ziel und die Zebra-Checkpoints.
- Er legt sie auf `messung/zcash-mainnet` ab, in `data/zcash-mainnet/koepfe.csv.gz`.
- Zeitstempel und Blockabstände der NU7-Zählung kamen aus genau diesen Köpfen.

**Mein Vorgehen:**
- Ich baue nichts, ändere keinen Workflow und starte den Zuhörer nicht.
- Ich werte die Köpfe aus dem nächsten regulären Lauf nach der Aktivierung mit dem vorhandenen `scripts/zcash/mainnet_auswertung.py` aus. Dessen Parameter `--nu7` setzt die Höhe.
- **Einzige Ausnahme:** Kommt bis Do 05:30 UTC kein regulärer Lauf mit Höhe 3.685.100, stoße ich `zcash-mainnet.yml` einmal von Hand an (`workflow_dispatch`, ohne datierten Stand). Die Läufe kommen zu wechselnden Zeiten, am 16.12. um 01:22 und 16:07 UTC.
- Wenn das Fenster oder Ben das nicht will: in diese Datei schreiben, dann lasse ich es.

## Rechenweg (festgelegt vor der Aktivierung)

**Aktivierungsblock:** H = 3.685.000. Ich halte Zeitstempel (Blockzeit aus dem Kopf, UTC) und Hash fest.

**Davor:** Abstände in die Blöcke H−99 bis H, das sind 100 Abstände.
- Der Abstand in den Aktivierungsblock gehört dazu.
- Aufruf: `mainnet_auswertung.py --nu7 3684900` auf den Köpfen bis H.

**Danach:** Abstände in die Blöcke H+1 bis H+100, das sind 100 Abstände.
- Aufruf: `mainnet_auswertung.py --nu7 3685000 --csv …` auf den Köpfen bis H+100.
- Daraus kommen der Median und der längste Abstand mit Höhe und Zeit.

**Ausgabe:**
- Je Seite der Median aus dem Skript, gezählt.
- Daneben der Wert, den das Skript für eine ideale 25-s-Kette rechnet, mit dem Etikett „computed“.

**CSV:** `ablage/2026-12-17-nu8-aktivierung-abstaende.csv` mit `height,timestamp,interval_s,seite` für die 201 Blöcke H−100 bis H+100.

## Risiko, ohne Wertung

Unser Header-Client meldet sich mit Protokollversion 170190, der Stand von NU7.

Falls Knoten nach NU8 ältere Gegenstellen trennen, kann der Lauf nach der Aktivierung scheitern. Die Protokollversion von NU8 habe ich nicht gefunden. Die Websuche nennt nur die Höhe 3.685.000 und die erwartete Zeit, nicht die Version.

Scheitert der Lauf, steht das hier, mit den Zahlen, soweit sie bis zum Abbruch reichen. Ich ändere den Client nicht.

## Bedarf (aus dem Auftrag)

- **Für wen:** die Coinholder, die vom 17. bis 29.12. über Antrag #103 abstimmen.
- **Beleg:** Unsere NU7-Zählung wurde im Timeline-Faden gelesen.
- **Zahlungsbereitschaft:** Antrag #103 über 4.500 USD.
- **Frist:** Zahlen mit CSV bis Do 17.12. 09:00 Berlin.
