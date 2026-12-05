# Alphabet Inc. (GOOG) – Value-Analyse 2020–2025

_Analysehilfe, keine Anlageberatung. Stand: 03.11.2026 (Jahreszahlen bis 2025, unterjährige Angaben 2026 aus den 10-Qs nur zur Einordnung, jeweils als "unterjährig" gekennzeichnet)._

**Grundlagen:** `daten/GOOG.csv` (Quelle je Jahr in der Spalte `quelle`; GOOG-10-k-q4-2022, GOOG-10-k-2023-final, GOOG-10-K-2025), `charts/GOOG_wachstum.csv`, `charts/GOOG_umsatz_vs_ebit.md/.png`, `charts/GOOG_fundamentaldaten.png`, `charts/GOOG_roic.csv` (scripts/roic.py), `charts/GOOG_owner_earnings.csv` (scripts/owner_earnings.py), `daten/GOOG_segmente.csv`, `_segmente_umsatzaufteilung.csv`, `_sondereinfluesse.csv`, `_preis_volumen.csv`, `_preis_aussagen.csv`, `_kapitalallokation.csv`, `_prognosen.csv`, `_ziele.csv`, `_akquisitionen.csv`, `_verguetung_kennzahlen.csv`, `_management_aussagen.csv`, `_governance.csv`, `_directors_dealings.csv`, `_schulden.csv`, `_verschuldung.json`, `_geschaeftsmodell.json`, `_bewertung.json`, `_markt.csv` sowie die Notizen `_segmente_notizen.md`, `_roic_notizen.md`, `_owner_earnings_notizen.md`, `_preis_notizen.md`, `_management_notizen.md`, `_kapital_notizen.md`. Alle Kennzahlen unten sind mit pandas aus diesen Dateien gerechnet; der innere Wert folgt der Rechenlogik von `scripts/dashboard.py` (Funktion `dcf`, Abschnitt Innerer Wert, Reverse DCF per Bisektion). Beträge in Mio. USD, sofern nicht anders angegeben.

---

## Kurzfazit

1. Alphabet war 2020–2025 eine außergewöhnlich rentable Wachstumsmaschine: Umsatz-CAGR 17,2 % ohne ein einziges Rückgangsjahr, EBIT-CAGR 25,6 %, EPS-CAGR 29,8 % (durch Rückkäufe von rund 11 % der Aktien), ROIC 42–54 % bei Nettoliquidität. Getragen wird das fast allein von Google Services (2025: EBIT 139.404 = 108 % des Konzern-EBIT; Search mit steigendem Preis je Klick *und* steigender Menge), Cloud ist seit 2023 profitabel (Marge 2025 23,7 %), Other Bets und die zentralen KI-Kosten belasten mit zusammen −24.275.
2. Die Gewinnqualität verschlechtert sich jedoch sichtbar: Der FCF wuchs nur um 11,3 % p. a. und deckte 2025 nur noch 55 % des Nettogewinns (73.266 vs. 132.170, darin 23.302 unrealisierte Beteiligungsgewinne); die Capex stiegen von 12,2 % auf 22,7 % des Umsatzes, der ROIIC fiel 2025 auf 19,4 %, die SBC (24.953) wird in den Owner Earnings (121.603) nicht abgezogen und der Maintenance Capex (14.317) ist wahrscheinlich zu tief. 2026 folgt die Kehrtwende: Capex-Ausblick 195–205 Mrd., FCF Q3 negativ, keine Rückkäufe mehr, sondern 42,9 Mrd. neue Aktien, 19,1 Mrd. Wandelvorzugsaktien und rund 76 Mrd. neue Netto-Finanzschulden (unterjährig, GOOG-10-Q-Q3-2026).
3. Der innere Wert hängt extrem an Diskontsatz und Kapitalrendite der KI-Welle: Mit den Annahmen aus `GOOG_bewertung.json` (Ø Owner Earnings 2021–2025 = 6,65 USD je Aktie) liegt der Basiswert bei 358 USD (4,91 % Treasury), 166 USD (8 %), 141 USD (9 %) und 122 USD (10 %) gegenüber einem Kurs von 278,04 USD; der Kurs setzt bei 8–10 % ein Wachstum von 13,7–18,4 % p. a. über zehn Jahre voraus. Das liegt unter dem bisherigen (20,2 %), aber über dem, was der sinkende ROIIC und die Verwässerung 2026 nahelegen.

---

## Kennzahlentabelle

| Jahr | Umsatz | EBIT | Netto­gewinn | FCF | EPS verw. (USD) | Brutto-M. % | EBIT-M. % | Netto-M. % | FCF-M. % | FCF/NI | Owner Earnings | OE/NI | ROE % | ROIC % | ROIC o. GW % | Capex/Umsatz % | Sachanl./Umsatz % | Capex/D&A | LFS/FCF (J.) | SBC/NI % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2020 | 182.527 | 41.224 | 40.269 | 42.843 | 2,93 | 53,6 | 22,6 | 22,1 | 23,5 | 1,06 | 37.195 | 0,92 | 18,1 | – | – | 12,2 | – | 1,63* | – | 32,3 |
| 2021 | 257.637 | 78.714 | 76.033 | 67.012 | 5,61 | 56,9 | 30,6 | 29,5 | 26,0 | 0,88 | 64.193 | 0,84 | 30,2 | 53,9 | 66,4 | 9,6 | 37,9 | 2,40 | 0,22 | 20,2 |
| 2022 | 282.836 | 74.842 | 59.972 | 60.010 | 4,56 | 55,4 | 26,5 | 21,2 | 21,2 | 1,00 | 61.611 | 1,03 | 23,4 | 46,7 | 57,8 | 11,1 | 39,8 | 2,34 | 0,24 | 32,3 |
| 2023 | 307.394 | 84.293 | 73.795 | 69.495 | 5,80 | 56,6 | 27,4 | 24,0 | 22,6 | 0,94 | 70.543 | 0,96 | 26,0 | 45,8 | 56,1 | 10,5 | 43,7 | 2,70 | 0,19 | 30,4 |
| 2024 | 350.018 | 112.390 | 100.118 | 72.764 | 8,04 | 58,2 | 32,1 | 28,6 | 20,8 | 0,73 | 90.601 | 0,90 | 30,8 | 48,3 | 57,3 | 15,0 | 48,1 | 3,43 | 0,15 | 22,8 |
| 2025 | 402.836 | 129.039 | 132.170 | 73.266 | 10,81 | 59,7 | 32,0 | 32,8 | 18,2 | 0,55 | 121.603 | 0,92 | 31,8 | 42,2 | 48,4 | 22,7 | 60,0 | 4,33 | 0,64 | 18,9 |

