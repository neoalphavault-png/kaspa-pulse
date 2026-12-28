# Zcash-Tageslauf zuverlässig machen (Auftrag Ben 22.12.2026, Frist Mi 23.12. 16:00)

**Kopf:**
- **PR:** #396 an main, Branch `fix/zcash-tageslauf`. Darin geändert: Workflow-Datei `zcash-mainnet.yml`, `zcash_koepfe.py` und ein neuer Testfall. Ben merged nach Prüfung.
- **Ursache:**
  - 5 der 7 roten Läufe seit 1.12. brechen an derselben Stelle ab: direkt nach der Zielhöhe mit „kein peer mehr erreichbar oder zu viele peer-fehler“.
  - Das Skript schloss die Verbindungen aus der Zielhöhen-Runde und öffnete sofort neue zu denselben Peers. Von gut 45 Adressen nehmen nur 3 oder 4 überhaupt eine Verbindung an, und genau diese lehnten den zweiten Handschlag ab.
  - Die anderen 2 roten Läufe (17.12.) waren die alte Protokollversion. Sie wurde mit #386 behoben.
- **Behoben:**
  - Die offenen Verbindungen werden weiterbenutzt.
  - Neuer Versuch nur bei Peer-Mangel, nach 5 und nach 15 Minuten.
  - Zweiter Start am Abend, nur ohne Stand für den Tag.
  - Danach, wenn immer noch kein Stand da ist, eine Meldung nach #ops-log.
- **Zählweise:** unverändert.

<!-- discord -->
Zcash-Tageslauf: Ursache der roten Läufe gefunden, 5 von 7 brachen an derselben Stelle ab (Peers lehnten den zweiten Handschlag ab). Fix mit Testfall, Wiederholen nur bei Peer-Mangel, Abend-Start, Meldung nach #ops-log. PR an Ben, Bericht berichte/2026-12-23-zcash-tageslauf.md
<!-- /discord -->

## 1. Laufprotokolle

Gelesen wurden der Lauf von heute (51061672786, 22.12. 12:49 UTC) und alle roten Läufe von `zcash-mainnet.yml` seit 1.12. Alle brechen im Schritt „koepfe holen“ ab, mit Exit 1.

| Lauf | Start (UTC) | Peer-Adressen | angenommen | Abbruch |
|---|---|---|---|---|
| 47278705703 | 4.12. 06:06 | 48 | 2 | nach der Zielhöhe |
| 48382048543 | 9.12. 19:07 | 43 | 3 | nach der Zielhöhe |
| 49024917024 | 12.12. 20:52 | 48 | 3 | nach der Zielhöhe |
| 49157138707 | 13.12. 20:03 | 47 | 3 | nach der Zielhöhe |
| 49984151610 | 17.12. 05:30 (von Hand) | 46 | 0 | vor der Zielhöhe: alter Protokollwert 170190 |
| 50045443320 | 17.12. 11:46 | 46 | 0 | vor der Zielhöhe: alter Protokollwert 170190 |
| 51061672786 | 22.12. 12:49 | 47 | 3 | nach der Zielhöhe |

**Ablauf in den fünf gleichen Fällen:**
1. Das Skript holt die Peers aus den Seeds, 2 von 4 Seeds sind nicht auflösbar.
2. Es verbindet sich der Reihe nach. 2 oder 3 Peers nehmen an, alle anderen trennen sofort.
3. Aus diesen Peers bestimmt es die Zielhöhe und schließt die Verbindungen wieder.
4. Dann geht es die Liste erneut durch, um den Hauptpeer zu finden. Jetzt lehnen auch die 2 oder 3 Peers ab, die eben noch angenommen hatten.
5. Die Liste ist leer, das Skript endet mit „kein peer mehr erreichbar oder zu viele peer-fehler“, Exit 1, und der Lauf wird rot.

**Gegenprobe mit grünen Läufen (19.12., 20.12., 21.12.):** Dort gelang der zweite Handschlag mit einem der Peers aus der Zielhöhen-Runde. Es hängt also an Glück und am Zeitabstand, ob ein Peer die erneute Verbindung annimmt. Das passt zu „mehrmals im Dezember“ ohne Muster nach Uhrzeit.

