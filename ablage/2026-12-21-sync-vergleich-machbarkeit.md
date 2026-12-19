FÜR DAS FENSTER

# Zcash: Synchronisation Zakura gegen Zebra auf derselben Maschine, Machbarkeit (Auftrag Ben 19.12.2026, Antwort bis Mo 21.12. 12:00)

**Kurz:**
- **Machbar, aber nicht mit dem, was wir haben.** c2 ist zu klein, und GitHub-Runner brechen nach 6 h ab. Für einen fairen Vergleich braucht es eine eigene Maschine mit lokaler NVMe, mindestens 8 Kernen, 32 bis 64 GB RAM und mindestens 1 TB Platte.
- **Kosten:** Ein AX42 kostet 99,00 EUR im ersten Monat plus 49,00 EUR Einrichtung, netto, laut Hetzner-Bestellseite am 12.11.2026. Der Zebra-Vollknoten aus dem ZCG-Antrag sollte ohnehin auf dieser Klasse laufen.
- **Laufzeit:** zwei Läufe nacheinander, geschätzt 2 bis 4 Tage Maschinenzeit. Mit Wiederholung sind es 4 bis 7 Tage.
- **Auswirkung auf laufende Dienste:** keine. Der Zcash-Zuhörer steht seit 5.12., und er lief ohnehin auf GitHub, nicht auf c2.
- Nichts gebaut, nichts gestartet. Kein Lauf vor deinem Ja.

## 1. Welche Maschine wir haben

| | c2 | GitHub-Runner (ubuntu-24.04, öffentliches Repo) |
|---|---|---|
| Kerne | 2 vCPU, geteilt (Hetzner CX23) | 4 vCPU |
| RAM | 4 GB, davon 3,7 GiB nutzbar (Messung Ben 9.11.) | 16 GB |
| Platte | 38 GB. Am 9.11. waren 34 GB frei, seither belegt BCHN geprunt einige GB. Stand heute nicht gemessen | etwa 14 GB zugesagt |
| Bandbreite | nicht gemessen. Den Wert von Hetzner für CX23 habe ich nicht nachgelesen, weil hetzner.com aus der Sitzung nicht erreichbar ist | nicht zugesagt |
| Laufzeit je Job | unbegrenzt | höchstens 6 h |
| Was sonst läuft | Wache, Taktgeber, entity-x, BCHN geprunt | nichts Dauerhaftes |

**Bedarf einer vollen Synchronisation:**
- **Zebra:** etwa 300 GB Platte und 16 GB RAM empfohlen (Zebra-Buch, gelesen am 9.11., Bericht vom 13.11.).
- **Zakura:** Ein Forumsbeitrag nennt 259 GB für einen archivierenden Zebra und 14 GB für einen geprunten Zakura. Er ist nicht vom Zakura-Team, und ich habe ihn nicht geprüft.

**Ergebnis:**
- **c2:** Reicht nicht. Platte und RAM sind für Zebra zu klein. Ein Lauf würde außerdem Wache und Posts gefährden.
- **Runner:** Reichen nicht. Der Zebra-Lauf allein dauerte bei Zakura 20 h 46 min, und der Runner bricht nach 6 h ab. Den Zustand über mehrere Jobs zu retten, würde den Vergleich verfälschen.

**Brauchbar wäre:**
- **(a) Dedizierter Server, Klasse AX42:** 8 Kerne, 64 GB RAM, 1 TB NVMe. 99,00 EUR im Monat plus 49,00 EUR einmalig (Bestellseite 12.11., Ben). Danach kann darauf der Zebra-Vollknoten für die Gegenprobe nach dem 29.12. weiterlaufen.
- **(b) Stundenweise gemieteter Cloud-Server mit dedizierten Kernen** und lokaler oder angehängter Platte von mindestens 600 GB. Preis nicht geprüft.
  - Angehängte Volumes sind Netzplatten. Das verlangsamt beide Knoten und kann den Abstand zwischen ihnen verzerren, siehe Punkt 5.

