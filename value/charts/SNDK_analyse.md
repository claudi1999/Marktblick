# Sandisk Corporation (SNDK) – Value-Analyse

Stand: 13.12.2026. Datenbasis: `daten/SNDK.csv` (GJ 2023-2026, SEC 10-K/XBRL, geprueft gegen SNDK_AR_2025/2026), alle `daten/SNDK_*`-Dateien,
`charts/SNDK_wachstum.csv`, `charts/SNDK_roic.csv`, `charts/SNDK_owner_earnings.csv`, `charts/SNDK_fundamentaldaten.png`.
Alle Betraege in Mio. USD. Das Geschaeftsjahr endet Ende Juni/Anfang Juli (GJ 2026 = 53 Wochen bis 03.07.2026).
Kennzahlen ohne Quellenangabe sind eigene Rechnungen aus diesen Dateien (pandas).

**Wichtige Einschraenkungen**
- Es gibt nur **4 Geschaeftsjahre**. GJ 2023 und 2024 sind Carve-out-Zahlen aus der Zeit unter Western Digital (Abspaltung am 21.02.2025). Fuer 2023 fehlt die Bilanz (Bilanzsumme, Schulden, Sachanlagen).
- **Aktiensplit 8:1 am 19.11.2026**: Alle EPS- und Aktienzahlen aus 10-K/10-Q (und in `daten/SNDK.csv`) gelten **vor** dem Split. Werte nach dem Split stehen ausdruecklich als "n. Split" da (Aktien x 8, je Aktie / 8).
- Die 10-Q-Dateinamen meinen Kalenderquartale: `SNDK_Q3_2026` = Q1 GJ 2027 (bis 02.10.2026).
- Die vier Jahre umfassen ein Tal (2023-2025) und ein einziges Boomjahr (2026). Durchschnitte und Wachstumsraten sind deshalb stark verzerrt.

---

## Kurzfazit

Sandisk ist ein hochzyklischer NAND-Hersteller und nimmt die Marktpreise hin. Auf drei Verlustjahre (EBIT-Marge -33 %, -7 %, -19 %) folgte im GJ 2026 ein durch Knappheit getriebener Rekord: Umsatz +175 %, EBIT-Marge 61 %, ROIC 113 %, FCF 11,5 Mrd. In Q1 GJ 2027 ging es noch weiter (Bruttomarge 85 %, Nettogewinn 8,1 Mrd. in einem Quartal). Die Bilanz ist seit Maerz 2026 schuldenfrei, und die Gewinnqualitaet ist im Boomjahr formal gut (FCF/Nettogewinn 1,0). Rund 2,6 Mrd. des Cashflows 2026 stammen aber aus Kundensicherheiten und -vorauszahlungen, und die eigentliche Kapitalintensitaet steckt im Joint Venture mit Kioxia. Ueber den ganzen Zyklus gesehen hat Sandisk keinen belegten dauerhaften Burggraben. Bei einem Boersenwert von 97,4 Mrd. setzt der Markt voraus, dass die Boomgewinne von 2026 weitgehend erhalten bleiben. Die Spanne des inneren Werts haengt deshalb fast ganz davon ab, welcher Ausgangsgewinn als "normal" gilt.

---

## Kennzahlen-Tabelle

