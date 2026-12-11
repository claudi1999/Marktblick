# FTNT – Fortinet, Inc.: Value-Analyse (Stand 2026-12-10)

Waehrung USD, Betraege in Mio. USD, sofern nicht anders angegeben. Grundlage: `daten/FTNT.csv` (SEC 10-K, XBRL, 2015–2025),
`charts/FTNT_wachstum.csv`, `charts/FTNT_roic.csv`, `charts/FTNT_owner_earnings.csv` und alle `daten/FTNT_*`-Dateien.
EPS und Aktienzahlen 2015–2019 sind um den 5:1-Split von 2022 bereinigt. Alle Kennzahlen wurden mit pandas berechnet.

## Kurzfazit

Fortinet ist ein sehr kapitalarmes Geschaeft mit hohen Margen. Der Umsatz wuchs zehn Jahre ohne ein einziges Minusjahr um 21 % p. a.,
die operative Marge stieg von 1,5 % auf 30,7 %, und das Wachstum wird von den Kunden vorfinanziert: Die Vorauszahlungen (Deferred Revenue
7.115,8 Mio.) machen das Invested Capital in allen Jahren negativ. Die Schwachstellen liegen woanders: Ein Teil des Cashflows entsteht nur, solange die Billings wachsen.
Die aktienbasierte Verguetung (279,5 Mio. 2025) wird in keiner Kennzahl des Managements abgezogen. Das Produktgeschaeft (Hardware) ist zyklisch und hat wenig Preissetzungsmacht.
Ausserdem haengen die Mittelfristziele des Managements bisher oft hinter den Ankuendigungen zurueck. Beim Kurs von 184,56 USD (08.12.2026) ist ein Wachstum der Owner Earnings von rund 12 % p. a. eingepreist, selbst wenn man nur mit der Treasury-Rendite von 4,92 % abzinst.
Bei hoeheren Mindestrenditen sind es 22–28 % p. a.

## Kennzahlen

### Wachstum (CAGR)

| Kennzahl | 2015–2025 | 2018–2025 | 2020–2025 | Jahre mit Rueckgang (2016–2025) |
|---|---|---|---|---|
| Umsatz | 21,0 % | 20,9 % | 21,3 % | 0 |
| Bruttogewinn | 22,4 % | 22,1 % | 22,0 % | 0 |
| Operatives Ergebnis (EBIT) | 63,9 % | 36,6 % | 31,4 % | 0 |
| Nettogewinn | 72,4 % | 27,7 % | 30,6 % | 2 (2017 -2,5 %, 2019 -1,0 %) |
| Free Cashflow | 24,7 % | 21,0 % | 18,4 % | 0 |
| EPS verwaessert | 73,1 % | 30,1 % | 33,1 % | 1 (2019 -1,0 %; 2017 ±0) |
| FCF je Aktie (verwaessert) | 26,5 % | – | 20,6 % | – |
| Verwaesserte Aktien | -1,40 % p. a. | – | -1,82 % p. a. | – |

Die Basis 2015 (Nettogewinn 8,0 Mio., EPS 0,01 USD) ist so klein, dass die 10-Jahres-CAGR fuer Gewinn und EPS nichts aussagen. Aussagekraeftig sind 2018–2025 und 2020–2025.
Das EPS waechst schneller als der Nettogewinn (2020–2025: 33,1 % gegenueber 30,6 %). Die Rueckkaeufe senken die Aktienzahl also netto um rund 1,8 % p. a. und gleichen die Verwaesserung durch die aktienbasierte Verguetung mehr als aus.

### Margen und Gewinnqualitaet

| Jahr | Bruttomarge | Op. Marge | Nettomarge | FCF-Marge | FCF/Nettogewinn | OCF/Nettogewinn |
|---|---|---|---|---|---|---|
| 2015 | 71,6 % | 1,5 % | 0,8 % | 24,3 % | 30,7 | 35,4 |
| 2018 | 75,0 % | 13,0 % | 18,6 % | 32,5 % | 1,75 | 1,91 |
| 2020 | 78,0 % | 20,5 % | 18,8 % | 36,9 % | 1,96 | 2,22 |
| 2021 | 76,6 % | 19,5 % | 18,2 % | 36,0 % | 1,98 | 2,47 |
| 2022 | 75,4 % | 21,9 % | 19,4 % | 32,8 % | 1,69 | 2,02 |
| 2023 | 76,7 % | 23,4 % | 21,6 % | 32,6 % | 1,51 | 1,69 |
| 2024 | 80,6 % | 30,3 % | 29,3 % | 31,6 % | 1,08 | 1,29 |
| 2025 | 80,5 % | 30,7 % | 27,3 % | 32,7 % | 1,20 | 1,40 |

