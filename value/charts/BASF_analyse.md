# BASF SE – Value-Analyse 2016–2025

_Analysehilfe, keine Anlageberatung. Stand: 01.11.2026 (aktualisiert um Geschäftsmodell, Verschuldung und Bewertung)._

**Grundlagen:** `daten/BASF.csv` (Quelle je Jahr in der Spalte `quelle`; BASF_Bericht_2017/2019/2021/2023/2025), `charts/BASF_wachstum.csv`, `charts/BASF_umsatz_vs_ebit.md/.png`, `charts/BASF_fundamentaldaten.png`, `charts/BASF_roic.csv` (scripts/roic.py), `charts/BASF_owner_earnings.csv` (scripts/owner_earnings.py), `daten/BASF_segmente.csv`, `daten/BASF_sondereinfluesse.csv`, `daten/BASF_preis_volumen.csv`, `daten/BASF_kapitalallokation.csv`, `daten/BASF_markt.csv` sowie die Notizen `daten/BASF_segmente_notizen.md`, `_roic_notizen.md`, `_owner_earnings_notizen.md`, `_preis_notizen.md`, `_management_notizen.md`, `_kapital_notizen.md`. **Neu eingearbeitet:** `daten/BASF_geschaeftsmodell.json` (Moat, Zyklik, Risiken), `daten/BASF_verschuldung.json` und `daten/BASF_schulden.csv` (Fälligkeiten, Zinsen, Rating, Liquidität), `daten/BASF_bewertung.json` (Szenarien und Abzinsung für den inneren Wert). Alle Kennzahlen unten sind mit pandas aus diesen Dateien gerechnet; der innere Wert folgt der Rechenlogik von `scripts/dashboard.py` (Funktion `dcf`, Abschnitt Innerer Wert). Beträge in Mio. EUR.

---

## Kurzfazit

1. BASF ist über zehn Jahre nicht gewachsen. Der Umsatz stieg von 57.550 auf 59.657 (CAGR +0,4 %), das EBIT fiel von 6.275 auf 1.634 (CAGR −13,9 %), der FCF von 3.572 auf 1.343 (CAGR −10,3 %); der ROIC liegt seit 2023 nur bei 2,4–3,3 %. Die Geschäftsmodell-Datei stuft den Burggraben als "schmal" ein (Verbund, Größe, Agrar-Patente); die Konzernzahlen tragen selbst das nur knapp, am ehesten bei Agricultural Solutions.
2. Die Bilanz ist durch das Rating (A-/A3/A, stabil), keine Covenants, eine ungenutzte Kreditlinie von 6 Mrd. und breit gestreute Fälligkeiten abgesichert. Die Ertragskraft deckt die Schulden aber schwach: EBIT/Zinsaufwand 1,8–2,6 in 2023–2025, Nettoverschuldung/EBITDA 3,7 (2025, zyklisch = riskant); Dividenden und Rückkäufe lagen 2022–2025 jedes Jahr über dem FCF.
3. Der innere Wert hängt fast vollständig am Diskontsatz: Im Basis-Szenario (Owner Earnings 3,26 EUR/Aktie, 0 % / 1,5 % Wachstum) ergeben sich 156 EUR bei 3,35 % (Bund), 85 EUR bei 4,94 % (US-Treasury), 45 EUR bei 8 % und 35 EUR bei 10 % – gegenüber einem Kurs von 53,21 EUR. Der Turnaround (Zhanjiang, Sparprogramm, Ziel 2028) ist in den Jahreszahlen noch nicht zu sehen.

---

## Kennzahlentabelle