## 2. Wie Zakura den eigenen Lauf beschrieben hat

**Die Seite selbst** (zakura.com/announcements/introducing-zakura) ist aus der Sitzung nicht erreichbar, der Name wird nicht aufgelöst. Ich kenne sie nur aus der Websuche und aus Berichten Dritter, alles source und nicht geprüft:
- **Zahlen:** Block-Sync 4 h 20 min mit Zakura gegen 20 h 46 min mit Zebra, „nearly 5x faster“. Laut Berichten ein eigener Lauf „in their test environment“.
- **Hardware:** Laut einem Bericht nennt die Ankündigung keine vollständigen Angaben zu Hardware, Bandbreite oder Prozessor.
- **Versionen, Snapshot oder Genesis, Zeitpunkt, Zahl der Läufe, Definition von „synchron“:** In den Treffern nicht genannt. Ob das auf der Seite steht, kann ich nicht sagen.
- **Ein zweiter, anderer Lauf** steht in einem Forumsbeitrag: Zebra archivierend auf einer t3.xlarge in etwa 11,5 h, Zakura geprunt auf einer t3.large in unter 25 min. Er passt nicht zu 20 h 46 min und ist nicht vom Team.

**Was wir gleich halten können:**
- dieselbe Maschine
- Start von Genesis, ohne Snapshot
- dieselbe Netzlage
- je ein frischer Datenordner
- dieselbe Definition von „synchron“
- veröffentlichte Versionen

**Was wir nicht gleich halten können:**
- die Hardware von Zakura, weil sie unbekannt ist
- deren Zeitpunkt und damit die Kettenlänge (wir synchronisieren mehr Blöcke, inklusive NU7 und NU8)
- deren Versionen: Nach NU8 laufen nur noch Zebra 8.0.x und Zakura 1.10.x auf dem Mainnet, also neuere Versionen als im Juli
- deren Peers

**Darum:** Wir würden nicht ihren Lauf nachstellen, sondern einen eigenen, offen beschriebenen Vergleich machen. Die Frage, ob ihr Faktor bei uns ähnlich herauskommt, ist damit beantwortbar. Ihre Zahlen bestätigen können wir nicht.

## 3. Laufzeit, Kosten, Störung

**Laufzeit, Schätzung ohne Beleg für unsere Maschine:**
- **Zebra:** 1 bis 2 Tage. Ausgangswert sind deren 20 h 46 min, dazu kommen die Kette seit dem Sommer, NU7 mit dreimal so vielen Blöcken und unsere Bandbreite.
- **Zakura:** 5 bis 12 h.
- **Plan:** Je ein Lauf ergibt mit Puffer 2 bis 4 Tage Maschinenzeit. Mit Wiederholung in gekreuzter Reihenfolge (siehe Punkt 5) sind es etwa 4 bis 7 Tage.

**Kosten:**

| | (a) AX42 | (b) Cloud stundenweise |
|---|---|---|
| Miete | 99,00 + 49,00 = 148,00 EUR netto für den ersten Monat | nicht geprüft |
| Weiternutzung | Danach als Zebra-Gegenprobe weiter nutzbar, das ist der Posten aus dem ZCG-Antrag. Ohne Weiternutzung im ersten Monat kündbar, die Laufzeitregeln vor Bestellung prüfen | Server nach den Läufen löschen |
| Arbeitszeit | Einrichtung etwa 0,5 Tage, Auswertung etwa 0,5 Tage | ebenso |

**Störung:**
- **Zuhörer:** Er steht seit 5.12. auf deinen Wunsch vom 7.12., und er lief auf GitHub-Runnern.
- **Header-Lauf:** `zcash-mainnet.yml` läuft bis 30.12. auf GitHub.
- **c2:** Ein eigener Server berührt weder den Zuhörer noch den Header-Lauf noch c2.
- **Gefahr nur auf c2:** Nur ein Lauf auf c2 würde stören, und den empfehle ich nicht.

