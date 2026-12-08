# Value-Agenten – Projektregeln

Dieses Projekt wertet Geschaeftsberichte nach Value-Investing-Kriterien aus.
Antworte auf Deutsch.

## Ordner
- `berichte/`  – hier legt die Nutzerin die PDFs ab (Name: `TICKER_Typ_Jahr.pdf`, z. B. `NESN_AR_2024.pdf`,
                 Quartals-/Halbjahresberichte `BASF_Q3_2026.pdf`, `NESN_H1_2026.pdf`)
- `text/`      – automatisch erzeugter Text aus den PDFs (nicht von Hand bearbeiten)
- `daten/`     – eine CSV pro Firma mit den Jahreszahlen (Quelle der Wahrheit);
                 optional `<TICKER>_segmente.csv`, `_segmente_notizen.md`,
                 `_bilanz.csv`, `_steuern.csv`, `_roic_notizen.md`,
                 `_owner_earnings.csv`, `_sondereinfluesse.csv`, `_working_capital.csv`, `_non_cash.csv`,
                 `_markt.csv` (aktueller Kurs: datum,kurs,aktien,boersenwert,waehrung,quelle),
                 `_kapital_notizen.md` (Investitionen, Wettbewerb, Marktanteile),
                 `_konkurrenz.csv` (ticker,firma,status,begruendung,quelle), `_konkurrenz_notizen.md`;
                 Konkurrenten bekommen eine eigene `<KONKURRENT>.csv` im selben Format;
                 `_preis_volumen.csv`, `_preis_aussagen.csv`, `_preis_notizen.md` (Preissetzungsmacht);
                 Management: `_prognosen.csv`, `_ziele.csv`, `_kapitalallokation.csv`, `_akquisitionen.csv`,
                 `_verguetung.csv`, `_verguetung_kennzahlen.csv`, `_management_personen.csv`,
                 `_management_aussagen.csv`, `_governance.csv`, `_directors_dealings.csv`, `_management_notizen.md`;
                 `_geschaeftsmodell.json` (Geschaeftsmodell, Moat, Risiken – Agent geschaeftsmodell-analyst);
                 `_schulden.csv` (Zinsen, Schulden, Cash, Umlaufvermoegen, kurzfr. Verbindlichkeiten, Kreditaufnahme je Jahr) und `_verschuldung.json` (Faelligkeiten, Zinsstruktur,
                 Covenants, Rating, Klumpen – Agent schulden-analyst);
                 `_bewertung.json` (Annahmen innerer Wert, Anleihenrendite – Agent bewertungs-analyst);
                 `_quartale.csv` (einzelne Quartale/Halbjahre – Agent quartals-extraktor; Q4 nicht eintragen, das Dashboard leitet es ab)
- `charts/`    – erzeugte Charts, Wachstumstabellen und Analysen
- `scripts/`   – `pdf_zu_text.py`, `charts.py` (PNG-Charts), `dashboard.py` (interaktive HTML-Seite),
                 `roic.py` (ROIC-Berechnung), `owner_earnings.py` (Owner Earnings),
                 `sec_daten.py` (Jahreszahlen von US-Firmen direkt von der SEC, ohne PDFs)
- `sec_user_agent.txt` – eine Zeile mit Name und E-Mail fuer die SEC (wird nicht auf GitHub hochgeladen)

## Marktblick
Dieser Ordner liegt im GitHub-Repository Marktblick (Unterordner `value/`). Marktblick zeigt fuer jede
US-Firma automatisch das Dashboard aus den SEC-Daten. Liegen hier fuer eine Firma ausser `daten/<TICKER>.csv`
weitere Agenten-Dateien (z. B. `_bilanz.csv`, `_owner_earnings.csv`, `_geschaeftsmodell.json`), gilt sie
als Tiefenanalyse: Marktblick nimmt dann diese Dateien statt der SEC-Daten. Nach einer Analyse die Dateien
mit GitHub Desktop committen und pushen. `berichte/` und `text/` werden nicht hochgeladen.

## Research-Berichte
- `/report <Thema>` erstellt einen Marktblick-Research-Bericht (PDF) nach `report/BAUPLAN.md`:
  Plan abstimmen -> `scripts/report_daten.py` (Zahlen aus der Marktblick-Website) -> report-recherche ->
  report-analyst -> report-faktencheck -> `scripts/report_pdf.py` (PDF nach `../research/Research-Reports/`).
- Entwuerfe liegen in `report/<JJJJ-MM-TT>-<kurzname>/` (daten.md, recherche.md, bericht.md, bericht.html).
- Absender ist immer "Marktblick Research"; keine Texte, Logos oder Werbung anderer Anbieter uebernehmen.

## Regeln
- Niemals Zahlen schaetzen oder erfinden. Jede Zahl braucht eine Quelle (Datei + Seite).
  SEC-Daten von `scripts/sec_daten.py` gelten als Quelle ("SEC 10-K eingereicht ... (XBRL)").
- Bei US-Firmen immer zuerst `python scripts/sec_daten.py <TICKER>` ausfuehren, dann nur Luecken aus PDFs fuellen.
- Charts immer mit `python scripts/charts.py <TICKER>` erzeugen, nicht neu schreiben.
- ROIC immer mit `python scripts/roic.py <TICKER>` berechnen, nicht im Kopf.
- Owner Earnings immer mit `python scripts/owner_earnings.py <TICKER>` berechnen.
- Aktueller Kurs/Boersenwert nur mit Datum und Quelle in `_markt.csv` eintragen (neue Zeile anhaengen).
- Wettbewerber nur vorschlagen, wenn sie im Bericht genannt werden (sonst klar als eigener Vorschlag kennzeichnen).
- Directors' Dealings nur aus belegbaren Quellen (URL), nichts erfinden.
- Beim Geschaeftsmodell Fakten (mit Seite) und eigene Einschaetzungen (`"Einschaetzung"`) klar trennen.
- `eigenkapital` und `nettogewinn` immer ohne Minderheiten und ohne Hybridkapital; Hybridkapital separat erfassen.
- Beim inneren Wert nur Annahmen vorschlagen und begruenden – nie eine Kauf-/Verkaufsempfehlung geben.
- Ergebnisse sind Analysehilfen, keine Anlageberatung.