| Kennzahl | 2023 | 2024 | 2025 | 2026 | Q1 GJ27 |
|---|---:|---:|---:|---:|---:|
| Umsatz | 6.086 | 6.663 | 7.355 | 20.248 | 11.031 |
| Umsatzwachstum | – | +9,5 % | +10,4 % | +175,3 % | +378 % ggue. VJQ |
| Bruttomarge | 7,1 % | 16,1 % | 30,1 % | 71,5 % | 85,0 % |
| EBIT-Marge | -33,4 % | -7,0 % | -18,7 % | 61,2 % | 79,6 % |
| Nettomarge | -35,2 % | -10,1 % | -22,3 % | 56,5 % | 73,4 % |
| FCF-Marge | -15,3 % | -7,1 % | -1,6 % | 56,8 % | 57,2 % (OCF 6.363 - Capex 54) |
| Nettogewinn | -2.143 | -672 | -1.641 | 11.433 | 8.101 |
| Nettogewinn bereinigt (Sondereffekte) | -1.472 | -697 | 215 | 10.932 | – |
| Free Cashflow | -932 | -475 | -120 | 11.494 | 6.309 |
| Owner Earnings | -1.032 | -628 | 25 | 9.979 | – |
| FCF / Nettogewinn | (0,43) | (0,71) | (0,07) | 1,01 | 0,78 |
| OCF / Nettogewinn | (0,33) | (0,46) | (-0,05) | 1,02 | 0,79 |
| EPS verwaessert (vor Split) | -14,78 | -4,63 | -11,32 | 73,76 | 52,60 |
| EPS verwaessert (n. Split) | -1,85 | -0,58 | -1,42 | 9,22 | 6,58 |
| Aktien verwaessert (Mio., vor Split) | 145 | 145 | 145 | 155 | ca. 154 |
| ROE (Ø EK) | – | -6,0 % | -16,2 % | 91,6 % | – |
| ROE bereinigt (Ø EK) | – | -6,2 % | 2,1 % | 87,6 % | – |
| ROE bereinigt auf Ø EK ohne Goodwill | – | – | 5,3 % | 146 % | – |
| ROIC (`roic.py`) | – | -3,3 % | -10,7 % | 112,7 % | – |
| ROIC ohne Goodwill | – | -9,4 % | -26,7 % | 233,8 % | – |
| Eigenkapitalquote | – | 82,1 % | 71,0 % | 69,9 % | – |
| Capex / Umsatz | 3,6 % | 2,5 % | 2,8 % | 0,9 % | 0,5 % |
| Sachanlagen / Umsatz | – | 11,9 % | 8,4 % | 3,3 % | – |
| Capex / D&A | 0,49 | 0,74 | 1,25 | 1,19 | 1,26 |
| Finanzschulden | – | 814 (WDC) | 1.849 | 0 | 0 |
| Nettoschulden (+) / Nettocash (-) | – | +486 | +368 | -4.762 | -5.206 |
| EBIT / Zinsaufwand | – | -11,7 | -21,9 | 169,7 | – |
| (OCF + gez. Zinsen) / gez. Zinsen | – | -24,8 | 1,6 | 101,6 | – |
| Cash Ratio | – | 0,15 | 1,04 | 0,85 | 0,86 |
| Current Ratio / Quick Ratio | – | 1,67 / 0,75 | 3,56 / 2,11 | 2,29 / 1,81 | 2,58 / 2,07 |
| Aktienrueckkaeufe | 0 | 0 | 0 | 4.524 | 5.000 |
| FCF - Dividenden - Rueckkaeufe | -932 | -475 | -120 | +6.970 | ca. +1.309 |
| Buchwert je Aktie (vor / n. Split) | – | – | 63,12 / 7,89 | 107,78 / 13,47 | – |

Quellen: `daten/SNDK.csv`, `daten/SNDK_quartale.csv` (Q1 GJ27 = SNDK_Q3_2026 S. 5-8), `daten/SNDK_schulden.csv`, `charts/SNDK_roic.csv`, `charts/SNDK_owner_earnings.csv`. Werte in Klammern bei FCF/Nettogewinn: beide Groessen negativ, das Verhaeltnis sagt nichts aus.

---

## 1. Wachstum

- **Umsatz-CAGR 2023-2026: 49,3 %** (`SNDK_wachstum.csv`). Fast alles davon kam in einem einzigen Jahr (+175 %). In den "normalen" Jahren 2023-2025 waren es nur **9,9 % p. a.** (6.086 -> 7.355).
- **Nettogewinn, FCF, EPS: kein CAGR berechenbar**, weil der Startwert negativ ist. Nettogewinn und EPS gingen in 2 von 3 Jahren zurueck, der FCF verbesserte sich jedes Jahr (Wachstumstabelle zaehlt dort formal 3 "Rueckgaenge" wegen negativer Werte).
- **EPS vs. Gewinn**: Die verwaesserte Aktienzahl stieg von 145 auf 155 Mio. (+6,9 %), obwohl 2026 fuer 4,5 Mrd. Aktien zurueckgekauft wurden. Das ist **Verwaesserung**, unter anderem durch aktienbasierte Verguetung (SBC 232 Mio., zusaetzlich 630 Mio. Steuern bei Net Share Settlement, `SNDK_owner_earnings_notizen.md`). Die 145 Mio. Aktien fuer 2023-2025 sind ausserdem eine rechnerische Carve-out-Groesse. Die Rueckkaeufe in Q1 GJ 2027 (5,0 Mrd.) senken die Aktienzahl erst jetzt sichtbar: 1.140 Mio. n. Split (11.12.2026) gegenueber 146 x 8 = 1.168 Mio. am 03.07.2026.
- **Mengen vs. Preis**: 2026 stieg die verkaufte Menge laut Bericht nur um etwa 15 % ("mid-teens", SNDK_AR_2026 S. 48). Das Wachstum ist also vor allem Preis (siehe 8.).

## 2. Bestaendigkeit

- Umsatz: kein Rueckgangsjahr innerhalb der 4 Jahre, aber die Spanne der Margen ist extrem.
- EBIT: 3 von 4 Jahren negativ. 2025 waren es -1.377, darin 1.830 Goodwill-Abschreibung; ohne sie +453 bzw. 6,2 % Marge (`SNDK_segmente_notizen.md`).
- Krise 2023: Bruttomarge 7,1 %, EBIT-Marge -33 %, FCF -932. Dazu Leerkosten (WDC gesamt 296) und Vorratsabwertungen (`SNDK_sondereinfluesse.csv`).
- Im Quartalsverlauf sieht man den Umschwung: Bruttomarge Q3 GJ25 22,5 %, dann 29,8 % / 50,9 % / 78,4 % / (Q4 GJ26 abgeleitet 84,6 %) / Q1 GJ27 85,0 %. Das ist **das Gegenteil von Bestaendigkeit**. Ein Abschwung von dieser Hoehe wuerde sich ebenso schnell zeigen.

