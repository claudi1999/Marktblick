---
description: Komplette Auswertung - PDFs lesen, Zahlen und Segmente extrahieren, Charts, Dashboard und Value-Analyse erstellen
argument-hint: <TICKER>
---

Fuehre fuer den Ticker **$ARGUMENTS** die komplette Auswertung durch:

0. Bei US-Firmen zuerst `python scripts/sec_daten.py $ARGUMENTS` ausfuehren: holt die Jahreszahlen direkt von
   der SEC (daten/$ARGUMENTS.csv und daten/$ARGUMENTS_schulden.csv). Fuer die Grundzahlen braucht es dann keine
   PDFs mehr; PDFs in `berichte/` sind weiterhin noetig fuer Segmente, Management, Geschaeftsmodell,
   Preissetzungsmacht, Bilanz-Einordnung (ROIC) und Sondereinfluesse.
1. `python scripts/pdf_zu_text.py` ausfuehren (nur neue PDFs werden umgewandelt).
2. Den Subagenten **bericht-extraktor** beauftragen, aus allen Berichten zu
   $ARGUMENTS in `text/` die Daten der letzten 7-10 Jahre in
   `daten/$ARGUMENTS.csv` zu schreiben.
3. Den Subagenten **segment-analyst** beauftragen, die Segmentberichterstattung zu
   $ARGUMENTS auszuwerten (`daten/$ARGUMENTS_segmente.csv` und
   `daten/$ARGUMENTS_segmente_notizen.md`).
3b. Den Subagenten **roic-analyst** beauftragen, die Bilanzpositionen zu $ARGUMENTS
   zu klassifizieren (`daten/$ARGUMENTS_bilanz.csv`, `_steuern.csv`, `_roic_notizen.md`)
   und mit `python scripts/roic.py $ARGUMENTS` zu pruefen.
3c. Den Subagenten **owner-earnings-analyst** beauftragen, Sondereinfluesse, D&A, Capex und
   Working Capital zu $ARGUMENTS zu sammeln (`daten/$ARGUMENTS_owner_earnings.csv`,
   `_sondereinfluesse.csv`, `_working_capital.csv`) und mit
   `python scripts/owner_earnings.py $ARGUMENTS` zu pruefen.
3d. Den Subagenten **preis-analyst** beauftragen, Menge vs. Preis und Aussagen zur
   Preissetzungsmacht zu $ARGUMENTS zu sammeln (`daten/$ARGUMENTS_preis_volumen.csv`,
   `_preis_aussagen.csv`, `_preis_notizen.md`).
3e. Den Subagenten **management-analyst** beauftragen (Prognosen inkl. Quartalsberichte, Ziele,
   Kapitalallokation, Akquisitionen, Verguetung, Personen, Aussagen, Governance und per
   Internetsuche die Directors' Dealings).
3f. Den Subagenten **geschaeftsmodell-analyst** beauftragen (was das Unternehmen macht, wie es Geld
   verdient, Kunden, Moat, Zyklik, Merkmale, Disruptionsrisiken → `daten/$ARGUMENTS_geschaeftsmodell.json`).
3g. Den Subagenten **schulden-analyst** beauftragen (Liquiditaet, Zinsen, Finanzschulden, Cash, Faelligkeiten,
   Zinsstruktur, Covenants, Rating, Klumpenrisiken → `daten/$ARGUMENTS_schulden.csv` und `_verschuldung.json`).
3h. Liegen Quartals- oder Halbjahresberichte in `berichte/` (z. B. `$ARGUMENTS_Q3_2026.pdf`), den Subagenten
   **quartals-extraktor** beauftragen (→ `daten/$ARGUMENTS_quartale.csv`).
   Schritte 2, 3, 3b, 3c, 3d, 3e, 3f, 3g und 3h duerfen parallel laufen.
4. `python scripts/charts.py $ARGUMENTS` ausfuehren.
5. Das erzeugte Bild `charts/$ARGUMENTS_fundamentaldaten.png` ansehen und
   pruefen, ob etwas unplausibel aussieht. Bei Auffaelligkeiten die Zahl im
   Bericht nachpruefen und korrigieren.
5b. Den aktuellen Aktienkurs von $ARGUMENTS per Websuche ermitteln (Hauptboerse, Waehrung wie in
   den Berichten) und als neue Zeile an `daten/$ARGUMENTS_markt.csv` anhaengen:
   `datum,kurs,aktien,boersenwert,waehrung,quelle` (aktien = ausstehende Aktien in Mio., falls
   gefunden; boersenwert in Mio., falls direkt angegeben; quelle = Website). Fuer die Owner Earnings Yield.
5c. Den Subagenten **bewertungs-analyst** beauftragen (Annahmen fuer den inneren Wert in drei Szenarien,
   Rendite 10-jaehriger Staatsanleihen per Internet → `daten/$ARGUMENTS_bewertung.json`). Braucht die
   Ergebnisse der Schritte 3–3g; der Kurs aus Schritt 5b kann wiederverwendet werden.
6. `python scripts/dashboard.py $ARGUMENTS` ausfuehren (oeffnet das interaktive
   Dashboard im Browser, inkl. Bereiche "Kapitalintensitaet", "Kapitalrendite (ROIC)", "ROIIC", "Preissetzungsmacht", "Management", "Owner Earnings" (mit Owner Earnings Yield) und "Segmente").
7. Den Subagenten **value-analyst** beauftragen, die Analyse zu schreiben
   (inkl. der Segment-Notizen).
7b. Erinnere mich daran, die Ergebnisse mit GitHub Desktop hochzuladen (Commit + Push), damit die
   Tiefenanalyse beim naechsten Lauf auch in Marktblick erscheint.
8. Mir zum Schluss in 5-8 Saetzen die wichtigsten Erkenntnisse nennen – auch,
   welche Segmente das Konzernergebnis belasten wie kapitalintensiv das Geschaeft ist, wie hoch der ROIC ist, wie stark die Preissetzungsmacht ist, wie verlaesslich das Management ist und wie die Owner Earnings im Vergleich zum Nettogewinn liegen – sowie fehlende Jahre/Daten.
