FÜR DAS FENSTER

# Erklärer Do 17.12. (Entity X): Ledger-Absatz, Pin, Hörprüfung, Render angehalten

- Head: 3381561 (pulse-studio)
- Branch: review/erklaerer-2026-12-17-entityx
- Sprechtext: unverändert gegenüber 98ad6d4, Titel C bleibt
- Länge der Aufnahme, roh vor dem Schnitt: 5:53. Die Blöcke dauern 47.8, 64.0, 58.2, 74.8, 67.4 und 41.2 Sekunden. Nach dem Plan sind 5:06 Sprechzeit vorgesehen.

## Ergebnis

### Beschreibung und Pin (Commit 3381561)
- Neuer Absatz "What Ledger said" nach "What Kaspa said". Er nennt den technischen Bericht vom 15.12.: die Zufallsfunktion in Ledger OS mit Verzerrung, die 6 untersten Bits immer gleich und den zurückrechenbaren privaten Schlüssel. Betroffen ist der Schnorr-Zufalls-Nonce-Modus, die Kaspa-App ist genannt. Wiederherstellungsphrasen sind nicht betroffen. Bekannt seit 10.12., Fix am 11.12. Der Rat lautet: aktualisieren und Mittel umziehen.
- Jede Aussage trägt "source ledger on x" und ist ohne Link. Der Absatz endet mit dem Satz, dass Ledger keine Adresse nennt und keine Verbindung zu Entity X zieht.
- Pin, 175 Zeichen: "kaspa app on a ledger? update the kaspa app and ledger os, source ledger on x of 15 dec 2026. what should we count next? numbers and sources by email https://kaspapulse.com/yt"
- Kein Name eines Besitzers, Retters, Pools oder einer Börse und kein Explorer-Etikett.

### Wachen
- pruefung.py: 0 Befunde
- uploadpaket_wache: sauber
- Preis-Wache: 0 Verstöße
- Dollar-Check in Beschreibung, Pin, X, Telegram, Discord und Sprechtext: sauber. Im internen Rechercheteil von uploadpaket.md stehen nur zitierte Titel fremder Videos, das ist kein veröffentlichter Text.
- Adress-Check: kein Fund
- Secret-Scan: kein Fund

### Hörprüfung (Zwangsausrichtung, freie Erkennung, Zahlen gegen enge Alternativen)
- Die Zwangsausrichtung passt in allen sechs Blöcken, die Wortzahlen stimmen (109, 143, 134, 164, 160, 102). Es gibt keine auffällig kurzen Wörter und keine Lücke über 1.5 Sekunden.
- Freie Erkennung: 54 bis 70 % Treffer, für pocketsphinx üblich. An den Zahlenstellen hört sie Folgendes:
  - "eighty million" in Block 2 bei 43.6 s. Die Lautprüfung widerlegt das: Auf "eight" folgt ein ungelöstes t, direkt danach das m. Ein "-ty" ist dort nicht zu hören. Im Satzzusammenhang gewinnt "eight" in allen Fenstern.
  - "thirty eighth" in Block 4. Die Probe im Zusammenhang ergibt "thirteenth".
- Klar im Satzzusammenhang und gegen die engen Alternativen:
  - one point five nine billion (Block 2 und Block 4)
  - one point five eight billion und one point five three billion
  - seven transactions
  - seven thirty nine
  - six more, four more
  - one hundred ten
  - five hundred eleven
  - one thousand three hundred seventy nine
  - one point nine million
  - seven fifty four, seven fifty seven
  - five point seven one percent
  - five point four seven million
  - top ten thousand
  - sixth, twelfth und thirteenth of december
  - march twenty twenty four
- "zero point eight four seconds" (Block 3, 13.2 bis 15.2 s): Das Modell schwankt zwischen "eight four" und "eighty four". Die Lautfolge zeigt kein i zwischen "eight" und "four", also "eight four". Beide Lesarten ergeben 0.84, der Wert ist richtig.
- UNKLAR: "eighteen minutes" in Block 6 bei 8.8 bis 9.2 s, im Satz "Within eighteen minutes, they sat at the top of our ranking."
  - "eighteen" gewinnt gegen "eighty" in allen fünf Fenstern, aber nur knapp, mit 0.005 Vorsprung. "eight" liegt dagegen klar zurück (0.03 bis 0.05).
  - Die Lautfolge (behauchtes t, kurzes i, Nasal von etwa 120 ms vor dem m) gleicht Bens "-teen" in "thirteenth". Bens "-ty" in "thirty" hat aber auch ein behauchtes t, damit unterscheidet das Merkmal nicht sicher.
  - Nach der Regel ("ist eine Stelle unklar, nicht bauen") ist nichts gebaut.
  - Hörausschnitte liegen in der Sitzung: block6_0006.9-0011.1_eighteen-minutes.m4a, dazu dieselbe Stelle in halbem Tempo und block3_0011.3-0016.1_zero-point-eight-four.m4a.

### Render
Nicht gelaufen, wegen der unklaren Stelle in Block 6. Kontaktbogen, Video, Cover, Titel-Test, Kapitel aus der echten Aufnahme und Untertitel fehlen noch. Alles andere ist vorbereitet. Sobald Ben "eighteen" bestätigt, läuft der Bau mit der vorhandenen Aufnahme.

## Offene Fragen
1. Sagt Ben in Block 6 bei 8.8 s "eighteen"? Wenn ja, baue ich mit dieser Aufnahme. Wenn es "eighty" ist, braucht es diesen einen Satz neu.
2. Untertitel für 0.84: "zero point eight four" laut Skript, auch wenn die Aussprache nach "eighty four" klingen sollte? Mein Vorschlag ist ja, der Wert ist derselbe.