## 3. Gewinnqualitaet

- **2026: FCF/Nettogewinn 1,01, OCF/Nettogewinn 1,02** – formal sehr gut.
- Darin stecken aber **+1.374 Refund Liabilities** (rueckzahlbare Kundensicherheiten aus NBM-Vertraegen) und **+1.217 Contract Liabilities** (Kundenvorauszahlungen). Ohne beide laegen die Owner Earnings 2026 bei rund 7.390 statt 9.979, also bei **etwa 65 % des Nettogewinns** (`SNDK_owner_earnings_notizen.md`). Die Sicherheitsleistungen sind schuldenaehnlich und wiederholen sich nicht.
- Owner Earnings (`owner_earnings.py`): -1.032 / -628 / 25 / 9.979. Summe 2023-2026 = 8.344, Mittel **2.086 p. a.** Zum Vergleich ueber die 4 Jahre: Nettogewinn 6.977, FCF 9.967.
- **Groesste Sondereinfluesse**: Goodwill-Abschreibung 2025 -1.830 und 2023 -671 (beide steuerlich nicht abzugsfaehig); 2026 unrealisierter Kursgewinn auf Nanya-Aktien +808, Rechtsvergleiche -93, Verlust aus vorzeitiger Tilgung -46; Abspaltungskosten 64 / 67 / 25 (`SNDK_sondereinfluesse.csv`). Leerkosten (252 in 2024, 75 in 2025) und Vorratsabwertungen sind bewusst nicht bereinigt, weil sie zum Zyklus gehoeren.
- **Verdeckte Kosten**: Maintenance Capex (174) ist nur eine Untergrenze. Die Fab-Investitionen laufen ueber Flash Ventures (Darlehen 462 in 2026, Wafer-Kostenumlage, 1,2 Mrd. Zahlungen an Kioxia 2026-2029). Die Owner Earnings sind daher eher zu hoch ausgewiesen. Die SBC (232) ist nicht abgezogen.
- Q1 GJ 2027: OCF/Nettogewinn nur 0,79 (6.363 / 8.101). Forderungen und Vorraete binden Kapital, und die 1.286 Steuerschulden aus GJ 2026 werden faellig.

## 4. Margen

Alle vier Margen **steigen stark**, aber zyklisch und nicht strukturell: Brutto 7 % -> 16 % -> 30 % -> 71 % -> 85 % (Q1 GJ27), EBIT von -33 % auf 61 % bzw. 80 %. Der Rabattanteil (Verkaufsanreize/Preisschutz) fiel von 19 % auf 11 % bzw. 9 % des Bruttoumsatzes (SNDK_AR_2026 S. 48). Das Management strebt langfristig eine Non-GAAP-Bruttomarge von ca. 80 % und eine operative Marge von ca. 75 % fuer GJ 2028-2030 an (`SNDK_ziele.csv`, Investor Day 13.08.2026). Fuer einen Hersteller, der laut eigenem Bericht austauschbare Produkte verkauft, ist das ein sehr ehrgeiziges Ziel.

## 5. Kapitalrendite

- **ROE (Ø EK)**: -6,0 % (2024), -16,2 % (2025), **91,6 % (2026)**. Bereinigt (Buffett): -6,2 % / 2,1 % / 87,6 %. Auf Eigenkapital ohne Goodwill: 5,3 % (2025) und 146 % (2026).
- **ROIC** (`roic.py`): -3,3 % / -10,7 % / **112,7 %**; ohne Goodwill -9,4 % / -26,7 % / 233,8 %. Im Mittel 2024-2026 sind es 32,9 %, getragen von einem einzigen Jahr.
- Das IC 2026 (10.091) wird durch 2.742 Kundensicherheiten und -vorauszahlungen gesenkt. Rechnet man sie heraus, laege der ROIC 2026 bei **rund 98 %** (eigene Rechnung: NOPAT 10.881 / Ø IC ca. 11.100) – also auch dann extrem hoch.
- **ROE vs. ROIC**: ROE 92 % < ROIC 113 % bei Nettocash. Das ist harmlos und zeigt, dass die Rendite aus dem Geschaeft kommt und nicht aus Hebel. Das Eigenkapital enthaelt zudem 4,8 Mrd. Cash, 1,8 Mrd. Nanya-Aktien und 5,0 Mrd. Goodwill.
- **Reinvestitionsrate** 2026: dIC 879 / NOPAT 10.881 = 8,1 %. Implizites Wachstum 8,1 % x 112,7 % = 9,1 %. Das tatsaechliche NOPAT-Wachstum ist nicht berechenbar (Vorjahr negativ). ROIIC 2026 = 1.362 % (`SNDK_roic.csv`). Das ist rechnerisch korrekt, sagt aber nichts aus: Der NOPAT-Sprung kam vom Preis, nicht vom neuen Kapital.
- **Kapitalbedarf fuer Wachstum** (dIC/dUmsatz) 2026: 0,07, also formal "sehr kapitalarm". Ohne die Zunahme der Kundensicherheiten/-vorauszahlungen (2.591) waeren es rund 0,27 ("kapitalarm"). 2025 ist der Wert (-2,78) wegen der Goodwill-Abschreibung nicht verwertbar.
- **Rendite auf einbehaltene Gewinne**: (73,76 - (-14,78)) / Summe EPS 43,03 = 206 %. **Nicht aussagekraeftig**, weil drei Verlustjahre dabei sind und der Anstieg aus dem Preiszyklus kommt, nicht aus Thesaurierung. Moegliches Wachstum ROE x (1 - Ausschuettungsquote) = 91,6 % x 1 (keine Dividende) ist ebenfalls bedeutungslos. Ausgeschuettet wird ueber Rueckkaeufe ("100 % des Excess Cash").
- **Burggraben-Hinweis**: Ein ROIC von 113 % in einem Jahr nach -11 % im Vorjahr zeigt **zyklische Knappheitsrenten**, keinen dauerhaften Burggraben (siehe auch `SNDK_roic_notizen.md`).

