---
description: Konkurrenzvergleich - Wettbewerber vorschlagen und die Kapitalintensitaet mit hochgeladenen Konkurrenzberichten vergleichen
argument-hint: <TICKER>
---

Konkurrenzvergleich fuer **$ARGUMENTS**:

1. `python scripts/pdf_zu_text.py` ausfuehren (nur neue PDFs werden umgewandelt).
2. Den Subagenten **konkurrenz-analyst** fuer $ARGUMENTS beauftragen (Teile A bis D):
   Wettbewerber aus den Berichten vorschlagen, fuer alle Konkurrenten mit PDFs in `berichte/`
   die Kennzahlen auslesen und die Hauptfirma um `d_und_a` und `nettofinanzschulden` ergaenzen.
3. `python scripts/dashboard.py $ARGUMENTS` ausfuehren (Tab Kapitalintensitaet, Karte "Vergleich mit Konkurrenz").
4. Mir kurz melden:
   - welche Wettbewerber im Bericht genannt werden (mit Fundstelle),
   - fuer welche bereits Daten vorhanden sind,
   - welche Berichte ich noch hochladen soll (mit Beispiel-Dateinamen),
   - in 2-3 Saetzen, wo $ARGUMENTS bei der Kapitalintensitaet im Vergleich zur Konkurrenz steht.
