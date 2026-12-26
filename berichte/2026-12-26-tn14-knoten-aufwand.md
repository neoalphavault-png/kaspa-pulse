# Testnet-14, eigener stiller Knoten, Aufwand und Nutzen, Sa 26.12.2026

Nur eine Aufwandsfrage. Nichts installiert, nichts gestartet, kein Workflow, kein Code. Quellen sind der Code von `kaspanet/rusty-kaspa` am Tag `v2.3.0-tn14.1` (Commit e14645cb, 25.12.2026), die Commits davor und unser eigener Betrieb. Abgeleitetes ist als **Schätzung** markiert.

## Kurz
- **Kosten:** Ein stiller Testnet-14-Knoten kostet 0 EUR, wenn er wie die KCC-20-Zählung in einem GitHub-Actions-Job läuft. Das Repo ist öffentlich, die Minuten kosten nichts.
  - **Vorteil:** Der Job verbindet nur ausgehend und erscheint in keiner Knotenliste. Auf dem Mac mini oder c2 muss niemand etwas einrichten.
  - **Grenze:** Ein Job läuft höchstens 6 Stunden. Für eine tägliche Zählung reicht das, für einen Dauerbetrieb nicht.
- **Was sich zählen lässt:** In der ersten Woche sind drei Zahlen belastbar.
  1. Blöcke je Sekunde und angenommene Tx je Tag.
  2. Ausgegebene Tx mit den neuen Opcodes je Tag und ihr Anteil.
  3. Größe und Masse dieser Tx im Vergleich mit normalen Tx.
- **Testnet-10 zuerst?** Ein eigener Testnet-10-Knoten hätte die meisten der 108 fehlenden Minuten vom 24.12. verhindert. Für unsere Messungen ist er der wichtigere erste Schritt. Beides lässt sich aber mit demselben Muster bauen, und das meiste davon teilen sich beide.
- **Aufwand:** rund 5 Stunden für Testnet-14 bis zur ersten Zählung, rund 3 Stunden für Testnet-10. Ben merged die Workflows und startet den ersten Lauf.

## 1. Release v2.3.0-tn14.1

**Die Release-Notiz ist leer.** Auf GitHub steht nur der Titel „Rusty Kaspa v2.3.0-tn14.1“, veröffentlicht am 25.12.2026 um 13:03 UTC und als Pre-Release markiert.
- **Text:** Die API liefert für den Text der Notiz einen leeren String. Deshalb konnte Claude auch keine Notiz lesen.
- **Pakete:** Es gibt fertige Pakete für Linux (amd64), macOS und Windows, dazu das WASM-SDK.
- **Startparameter:** Alles Folgende stammt aus dem Code.

**Startparameter für Testnet-14, laut Code:**
- **Netz:** `kaspad --testnet --netsuffix=14`. Ohne Suffix bricht der Knoten ab, unterstützt sind nur die Suffixe 10 und 14.
- **P2P-Port:** 16811 als Vorgabe für Testnet-14. Testnet-10 nutzt 16211.
- **RPC-Ports:** Sie hängen nicht am Suffix, sondern nur an „Testnet“: gRPC 16210, wRPC Borsh 17210, wRPC JSON 18210. Laufen Testnet-10 und Testnet-14 auf derselben Maschine, braucht jeder eigene RPC-Ports und ein eigenes `--appdir`.
- **Peers:** Ein DNS-Seed für Testnet-14 ist im Code eingetragen. Das geschah im Commit des Tags selbst, „Add TN14 DNS seed“.
- **Blockrate:** 10 Blöcke je Sekunde, wie Testnet-10.
- **Post-Quantum:** von Anfang an aktiv (`pq_activation: always`). Blöcke tragen die Version 3.
- **Neue Opcodes:**
  - `OpSphincs` (Byte 0xdb, zwölf Parametersätze von SLH-DSA, nach Satz bepreist)
  - `OpWotsC` (Byte 0xdd, 139,000 Skript-Einheiten)
  - am 25.12. dazu Feld- und Hash-Opcodes für Beweise in Covenants

**Verlangte Version:** v2.3.0-tn14.1. Ältere Versionen können nicht teilnehmen.
- Der Genesis-Block von Testnet-14 legt sich auf die leere QuHash-Warteschlange fest.
- Das Netzprotokoll ist P2P v12.
- Die Datenbank wird auf v8 gehoben. Eine bestehende Datenbank älterer Versionen wird dabei umgebaut.