ROE = Nettogewinn / Eigenkapital zum Jahresende. LFS = langfristige Schulden (2021–2023 inkl. Finanzierungsleasing, ab 2024 nur Anleihen). Bruttogewinn = Umsatz − Cost of revenues (Alphabet weist kein Bruttoergebnis aus). D&A = nur Abschreibungen auf Sachanlagen (ab 2023 Server über 6 statt 4 Jahre, −3,9 Mrd. Abschreibung 2023). SBC = aktienbasierte Vergütung, in den Owner Earnings nicht abgezogen.
\* 2020: D&A in `GOOG.csv` leer (nur unangepasst inkl. Wertminderungen verfügbar); Wert mit der D&A aus `GOOG_owner_earnings.csv` (13.679). Bilanz 2020 fehlt (kein 10-K 2021), daher kein ROIC, keine Sachanlagen und keine Schuldenkennzahlen für 2020.

**Verschuldung und Liquidität (aus `GOOG_schulden.csv`, `GOOG_verschuldung.json`, `GOOG.csv`, `GOOG_kapitalallokation.csv`):**

| Jahr | EBIT/Zinsaufwand netto | EBIT/Zinsaufwand brutto | EBITDA** | Nettofinanzschulden | ND/EBITDA | Finanzschulden | D/E | D/E inkl. Leasing | Cash Ratio | Cash/kurzfr. Finanzschulden | Current Ratio | Quick Ratio | OCF/NI | FCF − Div. − Rückkäufe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2020 | 305 | 117 | – | – | – | – | – | – | – | – | – | – | 1,62 | 11.694 |
| 2021 | 228 | 155 | 88.987 | −124.719 | −1,40 | 12.844 | 0,05 | 0,11 | 2,17 | keine kurzfr. FS | 2,93 | 2,91 | 1,21 | 16.738 |
| 2022 | 210 | 154 | 88.317 | −98.763 | −1,12 | 12.857 | 0,05 | 0,12 | 1,64 | keine kurzfr. FS | 2,38 | 2,34 | 1,53 | 714 |
| 2023 | 274 | 172 | 96.239 | −96.300 | −1,00 | 12.870 | 0,05 | 0,11 | 1,36 | 110,9 | 2,10 | n. a. | 1,38 | 7.991 |
| 2024 | 419 | 243 | 127.701 | −79.798 | −0,62 | 14.182 | 0,04 | 0,09 | 1,07 | 29,0 | 1,84 | n. a. | 1,25 | 3.179 |
| 2025 | 175 | 109 | 150.175 | −75.800 | −0,50 | 48.543 | 0,12 | 0,16 | 1,23 | 63,6 | 2,01 | 1,98 | 1,25 | 17.508 |

Zinsaufwand netto = Interest expense nach Aktivierung (2025: 736), brutto = inkl. aktivierter Zinsen (2025: 1.183). Gezahlte Zinsen weist Alphabet nicht aus, daher keine Cashflow-Zinsdeckung. Nettofinanzschulden negativ = Nettoliquidität (Finanzschulden inkl. Finanzierungsleasing minus Cash und Marketable securities, ohne Operating Leases). Finanzschulden = Anleihen + CP, ohne Leasing. Cash = Cash + Marketable securities. Quick Ratio 2023/24 nicht berechenbar, weil Vorräte nicht separat ausgewiesen sind.
\*\* EBITDA = EBIT + Abschreibungen auf Sachanlagen (ohne Amortisation immaterieller Werte, ab 2023 nicht beziffert).

**Wachstum 2020–2025 (CAGR über 5 Jahre):**

| Kennzahl | 2020 | 2025 | CAGR | Jahre mit Rückgang (von 5) |
|---|---|---|---|---|
| Umsatz | 182.527 | 402.836 | +17,2 % | 0 |
| EBIT | 41.224 | 129.039 | +25,6 % | 1 (2022: −4,9 %) |
| Nettogewinn | 40.269 | 132.170 | +26,8 % | 1 (2022: −21,1 %) |
| Nettogewinn bereinigt (ohne Beteiligungsbewertung u. a.) | 37.215 | 112.643 | +24,8 % | – |
| Free Cashflow | 42.843 | 73.266 | +11,3 % | 1 (2022: −10,4 %) |
| EPS verwässert | 2,93 | 10,81 | +29,8 % | 1 (2022: −18,7 %) |
| Owner Earnings | 37.195 | 121.603 | +26,7 % | – |
| NOPAT (roic.py, 2021–2025, 4 Jahre) | 65.961 | 107.382 | +13,0 % | 1 (2022) |

**Markt (zur Einordnung):** Kurs 278,04 USD (Nasdaq-Schluss Klasse C, 02.11.2026, Yahoo Finance) × 12.294 Mio. Aktien (A+B+C per 21.10.2026, GOOG-10-Q-Q3-2026 S. 2) = Börsenwert rund 3.418.224 (Yahoo: 3.418.000). Das sind das 25,9-fache des Nettogewinns 2025 (30,3-fache des bereinigten), das 46,7-fache des FCF 2025 (FCF-Rendite 2,1 %) und das 8,2-fache des Eigenkapitals 2025. Unternehmenswert mit der Nettoliquidität 2025 (−75.800): rund 3.342.424, das 25,9-fache des EBIT 2025. Owner-Earnings-Rendite 2025: 3,6 %; nach Abzug der SBC 2,8 %; auf das 5-Jahres-Mittel (Bewertungsbasis) 2,4 %. Die Aktienzahl enthält die künftige Wandlung der Vorzugsaktien noch nicht. Der innere Wert steht in Punkt 14.

---

## Prüfung nach Kriterien

### 1. Wachstum
- Umsatz +17,2 % p. a., EBIT +25,6 %, Nettogewinn +26,8 %, EPS +29,8 %, FCF nur +11,3 %. Die EBIT-Marge stieg von 22,6 % auf 32,0 % (`GOOG_umsatz_vs_ebit.md`: "gutes Zeichen", Umsatz-CAGR < EBIT-CAGR).
- Nach Bereichen (Umsatz-CAGR 2020–2025): Cloud +35,1 %, Subscriptions/Platforms/Devices +17,2 %, Search & other +16,6 %, YouTube ads +15,3 %, Network nur +5,2 % (seit 2022 rückläufig: 32.780 → 29.792).
- **EPS schneller als Gewinn:** EPS-CAGR 29,8 % vs. Nettogewinn 26,8 %. Die verwässerte Ø-Aktienzahl sank von 13.741 auf 12.230 Mio. (−11,0 %, −2,3 % p. a.) durch Rückkäufe von 310.154 (2020–2025). Kein Verwässerungsjahr bis 2025.
- **Aber 2026 dreht das:** Seit Q4 2025 keine Rückkäufe, stattdessen 42.870 neue Stammaktien und 19.063 Wandelvorzugsaktien in 9 Monaten (GOOG-10-Q-Q3-2026 S. 57); die Aktienzahl lag am 21.10.2026 bei 12.294 Mio. (vor Wandlung der Vorzugsaktien). Künftig wächst der Gewinn je Aktie also eher langsamer als der Gewinn.
- Das Nettogewinnwachstum 2025 (+32,0 %) ist durch Beteiligungsgewinne überzeichnet: bereinigt 112.643 statt 132.170; bereinigtes EPS rund 9,21 USD statt 10,81 USD.

