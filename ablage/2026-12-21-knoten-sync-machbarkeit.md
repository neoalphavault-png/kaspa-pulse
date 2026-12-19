FÜR DAS FENSTER

# Zcash: Synchronisation Zakura und Zebra auf derselben Maschine, technische Machbarkeit (Stand 19.12.2026)

**Kurz:**
- **Vorhandene Hardware:** Mit der vorhandenen Hardware geht es nicht. Nötig ist eine eigene Maschine mit lokaler NVMe, mindestens 8 Kernen, 32 bis 64 GB RAM und mindestens 1 TB Platte.
- **Laufzeit:** Beide Knoten nacheinander brauchen geschätzt 2 bis 4 Tage Maschinenzeit, mit je einer Wiederholung 4 bis 7 Tage.
- **Kosten:** Ein dedizierter Server der Klasse AX42 kostet 99,00 EUR netto im Monat plus 49,00 EUR Einrichtung (Hetzner-Bestellseite, 12.11.2026).
- Nichts gebaut, nichts gestartet.

## 1. Vorhandene Maschinen

| | c2 | GitHub-Runner (ubuntu-24.04, öffentliches Repo) |
|---|---|---|
| Kerne | 2 vCPU, geteilt (Hetzner CX23) | 4 vCPU |
| RAM | 4 GB, davon 3,7 GiB nutzbar (gemessen 9.11.) | 16 GB |
| Platte | 38 GB. Am 9.11. waren 34 GB frei, seither belegt ein geprunter BCHN einige GB. Heute nicht gemessen | etwa 14 GB zugesagt |
| Bandbreite | nicht gemessen. Der Herstellerwert ist nicht nachgelesen, weil hetzner.com aus der Sitzung nicht erreichbar ist | nicht zugesagt |
| Laufzeit je Job | unbegrenzt | höchstens 6 h |
| Andere Dienste | ja (Wache, Taktgeber, BCHN geprunt) | keine dauerhaften |

**Bedarf je Knoten bei voller Synchronisation:**
- **Zebra:** etwa 300 GB Platte und 16 GB RAM empfohlen (Zebra-Buch, gelesen 9.11.2026).
- **Zakura:** Ein Forumsbeitrag Dritter nennt 14 GB im geprunten Modus. Für den archivierenden Modus habe ich keine geprüfte Angabe.

**Ergebnis:**
- **c2:** Platte und RAM sind zu klein. Ein Lauf würde außerdem die anderen Dienste auf c2 gefährden.
- **Runner:** Ein Zebra-Lauf dauert länger als 6 h. Den Zustand über mehrere Jobs zu retten, würde die Messung verfälschen.

**Geeignete Maschinen:**
- **(a) Dedizierter Server, Klasse AX42:** 8 Kerne, 64 GB RAM, 1 TB NVMe. 99,00 EUR netto im Monat plus 49,00 EUR einmalig (Bestellseite 12.11.2026).
- **(b) Stundenweise gemieteter Cloud-Server** mit dedizierten Kernen und mindestens 600 GB Platte. Preis nicht geprüft.
  - Angehängte Volumes sind Netzplatten. Sie verlangsamen beide Knoten und können den Abstand verzerren (Punkt 5).

## 2. Veröffentlichte Angaben zum Lauf von Zakura

**Die Ankündigung** (zakura.com/announcements/introducing-zakura) ist aus der Sitzung nicht erreichbar. Bekannt ist nur, was Websuche und Berichte Dritter wiedergeben, alles source und nicht geprüft:
- **Zeiten:** Block-Sync 4 h 20 min mit Zakura und 20 h 46 min mit Zebra, in einer Testumgebung des Teams.
- **Hardware, Bandbreite, Prozessor:** laut einem Bericht nicht vollständig angegeben.
- **Versionen, Snapshot oder Genesis, Zeitpunkt, Zahl der Läufe, Definition von „synchron“:** in den Treffern nicht genannt.
- **Ein zweiter, anderer Lauf** steht in einem Forumsbeitrag Dritter: Zebra archivierend auf einer t3.xlarge in etwa 11,5 h, Zakura geprunt auf einer t3.large in unter 25 min.

**Gleich halten können wir:**
- dieselbe Maschine
- Start ab Genesis ohne Snapshot
- dieselbe Netzlage
- je ein frischer Datenordner
- dieselbe Endbedingung
- veröffentlichte Versionen

**Nicht gleich halten können wir:**
- die Hardware des Zakura-Laufs (unbekannt)
- dessen Zeitpunkt und damit die Kettenlänge, denn die Kette ist heute länger und enthält NU7 und NU8
- dessen Versionen: Nach NU8 laufen auf dem Mainnet nur Zebra 8.0.x und Zakura 1.10.x
- dessen Peers

