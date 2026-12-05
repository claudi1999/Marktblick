# Palo Alto Networks, Inc. (PANW) – Value-Analyse GJ 2016–2026

_Analysehilfe, keine Anlageberatung. Stand: 12.11.2026._

**Grundlagen:** `daten/PANW.csv` (Quelle je Jahr in der Spalte `quelle`), `charts/PANW_wachstum.csv`, `charts/PANW_umsatz_vs_ebit.md/.png`, `charts/PANW_fundamentaldaten.png`, `charts/PANW_roic.csv` (scripts/roic.py), `charts/PANW_owner_earnings.csv` (scripts/owner_earnings.py), `daten/PANW_segmente.csv`, `_segmente_umsatzaufteilung.csv`, `_segmente_bruttomarge.csv`, `_bilanz.csv`, `_steuern.csv`, `_sondereinfluesse.csv`, `_schulden.csv`, `_preis_volumen.csv`, `_preis_aussagen.csv`, `_prognosen.csv`, `_ziele.csv`, `_kapitalallokation.csv`, `_akquisitionen.csv`, `_verguetung*.csv`, `_governance.csv`, `_directors_dealings.csv`, `_quartale.csv`, `_markt.csv` sowie die Notizen `_segmente_notizen.md`, `_roic_notizen.md`, `_owner_earnings_notizen.md`, `_preis_notizen.md`, `_management_notizen.md`, `_kapital_notizen.md` und die Dateien `_geschaeftsmodell.json`, `_verschuldung.json`, `_bewertung.json`. Alle Kennzahlen unten sind mit pandas aus diesen Dateien gerechnet; der innere Wert folgt der Rechenlogik von `scripts/dashboard.py` (Funktion `dcf`, Reverse DCF, Bewertbarkeits-Prüfung). Beträge in **Mio. USD**, Geschäftsjahr (GJ) endet am **31. Juli**.

**Wichtige Vorbemerkungen zu den Daten:**
- **Split-Bereinigung:** Aktien und EPS in `PANW.csv` sind vom Hauptagenten einheitlich auf den Stand nach dem 2:1-Split (Dez. 2024) umgerechnet (GJ 2016–2021 × 6 bzw. EPS ÷ 6, GJ 2022–2023 × 2 bzw. ÷ 2). Alle Je-Aktie-Werte sind damit vergleichbar.
- **Datenlücken:** Kein 10-K für GJ 2025 (Werte nur aus den Vergleichsspalten des 10-K 2026), ebenso für GJ 2017/2019/2021/2023. Der 10-K 2024 war nur über Seitenbilder lesbar. GJ 2016 ist nach altem Umsatzstandard (ASC 605) und nicht angepasst; GJ 2017 ist in der GuV angepasst, in der Kapitalflussrechnung nicht. **Keine Preis/Mengen-Zerlegung** (PANW berichtet keine), **kein Segment-EBIT** (nur ein berichtspflichtiges Segment).
- **Sondereffekte mit großer Wirkung:** GJ 2024 enthält einen einmaligen latenten Steuerertrag (netto rund 1,7 Mrd., Auflösung der Valuation Allowance). GJ 2026 enthält die Übernahme von CyberArk (11.02.2026, 21,1 Mrd., davon 18,5 Mrd. in 112 Mio. neuen Aktien) und Chronosphere (3,0 Mrd.) – im Ergebnis nur rund 5,5 Monate, in Bilanz und Aktienzahl voll.
- **SBC:** Die aktienbasierte Vergütung ist in Nettogewinn, Owner Earnings und ROIC **bereits als Kosten enthalten** (Start beim GAAP-Nettogewinn, kein Zurückaddieren). Sie wird unten nicht noch einmal abgezogen; ihre Wirkung zeigt sich in der **Verwässerung**, die separat gewürdigt wird. Im FCF (OCF − Capex) ist SBC dagegen *nicht* abgezogen – deshalb wird zusätzlich „FCF − SBC“ gezeigt.

---

## Kurzfazit

1. Palo Alto ist eine Wachstumsmaschine mit sehr starkem Cashflow: Der Umsatz stieg von 1.379 auf 11.480 (CAGR 23,6 %, kein einziges Rückgangsjahr), der FCF von 586 auf 4.113 (CAGR 21,5 %), und das Geschäft wird über Kundenvorauszahlungen (Deferred Revenue 14,8 Mrd.) finanziert, sodass das organische Wachstum praktisch kein Kapital braucht (Invested Capital 2017–2025 negativ, Capex 2–4 % vom Umsatz).
2. Der Gewinn je Aktie ist dagegen schwach und schwankend: GAAP-Gewinne erst ab GJ 2023, EPS 2026 nur 0,40 USD, die SBC (1.774 = 15,5 % vom Umsatz) übersteigt den Nettogewinn in jedem Jahr außer 2024, und die verwässerten Aktien stiegen trotz 6,1 Mrd. Rückkäufen um 3,4 % p. a. (2016–2025) – plus 112 Mio. Aktien für CyberArk; gut die Hälfte der Owner Earnings stammt zudem aus dem Wachstum der Deferred Revenue.
3. Mit CyberArk/Chronosphere hat sich das Profil 2026 gedreht: Goodwill 22,0 Mrd., ROIC 4,6 % (unter der 10-jährigen US-Treasury von 4,98 %), operativer Verlust der Zukäufe −797 – und der Kurs von 323,93 USD liegt mit einem Börsenwert von rund 265 Mrd. (KGV 863, FCF-Rendite 1,6 %) weit über allen Szenarien der Bewertungsdatei (Basis 50–146 USD bei 10 % bzw. 4,98 %); eingepreist sind rund 18 % Owner-Earnings-Wachstum je Aktie p. a. über zehn Jahre bereits beim Treasury-Satz.

---

## Kennzahlentabelle

| GJ | Umsatz | EBIT | Netto­gewinn | FCF | EPS verw. (USD) | Brutto-M. % | EBIT-M. % | Netto-M. % | FCF-M. % | FCF/NI | Owner Earnings | SBC | SBC/Umsatz % | FCF − SBC | ROE % | Invested Capital | NOPAT | ROIC % | Capex/Umsatz % | Sachanl./Umsatz % | Capex/D&A | Aktien verw. (Mio.) | BVPS (USD) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016¹ | 1.379 | −157 | −193 | 586 | −0,37 | 73,2 | −11,4 | −14,0 | 42,5 | n. a. | 73 | 393 | 28,5 | 193 | neg. | – | – | – | 5,3 | – | 1,69 | 522,6 | 1,65 |
| 2017 | 1.755 | −166 | −203 | 705 | −0,37 | 72,9 | −9,4 | −11,6 | 40,2 | n. a. | 207 | 475 | 27,0 | 231 | neg. | −885 | −118 | n. a. | 9,3 | 12,0 | 2,73 | 543,6 | 1,69 |
| 2018 | 2.274 | −104 | −122 | 926 | −0,22 | 71,6 | −4,6 | −5,4 | 40,7 | n. a. | 333 | 497 | 21,8 | 429 | neg. | −1.051 | −74 | n. a. | 4,9 | 12,0 | 1,16 | 550,2 | 2,07 |
| 2019 | 2.900 | −54 | −82 | 924 | −0,14 | 72,1 | −1,9 | −2,8 | 31,9 | n. a. | 363 | 568 | 19,6 | 357 | neg. | −369 | −38 | n. a. | 4,5 | 10,2 | 0,85 | 567,0 | 2,73 |
| 2020 | 3.408 | −179 | −267 | 821 | −0,46 | 70,7 | −5,3 | −7,8 | 24,1 | n. a. | 245 | 658 | 19,3 | 163 | neg. | 269 | −127 | n. a. | 6,3 | 10,2 | 1,04 | 581,4 | 1,91 |
| 2021 | 4.256 | −304 | −499 | 1.387 | −0,86 | 70,0 | −7,1 | −11,7 | 32,6 | n. a. | 351 | 895 | 21,0 | 493 | neg. | 505 | −216 | n. a. | 2,7 | 7,5 | 0,45 | 578,4 | 1,09 |
| 2022 | 5.502 | −189 | −267 | 1.792 | −0,45 | 68,8 | −3,4 | −4,9 | 32,6 | n. a. | 925 | 1.011 | 18,4 | 781 | neg. | −472 | −134 | n. a. | 3,5 | 6,5 | 0,68 | 591,2 | 0,35 |
| 2023 | 6.893 | 387 | 440 | 2.631 | 0,64 | 72,3 | 5,6 | 6,4 | 38,2 | 5,98 | 1.610 | 1.075 | 15,6 | 1.557 | 25,2 | −1.414 | 301 | n. a. | 2,1 | 5,1 | 0,52 | 684,6 | 2,84 |
| 2024 | 8.027 | 684 | 2.578² | 3.101 | 3,64² | 74,3 | 8,5 | 32,1² | 38,6 | 1,20² | 2.132 | 1.076 | 13,4 | 2.025 | 49,9² | −2.183 | 486 | n. a. | 2,0 | 4,5 | 0,55 | 708,0 | 7,95 |
| 2025³ | 9.221 | 1.243 | 1.134 | 3.469 | 1,60 | 73,4 | 13,5 | 12,3 | 37,6 | 3,06 | 2.803 | 1.295 | 14,0 | 2.174 | 14,5 | −2.632 | 883 | n. a. | 2,7 | 4,2 | 0,72 | 709,0 | 11,71 |
| 2026⁴ | 11.480 | 695 | 307 | 4.113 | 0,40 | 70,4 | 6,1 | 2,7 | 35,8 | 13,40 | 2.947 | 1.774 | 15,5 | 2.339 | 1,1 | 19.808 | 398 | 4,6 | 3,8 | 4,6 | 0,51 | 764,0 | 33,73 |