## 6. Segmente (Endmaerkte, ein berichtspflichtiges Segment)

| Endmarkt | 2024 | 2025 | 2026 | Anteil 2026 | Q1 GJ27 |
|---|---:|---:|---:|---:|---:|
| Datacenter | 325 | 960 | 5.153 | 25,4 % | 4.802 (+1.685 %) |
| Edge | 4.069 | 4.127 | 12.160 | 60,1 % | 5.832 (+320 %) |
| Consumer | 2.269 | 2.268 | 2.935 | 14,5 % | 397 (-39 %) |

- **Tragend**: Datacenter (KI-Rechenzentren, mehr Menge *und* hoeherer Preis: 2026 Exabytes knapp +120 %, Preis je GB knapp +150 %) und Edge (fast nur Preis: knapp +180 % je GB). In Q1 GJ27 ist Datacenter bereits 43,5 % des Umsatzes.
- **Belastend/schrumpfend**: Consumer. 2025 fiel der Preis je GB um -7 % ("pricing pressure"), in Q1 GJ27 die Menge um mehr als 70 %, weil knappe Ware zu Datacenter/Edge umgeleitet wird (Einschaetzung laut Notizen).
- Ein EBIT je Endmarkt wird nicht berichtet; welcher Endmarkt am profitabelsten ist, laesst sich daher nicht belegen.

## 7. Kapitalintensitaet

- Capex/Umsatz 0,9-3,6 % (**kapitalarm**), Sachanlagen/Umsatz 3-12 % (**< 20 %**), Capex/D&A 0,49 / 0,74 / 1,25 / 1,19.
- 2023/2024 lag Capex **unter** D&A (0,49 / 0,74). Pruefreihenfolge: (1) Substanzverzehr – nicht auszuschliessen, die Sachanlagen fielen von 791 (2024) auf 619 (2025); (2) Investitionszyklus – plausibel, denn im Abschwung wurde die Produktion gedrosselt und es fielen Leerkosten an; (3)/(4) Die eigentliche Erklaerung ist das **Kioxia-JV**: Die Fabriken gehoeren Flash Ventures (49,9 %) und werden ueber Darlehen, Leasing (50 % Garantie, 923 Mio.) und den Waferpreis finanziert.
- **Fazit**: Die Bilanz von Sandisk sieht kapitalarm aus, das Geschaeft ist es nicht. Die Flash-Ventures-Verpflichtungen betragen 6.559 (davon 2.627 im GJ 2027), dazu 1,2 Mrd. an Kioxia und sonstige Abnahmepflichten von 4.902 (`SNDK_verschuldung.json`, SNDK_AR_2026 S. 52, 85-87). Fuer GJ 2027 kuendigt das Management "increased capital investments" an (S. 50). Die gleiche Ankuendigung fuer GJ 2026 wurde nicht umgesetzt.

## 8. Preissetzungsmacht

- Preis-/Mengen-Zerlegung (`SNDK_preis_volumen.csv`): GJ 2025 Konzern +6 % Menge / +4 % Preis, Consumer -7 % Preis. GJ 2026 Datacenter +120 % / +150 %, Edge Preis +180 %. Q1 GJ27: Edge Menge -20 % / Preis > +450 %, Consumer Menge < -70 % / Preis > +110 %.
- Laut Bericht kommt der Preisanstieg von "favorable pricing conditions in the industry" (SNDK_Q1_2026 S. 39). Die Produkte sind "weitgehend austauschbar", es gibt Ueberkapazitaetszyklen und historisch fallende ASPs (SNDK_AR_2025 S. 22, SNDK_AR_2026 S. 19-21).
- **Urteil**: Sandisk ist ein **Preisnehmer** mit zyklischer Knappheitsmacht und hat keine dauerhafte Preissetzungsmacht. Die NBM-Langfristvertraege (59,8 Mrd. gebunden + 31,3 Mrd. nach dem Stichtag) koennten die Zyklik daempfen. Sie sind aber noch in keinem Abschwung getestet und begrenzen zugleich die Teilnahme an Preisspitzen (S. 24, 46).

