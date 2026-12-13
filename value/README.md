# Value-Agenten für VS Code

Geschäftsberichte als PDF ablegen → Agenten extrahieren die Zahlen →
Charts zu Umsatz-, Gewinn- und Free-Cashflow-Wachstum über 7–10 Jahre.

## Einmalig einrichten

```bash
# 1. Ordner in VS Code öffnen, dann im Terminal:
pip install -r requirements.txt

# 2. Test mit Beispieldaten
python scripts/charts.py BEISPIEL
# -> charts/BEISPIEL_fundamentaldaten.png
```

## Benutzung

1. PDFs in `berichte/` legen, z. B. `NESN_AR_2016.pdf` … `NESN_AR_2025.pdf`
   (ein Bericht enthält meist 2–3 Jahre, also reichen oft 4–5 Berichte für 10 Jahre).
2. Im Terminal `claude` starten (oder Claude-Code-Panel in VS Code öffnen).
3. Eingeben:

```
/analyse NESN
```

Das macht alles in einem Durchgang. Einzelschritte gehen auch:

```
> Nutze den bericht-extraktor für NESN
> Führe python scripts/charts.py NESN aus
> Nutze den value-analyst für NESN
```

## Interaktives Dashboard

```
python scripts/dashboard.py NESN
```

Öffnet `charts/NESN_dashboard.html` im Browser: Kennzahl-Kacheln, Umsatz-vs-EBIT-Bewertung,
Zeitraum-Filter (3 J / 5 J / Alle), Tooltips, Hell/Dunkel und eine Tabelle mit allen Zahlen.
Die Bereiche sind als **Tabs** in einer Seitenleiste links angeordnet (nach Gruppen: Überblick, Qualität, Finanzkraft, Bewertung, Daten; auf schmalen Bildschirmen oben); der zuletzt gewählte Tab bleibt gespeichert,
und Links wie `BASF_dashboard.html#roic` öffnen direkt einen bestimmten Tab.
**Geschäftsmodell:** eigener Tab (Agent **geschaeftsmodell-analyst**) – was das Unternehmen macht, wie es Geld verdient,
wer zahlt und warum, Umsatzquellen und Kunden, wiederkehrende Nachfrage, Abos, Grundbedürfnis, regulatorisches Monopol,
starke Vermögenswerte, Moat, Zyklik (auch aus den Zahlen), Kapitalintensität (aus der Analyse) und Disruptionsrisiken.
**Buffett-Check:** erster Tab – Buffetts vier Fragen (Verständnis, langfristige Aussichten, Management, Preis) mit
Finanzkraft als K.o.-Kriterium, plus **Circle of Competence**: 8 Fragen selbst beantworten, «Für Claude Code kopieren»,
in Claude Code einfügen → der Agent **kompetenz-pruefer** gibt Rückmeldung je Frage. Das Häkchen setzt du selbst.
**Gewinnqualität:** Free Cashflow vs. Nettogewinn – Summe und jedes Jahr (FCF ≈ Nettogewinn = 80–120 %).
Dazu **EPS-Wachstum vs. ROE**: Rendite auf einbehaltene Gewinne (Buffett-Test), ROE-Trend, mögliches Wachstum
(ROE × Einbehaltung), ROE vs. ROIC und Buffetts **Ein-Dollar-Test** (braucht `daten/<TICKER>_kurse.csv`).
Dazu **Buchwert je Aktie** (mit Einstufung, ob er bei diesem Geschäft aussagekräftig ist): Wachstum pro Jahr (auch inkl. Dividenden) und Kurs/Buchwert; die CAGR steht auch in der Übersicht. Braucht die Spalte `dividende_je_aktie` (oder `dividenden_gezahlt`).
**Verschuldung:** eigener Tab (Agent **schulden-analyst**) – Zinsdeckung (EBIT und Cashflow, Tiefstwert zählt),
Nettoschulden/EBITDA, Debt to Equity, Fälligkeiten mit Klumpenrisiko, fix/variabel und Refinanzierung
(Zinssatz im Dashboard änderbar), Covenants, Rating, Kreditlinien und Verbindung zum ROE. Leasing per Häkchen ein/aus.
**Liquidität:** eigener Tab – Cash Ratio, Cash / kurzfristige Finanzschulden, Current und Quick Ratio, Cash/Umsatz,
Cash/OCF, Liquiditätsreserve inkl. freier Kreditlinien, OCF/Nettogewinn und ob das Unternehmen ständig Fremdkapital braucht.
Im Tab Verschuldung zusätzlich ein **Stresstest** (EBIT −30 %/−50 % und höhere Zinsen, im Dashboard änderbar).
**Kapitalintensität:** Capex/Umsatz, PPE/Umsatz, Capex/D&A, IC Turnover, EBIT/PPE, FCF vs. Nettogewinn,
Reinvestitionsrate – mit Gesamturteil und Szenarien bei Capex < D&A.
**ROIIC:** eigener Tab – Δ NOPAT / Δ Invested Capital, über den Zeitraum, rollierend 3 Jahre und je Jahr.
**Kapitalbedarf Wachstum:** eigener Tab – Δ Invested Capital / Δ Umsatz (< 0,2 sehr kapitalarm, 0,2–0,5 kapitalarm,
0,5–0,9 moderat, ≥ 0,9 kapitalintensiv) mit Zusammenhang zu ROIIC und Reinvestitionsrate.
**Preissetzungsmacht:** eigener Tab – Margen, ROIC, Menge vs. Preis (Agent **preis-analyst**) und Aussagen im Bericht.
**Management:** `/management NESN` – Prognosen vs. Ist (inkl. Quartalsberichte), Mittelfristziele, Kapitalallokation,
Vergütung, Kommunikation, Governance und Directors' Dealings (Internet).
**Konkurrenzvergleich:** `/konkurrenz NESN` – der Agent schlägt die im Bericht genannten Wettbewerber vor;
deren Berichte in `berichte/` legen (z. B. `UNA_AR_2024.pdf`) und den Befehl erneut ausführen.
Gibt es `daten/NESN_segmente.csv` (vom Agenten **segment-analyst**), zeigt das Dashboard
zusätzlich den Bereich **Segmente**: welche Segmente das Konzernergebnis belasten,
Marge je Segment und wie hoch die Konzernmarge ohne das jeweilige Segment wäre.