ROE = Nettogewinn / Eigenkapital zum Jahresende (bei Verlusten „neg.“; 2022 rechnerisch −127 % bei nur 210 Eigenkapital). Invested Capital, NOPAT und ROIC aus `roic.py`; Deferred Revenue gilt als operativ, deshalb ist das IC 2017–2025 fast immer negativ und der ROIC „n. a.“ (nicht sinnvoll). BVPS = Eigenkapital / Aktien am Jahresende. D&A enthält Amortisation erworbener immaterieller Werte (2026: 638 von 855).
¹ GJ 2016 nach ASC 605, nicht angepasst. ² GJ 2024 inkl. latentem Steuerertrag netto rund 1,7 Mrd.; bereinigter Nettogewinn 878 (bereinigtes EPS rund 1,24 USD). ³ GJ 2025 nur aus Vergleichsspalten des 10-K 2026. ⁴ GJ 2026 inkl. CyberArk ab 11.02.2026 und Chronosphere; Nettogewinn belastet durch Fair-Value-Verlust der CyberArk-Wandelanleihe/Capped Calls (−562) und Akquisitionskosten (−412, nicht bereinigt).

**Verschuldung und Liquidität (aus `PANW_schulden.csv`, `PANW_verschuldung.json`, `PANW.csv`):**

| GJ | Finanz­schulden | Cash + kurzfr. Anlagen | EBITDA | EBIT/Zins | (OCF + gez. Zinsen)/gez. Zinsen | Netto­finanz­schulden | NFS/EBITDA | D/E | Schulden/FCF (J.) | Cash Ratio | Cash/kurzfr. FS | Current Ratio | Quick Ratio | Cash/Umsatz % | OCF/NI | FCF − Rückkäufe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | 500 | 734 | −115 | −6,7 | n. a. (0 Kupon) | – | – | 0,56 | 0,9 | – | – | – | – | 53,3 | neg. | 586 |
| 2017 | 525 | 1.375 | −106 | −6,8 | n. a. (0 Kupon) | −850 | Nettocash | 0,57 | 0,7 | 1,14 | – | 1,65 | 1,50 | 78,3 | neg. | 294 |
| 2018 | 1.920 | 3.403 | −8 | −3,5 | 1.299 | −1.483 | Nettocash | 1,65 | 2,1 | 1,59 | 6,18 | 1,93 | 1,81 | 149,7 | neg. | 667 |
| 2019 | 1.430 | 2.803 | 100 | −0,6 | 79 | −1.373 | Nettocash | 0,90 | 1,5 | 1,37 | – | 1,78 | 1,65 | 96,7 | neg. | 594 |
| 2020 | 3.084 | 3.748 | 27 | −2,0 | 78 | −664 | Nettocash | 2,80 | 3,8 | 1,39 | – | 1,91 | 1,78 | 110,0 | neg. | −377 |
| 2021 | 3.226 | 2.901 | −44 | −1,9 | 76 | 325 | n. a. (EBITDA < 0) | 5,08 | 2,3 | 0,57 | 1,86 | 0,91 | 0,81 | 68,2 | neg. | 209 |
| 2022 | 3.677 | 3.635 | 94 | −6,9 | 99 | 42 | 0,45 | 17,51 | 2,1 | 0,44 | 0,99 | 0,77 | 0,70 | 66,1 | neg. | 900 |
| 2023 | 1.992 | 2.390 | 670 | 14,2 | 139 | −399 | Nettocash | 1,14 | 0,8 | 0,31 | 1,20 | 0,78 | 0,63 | 34,7 | 6,32 | 2.359 |
| 2024 | 964 | 2.579 | 968 | 82,4 | 583 | −1.615 | Nettocash | 0,19 | 0,3 | 0,34 | 2,68 | 0,89 | 0,68 | 32,1 | 1,26 | 2.534 |
| 2025 | 0 | 2.904 | 1.586 | 414 | n. a. | −2.904 | Nettocash | 0,00 | 0,0 | 0,36 | – | 0,94 | 0,73 | 31,5 | 3,28 | 3.469 |
| 2026 | 1.774⁵ | 3.071 | 1.550 | n. a. (Zins 0) | n. a. (0 Kupon) | −1.297 | Nettocash | 0,06 | 0,4 | 0,31 | – | 0,87 | 0,68 | 26,8 | 14,83 | 3.113 |

Finanzschulden = ausschließlich Wandelanleihen (Buchwert). EBITDA = EBIT + D&A laut KFR. Nettofinanzschulden ohne Leasing und **ohne langfristige Anlagen** (2026: 4.835 investment-grade Anleihen). Quick Ratio = (Cash + kurzfr. Anlagen + Forderungen LuL) / kurzfr. Verbindlichkeiten (Vorräte nicht ausgewiesen). Bis GJ 2021 bestand der Zinsaufwand überwiegend aus nicht zahlungswirksamer Disagio-Amortisation; bezahlt wurden nur 0–20 p. a. 2018 basiert die Bilanz auf dem 10-K 2018 (vor ASC-606-Anpassung).
⁵ 2026: CyberArk-2030-Notes zum Fair Value 1.774; Nennwert rund 1.097, Kupon 0,0 %.

**Wachstum (CAGR):**

| Kennzahl | GJ 2016 | GJ 2026 | CAGR | Jahre mit Rückgang (von 10) |
|---|---|---|---|---|
| Umsatz | 1.379 | 11.480 | +23,6 % (2017–26: +23,2 %; 2021–26: +22,0 %; 2023–26: +18,5 %) | 0 |
| Bruttogewinn | 1.009 | 8.077 | +23,1 % | 0 |
| EBIT | −157 | 695 | n. a. (Start negativ) | 4 (2017, 2020, 2021, 2026) |
| Nettogewinn | −193 | 307 | n. a.; 2023–25: +60,6 %, 2023–26: −11,3 % | 5 (2017, 2020, 2021, 2025, 2026) |
| EPS verwässert | −0,37 | 0,40 | n. a.; 2023–25: +58,1 %, 2023–26: −14,5 % | 5 |
| Free Cashflow | 586 | 4.113 | +21,5 % | 2 (2019, 2020) |
| FCF je verw. Aktie | 1,12 | 5,38 | +17,0 % | – |
| FCF − SBC | 193 | 2.339 | +28,3 % | – |
| Owner Earnings | 73 | 2.947 | rechnerisch +44,8 % (Basis zu klein); 2022–26: +33,6 % | 1 (2020) |
| NOPAT | – | 398 | 2023–25: +71,4 % p. a.; 2026 −55 % | – |
| Verwässerte Aktien | 522,6 | 764,0 | +3,9 % (2016–25: +3,4 %) | – |