**Hinweise auf ein Zurücksetzen des Netzes:** Ausdrücklich steht im Release nichts, denn die Notiz ist leer. Im Code und in den Commits gibt es drei Zeichen dafür, dass sich das Netz noch ändern kann.
- Es ist ein Pre-Release.
- Ein Commit vom 25.12. sagt, bestehende experimentelle QuHash-Verläufe „need to be regenerated“. Das Format hat sich also noch am Starttag geändert.
- Eine geplante Aktivierung zu einem späteren Zeitpunkt lehnt der Code ab, „until migration is supported“. Post-Quantum gibt es nur ab Genesis. Ändern sich Genesis oder QuHash-Format, heißt das nach meinem Verständnis ein neues Netz. Das ist eine **Schätzung**, keine Aussage der Quelle.

Ob die Ankündigungen im Discord oder auf X etwas zu einem Zurücksetzen sagen, konnte ich nicht lesen.

## 2. Bedarf an Rechner, Speicher, Platz und Zeit

Die Quelle selbst nennt keine Anforderungen für Testnet-14. Im Code steht nur ein Hinweis zu `--ram-scale`: Knoten mit 4 bis 8 GB RAM sollen 0.3 bis 0.5 setzen.

| | Testnet-14 ruhig | Testnet-14 unter Last wie am 24.12. auf Testnet-10 | Grundlage |
|---|---|---|---|
| Rechner | 2 Kerne reichen | 4 Kerne | **Schätzung** |
| RAM | 4 GB mit `--ram-scale=0.3` | 8 bis 16 GB | Hinweis im Code, sonst **Schätzung** |
| Platz | wenige GB | rund 5 bis 15 GB | **Schätzung** |
| Synchronisation | Minuten bis eine halbe Stunde | | **Schätzung** |

- **Wie die Schätzungen entstehen:**
  - **Last:** Rund 570 Tx/s ergaben am 24.12. auf Testnet-10 knapp 17 Mio. Tx am Tag.
  - **Synchronisation:** Unser Mainnet-Knoten in der KCC-20-Zählung braucht im Actions-Runner (4 vCPU, 16 GB) 55 bis 97 Minuten. Testnet-14 ist einen Tag alt und viel kleiner.
- **Alte Blöcke:** Ein geprunter Knoten hält nur die Blöcke seit dem Pruning-Punkt. Auf Mainnet liegt er rund 24 bis 31 Stunden zurück und springt etwa alle 12 Stunden, das wissen wir aus der KCC-20-Zählung. Für Testnet-14 mit derselben Blockrate erwarte ich Ähnliches, das ist eine **Schätzung**. Wer den Anfang des Netzes zählen will, muss den Knoten früh starten oder mit `--archival` betreiben, dann wächst der Platz.

## 3. Wo er laufen könnte

| | Bens Mac mini | c2 (vorhandener Server) | Actions-Job wie KCC-20 |
|---|---|---|---|
| Kosten | 0 EUR | 0 EUR, solange die Leistung reicht | 0 EUR |
| Dauerbetrieb | ja | ja | nein, höchstens 6 Stunden je Lauf |
| Rechner | Ausstattung kenne ich nicht, Apple Silicon reicht für ruhige Zeiten sicher | 2 geteilte vCPU, 4 GB RAM, 38 GB Platte, laut Bericht vom 13.11. | 4 vCPU, 16 GB RAM |
| Einrichtung | Ben | Ben per SSH, `setup.sh` | Ben merged einen Workflow |

**Gegen den Mac mini:**
- Die Peers sehen die Heimadresse als Gegenstelle. Sie wird nicht weitergegeben (siehe 4), aber sie verlässt das Haus.
- Die Zählung müsste ebenfalls auf dem Mac laufen und ihre Summen ins Repo bringen. Dafür bräuchte der Mac Zugangsdaten für GitHub.
- Updates, Ruhezustand und Router sind nicht in unserer Hand.
- Es ist ein privates Gerät, ein Knoten mit offenem RPC wäre dort ein Risiko. RPC bleibt deshalb nur lokal.