**Zur Einordnung:**
- In den Logs stehen nur die Software der Peers (Zebra 7.x/8.0.x, Zakura 1.9.x/1.10.x) und die Fehlerart.
- Ich habe keine Adresse, keine IP und keinen Hostnamen übernommen.
- Die ConnectionError-Zeilen zeigen keinen Text. `ConnectionError` ist eine Unterklasse von `OSError`, und der Text von OSError wird absichtlich nicht geloggt. Das bleibt so.

## 2. Ursache behoben, mit Testfall

**`scripts/zcash/zcash_koepfe.py`:**
- Die Verbindungen aus der Zielhöhen-Runde bleiben offen. Der Hauptpeer und die Gegenproben nehmen zuerst einen offenen Peer, erst dann neue Adressen. Kein Peer muss ein zweites Mal den Handschlag annehmen.
- Wartende offene Verbindungen werden gepflegt: anstehende Nachrichten ohne Warten lesen, ping mit pong beantworten. So trennt ein Peer sie nicht wegen Stille. Hat ein Peer trotzdem getrennt, wird er übersprungen.
- Neue Exit-Codes:
  - 75: Peers fehlen oder brechen ab, wiederholen erlaubt.
  - 65: Kette bricht, Arbeitsnachweis fehlt oder Checkpoint passt nicht, nie wiederholen.
- Prüfungen, Rechenweg und Ausgabe-Dateien sind unverändert.
- Die anderen Aufrufer laufen ohne Änderung weiter: Zuhörer, Testnet-Stall, Wache. Sie werten nur „Exit ungleich 0“ aus oder benutzen `verbinden`, `Peer` und `peers_finden`, deren Aufruf gleich bleibt.

**`scripts/zcash/zcash_koepfe_test.py`:** neu, 6 Fälle, ohne Netz, mit nachgebauten Peers.
1. Der Dezember-Fehler: 45 Adressen, 3 Peers nehmen an, jeder lehnt einen zweiten Handschlag ab. Der Abruf muss gelingen, mit Gegenprobe, und kein Peer bekommt einen zweiten Handschlag.
   - **Gegen die alte Fassung von main** endet derselbe Fall mit „kein peer mehr erreichbar oder zu viele peer-fehler“, wie in den Logs. Der Fehler ist damit nachgestellt.
   - **Mit der neuen Fassung** besteht der Fall.
2. Ein offener Peer hat zwischendurch getrennt: Er wird übersprungen, der Abruf gelingt.
3. Keine Peers: Exit 75.
4. Kette bricht: Exit 65.
5. Arbeitsnachweis fehlt: Exit 65.
6. Checkpoint passt nicht: Exit 65.

`python3 scripts/zcash/zcash_koepfe_test.py`: 6 Tests, OK. Der Wache-Selbsttest ist ebenfalls grün.

## 3. Wiederholen

Schritt „koepfe holen“ in `zcash-mainnet.yml`:
- **Ablauf:** bis zu drei Versuche. Zwischen dem ersten und dem zweiten Versuch 5 Minuten Pause, zwischen dem zweiten und dem dritten 15 Minuten.
- **Neue Peers:** Jeder Versuch ist ein neuer Prozess. Er löst die Seeds neu auf und mischt die Peer-Liste neu.
- **Wann wiederholt wird:** nur bei Exit 75, also wenn Peers fehlen oder abbrechen.
- **Wann nicht:** Bei Exit 65 (Kette, Arbeitsnachweis, Checkpoint) und bei jedem anderen Code wird nicht wiederholt, der Lauf bleibt rot.
- **Ergebnis bei Erfolg:** Dateien schreibt das Skript erst nach einem vollständigen Abruf. Ein abgebrochener Versuch hinterlässt also nichts.
- **Zeit:** Im schlechtesten Fall rund 25 Minuten für die drei Versuche. Das Job-Limit bleibt bei 60 Minuten.
- **Lokal nachgestellt** mit einem Platzhalter für das Skript:

  | Exit-Folge | Versuche | Ende |
  |---|---|---|
  | 0 | 1 | grün |
  | 75, 0 | 2 | grün |
  | 75, 75, 0 | 3 | grün |
  | 75, 75, 75 | 3 | rot, Exit 75 |
  | 65 | 1 | rot, Exit 65 |
  | 75, 65 | 2 | rot, Exit 65 |
  | 1 | 1 | rot, Exit 1 |