## 4. Was wir veröffentlichen würden, was nicht

**Ja, alles counted aus unserem Lauf:**
- Dauer von Start bis zur Spitze je Knoten, in h, min und s
- Höhe der Spitze und deren Hash
- Blöcke je Sekunde im Mittel und je Höhenabschnitt, etwa je 250.000 Blöcke und getrennt vor und nach NU7
- genaue Versionen (Tag und Commit), Konfiguration ohne Adressen
- Hardware: CPU-Modell, Kerne, RAM, Plattenart und -größe
- Zeitfenster der Läufe in UTC
- Zahl der Peers im Mittel
- geladene Datenmenge
- Speicherbedarf am Ende
- jeder Lauf einzeln, nicht nur der beste

**Ausdrücklich nicht:**
- dass Zakura allgemein „x-mal schneller“ ist als Zebra
- dass wir die Zahlen von Zakura bestätigen oder widerlegen, weil deren Aufbau unbekannt ist
- irgendetwas zu Sicherheit, Korrektheit oder Konsens der Knoten
- eine Empfehlung für einen der beiden
- keine Wertung, nur Zahlen
- keine Peer-Adressen

## 5. Was den Vergleich unfair machen kann, und wie wir es ausschließen

| Quelle | Ausschluss |
|---|---|
| **Checkpoints** (Zebra prüft bis zum letzten eingebauten Checkpoint nur gegen diese, danach voll) | Checkpoint-Höhe beider Versionen aus dem Code lesen und nennen. Wo möglich, gleiche Prüftiefe einstellen. Die Zeit getrennt ausweisen: bis zum Checkpoint und danach. |
| **Archiv oder geprunt** | Beide archivierend, gleicher Umfang an Daten. Den Unterschied nennen, falls ein Modus fehlt. |
| **Peers und Netz** (andere Peer-Auswahl, P2P v2 bei Zakura, Tageszeit) | Gleiche Maschine und Netzlage. Läufe in der Reihenfolge Zebra, Zakura, Zakura, Zebra. Peer-Zahl und Bandbreite mitschreiben. Eingehende Verbindungen bei beiden aus. |
| **Cache** (Betriebssystem, Dateicache, Knoten-Cache) | Vor jedem Lauf neuer, leerer Datenordner, Seitencache leeren, Neustart. Cache-Einstellungen beider Knoten auf Standard lassen und nennen. |
| **Plattenart** | Lokale NVMe für beide, dieselbe Partition, kein Netz-Volume. |
| **Andere Last** | Auf der Maschine läuft sonst nichts. CPU und Platte mitschreiben. |
| **Ende „synchron“** | Gleiche Regel für beide: Höhe gleich der von mindestens 3 Peers gemeldeten Spitze, gemessen über die RPC beider Knoten alle 10 s, dazu der Hash gegen unsere eigenen Köpfe geprüft. |
| **Versionen** | Nur veröffentlichte Versionen, mit Signatur oder Prüfsumme. Gleiche Bau-Art (beide aus offiziellem Binary oder beide aus Quellcode mit gleichem Compiler). |
| **Snapshot** | Kein Snapshot, beide ab Genesis. |

## Offene Fragen an Ben

1. **Maschine:** Soll es (a) der AX42 sein, gleich als künftiger Zebra-Server, oder (b) ein Cloud-Server nur für die Läufe? Für (b) prüfe ich die Preise vorher auf hetzner.com, falls die Seite erreichbar ist, sonst du.
2. **Zakura-Seite:** Kannst du die Ankündigung freigeben oder mir den Text der Methodik geben? Dann trage ich Hardware, Versionen und den Startpunkt nach.
3. **Wiederholungen:** Reicht je ein Lauf, oder je zwei in gekreuzter Reihenfolge (Empfehlung)?

Kein Lauf vor deinem Ja.