### Owner Earnings (charts/FTNT_owner_earnings.csv)

| Jahr | Nettogewinn | bereinigt | Delta NWC (Zufluss) | Owner Earnings | OE/Nettogewinn | SBC (nicht abgezogen) | OE ohne NWC-Zufluss, nach SBC |
|---|---|---|---|---|---|---|---|
| 2020 | 488,5 | 491,1 | 332,8 | 785,1 | 1,6 | 191,7 | 260,6 |
| 2021 | 606,8 | 617,2 | 692,0 | 1.285,9 | 2,1 | 207,9 | 386,0 |
| 2022 | 857,3 | 918,7 | 730,4 | 1.645,8 | 1,9 | 217,3 | 698,1 |
| 2023 | 1.147,8 | 1.156,0 | 760,0 | 1.921,8 | 1,7 | 249,0 | 912,8 |
| 2024 | 1.745,2 | 1.634,8 | 605,7 | 2.255,7 | 1,3 | 257,9 | 1.392,1 |
| 2025 | 1.853,4 | 1.828,0 | 343,4 | 2.215,7 | 1,2 | 279,5 | 1.592,8 |

Die letzte Spalte ist eigene Rechnung: Owner Earnings minus Delta-NWC-Zufluss minus SBC.

### Kapitalrendite

| Jahr | ROE (Ø EK) | ROE bereinigt (Ø EK) | EK-Quote | NOPAT | Invested Capital | Delta IC | dIC/dUmsatz | NOPAT-Wachstum |
|---|---|---|---|---|---|---|---|---|
| 2021 | 74,1 % | 75,4 % | 13,2 % | 635,8 | -1.555,1 | – | – | – |
| 2022 | n. a. (EK negativ) | n. a. | -4,5 % | 938,3 | -2.038,9 | -483,8 | -0,45 | +47,6 % |
| 2023 | n. a. (EK negativ) | n. a. | -6,4 % | 1.107,3 | -2.672,9 | -634,0 | -0,71 | +18,0 % |
| 2024 | n. a. (Ø EK durch Vorjahr verzerrt) | n. a. | 15,3 % | 1.554,7 | -2.764,9 | -92,0 | -0,14 | +40,4 % |
| 2025 | 135,7 % | 133,9 % | 11,9 % | 1.683,6 | -2.825,9 | -61,0 | -0,07 | +8,3 % |

Rendite auf einbehaltene Gewinne (EPS-Zuwachs / Summe EPS, keine Dividenden): 2015–2025 25,8 %, 2018–2025 22,9 %, 2020–2025 23,2 %.

### Kapitalintensitaet

| Jahr | Capex/Umsatz | Sachanlagen/Umsatz | Capex/D&A |
|---|---|---|---|
| 2015 | 3,7 % | 9,0 % | 1,18 |
| 2020 | 4,9 % | 17,3 % | 1,83 |
| 2021 | 8,9 % | 20,6 % | 3,51 |
| 2022 | 6,4 % | 20,3 % | 2,70 |
| 2023 | 3,8 % | 19,7 % | 1,80 |
| 2024 | 6,4 % (ohne Immobilien 1,4 %) | 22,7 % | 3,09 |
| 2025 | 5,4 % (ohne Immobilien 1,6 %) | 23,8 % | 2,40 (ohne Immobilien 0,72) |

### Bilanz, Verschuldung, Liquiditaet

| Jahr | EBIT/Zinsaufwand | (OCF+gez. Zinsen)/gez. Zinsen | Nettoschulden* | Nettoschulden/EBITDA | D/E (inkl. Leasing) | Finanzschulden/FCF | Cash Ratio** | Current Ratio | Quick Ratio |
|---|---|---|---|---|---|---|---|---|---|
| 2021 | 43,7 | 179,5 | -263,9 | -0,36 | 1,35 | 0,82 J. | 1,08 | 1,55 | 1,48 |
| 2022 | 53,9 | 109,2 | -596,8 | -0,56 | EK negativ | 0,68 J. | 0,71 | 1,24 | 1,15 |
| 2023 | 59,1 | 122,0 | -326,5 | -0,24 | EK negativ | 0,57 J. | 0,65 | 1,19 | 1,06 |
| 2024 | 90,2 | 142,1 | -1.802,5 | -0,94 | 0,72 | 0,53 J. | 0,99 | 1,47 | 1,39 |
| 2025 | 103,7 | 162,9 | -1.433,5 | -0,64 | 0,86 | 0,45 J. | 0,69 | 1,17 | 1,09 |