## 9. Management

- **Prognosen**: 23 von 24 Quartalsausblicken erreicht oder uebertroffen, ab Q2 GJ26 oft weit ueber der Spanne (z. B. EPS Q3 GJ26 23,41 vs. 12-14). Die Ausblicke waren also konservativ. Verfehlt: Opex Q1 GJ26 (446 vs. 415-430) und die qualitative Capex-Ankuendigung GJ 2026 (204 -> 177, spaeter stillschweigend umformuliert) (`SNDK_prognosen.csv`).
- **Mittelfristziele** (Investor Day 08/2026): Umsatz "mid-to-high teens" p. a., Bruttomarge ca. 80 %, operative Marge ca. 75 %, bereinigte FCF-Marge ca. 50 % (GJ 2028-2030). Noch nicht pruefbar. Das Ziel Nettocash wurde vorzeitig erreicht.
- **Kapitalallokation**: Die Reihenfolge war richtig – zuerst Entschuldung (Term Loan 1,9 Mrd. am 04.03.2026 vorzeitig getilgt), dann Rueckkaeufe. **Kritisch**: Die Rueckkaeufe im GJ 2026 (2,84 Mio. Aktien vor Split zu durchschnittlich 1.600 USD = 200 USD n. Split, SNDK_AR_2026 S. 41) kamen im zyklischen Gewinnhoch. Zum Kurs vom 11.12.2026 (85,59 USD n. Split) sind diese Aktien rund 1,94 Mrd. wert, bezahlt wurden rund 4,5 Mrd. (eigene Rechnung, nur Buchvergleich). In Q1 GJ27 folgten weitere 5,0 Mrd. (Kurs nicht erfasst). Eine Bewertungsgrenze fuer Rueckkaeufe ist nicht bekannt. Die Nanya-Beteiligung (970) zeigt bisher einen Buchgewinn von 808.
- **Akquisitionen**: Keine eigenen. Der Goodwill (urspruenglich 7.207) stammt aus Zukaeufen von WDC; 2.501 davon wurden 2023 und 2025 abgeschrieben.
- **Verguetung**: Die Bonus-Kennzahlen (Non-GAAP-EBIT 50 %, bereinigter FCF 25 %, Umsatz, Marktanteil; PSU Umsatz und EPS) haben keinen Kapitalbezug. Die Ziele GJ 2026 (EBIT 1.160, EPS 5,00) wurden um ein Vielfaches uebertroffen, alle Kennzahlen zahlten das Maximum von 200 % aus. Der Launch Grant mit absoluten Kurshuerden wurde zu 300 % ausgezahlt (CEO max. 953.895 Einheiten). Positiv sind das negative Ermessen 2025 (90 % statt 139,9 %), Clawback und ab GJ 2027 ein relativer TSR-Modifikator.
- **Governance**: KPMG uneingeschraenkt; CEO ist zugleich Chair (Lead Independent Director, 7/8 unabhaengig). Sandisk trug die Kosten der Platzierungen, mit denen WDC seine Sandisk-Aktien loswurde.
- **Directors' Dealings**: Keine Kaeufe. 20 Verkaeufe (12/2025-11/2026) mit rund 137 Mio. USD, davon CEO Goeckeler rund 105 Mio. (09/2026, 10b5-1-Plan) – zeitgleich mit den Rueckkaeufen der Firma (`SNDK_directors_dealings.csv`).

## 10. Bilanz und Verschuldung

- Zum 03.07.2026 und 02.10.2026 **keine Finanzschulden**. Nettocash 4.762 (Juli) bzw. 5.206 inkl. kurzfristiger Anlagen (Oktober). Nettoschulden/EBITDA -0,38 (sehr stark), Debt/Equity 0 (konservativ), Jahre zur Rueckzahlung 0.
- **Zinsdeckung, Tiefstwert zaehlt**: EBIT/Zins 2025 = **-21,9** (gefaehrlich), 2024 -11,7. (OCF + Zinsen)/Zinsen 2025 = **1,6** (kritisch). 2026 sind es 170 bzw. 102. Im Abschwung 2025 war das Unternehmen also mit 1,85 Mrd. Term Loan bei negativem operativem Ergebnis verschuldet. Ohne Goodwill-Abschreibung lag die Zinsdeckung 2025 bei 453/63 = 7,2.
- Debt/FCF 2025: Schulden 1.849 bei FCF -120, aus dem FCF also nicht tilgbar.
- **Ausserbilanzielle Lasten** (wichtiger als die Finanzschulden): 50 % der Fixkosten von Flash Ventures unabhaengig von der Abnahme, JV-Verpflichtungen 6.559, Leasinggarantien 923 (sofort faellig bei Kuendigungsereignis), maximales Verlustrisiko aus Flash Ventures 2.897, SDSS-Mindestabnahme 550 p. a. bis 2029, Yen-Klumpen. Hinzu kommen Refund Liabilities 1.500 (`SNDK_verschuldung.json`).
- Covenants: maximale Leverage Ratio (Grenzwert nicht genannt), eingehalten. Kein Rating genannt. Revolver 1,5 Mrd. ungenutzt, Laufzeit bis 2031, SOFR + 1,375 %.

