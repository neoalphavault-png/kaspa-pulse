# KaspaDollar, Spenden nachgezählt zur Stichzeit So 27.12.2026 12:00 UTC

**Ergebnis:** Zur Stichzeit lagen auf der Spendenadresse 5,123,456.13 KAS aus 2,891 Einzahlungen (counted). Von der Adresse ist seit dem ersten Tag nichts abgegangen (counted, bestätigt mit api.kaspa.org als source).

**Die zwei umlaufenden Zahlen:**
- **„1,412 Spenden in der letzten Woche“ (source offizielles Konto):** passt. Die letzten drei Wochen aus ganzen Kalendertagen bis zur Stichzeit ergeben 1,459, 1,438 und 1,352 Einzahlungen (computed), 1,412 liegt dazwischen.
- **„2,831 Einzahlungen insgesamt“:** passt nicht zum Stand vom 27.12. mit 2,891. Diese Zahl wurde im Lauf des 25.12. erreicht.

Zahlen aus unserem eigenen Knoten heißen counted. Aus counted Werten gerechnete Zahlen heißen computed. Fremde Zahlen stehen mit ihrer Quelle da: source kaspadollar.com oder source api.kaspa.org.

**Einzahlung:** eine Transaktion mit mindestens einem Output an die Spendenadresse und ohne Eingang von ihr. Mehrere Outputs derselben Transaktion an die Adresse zählen zusammen als eine Einzahlung, wie im Oktober.

## Schritt 1, geklärt vor dem Zählen

- **a) Abgänge seit dem 28.10.:** keine.
  - **Abgleich mit api.kaspa.org:** Um 08:14:16 UTC meldete api.kaspa.org für die Adresse 2,888 Transaktionen und einen Bestand von 5,122,248.00262793 KAS (source api.kaspa.org). Die Zahl der Transaktionen umfasst dort Ein- und Abgänge.
  - **Eigener Stand zur selben Zeit:** genau 2,888 Einzahlungen, 0 Abgänge und derselbe Bestand auf den Sompi genau (counted).
  - **Eigenes Fenster:** Darin liegt bis 12:00 UTC ebenfalls kein Abgang (counted).
  - **Folge:** Jede Einzahlung liegt noch als Output im UTXO-Bestand, deshalb ist alles unten counted.
- **b) Zahlen nur aus einer fremden Quelle:** keine Beträge und keine Zahl von Einzahlungen. Eine Ausnahme gilt für den Kalendertag älterer Einzahlungen, siehe Schritt 2, Punkt 3.
- **c) Werkzeug:**
  - **Ohne neuen Bau:** Das Werkzeug vom Oktober lief ohne neuen Bau, die Workflows sind unverändert.
  - **Fehler beim Zusammenlegen:** Er ist für einen einzelnen Lauf ohne Belang. Er tritt nur auf, wenn ein früherer Lauf genau dort beginnt, wo der eigene beginnt, und dieser Lauf hatte keinen Vorlauf. Die Artefakte der Oktober-Läufe sind ohnehin nach 30 Tagen abgelaufen.
  - **Kleine Ergänzungen in `scripts/kaspadollar_zaehlung.py`** auf `messung/kaspadollar-spenden` (Commit 60018a91):
    - Abbruch, wenn der Hash der Adresse von dem im Oktober abweicht;
    - der Abgleich mit api.kaspa.org aus a);
    - der Tag älterer Einzahlungen zusätzlich aus der Blockzeit laut api.kaspa.org;
    - der Anteil der zehn größten Einzahlungen;
    - eine Wiederholung bei HTTP 429.
  - **Selbsttest:** 0 Fehler, lokal und im Lauf.
- **Adresse:** gelesen von kaspadollar.com aus dem Feld neben „Copy“. Ihr Hash ist 846e06cf37, derselbe wie in allen Läufen im Oktober.

## Schritt 2, die Zahlen