\* Finanzschulden + Leasing - fluessige Mittel (ohne Anlagen); mit kurzfristigen Anlagen 2025 -2.422,5 Mio., mit allen Anlagen laut `_verschuldung.json` rund -2.860 Mio.
\*\* (fluessige Mittel + kurzfristige Anlagen) / kurzfristige Verbindlichkeiten; nur Cash 2025: 0,50. Ohne den kurzfristigen Deferred Revenue (3.636,0) betraegt die Cash Ratio 2025 2,49.

Weitere Werte fuer 2025: Cash und kurzfristige Anlagen / kurzfristige Finanzschulden 6,97 (nur Cash 4,99). Cash/Umsatz 51,2 %, Cash/OCF 1,34. Die Liquiditaetsreserve betraegt 3.922,2 Mio. inkl. langfristiger Anlagen. Es gibt keine Kreditlinie.

### Buchwert je Aktie

| | 2015 | 2019 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|
| BVPS (USD) | 0,88 | 1,56 | 0,97 | -0,36 | -0,61 | 1,95 | 1,67 |

BVPS-CAGR 2015–2025: 6,6 %. Mit Dividenden ist der Wert gleich, weil Fortinet keine zahlt. 2019–2025 lag die CAGR nur bei 1,1 %.

## Beurteilung nach Pruefpunkten

**1. Wachstum.** Der Umsatz waechst seit zehn Jahren konstant um rund 21 % p. a. (2015–2025 21,0 %, 2020–2025 21,3 %). Zuletzt hat sich das Tempo abgeschwaecht: 2024 +12,3 %, 2025 +14,2 %.
Gewinn und EPS wuchsen viel staerker als der Umsatz (EBIT 2018–2025 36,6 % p. a.), weil die operative Marge von 13,0 % auf 30,7 % stieg.
Der FCF waechst etwa im Gleichschritt mit dem Umsatz (2020–2025 18,4 % p. a.) und damit langsamer als der Gewinn. Der Grund: Der Gewinn holt den bisher hoeheren FCF ein, weil der Zufluss aus Vorauszahlungen relativ kleiner wird.
Das EPS waechst schneller als der Nettogewinn. Die Rueckkaeufe von 7.604 Mio. (2020–2025) haben die Aktienzahl netto um 1,8 % p. a. gesenkt, obwohl jaehrlich SBC von 192–280 Mio. hinzukam.

**2. Bestaendigkeit.** Beim Umsatz, beim EBIT und beim FCF gab es 2015–2025 kein einziges Rueckgangsjahr. Beim Nettogewinn waren es zwei kleine Rueckgaenge (2017 -2,5 %, 2019 -1,0 %), beide steuerbedingt bei steigendem EBIT.
Die Krisen trafen Fortinet kaum. 2020 (Covid) wuchs der Umsatz um +19,9 %, und auch im Nachfrageeinbruch 2023 lag er noch bei +20,1 %. Der Einbruch zeigte sich aber im Produktgeschaeft: 2023 +8,2 % nach +41,9 %, 2024 -1,0 %.
Bei den Billings fiel er noch deutlicher aus: Das Management musste die Billings-Prognose 2023 zweimal senken, 2024 wuchsen sie nur um +2 %.

**3. Gewinnqualitaet.** FCF/Nettogewinn liegt seit 2018 immer ueber 1 (2025: 1,20) und OCF/Nettogewinn bei 1,29–2,47. Formal ist das sehr gut, aber zwei Dinge muss man dabei beachten:
(a) Ein grosser Teil des Mehr-Cashflows sind Vorauszahlungen der Kunden (Delta NWC 333–760 Mio. p. a.). Diesen Zufluss gibt es nur, solange die Billings wachsen, und er schrumpft bereits (2025: 343 Mio. nach 606 bzw. 760 Mio.).
(b) Die SBC (2025 279,5 Mio. = 4,1 % vom Umsatz, 15 % des Nettogewinns) ist im OCF als nicht zahlungswirksam addiert. Der echte Gegenwert fliesst ueber Rueckkaeufe und SBC-Steuern ab (2020–2025 zusammen 776 Mio. SBC-Steuern laut `_kapitalallokation.csv`).
Die Owner Earnings lagen 2025 bei 2.215,7 Mio. (1,2-mal Nettogewinn). Ohne den NWC-Zufluss und nach SBC-Abzug bleiben 1.592,8 Mio., also 0,86-mal der Nettogewinn. Das ist die vorsichtige "Steady-State"-Sicht.
Die groessten Sondereinfluesse waren: 2024 der Badwill Lacework (+106,3) und unrealisierte Wertpapiergewinne (+26,4). 2022 die Linksys-Abschreibung (-22,2) und die Foreign-Tax-Credit-Regeln (-27,5).
2023 kamen Steuereffekte dazu, die sich fast aufheben (+67,7 / +20,8 / -92,8). 2025 waren es der Badwill Linksys (+39,9), die Neubewertung (+10,8) und eine latente Steuer (-30,6).
Die Linksys-Verluste (2021–2024 zusammen 116,6 Mio.) wurden zu Recht nicht bereinigt.