## 4. Zweiter Start am Abend

- **Zeit:** neue Zeile `cron: "47 17 * * *"`, also 18:47 Berlin.
- **Neuer erster Schritt „stand fuer heute pruefen“:** Trägt `koepfe-meta.json` auf `messung/zcash-mainnet` schon ein Abrufdatum von heute (UTC), endet der Abend-Start grün, ohne etwas zu tun.
- **Morgen-Start und Starts von Hand** laufen immer, wie bisher.
- **Verspätung:** Geplante Läufe kommen in diesem Konto oft Stunden zu spät, der Morgen-Start zuletzt zwischen 10:52 und 13:14 UTC. Fällt der Abend-Start nach Mitternacht UTC, prüft er den neuen Tag. Dann holt er den Stand des neuen Tages früh, und der Morgen-Start läuft trotzdem.
- **Nur ein Lauf zur Zeit:** Die bestehende concurrency-Gruppe sorgt dafür.

## 5. Meldung nach #ops-log

- **Muster:** Ein neuer letzter Schritt „ohne stand nach ops-log“ wie der letzte Schritt in `kcc20-zaehlung.yml`.
- **Wann er läuft:** nur beim Abend-Start, mit `if: always()`.
- **Wann eine Meldung rausgeht:** wenn danach `koepfe-meta.json` kein Abrufdatum von heute trägt oder der Commit gescheitert ist.
- **Inhalt der Meldung:** Tag, Ergebnis von „koepfe holen“ und „committen“, Datum des letzten Stands und der Link zum Lauf.
- **Secret und Eingaben:** Das Secret `DISCORD_WEBHOOK_LOG` steht nur in diesem Schritt, alle Eingaben kommen über env. Gesendet wird über `scripts/ops_melden.py`.
- **Fehler beim Senden:** Der Schritt hat `continue-on-error`, und das Skript endet immer mit 0. Ein Fehler beim Senden ändert das Ergebnis des Laufs also nicht.
- **Lokal nachgestellt:**

  | Fall | Meldung |
  |---|---|
  | Stand von heute, Commit ok | keine |
  | Stand von heute, Commit gescheitert | ja |
  | Stand von gestern, Schritte übersprungen | ja |
  | Abend-Start übersprungen, weil der Stand da ist | keine |

## Probe auf dem echten Netz

Lauf 51130578618 lief am 22.12. um 18:02 UTC per workflow_dispatch auf dem PR-Branch (Kopf `5ef2b1de`). Workflow und Zählweise sind die aus dem PR, der Meldeschritt lief nicht, also wurde kein Secret benutzt. Der Lauf ist grün.

**Ablauf:**
1. 47 Peer-Adressen, 4 Peers nehmen an.
2. Zielhöhe 3.704.411 aus 4 Peers.
3. Der Hauptpeer ist einer der schon offenen Peers. Es gab keinen neuen Handschlag und keinen Peer-Wechsel.
4. Spitze 3.704.413, 214.697 Köpfe, kein neuer Versuch nötig.
5. Gegenproben über die offenen Verbindungen: Zakura 1.10.0 500/500 gleich, Zebra 8.0.0 500/500 gleich.

**Daten:** Die Köpfe und der Tagesstand dieses Laufs liegen auf `messung/zcash-mainnet`, wie bei jedem Tageslauf. Für heute gibt es damit drei grüne Läufe: zwei von Hand auf main um 17:54 und 17:55 UTC, gestartet aus dem Konto (nicht von mir), und diese Probe.

