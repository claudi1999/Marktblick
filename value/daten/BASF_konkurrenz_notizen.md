# BASF – Konkurrenz-Notizen

## Quellen der Wettbewerberliste
- BASF nennt seine "wichtigsten globalen Wettbewerber" in jedem Bericht im Lagebericht (Abschnitt Kunden/Lieferanten/Wettbewerb): BASF_Bericht_2017 S. 32, BASF_Bericht_2019 S. 22, BASF_Bericht_2021 S. 23, BASF_Bericht_2023 S. 26, BASF_Bericht_2025 S. 14. Alle Eintraege in `BASF_konkurrenz.csv` stammen aus diesen Listen; es gibt keine eigenen Vorschlaege.
- Die Liste aendert sich ueber die Jahre: 2017 noch AkzoNobel, DowDuPont, Formosa Plastics; 2019/2021 Lanxess, DuPont; 2021 einmalig Sumitomo Chemical; 2025 neu Eastman, INEOS, Johnson Matthey, LyondellBasell, Syensqo, Umicore (Solvay entfaellt).
- Kein Peer-Group-Vergleich fuer die Aktienrendite in den Berichten: Der Verguetungsbericht ist ab 2021 nicht mehr Teil des BASF-Berichts (separat unter basf.com/verguetungsbericht; BASF_Bericht_2021 S. 17, BASF_Bericht_2025 S. 9). 2017 wird nur eine nicht namentlich genannte Vergleichsgruppe erwaehnt (BASF_Bericht_2017 S. 150).
- 2019 nennt eine Vergleichsgruppe zur Angemessenheit der Vorstandsverguetung (BASF_Bericht_2019 S. 162): ABB, Air Liquide, Akzo Nobel, BAE Systems, Bayer, BHP, BMW, BP, Continental, Daimler, DSM, E.ON, EDF, Henkel, Linde, Rolls Royce, Royal Dutch Shell, Siemens, Solvay, Thyssenkrupp, Total, Volkswagen. Das ist ein Verguetungsvergleich ueber Branchen hinweg, keine Wettbewerberliste; deshalb nicht in die CSV uebernommen.

## Datenlage
- In `berichte/` liegen nur BASF-Berichte; zu keinem Konkurrenten gibt es eine `daten/<TICKER>.csv`. Alle Konkurrenten haben den Status `vorgeschlagen`.
- INEOS (privat) und Syngenta (Teil der Syngenta Group, nicht separat boersennotiert) veroeffentlichen Berichte, aber es gibt kein Boersenkuerzel; die Kuerzel INEOS und SYNG sind frei gewaehlt.

## Vergleichbarkeit (fuer spaetere Konkurrenzdaten)
- Rechnungslegung: BASF, Bayer, Covestro, Evonik, Clariant, Arkema, DSM-Firmenich, Syensqo, Umicore, Johnson Matthey, SABIC, INEOS: IFRS. Dow, Corteva, Celanese, Eastman, Huntsman, LyondellBasell: US-GAAP (USD). Sinopec und Wanhua: chinesische Standards/IFRS (CNY). Sumitomo Chemical: IFRS (JPY).
- Abweichende Geschaeftsjahre: Johnson Matthey (Ende Maerz) und Sumitomo Chemical (Ende Maerz) dem Kalenderjahr des Geschaeftsjahresendes zuordnen.
- Geschaeftsmodelle verzerren den Vergleich: Bayer (vor allem Pharma/Consumer Health, Agrar nur ein Teil), Corteva/Syngenta (reine Agrarfirmen, vergleichbar nur mit dem BASF-Segment Agricultural Solutions), Sinopec (Raffinerie/Oel, Chemie nur ein Teil), Umicore/Johnson Matthey (Katalysatoren/Edelmetalle, Umsatz durch Metallpreise aufgeblaeht).
- US-Firmen: "Operating income" als EBIT; die D&A-Definition (ohne Wertminderungen) muss je Firma geprueft werden.

## BASF-Hauptdaten (Teil C)
- `d_und_a`: planmaessige Abschreibungen = Zugaenge Abschreibungen im Anlagenspiegel (immaterielle Werte + Sachanlagen) minus Wertberichtigungen, ab 2019 zusaetzlich minus Abschreibungen auf Nutzungsrechte (Werte aus `BASF_owner_earnings.csv`, Stichproben gegen die Anlagenspiegel geprueft: BASF_Bericht_2019 S. 245, BASF_Bericht_2021 S. 241, BASF_Bericht_2025 S. 357/361). Summen 2020-2023 stimmen mit "Planmaessige Abschreibungen" in der EBITDA-Ueberleitung ueberein (BASF_Bericht_2021 S. 58-59, BASF_Bericht_2023 S. 63).
- 2016-2018 (IAS 17): Abschreibungen auf Finanzierungsleasing sind in den Sachanlagen enthalten und nicht getrennt ausgewiesen; die Werte sind deshalb nicht ganz mit 2019+ vergleichbar (Bruch durch IFRS 16).
- D&A ist wie Capex und operativer Cashflow nicht um nicht fortgefuehrte Geschaefte angepasst: 2017 inkl. Oel und Gas, 2018 inkl. Oel und Gas (bis 30.09.) und Bauchemie, 2024/2025 inkl. Coatings. Umsatz und EBIT sind dagegen angepasst. Die fortgefuehrten planmaessigen Abschreibungen inkl. Nutzungsrechte sind 3.580 (2025) und 3.647 (2024) (BASF_Bericht_2025 S. 51).
- `nettofinanzschulden` = "Nettoverschuldung" laut BASF: lang- und kurzfristige Finanzschulden minus kurzfristige Wertpapiere minus Zahlungsmittel; ohne Pensionsrueckstellungen (BASF_Bericht_2017 S. 68, 2019 S. 55, 2021 S. 64, 2023 S. 69, 2025 S. 57).
- Ab 2019 sind die Leasingverbindlichkeiten in den Finanzschulden enthalten (BASF_Bericht_2019 S. 54). Bis 2018 sind Verbindlichkeiten aus Finanzierungsleasing (unter Sonstigen Verbindlichkeiten) NICHT enthalten: 2016 106 Mio., 2017 124 Mio. EUR (BASF_Bericht_2017 S. 230); 2018 nicht ermittelt. Die Nettoverschuldung 2016-2018 ist daher leicht zu niedrig im Vergleich zur Zieldefinition.
- Die Nettoverschuldung baut auf den Bilanzzeilen Finanzschulden auf; Schulden von Veraeusserungsgruppen stehen in einer eigenen Bilanzzeile (2025: Coatings 1.008 Mio. EUR, BASF_Bericht_2025 S. 57). Wie viel davon Finanzschulden sind, wird dort nicht angegeben.