**4. Margen.** Die Bruttomarge stieg von 71,6 % (2015) auf 80,5 % (2025), die operative Marge von 1,5 % auf 30,7 % und die FCF-Marge von 24 % auf 31–37 %. Alle drei steigen also.
Der Margensprung 2024 (Brutto +3,9 Pp., operativ +6,9 Pp.) kam laut `_preis_notizen.md` vom Mix hin zu Service sowie von geringeren Lagerabwertungen und Frachtkosten, nicht von hoeheren Preisen.
2025 war die Marge stabil. Laut 10-K (Feb. 2026, AR_2026 S. 62) sollte die operative Marge 2026 sinken. Die non-GAAP-Margenprognose 2026 wurde inzwischen aber dreimal angehoben (Q3-Release: 36,5–37,5 % nach 33–36 % im Februar), die Aussage aus dem 10-K ist also ueberholt.
Die GAAP-Ist-Zahl fuer 2026 liegt noch nicht vor.

**5. Kapitalrendite.**
- *ROIC:* Das Invested Capital ist in allen Jahren 2021–2025 negativ (2025: -2.825,9 Mio.). Ein ROIC in Prozent ist daher nicht berechenbar. Das ist eine Staerke: Fortinet betreibt sein operatives Geschaeft netto mit dem Geld der Kunden (Deferred Revenue 7.115,8 Mio.).
  Der NOPAT stieg trotzdem von 635,8 auf 1.683,6 Mio. (27,6 % p. a.). Das deutet auf einen Burggraben in Form von vorausbezahlten Mehrjahresvertraegen und Wechselkosten hin. Die Steuerquote stieg dabei von 2,2 % auf 19,2 %, das NOPAT-Wachstum ist also nach Steuern gerechnet.
- *Reinvestitionsrate und ROIIC:* Die Reinvestitionsrate ist negativ (-51,6 % 2022 bis -3,6 % 2025), weil das Wachstum Kapital freisetzt statt bindet. "Rate x ROIC" und ROIIC sind daher nicht definiert. Das tatsaechliche NOPAT-Wachstum war hoch, obwohl kein Kapital investiert wurde.
- *Kapitalbedarf fuer Wachstum:* dIC/dUmsatz lag 2022–2025 kumuliert bei -0,37, ist also mehr als "sehr kapitalarm" (< 0,2). Der Trend geht aber gegen null (-0,71 2023, -0,14 2024, -0,07 2025): Der Finanzierungsvorteil aus Vorauszahlungen wird mit langsameren Billings kleiner.
- *ROE:* Das Eigenkapital war 2022/2023 negativ, der ROE ist dort nicht aussagekraeftig. 2025 lag er bei 135,7 % auf das durchschnittliche EK (bereinigt nach Buffett 133,9 %; auf das EK ohne Goodwill 163,3 %).
  Der hohe ROE kommt nicht von Schulden, denn Fortinet hat Nettocash. Er kommt vom geschrumpften Eigenkapital: Rueckkaeufe 2015–2025 von 8.578 Mio. stehen einem kumulierten Nettogewinn von 7.437 Mio. gegenueber. ROE >> ROIC laesst sich hier nicht als Hebel lesen, weil der ROIC nicht definiert ist. Die EK-Quote von 11,9 % (2025) ist bilanzpolitisch gewollt und kein Zeichen von Schwaeche.
- *Rendite auf einbehaltene Gewinne:* 23–26 % (gut, >= 15 %). Aber Fortinet hat netto nichts einbehalten. Rueckkaeufe und SBC-Steuern betrugen 2020–2025 125 % des Nettogewinns.
  Die Formel "ROE x (1 - Ausschuettungsquote)" liefert damit ein moegliches Wachstum von etwa null, waehrend das EPS tatsaechlich um 33 % p. a. wuchs. Das Wachstum wurde von den Kunden vorfinanziert, nicht durch einbehaltene Gewinne.