### 2. Beständigkeit
- Kein Umsatzrückgang in fünf Jahren, auch nicht im Werbeabschwung 2022 (+9,8 %). Einziges schwaches Jahr: 2022 mit EBIT −4,9 %, Nettogewinn −21,1 % (darunter −3.013 unrealisierte Beteiligungsverluste und −2.064 Verluste aus Schuldtiteln, `GOOG_sondereinfluesse.csv`), FCF −10,4 %.
- Die "Krise" 2022/23 war mild: YouTube ads wuchs 2022 nur um 398 (28.845 → 29.243), Network sank 2023 um 1.468; Search wuchs in jedem Jahr (`GOOG_geschaeftsmodell.json`). Die Geschäftsmodell-Datei stuft die Zyklik als "teilweise" ein.
- Eine echte Rezession mit Werbeeinbruch ist in der Reihe 2020–2025 nicht enthalten (2020 nur als Startjahr); die Robustheit in einem schweren Abschwung ist mit diesen Daten nicht belegt.

### 3. Gewinnqualität
- **FCF/Nettogewinn:** 2020–2023 nahe 1 (0,88–1,06), dann 0,73 (2024) und 0,55 (2025). Summe 2020–2025: FCF 385.390 vs. Nettogewinn 482.357 = 0,80. Ursache ist nicht ein schwacher operativer Cashflow (OCF/NI 1,21–1,62), sondern der Capex-Sprung (2025: 91.447).
- **Owner Earnings** (owner_earnings.py): Summe 445.747 = 0,92 × Nettogewinn; 2025: 121.603 vs. Nettogewinn 132.170 vs. FCF 73.266. Die Lücke OE–FCF (48 Mrd.) ist fast vollständig die Annahme, dass 77 Mrd. der Capex 2025 Wachstums-Capex sind (Maintenance Capex = Ø D&A 2020–2025 = 14.317).
- **Größte Sondereinflüsse** (`GOOG_sondereinfluesse.csv`): unrealisierte Beteiligungsgewinne 2025 +23.302 (v. a. Aufwertung nicht börsennotierter Beteiligungen 22.666; 15 % des Vorsteuergewinns), 2021 +11.184 (dazu Performance Fees −1.908), 2020 +4.253, 2024 +3.528, 2022 −3.013; Restrukturierung 2023 −3.933 (Abfindungen 2.088, Büroflächen 1.845); Steuer-Einmalertrag 2023 +829. Nicht bereinigt (wiederkehrend): EU-Busse Ad-Tech 2025 −3.500 (nicht abzugsfähig, noch nicht bezahlt), Rechtsrückstellung 2025 −1.400.
- **Bilanzpolitik:** Die Verlängerung der Server-Nutzungsdauer auf 6 Jahre senkte die Abschreibungen 2023 um 3,9 Mrd. (+3,0 Mrd. Nettogewinn). Bei stark steigender Capex macht das EBIT und Nettogewinn höher, als es eine kürzere Nutzungsdauer täte.
- **SBC:** 12.991–24.953 p. a., 18,9–32,3 % des Nettogewinns; 2025 34 % des FCF. FCF minus SBC 2025: 48.313; Owner Earnings minus SBC 2025: 96.650. Mit Maintenance Capex = D&A 2025 (20.583) statt 14.317 wären es 90.384 (`GOOG_bewertung.json`). Unterjährig 9M 2026: SBC bereits 23.338, D&A +45 % (GOOG-10-Q-Q3-2026 S. 10).
- **Fazit:** Bis 2023 hohe Gewinnqualität. Seit 2024 laufen Gewinn und frei verfügbares Geld auseinander; der berichtete Nettogewinn 2025 überzeichnet die Ertragskraft (Beteiligungsgewinne), die Owner Earnings überzeichnen sie wahrscheinlich ebenfalls (SBC, Maintenance Capex). Unterjährig 2026 war der FCF negativ (9M: OCF 127.149 − Capex 131.953 = −4.804; Q3 allein −9,1 Mrd.).

### 4. Margen
- Bruttomarge steigend: 53,6 % → 59,7 % (seit 2023 jedes Jahr höher; TAC-Rate gesunken von 22 % auf 20,3 %).
- EBIT-Marge: 22,6 % (2020), 30,6 % (2021), 26,5 % (2022), 27,4 % (2023), 32,1 % (2024), 32,0 % (2025); Mittel 28,5 %, Standardabweichung 3,7 Pp. Steigend, 2025 trotz EU-Busse (3,5 Mrd.) und KI-Kosten auf Alphabet-Ebene gehalten. Ohne Other Bets und Alphabet-level activities läge die EBIT-Marge 2025 bei 38,1 %.
- Nettomarge 22,1 % → 32,8 % (2025 durch Beteiligungsgewinne über der EBIT-Marge).
- FCF-Marge fallend: 26,0 % (2021) → 18,2 % (2025) – der einzige Margenindikator mit klarem Abwärtstrend, verursacht durch Capex.
- Urteil: Ertragsmargen stabil bis steigend (Preissetzungsmacht und Skaleneffekte), Cash-Marge fallend (Kapitalintensität).