**Markt (zur Einordnung):** Kurs 323,93 USD (Nasdaq intraday, 12.11.2026, `PANW_markt.csv`) × 818 Mio. ausstehende Aktien (31.08.2026) = Börsenwert rund **264.975**. Das ist das **863-fache** des Nettogewinns 2026 (234-fach 2025; 358-fach auf den bereinigten Nettogewinn 2026 von 741), das **64-fache des FCF** 2026 (FCF-Rendite 1,55 %; FCF − SBC: 0,88 %), das 23-fache des Umsatzes und das 9,6-fache des Buchwerts. Owner-Earnings-Rendite 1,11 % (2026) bzw. 0,79 % auf die normalisierten Owner Earnings (2.083). Mit Cash und allen Anlagen (7.906) abzüglich Wandelanleihe (1.774) beträgt die Nettoliquidität rund 6.132; der Unternehmenswert liegt bei rund 258.800.

---

## Prüfung nach Kriterien

### 1. Wachstum
- **Umsatz:** außergewöhnlich stark und lückenlos – +23,6 % p. a. über zehn Jahre, schwächstes Jahr GJ 2025 mit +14,9 %, kein Rückgangsjahr, auch im Pandemiejahr 2020 (+17,5 %). Seit 2023 verlangsamt (+18,5 % p. a. 2023–26); **organisch** lag GJ 2026 bei +14,4 % (10.548 ohne 932 aus Zukäufen; `_preis_volumen.csv`, Proxy 2026 S. 157). Das Wachstum kommt aus Subscription (357 → 6.239, ×17,5), nicht aus Hardware.
- **Gewinn:** Bis GJ 2022 operative Verluste trotz Bruttomargen über 68 %, weil Vertrieb, F&E und vor allem SBC (19–28 % vom Umsatz) die Bruttogewinne aufzehrten. Erst ab 2023 GAAP-Gewinne. Ein CAGR für EBIT, Nettogewinn und EPS ist wegen negativer Startwerte nicht berechenbar (`PANW_umsatz_vs_ebit.md`: „NICHT BERECHENBAR“). Der bereinigte Nettogewinn stieg 438 (2023) → 878 (2024) → 1.038 (2025) und fiel 2026 auf 741 (CyberArk-Kosten).
- **FCF:** +21,5 % p. a., aber FCF je Aktie nur +17,0 % p. a. – die Differenz von rund 4 Pp. ist die **Verwässerung**.
- **EPS vs. Gewinn – Verwässerung statt Rückkäufe:** Die verwässerten Aktien stiegen von 522,6 Mio. (2016) auf 709 Mio. (2025), +3,4 % p. a., **obwohl** PANW 2017–2026 für 6.108 eigene Aktien zurückkaufte. Ursache ist die SBC (Summe 2016–2026: 9.715). 2026 kamen 112 Mio. Aktien für CyberArk hinzu (Aktien am Jahresende 668 → 815 Mio., ausstehend 818 Mio. per 31.08.2026; Prognose GJ 2027: 844–847 Mio. verwässert). Der Gewinn je Aktie wächst damit systematisch **langsamer** als der Gewinn. Der Rückkauf-Zeitpunkt war günstig (Ø 69 USD GJ 2023, 142 USD 2024, 147,70 USD 2026 vs. heute 324 USD), aber die Rückkäufe neutralisieren die SBC nicht.

### 2. Beständigkeit
- **Umsatz 0 Rückgangsjahre**, Bruttogewinn 0, FCF nur 2 (2019 −0,2 %, 2020 −11,2 %), Owner Earnings 1 (2020). EBIT 4, Nettogewinn und EPS je 5 Rückgangsjahre (2024/25 durch den Steuersondereffekt verzerrt).
- **Krisen:** In der Pandemie (GJ 2020) wuchs der Umsatz weiter (+17,5 %), aber das Produktgeschäft sank (−2,9 % „product mix and pricing“), EBIT fiel von −54 auf −179, FCF −11 %. In der Lieferkettenphase GJ 2022 fiel die Produktmarge von 72,5 % auf 66,6 %. Beim Strategiewechsel zur „Platformization“ (Feb. 2024) brach das Billings-Wachstum von 23,1 % auf 11,0 % ein, Umsatz und Billings verfehlten die Prognose – der Umsatz wuchs trotzdem +16,5 %.
- **GJ 2026:** EBIT −44 % (1.243 → 695), Nettogewinn −73 % durch Akquisitionskosten, G&A +103 % und den Fair-Value-Verlust der Wandelanleihe; FCF dennoch +18,6 %. Abgeleitetes Q4 GJ 2026 (Jahr minus Q1–Q3 aus `_quartale.csv`): EBIT 172, Nettogewinn −282, FCF 1.254.
- Urteil: Im Umsatz und Cashflow sehr beständig (80 % wiederkehrend), in der GAAP-Ertragslage unbeständig – geprägt von SBC, Akquisitionen und Sondereffekten.

### 3. Gewinnqualität
- **FCF/Nettogewinn** ist über die ganze Periode nicht sinnvoll (Nettogewinn kumuliert 2016–2026 nur 2.826, FCF 20.456). Seit dem ersten Gewinnjahr 2023 kumuliert: FCF 13.314 / NI 4.459 = **3,0**; OCF/NI 2023–2026 je 6,3 / 1,3 / 3,3 / 14,8. Formal „sehr gut“, aber der hohe Faktor hat zwei Gründe, die man trennen muss:
  1. **SBC** (1.774 im Jahr 2026) ist im Nettogewinn Aufwand, im OCF aber nicht zahlungswirksam. Die Kosten werden in Aktien bezahlt – das ist echte Verwässerung, kein Cash-Vorteil für Altaktionäre. FCF − SBC 2026: 2.339 (20,4 % vom Umsatz).
  2. **Deferred Revenue:** Kunden zahlen Abos im Voraus. Der Bestand stieg von 1.774 (2017) auf 14.756 (2026, inkl. CyberArk).
- **Owner Earnings** (`charts/PANW_owner_earnings.csv`; SBC bereits als Kosten enthalten, Start beim GAAP-Nettogewinn): 2023 1.610, 2024 2.132, 2025 2.803, 2026 2.947 – das 2,4- bis 4,0-fache des bereinigten Nettogewinns. Rechnung 2026: bereinigter NI 740,9 + D&A 855 − Maintenance-Capex 166,9 + ΔNWC 1.518 = 2.947.
- **Abhängigkeit vom Working Capital:** Die ΔNWC (v. a. wachsende Deferred Revenue) trägt 2023–2026 jeweils **52–65 % der Owner Earnings** (2026: 1.518 von 2.947). **Ohne ΔNWC** blieben 560 (2023), 998 (2024), 1.215 (2025), 1.429 (2026). Dieser Zufluss existiert nur, solange die Billings wachsen. Laut `_owner_earnings_notizen.md` schmeichelt die übernommene Deferred Revenue von CyberArk der bilanziellen ΔNWC 2026 um rund 350 gegenüber der KFR-Sicht.
- **Weitere Schwächen der Owner-Earnings-Basis:** D&A 2026 enthält 638 Amortisation erworbener immaterieller Werte (nicht zahlungswirksam, korrekt addiert, hebt 2026 aber stark an). Der Maintenance-Capex ist ein Proxy (167 = Mittel von min(Capex, D&A)). Steuereffekte der Bereinigungen sind mit 28,9 % geschätzt, obwohl bis 2023 eine volle Valuation Allowance bestand.
- **Größte Sondereinflüsse** (`_sondereinfluesse.csv`): 2024 Steuerertrag +1.700 netto (bereinigt). 2026 Fair-Value-Verlust 2030-Notes/Capped Calls −562 (steuerlich nicht abzugsfähig, bereinigt), Earn-out-Neubewertung IBM QRadar +117 (2025: +135, bereinigt), Steuereffekt Umstrukturierung +45. **Nicht bereinigt** (3-Jahres-Regel, wiederkehrend): Akquisitionskosten in jedem Jahr 2022–2026 (2026: −412, v. a. CyberArk; bereinigt wären es rund +290 Owner Earnings), Rechtsfälle (2024 −212 inkl. Centripetal, 2025 +31).
- **Hinweis zur SBC:** „Owner Earnings minus SBC“ (2026: 1.173) wäre ein doppelter Abzug und ist als Basis zu streng. Die SBC-Last zeigt sich stattdessen in der Aktienzahl (Punkt 1) und muss in Je-Aktie-Wachstumsraten berücksichtigt werden.