## 11. Liquiditaet

- 2026: Cash Ratio **0,85** (gut), Current Ratio 2,29, Quick Ratio 1,81, Cash/Umsatz 23,5 %, Cash/OCF 0,41. Q1 GJ27: Cash Ratio 0,86, Current 2,58, Quick 2,07.
- Kurzfristige Finanzschulden: 0, Cash-Deckung also unbegrenzt.
- Liquiditaetsreserve 2026: Cash 4.762 + freier Revolver 1.500 = **6.262**. Die Nanya-Aktien (1.777) sind 3 Jahre gesperrt und nicht eingerechnet. 2.879 Cash liegen ausserhalb der USA.
- OCF/Nettogewinn 2026: 1,02 (gut), Q1 GJ27 0,79 (Grenze zur Warnung). In den Verlustjahren nicht auswertbar.
- FCF - Dividenden - Rueckkaeufe: -932 / -475 / -120 / **+6.970**; Q1 GJ27 ca. +1.309 (6.309 - 5.000). Unter WDC wurde der Bedarf 2023-2025 ueber Transfers der Mutter und Konzerndarlehen gedeckt. Heute gilt die Regel "100 % des Excess Cash zurueck". In einem Abschwung waere der Cashpuffer daher schnell aufgebraucht, bei 2.627 JV-Verpflichtungen im GJ 2027.
- **Stresstest Zinsdeckung**: EBIT 2026 -30 % -> 119x, -50 % -> 85x; bei doppeltem Zinsaufwand 59x bzw. 42x. Das ist irrelevant, weil keine Schulden bestehen. Der eigentliche Stress waere ein EBIT wie 2023-2025 (negativ). Dann greifen die JV-Fixkosten, nicht die Zinsen.

## 12. Buchwert je Aktie

- BVPS vor Split: 63,12 (2025) -> 107,78 (2026) = **+70,8 %** in einem Jahr (n. Split 7,89 -> 13,47). Q1 GJ27 ungefaehr 15,91 n. Split (EK 18.134 / 1.140 Mio. Aktien; Stichtage nicht identisch).
- Ein mehrjaehriger CAGR ist **nicht berechenbar**: Vor der Abspaltung gab es keine ausstehenden Aktien, und fuer 2023 fehlt die Bilanz. Dividenden: keine. Das Eigenkapital insgesamt sank von 11.439 (2023) ueber 11.082 auf 9.216 (2025), unter anderem durch 1.887 Transfer an WDC bei der Abspaltung und die Goodwill-Abschreibung, und stieg 2026 auf 15.736. Kurs/Buchwert am 11.12.2026: 6,2 (EK Juli) bzw. 5,4 (EK Oktober).

## 13. Geschaeftsmodell und Moat (`SNDK_geschaeftsmodell.json`)

- Moat dort: **"schmal"** (Skaleneffekte, Patente, Marke je mittel; Wechselkosten schwach); Branche **zyklisch**. Groesste Risiken: Wettbewerb und Ueberkapazitaet (Samsung, SK Hynix, Micron, Kioxia, YMTC), Technologie, Abhaengigkeit von Kioxia (100 % der Wafer, JV bis 2034), Geopolitik (82 % Auslandsumsatz, China 4.503 + Hongkong 5.126), KI-Investitionszyklus, Kundenkonzentration (Top 10 = 44 %).
- **Passt das zu ROIC und Margen?** Fuer den Zyklus ja: Bruttomargen von 7-16 % und ein negativer ROIC 2023-2025 sind mit einem breiten Burggraben unvereinbar. Ein "schmal" ist eher grosszuegig und laesst sich vor allem mit dem Branchen-Oligopol (hohe Eintrittsbarrieren) begruenden, nicht mit einem Vorteil von Sandisk gegenueber den Rivalen.
- **Widersprueche**: (1) Der ROIC von 113 % / 234 % ohne Goodwill im GJ 2026 wuerde isoliert einen sehr breiten Moat nahelegen. Er ist aber Knappheitsrente und kein Wettbewerbsvorteil. (2) Die Management-Ziele (Bruttomarge ca. 80 % dauerhaft) setzen eine Preismacht voraus, die der eigene Risikoteil des 10-K verneint ("austauschbar", "historisch fallende ASPs"). (3) Die "kapitalarme" Bilanz widerspricht der tatsaechlichen Fab-Intensitaet im JV.