**6. Segmente.** Fortinet berichtet nur ein Segment und kein Segment-EBIT. Die Umsatzarten zeigen trotzdem ein klares Bild.
- *Security Subscription:* 918,7 auf 2.633,2 Mio. (2020–2025 +23,4 % p. a., 38,7 % vom Umsatz). Das ist der Wachstumstreiber, verlangsamt sich aber (+33 % 2023, +22 % 2024, +14 % 2025).
- *Technical Support:* 759,3 auf 1.948,0 Mio. (+20,7 % p. a.). Service insgesamt (67 % vom Umsatz) erzielt rund 87 % Bruttomarge.
- *Product:* 916,4 auf 2.218,4 Mio. (+19,3 % p. a.), aber stark schwankend (+41,9 % / +8,2 % / -1,0 % / +16,2 %) und mit nur 60–67 % Bruttomarge. Das ist der schwaechste und zyklischste Teil, auch wenn er nicht verlustbringend ist.
- *Klumpenrisiko:* Zwei Distributoren bringen 43 % des Umsatzes (28 % und 15 %), laut `_geschaeftsmodell.json` drei Distributoren zusammen 55 %.

**7. Kapitalintensitaet.** Capex/Umsatz liegt bei 3,7–8,9 %, 2025 bei 5,4 % (formal moderat). Ohne die Immobilienkaeufe (2024 295,8, 2025 255,8 Mio.) sind es nur 1,4–1,6 %, also klar kapitalarm.
Sachanlagen/Umsatz stieg von 9 % auf 23,8 %, ebenfalls vor allem durch eigene Immobilien. Capex/D&A liegt seit 2016 meist ueber 1,2 (2025: 2,40). Das zeigt Expansion (Gebaeude, Rechenzentren), keinen Substanzverzehr.
Ohne Immobilien liegt Capex/D&A 2025 bei 0,72. Das passt zu einem kapitalarmen Modell, weil ein Teil der D&A aus Akquisitionen stammt. Die Rendite der Immobilieninvestitionen ist nicht belegt.

**8. Preissetzungsmacht.** Eine Zerlegung in Preis und Menge gibt es nicht (`_preis_volumen.csv` ist leer, nichts geschaetzt). Qualitativ ergibt sich ein geteiltes Bild:
- *Service:* Hier gibt es Preissetzungsmacht. Die Preismassnahmen von 2022/2023 hoben die Service-Bruttomarge um 0,9 Pp. auf 86,0 %.
- *Hardware:* Hier gibt es kaum Preissetzungsmacht. Die Preiserhoehung von 2022 war reine Kostenweitergabe (Produktmarge +0,1 Pp.). 2023/2024 folgten Listenpreissenkungen. Die Preiserhoehungen von 2025/2026 wegen der Speicherchip-Knappheit haben laut Management einen unsicheren Ausgang.
- *Margen:* Die stabile und steigende Bruttomarge (75–80 %) stuetzt das Bild eines Moats, sie ist aber stark mix-getrieben.

**9. Management.**
- *Prognosen:* Die Jahresprognosen 2022–2025 wurden zu 85 % (17 von 20) erreicht oder uebertroffen. Die Beats betreffen aber vor allem non-GAAP-Marge und EPS, deren Prognosen konservativ gesetzt sind. Bei den Wachstumsgroessen gab es 2023 echte Fehlschlaege: Die Billings lagen 310 Mio. unter der Untergrenze vom Februar.
- *Mittelfristziele:* Die Ziele vom Analyst Day 2022 (10 Mrd. Billings, 8 Mrd. Umsatz bis 2025) wurden klar verfehlt (7,55 bzw. 6,80 Mrd.) und 2024 kommentarlos ersetzt. Das neue Modell (>12 % CAGR, non-GAAP-Marge >30 %) wird bisher uebertroffen.
- *Kapitalallokation:* Insgesamt rational: keine Grossakquisitionen, kein Goodwill-Impairment, guenstige Tuck-ins. Dagegen stehen die Linksys-Fehlinvestition (160 Mio. eingesetzt, rund 138,5 Mio. verloren) und ein fragliches Timing der Rueckkaeufe: 2024 fast keine, 2025 2,29 Mrd. zu rund 79,8 USD.
- *Verguetung:* Der Bonus haengt an Umsatz, Billings und non-GAAP-Ergebnis, also ohne Renditebezug und ohne SBC-Abzug. Positiv sind die PSUs auf relative TSR (seit 2023).
- *Governance:* Die Gruender halten rund 19 %. CEO und Chairman sind in Personalunion, der Bruder sitzt im Board, und es gibt keine Aktienhaltepflicht fuer den Vorstand. Seit 2025 laufen Sammel- und Derivativklagen zu den Refresh-Aussagen.
- *Directors' Dealings:* Die Insider verkaufen ueber 10b5-1-Plaene (Ken Xie rund 3 % seines Bestands in drei Jahren). Michael und Ken Xie verkauften im Klassenzeitraum der Sammelklage zusammen rund 150 Mio. USD. Kaeufe gab es nur in Kleinstbetraegen.