**Was die Probe nicht zeigt:** Ein einzelner grüner Lauf beweist noch nicht, dass der Fehler weg ist; er trat im Dezember etwa jeden vierten bis fünften Tag auf. Der Testfall stellt genau diese Lage nach. Wie oft es auf dem echten Netz noch rot wird, zeigen die nächsten Wochen bis zum 16.1. Ich schaue am 28.12., 4.1. und 11.1. sowieso nach (Prüftermine aus dem NU8-Auftrag).

## 6. BCH Chipnet: gleiche Schwäche? (nur Bericht, nichts geändert)

`bch-chipnet-lauscher.yml` ruft nach jedem Zuhörer-Lauf `scripts/bch/chipnet_koepfe.py` auf (Schritt „kette danach abrufen“).

**Gleiche Schwäche im Code: ja.**
- `chipnet_koepfe.py` hat denselben Aufbau: Verbindungen der Zielhöhen-Runde schließen, Liste neu durchgehen.
- Es gibt kein Wiederholen.
- Jeder Fehler endet mit Exit 1, ohne Unterschied zwischen Peer-Mangel und falscher Kette.

**Im Betrieb bisher ohne Folgen:**
- Im Dezember sind alle 96 Chipnet-Läufe grün.
- In 12 Stichproben (jeder achte Lauf seit 1.12.):
  - 13 bis 16 Peer-Adressen
  - 0 abgelehnte Verbindungen
  - in jedem Lauf 4 Peers für die Zielhöhe
  - höchstens ein Peer-Wechsel
- Die Chipnet-Peers (Bitcoin Cash Node) nehmen den zweiten Handschlag an, die Zcash-Peers nicht.

**Folgen eines Abbruchs dort:** Die Rohdaten des Zuhörers sind dann schon gesichert (Schritt „rohdaten committen“ kommt vorher). Es fiele die Auswertung dieses Laufs aus, und die nächste Auswertung über alle Läufe holt sie nach. Der Start des Folgelaufs ist davon nicht betroffen.

**Vorschlag, noch nicht umgesetzt:** dieselbe Änderung (offene Verbindungen weiterbenutzen, Exit 75/65) in `chipnet_koepfe.py`, wenn du willst. Das wäre ein eigener PR, mit Workflow-Änderung nur, wenn dort auch wiederholt werden soll.

## PR-Nummern

- #396: PR an main, Branch `fix/zcash-tageslauf`
- #386 (Protokollversion 170210), Ursache der beiden roten Läufe vom 17.12.

## Offene Fragen an Ben

1. **Lesart der Wartezeiten:** Ich habe „nach fünf und nach fünfzehn Minuten“ als Pausen von 5 und dann 15 Minuten umgesetzt, also Versuche bei etwa +2, +7 und +24 Minuten. Soll der dritte Versuch stattdessen 15 Minuten nach dem ersten kommen?
2. **Chipnet:** Soll `chipnet_koepfe.py` dieselbe Änderung bekommen (eigener PR)?
3. **Checkpoints:** Holt `zcash_koepfe.py` die Checkpoint-Liste von GitHub nicht, endet es weiter mit Exit 1, ohne Wiederholen, weil das kein Peer-Problem ist. In keinem Dezember-Lauf ist das passiert. Soll das auch wiederholt werden?

## Was Ben tun muss

- Den PR prüfen und mergen (Workflow-Datei).
- Die Fragen beantworten, wenn es eilt, Frage 1 zuerst.

## Nach dem Merge

**Merge:** #396, Merge-Commit `f795e08d`, am 22.12.2026 um 18:55:09 UTC, gemergt von Ben.

**Entscheidungen Ben, 22.12.:**
1. **Wartezeiten:** bleiben bei 5 und dann 15 Minuten Pause.
2. **`chipnet_koepfe.py`:** bleibt unverändert. Wird dort ein Lauf wegen Peer-Mangel rot, übernehme ich dieselbe Änderung in einem eigenen PR.
3. **Checkpoint-Liste:** Ihr Abruf bleibt ohne Wiederholen. Der zweite Start am Abend fängt das ab.

