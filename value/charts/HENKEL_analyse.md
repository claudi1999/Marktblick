# Henkel AG & Co. KGaA – Value-Analyse 2016–2025

_Analysehilfe, keine Anlageberatung. Stand: 11.11.2026._

**Grundlagen:** `daten/HENKEL.csv` (Quelle je Jahr in der Spalte `quelle`; 2017/2019/2021/2023/2025-annual-report, gerade Jahre nur als Vorjahresspalten), `charts/HENKEL_wachstum.csv`, `charts/HENKEL_umsatz_vs_ebit.md/.png`, `charts/HENKEL_fundamentaldaten.png`, `charts/HENKEL_roic.csv` (scripts/roic.py), `charts/HENKEL_owner_earnings.csv` (scripts/owner_earnings.py), `daten/HENKEL_segmente.csv`, `_sondereinfluesse.csv`, `_preis_volumen.csv`, `_kapitalallokation.csv`, `_akquisitionen.csv`, `_prognosen.csv`, `_ziele.csv`, `_verguetung_kennzahlen.csv`, `_directors_dealings.csv`, `_schulden.csv`, `_quartale.csv`, `_markt.csv` sowie die Notizen `_segmente_notizen.md`, `_roic_notizen.md`, `_owner_earnings_notizen.md`, `_preis_notizen.md`, `_management_notizen.md`, `_kapital_notizen.md` und die Dateien `_geschaeftsmodell.json`, `_verschuldung.json`, `_bewertung.json`. Alle Kennzahlen unten sind mit pandas aus diesen Dateien gerechnet. Der innere Wert folgt der Rechenlogik von `scripts/dashboard.py` (Funktion `dcf`, Reverse DCF, Gegenproben). Beträge in Mio. EUR. EPS und Dividende gelten je **Vorzugsaktie**.

**Datenlücken vorab:** Die Geschäftsberichte der geraden Jahre (2018, 2020, 2022, 2024) liegen nicht vor. Diese Jahre stammen aus den Vorjahresspalten der Folgeberichte. Die Preis/Mengen-Zerlegung fehlt für 2016, 2018 und 2020. Die **Bruttomarge springt 2023→2024 von 44,9 % auf 50,1 %** (Mehrjahresübersicht 2025-annual-report S. 483). Gleichzeitig steigt die Vertriebskosten-Quote von 26,3 % auf 28,1 %. Vermutlich ist das eine Umgliederung, belegt ist es nicht, weil der Bericht 2024 fehlt. Die Bruttomarge wird deshalb **nicht über 2024 hinweg verglichen**.

---

## Kurzfazit