### 4. Margen
- **Bruttomarge:** stabil hoch im Band 68,8 % (2022) bis 74,3 % (2024), 2026 70,4 % (CyberArk-Amortisation, Cloud-Hosting). Kein Aufwärtstrend über zehn Jahre. Non-GAAP 77,6 % (2024) → 75,8 % (2026).
- **EBIT-Marge:** −11,4 % (2016) → −1,9 % (2019) → −7,1 % (2021) → +5,6 % (2023) → **13,5 % (2025)** → 6,1 % (2026). Steigend bis 2025 (operativer Hebel, sinkende SBC-Quote von 28,5 % auf 14,0 %), 2026 Rückschlag durch Zukäufe (CyberArk/Chronosphere: 930 Umsatz, −797 operatives Ergebnis). Non-GAAP-Marge laut PANW rund 29 % – der Abstand zum GAAP-Wert ist vor allem SBC und Amortisation.
- **Nettomarge:** negativ bis 2022, 6,4 % (2023), 32,1 % (2024, Steuerertrag), 12,3 % (2025), 2,7 % (2026).
- **FCF-Marge:** sehr hoch und stabil, 24,1 % (2020) bis 42,5 % (2016), 2023–2026 35,8–38,6 % (PANW-„Adjusted FCF-Marge“ vier Jahre in Folge ≥ 38 %). FCF − SBC-Marge: 14,0 % (2016) → 20,4 % (2026).
- Urteil: Brutto- und FCF-Marge stabil auf hohem Niveau, GAAP-Margen steigend bis 2025, 2026 durch Zukäufe gedrückt. Die Lücke zwischen FCF-Marge (36 %) und GAAP-Marge (6 %) ist das Kernthema: Sie besteht aus SBC, Vorauszahlungen und Akquisitions-Amortisation.

### 5. Kapitalrendite
- **ROE:** bis 2022 negativ (Verluste). 2023 25,2 %, 2024 49,9 % (Steuerertrag), 2025 14,5 %, 2026 1,1 %. **ROE nach Buffett** (bereinigter NI / Ø Eigenkapital): 44,7 % (2023), 25,4 % (2024), 16,0 % (2025), 4,2 % (2026). Der fallende Verlauf liegt weniger am Geschäft als am **aufgeblähten Eigenkapital**: Es stieg von 210 (2022) auf 27.492 (2026) durch SBC-Gutschriften, die Aktivierung latenter Steuern 2024 und 18,5 Mrd. CyberArk-Aktien – bei kumulierten Nettogewinnen von nur 2.826 seit 2016.
- **ROE auf Eigenkapital ohne Goodwill:** 2020–2023 nicht sinnvoll (EK ohne Goodwill negativ), 2024 48,3 %, 2025 31,9 %, 2026 13,5 %. Materielles Eigenkapital (ohne Goodwill und immaterielle Werte) 2026: **−1.535**.
- **ROIC (roic.py):** 2017–2025 nicht aussagekräftig, weil das Invested Capital negativ ist (2017 −885, 2025 −2.632; Ausnahme 2020/21 leicht positiv). PANW arbeitet operativ mit „negativem Kapital“: Die Kunden finanzieren mit Vorauszahlungen mehr als die gesamten operativen Aktiva. Das ist ein starkes Moat-Indiz (Wechselkosten, Mehrjahresverträge), aber keine Prozentzahl. Aussagekräftiger sind die absoluten Werte: NOPAT 301 (2023) → 486 → 883 (2025), NOPAT-Marge 4,4 % → 9,6 %.
- **2026 nach CyberArk:** IC springt auf 19.808 (Goodwill 22.010), **ROIC 4,6 %** (auf Ø-IC 8.588) – und das bei nur 5,5 Monaten CyberArk-Ergebnis, erhöhten G&A und Akquisitionskosten. Der Wert ist stark verzerrt, liegt aber unter der US-Treasury-Rendite (4,98 %). **ROIC ohne Goodwill** ist auch 2026 nicht sinnvoll (IC ohne Goodwill −2.202).
- **Reinvestitionsrate:** 2017–2025 ΔIC −1.747 bei Σ NOPAT 1.080 → **negativ**: Das organische Wachstum hat Kapital *freigesetzt*. 2017–2026 ΔIC +20.693 / Σ NOPAT 1.478 = 1.400 % (fast nur CyberArk/Chronosphere). Implizites Wachstum (Rate × ROIC) ist so nicht berechenbar; tatsächliches NOPAT-Wachstum 2023–2025 +71 % p. a., 2026 −55 %.
- **ROIIC:** 2025→2026: ΔNOPAT −485 / ΔIC +22.440 = **−2,2 %**; 2023→2026: **+0,5 %** (roic.py `roiic_3j`). Das neue (zugekaufte) Kapital verdient bisher weit weniger als das bestehende Geschäft. Fairerweise: Ein volles CyberArk-Jahr fehlt noch.
- **Kapitalbedarf für Wachstum (ΔIC/ΔUmsatz):** 2017–2025: −0,23 (ohne Goodwill −0,81) → **negativ = Wachstum finanziert sich selbst**, besser als „sehr kapitalarm“. 2017–2026: +2,13 → **kapitalintensiv**, aber ausschließlich durch Goodwill; ohne Goodwill −0,11. Organisch kapitalarm, über Zukäufe sehr teuer.
- **Rendite auf einbehaltene Gewinne:** formal (EPS 0,40 − (−0,37)) / Σ EPS 2017–2026 (3,77, keine Dividende) = 20,4 % → „gut“, aber **nicht aussagekräftig** (negativer Startwert, Summe von 2024 mit Steuerertrag dominiert). 2023→2025: 18,3 %; 2023→2026: −4,3 %. **Mögliches Wachstum** ROE × (1 − 0 % Ausschüttung) = ROE selbst; bei ROE 2025 14,5 % vs. tatsächlichem EPS-Wachstum 2023–25 +58 % p. a. und 2023–26 −14,5 % p. a. – die Regel greift bei diesem Profil nicht.
- **ROE vs. ROIC (Hebel):** Nicht vergleichbar, weil der ROIC bis 2025 negativ-kapitalbasiert ist. PANW hat Nettocash (2026: −1.297 ohne, rund −6.132 mit langfristigen Anlagen). Ein hoher ROE kommt also nicht aus Hebel, sondern aus dem kleinen Eigenkapital bis 2023 und dem Steuerertrag 2024. **Eigenkapitalquote:** 31,3 % (2016) → 1,7 % (2022) → 33,2 % (2025) → 56,7 % (2026).

### 6. Segmente (`PANW_segmente.csv`, `_segmente_notizen.md`, `_segmente_umsatzaufteilung.csv`, `_segmente_bruttomarge.csv`)
- PANW berichtet **nur ein Segment** (CODM steuert über das Konzern-Nettoergebnis); kein Segment-EBIT. Beurteilung daher über Umsatzarten und Bruttomarge.
- **Subscription & Support trägt:** 708 (2016, 51,3 % vom Umsatz) → 9.200 (2026, 80,1 %); Subscription allein 357 → 6.239. Bruttomarge 72,5–73,4 % (2016–2025), 2026 69,2 % (Amortisation CyberArk/Chronosphere, Cloud-Hosting). NGS ARR 0,65 Mrd. (2020) → 5,58 Mrd. (2025) → 9,10 Mrd. (2026; ohne CyberArk 7,69 Mrd.; Definition 2026 erweitert).
- **Product (Hardware + Lizenzen) belastet die Stabilität:** 671 → 2.280, Anteil 48,7 % → 19,9 %; zyklisch (2020 −2,9 %, 2024 +1,6 %), Marge 66,6 % (2022) bis 78,3 % (2024), 2026 75,1 %. Support hängt an der installierten Hardware-Basis (2025 nur +9,3 %).
- **Plattformen (Supplemental, keine GAAP-Segmente):** Network & AI Security 8.354 (72,8 %), Cortex 1.920 (16,7 %), Idira/CyberArk 614 (5,3 %, nur 5,5 Monate), Sonstiges 592.
- **Zukäufe belasten 2026:** CyberArk + Chronosphere 930 Umsatz, −797 operatives Ergebnis (S. 261).
- **Regionen:** gleichmäßiges Wachstum 2026 (Americas +24 %, EMEA +27 %, APAC +25 %); USA-Anteil 65,4 % (2016) → 61,9 % (2026).