**10. Bilanz und Verschuldung.** Die Bilanz ist sehr stark.
- *Schulden:* Die Finanzschulden betragen nominal 1.000 Mio. in zwei festverzinsten Anleihen (1,0 % faellig 03/2026, 2,2 % faellig 03/2031). Es gibt keine Financial Covenants und keine Kreditlinie.
- *Zinsdeckung:* EBIT/Zins hat einen Tiefstwert von 43,7 (2021) und lag 2025 bei 103,7. (OCF + bezahlte Zinsen)/bezahlte Zinsen hat einen Tiefstwert von 109. Beides ist sehr gut (>= 8).
- *Verschuldungsgrad:* Fortinet hat Nettocash, Nettoschulden/EBITDA ist negativ (sehr stark). Die Finanzschulden waeren in 0,45 Jahren aus dem FCF getilgt (nur langfristige 0,22 Jahre).
  Debt to Equity liegt bei 0,86 (2025), formal "stark gehebelt". Das ist aber ein Artefakt des durch Rueckkaeufe kleinen Eigenkapitals und kein echter Hebel. Der hohe ROE geht hier nicht mit schwacher Zinsdeckung einher.
- *Faelligkeiten:* Den einzigen Faelligkeitsklumpen (500 Mio. im Maerz 2026) decken die liquiden Mittel um ein Vielfaches. Seit 2023 ist der Zinsertrag hoeher als der Zinsaufwand (2025 +142 Mio.).
- *Ausserbilanzielle Verpflichtungen:* Abnahmeverpflichtungen bei Auftragsfertigern von 810,6 Mio., davon 720,9 Mio. 2026.

**11. Liquiditaet.**
- *Kennzahlen 2025:* Cash Ratio 0,69 (gut), Current Ratio 1,17, Quick Ratio 1,09. Die kurzfristigen Verbindlichkeiten bestehen zu 72 % aus Deferred Revenue, also einer Leistungs- und keiner Geldschuld. Ohne diesen Posten liegt die Cash Ratio bei 2,49.
- *Kurzfristige Finanzschulden:* Cash und Anlagen decken sie 7-fach. OCF/Nettogewinn liegt seit 2018 bei 1,29–2,47 (sehr gut).
- *FCF nach Rueckkaeufen:* FCF minus Rueckkaeufe war 2020, 2022 und 2025 negativ (-122 / -542 / -64 Mio.). Kumuliert lag es 2020–2025 bei +1.843 Mio., nach SBC-Steuern und Akquisitionen noch bei +436 Mio.
  Die Rueckkaeufe werden also im Wesentlichen aus dem FCF bezahlt, phasenweise auch aus der Liquiditaet (Cash sank 2025 um 380,6 Mio.). Die Anleihe von 2021 (989 Mio.) war die einzige Kreditaufnahme. Einen staendigen Fremdfinanzierungsbedarf gibt es nicht.
- *Stresstest:* Bei EBIT -30 % liegt die Zinsdeckung bei 72,6, bei -50 % bei 51,9. Muessten beide Anleihen zu 4,8 % refinanziert werden, laege sie bei -50 % EBIT noch bei rund 20,8. Das ist unkritisch.

**12. Buchwert je Aktie.** BVPS 2015–2025 von 0,88 auf 1,67 USD (6,6 % p. a., formal "solide"). 2019–2025 waren es nur 1,1 % p. a., 2022/2023 war der Wert sogar negativ.
Bei Fortinet ist der Buchwert keine sinnvolle Messgroesse. Die Rueckkaeufe zum Vielfachen des Buchwerts vernichten bilanziell Eigenkapital, und der eigentliche Wert liegt in der Kundenbasis und im Deferred-Revenue-Bestand, die nicht aktiviert sind.

**13. Geschaeftsmodell.** Laut `_geschaeftsmodell.json` ist der Moat "schmal". Er beruht auf einem Kostenvorteil durch eigene ASICs (stark), Wechselkosten (mittel), Patenten und Skaleneffekten (mittel) und einer schwachen Marke. Die Zyklik ist "teilweise" (Produkt), Wettbewerbs- und Technologierisiko sind "hoch", das Substitutionsrisiko durch Cloud-Sicherheit ist "mittel".
- *Passt die Moat-Einstufung zu den Zahlen?* Die Finanzkennzahlen sprechen eher fuer einen breiteren Moat als "schmal": negatives Invested Capital, 80 % Bruttomarge, 31 % operative Marge, zehn Jahre ohne Umsatzrueckgang.
  Die vorsichtige Einstufung laesst sich aber mit dem Produktgeschaeft begruenden. Dort gibt es Listenpreissenkungen und Kostenweitergabe ohne Margengewinn, und die Wettbewerber sind groesser (Cisco, Palo Alto, Microsoft).