1. Henkel ist ein solides, aber seit zehn Jahren nicht wachsendes Unternehmen: Der Umsatz stieg von 18.714 auf 20.495 (CAGR +1,0 %). EBIT (+0,2 %), Nettogewinn (−0,1 %) und NOPAT (0,0 %) traten auf der Stelle, der FCF fiel (−2,4 %). Das investierte Kapital wuchs um 2.788, fast nur über Akquisitionen und Goodwill, mit einem ROIIC von 0,2 %. Die Rendite auf einbehaltene Gewinne liegt bei nur 0,8 %.
2. Das operative Geschäft ist hochwertig: Der ROIC ohne Goodwill liegt bei 18–35 % (Ø 27 %), Capex machen nur rund 3 % vom Umsatz aus, und der FCF deckt über zehn Jahre den Nettogewinn (1,07). Adhesive Technologies trägt mit 16,7 % bereinigter Marge (2025) und 56 % des Segmentergebnisses. Die Bilanz war Ende 2025 praktisch schuldenfrei: Nettofinanzguthaben 109, Zinsdeckung im Tief 19, Rating A/A2.
3. 2026 ändert sich das Profil: Die Akquisitionswelle von rund 5,3 Mrd. (ATP, Not Your Mother's, OLAPLEX, Stahl) dreht die Nettofinanzposition von +109 auf −1.855 (30.06.2026), noch ohne OLAPLEX und Stahl. Ob diese Zukäufe mehr verdienen als die bisherigen (ROIIC nahe null), ist die zentrale offene Frage. Im Basis-Szenario der Bewertungsdatei liegt der innere Wert bei 150 EUR (4,98 % US-Treasury) bzw. 56–75 EUR (8–10 % Mindestrendite), gegenüber einem Kurs von 87,10 EUR.

---

## Kennzahlentabelle

| Jahr | Umsatz | EBIT | Netto­gewinn | FCF | EPS verw. (EUR) | Brutto-M. % | EBIT-M. % | Netto-M. % | FCF-M. % | FCF/NI | Owner Earnings | OE/NI | ROE % | ROIC % | ROIC o. GW % | Capex/Umsatz % | Sachanl./Umsatz % | Capex/D&A | LFS/FCF (J.) | BVPS (EUR) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | 18.714 | 2.775 | 2.053 | 2.293 | 4,74 | 47,9 | 14,8 | 11,0 | 12,3 | 1,12 | 2.100 | 1,02 | 13,6 | 11,8 | 33,7 | 3,0 | 15,4 | 1,11 | 1,4 | 34,65 |
| 2017 | 20.029 | 3.055 | 2.519 | 1.768 | 5,81 | 46,7 | 15,3 | 12,6 | 8,8 | 0,70 | 2.009 | 0,80 | 16,3 | 12,5 | 34,9 | 3,5 | 15,0 | 1,12 | 1,7 | 35,63 |
| 2018 | 19.899 | 3.116 | 2.314 | 1.861 | 5,34 | 46,0 | 15,7 | 11,6 | 9,4 | 0,80 | 2.135 | 0,92 | 13,7 | 12,3 | 32,8 | 4,2 | 15,7 | 1,51 | 0,8 | 38,95 |
| 2019 | 20.114 | 2.899 | 2.085 | 2.564 | 4,81 | 45,9 | 14,4 | 10,4 | 12,7 | 1,23 | 2.399 | 1,15 | 11,3 | 10,6 | 27,5 | 3,4 | 16,4 | 1,16 | 0,8 | 42,65 |
| 2020 | 19.250 | 2.019 | 1.408 | 2.365 | 3,25 | 46,1 | 10,5 | 7,3 | 12,3 | 1,68 | 1.870 | 1,33 | 7,9 | 7,4 | 20,0 | 3,7 | 16,6 | 1,23 | 0,7 | 40,93 |
| 2021 | 20.066 | 2.213 | 1.634 | 1.494 | 3,78 | 44,7 | 11,0 | 8,1 | 7,4 | 0,91 | 1.453 | 0,89 | 8,3 | 8,5 | 24,4 | 3,2 | 16,8 | 1,12 | 1,0 | 45,40 |
| 2022 | 22.397 | 1.810 | 1.259 | 654 | 2,95 | 41,8 | 8,1 | 5,6 | 2,9 | 0,52 | 890 | 0,71 | 6,3 | 6,4 | 18,0 | 2,6 | 14,8 | 1,00 | 2,8 | 47,58 |
| 2023 | 21.514 | 2.011 | 1.318 | 2.647 | 3,15 | 44,9 | 9,3 | 6,1 | 12,3 | 2,01 | 1.745 | 1,32 | 6,6 | 6,8 | 19,6 | 2,8 | 14,8 | 1,10 | 0,7 | 47,51 |
| 2024 | 21.586 | 2.831 | 2.007 | 2.494 | 4,80 | 50,1* | 13,1 | 9,3 | 11,6 | 1,24 | 1.979 | 0,99 | 9,2 | 10,0 | 30,9 | 2,9 | 14,7 | 1,12 | 0,8 | 51,82 |
| 2025 | 20.495 | 2.816 | 2.035 | 1.842 | 4,92 | 50,8* | 13,7 | 9,9 | 9,0 | 0,91 | 1.941 | 0,95 | 9,9 | 9,9 | 30,5 | 3,4 | 15,5 | 1,31 | 0,8 | 50,38 |

ROE = Nettogewinn / Eigenkapital zum Jahresende. LFS = langfristige Finanzschulden. BVPS = Eigenkapital / Aktien am Jahresende (Stamm + Vorzug ohne eigene Aktien).
\* Bruttomarge 2024/25 nicht mit 2016–2023 vergleichbar (vermutlich Umgliederung, siehe oben). Der Abstand zwischen Bruttomarge und EBIT-Marge springt ebenfalls von 35,6 Pp. (2023) auf 37,0 Pp. (2024), was zur Umgliederungs-These passt.
Das Owner-Earnings-Tief 2022 (890) kommt aus dem Working-Capital-Aufbau (Vorräte 3.180) und dem Margentief. 2019 ist das erste Jahr mit IFRS 16 (Nutzungsrechte im IC, rund +0,5 Mrd.).

**Verschuldung und Liquidität (aus `HENKEL_schulden.csv`, `HENKEL_verschuldung.json`, `HENKEL.csv`):**

| Jahr | EBIT/Zinsaufwand | OCF/gez. Zinsen** | EBITDA*** | Nettofinanzschulden (Henkel) | NFS/EBITDA | Nettoschulden inkl. Leasing | dto./EBITDA | Finanzschulden | D/E | Cash Ratio | Cash/kurzfr. FS | Current Ratio | Quick Ratio | OCF/NI | FCF − Div. − Rückkäufe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | 111,0 | 109,6 | 3.277 | 2.301 | 0,70 | 2.351 | 0,72 | 3.725 | 0,25 | 0,20 | 3,27 | 1,17 | 0,90 | 1,39 | 1.660 |
| 2017 | 55,5 | 44,1 | 3.680 | 3.222 | 0,88 | 3.238 | 0,88 | 4.344 | 0,28 | 0,14 | 0,88 | 1,10 | 0,83 | 0,98 | 1.070 |
| 2018 | 43,9 | 34,6 | 3.670 | 2.895 | 0,79 | 2.908 | 0,79 | 4.175 | 0,25 | 0,14 | 0,49 | 0,96 | 0,72 | 1,17 | 1.056 |
| 2019 | 32,9 | 33,1 | 3.483 | 2.045 | 0,59 | 2.635 | 0,76 | 3.958 | 0,21 | 0,22 | 0,92 | 1,07 | 0,82 | 1,55 | 1.766 |
| 2020 | 28,8 | 32,8 | 2.601 | 888 | 0,34 | 1.509 | 0,58 | 3.084 | 0,17 | 0,25 | 1,51 | 1,11 | 0,85 | 2,19 | 1.567 |
| 2021 | 48,1 | 35,7 | 2.792 | 292 | 0,10 | 1.063 | 0,38 | 2.838 | 0,14 | 0,26 | 1,84 | 1,12 | 0,84 | 1,31 | 696 |
| 2022 | 24,8 | 17,1 | 2.401 | 1.276 | 0,53 | 2.296 | 0,96 | 2.907 | 0,14 | 0,14 | 1,22 | 1,14 | 0,79 | 0,99 | −944 |
| 2023 | 19,0 | 32,2 | 2.564 | −12 | 0,00 | 738 | 0,29 | 2.269 | 0,11 | 0,28 | 5,27 | 1,20 | 0,88 | 2,47 | 1.681 |
| 2024 | 25,1 | 30,3 | 3.388 | 93 | 0,03 | 869 | 0,26 | 3.576 | 0,16 | 0,38 | 2,24 | 1,21 | 0,93 | 1,55 | 1.723 |
| 2025 | 28,4 | 23,3 | 3.344 | −109 | −0,03 | 611 | 0,18 | 3.042 | 0,15 | 0,37 | 1,87 | 1,20 | 0,91 | 1,25 | 136 |

Zinsaufwand = GuV-Zeile „Interest expense“ inkl. Leasingzinsen (ab 2020 inkl. Zinsanteil Devisentermingeschäfte); Pensionszinsen nicht enthalten. Nettofinanzschulden = −1 × Net financial position laut Henkel (ohne Leasing und Pensionen; negativ = Nettoguthaben). „Inkl. Leasing“ = kurz- und langfristige Finanzschulden + Leasing − flüssige Mittel − kurzfristige Finanzanlagen. D/E = Finanzschulden / Eigenkapital (mit Leasing 2025: 0,18). Cash = flüssige Mittel + kurzfristige Finanzanlagen.
\*\* Henkel weist gezahlte Zinsen im **Finanzierungs**-Cashflow aus; der OCF ist also schon **vor** Zinsen (`HENKEL_verschuldung.json`). Die Kennzahl (OCF + gezahlte Zinsen)/gezahlte Zinsen ist deshalb hier als OCF/gezahlte Zinsen gerechnet; formal +1 wäre doppelt gezählt.
\*\*\* EBITDA = EBIT + planmäßige Abschreibungen (ohne Wertminderungen, ohne Abschreibungen auf Nutzungsrechte). Es ist dadurch eher etwas zu niedrig.

**Wachstum 2016–2025 (CAGR über 9 Jahre):**

| Kennzahl | 2016 | 2025 | CAGR | Jahre mit Rückgang (von 9) |
|---|---|---|---|---|
| Umsatz | 18.714 | 20.495 | +1,0 % | 4 |
| Bruttogewinn (Basisbruch 2024) | 8.972 | 10.421 | +1,7 % | 3 |
| EBIT | 2.775 | 2.816 | +0,2 % | 4 |
| Bereinigtes EBIT (Summe Segmente) | 3.172 | 3.026 | −0,5 % | – |
| Nettogewinn | 2.053 | 2.035 | −0,1 % | 4 |
| Free Cashflow | 2.293 | 1.842 | −2,4 % | 6 |
| EPS verwässert (Vorzug) | 4,74 | 4,92 | +0,4 % | 4 |
| NOPAT (roic.py) | 2.118 | 2.125 | 0,0 % | – |
| Owner Earnings | 2.100 | 1.941 | −0,9 % | – |
| Dividende je Vorzugsaktie | 1,62 | 2,07 | +2,8 % | 0 |

**Markt (zur Einordnung):** Kurs 87,10 EUR (Vorzugsaktie, 11.11.2026, `HENKEL_markt.csv`) × 404,85 Mio. ausstehende Aktien (30.06.2026) ergibt einen Börsenwert von rund 35.262 (Näherung, weil die Stammaktie anders notiert). Das ist das 17,3-fache des Nettogewinns 2025 und das 19,1-fache des FCF 2025 (FCF-Rendite 5,2 %) bei einem KBV von 1,72. Mit der Nettofinanzposition Ende 2025 (+109) ergibt sich ein Unternehmenswert von rund 35.153. Nach den Zukäufen 2026 kommen grob 5,5 Mrd. Nettoschulden hinzu (siehe Punkt 10). Gemessen am Ø-FCF 2016–2025 (1.998) liegt die FCF-Rendite bei 5,7 %, gemessen an den normalisierten Owner Earnings (4,57 EUR/Aktie) bei 5,3 %.

---

## Prüfung nach Kriterien

### 1. Wachstum
- **Kaum Wachstum:** Umsatz +1,0 % p. a. Der einzige große Sprung (2022 +11,6 %) war Preis (+12,6 %) bei sinkender Menge (−3,8 %). EBIT, Nettogewinn und NOPAT stagnieren, der FCF schrumpft um 2,4 % p. a. Der Umsatz 2025 (20.495) liegt nur 2,3 % über 2017 (20.029). Gebremst haben auch Währungen (2025 −4,2 %) und Portfolio-Abgänge (Russland 2023 mit rund 1 Mrd. Umsatz, Handelsmarken Nordamerika 2025 mit −3,4 % bei Consumer Brands).
- **EPS vs. Gewinn:** Das EPS (+0,4 %) wuchs etwas schneller als der Nettogewinn (−0,1 %). Die implizite Aktienzahl (NI/EPS) sank von 433,1 auf 413,6 Mio. (−4,5 %), die Aktien am Jahresende von 434,3 auf 406,8 Mio. (−6,3 %). Das kommt aus den Rückkäufen 2022/23 und 2025 (zusammen 1.854; Ø-Kurs 63–69 EUR). Es gibt keine Verwässerung, aber der Rückkaufeffekt ist klein.
- **2026 (nicht testiert, `HENKEL_quartale.csv`):** organisch 9M +4,3 % (Q3 +6,5 %, davon Preis +5,4 %, rohstoffgetrieben). Mobility & Electronics 9M organisch +9,2 %. Die Zukäufe bringen rund 1,6 Mrd. Umsatz (ca. 8 %).

### 2. Beständigkeit
- Je 4 Rückgangsjahre bei Umsatz, EBIT, Nettogewinn und EPS, 6 beim FCF (von 9).
- **Krisen:** 2020 (COVID-19) EBIT −30,4 %, Nettogewinn −32,5 %, FCF dagegen stabil (2.365). 2021/22 (Rohstoffinflation) EBIT −18,2 %, Nettogewinn −22,9 %, FCF −56 % auf 654 wegen Vorratsaufbau. Vom Hoch 2018 bis zum Tief 2022 fiel das EBIT um 41,9 % (3.116 → 1.810), bereinigt um 33,7 % (3.496 → 2.319).
- FCF und Owner Earnings waren in **allen zehn Jahren positiv** (Tief 654 bzw. 890 im Jahr 2022). Die Dividende wurde nie gekürzt (2018–2023 konstant 1,85 EUR).
- Urteil: im Bestand robust, im Ergebnis schwankend. Die Margen schwanken mit den Rohstoffkosten, der Umsatz selbst kaum (stärkster Rückgang −5,1 % im Jahr 2025).

### 3. Gewinnqualität
- **FCF/Nettogewinn** kumuliert 2016–2025: 1,07 (19.982 / 18.632), **Owner Earnings/Nettogewinn** 0,99, **OCF/Nettogewinn** 1,43. Gute Gewinnqualität. Einzeljahre schwanken mit dem Working Capital: 2022 0,52 (ΔNWC laut KFR +601), 2023 2,01 (Abbau). Einschränkung: Der OCF ist vor gezahlten Zinsen. Netto zahlte Henkel 2025 aber nur 18 Zinsen (Henkel-FCF-Definition, `HENKEL_verschuldung.json`), der Effekt ist also klein.
- **Owner Earnings** (`charts/HENKEL_owner_earnings.csv`): Ø 2016–2025 1.852; 2025 1.941 vs. NI 2.035. D&A ≈ Maintenance-Capex (Ø 566), es gibt keine Non-cash-Zuschläge.
- **Größte Sondereinflüsse** (bereinigt laut `_owner_earnings_notizen.md`): 2017 US-Steuerreform +270 nach Steuern (bereinigter NI 2.235 statt 2.519). 2021 Wertminderung auf eine zugekaufte Beauty-Technologie −201 (bereinigter NI 1.800 statt 1.634). 2023 Russland-Exit −210 (bereinigter NI 1.496 statt 1.318).
- **Nicht bereinigt, aber wichtig:** Restrukturierungsaufwand in **jedem** Jahr zwischen 112 (2025) und 405 (2022), Summe 2016–2025 rund 2.545. Henkels „bereinigtes EBIT“ klammert diesen dauerhaften Aufwand aus. Für die Value-Sicht ist das berichtete EBIT die ehrlichere Größe. Nicht aufgegliederte einmalige Aufwendungen 2020 (−315) enthalten vermutlich einen Großteil der Wertminderungen (378); bereinigt wären es 2020 rund +236 nach Steuern.

### 4. Margen
- **Bruttomarge:** 2016–2023 fallend von 47,9 % auf 44,9 % (Tief 41,8 % 2022). 2024/25 50,1 % / 50,8 % nicht vergleichbar (Umgliederung vermutet, nicht belegt; Henkel nennt bereinigt 45,7 % für 2023 und 50,6 % für 2024 in verschiedenen Berichten, `_preis_notizen.md`).
- **EBIT-Marge:** 14,8 % → 15,7 % (2018) → 8,1 % (2022) → 13,7 % (2025). Bereinigt 16,9 % → 17,6 % → 10,4 % → 14,8 %; das Niveau vor 2019 ist noch nicht wieder erreicht (Ziel ~16 %, Prognose 2026 „rund 15 %“).
- **Nettomarge** 11,0 % → 5,6 % (2022) → 9,9 %. **FCF-Marge** Ø 9,9 %, Spanne 2,9 % (2022) bis 12,7 % (2019).
- Urteil: Die Margen sind nicht stabil, sondern zyklisch im Rohstoffzyklus. Seit 2023 steigen sie, auch durch die Einsparungen aus der Consumer-Brands-Fusion (> 525 Mio. p. a.) und Portfoliomaßnahmen, nicht allein durch Preismacht.

### 5. Kapitalrendite
- **ROE** 13,6 % (2016) / 16,3 % (2017) → 6,3 % (2022) → 9,9 % (2025), Ø 10,3 %. **ROE nach Buffett** (bereinigter NI / Ø Eigenkapital): 14,6 % (2017), 6,3 % (2022), 9,7 % (2025). **Auf Eigenkapital ohne Goodwill:** 64 % (2017), 19 % (2022), 31 % (2025).
- **ROIC** (roic.py): 11,8–12,5 % (2016–2018), Tief 6,4 % (2022), 9,9 % (2025), Ø 9,6 %. **ROIC ohne Goodwill** 18–35 %, Ø 27,2 %. Der Goodwill macht 41–43 % der Bilanzsumme aus (13.849 von 32.533 im Jahr 2025). Das operative Geschäft verdient sehr gut auf das eingesetzte Sachkapital; der Konzern-ROIC wird durch die bezahlten Akquisitionsprämien halbiert. Das spricht für einen Burggraben im Kerngeschäft, aber für eine durchschnittliche Rendite auf Zukäufe.
- **Reinvestitionsrate** 2016–2025: ΔIC 2.788 / Σ NOPAT 17.022 = 16,4 %. **Implizites Wachstum** 16,4 % × 9,6 % = 1,6 % p. a. **Tatsächliches NOPAT-Wachstum:** 0,0 % (2.118 → 2.125). Das reinvestierte Kapital hat nichts erbracht.
- **ROIIC:** gesamt 2016–2025 nur 0,2 % (ΔNOPAT +6 auf ΔIC +2.788). 2016–2019: ΔIC +3.161, ΔNOPAT +51 → 1,6 % (Zukäufe Darex, Zotos, Nattura, Deva). 2023–2025 rechnerisch 142 %, aber nur weil das IC wegen Währungseffekten sank (Goodwill 2025 −1.225 aus Umrechnung, `_roic_notizen.md`). Einzeljahres-ROIIC ist hier nicht belastbar.
- **Kapitalbedarf für Wachstum** (ΔIC/ΔUmsatz): 2.788 / 1.781 = 1,57 → **kapitalintensiv**. Ohne Goodwill (IC o. GW 6.277 → 6.863): 586 / 1.781 = 0,33 → **kapitalarm**. Das organische Geschäft braucht wenig Kapital; teuer war das Wachstum über Zukäufe.
- **Rendite auf einbehaltene Gewinne:** (EPS 4,92 − 4,74) / Σ(EPS − Dividende 2017–2025 = 21,81 EUR) = **0,8 % → schwach**. **Mögliches Wachstum** ROE Ø 10,3 % × (1 − Ausschüttungsquote Ø 45 %) = 5,7 % vs. **tatsächlich** 0,4 % EPS-CAGR. Die einbehaltenen Gewinne flossen vor allem in Akquisitionen (Summe 2016–2025: 9.284, Desinvestitionen 1.132) ohne messbaren Ergebniszuwachs.
- **ROE vs. ROIC (Hebel):** Bei Nettoschulden nahe null ist ROE ≈ ROIC (2025: 9,9 % vs. 9,9 %). 2016: ROIC 11,8 % + (11,8 % − ~0,5 % Zins n. St.) × NFS/EK 0,15 ≈ 13,5 % vs. ROE 13,6 %. Der ROE ist also Rendite aus dem Geschäft, nicht aus Hebel. **Eigenkapitalquote** 53,8 % (2016) → 63,0 % (2025).

### 6. Segmente (`HENKEL_segmente.csv`, `_segmente_notizen.md`)
- **Adhesive Technologies ist der Ergebnisträger:** in allen Jahren das höchste EBIT (berichtet 1.248–1.715). Bereinigte Marge 18,2 % (2016) → 18,7 % (2018) → 13,6 % (2022) → 16,7 % (2025). Anteil am bereinigten Segment-EBIT 2025: 56 % (2016: 50 %). Umsatz-CAGR 2,0 %, bereinigtes EBIT nur +1,0 % p. a. 2025 stabil trotz schwacher Nachfrage bei Packaging und Auto; Wachstum v. a. in Asien/China.
- **Consumer Brands (ab 2023, 2022 angepasst):** 2022 EBIT nur 458 (4,2 %), bereinigt 910 (8,3 %); 2023 753 (7,1 %) bzw. 1.115 (10,6 %). Der Abstand stammt aus Restrukturierung (2022: 335, 2023: 154) und Wertminderungen (257 bzw. 198). Die Erholung auf 13,5 % berichtet / 14,5 % bereinigt (2025) kommt aus Fusionssynergien und Portfolio. 2025 sank der Umsatz um 7,5 % (organisch +0,3 %; Handelsmarken Nordamerika verkauft).
- **Altlasten:** Beauty Care fiel von EBIT 589 (2018) auf 77 (2021); Ursachen waren Mengenrückgang, Promotionsdruck und eine Wertminderung von 201 auf eine zugekaufte Technologie. Laundry & Home Care 2020 mit Wertminderungen 251, 2021 bereinigt −10 % (Rohstoffe). Vor 2019 lag Laundry & Home Care mit 17–18 % bereinigt gleichauf mit Klebstoffen.
- **Corporate** jedes Jahr negativ (EBIT −112 bis −185).
- **2026 (nicht testiert):** H1 bereinigte Marge AT 17,7 %, CB 15,3 %, Konzern-EBIT H1 −7,6 %. 9M-Umsatz AT 8.561 (+5,4 %), CB 7.376 (+0,9 %). Steigende Rohstoffkosten v. a. bei AT, die AT-Margenprognose wurde auf rund 16,5 % gesenkt (vorher 16,5–18,0 %).
- Einschränkung: Der Neuzuschnitt 2023 (BC + LHC → CB) macht die Reihe nur eingeschränkt vergleichbar.

### 7. Kapitalintensität
- **Capex/Umsatz** 2,6–4,2 % → kapitalarm. **Sachanlagen/Umsatz** 14,7–16,8 % → arm (< 20 %). **Capex/D&A** 1,00–1,51 (Ø 1,18) → Substanz erhalten, leicht expansiv; kein Fall „Capex < D&A“.
- Laut `_kapital_notizen.md` gehen die Investitionen überwiegend in Erweiterung, Innovation und Rationalisierung (2025: 685 ohne Akquisitionen, davon AT 351; Werke China/Yantai, Technologiezentrum Brasilien). Das Werksnetz von Consumer Brands wird konsolidiert.
- Kapitalintensiv ist Henkel nur über Akquisitionen (siehe Punkt 5).

### 8. Preissetzungsmacht (`_preis_volumen.csv`, `_preis_notizen.md`)
- Der Preiseffekt im Konzern war in keinem erfassten Jahr negativ: 2017 +0,2 %, 2019 +1,8 %, 2021 +3,0 %, 2022 +12,6 %, 2023 +9,6 %, 2024 +2,0 %, 2025 +0,9 %. Nach der Inflationswelle wurden die Preise gehalten.
- Aber: 2022/23 brachten rund +22 Pp. Preis bei rund −9 Pp. Menge. Die Kostenweitergabe kam unvollständig und verzögert (bereinigte Bruttomarge 2017 −1,3 Pp., 2021 −1,5 Pp.; EBIT-Marge bis 10,4 % 2022).
- **Segmentunterschied:** AT setzte 2022 +13,8 % Preis bei nur −0,6 % Menge durch und im Q3 2026 +7,2 % bei positiver Menge (+0,7 %). CB 2022 +11,5 % Preis bei −7,6 % Menge, 2023 +12,4 % / −6,3 %, Q2 2026 Preis −0,5 %. Die Industrie hat mehr Preismacht als das Konsumgeschäft (Handelsmarken, Handelskonsolidierung, Promotionsdruck).
- Einschränkungen: Hyperinflation Türkei (IAS 29) erhöht den Preiseffekt ab 2022/23 unbeziffert. Daten für 2016, 2018 und 2020 fehlen.
- Urteil (übereinstimmend mit den Notizen): **mittlere Preissetzungsmacht**, bei Klebstoffen deutlich höher als bei Konsumgütern.

### 9. Management (`_management_notizen.md` und Management-Dateien)
- **Prognosen:** 17 von 27 prüfbaren Jahresprognosen 2017–2025 erreicht (63 %). Schwach 2019 (1/3) und 2020 (0/3), gut 2017, 2023, 2024. EPS-Ziel 2018, 2019, 2020 und 2022 verfehlt. Henkel veröffentlicht jedes Jahr einen offenen Prognose-Ist-Vergleich (positiv für die Kommunikation). 2026: Umsatzprognose zweimal angehoben (auf 3–4 %), Marge auf „rund 15 %“ eingeengt.
- **Mittelfristziele:** Die Ambition 2016–2020 (EPS-CAGR 7–9 %) wurde klar verfehlt; das bereinigte EPS fiel von 5,36 auf 4,26 EUR, und die Ziele verschwanden 2019 ohne Kommentar. Die Ambition seit 2022 (3–4 % organisch, ~16 % Marge) hat kein Zieljahr. Erreicht wurden konkrete Projektziele: Fusionssynergien > 525 Mio., Portfoliobereinigung > 1 Mrd. Umsatz.
- **Kapitalallokation:** Capex niedrig, Rückkäufe 1.854 (2022–2025), Dividende stetig. Akquisitionen in Wellen: 2016/17 (Sun Products 3.727 Auszahlung, Darex 938, Zotos 403, Nattura 392), 2024 Seal for Life (1.346 Auszahlung inkl. Vidal Sassoon China), 2026 rund 5,3 Mrd. Goodwill-Abschreibungen waren klein (18 / 31 / 88 in 2017/2020/2022). Abgeschrieben wurden aber 201 auf zugekaufte Beauty-Technologie (2021). Im Ergebnis zeigt der ROIIC von 0,2 %, dass die Zukäufe 2016–2024 die Ertragskraft kaum erhöht haben.
- **Vergütung:** Der STI hängt zu rund 50 % am Umsatzwachstum, ohne Renditebezug („bedenklich“). 2022 erhielt der CEO 3,9 Mio. Bonus bei −17,8 % EPS. Der LTI ist gut gebaut (60 % ROCE, 20 % relativer TSR gegen den DAX, Share Ownership 200 % des Grundgehalts). Die LTI-Tranche 2023 zahlte trotzdem 103 % aus, obwohl die Aktie rund 14 Pp. p. a. hinter dem DAX lag.
- **Governance:** Der Familienpool hält 61,85 % der Stimmrechte (Stabilität, Langfristigkeit). Die Vorzugsaktionäre haben kein Stimmrecht. Bis 2021 gab es teure Vorstandsabgänge (Houdayer 5,1 Mio., Van Bylen 4,7 Mio.), seit 2020 ist der Vorstand stabil.
- **Directors' Dealings:** 8 Käufe 11/2023–11/2024 (Dorn, König; rund 0,68 Mio. EUR zu 70,92–83,32 EUR), keine Verkäufe. Seit 07.11.2024 keine Meldungen auf der IR-Seite.

### 10. Bilanz und Verschuldung
- **Langfristige Schulden/FCF:** 0,7–2,8 Jahre (2025: 0,8) → sehr gering.
- **Zinsdeckung:** EBIT/Zinsaufwand Tiefstwert **19,0** (2023), OCF/gezahlte Zinsen Tiefstwert **17,1** (2022) → beide **sehr gut** (≥ 8). Henkel selbst: EBITDA/(Zinsen + Pensionszinsen) 31,8x (2025), 27,6x (H1 2026).
- **Nettofinanzschulden/EBITDA:** maximal 0,88 (2017), inkl. Leasing 0,96 (2022); 2025 −0,03 bzw. 0,18 → **sehr stark** (< 1). **Debt to Equity** 0,11–0,28 → **konservativ**.
- **Fälligkeiten (31.12.2025, Finanzschulden 3.042):** 2026 1.660 (55 %, davon GBP-Anleihe 401, USD-Anleihe 213, CP 331, Bankkredite 708), 2027 650, 2027–2030 Bankkredite 227, 2032 500. Gedeckt durch Cash 2.708 + Wertpapiere 389 + ungenutzte Linie 2,0 Mrd. (bis 2030).
- **Zinsstruktur:** nach Sicherung 37 % fix, 63 % variabel. +100 Bp. = 20 Mio. Effekt (vor den Akquisitionsanleihen 2026). Kein Durchschnittszins genannt; Refinanzierung rund 3–3,5 % (Einschätzung in der Datei). Keine Covenants, keine Rating-Trigger. Rating S&P A / Moody's A2 / Scope A, jeweils stabil. Pensionen netto nur 317 unterdeckt.
- **Klumpen 2026 (wichtigster Punkt):** Die Akquisitionswelle (ATP 903, Not Your Mother's 786, OLAPLEX 1.525 gezahlt am 07.07.2026, Stahl EV ~2,1 Mrd., Closing ausstehend) verschiebt die Nettofinanzposition von **+109 (Ende 2025) auf −1.855 (30.06.2026)**, noch **ohne OLAPLEX und Stahl**. Die Finanzschulden stiegen von 3.042 auf 6.092; neu sind Anleihen 1.869 (Kupons nicht genannt) und CP netto +1.430.
- **Eigene grobe Pro-forma-Rechnung (nicht von Henkel):** 1.855 + 1.525 + 2.100 ≈ 5,5 Mrd. Nettofinanzschulden, ohne den FCF des 2. Halbjahrs. Bezogen auf das EBITDA 2025 (3.344, ohne Beitrag der Zukäufe) wären das rund 1,6x → **solide**, aber nicht mehr „sehr stark“. Henkel nennt für H1 2026 einen Leverage von 0,9x (eigene Definition). Rund 5,6 Mrd. zusätzliche Nettoschulden zu angenommenen 3,25 % kosten etwa 180 Zinsen p. a. EBIT/Zins sänke damit auf rund 10 (EBIT 2025), bei EBIT −50 % auf rund 5. Das ist immer noch solide.

### 11. Liquidität
- **Cash Ratio** 0,14–0,38 (2025: 0,37) → normal. **Cash/kurzfristige Finanzschulden** 2025: 1,87 → gedeckt (2018 nur 0,49). Am 30.06.2026: Cash 3.987 / kurzfristige FS 2.830 = 1,41.
- **Current Ratio** 1,20, **Quick Ratio** 0,91 (2025). Die Quick Ratio unter 1 bei starkem OCF und Lieferantenfinanzierung (647 betroffene Verbindlichkeiten, Zahlungsziele 84–137 Tage) zeigt Verhandlungsmacht gegenüber Lieferanten, wirkt aber schuldenähnlich.
- **Cash/Umsatz** 15,1 %, **Cash/OCF** 1,22 (2025) → reichlich Cash.
- **Liquiditätsreserve** 31.12.2025: 3.097 Cash und Wertpapiere + 2.000 ungenutzte Linie = 5.097 vs. Fälligkeiten 2026 von 1.660. Die Nettofinanzposition ist unterjährig schwächer (Dividende im Q2).
- **OCF/Nettogewinn** 0,98–2,47, kumuliert 1,43 → sehr gut (Einschränkung: OCF vor Zinsen).
- **FCF − Dividenden − Rückkäufe:** Summe 2016–2025 **+10.411**, nur 2022 negativ (−944), 2025 knapp (+136, Rückkäufe 856). Nach Akquisitionen (−9.284) und Desinvestitionen (+1.132) bleiben über zehn Jahre +2.259. Es gab keinen ständigen Fremdfinanzierungsbedarf. Erst 2026 werden Zukäufe in großem Stil mit Schulden bezahlt.
- **Stresstest Zinsdeckung (Basis 2025: EBIT 2.816, Zinsaufwand 99):** EBIT −30 % → 19,9; −50 % → 14,2; mit +30 Zins (+1 Pp. auf ~3 Mrd.) → 15,3 bzw. 10,9. Pro forma 2026 (siehe Punkt 10) rund 10 bzw. 5. Kein Liquiditätsrisiko erkennbar.

### 12. Buchwert je Aktie
- BVPS 34,65 EUR (2016) → 50,38 EUR (2025): **CAGR 4,3 % → schwach** (0–6 %). Inklusive kumulierter Dividenden 2017–2025 (17,00 EUR): 7,7 % → **solide**.
- Der BVPS fiel 2025 (51,82 → 50,38) vor allem wegen Währungsumrechnung (Goodwill −1.225) und Rückkäufen. Ein großer Teil des Buchwerts (2025: 13.849 von 20.494) ist Goodwill.

### 13. Geschäftsmodell (`HENKEL_geschaeftsmodell.json`)
- **Modell:** Zwei Standbeine. Adhesive Technologies (rund 52 % des Umsatzes) liefert Weltmarktführer-Klebstoffe für 100.000 Industriekunden in > 800 Branchensegmenten. Consumer Brands (rund 47 %) verkauft Waschmittel, Reiniger und Haarprodukte (Persil, Pril, Schwarzkopf). Wiederkehrender Verbrauch, keine Abos oder Verträge. Auto rund 10 % des Konzernumsatzes, davon rund 80 % Verbrenner (2025-annual-report S. 9).
- **Moat laut Datei: „schmal“.** Quellen: Wechselkosten stark (Klebstoffe in Kundenprozessen), Marke mittel, Skaleneffekte mittel, Patente mittel (10.200 Patente). Bei Klebstoffen „eher breit“ (Einschätzung), im Konsumgeschäft unter Druck durch Handelsmarken.
- **Abgleich mit den Zahlen:** Passt im Großen. Der ROIC ohne Goodwill (Ø 27 %), die geringe Kapitalintensität und die AT-Marge von 16–19 % stützen einen echten Burggraben im Kerngeschäft. Der Konzern-ROIC von Ø 9,6 % (mit Goodwill) und die Stagnation seit 2017 passen zu „schmal“. **Widersprüche/Spannungen:** (a) Die AT-Marge fiel 2022 trotz „almost completely“ erwarteter Kompensation von 18,7 % (2018) auf 13,6 %. Ein „eher breiter“ Graben schützte also nicht vor einem 5-Pp.-Margeneinbruch. (b) Die Datei stuft Henkel als „normal“, nicht zyklisch ein. Das EBIT fiel aber vom Hoch 2018 bis 2022 um 42 %. Henkel ist im Umsatz stabil, in der Marge rohstoffzyklisch. (c) Starke Marken bei CB, aber Mengen 2024/25 negativ und Beauty Care 2018–2021 mit Ergebniseinbruch. Für das Konsumgeschäft ist „schmal“ eher die Obergrenze.
- **Risiken laut Datei:** hoch – Wettbewerb, Handelsmarken und Handelskonsolidierung (einzige Risikokategorie mit signifikanter Auswirkung ≥ 500 Mio. und mittlerer Wahrscheinlichkeit). Mittel – Substitution (Handelsmarken, Antriebswende), Technologie/Cyber, Regulierung (Stoffe, CO2), Rohstoffe (direkte Materialkosten 7,5 Mrd., 2026 rund +10 % erwartet vor Gegenmaßnahmen), Geopolitik und Währung (62 % des Umsatzes außerhalb Europas), Akquisitions- und Integrationsrisiken 2026.

### 14. Innerer Wert (`HENKEL_bewertung.json`, Rechenlogik `scripts/dashboard.py`)
- **Ausgangsgröße:** Owner Earnings normalisiert über **10 Jahre** (2016–2025, ein ganzer Rohstoff- und Margenzyklus): Mittel 1.852 = **4,57 EUR je Aktie** (404,85 Mio. ausstehende Aktien zum 30.06.2026). Die Datei begründet, dass 5 Jahre (Mittel 1.602) das Tief 2022 zu stark gewichten würden. Nicht enthalten sind die Zukäufe 2026 und die Zinsen auf die neuen Schulden.
- **Szenarien (10 Jahre Phase 1, danach ewiges Wachstum; alles Einschätzungen des Bewertungs-Agenten):** pessimistisch g1 −1,0 % / g2 1,0 % (Handelsmarken, Rohstoffe, Zukäufe zu teuer). Basis g1 1,5 % / g2 2,0 %: entspricht dem rechnerisch möglichen Wachstum aus ROIC × Reinvestition (1,6 %), was laut Datei am oberen Rand dessen liegt, was die Daten tragen. Optimistisch g1 4,0 % / g2 2,5 % (teilweise Erreichung der Mittelfristziele, Zukäufe in Wachstumsfeldern).
- **Ergebnisse je Aktie (Dashboard-Formel, Kurs 87,10 EUR):**

| Abzinsung | Pessimistisch | Basis | Optimistisch | Anteil Endwert (Basis) |
|---|---|---|---|---|
| 3,31 % Bundesanleihe 10 J. (10.11.2026)† | 167,07 | 340,03 | 547,68 | 88 % |
| 4,98 % US-Treasury 10 J. (10.11.2026, Dashboard-Hauptsatz) | 98,18 | 149,95 | 215,60 | 75 % |
| 8 % Mindestrendite | 56,89 | 74,84 | 95,84 | 56 % |
| 9 % Mindestrendite | 50,05 | 64,23 | 80,76 | 51 % |
| 10 % Mindestrendite | 44,71 | 56,28 | 69,72 | 46 % |

  † Nur zur Sensitivität mit derselben Formel gerechnet; im Dashboard ist der Bundsatz nicht als Abzinsung hinterlegt. g2 wird bei 3,31 % nicht gekappt (g2 < r − 1).
- **Abhängigkeit vom Diskontsatz:** Der Basiswert fällt von 150 EUR (4,98 %) auf 75 EUR (8 %) und 56 EUR (10 %). Bei 4,98 % liegt sogar der pessimistische Wert (98) über dem Kurs. Bei 8–10 % liegt selbst der optimistische Wert (96 / 81 / 70) nur bei 8 % über dem Kurs.
- **Dashboard-Urteil beim Hauptsatz 4,98 %:** Basiswert 149,95 EUR, Sicherheitsmarge 42 % bei verlangten 50 % (US-Treasury ohne Risikoprämie): „unter dem Wert, aber weniger Marge als verlangt“. Bei 8 % Mindestrendite (verlangte Marge 30 %) liegt der Kurs 16 % über dem Basiswert, bei 9 % 36 % darüber.
- **Bewertbarkeit (Dashboard-Prüfung):** Owner Earnings 10 von 10 Jahren positiv (✓), Umsatz und EBIT-Marge ohne Ausschlag über die Schwellen (stärkster Umsatzrückgang −5,1 %, Margenspanne 7,6 Pp. < 8) (✓), Moat schmal (½), Branche „normal“ (✓), 75 % des Basiswerts nach Jahr 10 (½) → Score 0,8 = „gut bewertbar“. Einschränkung: Die Margenspanne liegt nur knapp unter der Zyklik-Schwelle.
- **Reverse DCF (Basis-g2 2 %, 10 Jahre):** Der Kurs von 87,10 EUR setzt voraus: bei 4,98 % **−4,7 % p. a.**, bei 8 % **+3,5 %**, bei 9 % **+5,6 %**, bei 10 % **+7,6 %**. Zum Vergleich: bisheriges Owner-Earnings-Wachstum (Ø 2016–2018 2.081 → Ø 2023–2025 1.888) −1,4 % p. a.; möglich aus ROIC × Reinvestition +1,6 %; Basisannahme 1,5 %. Bei 4,98 % preist der Markt deutlich weniger ein, als Henkel bisher geschafft hat. Bei 8 % verlangt er mehr als das Doppelte des möglichen Wachstums, bei 9–10 % ein Wachstum, das es in den letzten zehn Jahren nicht gab.
- **Gegenproben:** Owner-Earnings-Rendite 5,3 % auf den Kurs vs. 4,98 % US-Treasury (knapp darüber, plus Wachstum). Buchwert je Aktie 50,38 × Ø-ROE 10,3 % / 4,98 % = 104,32 EUR (in der Bandbreite); bei 9 % 57,72 EUR.
- **Empfindlichkeit der Ausgangsgröße (gleiche Formel, Basis-Szenario):** 5-Jahres-Mittel 1.602 → 129,67 EUR (4,98 %) / 55,55 EUR (9 %). 10-Jahres-Mittel abzüglich rund 136 Zinsen nach Steuern auf die neuen Schulden (eigene grobe Annahme: 5,6 Mrd. × 3,25 % × 0,75, ohne Erträge der Zukäufe) → 1.716 = 4,24 EUR/Aktie → 138,92 / 59,51 EUR.
- **Einordnung:** Bandbreite statt Einzelwert: rund 45–216 EUR je nach Szenario und Satz zwischen 4,98 % und 10 % (mit Bundsatz bis 548 EUR). Die beiden großen Hebel sind der Diskontsatz und die Frage, ob die Zukäufe 2026 ihre Kapitalkosten verdienen. Keine Kaufempfehlung.

---

## Stärken
- Hochwertiges Kerngeschäft: ROIC ohne Goodwill Ø 27 %, Capex nur rund 3 % vom Umsatz, Sachanlagen rund 15 % vom Umsatz, Capex/D&A Ø 1,18. Wachstum aus eigener Kraft braucht wenig Kapital (ΔIC o. GW / ΔUmsatz 0,33).
- Gute Gewinnqualität: FCF/NI kumuliert 1,07, OE/NI 0,99, FCF und Owner Earnings in allen zehn Jahren positiv.
- Adhesive Technologies als Weltmarktführer mit hohen Wechselkosten und nachweisbarer Preisdurchsetzung bei geringem Mengenverlust (2022: +13,8 % / −0,6 %; Q3 2026: +7,2 % / +0,7 %).
- Sehr starke Bilanz bis Ende 2025: Nettofinanzguthaben 109, Zinsdeckung im Tief 19, D/E 0,15, Rating A/A2/A stabil, keine Covenants, ungenutzte Linie 2 Mrd. bis 2030.
- Ausschüttungen aus dem FCF gedeckt: FCF − Dividenden − Rückkäufe 2016–2025 +10.411; Dividende nie gekürzt (CAGR 2,8 %); Rückkäufe 1.854 haben die Aktienzahl um rund 6 % gesenkt.
- Margen erholen sich seit 2023 (bereinigt 10,4 % → 14,8 %, H1 2026 15,7 %); die Consumer-Brands-Synergien (> 525 Mio.) wurden erreicht.
- Familienkontrolle sorgt für Stabilität und Langfristigkeit; offene Prognose-Ist-Vergleiche; Insider kauften 2023/24, verkauften nicht.

## Risiken
- **Kein Wachstum und Kapitalvernichtung bei Zukäufen:** NOPAT 2016–2025 unverändert bei +2.788 IC (ROIIC 0,2 %), Rendite auf einbehaltene Gewinne 0,8 %. Goodwill 41–43 % der Bilanzsumme.
- **Akquisitionswelle 2026 (~5,3 Mrd. für rund 1,6 Mrd. Umsatz, Faktor ~3,3):** Nettofinanzposition +109 → −1.855 (30.06.2026), pro forma grob −5,5 Mrd. nach OLAPLEX und Stahl. Henkel nennt kein Rendite- oder ROCE-Ziel. Goodwill bei ATP 572 von 903, bei Not Your Mother's 485 von 786. Bei Verfehlen drohen Wertminderungen (Präzedenz: 201 auf Beauty-Technologie 2021).
- **Konsumgeschäft unter Druck:** Handelsmarken, Handelskonsolidierung, Promotionsdruck (laut Henkel einzige Risikokategorie „signifikant/mittel“). Mengen 2022/23 −7,6 / −6,3 %, 2024/25 −1,2 / −0,8 %. Beauty Care hat 2018–2021 gezeigt, wie schnell Ergebnis verschwindet (589 → 77).
- **Rohstoffzyklus:** EBIT 2018–2022 −42 %. Für 2026 erwartet Henkel rund +10 % Materialpreise vor Gegenmaßnahmen; die AT-Margenprognose wurde bereits gesenkt.
- **Dauerhafte „Einmal“-Aufwände:** Restrukturierung jedes Jahr 112–405 (Summe rund 2,5 Mrd.). Das bereinigte EBIT überzeichnet die Ertragskraft.
- **Anreizsystem:** STI rund 50 % auf Umsatzwachstum ohne Renditebezug; das kann Zukäufe begünstigen.
- **Governance:** Vorzugsaktionäre ohne Stimmrecht, Familienpool 61,85 %.
- **Währung:** 62 % des Umsatzes außerhalb Europas (2025 Umsatz −4,2 % aus Währungen; Goodwill −1.225).
- **Bewertung:** Der innere Wert ist stark diskontsatzabhängig (Basis 56–150 EUR bei 4,98–10 %) und hängt bei 4,98 % zu 75 % am Endwert. Die Zinslast der neuen Schulden ist in der Owner-Earnings-Historie noch nicht enthalten.
- **Datenqualität:** gerade Jahre nur aus Vorjahresspalten; Bruttomargen-Bruch 2024; Preis/Menge fehlt 2016/2018/2020; IFRS-16-Bruch 2019; Hyperinflation Türkei im Preiseffekt; Owner Earnings mit geschätztem Steuersatz (25 %) auf Sondereffekte.

## Offene Fragen für die nächste Recherche
1. **Bruttomarge 2024:** Was erklärt den Sprung von 44,9 % auf 50,1 % bei gleichzeitig steigender Vertriebskosten-Quote (26,3 % → 28,1 %)? Den Geschäftsbericht 2024 (`berichte/HENKEL_AR_2024.pdf`) beschaffen und die Umgliederung belegen, danach die Reihe ggf. anpassen.
2. **Zukäufe 2026:** Kaufpreisallokation von OLAPLEX und Stahl, übernommene Schulden bei Stahl (EV 2,1 Mrd.), Ergebnisbeitrag und Synergieziele. Welchen ROIC erwartet Henkel? Kupons und Laufzeiten der 2026 begebenen Anleihen (1.869) und der CNY-Anleihe?
3. **Nettofinanzposition 31.12.2026** und Henkels eigener Leverage nach Stahl-Closing; Zinsaufwand 2026/27.
4. **Fehlende Geschäftsberichte 2018, 2020, 2022, 2024:** Kaufpreise Sun Products und Seal for Life, unterjährige Prognose-Ist-Werte, Preis/Mengen-Zerlegung 2016/2018/2020, Ursache der Goodwill-Wertminderung 88 (2022).
5. **Segment-ROIC:** Investiertes Kapital bzw. ROCE je Unternehmensbereich, um die Moat-These (AT breit, CB schmal) mit Zahlen zu unterlegen.
6. **Restrukturierung:** Endet die Serie (2025 nur 112) oder folgt mit den Zukäufen eine neue Welle?
7. **Kapitalkosten:** Nennt Henkel einen WACC (Maßstab für ROIC Ø 9,6 % und für die Wahl des Diskontsatzes)?
8. **Vergütung:** Wird der STI auf eine Rendite- oder Margenkennzahl umgestellt? Bindet Henkel die Mittelfristambition an ein Zieljahr?
9. **Directors' Dealings 2025/26** aus der BaFin-Datenbank prüfen (IR-Seite seit 07.11.2024 ohne Meldungen).
10. **Neues Rückkaufprogramm?** Das Programm endete am 24.03.2026; die Aktienzahl für die Bewertung (404,85 Mio.) aktualisieren.
11. **Rohstoffe 2026:** Deckt die Preiserhöhung (Q3 +5,4 %) die rund +10 % Materialkosten? Q4- und Jahreszerlegung 2026 abwarten.

---

_Hinweis: Diese Auswertung ist eine Analysehilfe und keine Anlageberatung. Die Spannweiten des inneren Werts in Punkt 14 sind modellabhängige Rechenergebnisse aus den Annahmen in `daten/HENKEL_bewertung.json`, kein Kursziel und keine Kauf- oder Verkaufsempfehlung. Eine abschließende Bewertung (Preis vs. innerer Wert, Sicherheitsmarge, eigene Wahl des Diskontsatzes) muss separat erfolgen._