### 7. Kapitalintensität
- **Capex/Umsatz:** 2,0–3,8 % seit 2021 (Spitze 9,3 % 2017 mit Hauptsitzumzug) → **kapitalarm**. 2026 440 inkl. 91 Landkauf neben dem Hauptsitz.
- **Sachanlagen/Umsatz:** 12,0 % (2017) → 4,6 % (2026) → **arm** (< 20 %).
- **Capex/D&A:** seit 2021 0,45–0,72, also **Capex < D&A**. Prüfung in der vorgegebenen Reihenfolge: (1) *Substanzverzehr?* Nein – Sachanlagen brutto stiegen von 313 (2017) auf 1.270 (2026), netto von 211 auf 523. (2) *Investitionszyklus?* Nein. (3) *Expansion abgeschlossen?* Nein. (4) **Kapitalarm + Verzerrung:** D&A enthält die Amortisation erworbener immaterieller Werte (2026: 638 von 855). Gegen die reine Sachanlagen-Abschreibung 2026 (855 − 638 = 217) liegt Capex/D&A bei rund 2,0, also expansiv. Für die Vorjahre ist die Aufteilung in den Daten nicht vorhanden.
- Rechenzentren und Hauptsitz sind gemietet; Hardware-Fertigung ist ausgelagert (Flex). Das Kapital fließt in Akquisitionen, nicht in Sachanlagen (`_kapital_notizen.md`).

### 8. Preissetzungsmacht (`_preis_volumen.csv`, `_preis_aussagen.csv`, `_preis_notizen.md`)
- **Keine Preis/Mengen-Zerlegung**; Preise weltweit in USD festgelegt. Qualitative Aussagen nur bis 2020: Preiseffekt „not significant“ (2017/2018, Subscription 2020); 2020 Produktumsatz −2,9 % „due to product mix and pricing“ trotz höherer Stückzahlen – der einzige berichtete Preiseffekt ist **negativ**. Ab 2022 nur noch „increased demand“. 2026 Hinweis, Zölle könnten „further“ Hardware-Preiserhöhungen nötig machen (nicht beziffert).
- **Indizien:** Bruttomarge hoch (69–74 %), aber ohne Aufwärtstrend; Margeneinbußen bei Kostenschüben (2022 Lieferkette, 2026 Speicher/Zölle) zeigen, dass Kosten nicht sofort weitergegeben wurden. RPO 4,3 Mrd. (2020) → 21,2 Mrd. (2026, +34 %), davon 9,3 Mrd. in 12 Monaten – Bindung, nicht Preis.
- **Platformization (seit Feb. 2024):** bewusster Verzicht auf kurzfristige Ergebnisse, Billings-Wachstum 23,1 % → 11,0 %; Billings seit 2025 nicht mehr berichtet. Finanzierungsforderungen an Kunden (2–5 Jahre) 1.536 (2026) als weiterer Hebel.
- **Risikofaktoren:** Preisdruck, Bündelung, „zero or negative margins“ bei Konkurrenten; neu 2026: Hyperscaler „at low or no incremental cost“, KI-Anbieter, Verbrauchsoptimierung der Kunden.
- Urteil (übereinstimmend mit den Notizen): **moderate, nicht direkt belegte Preissetzungsmacht.** Das Wachstum kommt aus Menge, Cross-Selling und Akquisitionen, nicht aus Preiserhöhungen. Die starke Kundenbindung (negatives IC, RPO) ist belegt, die Preismacht nicht.

### 9. Management (`_management_notizen.md` und Management-Dateien)
- **Prognosen:** 16 von 18 bewertbaren Jahresausblicken GJ 2023–2026 erreicht oder übertroffen (89 %). Beide Verfehlungen in GJ 2024 (Billings 10,21 statt 10,9–11,0 Mrd., Umsatz 8,03 statt 8,15–8,20 Mrd.) wegen des Platformization-Schwenks, im Release als „updating guidance“ verpackt. EPS- und FCF-Prognosen werden fast immer übertroffen (konservativ). Unterjährig 25 Anhebungen, 8 Bestätigungen, 6 Senkungen.
- **Mittelfristziele:** Adjusted FCF-Marge um 38 % vier Jahre in Folge erreicht. NGS-ARR-Ziel 2030 nach CyberArk von 15 auf **20 Mrd.** angehoben (von 9,10 Mrd. = rund 21,8 % p. a.; organischer Anteil nicht genannt). Netto-Null-Ziel im Proxy 2026 nicht mehr erwähnt.
- **Kapitalallokation 2016–2026:** OCF 22,4 Mrd., Capex 2,0 Mrd., Barzukäufe 9,2 Mrd., dazu 18,9 Mrd. in Aktien (v. a. CyberArk), Rückkäufe 6,1 Mrd., keine Dividende, SBC 9,7 Mrd. FCF − Rückkäufe kumuliert +14.348, nach Barzukäufen rund +5.180. Keine festen Allokationsregeln. 24 Zukäufe GJ 2019–2026; bisher keine Goodwill-Wertminderung. Ob CyberArk/Chronosphere die Kapitalkosten verdienen, ist offen („exceeding our expectations“ ohne Kennzahl).
- **Vergütung:** CEO laut SCT 125 Mio. (2018), 151 Mio. (2023), 99,7 Mio. (2025), 80,3 Mio. (2026); Pay Ratio 308:1. Rund 96 % der Zielvergütung sind PSUs auf **NGS ARR und Non-GAAP-EPS (ohne SBC!)** × relativer TSR – kein ROIC, kein FCF je Aktie. Zweimal Regeländerung zugunsten des Managements (FY24-PSUs: Kennzahlwechsel nach 0 % Billings-Erreichung, Auszahlung 286 %; FY26: Zukäufe < 4 % Börsenwert zählen nachträglich mit). Say-on-Pay 2023 nur 38 %, 2025 46 % Zustimmung; maximale PSU-Auszahlung sinkt bis GJ 2027 von 600 % auf 300 %. **Die Anreize belohnen ARR-Wachstum (auch zugekauft) und ignorieren die Verwässerung durch SBC.**
- **Governance:** CEO = Chair (Arora seit 2018), CFO Golechha seit 2021 (davor drei CFO-Wechsel 2017–2021). Klassifizierter Board trotz 93 % Aktionärsvotum für jährliche Wahlen; Verpfändungen erlaubt (CEO Prepaid Variable Forward über 500.000 Aktien Okt. 2026, Gründer Zuk 892.286 Aktien verpfändet). Prüfer EY seit 2009, uneingeschränkte Testate. Kommunikation stark Non-GAAP-lastig, GAAP-EPS-Rückgang 2026 (−75 %) aber offen genannt.
- **Directors' Dealings (`_directors_dealings.csv`, Nov. 2023 bis Nov. 2026, secform4.com):** 112 Verkäufe über **2.164 Mio. USD** gegenüber **1 Kauf** über 10,0 Mio. (Arora, 27.03.2026, 68.085 Aktien zu 146,87 USD nach Kursrückgang). Größte Verkäufer: Arora 1.056 Mio. (überwiegend Aktien aus der Performance-Option 2018, Ausübungspreis 33,08 USD), Klarich 608 Mio. (Plan-Muster), Zuk 371 Mio., Lead Independent Director Donovan 43 Mio. Seit April 2026 18 Verkäufe über 67 Mio., darunter President Jenkins (Nov. 2026, 352–359 USD) und CFO Golechha (Sept. 2026, 391,60 USD). Verkäufe nach Optionsausübungen sind bei so hoch vergüteten Managern üblich; das Verhältnis von 216:1 (Volumen) ist dennoch kein Signal von Insider-Zuversicht auf dem aktuellen Kursniveau. Nicht gegen Original-Form-4 geprüft.