**Stichzeit:** So 27.12.2026 12:00:00 UTC wie verlangt. Der Lauf ist [52079783516](https://github.com/neoalphavault-png/kaspa-pulse/actions/runs/52079783516) mit rusty-kaspa v2.1.0.

| | Wert | Art |
|---|---|---|
| 1. Bestand der Adresse zur Stichzeit | 5,123,456.12632092 KAS | counted |
| 1. Abgänge, Zahl und Summe | 0, 0 KAS | counted |
| 2. Einzahlungen seit 23.10. | 2,891 | counted |
| 2. Summe der Einzahlungen | 5,123,456.12632092 KAS | counted |
| 4. Median je Einzahlung | 100 KAS | counted |
| 4. Größte Einzahlung | 500,000 KAS, 9.76 % der Summe | counted |
| 4. Zehn größte Einzahlungen | 37.08 % der Summe | counted |
| Ziel laut Seite | 5,000,000 KAS (source kaspadollar.com), erreicht zu 102.47 % | computed |

**Woher die Einzahlungen kommen:**
- **Eigenes Fenster des Knotens:** 25.12. 20:13:22 bis 27.12. 11:59:59 UTC, ohne Lücke und ohne Kettenblock ohne Daten. Darin liegen 65 Einzahlungen.
- **Davor:** 2,826 Einzahlungen. Sie stammen aus dem UTXO-Bestand des eigenen Knotens. Das ist vollständig, weil nie etwas abging.

### 3. Einzahlungen je Tag (UTC)

**Wie die Tage bestimmt sind:**
- **Zahl und Beträge:** immer counted.
- **Kalendertag im eigenen Fenster:** counted, aus der Blockzeit des eigenen Knotens.
- **Kalendertag älterer Einzahlungen:**
  - **Hauptspalte:** Für die Einzahlungen vor dem 25.12. 20:13:22 UTC kennt der eigene Knoten nur den DAA-Score. Ihr Tag kommt deshalb aus der Blockzeit laut api.kaspa.org (source api.kaspa.org).
  - **Zum Vergleich in der CSV:** der Tag aus dem DAA-Score gerechnet (computed).
  - **Warum nicht der DAA-Score:** Über zwei Monate zurückgerechnet, verschiebt der DAA-Score 45 Einzahlungen über eine Mitternacht. Betroffen sind 22 Tage, vor allem im Oktober und November. Ab dem 20.12. sind beide Spalten gleich, nur der 19.12. unterscheidet sich um eine Einzahlung.

| Tag | Einzahlungen | KAS | kumuliert Einzahlungen | kumuliert KAS | Tag laut |
|---|---|---|---|---|---|
| Fr 18.12. | 48 | 114,872.65 | 1,394 | 1,914,113.36 | source api.kaspa.org |
| Sa 19.12. | 52 | 70,840.11 | 1,446 | 1,984,953.47 | source api.kaspa.org |
| So 20.12. | 93 | 222,086.90 | 1,539 | 2,207,040.37 | source api.kaspa.org |
| Mo 21.12. | 132 | 458,484.64 | 1,671 | 2,665,525.01 | source api.kaspa.org |
| Di 22.12. | 217 | 353,837.18 | 1,888 | 3,019,362.20 | source api.kaspa.org |
| Mi 23.12. | 303 | 457,130.17 | 2,191 | 3,476,492.37 | source api.kaspa.org |
| Do 24.12. | 339 | 1,137,785.93 | 2,530 | 4,614,278.30 | source api.kaspa.org |
| Fr 25.12. | 323 | 470,097.41 | 2,853 | 5,084,375.71 | bis 20:13 UTC source api.kaspa.org (296), danach counted (27) |
| Sa 26.12. | 31 | 35,779.03 | 2,884 | 5,120,154.73 | counted |
| So 27.12. bis 12:00 | 7 | 3,301.39 | 2,891 | 5,123,456.13 | counted |

Alle Tage ab 23.10. stehen in `kaspadollar/ergebnis/kaspadollar-tage-2026-12-27.csv`.

**Sieben-Tage-Fenster aus Kalendertagen (computed):**

| sieben Tage | Einzahlungen | KAS |
|---|---|---|
| 15. bis 21.12. | 381 | 1,502,958.29 |
| 16. bis 22.12. | 581 | 1,286,307.34 |
| 17. bis 23.12. | 867 | 1,699,508.25 |
| 18. bis 24.12. | 1,184 | 2,815,037.59 |
| 19. bis 25.12. | 1,459 | 3,170,262.34 |
| 20. bis 26.12. | 1,438 | 3,135,201.26 |
| 21. bis 27.12. 12:00 | 1,352 | 2,916,415.75 |

- **„1,412 in der letzten Woche“:** Kein Fenster aus ganzen Kalendertagen ergibt genau 1,412. Die Zahl liegt zwischen den Wochen bis 25.12. (1,459) und bis 27.12. 12:00 (1,352) und passt damit zu einer Woche, die am 26.12. endet und nicht an Mitternacht beginnt. Genau prüfen ließe sich das nur mit dem Zeitpunkt der Angabe und Zeiten je Einzahlung. Für die Tage vor dem eigenen Fenster liegen hier nur Tagessummen vor.
- **„2,831 Einzahlungen insgesamt“:** Am Ende des 24.12. standen 2,530, am Ende des 25.12. 2,853 Einzahlungen. 2,831 wurde also im Lauf des 25.12. erreicht.
  - **Stand zur Stichzeit:** 2,891. Als Zahl „insgesamt“ ist 2,831 also veraltet.
  - **Outputs statt Transaktionen:** Auch dann käme 2,831 nicht heraus. Um 12:17 UTC lagen 2,903 Outputs auf der Adresse.
- **Ziel erreicht am 25.12.:** Die Summe überschritt 5,000,000 KAS im Lauf des 25.12. (counted).

### 5. Stand der Seite zur selben Minute

| | KAS | Zeit (UTC) |
|---|---|---|
| counted | 5,123,456.12632092 | 12:00:00 |
| source kaspadollar.com | 5,123,456 (102.4 % von 5,000,000) | gelesen 12:00:00.37 |
| Abweichung | 0.13 KAS, also 0.0000025 % | |

Die Seite rundet ab wie im Oktober. Die Adresse neben „Copy“ hatte auch bei dieser Lesung den Hash 846e06cf37.

## Abnahme

- **Einzahlungen minus Abgänge gleich Bestand:** ja, 5,123,456.12632092 minus 0 (counted).
- **Zweitprüfung des UTXO-Bestands:** Der Weg vorwärts vom Pruning-Punkt ist identisch mit dem Rückweg, 0 Fehler.
- **Tage 23. bis 27.10. gegen `kaspadollar-tage-2026-10-28.csv`:** Nach Blockzeit stimmen alle fünf Tage in Zahl und KAS genau überein.

  | Tag | Okt. | jetzt |
  |---|---|---|
  | 23.10. | 22, 16,308.00 | 22, 16,308.00 |
  | 24.10. | 31, 73,804.19 | 31, 73,804.19 |
  | 25.10. | 23, 13,093.86 | 23, 13,093.86 |
  | 26.10. | 26, 19,954.09 | 26, 19,954.09 |
  | 27.10. | 22, 24,108.70 | 22, 24,108.70 |

  Der aus dem DAA-Score gerechnete Tag weicht davon ab, zum Beispiel am 24.10. mit 30 statt 31 Einzahlungen. Deshalb gilt die Spalte nach Blockzeit. Der 28.10. ist nicht vergleichbar, weil die Oktober-Datei dort um 12:00 UTC endet.
- **Selbsttest:** grün, 0 Fehler. Lauf mit Link siehe oben.

## Grenzen eingehalten

- **Nicht geschrieben:** keine Adresse, keine Absenderadresse und keine Transaktionskennung in Bericht, CSV, JSON oder Log. Im Log steht nur der Hash der Adresse.
- **Workflows:** unverändert benutzt. Das Werkzeug bleibt auf `messung/kaspadollar-spenden`.
- **Kein Text für X:** kein Post, keine Grafik, kein Spendenaufruf und keine Wertung des Projekts.
- **Aufwand:** rund 1 Stunde 45 Minuten Arbeit, 0 EUR. Der Lauf selbst dauerte von 08:13 bis 12:25 UTC.