**Prüftermine:** Am 28.12., 4.1. und 11.1. kommt hier je ein Abschnitt dazu, wie viele Tagesläufe seit dem Merge rot waren und mit welchem Exit-Code. Dazu ein Blick auf rote Chipnet-Läufe.

## Tagesläufe seit dem Merge, Stand 28.12.

Erfasst ist der Zeitraum vom Merge von #396 (22.12.2026 18:55:09 UTC) bis 28.12.2026 15:00 UTC, gelesen über die Actions-API und die Job-Logs.

**Ergebnis:**
- **Läufe von `zcash-mainnet.yml`:** 12 insgesamt.
  - 6 Morgen-Starts (cron 05:23 UTC), gestartet zwischen 11:46 und 14:34 UTC
  - 5 Abend-Starts (cron 17:47 UTC), gestartet zwischen 21:06 und 22:15 UTC
  - 1 Start von Hand am 24.12. um 08:12 UTC, für die Zählung NU8 nach 7 Tagen
- **Grün:** 12. **Rot:** 0, also kein Lauf mit Exit 75, 65 oder 1.
- **Neue Versuche:** In keinem Lauf wurde wiederholt, jeder Abruf gelang beim ersten Versuch. Es gab keinen Peer-Wechsel.
- **Abend-Starts:** 5 von 5 übersprungen, weil der Stand des Tages schon da war. Gelaufen ist keiner.
- **UTC-Tage ohne Stand:** keiner. 23., 24., 25., 26., 27. und 28.12. haben je einen Stand, der 24.12. zwei.
- **Meldungen nach #ops-log:** 0. Der Meldeschritt lief bei allen 5 Abend-Starts und meldete jedes Mal „stand ist da, keine meldung“.

| Lauf | Start (UTC) | Art | Köpfe holen | Abruf (UTC) |
|---|---|---|---|---|
| 51332304515 | 23.12. 12:28 | Morgen | grün, 1. Versuch | 23.12. 12:30:00 |
| 51451039111 | 23.12. 22:15 | Abend | übersprungen | - |
| 51543031635 | 24.12. 08:12 | von Hand | grün, 1. Versuch | 24.12. 08:16:43 |
| 51586442669 | 24.12. 12:36 | Morgen | grün, 1. Versuch | 24.12. 12:39:10 |
| 51676365723 | 24.12. 22:13 | Abend | übersprungen | - |
| 51784495346 | 25.12. 12:23 | Morgen | grün, 1. Versuch | 25.12. 12:27:49 |
| 51855755812 | 25.12. 22:13 | Abend | übersprungen | - |
| 51943193144 | 26.12. 11:46 | Morgen | grün, 1. Versuch | 26.12. 11:51:23 |
| 52008632164 | 26.12. 21:06 | Abend | übersprungen | - |
| 52104581816 | 27.12. 11:54 | Morgen | grün, 1. Versuch | 27.12. 11:59:44 |
| 52175066927 | 27.12. 21:35 | Abend | übersprungen | - |
| 52316353193 | 28.12. 14:34 | Morgen | grün, 1. Versuch | 28.12. 14:44:45 |

**Einordnung:** Sechs Tage ohne roten Lauf sind noch kein Beweis. Im Dezember kam der Fehler etwa jeden vierten bis fünften Tag, rund 1 zu 4 je Lauf. Bei dieser Rate wären 6 grüne Morgen-Läufe hintereinander mit etwa 18 % Wahrscheinlichkeit auch ohne Fix zu erwarten (computed, 0,75^6). Die nächsten Stände folgen am 4.1. und 11.1.

**BCH Chipnet (`bch-chipnet-lauscher.yml`) seit 22.12.:** 29 Läufe grün, 1 lief beim Lesen noch, keiner rot. Damit gibt es keinen Anlass für den Chipnet-PR, und `chipnet_koepfe.py` bleibt unverändert.

**NU8-Bericht:** Kein Tag fehlt, darum gibt es keinen Eintrag in `ablage/2027-01-16-nu8-30-tage.md`.