### 10. Bilanz und Verschuldung
- **Schulden/FCF:** maximal 3,8 Jahre (2020), seit 2023 unter 1 (2026: 0,43 auf Fair Value, 0,27 auf Nennwert 1.097) → **sehr gering**. Einzige Finanzschuld ist die von CyberArk übernommene 0,0-%-Wandelanleihe 2030 (Nennwert rund 1.097, von PANW garantiert). Historisch: Wandelanleihen 2019/2023/2025 (0–0,75 % Kupon), alle getilgt bzw. gewandelt.
- **Zinsdeckung:** EBIT/Zins 2016–2022 negativ (operative Verluste, Zinsaufwand überwiegend nicht zahlungswirksam), 2023 14,2, 2024 82, 2025 414, 2026 nicht berechenbar (Zinsaufwand 0). **(OCF + gezahlte Zinsen)/gezahlte Zinsen** Tiefstwert **76** (2021) → **sehr gut** (≥ 8). Laut Vorgabe zählt der Tiefstwert; der negative EBIT-Wert der Verlustjahre ist hier kein Schuldenrisiko, sondern Ausdruck der GAAP-Verluste bei sehr hohem OCF.
- **Nettofinanzschulden/EBITDA:** Nettocash in 9 von 10 Jahren mit Daten; 2021 Nettoschulden 325 bei negativem EBITDA (n. a.), 2022 42 / 94 = 0,45 → **sehr stark**. 2026: Nettocash 1.297 ohne bzw. rund 6.132 inkl. langfristiger Anlagen (laut `_verschuldung.json` 5.339 inkl. Leasing 793).
- **Debt to Equity:** 2016–2023 zwischen 0,56 und 17,5 (Spitze 2022 wegen nur 210 Eigenkapital), seit 2024 0,00–0,19 → heute **konservativ** (0,06). Die hohen historischen Werte zeigen kein Kreditrisiko, sondern ein durch Verluste und Rückkäufe geschrumpftes Eigenkapital.
- **Fälligkeiten:** 2027–2029 nichts, 2030 1.097. **Aber:** Die 2030-Notes sind bei Kurs ≥ 280,75 USD vorzeitig wandelbar; der Nennwert ist dann in bar fällig (Mehrwert nach Wahl in Aktien, Capped Calls mit Cap 287–291 USD dämpfen). Beim aktuellen Kurs von 323,93 USD ist ein vorzeitiger Barabfluss von rund 1,1 Mrd. möglich – bei 7,9 Mrd. Cash und Anlagen unkritisch.
- **Zinsstruktur:** 100 % fix (0,0 %), keine Swaps; Zinsrisiko liegt auf der Aktivseite (+100 Bp → −128 Portfoliowert). Refinanzierungsproxy 5,4 % (inkrementeller Leasingzins, Einschätzung). Kreditlinie 400 bis April 2028 ungenutzt; Covenants der Linie nicht beziffert, die 2030-Notes haben keine Financial Covenants. **Kein Rating** im Bericht.
- **Schuldenähnliche Klumpen:** Abnahmeverpflichtungen 8.242 (v. a. Cloud-Hosting 7.686) bis nach 2031 – ein Vielfaches der Finanzschulden. Bedingte Kaufpreisschuld IBM QRadar 206. Leasing 793. Vertriebskonzentration: zwei Distributoren je 15 % des Umsatzes.
- Hoher ROE bei schwacher Zinsdeckung liegt nicht vor; Hebel spielt bei PANW keine Rolle.

### 11. Liquidität
- **Cash Ratio** (Cash + kurzfristige Anlagen / kurzfristige Verbindlichkeiten): 1,14–1,59 (2017–2020) → 0,31–0,36 (2023–2026) → **normal**. Langfristige Anlagen (4.835) sind dabei nicht enthalten; mit ihnen läge die Quote 2026 bei rund 0,80.
- **Cash/kurzfristige Finanzschulden:** 2018 6,2, 2021 1,9, 2022 0,99 (3.677 Notes komplett kurzfristig, plus 1.052 langfristige Anlagen → gedeckt), 2023 1,2, 2024 2,7; seit 2025 keine kurzfristigen Finanzschulden.
- **Current Ratio** 0,87 und **Quick Ratio** 0,68 (2026), seit 2021 unter 1. Grund ist die kurzfristige Deferred Revenue (7.747) – eine Leistungs-, keine Zahlungsverpflichtung. Bei OCF von 4.553 ist das ein Zeichen von **Marktmacht gegenüber Kunden** (Vorauszahlung), kein Liquiditätsproblem.
- **Cash/Umsatz** 26,8 %, **Cash/OCF** 0,67 (2026; mit allen Anlagen 69 % bzw. 1,74).
- **Liquiditätsreserve 31.07.2026:** 7.906 Cash und Anlagen + 400 ungenutzte Linie = 8.306 gegenüber 1.097 Nennwert Wandelanleihe und 642 Abnahmeverpflichtungen im GJ 2027. Die Akquisitionen 2026 (Barteil 4.663) wurden aus Cash/Anlagen bezahlt (Repatriierung 3,5 Mrd.); Cash + Anlagen sanken nur von 8.459 auf 7.906.
- **OCF/Nettogewinn:** 2023–2026 1,26–14,83 → formal **sehr gut**; inhaltlich getrieben von SBC und Deferred Revenue (Punkt 3).
- **FCF − Dividenden − Rückkäufe:** in 10 von 11 Jahren positiv (Ausnahme 2020: −377), Summe +14.348. Nach Barzukäufen (9.169) bleiben rund +5.180. **Kein ständiger Fremdfinanzierungsbedarf**; Wandelanleihen dienten eher der günstigen Finanzierung von Rückkäufen.
- **Stresstest Zinsdeckung:** Aktuell kein Zinsaufwand; Zinsertrag 374 übersteigt jede denkbare Zinslast. Hypothetisch (eigene Annahme): Refinanzierung der 1.097 zum Proxy-Satz 5,4 % = 59 Zinsen p. a. → EBIT 2026 (695): 11,7×; −30 %: 8,2×; −50 %: 5,9×. Mit EBIT 2025 (1.243): 21,0× / 14,7× / 10,5×. Kein Liquiditätsrisiko erkennbar.

### 12. Buchwert je Aktie
- BVPS 1,65 USD (2016) → 11,71 USD (2025) → 33,73 USD (2026): **CAGR 35,2 %** (2016–2025: 24,3 %), keine Dividenden. Formal „stark“ (≥ 10 %), **wirtschaftlich aber nicht aussagekräftig**: Das Eigenkapital wuchs nicht aus einbehaltenen Gewinnen (Σ Nettogewinn 2016–2026 nur 2.826), sondern aus SBC-Gutschriften (Σ 9.715), der Aktivierung latenter Steuern 2024 (Steuerertrag rund 1,7 Mrd.) und 18,5 Mrd. CyberArk-Aktien. Zwischen 2016 und 2022 fiel der BVPS sogar von 1,65 auf 0,35 USD (Verluste + Rückkäufe).
- **Materieller Buchwert** (ohne Goodwill und immaterielle Werte): 2025 +2.494 (3,73 USD je Aktie), 2026 **−1.535 (−1,88 USD je Aktie)**. Der Buchwert besteht heute zu 106 % aus Goodwill und immateriellen Werten (29.027 von 27.492).
- Für PANW ist der Buchwert kein sinnvoller Wertmaßstab; aussagekräftiger sind FCF und Owner Earnings je Aktie.

