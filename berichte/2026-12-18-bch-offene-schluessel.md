# BCH, offene Schlüssel (Auftrag vom 11.12.2026, Frist Fr 18.12. 12:00 Berlin)

**Kopf:**
- **Ergebnis der Machbarkeit (Schritt 1): nicht in einem Arbeitstag machbar.** Ich habe nach Schritt 1 aufgehört, wie verlangt. Gezählt ist nichts, und es gibt keine Zahl.
- **Grund:** Unser BCHN auf c2 ist geprunt und hat keinen Transaktionsindex. Damit fehlt die Auskunft, von welchen Adressen schon einmal ausgegeben wurde. Diese Auskunft braucht alle Eingaben seit dem Genesis-Block, also rund 250 GB Blöcke, die der Knoten gelöscht hat. Den UTXO-Bestand an einer Höhe gibt BCHN ebenfalls nicht als Liste heraus.
- **Was in einem Tag ginge:** nur Gruppe (a), die Ausgaben direkt an einen öffentlichen Schlüssel (P2PK). Das braucht einen Lauf auf c2, den nur du starten kannst. Das wäre eine Untergrenze, nicht die gefragte Zahl. Entscheidung bei dir (Frage 1).
- **Geliefert:** die Definition, die Gegenprobe zu Glassnode, die Grenzen und was fehlt, je mit Aufwand. Kein Code, keine Rohdaten.
- **PR:** #379.

<!-- discord -->
BCH offene Schlüssel, Schritt 1 Machbarkeit. Nicht in einem Tag machbar, daher keine Zahl. Unser BCHN ist geprunt und ohne Transaktionsindex, die Auskunft über Adressen mit früherer Ausgabe braucht alle Eingaben seit Genesis, rund 250 GB Blöcke. In einem Tag ginge nur der P2PK Teil als Untergrenze, mit einem Lauf auf c2 durch Ben. Definition, Gegenprobe zu Glassnode und Grenzen stehen im Bericht. Bericht berichte/2026-12-18-bch-offene-schluessel.md
<!-- /discord -->

## Bedarf (aus dem Auftrag, nicht von mir geprüft)

- **Für wen:**
  - Entwickler im BCH-Forum, Faden 2732 (CHIP-2026-12 PQKM), die über den Umstieg auf quantensichere Schlüssel beraten
  - Wallets mit Kundengeld wie Paytaca
- **Beleg laut Auftrag:**
  - In 2732 werden Fristen für ruhende Coins von 12 Monaten bis 3 Jahren besprochen, ohne Zahl zur betroffenen Menge.
  - Für Bitcoin gibt es die Zahl (DefiLlama 34 % am 9.12.2026, gleich der Glassnode-Reihe), für BCH nicht.
- **Zahlungsbereitschaft:** keine belegt.
- **Erfolgsmaß:** Übernahme durch einen Tracker, einen Entwickler oder ein Wallet bis So 28.2.2027.

## Schritt 1, Machbarkeit (etwa 45 min)

**Was die Frage braucht:**
1. Alle unverbrauchten Ausgaben (UTXO) an einer festen Höhe, mit Betrag, Skript und Alter.
2. Für jedes P2PKH- und P2SH-Skript im UTXO-Bestand die Auskunft, ob von genau diesem Skript schon einmal ausgegeben wurde. Nur dann ist der Schlüssel oder das Skript in der Kette sichtbar. Dazu muss man jede Eingabe der Kette lesen, von Genesis an, auch die gemeinsame Geschichte mit Bitcoin bis Höhe 478558.

**Was wir haben:**