### 5. Kapitalrendite
- **ROE** (Jahresende): 18,1 / 30,2 / 23,4 / 26,0 / 30,8 / 31,8 %; auf Ø-Eigenkapital 2021–2025: 32,1 / 23,6 / 27,4 / 32,9 / 35,7 %. Eigenkapitalquote stabil bei 69,8–72,2 % (EK / Bilanzsumme aus `GOOG_roic.csv`), D/E 0,04–0,12.
- **ROE nach Buffett** (bereinigter Nettogewinn / Ø EK): 28,8 / 24,4 / 28,3 / 31,9 / 30,4 % (2021–2025); auf EK ohne Goodwill 27,1 / 31,7 / 35,5 / 33,4 % (2022–2025). Der Goodwill (2025: 33.380) ist gemessen am EK klein; durch Wiz (22.705 Goodwill, 2026) wird er sich etwa verdoppeln.
- **ROIC** (roic.py): 53,9 / 46,7 / 45,8 / 48,3 / 42,2 %; ohne Goodwill 66,4 / 57,8 / 56,1 / 57,3 / 48,4 %. Dauerhaft weit über 15 % – das Muster eines breiten Burggrabens. Vorbehalte laut `GOOG_roic_notizen.md`: Leasing als Finanzierung (ROIC eher konservativ), EU-Bussen als operative Passiva (als Finanzierung behandelt −2 bis −4 Pp.), Steuerquote effektiv 13,9–16,8 % (mit 21 % rund −2 bis −3 Pp.). Trend: 2025 niedrigster Wert der Reihe, weil das IC (+69.595) schneller wuchs als der NOPAT.
- **ROE vs. ROIC:** ROE (24–36 %) liegt unter dem ROIC (42–54 %), weil Alphabet Nettoliquidität hält (bis 2025 zwischen 75,8 und 124,7 Mrd.) und große nicht operative Wertpapierbestände (2025: Non-marketable securities 68.687) im Eigenkapital stecken. Das ist die harmlose Variante (ROE < ROIC bei Nettocash) – kein Hebel.
- **Reinvestitionsrate** 2022–2025: Σ ΔIC 166.874 / Σ NOPAT 336.791 = 49,5 % (Einzeljahre 39,8 / 30,5 / 53,4 / 64,8 %, steigend). Implizites Wachstum = 49,5 % × Ø-ROIC 2021–2025 47,4 % = 23,5 %; tatsächliches NOPAT-Wachstum 2021–2025: 13,0 % p. a. Das tatsächliche Wachstum liegt also deutlich unter dem impliziten: Das neu investierte Kapital verdient weniger als das bestehende.
- **ROIIC** (ΔNOPAT/ΔIC): 2022 −12,1 %, 2023 43,6 %, 2024 42,6 %, 2025 19,4 %; 3-Jahres-ROIIC 2024 28,7 %, 2025 31,3 %. Über die ganze Periode 2021–2025: ΔNOPAT 41.422 / ΔIC 166.874 = 24,8 % – gut, aber nur rund halb so hoch wie der ROIC. 2026 sollen 195–205 Mrd. Capex fließen, das 1,9-fache des NOPAT 2025.
- **Rendite auf einbehaltene Gewinne:** (EPS 2025 − EPS 2020) / Σ (EPS − Dividende je Aktie 2021–2025) = (10,81 − 2,93) / 33,41 = 23,6 % → gut (≥ 15 %). Dividende je Aktie hier gerechnet als Dividendensumme / Ø verwässerte Aktien (2024: 0,59, 2025: 0,82 USD). Vorbehalt: Das EPS 2025 enthält die Beteiligungsgewinne; mit dem bereinigten EPS (rund 9,21) wären es rund 19 %.
- **Mögliches Wachstum** = Ø ROE 2021–2025 (Ø EK) 30,3 % × (1 − Dividendenquote 3,6 %) = 29,2 % vs. tatsächlichem EPS-Wachstum 29,8 %. Die Formel überschätzt aber, weil 66–99 % der Gewinne 2020–2024 über Rückkäufe ausgeschüttet wurden (Rückkäufe + Dividenden / Nettogewinn: 0,77 / 0,66 / 0,99 / 0,83 / 0,70 / 0,42); das EPS-Wachstum kam also aus wenig Reinvestition plus Rückkäufen, erst 2024/25 aus massiver Reinvestition.
- **Kapitalbedarf für Wachstum (ΔIC/ΔUmsatz):** 0,99 (2022), 0,90 (2023), 1,18 (2024), 1,32 (2025); 2021–2025 gesamt 1,15. Das ist nach dem Schema "kapitalintensiv" (≥ 0,9) und steigend – ein Bruch mit dem Bild eines kapitalarmen Internetkonzerns. Ein Teil davon ist Vorlauf (Anlagen im Bau 78,6 Mrd., noch nicht in Betrieb).

### 6. Segmente
- **Träger: Google Services** – EBIT 2025 139.404 bei 342.721 Umsatz (Marge 40,7 %; 2020 im alten Zuschnitt 32,4 %), allein 108 % des Konzern-EBIT. Innerhalb Services: Search & other 224.532 (55,7 % des Konzernumsatzes; +26,4 Mrd. 2025), YouTube ads 40.367, Subscriptions/Platforms/Devices 48.030; Network 29.792 (rückläufig).
- **Zweiter Träger im Aufbau: Google Cloud** – Turnaround von −5.607 (2020) / −1.922 (2022) auf 1.716 (2023), 6.112 (2024), 13.910 (2025; Marge 23,7 %). Unterjährig 9M 2026: Umsatz 75.505 (Vorjahr 41.041), EBIT 26.533 (Vorjahr 8.597), Marge 35,1 %, inkl. TPU-Systemverkäufen und Wiz (ab 11.03.2026) – nur eingeschränkt vergleichbar (GOOG-10-Q-Q3-2026 S. 43, S. 51, S. 54).
- **Belastung: Other Bets** – jedes Jahr Verlust (−4.476 bis −7.515); 2025 −7.515 bei 1.537 Umsatz, darin 2,1 Mrd. bewertungsbasierte Vergütung für Waymo (GOOG-10-K-2025 S. 34, S. 37). Unterjährig 9M 2026: −5.946 nach −3.898.
- **Belastung: Alphabet-level activities** (kein Segment; zentrale KI-Entwicklung/Google DeepMind, Hedging, nicht verteilte Kosten): −9.186 (2023, inkl. 3,9 Mrd. Restrukturierung), −10.541 (2024), −16.760 (2025); 9M 2026 −18.835 nach −10.866.
- Zusammen kosten Other Bets und Alphabet-level 2025 −24.275, das sind 18,8 % des Konzern-EBIT. Ohne sie läge das EBIT bei 153.314.
- Vergleichbarkeit: Segmentumstellung 2023 (DeepMind aus Other Bets in Alphabet-level; 2021/22 recast, 2020 nur alter Zuschnitt, `GOOG_segmente_notizen.md`). Summe Segmente + Hedging = Konzern in allen Jahren (Abweichung 0).

### 7. Kapitalintensität
- **Capex/Umsatz:** 9,6–12,2 % in 2020–2023 (bereits "intensiv" nach Schema, > 10 %), 15,0 % (2024), 22,7 % (2025). Unterjährig 9M 2026: Capex 131.953; Ausblick 2026 195–205 Mrd. und für 2027 ein weiterer "deutlicher Anstieg" (`GOOG_prognosen.csv`).
- **Sachanlagen/Umsatz:** 37,9 % (2021) → 60,0 % (2025), also von "moderat" zu "intensiv" (> 50 %).
- **Capex/D&A:** 2,34–4,33 (2021–2025), nie unter 1. Kein Substanzverzehr; es ist ein massiver Expansionszyklus. Die D&A hinkt hinterher (Server 6 Jahre, Anlagen im Bau 78.592 noch nicht abgeschrieben), daher steigen die Abschreibungen in den Folgejahren zwangsläufig (unterjährig 9M 2026 +45 %).
- **Außerbilanzielle Bindungen** (`GOOG_verschuldung.json`): Abnahmeverpflichtungen 149.100 (31.12.2025) → 924.400 (30.09.2026, davon 213.400 innert 12 Monaten); noch nicht begonnene Leasingverträge 58.500 → 130.500; Backstops/Garantien für Rechenzentren und Energie Dritter 22.600 → 98.500 (davon 10.000 an die nahestehende Crux AI).
- Urteil: Das Geschäftsmodell hat sich von kapitalarm (Search) zu kapitalintensiv (KI-Infrastruktur, Cloud) verschoben. Das ist der zentrale Wandel für die Value-Beurteilung.