**Gegen c2:**
- c2 ist klein und teilt sich die Leistung schon mit dem geprunten BCHN (bis 1.2 GB RAM, ein Kern) und dem Taktgeber.
- Für ruhige Zeiten reicht das wohl. Unter einer Last wie am 24.12. fiele der Knoten vermutlich zurück, das ist eine **Schätzung**.
- Mehr Leistung kostet Geld, also über der Grenze von 0 EUR.
- Jede Änderung an `deploy/c2/` mergt Ben und spielt sie per SSH ein.
- **Für c2:** Die Cloud-Firewall lässt eingehend nur SSH und ICMP durch, eingehende Verbindungen zum Knoten wären also ohnehin blockiert.

**Gegen den Actions-Job:**
- Er läuft nicht ständig. Jeder Lauf synchronisiert neu.
- Eine Last über 6 Stunden braucht zwei Läufe hintereinander.
- **Dafür:** Er verbindet nur ausgehend, kostet nichts, und das Muster läuft schon täglich in der KCC-20-Zählung. Für Testnet-14 genügt ein Lauf am Tag, der die letzten 24 Stunden aus dem eigenen Knoten liest. Die liegen noch vor dem Pruning-Punkt.

**Empfehlung:** Ein Actions-Job für Testnet-14, täglich. Mac mini und c2 nur, wenn wir später einen Dauerbetrieb brauchen.

## 4. Still starten, nur ausgehend, in keiner Liste

**Wie ein Knoten in Listen kommt, laut Code:**
- Ein Peer trägt eine Adresse in sein Adressbuch ein, wenn er sie selbst ausgehend angewählt hat. Oder wenn die Gegenseite sie in ihrer Versionsnachricht als eigene Adresse nennt.
- Diese eigene Adresse nimmt der Knoten aus drei Quellen:
  - aus `--externalip`;
  - aus UPnP am Router;
  - bei Listen auf allen Schnittstellen aus jeder öffentlich routbaren Schnittstelle.
- Auf c2 hat die Schnittstelle eine öffentliche Adresse. Ohne die Schalter unten würde der Knoten sie selbst anbieten, und die Firewall ändert daran nichts.

**Schalter:**
```
kaspad --testnet --netsuffix=14 \
  --listen=127.0.0.1:16811 \
  --disable-upnp \
  --nologfiles \
  --rpclisten=127.0.0.1:<port> --rpclisten-borsh=127.0.0.1:<port>
```
- **`--listen` auf Loopback:** Niemand kann von außen verbinden. Die Adresse ist nicht routbar, also bietet der Knoten keine eigene Adresse an.
- **`--disable-upnp`:** Kein Portmapping am Router und keine äußere Adresse aus dem Router. Auf dem Mac mini ist das der wichtigste Schalter.
- **Kein `--externalip`.**
- **RPC nur auf 127.0.0.1.** Die Zählung läuft auf derselben Maschine.
- **Logs:** Die Ausgabe des Knotens geht nur in eine Datei, die nie ins Repo, in ein Artefakt oder ins Log des Jobs kommt. Der Knoten schreibt die Adressen seiner Peers ins Log. So läuft es schon in der KCC-20-Zählung.
- **Was bleibt:** Die Peers, die unser Knoten anwählt, sehen die Gegenstelle der Verbindung. Das lässt sich nicht vermeiden. In ihr Adressbuch und damit in Listen kommt sie nicht. Im Actions-Job ist die Gegenstelle eine Adresse von GitHub, nicht unsere.

## 5. Was sich zählen lässt

**Bewährt, mit unserem Zähler für Testnet-10:**
- Blöcke je Sekunde, angenommene Tx je Minute, leere Blöcke und Tx je Block.
- Masse je Tx aus den Daten des Knotens.
- Ob der Zähler die Blöcke der Version 3 ohne Änderung liest, zeigt erst ein Probelauf.

**Neu:**
- **Tx mit den neuen Opcodes:**
  - **Zu sehen** sind sie erst beim Ausgeben. Vorher steht nur der Hash des P2SH-Skripts in der Kette.
  - **Zählbar** ist, wie viele ausgegebene Tx in ihrem offengelegten Skript `OpSphincs` (0xdb) oder `OpWotsC` (0xdd) enthalten, getrennt nach Opcode.
  - **Neuer Code:** ein Leser für die Pushes im Signaturskript.
- **Größe und Masse dieser Tx:** SPHINCS+-Signaturen sind groß, je nach Parametersatz rund 8 bis 50 KB, Quelle FIPS 205. Daran sieht der Leser, warum die Masse zählt.
- **Anteil je Block:** Er lässt sich rechnen. In der ersten Woche sind es vermutlich wenige Tx, je Block meist null, deshalb besser als Anteil je Tag.