### 13. Geschäftsmodell (`PANW_geschaeftsmodell.json`)
- **Modell:** Cybersicherheits-Plattform (Firewalls als Gerät/Software/Cloud, SASE, Security Operations Cortex, Cloud-Sicherheit, seit 2026 Identität/Idira und Observability). 80,1 % Abos und Support mit 1–5 Jahren Laufzeit, RPO 21,2 Mrd. (davon 9,3 Mrd. in 12 Monaten). Kunden: Unternehmen, Service Provider, Behörden; USA 62 %; Vertrieb über Händler (zwei Distributoren 30 %).
- **Moat laut Datei: „schmal“, Tendenz zu breiter, falls die Plattform-Bindung aufgeht** (Einschätzung des Agenten). Quellen: Wechselkosten stark; Skaleneffekte, Technologie/Patente, Datennetzwerk-Effekt und Marke je mittel. Zyklik „teilweise“ (Hardware), Branche „normal“.
- **Abgleich mit den Zahlen:**
  - *Passt:* Das negative Invested Capital (Kunden finanzieren das Geschäft vor), die stabile Bruttomarge von rund 70–74 %, die FCF-Marge von 36–39 % und das lückenlose Umsatzwachstum stützen starke Wechselkosten.
  - *Spannung 1:* Ein ROIC-Beleg im klassischen Sinn fehlt. Vor den Zukäufen war er mangels positiven Kapitals nicht messbar, nach den Zukäufen liegt er bei 4,6 %. Der Moat zeigt sich im operativen Geschäft, nicht in der Rendite auf das (vor allem zugekaufte) Kapital.
  - *Spannung 2:* Die Bruttomarge zeigt über zehn Jahre keinen Aufwärtstrend und fiel bei Kostenschüben (2022, 2026). Belegte Preissetzungsmacht fehlt (Punkt 8) – das spricht eher für „schmal“ als für „breit“.
  - *Spannung 3:* Ein Unternehmen mit echtem Burggraben müsste den Aktionären nach Abzug der SBC wachsende Gewinne je Aktie liefern. Bei PANW wuchs der FCF je Aktie um 17 % p. a., GAAP-EPS aber kaum, und die Aktienzahl stieg jährlich. Der Moat kommt den Mitarbeitern (SBC) mindestens so stark zugute wie den Aktionären.
  - *Spannung 4:* Die Datei stuft PANW als „normal“ (nicht zyklisch) ein; die EBIT-Marge schwankte aber um 24,9 Pp. (−11,4 % bis +13,5 %). Das ist kein Konjunkturzyklus, sondern der Übergang von Verlust- zu Gewinnphase – die Dashboard-Prüfung wertet es trotzdem als „nicht stabil“.
- **Risiken laut Datei:** hoch – Technologie (KI-Umbrüche, eigene Schwachstellen), Substitution (Hyperscaler, KI-Anbieter, Cloud ersetzt Hardware), Wettbewerb („intensely competitive“); mittel – Regulierung/Export, Großzukäufe/Integration, Distributoren- und Fertigungskonzentration.

### 14. Innerer Wert (`PANW_bewertung.json`, Rechenlogik `scripts/dashboard.py`)
- **Ausgangsgröße:** Owner Earnings normalisiert über **5 Jahre** (GJ 2022–2026: 925 / 1.610 / 2.132 / 2.803 / 2.947), Mittel 2.083 = **2,55 USD je Aktie** (818 Mio. Aktien). Die Datei wählt das bewusst unter dem letzten Jahr (3,60 USD), weil gut die Hälfte der Owner Earnings aus ΔNWC stammt und bei sinkendem Wachstum schrumpft. Gegenläufig: Die 818 Mio. Aktien enthalten CyberArk schon voll, die Owner Earnings noch kaum. **SBC ist in der Basis bereits abgezogen**; die Verwässerung (rund 2–3 Pp. p. a.) ist in den Je-Aktie-Wachstumsraten g1 berücksichtigt.
- **Szenarien (10 Jahre Phase 1, dann ewiges Wachstum; Einschätzungen des Bewertungs-Agenten):** pessimistisch g1 2,0 % / g2 1,0 % (Moat bricht teilweise weg, Hyperscaler, organisch nur mittleres einstelliges Wachstum, ΔNWC schrumpft, Zukäufe rentieren unter Treasury). **Basis g1 8,0 % / g2 2,0 %** (Unternehmen 10–11 % p. a., abflachend, minus 2–3 Pp. Verwässerung). Optimistisch g1 12,0 % / g2 2,5 % (NGS-ARR-Ziel 20 Mrd. bis 2030, Idira ganzjährig, Normalisierung der Zukaufsmargen).
- **Ergebnisse je Aktie (Dashboard-Formel, Kurs 323,93 USD):**

| Abzinsung | Pessimistisch | Basis | Optimistisch | Anteil Endwert (Basis) |
|---|---|---|---|---|
| 4,98 % US-Treasury 10 J. (10.11.2026, Dashboard-Hauptsatz) | 70,27 | 145,63 | 238,08 | 79 % |
| 8 % Mindestrendite | 39,60 | 68,77 | 99,56 | 63 % |
| 9 % Mindestrendite | 34,56 | 58,06 | 82,35 | 58 % |
| 10 % Mindestrendite | 30,64 | 50,09 | 69,84 | 54 % |

- **Dashboard-Urteil beim Hauptsatz 4,98 %:** Basiswert 145,63 USD; der Kurs liegt **122 % über** dem Basiswert und auch 36 % über dem optimistischen Wert (238). Bei 9 % Mindestrendite liegt der Basiswert bei 58,06 USD (Kurs = 5,6-faches).
- **Bewertbarkeit (Dashboard-Prüfung):** Owner Earnings 11 von 11 Jahren positiv (✓); Umsatz/Marge stabil ✗ (EBIT-Margenspanne 24,9 Pp. > 8, siehe Spannung 4 oben); Moat schmal (½); Branche „normal“ (✓); 79 % des Basiswerts nach Jahr 10 (✗, > 75 %) → Score 0,5 = **„MIT VORSICHT BEWERTBAR“**.
- **Reverse DCF (Basis-g2 2 %, 10 Jahre, Basis 2,55 USD):** Der Kurs setzt ein Owner-Earnings-Wachstum **je Aktie** voraus von **17,7 % p. a.** (4,98 %), **28,6 %** (8 %), **31,5 %** (9 %), **34,1 %** (10 %). Mit dem letzten Jahr als Basis (3,60 USD): 13,4 % / 23,9 % / 26,6 % / 29,1 %. Zum Vergleich: Owner Earnings 2024–2026 +17,6 % p. a. (Unternehmen, nicht je Aktie), organischer Umsatz 2026 +14,4 %, FCF je Aktie 2016–2026 +17,0 % p. a., Basisannahme 8 %. Beim Treasury-Satz preist der Markt also in etwa die **Fortsetzung des bisherigen Wachstums je Aktie über zehn Jahre** ein; bei 8–10 % Mindestrendite deutlich mehr, als PANW je Aktie bisher geschafft hat.
- **Empfindlichkeit der Ausgangsgröße (Basis-Szenario 8 % / 2 %):** Owner Earnings 2026 (3,60 USD) → 206,00 USD (4,98 %) / 82,13 USD (9 %); 3-Jahres-Mittel (3,21 USD) → 183,65 / 73,22; Owner Earnings 2026 ohne ΔNWC (1,75 USD) → 99,89 / 39,83; zur Information „OE − SBC“ (1,43 USD, doppelter Abzug, nicht als Basis gemeint) → 81,99 / 32,69.
- **Gegenproben:** Owner-Earnings-Rendite 1,11 % (2026) bzw. 0,79 % (normalisiert) vs. 4,98 % Treasury. FCF-Rendite 1,55 %, nach SBC 0,88 %. Die Gegenprobe BVPS × ROE / Zins ist wegen des verzerrten Buchwerts (Punkt 12) nicht sinnvoll.
- **Einordnung:** Bandbreite statt Einzelwert: rund **31–238 USD je Aktie** je nach Szenario und Satz zwischen 4,98 % und 10 %; selbst mit der höchsten Basis (Owner Earnings 2026) und dem Treasury-Satz rund 206 USD im Basis-Szenario. Die größten Hebel sind (a) wie lange das Wachstum über 15 % bleibt und die Vorauszahlungen mitwachsen, (b) die Verwässerung je Aktie und (c) ob CyberArk/Chronosphere ihre Kapitalkosten verdienen. Keine Kaufempfehlung.