### 8. Preissetzungsmacht
- **Search – stark:** Cost-per-click und Paid clicks steigen gleichzeitig: 2023 +1 % / +7 %, 2025 +7 % / +6 %, 9M 2026 +4 % / +11 % (unterjährig). 2022 CPC −1 % bei +10 % Klicks, teils Währungseffekt (nicht beziffert). Die TAC-Rate sank von 22 % (2021) auf 20,3 % (2025; 9M 2026 19,8 %), die Search-TAC-Rate blieb "substantially consistent" (`GOOG_preis_notizen.md`).
- **Network – schwach:** Impressions 2023 −5 %, 2025 −7 %, 9M 2026 −11 %; der höhere CPI (+7 % bzw. +11 %) gleicht den Mengenverlust nur aus, der Umsatz stagniert/fällt.
- **Cloud – wachsend, aber nicht direkt belegt:** Marge 5,2 % → 14,1 % → 23,7 % (2023–2025), 9M 2026 35,1 %; Backlog 560,8 Mrd. (30.09.2026). Preisangaben fehlen; laut Risikofaktoren sind Cloud-Preismodelle "competitive and constantly evolving".
- **Subscriptions:** Wachstum laut Berichten aus mehr Abonnenten, Preiserhöhungen werden nicht erwähnt. **Devices:** "pricing pressures" (GOOG-10-K-2025 S. 12). **Google Play:** Gebühren durch Regulierung und Gerichte begrenzt.
- Steigende Brutto- und EBIT-Margen und ein ROIC über 40 % passen zum Befund. Gesamt: stark im Kern (Search, 56 % des Umsatzes), schwach am Rand (Network, Devices, Play).

### 9. Management
- **Prognosen:** Alphabet gibt keinen Umsatz- oder Gewinnausblick, nur Capex-Spannen (Calls, Sekundärquellen mit URL). 6 bewertbare Prognosen, 4 erreicht; verfehlt wurden die Capex-Prognosen 2025 vom Februar (75 Mrd.) und Juli (85 Mrd.) bei Ist 91.447. Muster: Der Capex-Ausblick wird immer angehoben (2025 dreimal, 2026 zweimal von 175–185 auf 195–205 Mrd.). Mittelfristziele mit Finanzkennzahlen gibt es keine (`GOOG_ziele.csv`: nur ESG-Ziele und die Dividende); die Klimaziele 2030 sind still aus dem 10-K verschwunden.
- **Kapitalallokation 2020–2025:** OCF 640.029, Capex 254.639, Rückkäufe 310.154, Dividenden 17.412 (ab 2024), Akquisitionen 15.343. Ausschüttungen = 85 % des FCF; FCF − Dividenden − Rückkäufe war in jedem Jahr positiv (Summe 57.824). Rückkaufkurse Ø rund 112–189 USD (gerechnet) – deutlich unter dem heutigen Kurs und unter den Emissionskursen 2026 (rund 352–355 USD): billig gekauft, teuer ausgegeben.
- **Kehrtwende 2026 (unterjährig, 9M):** Capex 131.953 + Akquisitionen 34.103 (Wiz 29.467, Intersect 5.868) > OCF 127.149. Finanziert durch netto 76.343 neue Finanzschulden, 42.870 neue Stammaktien (inkl. 10 Mrd. Privatplatzierung an Berkshire Hathaway, ATM-Programm 12,4 Mrd.) und 19.063 Wandelvorzugsaktien (6,25 %). Die Emissionen 2026 entsprechen 20 % der Rückkäufe 2020–2025. Laut Bericht dient das ATM-Programm "primarily" der Deckung von Steuern auf Mitarbeiteraktien – die Aktionäre finanzieren also SBC-Steuern über Verwässerung. Die Rückkauf-Ermächtigung (69,5 Mrd.) bleibt ungenutzt.
- **Akquisitionen:** Mandiant (6.101, 2022) ohne wesentliche Wertminderung. Wiz ist mit 29.467 (davon 22.705 Goodwill) der größte Zukauf der Firmengeschichte; Goodwill Google Cloud 7,7 → 31,6 Mrd. Erfolg offen.
- **Vergütung:** CEO-Award 2026 rund 385 Mio. USD on-target: 32,7 % relative Aktienrendite vs. S&P 100, 45,5 % Wertentwicklung Waymo/Wing (intern bewertet, schwer überprüfbar), 21,8 % zeitbasiert. ROIC, FCF oder Kapitalrendite fehlen als Kennzahl, obwohl Capex das zentrale Thema ist. Positiv: Aktienbesitz-Vorgabe 35 Mio. USD, Clawback seit 2023, ESG-Ermessensbonus 2025 abgeschafft.
- **Kommunikation:** offen bei Fehlern (Pichai 2023 "I take full responsibility"; negativer FCF Q3 2026 klar benannt). Negativ: Kehrtwende bei der Kapitalallokation ohne vorherige Ankündigung im 10-K.
- **Governance:** Dual-Class – Page und Brin halten 52,7 % der Stimmen (Proxy 2026: 27,4 % + 25,3 %), gleiches Stimmrecht wird abgelehnt, Say-on-Pay nur alle drei Jahre. Unabhängiger Chair (Hennessy seit 2018), 7 von 10 Kandidaten unabhängig. EY seit 1999 Prüfer, uneingeschränkte Testate.
- **Directors' Dealings** (secform4.com, `GOOG_directors_dealings.csv`, Dez. 2023–Okt. 2026): nur Verkäufe, keine Käufe aus eigener Tasche. Summe rund 331 Mio. USD, davon Pichai 275,5 Mio. in 48 Verkäufen (regelmäßiger 10b5-1-Plan, letzter am 18.03.2026), Walker 45,9 Mio., Porat 9,8 Mio., Arnold 0,1 Mio. Planmäßige Verkäufe aus Aktienvergütung sind kein starkes Negativsignal, aber es fehlt jedes positive Insidersignal. Page (keine Transaktionen seit 2022) und Brin (Schenkungen) wurden nicht vollständig, Hennessy, Doerr, Shriram und Schindler nicht geprüft.
- Gesamturteil: operativ sehr erfolgreich, bei Capex-Prognosen und Kapitalallokation 2026 jedoch weniger berechenbar; Aktionäre ohne Stimmrecht haben keinen Einfluss.