| Baustein | Stand | Reicht? |
|---|---|---|
| BCHN auf c2 (`deploy/c2/bchn/`) | voll validierend, aber `prune=4000`, also nur etwa 4 GB jüngste Blöcke. Kein `txindex` (geht mit Pruning nicht), kein Adressindex (hat BCHN nicht). `dbcache=300`, höchstens 1,2 GB RAM, 1 Kern, 38 GB Platte. | Für Punkt 1 teilweise, für Punkt 2 nein |
| `gettxoutsetinfo` (BCHN) | liefert Summe und Zahl der UTXO an der Spitze, ohne Typen. Für eine frühere Höhe braucht es `coinstatsindex`, den wir nicht haben. | Nur der Nenner (Menge im Umlauf), und nur an der Spitze |
| `dumptxoutset` | gibt es in BCHN nicht. Geprüft in `src/rpc/blockchain.cpp` auf master, gelesen am 11.12.2026: Die Liste der RPC-Befehle enthält ihn nicht. | Nein |
| `scantxoutset` | sucht nur nach vorgegebenen Skripten oder Schlüsseln, nicht nach allen eines Typs | Nein |
| Header-Client und Blockleser (`scripts/bch/coinbase_kennung.py`) | holen Köpfe und einzelne ganze Blöcke über P2P, auf GitHub-Runnern | Bausteine für einen Scan, aber kein UTXO-Bestand und keine Historie |
| Vorhandene Daten im Repo | Köpfe ab Höhe 951146 und Coinbase-Kennungen von 30 Tagen | Nein |

**Was fehlt, mit Aufwand:**

1. **UTXO-Bestand als Liste.**
   - **Weg:** die Chainstate-Datenbank (LevelDB) des Knotens direkt lesen, bei angehaltenem Knoten oder an einer Kopie.
   - **Dafür nötig:**
     - ein eigener Decoder für das Coin-Format von BCHN, mit komprimierten Beträgen und Skripten sowie den CashTokens-Feldern
     - das Paket `python3-plyvel` auf c2
     - ein Lauf auf c2
   - **Aufwand:** etwa ein halber bis ein Tag Bau, dazu ein Lauf auf c2 durch dich.
   - **Ergebnis allein:** Gruppe (a) P2PK, die nicht zugeordneten Typen und das Alter. Ohne Punkt 2 nicht die gefragte Zahl.
2. **Historie aller Eingaben**, die Hauptlücke. Wege:
   - **(i) Ungeprunter Knoten:** ein BCHN auf einem Server mit mindestens etwa 300 GB Platte, dann die Blockdateien einmal lesen.
     - Neue Infrastruktur mit Monatskosten.
     - Die Synchronisation dauert nach unserer Schätzung vom 13.11. Tage.
   - **(ii) Streaming-Scan über P2P auf GitHub-Runnern:** rund 250 GB, verteilt auf mehrere verkettete Läufe zu höchstens 6 h, mit Zwischenstand.
     - Der Zwischenstand und die UTXO-Liste enthielten Adressen. Sie dürften nicht ins öffentliche Repo und auch nicht in öffentlich ladbare Artefakte. Dafür fehlt ein privater Ablageort.
     - Aufwand: mehrere Tage.
   - **(iii) Fremder Indexer oder fremde API** (Fulcrum, Chaingraph, Explorer): wäre „source“, nicht „counted“. Das widerspricht dem Zweck einer eigenen Zahl.

Weil Punkt 2 neue Infrastruktur oder mehrere Tage braucht, habe ich nichts gebaut.

## Schritt 2, Definition (offen hingeschrieben, noch nicht angewandt)

**Grundbegriffe:**
- **Feste Höhe H:** Höhe und Hash des Blocks, an dem gezählt wird.
- **Grundgesamtheit:** alle UTXO an H, also die Menge im Umlauf = `total_amount` aus `gettxoutsetinfo` an H.
- **Reihenfolge:** Jede Ausgabe kommt in genau eine Zeile. Es gilt die erste passende Regel in dieser Reihenfolge.

| Zeile | Regel |
|---|---|
| (a) P2PK | Skript `<pubkey> OP_CHECKSIG`, Schlüssel komprimiert oder nicht. Der Schlüssel steht im Skript selbst. |
| (b1) P2PKH, schon ausgegeben | Skript P2PKH, und bis einschließlich H gibt es mindestens eine Eingabe, die ein Coin mit genau diesem Skript ausgibt. Dabei wird der Schlüssel sichtbar. |
| (b2) P2SH, schon ausgegeben | Skript P2SH (auch P2SH32), und bis H gibt es eine Eingabe, die ein Coin mit genau diesem Skript ausgibt. Dabei wird das Redeem-Skript mit seinen Schlüsseln sichtbar. |
| nicht zugeordnet: nacktes Multisig | `OP_m <pubkeys> OP_n OP_CHECKMULTISIG` im Ausgabeskript. Die Schlüssel stehen offen da, getrennt geführt wie verlangt. |
| nicht zugeordnet: Token-Ausgaben | Ausgaben mit CashTokens-Präfix. Betrag in BCH mitzählen, die Tokens selbst nicht. Die Zuordnung zu (a), (b1), (b2) oder „nicht offen“ zusätzlich als Unterzeile ausweisen. |
| nicht zugeordnet: nicht standardisiert | jedes andere Skript |
| nicht offen | P2PKH und P2SH ohne frühere Ausgabe |
| unbrauchbar | OP_RETURN und nachweislich unausgebbare Skripte. Sie sind nicht im UTXO-Bestand von BCHN und damit nicht im Nenner. Getrennt nennen, falls `gettxoutsetinfo` sie ausweist. |

