# Entity X: Zustand „Adresse leer“

Stand Do 24.12.2026. Seit dem Cost-Basis-Lauf von heute 08:15 UTC (b3badad5) widersprach sich kaspapulse.com/entity-x. Die Datei sagt Bestand 0 KAS, 1,669,013,942 KAS in 45 Abflüssen, der letzte am 17.12.2026. Die Textbausteine gingen aber von einem kleinen Abfluss aus.

## 1. Was geändert ist

- **Eigener Zustand „Adresse leer“:** Er gilt bei Bestand 0 oder wenn die Abflüsse mindestens so groß sind wie die gezählten Zuflüsse. Seitenskript (`entity-x.html`) und Stempel (`scripts/entity_x_page.py`) rechnen ihn gleich. Die alten Sätze werden ausgeblendet, die neuen eingeblendet, und beide Texte stehen auch im Quelltext.
- **Zustand mit Bestand:** bleibt wörtlich wie er war.
- **Vorzeichen:** Nie mehr „-0.00%“. Werte zwischen minus 0.005 und 0 erscheinen als „0.00%“, im Seitenskript und im Stempel.
- **Staubgrenze:** Der Satz steht im Abschnitt der Abflüsse, bei den Zahlen. Er erscheint nur, wenn die Abflüsse über den gezählten Einzahlungen liegen.
- **Selbsttests:** 82 statt 58 Fälle. Neu sind beide Zustände, das Vorzeichen, die Kopf-Wache im leeren Zustand und das Hin- und Zurückstempeln.
- **Prüfung im Browser:** Neu ist ein vierter Abgleich, der jeweils den anderen Zustand rechnet, mit der echten Datei also den mit Bestand. Alle vier Abgleiche sind grün, 25 Stellen und 45 Tabellenzeilen zeichengleich zum Browser. Die Kopf-Wache sucht 91 Werte und findet keinen.
- **Keine Workflow-Datei geändert.** Den Workflow „entity x cost basis“ starte ich nach dem Merge nicht, das macht Ben.

## 2. Die drei Stellen, vorher und nachher

**Stelle 1, „What the on-chain record shows“, zweiter Punkt**

Vorher:
> It is still a small number, 100.00% of everything the address ever received, against -0.00% still sitting there.

Nachher:
> Counted by Kaspa Pulse, everything the address ever received had left it by 17 Dec 2026, the date of the latest outflow, and its balance in our count of 24 Dec 2026 is 0 KAS.

**Stelle 2, Kostenbasis**

Vorher, in der Box:
> — what the same coins are worth at the latest price
> — unrealized

Vorher, darunter:
> Read that bottom row again. This wallet put a nine figure sum into this position and kept depositing right through the drawdown. The latest deposit in our count landed on 17 Dec 2026. Whatever it is, it is not trading.

Nachher, in der Box statt der zwei Wertzeilen:
> No balance is left to value, our count of 24 Dec 2026 shows 0 KAS.

Nachher, darunter:
> Counted by Kaspa Pulse, 361 deposits came in between 6 Mar 2024 and 17 Dec 2026, worth $139.6M at the prices of each day. 45 outflows went out, the latest on 17 Dec 2026. The chain does not show whether a transfer went to an exchange or to another address.

**Stelle 3, Abflüsse**

Vorher:
> Keep the scale in mind before anyone turns this into a headline. It is 100.00% of everything the address ever received. The other -0.00% is still there, and the latest deposit in our count landed on 17 Dec 2026. And crucially, the chain does not tell us where these coins went next. …

Nachher:
> These 45 outflows cover everything the address ever received, counted by Kaspa Pulse up to 24 Dec 2026. 422 transactions below the dust limit, about 138 KAS net together, do not count as deposits, which is why the outflows are larger than the counted deposits by about that amount. The latest deposit in our count landed on 17 Dec 2026. And crucially, the chain does not tell us where these coins went next. …

## 3. Herkunft der Zahlen

Alle Zahlen kommen aus `data/entity-x-costbasis.json`, Stand des Laufs vom 24.12.2026.
- **Bestand:** `balance_kas`
- **Abflüsse:** `outflow_kas`, `outflow_count`, `last_outflow`
- **Einzahlungen:** `deposits`, `first_deposit`, `last_deposit`
- **Wert zu Tagespreisen:** `usd_invested`
- **Staub:** `dust_transactions`, `dust_kas`
- **Datum der Zählung:** `generated_at`

Ohne `generated_at` lehnt der Stempel eine leere Adresse ab, damit kein Satz ohne Datum erscheint.

## 4. Nach dem Merge

Die Seite im PR ist schon mit der Datei vom 24.12. gestempelt. Sobald Cloudflare den Merge ausliefert, stehen die neuen Sätze auf kaspapulse.com/entity-x. Abnahme auf der echten URL, 24.12.2026 kurz nach 17:30 UTC, im Browser geladen:
- **Neue Sätze sichtbar:** Alle vier stehen auf der Seite, die alten Sätze und die zwei Wertzeilen sind ausgeblendet.
- **Kein Rest der alten Sätze:** Im sichtbaren Text steht weder „-0.00%“ noch „small number“ noch „not trading“.

Selbst-Merge #408, Merge-Commit 53f87353. Den Workflow „entity x cost basis“ habe ich nicht gestartet.

## 5. Nebenbei im PR

Der Check „pruefen“ (`seo_seiten.py --pruefen`) war schon auf main rot, weil der Seitenstand von kaspa-mining.html und kaspa-tvl.html nicht nachgezogen war. Der PR zieht ihn für diese zwei Seiten und für entity-x.html nach. Das sind nur `dateModified`, die Zeile „page last updated“ und `data/seiten-stand.json`, kein sichtbarer Inhalt dieser zwei Seiten.