## 14. Innerer Wert (`SNDK_bewertung.json`) – Bandbreite, keine Empfehlung

- **Annahmen der Datei**: Normalisierung ueber den Zyklus. Ausgangswert ist das 4-Jahres-Mittel der Owner Earnings, **2.086 Mio. = 1,83 USD je Aktie n. Split**. Varianten: ohne Kundensicherheiten 1.439; GJ 2026 allein 9.979 = 8,75 USD je Aktie. Phase 1 = 5 Jahre, Treasury 10 J. 4,88 %.
  - Pessimistisch g1 0 % / g2 1,0 % (Zyklus kippt wie 2023-2025)
  - Basis g1 4 % / g2 2,0 % (Mengenwachstum, Preise fallen langfristig)
  - Optimistisch g1 8 % / g2 2,5 % (NBMs glaetten, Datacenter waechst, Rueckkaeufe)
- **Markt** (11.12.2026, `SNDK_markt.csv`): Kurs 85,59 USD, 1.140 Mio. Aktien, Boersenwert **97.430**. Das entspricht dem 8,5-Fachen des Nettogewinns 2026, dem 9,8-Fachen der Owner Earnings 2026, dem **46,7-Fachen des Zyklusmittels** und dem 3,0-Fachen des auf das Jahr hochgerechneten Nettogewinns aus Q1 GJ27 (nur zur Einordnung).
- **Eigene Zwei-Phasen-Rechnung** (Diskontsatz 8 % bzw. 10 % = Mindestrendite-Spanne laut Datei; ohne Nettocash von ca. 5,2 Mrd.; Szenarien pess./Basis/opt.):

| Ausgangswert Owner Earnings | 10 % | 8 % |
|---|---|---|
| 1.439 (Zyklusmittel ohne Kundensicherheiten) | 15,5 / 20,0 / 24,8 Mrd. | 19,9 / 26,7 / 34,0 Mrd. |
| 2.086 (Zyklusmittel, Vorschlag der Datei) | 22,4 / 28,9 / 35,9 Mrd. | 28,8 / 38,7 / 49,3 Mrd. |
| 7.390 (GJ 2026 ohne Kundensicherheiten) | 79,5 / 102,5 / 127,1 Mrd. | 102,1 / 137,1 / 174,7 Mrd. |
| 9.979 (GJ 2026) | 107,4 / 138,4 / 171,7 Mrd. | 137,8 / 185,1 / 235,9 Mrd. |

- **Reverse DCF** (g2 2,5 %, 5 Jahre Phase 1): Vom Zyklusmittel 2.086 aus sind fuer 97,4 Mrd. **+34 % p. a. (10 %)** bzw. +25 % p. a. (8 %) noetig. Vom GJ 2026 aus (9.979) reichen **-5 % p. a. (10 %)** bzw. -11 % p. a. (8 %).
- **Einordnung**: Der Markt preist ein, dass das Gewinnniveau von 2026 im Wesentlichen erhalten bleibt, also dass der Zyklus durch NBMs und KI-Nachfrage dauerhaft hoeher liegt. Gemessen am Zyklusmittel ist das sehr viel; gemessen am aktuellen Lauf (Q1 GJ27) wenig. Die Bandbreite reicht von rund 15 bis ueber 230 Mrd. Ein belastbarer Einzelwert ist nicht moeglich. Die Daten der Datei enthalten nur einen Boom, keinen vollstaendigen Zyklus mit anschliessendem Abschwung.

---

## Staerken

1. **Schuldenfreie Bilanz** mit Nettocash von 5,2 Mrd. (10/2026), ungenutztem Revolver 1,5 Mrd. und EK-Quote 70 %.
2. **Enorme Ertragskraft im Aufschwung**: FCF 11,5 Mrd. (56,8 % Marge) im GJ 2026, FCF/Nettogewinn 1,0. In Q1 GJ27 Bruttomarge 85 % und FCF 6,3 Mrd. in einem Quartal.
3. **Geringe eigene Capex** (0,9-3,6 % des Umsatzes). Zugang zu sehr grosser, kostenguenstiger Fertigung ueber das Kioxia-JV (8 Fabriken, Wafer zu Kosten plus kleinem Aufschlag, Laufzeit bis 2034 verlaengert).
4. **Neue Langfristvertraege (NBMs)** ueber 59,8 + 31,3 Mrd. mit Kundenkautionen und Sicherheiten Dritter von 5,0 Mrd. Das koennte die Zyklik daempfen.
5. **Wachstumsfeld Datacenter/KI**: 325 -> 5.153 Mio. in zwei Jahren, 43,5 % des Umsatzes in Q1 GJ27, getragen von Menge und Preis.
6. **Konservative Ausblicke** (23/24 erreicht) und zuegige Entschuldung nach der Abspaltung.

## Risiken