---

## Stärken
- **Lückenloses, hohes Umsatzwachstum:** +23,6 % p. a. 2016–2026, kein Rückgangsjahr, organisch noch +14,4 % (2026); RPO 21,2 Mrd. (+34 %), NGS ARR 9,10 Mrd.
- **Kundenfinanziertes Geschäftsmodell:** Deferred Revenue 14,8 Mrd.; Invested Capital 2017–2025 negativ (2025: −2.632); organisches Wachstum setzt Kapital frei (ΔIC/ΔUmsatz 2017–2025 −0,23).
- **Sehr hohe, stabile Cash-Margen:** FCF-Marge 36–39 % (2023–2026), FCF 4.113 (2026), FCF − SBC 2.339; Capex nur 2–4 % vom Umsatz, Sachanlagen 4,6 % vom Umsatz.
- **Hohe wiederkehrende Umsätze und Wechselkosten:** 80 % Abos und Support, Bruttomarge 69–74 %, Plattformstrategie mit Mehrmodulkunden.
- **Festungsbilanz:** Nettoliquidität rund 6,1 Mrd. inkl. langfristiger Anlagen, einzige Finanzschuld 1,1 Mrd. Nennwert zu 0 % Kupon fällig 2030, (OCF + Zinsen)/Zinsen im Tief 76, Zinsertrag 374 p. a., keine Financial Covenants auf der Anleihe.
- **Verlässliche Prognosen:** 89 % der Jahresausblicke 2023–2026 erreicht, EPS/FCF meist konservativ; Adjusted FCF-Marge vier Jahre in Folge ≥ 38 %.
- **Günstige Rückkaufzeitpunkte** (Ø 69–148 USD vs. 324 USD heute); CEO-Kauf über 10 Mio. USD im März 2026.

## Risiken
- **Verwässerung und SBC:** SBC 1.774 (15,5 % vom Umsatz), in jedem Jahr außer 2024 größer als der Nettogewinn; Aktien +3,4 % p. a. (2016–2025) trotz 6,1 Mrd. Rückkäufen, +112 Mio. Aktien für CyberArk, Prognose GJ 2027 844–847 Mio. Das Wachstum je Aktie liegt dauerhaft unter dem Unternehmenswachstum.
- **Wachstumsabhängige Owner Earnings:** 52–65 % der Owner Earnings 2023–2026 aus ΔNWC (Deferred Revenue). Flacht das Billings-Wachstum ab (wie 2024: 23,1 % → 11,0 %), sinken die Owner Earnings überproportional (ohne ΔNWC 2026 nur 1.429).
- **Kapitalrendite der Großzukäufe:** CyberArk (21,1 Mrd., Goodwill 14,8 Mrd.) und Chronosphere (3,0 Mrd.) → Goodwill 22,0 Mrd., ROIC 4,6 %, ROIIC 2023–2026 0,5 %, Zukäufe 2026 mit −797 operativem Ergebnis. Materieller Buchwert negativ (−1.535). Wertminderungsrisiko; weitere Zukäufe (Koi, Portkey, Embrace, Console) laufen.
- **Schwache GAAP-Ertragskraft:** EBIT-Marge 2026 nur 6,1 %, EPS 0,40 USD; GAAP-Gewinne erst seit 2023, 2024 von Steuerertrag dominiert.
- **Bewertung:** KGV 863, FCF-Rendite 1,55 %, Kurs 122 % über dem Basiswert beim Treasury-Satz und über allen Szenarien; eingepreist rund 18 % Wachstum je Aktie p. a. für zehn Jahre (bei 4,98 %), 79 % des Basiswerts nach Jahr 10.
- **Wettbewerb und Substitution:** Hyperscaler und KI-Anbieter bündeln Sicherheit günstig; keine belegte Preissetzungsmacht, Bruttomarge ohne Aufwärtstrend; einziger berichteter Preiseffekt negativ (2020). Ein eigener Sicherheitsvorfall träfe die Marke direkt.
- **Anreize und Governance:** PSUs auf ARR und Non-GAAP-EPS ohne SBC, kein ROIC/FCF je Aktie; zweimalige Regeländerung zugunsten des Managements; Say-on-Pay 38 % / 46 %; CEO = Chair, klassifizierter Board, Verpfändungen erlaubt; Insider-Verkäufe 2,16 Mrd. vs. 1 Kauf über 10 Mio.
- **Konzentration und Verpflichtungen:** zwei Distributoren 30 % des Umsatzes, ein Fertigungspartner; Cloud-Hosting-Abnahmeverpflichtungen 7,7 Mrd.; Israel-Exposure über CyberArk.
- **Datenqualität:** kein 10-K GJ 2025; 10-K 2024 nur Seitenbilder; GJ 2016 nach ASC 605; keine Preis/Menge-Zerlegung, kein Segment-EBIT; Maintenance-Capex und Steuersatz der Bereinigungen geschätzt; D&A ab 2026 stark durch Akquisitions-Amortisation geprägt; NGS-ARR-Definition 2026 erweitert.

## Offene Fragen für die nächste Recherche
1. **CyberArk-Rendite:** Umsatz und operatives Ergebnis von Idira im ersten vollen Jahr (GJ 2027), Synergieziele, Integrationskosten (Stellenabbau 60 Mio.). Welchen ROIC erwartet das Management auf 24 Mrd. Kaufpreis? Wertminderungstest des Goodwills 22,0 Mrd.
2. **Organisches Wachstum:** Organischer Anteil am NGS-ARR-Ziel 20 Mrd. (2030), organische RPO und Billings (seit 2025 nicht mehr berichtet) – wächst die Deferred Revenue organisch weiter mit 10–15 %?
3. **10-K GJ 2025 beschaffen** (`berichte/PANW_AR_2025.pdf`): Originalzahlen statt Vergleichsspalten, kurzfristige Leasingverbindlichkeit, gezahlte Zinsen, Steuereffekt One Big Beautiful Bill Act.
4. **Q1 GJ 2027** (Aug.–Okt. 2026, Veröffentlichung Ende Nov. 2026): erster Quartalsvergleich mit vollem CyberArk-Beitrag; Fair-Value-Effekt der 2030-Notes beim aktuellen Kurs; wurde die Wandlungsbedingung (≥ 280,75 USD) im Quartal bis 30.09.2026 erfüllt, und wie viel wurde gewandelt (bar/Aktien)?
5. **SBC und Rückkäufe:** Neue Rückkaufermächtigung nach dem 31.12.2026? Ziel für die SBC-Quote bzw. Netto-Verwässerung? Aufteilung der SBC nach Ebenen.
6. **D&A-Aufteilung** (Sachanlagen-Abschreibung vs. Amortisation erworbener Immaterieller) für alle Jahre, um Capex/D&A und Maintenance-Capex sauberer zu schätzen.
7. **Preissetzungsmacht:** Hinweise auf Preiserhöhungen, Rabatte oder kostenlose Laufzeiten bei der Platformization; Net Revenue Retention bzw. Churn (nicht berichtet).
8. **Vergütung/Governance:** Ergebnis Say-on-Pay Dez. 2026; Entstaffelung des Boards; Aufnahme von ROIC oder FCF je Aktie in die PSUs?
9. **Directors' Dealings** gegen Original-Form-4 bei der SEC prüfen; Verkäufe ohne Preis, Schenkungen und Steuereinbehalte ergänzen.
10. **Kapitalkosten:** Nennt PANW einen WACC oder eine Hurdle Rate für Akquisitionen (Maßstab für ROIC 4,6 %)?

---

_Hinweis: Diese Auswertung ist eine Analysehilfe und keine Anlageberatung. Die Spannweiten des inneren Werts in Punkt 14 sind modellabhängige Rechenergebnisse aus den Annahmen in `daten/PANW_bewertung.json`, kein Kursziel und keine Kauf- oder Verkaufsempfehlung. Eine abschließende Bewertung (Preis vs. innerer Wert, Sicherheitsmarge, eigene Wahl des Diskontsatzes) muss separat erfolgen._
