FÜR DAS FENSTER

# Abschlussbericht 14.12.2026 · Erklärer Do 17.12. (Entity X), neue Lage Ledger

## Head und Branch

| Repo | Branch | Head |
| --- | --- | --- |
| pulse-studio | `review/erklaerer-2026-12-17-entityx` | `98ad6d4` |

Gepusht, Ben mergt. Fassung für Bens Aufnahme bis Mi.

## Ergebnis

- **Block 1** nennt den Post des offiziellen Kaspa-Kontos vom 12.12. einmal, mit „source kaspa on x": Eine Nachricht auf der Kette schreibt die Bewegung einer Ledger-Sicherheitslücke zu, Kaspa hat das nicht bestätigt, das Protokoll ist nicht betroffen. Danach: „Our part is the path, and we counted it."
- **Block 5** ergänzt: „A message on chain is a claim, not a proof." und „Our tracker does not read such messages."
- **„Who controls it, the chain does not say."** steht unverändert in Block 6.
- **Beschreibung:** neuer Absatz „What Kaspa said" mit dem Post vom 12.12. und dem Ledger-Sicherheitsupdate vom 11.12., beides mit „source kaspa on x" und dem Hinweis, dass wir die Nachricht nicht selbst gelesen haben. Discord: ein Satz dazu. Telegram, Pin und X-Teaser unverändert. Kein Link auf den Post in den veröffentlichten Texten (nur Links aus kanal-links.md).
- **Kein Name** eines Besitzers, Retters, Pools oder einer Börse, keine Aussage zu Schuld oder Absicht. Die Äußerungen Beteiligter vom 14.12. stehen nicht im Paket.
- **Payload-Prüfung:** In unseren Dateien nicht möglich. Weder die Abgangsdatei noch der Heartbeat-Bericht vom 12.12. noch die Tracker-Prüfung speichern Transaktionsnachrichten. Die öffentliche Schnittstelle ist aus dieser Sitzung nicht erreichbar. Das Skript sagt deshalb weder, dass eine Nachricht existiert, noch wann.
- **vidIQ `kaspa ledger`:** unter 750 Suchen, Konkurrenz 13 (`kaspa whale`: unter 750, Konkurrenz 23). Verwandt `kaspa ledger update` und `ledger kaspa app`, beide unter 750. Die Werte dürften dem Ereignis hinterherhinken. 5 Credits, Guthaben danach 772.
- **Vorschlag Ledger-Titel** für den Titel-Test: „Kaspa Ledger Flaw Claim: We Followed 1.59 Billion KAS" (53 Zeichen). Er sagt „Claim" und nennt keinen Besitzer. Der Haupttitel bleibt wie geliefert.
- **Umfang:** 812 Wörter, gerechnet etwa 5:06. Die längste Szene dauert 14,7 Sekunden (unter der 20-Sekunden-Regel); die Karte in Block 5 ist dafür geteilt.
- **Wachen:** pruefung.py 0 Befunde, uploadpaket_wache sauber, Preis-Wache, Adress-Check und Secret-Scan ohne Fund. text_wache meldet nur das gesprochene „percent" in Block 4.

## Offene Fragen

1. Soll der Ledger-Titel in den Titel-Test, oder der bisherige Kandidat C bleiben? Studio testet höchstens drei Titel.
2. Wer die Nachricht auf der Kette selbst prüfen will, braucht den Zugriff auf eine öffentliche Kaspa-Schnittstelle. Der ist in dieser Sitzung nicht freigegeben.
3. Die Ablage-Branches werden in kaspa-pulse von einem Automerge-Bot nach main übernommen und danach gelöscht. Ich pushe nur auf `claude/ablage-erklaerer-und-weekly-render`.
4. Mittwochs-Short-Reward-Formen auf `review/erklaerer-2026-12-17` (Frage vom 13.12.) sind weiter unbeantwortet.