### 10. Bilanz und Verschuldung
- **Schulden vs. FCF:** Langfristige Schulden 2025 46.547 = 0,64 Jahre FCF 2025 (2021–2024: 0,15–0,24). Alle Finanzschulden 2025 (48.543) = 0,66 Jahre. Unterjährig ist der Nennwert der Anleihen bis 30.09.2026 auf 127.485 gestiegen (12.000 Ende 2024 → 49.085 Ende 2025): das 1,7-fache des FCF 2025 bzw. 1,3-fache der Owner Earnings 2025 nach SBC. Nach Graham (3–4 Jahre) weiterhin unkritisch.
- **Nettoliquidität:** 124.719 (2021) → 75.800 (2025), sinkend. Am 30.09.2026 (unterjährig) Cash und Wertpapiere 265.098 minus Anleihen-Nennwert 127.485 = 137.613 (nach Abzug von Operating und Finance Leases 113.400) – der Cashberg ist durch Emissionen aufgefüllt, nicht durch FCF.
- **Zinsdeckung EBIT/Zinsaufwand:** brutto 109–243 (Tiefstwert 109 in 2025), netto 175–419 → "sehr gut" (≥ 8) mit enormem Abstand. Cashflow-Zinsdeckung nicht berechenbar (gezahlte Zinsen nicht ausgewiesen).
- **Nettoverschuldung/EBITDA:** negativ in allen Jahren (−1,40 bis −0,50) → "sehr stark" (Nettocash).
- **Debt to Equity:** 0,04–0,12 (inkl. Leasing 0,09–0,16) → konservativ.
- **Fälligkeiten (31.12.2025, Nennwert):** 2026: 2.000 (inzwischen getilgt), 2027: 1.000, 2028: 2.676, 2029: 1.764, 2030: 5.500, ab 2031: 36.145 (73,6 %; längste 2075). Kein Klumpen; 2026–2028 zusammen 5.676 gegenüber Cash 126.843.
- **Zinsstruktur:** 99 % fest (31.12.2025); unterjährig 2026 etwas mehr Floating Rate Notes (1,8 Mrd. USD, 2,3 Mrd. AUD) und neu Swaps fest → variabel über 7.000. Refinanzierungszins zuletzt 5,55 % (USD Q3 2026) gegenüber 0,80–2,25 % der Anleihen 2020. Währungsklumpen: 39 % der Anleihen in Fremdwährung (30.09.2026).
- **Covenants und Rating:** keine Covenants, Rating-Trigger oder Sicherheiten genannt; Ratingnoten stehen nicht in den Berichten.
- **Weitere Risiken:** zurückgestellte Bußen/Vergleiche 15.594 (31.12.2025; Android-Busse 5,2 Mrd. USD im Juli 2026 bezahlt); langfristige Steuerverbindlichkeiten 9.531; Waymo-Term-Loan 5.000 (Okt. 2026, SOFR + 5,25 %, ohne Alphabet-Garantie).
- **Urteil:** Bilanz zum Stichtag 2025 außergewöhnlich stark. Das Risiko liegt nicht in den bilanzierten Schulden, sondern im Tempo des Schuldenaufbaus 2026 und in den außerbilanziellen Verpflichtungen (924 Mrd. Abnahme, 130,5 Mrd. Leasing, 98,5 Mrd. Backstops/Garantien), die ein Vielfaches der Finanzschulden ausmachen. Hoher ROE bei schwacher Zinsdeckung liegt nicht vor.

### 11. Liquidität
- **Cash Ratio:** 2,17 (2021) → 1,07 (2024) → 1,23 (2025) – "sehr stark" (≥ 1), aber sinkender Trend bis 2024. **Cash / kurzfristige Finanzschulden:** 2025 63,6 (gedeckt; 2021/22 keine kurzfristigen Finanzschulden).
- **Current Ratio** 2,01, **Quick Ratio** 1,98 (2025) – stark.
- **Cash/Umsatz** 31,5 %, **Cash/OCF** 0,77 (2025; 2021: 54,2 % bzw. 1,52) – der Puffer schrumpfte relativ zum Geschäft.
- **Liquiditätsreserve 31.12.2025:** Cash und Marketable securities 126.843 + ungenutzte Kreditlinien 10.000 = 136.843; dazu CP-Programm bis 25.000 (nichts ausstehend). Gebunden: 5.600 in konsolidierten VIEs (v. a. Other Bets).
- **OCF/Nettogewinn:** 1,21–1,62, 2025 1,25 → "sehr gut" bis "gut". Das bestätigt, dass die FCF-Lücke aus Capex kommt, nicht aus Working Capital.
- **FCF − Dividenden − Rückkäufe:** 2020–2025 jedes Jahr positiv (Tief 714 in 2022; Summe 57.824) – kein Fremdfinanzierungsbedarf bis 2025. 2026 (unterjährig) reicht schon der OCF nicht für Capex; Fremd- und Eigenkapital finanzieren Investitionen und Dividenden.
- **Stresstest Zinsdeckung (Basis 2025, EBIT 129.039, Zinsaufwand brutto 1.183):** EBIT −30 % → 76,4; −50 % → 54,5. Rechenbeispiel mit höheren Schulden und Zinsen (eigene Annahme, Obergrenze): Nennwert 30.09.2026 127.485 × Refinanzierungszins 5,55 % = 7.075 Zinsen p. a. → Deckung 18,2; mit EBIT −30 % 12,8; −50 % 9,1 – auch dann noch "sehr gut". Unterjährig 9M 2026 lag der Zinsaufwand brutto bei 2.778 (Vorjahr 438).
- **Urteil:** Keine Liquiditätsgefahr. Der Trend (FCF negativ 2026, Finanzierung über Kapitalmarkt) macht Alphabet aber erstmals vom Kapitalmarktzugang abhängig, was der Risikobericht selbst nennt (GOOG-10-Q-Q3-2026 S. 62).

### 12. Buchwert je Aktie
- Aktien am Jahresende fehlen in `GOOG.csv`; ersatzweise EK / Ø verwässerte Aktien: 16,20 (2020), 18,57, 19,47, 22,27, 26,12, 33,95 USD (2025). CAGR 2020–2025: 16,0 % → "stark" (≥ 10 %); inklusive kumulierter Dividenden je Aktie (1,41 USD, gerechnet) 16,9 %.
- Der Buchwert wuchs trotz Rückkäufen von 310 Mrd. zweistellig. 2025 trugen allerdings die unrealisierten Beteiligungsgewinne (23.302 vor Steuern) zum Anstieg bei; der Sprung 2025 (+30 %) ist deshalb teils Bewertungseffekt. Für Alphabet ist der Buchwert wegen der hohen Rendite auf das Kapital ohnehin kein guter Wertanker (Kurs/Buchwert 8,2).

### 13. Geschäftsmodell (`GOOG_geschaeftsmodell.json`)
- **Modell:** 73 % des Umsatzes 2025 aus Werbung (294.691 von 402.836: Search, YouTube, Network), 12 % Abos/Play/Geräte, 14,6 % Cloud (9M 2026: 21,1 %), 0,4 % Other Bets. Kein Kunde > 10 %; 48 % USA. Wiederkehrend ja, aber ohne Vertragsbindung im Werbegeschäft; Cloud mit mehrjährigen Verträgen (Backlog 567,7 Mrd. Ende Q3 2026).
- **Moat-Einschätzung der Datei: "breit"** – Netzwerkeffekt (stark), Marke (stark), Skaleneffekte (stark, eigene TPUs), Vertriebs-/Default-Vereinbarungen (mittel, abnehmend), Wechselkosten (mittel; für Nutzer gering, "one click away"), Patente/Technologie (mittel).
- **Abgleich mit den Zahlen:** Für das Bestandsgeschäft passt "breit" zu den Zahlen: ROIC 42–54 % (ohne Goodwill bis 66 %), EBIT-Marge steigend auf 32 %, Bruttomarge steigend, Search mit Preis- und Mengenwachstum, kein Umsatzrückgang. **Spannungen:** (a) Der ROIIC (2025: 19,4 %) und der Kapitalbedarf je Umsatzdollar (ΔIC/ΔUmsatz 1,15) zeigen, dass neues Kapital – vor allem KI-Infrastruktur und Cloud – deutlich weniger verdient als der alte Burggraben. Ob der Moat dorthin übertragbar ist, belegen die Zahlen noch nicht (Cloud-Marge steigend, aber Cloud-ROIC nicht verfügbar). (b) Network zeigt schon heute keinen Moat (Mengenschwund). (c) Die Quelle "Default-Vereinbarungen" wird durch das US-Urteil vom Dez. 2025 beschnitten. (d) Die Datei stuft das Geschäft als "normal" ein; das Dashboard-Kriterium (Spanne der EBIT-Marge 9,5 Pp. > 8 Pp.) wertet Alphabet formal als "schwankend" – hier liegt das aber am Margenanstieg, nicht an Zyklik.
- **Zyklik:** "teilweise" (Werbebudgets korrelieren mit der Konjunktur; Search wuchs in allen Jahren).
- **Risiken laut Datei:** hoch – generative KI verändert die Suche ("may monetize differently"); hoch – Substitution durch KI-Assistenten, Fachsuchen, Shops, soziale Netzwerke; hoch – Regulierung (US-Suchurteil mit Datenteilung, Ad-Tech-Verfahren, EU-Bußen, DMA); mittel – Wettbewerb in Cloud/KI; mittel – Werbeabhängigkeit und Margendruck durch margenschwächere Geschäfte, Strom-/Chip-Engpässe.
- **Fazit:** Der Burggraben des Kerngeschäfts ist in den Zahlen klar sichtbar. Offen ist, ob er (1) die KI-Disruption der Suche übersteht und (2) die Kapitalrenditen auf das neue, viel größere Investitionsvolumen trägt.