1. **Preiszyklus**: Preisnehmer bei austauschbarem Produkt. Drei der vier Jahre waren Verlustjahre (Bruttomarge bis hinunter auf 7 %). Der Gewinn 2026/27 ist Knappheitsrente.
2. **Bewertung setzt Boom-Niveau voraus**: 47-faches Zyklusmittel der Owner Earnings. Fuer den Marktwert ist vom Zyklusmittel aus ein Wachstum von 25-34 % p. a. noetig.
3. **Verdeckte Kapitalintensitaet und Fixkosten**: JV-Verpflichtungen 6.559, 50 % der Fixkosten unabhaengig von der Abnahme, Leasinggarantien 923, 1,2 Mrd. an Kioxia. Owner Earnings und ROIC sind dadurch geschoent.
4. **Klumpen Kioxia**: 100 % der Wafer, Technologie gemeinsam, JV-Ende 2034, Hindernis bei Uebernahmen.
5. **Qualitaet des Cashflows 2026**: Rund 2,6 Mrd. stammen aus Kundensicherheiten/-vorauszahlungen, die schuldenaehnlich sind und sich im Abschwung umkehren koennen.
6. **Kapitalallokation im Hoch**: 9,5 Mrd. Rueckkaeufe zu Spitzenkursen (GJ26 zu durchschnittlich 200 USD n. Split vs. 85,59 USD am 11.12.2026), gleichzeitig Insiderverkaeufe von 137 Mio. USD und keine Insiderkaeufe. "100 % Excess Cash zurueck" laesst wenig Puffer fuer den naechsten Abschwung.
7. **Verwaesserung**: verwaesserte Aktien +6,9 % trotz Rueckkaeufen; SBC 232 plus 630 Steuern auf Net Share Settlement.
8. **Anreize**: Bonusziele ohne Kapitalbezug, durch den Windfall maximal ausgezahlt; Launch Grant mit absoluten Kurshuerden zu 300 % ausgezahlt.
9. **Geopolitik und Kundenkonzentration**: 82 % Auslandsumsatz (China + Hongkong 9,6 Mrd.), Exportkontrollen/Zoelle; Top-10-Kunden 44 %.
10. **Kurze Historie**: nur 4 Jahre, davon 2 Carve-out-Jahre. Es gibt keine Erfahrung, wie Sandisk als eigenstaendige Firma einen Abschwung uebersteht.

## Offene Fragen fuer die naechste Recherche

1. **Laengere Zyklushistorie**: Zahlen der alten SanDisk Corp. (bis 2016) bzw. des Flash-Segments von WDC 2017-2022 beschaffen, um Margen und ROIC ueber mindestens einen ganzen Zyklus zu sehen. Das betrifft vor allem das Tal 2019 und 2023.
2. **NBM-Mechanik**: Wie viel ist fester Preis, wie viel variabel? Was passiert bei einem Preisverfall unter das Vertragsniveau, und wann werden die Refund Liabilities (1.500) zurueckgezahlt?
3. **Tatsaechliche Kapitalintensitaet**: Anteilige Fab-Investitionen in Flash Ventures je Jahr (Capex des JV x 49,9 %) ermitteln und in die Owner Earnings einrechnen. Wie hoch faellt der angekuendigte Capex-Anstieg im GJ 2027 aus?
4. **Rueckkaufpreise Q1 GJ27** (5,0 Mrd.) und ob es eine Bewertungsgrenze fuer Rueckkaeufe gibt. Wie werden die Bonusziele GJ 2027 kalibriert (Proxy 2027)?
5. **Kapazitaetsplaene der Wettbewerber** (Samsung, SK Hynix, Micron, Kioxia, YMTC) – kuendigt sich das naechste Ueberangebot an? Eigener Vorschlag: Konkurrenzdaten (z. B. Micron) als Vergleich anlegen.
6. **Definition "Adjusted FCF"** im Mittelfristziel (ca. 50 % Marge): Sind Kundenvorauszahlungen/-sicherheiten enthalten?
7. **Rechtsvergleiche 93 Mio.** im GJ 2026: Worum ging es?
8. **Verwaesserung**: Abstand zwischen verwaesserten (ca. 154 Mio. vor Split = ca. 1.232 Mio. n. Split) und ausstehenden Aktien (1.140 Mio.) erklaeren, ausstehende PSU/Launch Grants beziffern.
9. **Cash ausserhalb der USA** (2.879) und Steuerverbindlichkeiten (1.286 kurzfristig): Auswirkung auf die verfuegbare Liquiditaet im GJ 2027.

---

*Hinweis: Diese Analyse ist eine Analysehilfe auf Basis der genannten Dateien und keine Anlageberatung. Sie enthaelt keine Kauf- oder Verkaufsempfehlung. Die Bewertung (Vergleich von Preis und innerem Wert) muss separat erfolgen. Die hier gezeigten Bandbreiten haengen vollstaendig von den Annahmen zum normalen Gewinnniveau ab. Alle je-Aktie-Werte aus 10-K/10-Q gelten vor dem 8:1-Split vom 19.11.2026.*
