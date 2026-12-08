---
description: Erstellt einen Marktblick-Research-Bericht (PDF) zu einem Thema – Recherche, Marktblick-Daten, Text, Faktencheck, PDF im Research-Ordner
argument-hint: <Thema, z. B. "Gold und Silber" oder "Rüstungsaktien Europa">
---

Erstelle einen Marktblick-Research-Bericht zum Thema **$ARGUMENTS**. Lies zuerst `report/BAUPLAN.md`.

1. **Plan (kurz mit mir abstimmen):** Schlage einen Titel, einen Untertitel, 3–6 Aktien und 2–4 ETFs vor
   (Ticker, je ein Satz warum). Nimm bevorzugt Firmen mit Quartalszahlen aus den letzten 3 Monaten.
   Frag mich einmal kurz, ob das so passt, und warte auf meine Antwort. Dann den Berichtsordner
   anlegen: `report/<JJJJ-MM-TT>-<kurzname>/` (heutiges Datum, Kurzname ohne Leer- und Sonderzeichen).

2. **Marktblick-Daten:** `python scripts/report_daten.py report/<ordner> <AKTIEN> --etf <ETFS>` ausführen.
   Das schreibt `report/<ordner>/daten.md` mit Value-Punktzahl, Säulen, Kennzahlen, Jahreszahlen,
   Insider-Käufen und Earnings-Terminen aus der Website. Meldet das Skript, dass die Website nicht
   erreichbar ist, mir das sagen und ohne diese Daten weitermachen.

3. Den Subagenten **report-recherche** beauftragen: Thema, Ordner, Aktien, ETFs und heutiges Datum
   mitgeben. Ergebnis: `report/<ordner>/recherche.md`.

4. Optional, wenn es dem Bericht hilft: Charts erstellen (z. B. mit matplotlib als PNG in den
   Berichtsordner, Stil wie `scripts/charts.py`) und im Bericht mit `![Beschriftung](datei.png)` einbinden.
   Nur Zahlen aus `daten.md` oder `recherche.md` verwenden.

5. Den Subagenten **report-analyst** beauftragen, `report/<ordner>/bericht.md` zu schreiben.

6. Den Subagenten **report-faktencheck** beauftragen, den Bericht zu prüfen und zu korrigieren.

7. `python scripts/report_pdf.py report/<ordner>/bericht.md` ausführen. Das erstellt das PDF im
   Ordner `../research/Research-Reports/` mit Textdatei (Titel, Datum, Beschreibung) daneben.

8. Mir zum Schluss kurz zurückmelden: Titel, Seitenzahl, Pfad zum PDF, die offenen Punkte aus dem
   Faktencheck und den Hinweis: „Bitte PDF durchlesen; danach in GitHub Desktop Commit und Push origin –
   der Bericht erscheint nach dem nächsten Lauf im Research-Tab.“

Wichtig: Nur Fakten mit Quelle, keine Kursziele, keine Kauf-/Verkaufsempfehlungen, Absender ist
„Marktblick Research“. Alle Texte auf Deutsch (Schweizer Schreibweise).