### 14. Innerer Wert (`GOOG_bewertung.json`, Rechenlogik `scripts/dashboard.py`)
- **Ausgangsgröße:** Mittel der Owner Earnings 2021–2025 = 81.710 → 6,65 USD je Aktie (12.294 Mio. Aktien). Bewusst vorsichtig: Die Owner Earnings 2025 (121.603) enthalten weder SBC (24.953) noch einen realistischen Maintenance Capex; das 5-Jahres-Mittel entspricht rechnerisch OE 2025 minus SBC minus einem Maintenance Capex von rund 29.300 (`GOOG_bewertung.json`). Strengere Basen laut Datei: OE minus SBC (Ø 2021–2025) 60.723 = 4,94 USD; FCF minus SBC 2025 48.313 = 3,93 USD.
- **Szenarien (10 Jahre Phase 1, danach ewiges Wachstum; Einschätzungen des Bewertungs-Agenten):** pessimistisch g1 1 % / g2 1 % (KI-Capex verdient nicht annähernd den alten ROIC, Suche geschwächt, Verwässerung); Basis g1 7 % / g2 2 % (rund ein Drittel des rechnerisch möglichen Wachstums; ROIIC sinkt, Reinvestition > 100 % des NOPAT 2026, neue Aktien); optimistisch g1 11 % / g2 2,5 % (Cloud wächst profitabel in den Investitionsschub, Backlog 567,7 Mrd., Suche behauptet sich).
- **Ergebnisse je Aktie (Dashboard-Formel, Kurs 278,04 USD):**

| Abzinsung | Pessimistisch | Basis | Optimistisch | Anteil Endwert (Basis) | Marge Basis |
|---|---|---|---|---|---|
| 4,91 % US-Treasury 10 J. (02.11.2026, Dashboard-Hauptsatz) | 171,68 | 357,96 | 588,84 | 79 % | +22 % (verlangt 50 %) |
| 8 % Mindestrendite | 95,90 | 166,12 | 240,42 | 62 % | −67 % |
| 9 % Mindestrendite | 83,91 | 140,59 | 199,26 | 57 % | −98 % |
| 10 % Mindestrendite | 74,59 | 121,54 | 169,32 | 53 % | −129 % |

  Marge = 1 − Kurs / innerer Wert; negativ = Kurs über dem Basiswert.
- **Abhängigkeit vom Diskontsatz:** Basis 358 USD bei 4,91 % vs. 122 USD bei 10 % – Faktor 2,9 bei identischen Annahmen. Bei 4,91 % liegt der Kurs zwischen pessimistischem und Basiswert ("unter dem Wert, aber wenig Marge"; verlangt wären 50 %), bei 8–10 % liegt er sogar über dem optimistischen Wert (240 / 199 / 169 USD). Bei 4,91 % entfallen 68–84 % des Werts auf die Zeit nach Jahr 10.
- **Bewertbarkeit (Dashboard-Prüfung):** "mit Vorsicht bewertbar" – Owner Earnings in 6 von 6 Jahren positiv (✓), Moat breit (✓), Branche "normal" (✓), aber EBIT-Marge schwankt formal um > 8 Pp. (✗, hier durch den Anstieg verursacht) und 79 % des Basiswerts nach Jahr 10 (✗).
- **Reverse DCF (Basis-g2 2 %, 10 Jahre):** Der Kurs setzt ein Owner-Earnings-Wachstum von 4,1 % p. a. bei 4,91 % Abzinsung voraus, 13,7 % bei 8 %, 16,1 % bei 9 %, 18,4 % bei 10 %. Zum Vergleich: bisheriges Wachstum (Dashboard: Ø 2023–2025 vs. Ø 2020–2022) 20,2 % p. a.; möglich aus Reinvestitionsrate × ROIC 23,5 %; tatsächliches NOPAT-Wachstum 2021–2025 13,0 %; ROIIC 2025 19,4 %. Bei 8–10 % verlangt der Kurs also annähernd das NOPAT- bis Owner-Earnings-Wachstum der Vergangenheit – und das auf einer Kapitalbasis, die 2026 mit 195–205 Mrd. Capex und neuen Aktien massiv wächst.
- **Empfindlichkeit der Ausgangsgröße (Basis g1 7 % / g2 2 %):** OE minus SBC (4,94 USD) → 266 / 123 / 104 / 90 USD bei 4,91 / 8 / 9 / 10 %; FCF minus SBC 2025 (3,93 USD) → 212 / 98 / 83 / 72 USD; unbereinigte OE 2025 (9,89 USD) → 533 / 247 / 209 / 181 USD. Die Wahl der Ausgangsgröße (SBC, Maintenance Capex) verschiebt den Wert ähnlich stark wie der Diskontsatz.
- **Gegenproben:** Owner-Earnings-Rendite 2,4 % (normalisiert) bzw. 3,6 % (2025) vs. 4,91 % Treasury; FCF-Rendite 2,1 %. Buchwert je Aktie 33,95 × Ø ROE 2020–2025 (26,7 %) / 4,91 % = 185 USD; bei 9 %: 101 USD.
- **Einordnung:** Bandbreite statt Einzelwert – rund 75–241 USD bei 8–10 % (alle Szenarien), 172–589 USD bei 4,91 %. Der Kurs ist nur mit einer niedrigen, risikofreien Abzinsung oder mit Wachstum nahe der Vergangenheit gedeckt. Keine Kaufempfehlung.

---