- *Einordnung:* Kein echter Widerspruch, aber ein Spannungsfeld. Die Kennzahlen messen vor allem das Service-Geschaeft, waehrend der "schmale" Moat das Hardware-Geschaeft und die Zukunftsrisiken widerspiegelt.

**14. Innerer Wert (`_bewertung.json`, Nachrechnung mit der Formel aus `dashboard.py`).**
- *Basis:* Owner Earnings im Mittel 2020–2025 von 1.685 Mio. = 2,27 USD je Aktie (743 Mio. Aktien). Nach SBC-Abzug sind es 1.451 Mio. = 1,95 USD.
- *Szenarien:* 10 Jahre Phase 1, danach ewiges Wachstum.

| Szenario (g1 / g2) | 4,92 % (Treasury) | 8 % | 9 % | 10 % |
|---|---|---|---|---|
| Pessimistisch (2 % / 1 %) | 63,5 | 35,3 | 30,8 | 27,3 |
| Basis (8 % / 2 %) | 132,5 | 61,2 | 51,7 | 44,6 |
| Optimistisch (12 % / 2,5 %) | 217,6 | 88,7 | 73,3 | 62,2 |
| Basis mit SBC-Abzug | 114,1 | 52,7 | 44,5 | 38,4 |

- *Bandbreite:* Bei Abzinsung mit der Treasury-Rendite reicht sie von rund 64 bis 218 USD je Aktie, bei 8–10 % Mindestrendite von 27 bis 89 USD.
- *Endwert:* Im Basisfall bei 4,92 % entfallen 80 % des Werts auf die Zeit nach Jahr 10. Das Ergebnis haengt also stark an den Annahmen.
- *Reverse DCF:* Der Kurs von 184,56 USD (08.12.2026, `_markt.csv`) setzt ein Owner-Earnings-Wachstum von 12,0 % p. a. ueber zehn Jahre voraus (Treasury-Abzinsung, g2 2 %). Mit SBC-Abzug sind es 13,8 %, bei 8 / 9 / 10 % Abzinsung 22,5 / 25,2 / 27,7 % p. a.
- *Einordnung:* Bei Treasury-Abzinsung entspricht das eingepreiste Wachstum etwa dem optimistischen Szenario und dem Managementziel (>12 %). Es liegt unter der historischen Umsatz-CAGR (21 %) und etwa auf Hoehe der Owner-Earnings-CAGR 2021–2025 (14,6 %).
  Die Owner Earnings sind 2025 aber bereits gesunken (-1,8 %), und ein Teil von ihnen ist Vorauszahlung. Bei einer ueblichen Mindestrendite von 8–10 % wuerde der Kurs ein Wachstum verlangen, das ueber allem liegt, was seit 2020 erreicht wurde.
- *Multiples:* KGV auf das GAAP-EPS 2025 = 76, Kurs/FCF je Aktie 2025 = 62, Owner-Earnings-Rendite 1,2 %.

## Staerken

- **Negatives Invested Capital:** Kunden finanzieren das Wachstum ueber Vorauszahlungen (Deferred Revenue 7.115,8 Mio., mehr als ein Jahresumsatz). Wachstum setzt Kapital frei, statt es zu binden (dIC/dUmsatz 2022–2025 -0,37).
- **Bestaendiges Wachstum:** Umsatz 21 % p. a. ueber zehn Jahre ohne Rueckgangsjahr, auch 2020 und im Nachfragetief 2023.
- **Hohe und steigende Margen:** Bruttomarge 80,5 %, operative Marge 30,7 %, FCF-Marge 31–37 %, getragen von rund zwei Dritteln wiederkehrendem Service-Umsatz mit etwa 87 % Bruttomarge.
- **Cashflow deutlich ueber dem Gewinn:** FCF/Nettogewinn liegt seit 2018 ueber 1, OCF/Nettogewinn bei 1,29–2,47.
- **Festung von Bilanz:** Nettocash, Zinsdeckung > 40 (Tiefstwert), keine Covenants, festverzinste Anleihen zu 1,0–2,2 %. Der Zinsertrag ist hoeher als der Zinsaufwand.
- **Sinkende Aktienzahl:** Netto -1,8 % p. a. seit 2020 trotz SBC. Die Gruender sind mit rund 19 % stark beteiligt.
- **Kapitalarmut ohne Immobilien:** Capex ohne Immobilien nur rund 1,5 % vom Umsatz.

## Risiken

