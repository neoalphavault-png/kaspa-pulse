FÜR DAS FENSTER

Head: 31893c4cc3e6fb7328dd36a554c736fe63c101c9 (pulse-studio, lauf/shorts-w52), dazu d514d61fa885567e36a68f2a75bee0a958b265ad (pulse-studio, lauf/serienname-fr)
Branch: lauf/shorts-w52 und lauf/serienname-fr, beide gepusht, kein PR, Ben merged
Checks:
- Selbsttests Builder, Batch, instagram_reel und paket_wache je 0 falsch (Presets-Pfad wie immer ungeprüft)
- Secret-Scan sauber
- Überlappung 0 Befunde, Kontrast mindestens 5.47:1
- Titel- und Pin-Wache sauber
- paket_wache 8 Blöcke, 0 Mängel

## Ergebnis

Shorts der Woche 52, alle vier gebaut, je YT und IG mit Cover:

| Short | Titel | YT | IG |
| --- | --- | --- | --- |
| Di 22.12. Claim vs. Calculator | Kaspa Unmoved Supply Fell From 53.12% To 45.73% In 2 Weeks | 34.07 s | 33.60 s |
| Mi 23.12. You Asked | Kaspa Addresses With A Whole Coin Rose By 3,902 | 34.67 s | 34.22 s |
| Do 24.12. The Explainer in 30 Seconds | Kaspa Whale Moved 1.59 Billion KAS In 0.84 Seconds | 30.83 s | 30.37 s |
| Fr 25.12. The Number We Counted | Kaspa Rich List, 1,107 Of 10,000 Seats Changed In 11 Weeks | 28.60 s | 28.13 s |

Zeiten: YouTube je 12:00 Berlin, von Hand. Instagram 15:30 nur über den Reel-Takt, der ohne Merge nicht postet.

Hörprüfung:
- Alle vier Aufnahmen folgen dem Skript Wort für Wort.
- Jede Zahl ist in Fensterprüfungen gegen enge Alternativen gehört.
- Di 0:05.6 „fifty three“ ist bestätigt.
- Alle Zahlen sind gegen kaspa-pulse main e341c74 nachgerechnet.

Freitag:
- „Nobody counts this. We do.“ ist herausgeschnitten (Weg A).
- Der Schnitt liegt in der Mitte der Pause vor „Kaspa's“, in der Aufnahme 0:01.66 bis 0:03.27.
- In beiden fertigen mp4 erkennen alle drei Prüffenster „kaspa's top list has ten thousand seats“. Im Stimmenkanal folgen auf 40 ms Stille direkt die Laute von „Kaspa's“, es gibt keinen Rest von „do“.
- Nichts aufgefüllt.

Sekunde 0:
- Jeder Short zeigt ab Bild 0 die Frage und Bewegung: Linie ab Null (Di), laufender Zähler (Mi), wachsender Weg (Do), sich aufbauendes Raster der 10,000 Plätze (Fr).
- Bild 0 und 0.5 s sind aus den fertigen mp4 geprüft.

Weitere Änderungen:
- Der Dienstags-Titel ist nur im Paket und im Manifest geändert, das Video ist unverändert.
- Der Freitag verweist als Ersatz auf MyGZT1BIBsc, weil die ID des Erklärers vom 24.12. noch fehlt.

Serienname:
- Ursache: Die Erklärer-Läufe schreiben kp/shorts/<woche>/bauen.py aus dem jüngsten Generator auf main ab. Auf main stand der alte Name noch, weil die Umbenennung vom 10.12. nur auf den ungemergten Bau-Branches lag.
- Woche 52 ist umbenannt, und ihr Generator bricht beim alten Namen ab.
- Woche 53 lag seit dem 18.12. 11:54 utc schon mit altem Namen und altem Einstieg auf main. Sie ist auf lauf/serienname-fr korrigiert und hat dieselbe Sperre im Generator.
- Keine Workflow-Datei ist geändert.

## Offene Fragen

1. lauf/serienname-fr sollte vor dem Neurechnen der Woche 53 am 21.12. auf main sein. Sonst rechnet die Routine mit dem alten Namen neu. Der Branch enthält keine Aufnahmen und keine Builder und löst kein Reel aus.
2. Woche 53, Freitag: Als Einstieg steht jetzt „Here is a number we counted.“. Bitte vor der Aufnahme bestätigen oder ersetzen.
3. Freitag Woche 52: Liegt die ID des Erklärers vom 24.12. beim Upload vor, kann sie das Related Video ersetzen.
4. Reels: Die Entscheidung fällt am 20.12. Die Reel-Läufe vom 22. bis 25.12. finden das Manifest der Woche 52 auf main, aber keinen Builder und keine Aufnahme. Sie enden nach meinem Stand rot, ohne zu posten. REELS_STOP würde sie leise beenden.