**Ausgabe je Zeile:**
- BCH
- Anteil an der Menge im Umlauf an H
- Zahl der Ausgaben

**Alter (Schritt 4):**
- Alter = Zeit von H minus Blockzeit der Höhe, in der die Ausgabe entstand.
- Klassen: jünger als 12 Monate, 12 Monate bis 3 Jahre, älter als 3 Jahre.

**Bewusst nicht in der Definition:**
- Wem Coins gehören, also keine Trennung nach Satoshi, Börsen oder Pools.
- Schlüssel, die außerhalb der Kette bekannt sind, zum Beispiel aus Wallet-Exporten oder signierten Nachrichten.
- Gleiche Schlüssel hinter verschiedenen Skripttypen: Ein P2PKH-Coin, dessen Schlüssel nur über ein P2PK-Skript oder in einem Multisig sichtbar wurde, bleibt in (b1) „nicht offen“. Das wäre ein Abgleich über Schlüssel statt über Skripte und gehört in eine spätere Stufe (Frage 3).

## Schritt 5, Gegenprobe zur Glassnode-Reihe „Bitcoin Exposed Supply“

**Stand 9.12.2026 laut Auftrag, source:**

| Gruppe | Anteil |
|---|---|
| Taproot | 0,93 % |
| P2PK Satoshi | 5,447 % |
| P2PK Other | 2,975 % |
| Address Reuse Exchanges | 10,774 % |
| Other | 13,862 % |
| **Summe** | **33,988 %** |

Die Summe passt zu den 34 % bei DefiLlama.

**Glassnode-Methode** laut eigener Beschreibung in Glassnode Studio und Glassnode Research, gelesen am 11.12.2026, source:
- Die Gruppen schließen sich aus, werden in fester Reihenfolge vergeben und ergeben zusammen die ganze Menge.
- Offen heißt, dass der Schlüssel schon in der Kette steht, durch den Ausgabetyp (P2PK, Taproot) oder weil von der Adresse schon ausgegeben wurde.
- Börsen und Satoshi kommen aus Glassnodes Zuordnung von Adressen zu Akteuren.

**Zwei Sätze zum Zuschnitt:**
1. **Gleich:** Wie Glassnode zählen wir P2PK als offen durch den Typ und P2PKH/P2SH als offen nach einer früheren Ausgabe, in sich ausschließenden Gruppen mit fester Reihenfolge über die ganze Menge.
2. **Anders:** Wir trennen nicht nach Besitzern (kein „Satoshi“, keine „Exchanges“, keine Zuordnung von Adressen). BCH hat kein Taproot. Nacktes Multisig, Token-Ausgaben und nicht standardisierte Skripte führen wir als eigene Zeile „nicht zugeordnet“, statt sie einer Seite zuzuschlagen. Deshalb ist unsere Summe aus (a), (b1) und (b2) mit Glassnodes Gesamtwert nur ohne diese Zeile vergleichbar.

Bitcoin selbst habe ich nicht nachgezählt.

## Schritt 6, Grenzen (für die spätere Zählung)

- **Untergrenze:** Die Zahl wäre eine Untergrenze für Coins mit sichtbarem Schlüssel.
  - Gezählt würde nur, was in der Kette steht. Schlüssel, die außerhalb bekannt sind, fehlen.
  - Der Abgleich läuft über gleiche Skripte, nicht über gleiche Schlüssel (siehe oben).
  - Die Zeile „nicht zugeordnet“ enthält offene Schlüssel (nacktes Multisig), die nicht in (a) bis (b2) stehen.