## Stärken
- Herausragende Rentabilität: ROIC 42–54 % (ohne Goodwill 48–66 %), ROE nach Buffett 24–32 % ohne Hebel, EBIT-Marge 32 %.
- Ununterbrochenes Umsatzwachstum (17,2 % p. a., kein Rückgangsjahr) und steigende Brutto- und EBIT-Margen.
- Echte Preissetzungsmacht im Kern: Search mit steigendem CPC und steigender Klickzahl (2025 +7 % / +6 %), sinkende TAC-Rate.
- Cloud als zweites profitables Standbein (EBIT 13.910 in 2025, Marge 23,7 %; unterjährig 9M 2026 35,1 %) mit Backlog 560,8 Mrd.
- Bilanz zum Stichtag 2025 sehr stark: Nettoliquidität 75.800, D/E 0,12, Zinsdeckung > 100, 74 % der Anleihen erst ab 2031 fällig, keine Covenants.
- Kapitalrückführung 2020–2025 aus dem FCF finanziert (FCF − Dividenden − Rückkäufe jedes Jahr positiv), Rückkäufe zu Ø 112–189 USD; Aktienzahl −11 %.
- Rendite auf einbehaltene Gewinne 23,6 % (bereinigt rund 19 %), Buchwert je Aktie +16,0 % p. a.
- Offene Kommunikation zu Fehlern und zum negativen FCF Q3 2026.

## Risiken
- **Rendite der KI-Investitionen:** Capex 2025 91.447 (22,7 % vom Umsatz), Ausblick 2026 195–205 Mrd. (1,9 × NOPAT 2025), 2027 "deutlicher Anstieg"; ROIIC 2025 19,4 % und sinkend; ΔIC/ΔUmsatz 1,15 (kapitalintensiv). Abnahmeverpflichtungen 924,4 Mrd., Backstops/Garantien 98,5 Mrd., Leasing nicht begonnen 130,5 Mrd. (30.09.2026).
- **Gewinnqualität:** FCF/NI 0,55 (2025); Nettogewinn 2025 mit 23.302 unrealisierten Beteiligungsgewinnen; SBC rund 25 Mrd. p. a. nicht in den Owner Earnings; Maintenance Capex (14.317) wahrscheinlich deutlich zu tief; verlängerte Server-Nutzungsdauer schont das EBIT; Abschreibungen steigen 2026 stark (+45 % 9M).
- **Kehrtwende der Kapitalallokation 2026:** negativer FCF (9M −4.804), netto 76 Mrd. neue Schulden, 42,9 Mrd. neue Aktien zu rund 352–355 USD, 19,1 Mrd. Wandelvorzugsaktien, keine Rückkäufe; Verwässerung statt Rückkauf, auch zur Deckung von SBC-Steuern.
- **Disruption der Suche** (55,7 % des Umsatzes, Großteil des Gewinns) durch generative KI und KI-Assistenten anderer Anbieter; Monetarisierung von AI Overviews/AI Mode unklar.
- **Regulierung:** US-Suchurteil (Einschränkung der Default-Verträge, Datenteilung; Berufung), Ad-Tech-Verfahren (DOJ, Texas), EU-Bußen und DMA; zurückgestellte Bußen 15.594 (2025).
- **Kostenblöcke außerhalb der Segmente:** Other Bets (−7.515) und Alphabet-level/KI (−16.760) wachsen schneller als das Kerngeschäft (9M 2026: −5.946 bzw. −18.835).
- **Governance:** Dual-Class-Kontrolle von Page/Brin (52,7 % der Stimmen), Vergütung ohne Kapitalrenditeziel, zu 45,5 % an intern bewertete Waymo/Wing-Einheiten gekoppelt; Insider verkaufen nur (rund 331 Mio. USD, davon Pichai 275 Mio.).
- **Akquisitionsrisiko** Wiz (22,7 Mrd. Goodwill, vorläufige Kaufpreisallokation).
- **Bewertung:** Der Kurs liegt bei 8–10 % Abzinsung über allen drei Szenarien; der Wert ist extrem zinsabhängig (Basis 122–358 USD) und hängt bei 4,91 % zu 79 % am Endwert.
- **Datenlücken:** Bilanz 2020 fehlt, kein 10-K für 2021 und 2024 (Preis-Mengen-Zerlegung 2024 fehlt), keine gezahlten Zinsen, keine Aktien am Jahresende, kein Rating, Capex-Prognosen nur aus Sekundärquellen.

## Offene Fragen für die nächste Recherche
1. Welchen ROIC erzielen Cloud und die KI-Infrastruktur auf Segmentebene (Segment-Vermögen bzw. Capex je Segment)? Wie viel der Capex 2025/26 ist tatsächlich Erhaltung, wie hoch wird der Abschreibungsaufwand ab 2027?
2. Wie hoch ist der echte Maintenance Capex bei 6-jähriger Server-Nutzungsdauer und welchen Effekt hätte eine Rückkehr zu kürzeren Nutzungsdauern auf EBIT und Owner Earnings?
3. Wie entwickelt sich die Monetarisierung der Suche mit AI Overviews / AI Mode (CPC, Paid clicks, Anteil der Suchanfragen mit Anzeigen) im Q4 2026 und 2027?
4. Wird Alphabet dauerhaft Nettoemittent? Wie stark verwässern ATM-Programm (bis 40 Mrd.) und die Wandlung der Vorzugsaktien die Aktienzahl (Wandlungsverhältnis, Zeitpunkt)?
5. Welche Risiken stecken in den Backstops/Kreditderivaten (75,7 Mrd.) und Finanzgarantien (22,8 Mrd.) für Dritte, insbesondere gegenüber der nahestehenden Crux AI? Unter welchen Bedingungen werden sie fällig?
6. Wie belastbar ist der Cloud-Backlog (560,8 Mrd.): Kundenkonzentration, Kündbarkeit, Anteil einzelner KI-Labore?
7. Auswirkungen der Auflagen aus dem US-Suchurteil (Default-Verträge, Datenteilung) und dem Ad-Tech-Urteil auf TAC, Umsatz und Marge; Stand der Berufungen.
8. Welche Abzinsung ist angemessen? Die Bewertungsdatei liefert nur die Treasury-Rendite (4,91 %); Kapitalkosten, Rating und durchschnittlicher Schuldzins fehlen.
9. Werthaltigkeit Wiz (Umsatz- und Ergebnisbeitrag, endgültige Kaufpreisallokation) und Entwicklung von Other Bets/Waymo (externe Finanzierung, Bewertung).
10. Fehlende Daten nachtragen: Bilanz 2020 und 10-K für 2021/2024 (Preis-Mengen-Zerlegung 2024), Aktien am Jahresende, offizielle Call-Transkripte für die Capex-Prognosen, Insidertransaktionen von Page, Brin und weiteren Verwaltungsräten.

---

_Hinweis: Diese Auswertung ist eine Analysehilfe und keine Anlageberatung. Die Spannweiten des inneren Werts in Punkt 14 sind modellabhängige Rechenergebnisse aus den Annahmen in `daten/GOOG_bewertung.json`, kein Kursziel. Eine abschließende Bewertung (Preis vs. innerer Wert, Sicherheitsmarge, eigene Wahl des Diskontsatzes) muss separat erfolgen._