**Belastbar in der ersten Woche:**
1. **Blöcke je Sekunde und angenommene Tx je Tag.** Das ist dieselbe Zählung wie auf Testnet-10, mit zwei Knoten geprüft.
2. **Ausgegebene Tx mit `OpSphincs` und mit `OpWotsC` je Tag, mit Anteil an allen Tx.** Belastbar als Untergrenze, weil gesperrte und noch nicht ausgegebene Outputs nicht zu sehen sind.
3. **Median von Größe und Masse dieser Tx im Vergleich mit normalen Tx.** Belastbar, sobald es je Tag einige Dutzend sind.

Nicht belastbar sind Aussagen darüber, wer die Tx schickt, und Vergleiche über ein Zurücksetzen des Netzes hinweg.

## 6. Hätte ein eigener Testnet-10-Knoten die Lücken vom 24.12. verhindert?

**Größtenteils ja.**
- **Fortlaufend gezählt, 104 von 108 Minuten:** 11:35, 15:26 bis 15:47 und 15:54 bis 17:14 fehlen, weil die öffentlichen Knoten nicht erreichbar waren oder nur einen Teil der Blöcke lieferten. Ein eigener Knoten hängt davon nicht ab.
- **17:32 bis 17:35, 4 Minuten, fortlaufend unvollständig:** Auch die wären mit einem eigenen Knoten sehr wahrscheinlich da.
- **Nachzählung:** Mit eigenem Knoten liegen die Blöcke bis zum Pruning-Punkt lokal. Die Läufe, die an den öffentlichen Knoten hingen, zuletzt zweimal für 15:20 bis 17:16, wären damit lokale Abfragen gewesen.
- **Grenze:**
  - Der Knoten muss unter rund 570 Tx/s selbst mithalten. Auf c2 sehe ich das nicht, das ist eine **Schätzung**. Im Actions-Runner mit 4 vCPU und 16 GB eher ja, auch das ist eine **Schätzung**.
  - Ein 10-Stunden-Lauf wie am 24.12. braucht zwei Jobs hintereinander, mit Überlappung.

**Wichtigerer erster Schritt:**
- **Testnet-10:** Für unsere Messungen ja. Dort kommen die Aufträge, und dort fehlten am 24.12. 14 % der Minuten.
- **Testnet-14:** Für den Inhalt ist es das lautere Thema.
- **Reihenfolge:** Beides teilt sich dasselbe Muster, also Knoten im Job, Ausgabe nur in eine Datei und Zählung auf 127.0.0.1. Testnet-10 zuerst kostet deshalb kaum Zeit für Testnet-14.

## 7. Aufwand und was Ben tun müsste

| Schritt | meine Stunden | Ben |
|---|---|---|
| Testnet-14, Workflow mit Knoten im Job (Muster aus der KCC-20-Zählung), Selbsttest | 1.5 | Workflow mergen |
| Testnet-14, Leser für `OpSphincs` und `OpWotsC` und Zähler auf 127.0.0.1 | 2.5 | |
| Testnet-14, erster Lauf und Bericht mit den drei Zahlen | 1 | Lauf einmal starten oder den Zeitplan freigeben |
| **Testnet-14 zusammen** | **rund 5** | **rund 10 Minuten** |
| Testnet-10, derselbe Workflow mit `--netsuffix=10` und dem bestehenden Zähler, zwei Jobs für lange Fenster | rund 3 | Workflow mergen |
| statt Actions auf c2 (Dienst, `setup.sh`, Ports und `appdir` je Netz) | rund 2 zusätzlich | per SSH einspielen, rund 15 Minuten |
| statt Actions auf dem Mac mini | rund 2 zusätzlich | Programm einrichten, Autostart, Zugang zu GitHub, rund 1 Stunde |

Alle Schritte mit Workflow oder `deploy/c2/` mergt Ben, so wie bisher. Mit der Variante im Actions-Job bleibt es bei 0 EUR und innerhalb eines Tages Arbeit.

## Eingehalten
- Nichts installiert oder gestartet, kein Workflow und kein Code im PR.
- Keine Node-IPs oder Hostnamen in diesem Bericht. Den Namen des DNS-Seeds lasse ich bewusst weg.
- Keine Namen von Betreibern einzelner Knoten.