| Jahr | Umsatz | EBIT | Netto­gewinn | FCF | EPS verw. (EUR) | Brutto-M. % | EBIT-M. % | Netto-M. % | FCF-M. % | FCF/NI | Owner Earnings | OE/NI | ROE % | ROIC % | ROIC o. GW % | Capex/Umsatz % | Sachanl./Umsatz % | Capex/D&A | LFS/FCF (J.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | 57.550 | 6.275 | 4.056 | 3.572 | 4,41 | 31,8 | 10,9 | 7,0 | 6,2 | 0,88 | 4.455 | 1,10 | 12,5 | 8,6 | 10,4 | 7,2 | 45,9 | 1,05 | 3,5 |
| 2017 | 61.223 | 7.587 | 6.078 | 4.789 | 6,61 | – | 12,4 | 9,9 | 7,8 | 0,79 | 5.951 | 0,98 | 17,5 | 12,0 | 14,6 | 6,5 | 41,3 | 0,98 | 3,2 |
| 2018 | 60.220 | 5.974 | 4.707 | 4.045 | 5,11 | 28,7 | 9,9 | 7,8 | 6,7 | 0,86 | 3.719 | 0,79 | 13,0 | 9,6 | 11,7 | 6,5 | 34,5 | 1,05 | 3,8 |
| 2019 | 59.316 | 4.201 | 8.421 | 3.650 | 9,15 | 27,4 | 7,1 | 14,2 | 6,2 | 0,43 | 3.778 | 0,45 | 19,9 | 6,3 | 7,6 | 6,4 | 33,9 | 1,12 | 4,1 |
| 2020 | 59.149 | −191 | −1.060 | 2.284 | −1,15 | 25,5 | −0,3 | −1,8 | 3,9 | n. a. | 3.623* | n. a. | −3,1 | −0,3 | −0,4 | 5,3 | 30,7 | 0,92 | 6,9 |
| 2021 | 78.598 | 7.677 | 5.523 | 3.713 | 6,00 | 25,2 | 9,8 | 7,0 | 4,7 | 0,67 | 1.473 | 0,27 | 13,1 | 12,6 | 14,7 | 4,5 | 25,2 | 1,12 | 3,7 |
| 2022 | 87.327 | 6.548 | −627 | 3.334 | −0,70 | 24,1 | 7,5 | −0,7 | 3,8 | n. a. | 4.085 | n. a. | −1,5 | 9,7 | 11,3 | 5,0 | 24,1 | 1,29 | 4,6 |
| 2023 | 68.902 | 2.240 | 225 | 2.716 | 0,25 | 24,2 | 3,3 | 0,3 | 3,9 | 12,07 | 3.269 | 14,53 | 0,6 | 3,3 | 3,9 | 7,8 | 32,1 | 1,60 | 6,3 |
| 2024 | 61.444 | 1.810 | 1.298 | 748 | 1,45 | 24,8 | 2,9 | 2,1 | 1,2 | 0,58 | 2.123 | 1,64 | 3,5 | 2,4** | 2,8** | 10,1 | 41,1 | 1,80 | 25,6 |
| 2025 | 59.657 | 1.634 | 1.619 | 1.343 | 1,81 | 24,1 | 2,7 | 2,7 | 2,3 | 0,83 | 993* | 0,61 | 4,7 | 2,5** | 2,9** | 7,2 | 39,6 | 1,28 | 13,8 |

ROE = Nettogewinn / Eigenkapital zum Jahresende. LFS = langfristige Schulden. FCF/NI bei negativem Nettogewinn nicht sinnvoll (n. a.).
\* Owner Earnings 2020 und 2025 wegen der Working-Capital-Abweichung Bilanz vs. Kapitalflussrechnung mit Vorsicht lesen (2020 mit KFR-NWC rund 1,1 Mrd., 2025 rund −98; `BASF_owner_earnings_notizen.md`).
\*\* Das IC 2024 enthält noch Coatings (bis zu 4.039 zu hoch, BASF_Bericht_2025 S. 329); der ROIC 2024/25 ist dadurch zu niedrig ausgewiesen.
2017: Bruttoergebnis nur unangepasst verfügbar (Feld leer). Umsatz/EBIT 2016 inkl. Öl und Gas und Bauchemie (nicht angepasst), ab 2017 angepasst; die Reihe hat Basisbrüche.

**Verschuldung und Liquidität (neu, aus `BASF_schulden.csv`, `BASF_verschuldung.json`, `BASF.csv`):**

| Jahr | EBIT/Zinsaufwand | (OCF + gez. Zinsen)/gez. Zinsen | EBITDA*** | Nettoverschuldung | ND/EBITDA | Finanzschulden | D/E | Cash Ratio | Cash/kurzfr. Finanzschulden | Current Ratio | Quick Ratio | OCF/NI | FCF − Div. − Rückkäufe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | 9,5 | 13,6 | 10.213 | 14.401 | 1,41 | 16.312 | 0,50 | 0,12 | 0,51 | 1,69 | 1,04 | 1,90 | 908 |
| 2017 | 13,5 | 16,4 | 11.649 | 11.485 | 0,99 | 18.032 | 0,52 | 0,44 | 2,62 | 2,09 | 1,40 | 1,45 | 2.034 |
| 2018 | 11,1 | 15,3 | 9.671 | 18.197 | 1,88 | 20.841 | 0,58 | 0,11 | 0,48 | 1,85 | 1,33 | 1,69 | 1.198 |
| 2019 | 6,5 | 12,4 | 7.621 | 15.506 | 2,03 | 18.377 | 0,43 | 0,17 | 0,85 | 1,87 | 1,19 | 0,89 | 711 |
| 2020 | −0,4 | 12,1 | 3.197 | 14.677 | 4,59 | 19.214 | 0,56 | 0,28 | 1,34 | 1,83 | 1,22 | n. a. | −747 |
| 2021 | 15,9 | 16,5 | 10.820 | 14.352 | 1,33 | 17.184 | 0,41 | 0,14 | 0,83 | 1,75 | 1,05 | 1,31 | 682 |
| 2022 | 10,4 | 15,2 | 9.949 | 16.268 | 1,64 | 19.015 | 0,46 | 0,13 | 0,71 | 1,83 | 1,05 | n. a. | −1.069 |
| 2023 | 2,6 | 13,5 | 5.614 | 16.590 | 2,96 | 19.267 | 0,53 | 0,17 | 1,23 | 1,98 | 1,11 | 36,05 | −389 |
| 2024 | 2,0 | 10,3 | 5.251 | 18.781 | 3,58 | 21.761 | 0,59 | 0,17 | 1,13 | 1,83 | 1,03 | 5,35 | −2.286 |
| 2025 | 1,8 | 7,9 | 4.963 | 18.329 | 3,69 | 21.089 | 0,61 | 0,17 | 1,06 | 1,93 | 1,19 | 3,47 | −1.020 |

Zinsaufwand = Zinsaufwendungen brutto inkl. Leasingzinsen, vor Aktivierung von Fremdkapitalkosten (2025: 893, davon 152 aktiviert). Gezahlte Zinsen stehen bei BASF im operativen CF (BASF_Bericht_2025 S. 408). Finanzschulden ohne Leasing (Leasing 2025: 1.553). D/E = Finanzschulden / Eigenkapital (mit Leasing 2025: 0,66). Cash = flüssige Mittel + kurzfristige Wertpapiere. OCF/NI bei negativem oder fast leerem Nettogewinn nicht aussagekräftig.
\*\*\* EBITDA hier = EBIT + planmäßige Abschreibungen (ohne Wertminderungen); in Jahren mit Wertminderungen im EBIT (2020, 2023–2025) ist es dadurch zu niedrig. BASF selbst nennt für 2025 ein EBITDA vor Sondereinflüssen ohne Coatings von 6.550 (`BASF_bewertung.json`, BASF_Bericht_2025 S. 33); damit läge ND/EBITDA 2025 bei 2,80.

**Wachstum 2016–2025 (CAGR über 9 Jahre):**

| Kennzahl | 2016 | 2025 | CAGR | Jahre mit Rückgang (von 9) |
|---|---|---|---|---|
| Umsatz | 57.550 | 59.657 | +0,4 % | 6 |
| EBIT | 6.275 | 1.634 | −13,9 % | 7 |
| Nettogewinn | 4.056 | 1.619 | −9,7 % | 3 |
| Free Cashflow | 3.572 | 1.343 | −10,3 % | 6 |
| EPS verwässert | 4,41 | 1,81 | −9,4 % | 3 |
| NOPAT (roic.py) | 4.949 | 1.285 | −13,9 % | – |

Hinweis: `charts/BASF_wachstum.csv` nennt 8 Rückgangsjahre beim EBIT und 5 beim Nettogewinn bzw. EPS. Mein Zählwert (Vorjahresvergleich der absoluten Zahlen) ergibt 7 bzw. 3. Die Abweichung entsteht durch prozentuale Veränderungen auf negativer Basis (z. B. EBIT 2021 "−4.119 %" nach −191 im Jahr 2020). Inhaltlich gilt: Der Nettogewinn schwankt so stark, dass Rückgangsjahre allein wenig aussagen.

**Markt (zur Einordnung):** Kurs 53,21 EUR (Xetra-Schluss 30.10.2026) × 884,3 Mio. Aktien (Stand 31.12.2025, Rückkauf läuft) = Börsenwert rund 47.054. Das sind das 29,1-fache des Nettogewinns 2025, das 35,0-fache des FCF 2025 (FCF-Rendite 2,9 %), das 1,37-fache des Eigenkapitals 2025. Mit der Nettoverschuldung 2025 (18.329) ergibt sich ein Unternehmenswert von rund 65.383. Gemessen am durchschnittlichen FCF 2016–2025 (3.019) läge die FCF-Rendite bei 6,4 %, gemessen an den normalisierten Owner Earnings 2018–2025 (3,26 EUR je Aktie) bei 6,1 %. Der innere Wert steht in Punkt 13.

---

## Prüfung nach Kriterien

### 1. Wachstum
- Kein Wachstum: Umsatz +0,4 % p. a. Der Umsatz wird vom Preiszyklus getrieben (2021 +32,9 %, 2022 +11,1 %, 2023 −21,1 %), nicht von Mengen. Gewinn, FCF und EPS schrumpfen um rund 10 % p. a., das EBIT um 13,9 %.
- EPS (−9,4 %) fiel etwas weniger als der Nettogewinn (−9,7 %). Die implizite Aktienzahl (Nettogewinn/EPS) sank von 919,7 auf 894,5 Mio., das sind rund 2,7 %. Das kommt aus den Rückkäufen 2022/23 und 2025 (zusammen 1.756). Es gibt keine Verwässerung, aber der Rückkaufeffekt ist klein.

### 2. Beständigkeit
- Zwei Verlustjahre (2020: −1.060, 2022: −627) und ein Beinahe-Nulljahr (2023: 225). Im Abschwung 2019/20 fiel das EBIT von 5.974 auf −191, 2022/23 von 7.677 (2021) auf 2.240. Seit 2023 erholt es sich nicht (2024: 1.810, 2025: 1.634).
- Die Verluste kommen überwiegend aus Abschreibungen: Wertminderungen 2.880 im Jahr 2020 (inkl. Goodwill Chemetall 786) und Wintershall Dea Russland 6.307 im Jahr 2022 (`BASF_sondereinfluesse.csv`). Der FCF blieb in jedem Jahr positiv (Tief 748 im Jahr 2024).

### 3. Gewinnqualität
- Über zehn Jahre liegt der FCF nahe am Nettogewinn: Summe FCF 30.194 vs. Summe Nettogewinn 30.240 (Verhältnis 1,00). Die Einzeljahre schwanken aber stark (0,43 im Jahr 2019 durch den Abgangsgewinn Öl und Gas; 12,07 im Jahr 2023 durch einen fast leeren Nettogewinn).
- Die Owner Earnings summieren sich auf 33.470 (das 1,11-fache des Nettogewinns). Sie fallen aber von 4.455 (2016) auf 2.123 (2024) und 993 (2025). Der Wert 2025 ist wegen der Working-Capital-Abweichung wahrscheinlich zu hoch, mit der KFR-NWC wäre er leicht negativ (−98).
- Die größten bereinigten Sondereinflüsse: Abgangsgewinn Öl und Gas/Wintershall Dea 2019 (+5.684 nach Steuern), Wertberichtigung Wintershall Dea Russland 2022 (−6.307), Wertberichtigungen 2020 (−2.810, dazu Wintershall Dea −791), 2025 Netto-Sondererträge aus den Bundesgarantien Russland (+1.338) und der Verkaufsgewinn Bautenanstrichmittel Brasilien (+400 nach Steuern). Restrukturierung fällt jedes Jahr an und ist nicht bereinigt (2025: −937). Der bereinigte Nettogewinn 2025 liegt laut Skript bei nur 3.
- Der operative Cashflow wird durch Working-Capital-Finanzierung mitgeprägt: Factoring +353 im Jahr 2025 (2024: −359), Lieferantenfinanzierung 117, Edelmetall-Verkauf/Rückkauf +340 (`BASF_verschuldung.json`, BASF_Bericht_2025 S. 409). Ohne Factoring wäre der FCF 2025 entsprechend niedriger gewesen.
- Fazit: Der berichtete Nettogewinn ist durch Beteiligungs- und Portfolioeffekte stark verzerrt. Der FCF ist die verlässlichere Größe, und er ist rückläufig.

### 4. Margen
- Die Bruttomarge fiel von 31,8 % (2016) auf 24,1 % (2025), seit 2021 liegt sie stabil bei rund 24–25 %.
- Die EBIT-Marge fiel von 10,9–12,4 % (2016/17) auf 2,7–3,3 % (2023–2025). Im Mittel lag sie bei 6,6 %, die Standardabweichung bei 4,2 Pp. Das zeigt starke Zyklik bei klar fallendem Trend.
- Die Nettomarge liegt seit 2023 bei 0,3–2,7 %, die FCF-Marge fiel von 6,2–7,8 % (2016–2018) auf 1,2–2,3 % (2024/25).
- Urteil: fallend. Die Lücke zwischen stabiler Bruttomarge und fallender EBIT-Marge spricht für eine Fixkostenlast (Ludwigshafen, Restrukturierung, steigende Abschreibungen), die das Sparprogramm bisher nicht ausgleicht.

### 5. Kapitalrendite
- ROE: 12,5–19,9 % in 2016–2019, danach zwischen −3,1 % und 13,1 %, seit 2023 nur 0,6–4,7 %. Die Eigenkapitalquote lag stabil bei 42–49 % (2025: 45,1 %; Bilanzsumme als Summe der Aktivseite aus `BASF_bilanz.csv`), D/E bei 0,41–0,61. Der ROE ist also kaum durch Hebel aufgebläht; er ist niedrig, weil das Geschäft wenig verdient.
- ROIC (roic.py): 2016 8,6 %, 2017 12,0 %, 2018 9,6 %, 2019 6,3 %, 2020 −0,3 %, 2021 12,6 %, 2022 9,7 %, 2023 3,3 %, 2024 2,4 %, 2025 2,5 %. Median 7,4 %, Mittel 6,7 %. Ohne Goodwill liegt er nur bis zu 2,6 Pp. höher (2025: 2,9 %). Der niedrige ROIC liegt also nicht am Akquisitions-Goodwill, sondern am operativen Geschäft. Ein ROIC dauerhaft über 15 % kam nie vor; das ist kein Muster eines breiten Burggrabens. Selbst wenn das IC 2024 um die vollen 4.039 (Coatings) bereinigt würde, bliebe der ROIC 2024/25 im niedrigen einstelligen Bereich (das ist eine Tendenzaussage; eine exakte Neuberechnung liegt nicht vor).
- ROIC vs. Fremdkapitalkosten: Der Zinsaufwand lag 2023–2025 bei rund 4,2–4,5 % der durchschnittlichen Finanzschulden (brutto inkl. Leasingzinsen, daher leicht überzeichnet); BASF nennt für Bankkredite 3,4 % (2025), die jüngsten EUR-Anleihen rentieren 4,08–4,54 % (`BASF_verschuldung.json`). Der ROIC von 2,4–3,3 % liegt damit seit 2023 unter den Fremdkapitalkosten; der Hebel wirkt derzeit gegen die Aktionäre.
- Reinvestitionsrate: Das IC sank von 57.573 (2016) auf 47.989 (2025), kumuliert dIC −9.584 bei kumuliertem NOPAT 2017–2025 von 29.606. Die Reinvestitionsrate ist also netto negativ (−32 %), das implizite Wachstum damit ebenfalls negativ. Das tatsächliche NOPAT-Wachstum lag bei −13,9 % p. a. Die Einzeljahre schwanken zwischen −500 % und +210 % und sind wegen der Portfolio-Umbauten (Öl und Gas, Bauchemie, Coatings) nicht aussagekräftig.
- ROIIC: Die Jahreswerte reichen von −38 % bis +136 % und sind ungeeignet. Über die ganze Periode: dNOPAT −3.664 bei dIC −9.584. Weniger Kapital ging also mit überproportional weniger Gewinn einher; das neu investierte Kapital (u. a. Zhanjiang, 2024 Capex-Spitze 6.198) verdient bisher erkennbar weniger als der alte ROIC. Belegbar ist die Rendite von Zhanjiang noch nicht, weil der Standort erst Ende 2025 anlief.
- Kapitalbedarf für Wachstum (dIC/dUmsatz): Die Jahreswerte springen zwischen −7,7 und +21,4. Über die Periode stieg der Umsatz um 2.107, das IC sank um 9.584. Die Kennzahl ist bei stagnierendem Umsatz nicht interpretierbar; eine Einstufung (kapitalarm/kapitalintensiv) ist daraus nicht seriös ableitbar. Punkt 7 zeigt die Kapitalintensität direkt.

### 6. Segmente
- **Träger:** Agricultural Solutions, 2025 EBIT 1.342 (vor SE 1.500, +18 %) durch niedrigere Herstellungskosten und Glufosinat-P-Ammonium (BASF_Bericht_2025 S. 79). Surface Technologies 2025 EBIT 1.141, davon aber 555 Sonderertrag (Verkauf Brasilien) und einmalige Kostenerstattungen (S. 76). Industrial Solutions (705) und Materials (635) sind positiv, aber rückläufig (vor SE −21 % bzw. −27 %).
- **Belastung:** Chemicals 2025 EBIT −374 (vor SE −88; 2024: 503) wegen Überkapazitäten, Preisen −8,8 % und Wertberichtigungen (S. 66-67). Sonstige −1.891 (Restrukturierung 595). Nutrition & Care nur 76 (vor SE 133, −51 %).
- Das frühere Kerngeschäft Chemicals/Materials trug 2017 und 2021/22 den Konzern (Chemicals 2017 vor SE 4.233, 2021: 2.974). Heute ist es der Belastungsfaktor. Der Konzern hängt damit an einem Segment (Agrar), das 2025 rund 16 % des Umsatzes stellt (9.587 von 59.657), unterjährig 2026 aber schwächelt (9M-EBIT vor SE 1.098 nach 1.267; Q3 2026 Mengen −17,3 %).
- Umsatzmix 2025 laut Geschäftsmodell-Datei: Materials 21,4 %, Chemicals 16,9 %, Agricultural Solutions 16,1 %, Surface Technologies 15,0 % (durch Edelmetallpreise aufgebläht), Industrial Solutions 14,4 %, Nutrition & Care 10,9 %, Sonstige 5,4 %. Regional: Europa 24,4 Mrd., Nordamerika 16,1 Mrd., Asien-Pazifik 14,8 Mrd., übrige 4,4 Mrd. (BASF_Bericht_2025 S. 6, S. 12).
- Die Segmentzuschnitte 2016/17, 2018–2023 und ab 2024 sind nicht vergleichbar (siehe `BASF_segmente_notizen.md`).

### 7. Kapitalintensität
- Capex/Umsatz: 4,5–7,8 % in 2016–2023 (moderat), Spitze 10,1 % im Jahr 2024 (Zhanjiang), 2025 7,2 %. Das ist moderat und phasenweise intensiv.
- Sachanlagen/Umsatz: 24–46 %, also moderat (20–50 %). 2025 lag der Wert bei 39,6 %.
- Capex/D&A: 0,92–1,29 in 2016–2022, damit wurde die Substanz erhalten. 2023–2025 stieg der Wert auf 1,28–1,80; das waren Wachstumsinvestitionen (Zhanjiang, rund 8,7 Mrd. 2019–2028, BASF_Bericht_2025 S. 18). Für 2026 plant BASF rund 3,3 Mrd. "planmäßig unter Abschreibungsniveau", für 2026–2029 insgesamt 13,0 Mrd. (S. 88). Nach dem Prüfschema Capex < D&A: Substanzverzehr ist nicht belegt, aber auch nicht ausgeschlossen. Plausibler ist "Investitionszyklus/Expansion abgeschlossen" (Zhanjiang fertig) in Verbindung mit Anlagenschließungen in Ludwigshafen. Das ist zu beobachten (16 % der Anlagen Ludwigshafen mit kurz- bis mittelfristigem Wettbewerbsrisiko, S. 173).
- Außerbilanzielle Bindungen: Abnahmeverpflichtungen 20.854 (davon 7.391 im Folgejahr), physische Strom-PPAs 3.987 + 1.038, begonnene Investitionsvorhaben 4.243 (`BASF_verschuldung.json`, BASF_Bericht_2025 S. 389, S. 395).

### 8. Preissetzungsmacht
- Schwach. Der Preiseffekt im Konzern wechselt das Vorzeichen: 2017 +8 %, 2019 −3 %, 2021 +24,8 %, 2023 −10,0 %, 2024 −5,7 %, 2025 −1,7 %. 2024/25 stiegen die Mengen (+1,9 % / +1,5 %), während die Preise fielen; BASF erkauft den Absatz also über den Preis (Überkapazitäten, chinesische Wettbewerber; BASF_Bericht_2025 S. 48, S. 66).
- 2026 steigen die Preise unterjährig deutlich (9M +7,0 %, Q3 +11,7 %), wegen Knappheit infolge des Nahost-Konflikts. Wie 2021 ist das ein externer Effekt. Die EBITDA-Marge vor SE im Q3 2026 blieb bei 10,0 % (Vorjahr 10,0 %); die Preise glichen also vor allem höhere Rohstoffkosten aus.
- Agricultural Solutions zeigt am ehesten Preismacht (2023 Preise +8,2 % bei Mengen −6,5 %), aber mit Gegenbeispielen (2025 −1,2 %, Q3 2026 −4,8 %). Die hohen Preiseffekte bei Surface Technologies kommen aus durchgereichten Edelmetallpreisen.
- Die stabile Bruttomarge von rund 24 % seit 2021 bei fallender EBIT-Marge passt dazu: BASF kann Rohstoffkosten weitergeben, aber keine Marge aufbauen. Die Geschäftsmodell-Datei bestätigt das: geringe Wechselkosten bei Basischemikalien, Preissenkungen bei Performance Chemicals, um Marktanteile zu halten (BASF_Bericht_2025 S. 26-27, S. 48).

### 9. Management
- Prognosetreue: 28 von 42 Jahresprognosen erreicht. Bei den Ergebnis- und Renditekennzahlen sind es nur 14 von 28 (50 %). In den Abschwungjahren 2019, 2020 und 2023 wurde jede Ergebnisprognose verfehlt, das EBITDA-Ziel 2024/25 knapp. Der FCF übertraf die Prognose 2024/25 (2025: 1,34 Mrd. bei Prognose 0,4–0,8 Mrd.).
- Mittelfristziele: Die Finanzziele der Strategie 2018 wurden verfehlt. 2024 wurden sie durch "Winning Ways" ersetzt, dabei wurde die Dividende von 3,40 auf 2,25 EUR gekürzt. Die Ziele für 2028 (EBITDA 9–11 Mrd., ROCE ca. 10 %) liegen weit über dem Stand 2025 (6,6 Mrd., 5,8 %). Projektziele wurden eingehalten (Zhanjiang unter Budget).
- Kapitalallokation 2016–2025: Capex 42.755, Akquisitionen 12.640, Desinvestitionen 8.767, Dividenden 28.416, Rückkäufe 1.756 (`BASF_kapitalallokation.csv`). Die Ausschüttungen von 30.172 entsprechen der FCF-Summe von 30.194; Akquisitionen wurden damit über Verkäufe und Schulden finanziert. Die Dividende lag 2023–2025 über dem FCF (2024: Dividende 3.034 bei FCF 748).
- Neu 2026: Nach dem Coatings-Verkauf wurden zwei Anleihen vorzeitig getilgt (3,125 % 2028 über 750 und 4 % 2029 über 500, 14.08.2026), zusätzlich zu planmäßigen Tilgungen von rund 2,2 Mrd.; parallel läuft ein neues Rückkaufprogramm bis 1,0 Mrd. (Aug. 2026–Apr. 2027) (BASF_Quartalsmitteilung_03-2026 (2) S. 5). Die Coatings-Erlöse fließen also sowohl in Tilgung als auch in Rückkäufe.
- Akquisitionen: Chemetall wurde 2020 mit 786 auf den Goodwill abgeschrieben und 2026 mit Coatings verkauft. Wintershall Dea brachte 2022 eine Russland-Abschreibung von 6.307. Bayer-Agrar (7,5 Mrd.) hat bisher keine Goodwill-Wertminderung und trägt heute das Konzernergebnis.
- Vergütung: Der LTI-Anteil liegt bei 62 % (ROCE, TSR, Haltepflicht 150 %). Bereinigte EBITDA-Ziele wurden aber trotz verfehlter Prognose zu 64–82 % bzw. relativ zu Peers zu 148 % erfüllt.
- Positiv: Fehler werden in den Aktionärsbriefen offen benannt, die Führung ist stabil, und seit Nov. 2023 gab es Insiderkäufe von rund 5,3 Mio. EUR ohne einen Verkauf. Die Käufe des Aufsichtsrats sind allerdings Pflichtkäufe.
- Gesamturteil: Verlässlichkeit mittel bis schwach.

### 10. Bilanz und Verschuldung
- **Schulden vs. FCF:** Langfristige Schulden 2025: 18.481. Mit dem FCF 2025 (1.343) wären sie in 13,8 Jahren zurückgezahlt, 2024 sogar erst in 25,6 Jahren; 2016–2019 waren es 3,2–4,1 Jahre. Mit dem Durchschnitts-FCF 2016–2025 (3.019) wären es 6,1 Jahre. Nach Graham (rund 3–4 Jahre) war die Bilanz bis 2019 solide; heute nur unter der Annahme, dass der FCF wieder auf das Niveau vor 2023 steigt.
- **Nettoverschuldung:** Sie stieg von 14.401 (2016) auf 18.329 (2025; ab 2019 lt. BASF inkl. Leasing nach IFRS 16, Basisbruch). Die Finanzschulden selbst (ohne Leasing) lagen 2025 bei 21.089. Das Eigenkapital lag 2025 mit 34.338 nur leicht über 2016 (32.568).
- **Zinsdeckung EBIT/Zinsaufwand:** 9,5–15,9 in den guten Jahren (2016–2018, 2021/22), aber 2,6 (2023), 2,0 (2024), 1,8 (2025); Tiefstwert −0,4 im Jahr 2020. Nach dem Schema ist der Tiefstwert "gefährlich", das aktuelle Niveau "kritisch" (1–2). Mit dem EBIT vor Sondereinflüssen 2025 (2.887, `BASF_geschaeftsmodell.json`) läge die Deckung bei 3,2 ("prüfen"). Rechnet man die aktivierten Zinsen (152) heraus, steigt sie 2025 nur auf 2,2.
- **Cashflow-Zinsdeckung (OCF + gezahlte Zinsen)/gezahlte Zinsen:** 10,3–16,5 in 2016–2024, Tiefstwert 7,9 im Jahr 2025 (solide, knapp unter "sehr gut"). Der Cashflow trägt die Zinsen also deutlich besser als das EBIT – die Lücke kommt aus hohen Abschreibungen (3,3 Mrd. p. a.) und den Wertminderungen.
- **Nettoverschuldung/EBITDA:** 1,0–2,0 bis 2022 (solide), 2,96 (2023), 3,58 (2024), 3,69 (2025). Für ein zyklisches Geschäft ist das ab 3 "riskant". Mit BASFs EBITDA vor SE ohne Coatings (6.550) sind es 2,80 ("okay"). Unterjährig ist die Nettoverschuldung saisonal höher: 21.281 am 30.06.2025 (4,3-faches EBITDA 2025 nach eigener Definition) gegenüber 18.329 am Jahresende; am 30.09.2026 lag sie nach dem Coatings-Verkauf bei 16.652 (BASF_Quartalsmitteilung_03-2026 (2) S. 9).
- **Debt to Equity:** 0,61 (2025; mit Leasing 0,66) – moderat (0,3–0,8), seit 2021 (0,41) aber steigend.
- **Fälligkeiten (31.12.2025, ohne Leasing):** 2026: 2.608, 2027: 2.645, 2028: 2.102, 2029: 895, 2030: 1.885, ab 2031: 10.954 (BASF_Bericht_2025 S. 375). 2026–2028 zusammen 7.355 gegenüber Cash und Wertpapieren von 2.759. Ein Klumpen ist das wegen der ungenutzten Kreditlinie und des Ratings nicht; 2026 wurden 2028/2029-Anleihen bereits vorzeitig zurückgezahlt.
- **Klumpen:** Konsortialkredit Zhanjiang 4.190 (CNY 34 Mrd. gezogen von 40 Mrd.), rund 20 % der Finanzschulden bei einer einzigen chinesischen Tochter, variabel verzinst, Laufzeit 15 Jahre ab 2023, Tilgungsplan nicht genannt (BASF_Bericht_2025 S. 58, S. 375). CNY-Schulden insgesamt 4.815 (Vorjahr 2.515).
- **Zinsstruktur:** 68,8 % fest (14.507), 31,2 % variabel (6.581, inkl. im Folgejahr fälliger Festzinsanleihen). Variable Zinsrisikoposition −5.497; +1 Pp. kostet rund 34 Mio. vor Steuern (BASF_Bericht_2025 S. 394). Alte, sehr günstige Anleihen (0,25–0,875 %) laufen 2026/27 aus; die Refinanzierung in EUR kostet rund 4 % (Einschätzung des Schulden-Agenten auf Basis der Anleihen 2023 mit 4,08–4,54 %). Der Zinsaufwand wird daher eher steigen.
- **Covenants und Rating:** Keine Financial Covenants und keine Rating-Trigger in den wesentlichen Finanzierungsverträgen (BASF_Bericht_2025 S. 58). Rating S&P A-/A-2, Moody's A3/P-2, Fitch A/F1, alle mit stabilem Ausblick, 2026 bestätigt. Change of Control nur mit gleichzeitiger Herabstufung unter Investment Grade.
- **Pensionen:** Pensionsvermögen 20.290 über dem Anwartschaftsbarwert 18.973, Nettobilanzansatz −8 – kein Belastungsfaktor (BASF_Bericht_2025 S. 381-382).
- **PFAS:** über 8.700 Klagen (Stand Februar 2026), kein Betrag beziffert, Ausgang laut BASF nicht abschätzbar; Vergleich mit US-Wasserversorgern 2024 über 305 (im März 2025 bezahlt) (BASF_Bericht_2025 S. 388). Das ist ein unbeziffertes Bilanzrisiko.
- **Urteil:** Die Finanzierung ist gut strukturiert (Rating, keine Covenants, lange Laufzeiten, Linie). Die Schuldentragfähigkeit aus dem Ergebnis ist aber schwach geworden: Zinsdeckung unter 2 und Nettoverschuldung/EBITDA über 3 passen nicht zu einem A-Rating eines zyklischen Unternehmens auf Dauer; das Rating setzt die Erholung schon voraus. Hoher ROE bei schwacher Zinsdeckung liegt nicht vor – der ROE ist ebenfalls niedrig.

### 11. Liquidität (neu)
- **Cash Ratio:** 0,11–0,44, 2025 0,17 (knapp). **Cash / kurzfristige Finanzschulden:** 2025 1,06 (gedeckt; 2023–2025 jeweils knapp über 1, 2016/2018/2019/2021/2022 darunter).
- **Current Ratio** 1,93 und **Quick Ratio** 1,19 (2025) – solide; hohe Vorräte (12.168) gehören zum Chemiegeschäft.
- **Cash/Umsatz** 4,6 %, **Cash/OCF** 0,49 (2025). BASF hält wenig Cash und verlässt sich auf das CP-Programm (bis 12,5 Mrd. USD) mit der Kreditlinie als Backup.
- **Liquiditätsreserve:** Cash und Wertpapiere 2.759 + ungenutzte syndizierte Linie 6.000 (bis 2030) = 8.759 per 31.12.2025, gegenüber Fälligkeiten 2026 von 2.608. Gebundenes Cash nur 20 (Russland). Unterjährig sinkt das Cash deutlich (30.09.2025: 1.859), der OCF H1 2026 war negativ (−273) wegen Forderungs- und Vorratsaufbau.
- **OCF/Nettogewinn:** In normalen Jahren 1,3–1,9 (sehr gut), 2019 0,89 (Abgangsgewinn im Nettogewinn). Seit 2023 sehr hoch (3,5–36), weil der Nettogewinn fast leer ist – das zeigt keine Stärke des Cashflows, sondern die Schwäche des Gewinns.
- **FCF − Dividenden − Rückkäufe:** 2016–2019 und 2021 positiv, 2020 (−747), 2022 (−1.069), 2023 (−389), 2024 (−2.286), 2025 (−1.020) negativ. Summe 2016–2025: nur +22. Seit 2022 besteht in jedem Jahr ein Fremdfinanzierungsbedarf für die Ausschüttungen.
- **Stresstest Zinsdeckung (Basis 2025: EBIT 1.634, Zinsaufwand 893):** EBIT −30 % → 1,28; EBIT −50 % → 0,91 (gefährlich); mit zusätzlich +1 Pp. Zins (+34) → 1,23 bzw. 0,88. Auf Basis EBIT vor SE (2.887): −30 % → 2,26, −50 % → 1,62. Ein weiterer Abschwung würde das EBIT also unter die Zinslast drücken; liquiditätsseitig ist das wegen des OCF (2025: 5.610) und der Reserve tragbar, ertragsseitig nicht.
- **Urteil:** Kurzfristig keine Liquiditätsgefahr (Linie, Rating, Kapitalmarktzugang, keine Covenants). Strukturell ist die Ausschüttungspolitik seit 2022 nicht aus dem FCF gedeckt.

### 12. Geschäftsmodell (neu: `BASF_geschaeftsmodell.json`)
- **Modell:** Größter Chemiekonzern der Welt, fast ausschließlich B2B mit rund 75.000 Kunden. Verdient wird an der Spanne zwischen Verkaufspreis und Rohstoff-/Energiekosten; bei Basis- und Zwischenprodukten bestimmen Rohstoffkosten, Kapazitäten und Weltmarkt den Preis. Keine Abos oder Lizenzen; Nachfrage wiederkehrend, aber ohne vertragliche Bindung (BASF_Bericht_2025 S. 11-14, S. 25-28, S. 154-155).
- **Moat-Einschätzung der Datei: "schmal".** Quellen: Verbundstandorte (mittel), Skaleneffekte/Top-3-Positionen in > 80 % der Geschäftseinheiten (mittel), Patente/Technologie (mittel, v. a. Agrar), Zulassungen Pflanzenschutz (schwach), Wechselkosten (schwach), Kostenvorteil (schwach – Wettbewerber in Asien, Nordamerika, Nahost mit günstigerer Energie), Marke (schwach).
- **Abgleich mit den Zahlen:** Die Datei begründet "schmal" selbst mit einem ROCE von nur 5,1 % / 5,8 % (2024/25) und nennt "höchstens" einen schmalen Graben. Die Zahlen hier sind noch kritischer: ROIC Median 7,4 %, nie dauerhaft über 15 %, seit 2023 2,4–3,3 % und damit unter den Fremdkapitalkosten; EBIT-Marge 10,9 % → 2,7 %; Preiseffekte wechseln das Vorzeichen; Mengen stiegen 2024/25 nur bei fallenden Preisen. **Widerspruch:** Auf Konzernebene stützen ROIC und Margen keinen Moat – auch keinen schmalen. Die Einschätzung "schmal" ist nur für Teile haltbar: Agricultural Solutions (EBIT vor SE 1.500, Preiserhöhung 2023 trotz Mengenrückgang) und einzelne integrierte Wertschöpfungsketten (MDI laut Datei; dafür liegen hier keine Segmentrenditen vor). Die Verbund- und Skalenvorteile sind real, werden aber durch den Energiekostennachteil Europas (Europa 24,4 Mrd. Umsatz, größte Region) aufgezehrt.
- **Zyklik:** zyklisch (`branche_typ`). EBIT vor SE 7.768 (2021) → 3.806 (2023) → 2.887 (2025); Abnehmer (Chemie, Auto, Bau) sind selbst konjunkturabhängig, Agrar zusätzlich wetterabhängig.
- **Risiken laut Datei:** hoch – Wettbewerb aus China/Nahost/Nordamerika mit globalen Überkapazitäten (Chemicals-Preise 2025 −8,8 %); hoch – Energie- und Standortkosten Europa (Stilllegungen Ludwigshafen, Wertminderung Monomers 318 im Jahr 2026); mittel – Regulierung/CO2-Preise/Zölle, Substitution fossiler Rohstoffe und von Abgaskatalysatoren durch Elektromobilität (Einschätzung), Technologierisiko Batteriematerialien, Geopolitik.
- **Fazit der Datei, das ich teile:** "robust im Bestand, aber nicht robust in der Rendite".

### 13. Innerer Wert (neu: `BASF_bewertung.json`, Rechenlogik `scripts/dashboard.py`)
- **Ausgangsgröße:** Owner Earnings, normalisiert über 8 Jahre (2018–2025, ein ganzer Zyklus): Mittel 2.883 = 3,26 EUR je Aktie (884,3 Mio. Aktien per 31.12.2025). Die Datei begründet die 8 Jahre: 2016/17 enthalten noch Öl und Gas und ein Zyklushoch, 5 Jahre würden Boom und Tal ungleich gewichten. Vorbehalte laut Datei: Mit Cashflow-NWC wäre das Mittel rund 2.794 (−3 %); 2018/19 enthalten noch Öl und Gas, 2024/25 noch Coatings – das spricht für einen etwas tieferen Ausgangswert. Das Mittel der letzten 3 Jahre liegt nur bei 2.128 (mit Cashflow-NWC rund 1.650).
- **Szenarien (10 Jahre Phase 1, danach ewiges Wachstum):** pessimistisch g1 −2,5 % / g2 0,5 % (Erosion in Europa, Owner Earnings fallen auf Talniveau); Basis g1 0 % / g2 1,5 % (Reinvestitionsrate negativ, Capex 2026–2029 etwa auf Abschreibungsniveau, Erholung 2026 knappheitsgetrieben und nicht fortgeschrieben); optimistisch g1 3 % / g2 2 % (Teilerreichung der Ziele 2028, Sparprogramm, Zhanjiang, Rückkäufe). Alle Wachstumsraten sind Einschätzungen des Bewertungs-Agenten.
- **Ergebnisse je Aktie (Dashboard-Formel, Kurs 53,21 EUR):**

| Abzinsung | Pessimistisch | Basis | Optimistisch | Anteil Endwert (Basis) |
|---|---|---|---|---|
| 3,35 % Bundesanleihe 10 J. (27.10.2026)† | 88,19 | 155,97 | 270,11 | 82 % |
| 4,94 % US-Treasury 10 J. (30.10.2026, Dashboard-Hauptsatz) | 57,62 | 84,64 | 123,32 | 70 % |
| 8 % Mindestrendite | 35,10 | 45,46 | 59,85 | 52 % |
| 9 % Mindestrendite | 31,22 | 39,56 | 51,16 | 47 % |
| 10 % Mindestrendite | 28,14 | 35,04 | 44,65 | 43 % |

  † Der Bundsatz ist im Dashboard nicht als Abzinsung hinterlegt (dort nur US-Treasury mit Untergrenze 4 % sowie 8/9/10 %); die Zeile ist mit derselben Formel gerechnet und dient nur zur Sensitivität. Er liegt unter der Untergrenze von 4 %, die das Dashboard nach Buffetts Warnung vor Tiefstzinsen setzt.
- **Abhängigkeit vom Diskontsatz:** Der Basiswert sinkt von 156 EUR (3,35 %) über 85 EUR (4,94 %) auf 45 EUR (8 %) und 35 EUR (10 %) – ein Faktor von 4,5 zwischen dem niedrigsten und höchsten Satz, bei identischen Owner Earnings und Wachstumsannahmen. Bei 4,94 % liegt selbst der pessimistische Wert (57,62) über dem Kurs; bei 9–10 % liegt selbst der optimistische Wert (51,16 / 44,65) darunter. Ob BASF "unter dem Wert" notiert, ist also keine Frage des Geschäfts, sondern der verlangten Rendite. Die Sensitivitätstabelle im Basis-Szenario (g1 −4 % bis +4 %, Abzinsung 2,94–6,94 %) reicht von 40 bis 289 EUR.
- **Dashboard-Urteil beim Hauptsatz 4,94 %:** Basiswert 84,64 EUR, Sicherheitsmarge 37 % bei verlangten 50 % ("unter dem Wert, aber wenig Marge"). Die US-Treasury-Rendite enthält keine Risikoprämie; deshalb verlangt das Dashboard dort 50 % Marge. Bei 8 % Mindestrendite (verlangte Marge 30 %) liegt der Kurs 17 % über dem Basiswert.
- **Bewertbarkeit (Dashboard-Prüfung):** "mit Vorsicht bewertbar" – Owner Earnings in 10 von 10 Jahren positiv (✓), aber zyklisch (✗), Moat schmal (½), Branche zyklisch (½), 70 % des Basiswerts aus der Zeit nach Jahr 10 (½).
- **Reverse DCF (Basis-g2, 10 Jahre):** Der Kurs von 53,21 EUR setzt bei 4,94 % Abzinsung ein Wachstum der Owner Earnings von −5,4 % p. a. voraus, bei 8 % +2,1 %, bei 9 % +4,1 %, bei 10 % +5,9 %. Zum Vergleich: Die Owner Earnings fielen vom Mittel 2016–2018 (4.708) auf das Mittel 2023–2025 (2.128), das sind −10,7 % p. a.; das aus ROIC × Reinvestition mögliche Wachstum ist 0 % (Reinvestitionsrate negativ). Bei 4,94 % preist der Markt also weniger als null, aber mehr als den bisherigen Rückgang ein; bei 8–10 % verlangt der Kurs Wachstum, das BASF in den letzten zehn Jahren nicht gezeigt hat.
- **Gegenproben (Dashboard):** Owner-Earnings-Rendite 6,1 % auf den Kurs vs. 4,94 % US-Treasury. Buchwert je Aktie 38,41 EUR (EK 2025 / Ø verwässerte Aktien) × Ø-ROE 2016–2025 8,0 % / 4,94 % = 62,37 EUR (in der Bandbreite bei 4,94 %); bei 9 % wären es 34,23 EUR.
- **Empfindlichkeit der Ausgangsgröße (gleiche Formel, Basis-Szenario, Werte aus der Datei):** Mit dem Cashflow-NWC-Mittel 2.794 ergeben sich 82,03 EUR (4,94 %) bzw. 38,34 EUR (9 %); mit dem 3-Jahres-Mittel 2.128 nur 62,48 / 29,20 EUR; mit 1.650 (3 Jahre, Cashflow-NWC) 48,44 / 22,64 EUR. Die Kernfrage der Datei – ist das Tal 2023–2025 zyklisch oder strukturell? – verschiebt den Wert damit ähnlich stark wie der Diskontsatz.
- **Einordnung:** Bandbreite statt Einzelwert, rund 28–123 EUR je nach Szenario und Satz 4,94–10 % (mit Bundsatz bis 270 EUR). Keine Kaufempfehlung.

---

## Stärken
- Der FCF war in allen zehn Jahren positiv, auch 2020 und 2022 (Tief 748 im Jahr 2024). Über zehn Jahre deckt der FCF den Nettogewinn (1,00).
- Solide Finanzierungsstruktur: Rating A-/A3/A mit stabilem Ausblick (2026 bestätigt), keine Covenants und keine Rating-Trigger, ungenutzte Kreditlinie 6 Mrd. bis 2030, 10.954 der Finanzschulden erst ab 2031 fällig, 68,8 % festverzinst, Pensionen ausfinanziert. Cashflow-Zinsdeckung im Tief noch 7,9.
- Schuldenabbau 2026: Nettoverschuldung 30.09.2026 bei 16.652 (Jahresende 2025: 18.329), zwei Anleihen vorzeitig getilgt.
- Agricultural Solutions ist ein stabilerer Ergebnisträger mit Hinweisen auf Preismacht (2025 EBIT vor SE 1.500, +18 %) und dem einzigen belastbaren Moat-Element (Patente, Zulassungen, Pipeline > 7,5 Mrd. Umsatzpotenzial bis 2034 laut Geschäftsmodell-Datei).
- Der große Investitionszyklus ist abgeschlossen: Zhanjiang wurde unter Budget fertig, die Capex sollen ab 2026 unter die Abschreibungen fallen (Plan 2026 rund 3,3 Mrd., BASF_Bericht_2025 S. 88). Das kann den FCF entlasten.
- Das Portfolio wird bereinigt (Öl und Gas, Bauchemie, Coatings verkauft), dazu kommen Anlagenschließungen in Ludwigshafen (> 200 Mio. EUR Fixkosten p. a. weniger) und das Sparprogramm (> 2,3 Mrd. EUR p. a. bis Ende 2026, laut Management).
- Insider kaufen seit Nov. 2023 (rund 5,3 Mio. EUR) ohne Verkäufe. Die Führung ist stabil, Fehler werden offen kommuniziert.
- Owner-Earnings-Rendite auf den Kurs 6,1 % (normalisiert 2018–2025) gegenüber 4,94 % US-Treasury.

## Risiken
- Strukturell fallende Rentabilität: EBIT-Marge 10,9 % → 2,7 %, ROIC seit 2023 bei 2,4–3,3 % und damit unter den Fremdkapitalkosten (Zinsaufwand rund 4,2–4,5 % der Finanzschulden, neue EUR-Anleihen 4,08–4,54 %).
- Moat nur schmal und auf Konzernebene in den Zahlen nicht sichtbar; fehlende Preismacht im Kerngeschäft (Chemicals, Materials), globale Überkapazitäten und Konkurrenz aus China/Nahost (Risikostufe "hoch" laut Geschäftsmodell-Datei). Der Preisanstieg 2026 ist knappheitsgetrieben (Nahost) und kann wie 2021–2023 wieder kippen.
- Energie- und Standortnachteil Europa (größte Umsatzregion, 24,4 Mrd.), weitere Stilllegungen und Wertminderungen möglich (Monomers 318 im Jahr 2026).
- Schwache Ergebnis-Schuldendeckung: EBIT/Zinsaufwand 1,8 (2025), Tiefstwert −0,4 (2020); Nettoverschuldung/EBITDA 3,7 (zyklisch = riskant), unterjährig höher. Im Stresstest (EBIT −50 %) fällt die Zinsdeckung unter 1. Steigender Refinanzierungszins, wenn die 0,25–0,875 %-Anleihen 2026/27 auslaufen.
- Klumpen Zhanjiang-Kredit (4.190, rund 20 % der Finanzschulden, variabel, CNY, Tilgungsplan unbekannt).
- Die Ausschüttungen sind nicht aus dem FCF gedeckt: FCF minus Dividenden und Rückkäufe seit 2022 jedes Jahr negativ (2024: −2.286). Die FCF-Prognose 2026 von 1,5–2,3 Mrd. liegt nahe an der Dividende von rund 2 Mrd.; dazu kommt das neue Rückkaufprogramm über 1,0 Mrd.
- PFAS: über 8.700 Klagen, kein Betrag beziffert, Ausgang laut BASF nicht abschätzbar (BASF_Bericht_2025 S. 388).
- Außerbilanzielle Verpflichtungen: Abnahmeverpflichtungen 20.854, PPAs rund 5,0 Mrd.
- Akquisitionshistorie mit hohen Wertvernichtungen (Wintershall Dea 6.307, Chemetall 786, Batteriematerialien).
- Prognosen werden in Abschwüngen durchweg verfehlt. Die Ziele 2028 erfordern eine Verdoppelung des ROCE.
- Bewertung: Der innere Wert ist extrem diskontsatzabhängig (Basis 35–156 EUR) und hängt bei niedrigen Sätzen zu 70–82 % am Endwert; ob das Tal 2023–2025 strukturell ist, verschiebt ihn ähnlich stark.
- Datenqualität: mehrere Basisbrüche (Öl und Gas, Bauchemie, Coatings, IFRS 16); Owner Earnings 2020/2025 und ROIC 2024/25 sind nur eingeschränkt belastbar; das EBITDA aus den Jahreszahlen enthält Wertminderungen.

## Offene Fragen für die nächste Recherche
1. Welchen EBITDA- und FCF-Beitrag liefert Zhanjiang 2026/27 tatsächlich, und welchen ROIC erzielt das neue Kapital (rund 8,7 Mrd.)? Wie sieht der Tilgungsplan des Zhanjiang-Kredits (4.190) aus, und ist er durch die Muttergesellschaft garantiert?
2. Wie hoch ist der ROIC 2024/25 ohne Coatings, wenn die Coatings-Schulden 2024 bekannt sind (Aufgliederung des IC fehlt)?
3. Sind die Capex unter Abschreibungsniveau ab 2026 nachhaltig, oder droht Substanzverzehr in Ludwigshafen (16 % der Anlagen mit Wettbewerbsrisiko)?
4. Wie viel des Preisanstiegs 2026 bleibt als Marge, wenn die Knappheit durch den Nahost-Konflikt endet? Wie sieht die Q4- und Jahreszerlegung 2026 aus?
5. Ist die Dividende von 2,25 EUR dauerhaft aus dem FCF gedeckt? Wie viel der Coatings-Erlöse geht insgesamt in Tilgung, wie viel in Rückkäufe (mind. 4 Mrd. bis 2028)?
6. Welche Abzinsung ist für BASF angemessen? Die Bewertungsdatei liefert nur risikofreie Sätze (4,94 % US, 3,35 % Bund); ein von BASF genannter WACC oder Kapitalkostensatz (Maßstab für ROIC und das ROCE-Ziel von ca. 10 %) fehlt in den Dateien.
7. PFAS-Risiko: Gibt es Rückstellungen, Vergleiche oder belastbare Größenordnungen? Wie entwickelt sich die Zahl der Klagen nach Februar 2026?
8. Gesamt-Durchschnittszins der Finanzschulden (BASF nennt nur den Bankkreditzins 3,4 %) und erwarteter Zinsaufwand nach Auslaufen der Niedrigzinsanleihen 2026/27.
9. Moat auf Segmentebene: ROIC/ROCE je Segment, besonders Agricultural Solutions und die MDI-Kette, um die Einschätzung "schmal" mit Zahlen zu unterlegen. Wie entwickelt sich der Wettbewerb in Agrar (China, Generika Glufosinat)? Die Konkurrenzvergleiche (`BASF_konkurrenz.csv`) sind hier nicht ausgewertet.
10. Aktuelle Aktienzahl nach den laufenden Rückkäufen (die Bewertung rechnet mit 884,3 Mio. per 31.12.2025) und Aktien am Jahresende für eine Buchwert-je-Aktie-Reihe (in `BASF.csv` fehlen sie; verwässerte Ø-Aktien nur ab 2020).
11. Fehlende Prognose-Ist-Vergleiche 2018, 2020, 2022 und 2024 (Berichte dieser Jahre fehlen) und die Durchschnittskurse der Rückkäufe.

---

_Hinweis: Diese Auswertung ist eine Analysehilfe und keine Anlageberatung. Die Spannweiten des inneren Werts in Punkt 13 sind modellabhängige Rechenergebnisse aus den Annahmen in `daten/BASF_bewertung.json`, kein Kursziel. Eine abschließende Bewertung (Preis vs. innerer Wert, Sicherheitsmarge, eigene Wahl des Diskontsatzes) muss separat erfolgen._