Gibt es `daten/NESN_bilanz.csv` (vom Agenten **roic-analyst**), zeigt es den Bereich
**Kapitalrendite (ROIC)** mit der begründeten Einordnung jeder Bilanzposition.
Im Dashboard kannst du Positionen per Häkchen heraus- oder hineinnehmen, fehlende
Positionen ergänzen und die Steuerquoten-Methode wählen. Diese Anpassungen bleiben im
Browser gespeichert; mit „Für Claude Code kopieren“ übernimmst du sie dauerhaft.
Im selben Tab: **ROE bereinigt vs. ROIC** (nach Buffett) – ROE ohne Sondereffekte und ohne Goodwill, Nettoverschuldung/EK,
Eigenkapitalquote und eine Zerlegung, wie viel ROE aus dem Geschäft und wie viel aus Schulden kommt.
Nur die Rechnung: `python scripts/roic.py NESN` (Optionen: `--steuer=normal|effektiv`, `--schwelle=5`).

Gibt es `daten/NESN_owner_earnings.csv` (vom Agenten **owner-earnings-analyst**), zeigt es den
Bereich **Owner Earnings**: Sondereinflüsse per Häkchen bereinigen oder ergänzen, Working-Capital-
Positionen ein-/ausschliessen, Brücke vom Nettogewinn zu den Owner Earnings.
Nur die Rechnung: `python scripts/owner_earnings.py NESN`.
**Owner Earnings Yield** = Ø aller Owner Earnings / Börsenwert heute. Kurs oder Börsenwert im Dashboard
eintragen oder in Claude Code: „Hole den aktuellen Kurs von NESN und aktualisiere das Dashboard“.

Die Datei kann jederzeit per Doppelklick wieder geöffnet werden (braucht Internet für die Chart-Bibliothek).

**Innerer Wert:** eigener Tab (Agent **bewertungs-analyst**) – Owner-Earnings-Modell in drei Szenarien (Wachstum von g1 auf g2
abnehmend), abgezinst nach Buffett mit der 10-jährigen US-Staatsanleihe (Untergrenze 4 %, +2 Pp. bei «mit Vorsicht bewertbar»,
Marge 20 %/30 %), 8–10 % als Vergleich mit dem Aktienmarkt, Nettocash, Startwert aktuell oder Ø, Kurs mit Wechselkurs, Sicherheitsmarge,
Reverse DCF (eingepreistes Wachstum), Gegenproben und Sensitivitätstabelle. Alle Annahmen im Dashboard änderbar.
**Quartale:** Schalter oben «Jahre | Quartale | 12 Monate» (bei Halbjahres-Berichterstattern «Halbjahre»).
Quartalsberichte in `berichte/` legen (z. B. `BASF_Q1_2026.pdf`), dann «Nutze den quartals-extraktor für BASF».
Gilt für Übersicht, Gewinnqualität, Preissetzungsmacht, Verschuldung und Liquidität; die übrigen Tabs bleiben bei Jahreszahlen.
Q4 wird aus der Jahreszahl abgeleitet; Wachstum immer gegenüber dem Vorjahresquartal.
**Hybridkapital:** wird zentral bereinigt (Eigenkapital ohne Hybrid, im Tab Verschuldung als Schulden – per Häkchen nur 50 %).
**Anwendbarkeit:** In der Übersicht steht, für welche Branchen das Dashboard nicht oder nur eingeschränkt passt
(Banken, Versicherungen, Immobilien, Holdings, Rohstoffe, Frühphase, Industrie mit Finanzsparte, Versorger).

## Ergebnisse
- `daten/NESN.csv` – alle Jahreszahlen mit Quellenangabe (Seite im Bericht)
- `charts/NESN_fundamentaldaten.png` – 6 Charts: Umsatz, Nettogewinn, FCF, EPS, Wachstumsindex, Margen
- `charts/NESN_wachstum.csv` – CAGR, Ø Wachstum, Jahre mit Rückgang
- `charts/NESN_analyse.md` – Value-Einschätzung

## Hinweise
- Gescannte PDFs (Bilder statt Text) brauchen OCR – das Skript warnt dann.
- Zahlen stichprobenartig mit dem Bericht vergleichen; die Spalte `quelle` zeigt die Seite.
- Keine Anlageberatung.