- **Was ein Knoten nicht sieht:**
  - Mempool und unbestätigte Ausgaben, die den Schlüssel gleich offenlegen
  - Schlüssel aus abgelehnten oder nie gesendeten Transaktionen
  - wem ein Coin gehört
  - ob ein Schlüssel verloren ist
- **Annahmen:**
  - Gemeinsame Geschichte mit Bitcoin bis Höhe 478558 zählt mit. Eine Ausgabe vor der Abspaltung macht einen Schlüssel auch auf BCH sichtbar.
  - Das Alter misst die Blockzeit des Entstehens, nicht die letzte Bewegung des Besitzers.
- **Zeitbezug:** Eine Zahl an einer Höhe veraltet mit jeder Ausgabe danach. Wiederholen hieße, den Scan fortzuschreiben.

## Rechenweg (geplant, nicht ausgeführt)

1. BCHN an Höhe H anhalten. `getbestblockhash` und `gettxoutsetinfo` notieren, das ergibt Hash und Nenner.
2. Chainstate lesen und je UTXO Typ, Betrag, Entstehungshöhe und, nur intern, einen Hash des Skripts schreiben. Die Summe muss `total_amount` treffen, sonst Abbruch.
3. Alle Blöcke von 0 bis H lesen. Für jede Eingabe, die P2PKH oder P2SH ausgibt, das Skript des ausgegebenen Coins bestimmen und gegen die UTXO-Hashes aus Schritt 2 prüfen.
   - Bei P2PKH ergibt der Hash160 des Schlüssels aus scriptSig das Skript.
   - Bei P2SH ergibt der Hash des letzten Pushes das Skript.
4. Je Zeile summieren, dazu die Altersklassen. Ins Repo kämen nur Summen, nie Adressen oder Skripte.

## Ort der Rohdaten

Es gibt keine. Gezählt ist nichts, und es ist nichts gespeichert. Gelesen habe ich nur öffentliche Quellen und unsere eigenen Dateien:
- `deploy/c2/bchn/README.md` und `bitcoin.conf`
- `berichte/2026-11-13-voll-knoten.md`
- BCHN `src/rpc/blockchain.cpp` (master, 11.12.2026)
- Glassnode-Methodenseiten

## Selbsttests und Scan

Kein neuer Code, also kein neuer Selbsttest. Secret-Scan `--staged` und `--baum` ohne Fund.

## PRs

- **#379:** nur dieser Bericht, von mir nach grünen Checks selbst gemergt (Bericht-Regel).

## Offene Fragen an Ben

1. **Nur Gruppe (a) als Untergrenze?** Soll ich sie in einem Tag bauen (Chainstate-Leser), mit einem Lauf auf c2 durch dich?
   - Das Ergebnis wären P2PK, nacktes Multisig, Tokens und nicht standardisierte Skripte, mit Alter, aber ohne (b1) und (b2).
   - Ich würde es im Forum nicht ohne (b) als Antwort auf die Frage zeigen, weil (b) bei Bitcoin der größere Teil ist.
2. **Die ganze Zahl:** Lohnt sich neue Infrastruktur (ungeprunter Knoten mit rund 300 GB oder privater Speicher für einen mehrtägigen Scan)? Es gibt keine belegte Zahlungsbereitschaft. Wenn ja, schreibe ich Varianten mit Kosten.
3. **Abgleich über Schlüssel statt über Skripte** (ein Schlüssel, der in P2PK oder Multisig sichtbar wurde, macht auch seinen P2PKH-Coin offen): Soll das in eine spätere Stufe? Es kostet zusätzlich Speicher für alle Schlüssel.
4. **Laufzeit von BCHN:** Ist er synchron? Zuletzt weiß ich nur vom Neustart am 21.11.
5. **Offen von früher:** Wer hat s100 abgebrochen? Und kommt der Filter-PR für pulsehawk.io in `bericht_discord.py`?

## Was Ben tun muss

1. Frage 1 und 2 entscheiden. Ohne Antwort bleibt es bei diesem Bericht, und es wird nichts gebaut.
2. Bei Ja zu Frage 1: `sudo ./setup.sh bchn-stand` laufen lassen und mir Höhe und Fortschritt geben, ohne Adressen.