- **Cashflow-Qualitaet:** Ein Teil des Cashflows haengt am Billings-Wachstum. Ohne Wachstum faellt der Vorauszahlungs-Zufluss (bisher 343–760 Mio. p. a.) weg. 2025 sanken die Owner Earnings bereits leicht, obwohl der Umsatz um +14 % wuchs.
- **SBC:** 4,1 % vom Umsatz bzw. 15 % des Nettogewinns. Sie fliesst in keine Managementkennzahl ein (non-GAAP), wird aber jedes Jahr ueber Rueckkaeufe und SBC-Steuern teuer ausgeglichen.
- **Zyklisches Hardwaregeschaeft:** Ein Drittel des Umsatzes ist Hardware mit 60–67 % Marge und schwacher Preissetzungsmacht. Hinzu kommen Speicherchip-Kosten 2026, Abhaengigkeit von TSMC/Taiwan und Abnahmeverpflichtungen von 810,6 Mio.
- **Refresh-Spitze:** Die Prognose 2026 (Billings +28 %) kann eine Refresh-Spitze sein, auf die eine Delle wie 2023/2024 folgt.
- **Wettbewerb und Substitution:** Groessere Rivalen und Cloud-Sicherheit (SASE ohne Appliance) setzen das Kerngeschaeft unter Druck. Sicherheitsluecken in eigenen Produkten sind fuer einen Sicherheitsanbieter besonders schaedlich.
- **Konzentration im Vertrieb:** Drei Distributoren bringen 55 % des Umsatzes.
- **Management und Governance:** Die Ziele von 2022 wurden deutlich verfehlt, CEO und Chairman sind in Personalunion, und es laufen Sammelklagen zu den Refresh-Aussagen mit Insiderverkaeufen im Klassenzeitraum. Das Timing der Rueckkaeufe ist uneinheitlich, und die Bonuskennzahlen haben keinen Renditebezug.
- **Bewertung:** Der Kurs preist mindestens das optimistische Szenario ein (Reverse DCF 12 % bei Treasury-Abzinsung, 22–28 % bei 8–10 %). Die Sicherheitsmarge haengt damit vollstaendig an anhaltend hohem Wachstum.

## Offene Fragen fuer die naechste Recherche

1. Wie verlaeuft die Billings- und Deferred-Revenue-Entwicklung nach dem Refresh-Zyklus 2026? Wie hoch sind die Verlaengerungsquoten (Renewal Rates) bei FortiGuard und FortiCare? Sie werden nicht berichtet.
2. Wie fallen GAAP-Ist 2026 und Q4 2026 aus? Bestaetigt sich die angehobene Margenprognose oder die im 10-K angekuendigte sinkende operative Marge? Eine `_quartale.csv` fehlt noch.
3. Der Kurs von 184,56 USD liegt mehr als doppelt so hoch wie der Rueckkaufkurs 2025 (rund 79,8 USD). Die aktuelle Aktienzahl (Rueckkaeufe 2026) und der Kurs sollten vor einer Bewertung erneut geprueft werden.
4. Wie hoch sind die Rendite und der Zweck der Immobilieninvestitionen (2024/2025 zusammen rund 550 Mio.)? Welche Capex sind fuer Rechenzentren und SASE-PoPs 2026 geplant?
5. Welchen Ausgang nehmen die Sammel- und Derivativklagen (Refresh-Aussagen 2024/25, Vorwurf Insiderhandel)?
6. Gibt es eine Bewertungsregel fuer die Rueckkaeufe (2024 fast keine, 2025 2,29 Mrd.)? Wurde die 2026-Anleihe im Maerz 2026 wie angekuendigt aus Cash getilgt?
7. Konkurrenzvergleich: Es gibt keine `_konkurrenz.csv`. Ein Vergleich von Margen, Wachstum und Kapitalbindung mit Palo Alto, Check Point und Cisco (Security) fehlt. Laut Bericht genannte Wettbewerber: Cisco, Palo Alto, Check Point, Microsoft, Zscaler, CrowdStrike.
8. Wie entwickeln sich der SASE- und SecOps-Umsatz (Substitutionsrisiko) und der Marktanteil bei Firewalls? Im 10-K sind sie nicht belegt.
9. Ist die Moat-Einstufung "schmal" angesichts der Kennzahlen (negatives IC, 80 % Bruttomarge) zu vorsichtig? Fuer eine Pruefung wuerden Wechselkosten-Belege wie Verlaengerungsquoten und Kundenbindung helfen.

---

*Hinweis: Diese Analyse ist eine Analysehilfe auf Basis der genannten Dateien und keine Anlageberatung. Es wird keine Kauf- oder Verkaufsempfehlung gegeben. Eine Bewertung (Preis vs. innerer Wert) muss separat und mit eigenen Annahmen erfolgen; die oben genannten Werte sind eine Bandbreite, die vollstaendig von den Annahmen abhaengt.*