**Darum:** Messbar ist ein eigener, offen beschriebener Vergleich. Die veröffentlichten Zahlen lassen sich damit weder bestätigen noch widerlegen.

## 3. Laufzeit, Kosten, Risiken

**Laufzeit, Schätzung ohne Beleg für die konkrete Maschine:**
- **Zebra:** 1 bis 2 Tage.
- **Zakura:** 5 bis 12 h.
- **Mit Puffer:** 2 bis 4 Tage, mit je einer Wiederholung 4 bis 7 Tage.

**Kosten:**

| | (a) AX42 | (b) Cloud stundenweise |
|---|---|---|
| Miete | 99,00 + 49,00 = 148,00 EUR netto im ersten Monat. Kündbarkeit vor Bestellung prüfen | nicht geprüft. Server nach den Läufen löschen |
| Arbeitszeit | Einrichtung etwa 0,5 Tage, Auswertung etwa 0,5 Tage | ebenso |

**Risiken:**
- **Auf c2:** volle Platte oder Speicherdruck trifft die anderen Dienste. Deshalb nicht auf c2.
- **Auf einem eigenen Server:** keine Wirkung auf c2 oder auf die Läufe auf GitHub-Runnern. Der Zcash-Zuhörer steht ohnehin.
- **Abbruch:** Ein Lauf kann wegen Peers oder Netz abbrechen. Dann ist der Lauf ungültig und wird neu gestartet, nicht fortgesetzt.
- **Neue Versionen während der Läufe:** Die Versionen werden vor dem Start festgelegt und nicht gewechselt.

## 4. Messbare Zahlen

**Messbar je Lauf:**
- Dauer von Start bis zur Spitze, in h, min und s
- Höhe und Hash der Spitze, geprüft gegen unsere eigenen Köpfe
- Blöcke je Sekunde im Mittel und je Höhenabschnitt (etwa je 250.000 Blöcke, getrennt vor und nach NU7)
- genaue Versionen (Tag und Commit), Konfiguration ohne Adressen
- Hardware: CPU-Modell, Kerne, RAM, Plattenart und -größe
- Zeitfenster in UTC
- Zahl der Peers im Mittel, geladene Datenmenge, Speicherbedarf am Ende
- jeder Lauf einzeln

**Nicht ableitbar:**
- ein allgemeiner Geschwindigkeitsfaktor über diese Maschine hinaus
- eine Bestätigung oder Widerlegung fremder Zahlen
- Aussagen zu Sicherheit, Korrektheit oder Konsens der Knoten

## 5. Was den Vergleich verzerren kann

| Quelle | Gegenmaßnahme |
|---|---|
| **Checkpoints** (Zebra prüft bis zum letzten eingebauten Checkpoint gegen diese, danach voll) | Checkpoint-Höhe beider Versionen aus dem Code lesen und nennen. Die Zeit bis zum Checkpoint und danach getrennt ausweisen. |
| **Archiv oder geprunt** | Beide im selben Modus. Wenn das nicht geht, den Unterschied nennen. |
| **Peers und Netz** (Peer-Auswahl, P2P v2 bei Zakura, Tageszeit) | Gleiche Maschine und Netzlage. Je zwei Läufe, abwechselnd. Peer-Zahl und Bandbreite mitschreiben. Eingehende Verbindungen bei beiden aus. |
| **Cache** (Betriebssystem, Knoten) | Vor jedem Lauf leerer Datenordner, Seitencache leeren, Neustart. Cache-Einstellungen auf Standard lassen und nennen. |
| **Plattenart** | Lokale NVMe für beide, dieselbe Partition. |
| **Andere Last** | Sonst nichts auf der Maschine. CPU und Platte mitschreiben. |
| **Endbedingung** | Höhe gleich der Spitze von mindestens 3 Peers, über die RPC alle 10 s abgefragt, Hash gegen unsere eigenen Köpfe geprüft. |
| **Versionen** | Nur veröffentlichte Versionen mit Signatur oder Prüfsumme, gleiche Bau-Art. |
| **Snapshot** | Kein Snapshot, beide ab Genesis. |

## Offene technische Fragen

1. **Maschine:** (a) dedizierter Server oder (b) Cloud-Server stundenweise.
2. **Methodik der Ankündigung:** Freigabe der Seite oder ihr Text, um Hardware, Versionen und Startpunkt nachzutragen.
3. **Wiederholungen:** je ein Lauf oder je zwei.
