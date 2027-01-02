# SentinelOne, Inc. (NYSE: S) – Value-Analyse GJ 2020–2026

_Analysehilfe, keine Anlageberatung. Stand: 31.12.2026._

**Grundlagen:** alle `daten/SentinelOne*`-Dateien und `charts/SENTINELONE_*` (Wachstum, Umsatz vs. EBIT, ROIC, Owner Earnings, Fundamentaldaten-Chart). Kennzahlen sind mit pandas aus diesen Dateien gerechnet. Beträge in **Mio. USD**, je Aktie in USD. Seitenangaben beziehen sich auf die PDFs (AR = 10-K, Q3_2026 = 10-Q bis 31.10.2026).

**Vorbemerkungen:**
- **Geschäftsjahr (GJ) endet am 31. Januar.** GJ 2026 = Februar 2025 bis Januar 2026. Die Quartale bis April, Juli und Oktober 2026 sind **GJ 2027 Q1–Q3**.
- **Verluste:** Alle Jahre haben operative und Nettoverluste. Prozentuale Veränderungen von EBIT, Nettogewinn und (bis GJ 2024) FCF sind deshalb irreführend. Beurteilt werden Beträge und **Margen**.
- **SBC** (aktienbasierte Vergütung) ist im EBIT, im Nettogewinn und in den Owner Earnings als Aufwand enthalten, im Free Cashflow (FCF) dagegen nicht.
- **Bruch nach dem Jahresabschluss:** Im Oktober 2026 kam eine Wandelanleihe über 1.437,5 dazu. Die Bilanz vom 31.1.2026 ist damit überholt (Punkt 10).
- **Fakt und Einschätzung:** Wertungen sind mit _(Einschätzung)_ gekennzeichnet oder stehen unter „Urteil“.

---

## Buffetts vier Fragen

| Frage | Befund | Beleg |
|---|---|---|
| 1. Verstehe ich das Geschäft? | **Beantwortet die Nutzerin selbst** | `daten/SentinelOne_kompetenz.json` fehlt noch |
| 2. Gute langfristige Aussichten? | **Nicht belegt** _(Einschätzung)_ | Umsatz wächst über 20 %, aber nie ein Jahresgewinn, ROIC −46,2 %, Moat „schmal, eher Obergrenze“, Preissetzungsmacht nicht belegt |
| 3. Ehrliches, fähiges Management? | **Gemischt** _(Einschätzung)_ | Margenziele gehalten (ohne SBC), Umsatz-Erstprognose nur 1 von 3 erreicht; Senkungen nicht als solche benannt; Ein-Dollar-Test nicht rechenbar |
| 4. Vernünftiger Preis? | **Nicht beurteilbar** | Kein belastbarer innerer Wert, weil die Owner Earnings in allen 7 Jahren negativ waren |
| K.o.-Kriterium Finanzkraft | **Kein akuter Engpass, aber keine Ertragskraft** _(Einschätzung)_ | Cash und kurzfristige Anlagen 1.637,2 gegen 1.437,5 Wandelanleihe und 160,3 Steuerschuld; EBIT negativ |

Bei Buffett genügt ein einziges Nein. Nach den vorliegenden Zahlen fehlt für die Fragen 2 und 4 der Nachweis. Das ist eine Aussage über die Bewertbarkeit, keine Kauf- oder Verkaufsempfehlung.

## Kurzfazit

1. SentinelOne wächst schnell und lückenlos (Umsatz 46,5 → 1.001,3 seit GJ 2020, zuletzt +21,9 %), und die operative Marge verbesserte sich von −161,3 % auf −32,1 %, im Quartal bis Oktober 2026 auf −13,1 %.
2. Einen Gewinn gab es noch nie: Der operative Verlust lag im GJ 2026 bei −321,3, und der positive FCF von 51,9 beruht darauf, dass 297,6 Vergütung (29,7 % vom Umsatz) in Aktien statt in Geld bezahlt wurden; die maßgeblichen Owner Earnings betragen **−239,2**.
3. Der innere Wert ist nicht belastbar bestimmbar, und das frühere Nettocash von 628,7 ist nach Wandelanleihe und israelischer Steuerschuld auf rund **39** geschrumpft; offen bleibt, ob nach SBC und Steuern je ein echter Gewinn entsteht.

---

## Kennzahlentabelle

| GJ | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Umsatz | 46,5 | 93,1 | 204,8 | 422,2 | 621,2 | 821,5 | 1.001,3 |
| Umsatzwachstum % | – | 100,2 | 120,1 | 106,1¹ | 47,1 | 32,2 | 21,9 |
| Operatives Ergebnis (EBIT) | −75,0 | −115,5 | −267,2 | −402,6 | −378,4 | −329,4 | −321,3 |
| Nettogewinn | −76,6 | −117,6 | −271,1 | −378,7 | −338,7 | −288,4 | −450,7² |
| Nettogewinn bereinigt | −76,6 | −117,6 | −271,1 | −388,4 | −338,7 | −288,4 | −287,3 |
| Operativer Cashflow (OCF) | −44,4 | −66,6 | −95,6 | −193,3 | −68,4 | 33,7 | 76,6 |
| Free Cashflow (FCF) | −47,1 | −72,6 | −105,1 | −211,7 | −83,6 | 6,7 | 51,9 |
| SBC | 4,3 | 15,9 | 87,9 | 164,5 | 216,9 | 267,5 | 297,6 |
| SBC / Umsatz % | 9,4 | 17,1 | 42,9 | 39,0 | 34,9 | 32,6 | 29,7 |
| FCF − SBC | −51,4 | −88,5 | −193,0 | −376,2 | −300,5 | −260,8 | −245,7 |
| **Owner Earnings (SBC = Aufwand)** | −74,3 | −107,8 | −204,1 | −329,0 | −292,4 | −253,4 | **−239,2** |
| Owner Earnings / Umsatz % | −159,9 | −115,9 | −99,7 | −77,9 | −47,1 | −30,8 | −23,9 |
| Nur Vergleich: mit zurückaddierter SBC | −70,0 | −91,9 | −116,2 | −164,6 | −75,5 | 14,1 | 58,4 |
| Bruttomarge % | 60,6 | 57,7 | 60,1 | 65,8 | 71,1 | 74,3 | 74,1 |
| EBIT-Marge % | −161,3 | −124,1 | −130,5 | −95,4 | −60,9 | −40,1 | −32,1 |
| Nettomarge % | −164,8 | −126,3 | −132,4 | −89,7 | −54,5 | −35,1 | −45,0² |
| FCF-Marge % | −101,3 | −78,0 | −51,3 | −50,1 | −13,5 | 0,8 | 5,2 |
| EPS verwässert (USD) | −2,34³ | −3,31³ | −1,56³ | −1,36 | −1,15 | −0,92 | −1,37² |
| Aktien verwässert (Ø Mio.) | 32,7³ | 35,5³ | 174,1³ | 277,8 | 294,9 | 314,8 | 330,1 |
| Eigenkapital | −224,2³ | −320,5³ | 1.650,8 | 1.656,7 | 1.594,0 | 1.669,2 | 1.437,1 |
| Eigenkapitalquote % | – | neg. | 80,8 | 73,3 | 68,7 | 69,4 | 58,9 |
| ROE (Jahresende) % | n. a.³ | n. a.³ | −16,4 | −22,9 | −21,2 | −17,3 | −31,4 |
| Invested Capital (Jahresende) | – | −56,8 | 1,4 | 521,5 | 482,0 | 547,9 | 841,7 |
| ROIC % (Steuersatz 0) | – | n. a.⁴ | n. a.⁴ | (−154,0)⁴ | −75,4 | −64,0 | **−46,2** |
| Capex / Umsatz % | 5,7 | 6,5 | 4,6 | 4,4 | 2,5 | 3,3 | 2,5 |
| Sachanlagen / Umsatz % | – | 14,4 | 12,2 | 9,2 | 7,9 | 8,7 | 8,4 |
| Capex / D&A | 1,43 | 2,13 | 1,20 | 0,62 | 0,39 | 0,63 | 0,45 |
| Buchwert je Aktie (USD) | neg. | neg. | 6,10 | 5,78 | 5,23 | 5,13 | 4,25 |

¹ Teils zugekauft (Attivo ab Mai 2022). ² Enthält 180,9 Steueraufwand aus dem Vergleich mit der israelischen Steuerbehörde (ITA). ³ Vor dem bzw. im Jahr des Börsengangs (Juni 2021), nicht vergleichbar: Die Vorzugsaktien standen außerhalb des Eigenkapitals und zählten nicht in der Aktienzahl. ⁴ GJ 2021/22: durchschnittliches Invested Capital negativ. GJ 2023: kaum aussagekräftig (Punkt 5).

**Laufendes Geschäftsjahr und letzte zwölf Monate (LTM):**

| | 9M GJ 2026 | 9M GJ 2027 | Q3 GJ 2026 | Q3 GJ 2027 | LTM bis 31.10.2026 |
|---|---:|---:|---:|---:|---:|
| Umsatz | 730,1 | 883,3 (+21,0 %) | 258,9 | 314,7 (+21,5 %) | 1.154,5 |
| Bruttomarge % | 74,7 | 72,2 | 73,8 | 72,6 | 72,3 |
| Operatives Ergebnis | −241,4 | −211,7 | −73,3 | −41,3 | −291,6 |
| EBIT-Marge % | −33,1 | −24,0 | −28,3 | −13,1 | −25,3 |
| Nettogewinn | −340,5 | −210,3 | −60,3 | −40,8 | −320,5 |
| OCF | 72,2 | 65,3 | 21,0 | 33,3 | 69,6 |
| FCF | 54,2 | 45,4 | 15,9 | 27,9 | 43,1 |
| SBC | 217,9 | 238,4 | – | – | 318,1 |

LTM = GJ 2026 − 9M GJ 2026 + 9M GJ 2027.

**Markt (nur zur Einordnung):** Kurs 39,41 USD (NYSE, 30.12.2026) × 346,917 Mio. Aktien = Börsenwert rund **13.670**. Das ist das 11,8-Fache des LTM-Umsatzes und das 11,5-Fache des Eigenkapitals vom 31.10.2026 (1.185,5). FCF-Rendite 0,4 % (GJ 2026), nach SBC negativ. Ein KGV gibt es wegen der Verluste nicht. Der Kurs enthält einen Tagessprung von 7,7 %; am 28.12. waren es 34,83 USD, am 30.1.2026 noch 13,98 USD.

---

## Prüfung nach Kriterien

### 1. Wachstum
- **Umsatz:** CAGR GJ 2020–2026 +66,8 %, wegen der winzigen Basis wenig aussagekräftig. Besser: GJ 2023–2026 **+33,4 % p. a.**, mit klarer Verlangsamung von +47,1 % über +32,2 % auf +21,9 %. In 9M GJ 2027 stabilisierte sich das Wachstum bei +21,0 %.
- **ARR** (wiederkehrender Jahresumsatz, keine GAAP-Größe): 1.119,1 am 31.1.2026 (+22 %), 1.276,1 am 31.10.2026 (+21 %).
- **EBIT, Nettogewinn, FCF, EPS:** Ein CAGR ist nicht berechenbar. Die Werte in der Spalte „Durchschn. Wachstum p. a.“ in `SENTINELONE_wachstum.csv` (z. B. EBIT +35,8 %, FCF +116,8 %) sind **kein Wachstum**, sondern ein Rechenartefakt negativer Zahlen.
- **Verwässerung:** Die durchschnittliche Aktienzahl stieg GJ 2023–2026 um 5,9 % p. a. (277,8 → 330,1 Mio.). Trotz Rückkauf von 12,2 Mio. Aktien im GJ 2026 wuchs der Bestand von 325,6 auf 337,8 Mio. Der Verlust je Aktie sank bis GJ 2025 auch deshalb, weil er sich auf mehr Aktien verteilt.
- **Warnzeichen Deferred Revenue:** Die Vorauszahlungen der Kunden stiegen im GJ 2026 nur um 10,7 % (572,1 → 633,1), halb so schnell wie der Umsatz. In 9M GJ 2027 sanken sie um 75,2, im Vorjahr um 4,0 (Q3_2026 S. 45). Gegenläufig stieg der vertraglich zugesagte Umsatz (RPO) von 1,4 auf 2,2 Mrd., davon werden aber nur 67 % innerhalb von 24 Monaten zu Umsatz (zuvor 86 %).

### 2. Beständigkeit
- **Umsatz:** kein Rückgangsjahr. Eine echte Rezession in der Zeit als börsennotierte Firma ist in den Daten nicht enthalten.
- **Ergebnis:** 7 von 7 Jahren mit operativem Verlust und Nettoverlust. Tatsächlich verschlechtert haben sich EBIT und FCF je dreimal (GJ 2021–2023), der Nettogewinn viermal (GJ 2021–2023 und 2026) und das EPS zweimal (GJ 2021 und 2026).
- **Vorsicht:** Die Rückgangsjahre in `SENTINELONE_wachstum.csv` zählen bei Verlusten die **Verbesserungen** mit (siehe „Widersprüche“).
- **Urteil:** Umsatz beständig, Ertragskraft nicht vorhanden.

### 3. Gewinnqualität
- **FCF/Nettogewinn** ist bei Verlusten kein sinnvolles Verhältnis. Kumuliert GJ 2020–2026: Nettogewinn −1.921,8, FCF −461,5.
- **Nettoverlust GJ 2026 richtig lesen:** Er stieg von −288,4 auf −450,7, obwohl der operative Verlust leicht sank (−329,4 → −321,3). Ursache ist der **ITA-Steuervergleich mit 180,9**. Bereinigt (netto −163,4 nach drei gegenläufigen Steuererträgen) wären es −287,3. Der Betrag ist als Aufwand einmalig, wird aber **real bezahlt**, in Raten bis GJ 2031 zu 7 % Zins.
- **Owner Earnings mit SBC als Aufwand sind maßgeblich:** −239,2 im GJ 2026, in allen sieben Jahren negativ, seit GJ 2023 aber mit schrumpfendem Verlust. Rechnung GJ 2026: bereinigter Nettogewinn −287,3 + D&A 54,9 − Maintenance Capex 25,6 + Working-Capital-Zufluss 18,7.
- **Mit zurückaddierter SBC** wären es +58,4. Die Differenz von 297,6 sind echte Lohnkosten, die Aktionäre über Verwässerung tragen. Zusätzlich wurden 10,0 SBC als interne Software aktiviert; die Owner Earnings sind insoweit etwas zu gut.
- **FCF und Zinsertrag:** Dem FCF von 51,9 steht ein Netto-Zinsertrag von 42,7 gegenüber. Ein großer Teil des FCF dürfte also aus der Geldanlage stammen, nicht aus dem Geschäft _(Einschätzung; Zinsertrag laut GuV, nicht laut Zahlungsfluss)_.
- **Nicht bereinigt**, weil wiederkehrend: Restrukturierungen (GJ 2024 7,4, GJ 2026 12,3, 9M GJ 2027 24,5), Übernahmekosten und akquisitionsbedingte Vergütung.

### 4. Margen
- **Bruttomarge:** 57,7 % (GJ 2021) → 74,3 % (GJ 2025), dann Stillstand bei 74,1 %. In 9M GJ 2027 fiel sie von 74,7 % auf **72,2 %**: Cloud-Hosting +28,4, Kundensupport +17,6, Abschreibungen auf Zukäufe +9,7 (Q3_2026 S. 41).
- **EBIT-Marge:** seit GJ 2022 jedes Jahr besser, −130,5 % → −32,1 %. Der Fortschritt verlangsamte sich im GJ 2026 auf 8,0 Prozentpunkte (GJ 2025: 20,8).
- **Q3 GJ 2027:** −13,1 % nach −28,3 %. Ein einzelnes Quartal; Q2 lag noch bei −31,1 %, belastet durch 24,4 Restrukturierung.
- **FCF-Marge:** seit GJ 2025 positiv (0,8 % / 5,2 %), nach SBC aber −24,5 %.
- **Urteil:** deutliche Skaleneffekte bei den Kosten, aber Druck auf die Bruttomarge.

### 5. Kapitalrendite
- **ROIC GJ 2026: −46,2 %** bei Steuersatz 0. Der Satz 0 ist bewusst gewählt, weil Verluste wegen der Wertberichtigung keinen Steuervorteil bringen. Mit 21 % wären es −36,5 %, was die Rendite schönt.
- **GJ 2023 (−154,0 %)** ist kaum aussagekräftig: Attivo hob das Invested Capital von 1,4 auf 521,5, der Durchschnitt ist dadurch sehr klein.
- **ROIC ohne Goodwill: nicht berechenbar**, weil das Invested Capital dann negativ ist (GJ 2026: −71,0). Kunden finanzieren das operative Geschäft durch Vorauszahlungen vor. Das ist ein Merkmal des Abomodells, aber bei negativem NOPAT kein Renditebeleg.
- **Vergleich mit PANW und SNDK nur eingeschränkt:** PANW GJ 2021 −55,9 %, SNDK GJ 2025 −10,7 %. Dort sind rund 28,9 % bzw. 21 % Steuersatz unterstellt, PANW hatte fast kein Kapital in der Basis und lag operativ nur bei −7 % Marge, und SNDK ist ein zyklischer Hersteller.
- **ROE:** −31,4 % GJ 2026 (durch ITA verzerrt). Nach Buffett, also bereinigt auf durchschnittliches Eigenkapital: −18,5 %; ohne Goodwill −36,7 %. ROE und ROIC sind beide negativ; Hebel spielte bis GJ 2026 keine Rolle.
- **Reinvestitionsrate und implizites Wachstum:** nicht sinnvoll, NOPAT negativ. Der rechnerische **ROIIC** von +2,7 % (GJ 2026) bzw. +25,4 % (3 Jahre) bedeutet nur, dass der Verlust sank. Er ist keine Rendite auf neues Kapital.
- **Kapitalbedarf für Wachstum (ΔIC/ΔUmsatz):** GJ 2023–2026 0,55 (moderat), GJ 2022–2026 1,06 (kapitalintensiv, inkl. Attivo). Ohne Goodwill GJ 2022–2026 nur 0,05. Organisch braucht das Wachstum kaum Bilanzkapital, dafür laufende Verluste und Zukäufe.
- **Ein-Dollar-Test: nicht durchführbar.** Es gibt keine einbehaltenen Gewinne (Summe EPS GJ 2023–2026: −4,80 USD) und nur fünf Jahresendkurse, also vier Jahre statt mindestens fünf. Zur Information: Der Kurs fiel von 44,75 (31.1.2022) auf 13,98 USD (30.1.2026).

### 6. Segmente
- SentinelOne hat **nur ein berichtspflichtiges Segment** und nennt **kein Segment-EBIT**. USA und International sind **Regionen, keine Segmente**. Welche Region Verluste verursacht, ist nicht feststellbar.
- **Was belastet, sind Kostenblöcke** (GJ 2026, AR_2026 S. 74–76):

| Kostenblock | Betrag | % vom Umsatz | Entwicklung |
|---|---:|---:|---|
| Vertrieb & Marketing | 525,2 | 52 % | 64 % (GJ 2024) → 59 % → 52 % |
| Forschung & Entwicklung | 323,9 | 32 % | +21 % im GJ 2026 |
| Verwaltung | 202,1 | 20 % | – |
| darin und in den Umsatzkosten enthalten: SBC | 297,6 | 30 % | 35 % (GJ 2024) → 33 % → 30 % |

SBC steckt in allen Blöcken und darf nicht zusätzlich addiert werden.

- **Regionen (nur Umsatz):** USA 610,0 (61 %, +17 %), International 391,3 (39 %, +30 %). In Q3 GJ 2027 drehte sich das Bild: USA +31 %, International nur noch +7,5 % (Q1 +25 %, Q2 +23 %). Eine Begründung fehlt.
- **Klumpen:** Zwei Vertriebspartner stehen für 18 % und 12 % des Umsatzes.

### 7. Kapitalintensität
- **Capex/Umsatz 2,5 %, Sachanlagen/Umsatz 8,4 %** → kapitalarm. Vom Capex (24,7) sind 24,0 aktivierte interne Software, nur 0,7 Sachanlagen.
- **Capex/D&A 0,45:** Kein Hinweis auf Substanzverzehr, denn die Brutto-Sachanlagen stiegen von 108,9 auf 141,9. D&A enthält 32,3 Abschreibung auf erworbene immaterielle Werte. Ohne sie läge das Verhältnis bei rund 1,1.
- **Das Kapital steckt anderswo:** Goodwill 912,7 (37 % der Bilanzsumme) und Abnahmeverpflichtungen von 732,0, davon 182,9 innerhalb von 12 Monaten. Die Plattform läuft vor allem auf Amazon Web Services.

### 8. Preissetzungsmacht
- **Keine Zerlegung in Preis und Menge** (`_preis_volumen.csv` ist leer). Das Management erklärt Wachstum immer mit Neukunden, Lizenzen und Modulen, nie mit Preisen.
- **Dafür:** Bruttomarge über 70 %, Netto-Umsatzbindung (NRR) laut Bericht weiter über 100 %.
- **Dagegen:** Die NRR fiel von 132 % (GJ 2023) auf 114 % (GJ 2024) und wird seither nicht mehr beziffert. Kunden verkleinerten Verträge. Mehrkosten wurden im GJ 2027 nicht voll ausgeglichen. SentinelOne nennt selbst nur begrenzte Erfahrung mit der Preisfindung (AR_2026 S. 41).
- **Urteil:** eher schwach bis moderat, nicht direkt belegt _(Einschätzung)_.

### 9. Management
- **Prognosen:** **7 von 9** bewertbaren Jahresprognosen (GJ 2024–2026) erreicht, das sind **78 %**. Beim **Umsatz aber nur 1 von 3**: GJ 2024 621,2 statt 631–640, GJ 2026 1.001,3 statt 1.007–1.012. Alle sechs Margenziele wurden gehalten, sie rechnen aber **ohne SBC**. Die Umsatzprognose wurde drei Jahre in Folge im ersten Quartal gesenkt; die Mitteilungen nannten GJ 2025 und GJ 2026 die Senkung nicht als solche.
- **GJ 2027:** Umsatz auf 1.209 und Non-GAAP-Ergebnis auf 132 angehoben. Die Non-GAAP-EPS-Prognose sank im August auf 0,30–0,32 und stieg im Dezember auf 0,34 USD (Erstprognose 0,32–0,38).
- **Mittelfristziele:** Positiver FCF bis GJ 2025 erreicht. NRR-Ziel über 120 % faktisch aufgegeben. Operative Marge von 20 % und mehr: ohne Zieljahr und ohne SBC.
- **Kapitalallokation GJ 2022–2026:** 670,9 bar für Zukäufe, 94,9 Capex, 200,0 Rückkäufe, keine Dividende. Sieben Zukäufe für rund 1.109 inkl. Aktien, davon 913 Goodwill; keine Wertminderung, aber auch keine Renditeangabe.
- **Rückkäufe:** Ø 16,39 USD im GJ 2026 und 24,01 USD im Oktober 2026, beides unter dem heutigen Kurs. Die SBC GJ 2024–2026 betrug 782, knapp das Vierfache der Rückkäufe dieser Jahre.
- **Neue Beteiligungen GJ 2027:** 100 in Knight JV und 160 in Wandelanleihen einer nicht genannten privaten Firma (weitere 40 zugesagt). Für Außenstehende schwer zu beurteilen.
- **Vergütung:** CEO 16,9 im GJ 2026. Im GJ 2025 waren rund 75 % der Aktienvergütung zeitbasiert. Bonus und PSU nutzen Umsatz, ARR und Marge ohne SBC; **ROIC, FCF und Verwässerung fehlen**. Fair: Die PSU für GJ 2024 verfielen vollständig.
- **Governance:** CEO ist zugleich Vorsitzender, gestaffelter Verwaltungsrat, 921.153 Aktien des CEO verpfändet (Stand April 2025), vier Personen im CFO-Amt zwischen September 2024 und März 2026, Say-on-Pay 73 %. Positiv: uneingeschränkte Testate, 6 von 8 Mitgliedern unabhängig.
- **Directors' Dealings (Januar 2024 – Dezember 2026):** 181 Verkaufsmeldungen von Führungskräften über rund 148, davon CEO Weingarten 115. Dagegen zwei Käufe über 0,82 (Verwaltungsrat Peek). Ein Teil sind Steuerverkäufe (rund 33), der Rest lief sehr wahrscheinlich über Pläne. Großaktionär Insight verkaufte zusätzlich für 163.

### 10. Bilanz und Verschuldung

**Vom Nettocash zum bereinigten Nettocash:**

| | 31.1.2026 (überholt) | 31.10.2026 |
|---|---:|---:|
| Cash + kurzfristige Finanzanlagen | 628,7 | 1.637,2 |
| − Wandelanleihe 2031 (Nennwert) | 0 | −1.437,5 |
| = Nettocash vor Steuerschuld | 628,7 | 199,7 |
| − ITA-Steuerschuld | −184,8 | −160,3 |
| **= bereinigtes Nettocash** | **443,8** | **39,4** |

- **Wandelanleihe (Oktober 2026):** 1.437,5 zu 0 % Kupon, fällig 1.10.2031. Der Wandlungspreis liegt bei ca. 31,21 USD, der Kurs mit 39,41 USD darüber, die Anleihe ist also „im Geld“. Bei Wandlung entstünden rund **46,1 Mio. Aktien (+13,3 %)**, maximal 59,9 Mio. Capped Calls (Kosten 151,4) mildern die Verwässerung bis 48,02 USD.
- **Schuld oder Aktien, nie beides:** Hier wird die Anleihe als Schuld gezählt. Liegt der Kurs 2031 unter dem Wandlungspreis, ist der Nennwert voraussichtlich bar zu zahlen.
- **Mittelverwendung bisher:** 151,4 Capped Calls, 150,0 Rückkäufe. Das Eigenkapital sank in Q3 von 1.448,5 auf 1.185,5.
- **Debt to Equity:** 0 am 31.1.2026, am 31.10.2026 rund **1,2** (Nennwert / Eigenkapital) → nach der Skala stark gehebelt, brutto betrachtet und durch Cash gedeckt.
- **Schulden / FCF:** Nennwert / LTM-FCF rund 33 Jahre. Aus dem laufenden FCF ist die Anleihe nicht rückzahlbar, nur aus dem vorhandenen Cash oder durch Wandlung.
- **Zinsdeckung EBIT/Zins:** in allen berechenbaren Jahren negativ. Nach Skala „gefährlich“, praktisch aber wenig aussagekräftig, weil kaum Zinsen anfallen (9M GJ 2027: 0,275). **(OCF + Zinsen)/Zinsen** ist GJ 2025/26 vierstellig, aus demselben Grund ohne Aussage; bis GJ 2024 war der OCF negativ.
- **Nettoschulden/EBITDA:** nicht sinnvoll, EBITDA GJ 2026 −266,4.
- **Zinsstruktur und Covenants:** 100 % fix. Neue besicherte Kreditlinie über 400 (12.11.2026) mit finanziellen Covenants, deren Grenzwerte nicht offengelegt sind. Kein Rating genannt. Refinanzierungssatz 6,5 % ist eine Annahme.
- **Kontrollwechsel:** Anleihe und israelische Steuerschuld können dann sofort fällig werden.
- **Weitere Verpflichtungen:** 425,2 Mindestabnahme aus einem neuen Dienstleistervertrag, zusätzlich zu den 732,0 aus Punkt 7.

### 11. Liquidität

| | GJ 2022 | GJ 2023 | GJ 2024 | GJ 2025 | GJ 2026 | 31.10.2026 |
|---|---:|---:|---:|---:|---:|---:|
| Cash Ratio | 5,94 | 1,32 | 1,57 | 1,18 | 0,83 | 2,42 |
| Current Ratio | 6,46 | 1,93 | 2,20 | 1,74 | 1,39 | 2,92 |
| Cash / Umsatz | 8,15 | 1,48 | 1,49 | 0,88 | 0,63 | 1,42 (LTM) |
| FCF − Rückkäufe | −105,1 | −211,7 | −83,6 | 6,7 | −148,1 | – |

- **Einordnung:** Ende GJ 2026 „gut“, heute „sehr stark“, aber mit geliehenem Geld. Kurzfristige Finanzschulden gibt es nicht. 72 % der kurzfristigen Verbindlichkeiten sind Vorauszahlungen, die durch Leistung beglichen werden.
- **Fremdfinanzierungsbedarf:** FCF GJ 2022–2026 kumuliert −341,8, dazu 670,9 für Zukäufe und 200,0 Rückkäufe. Bezahlt wurde das aus dem Börsengang; neue Vorhaben (Rückkaufprogramm 300, Beteiligungen) werden faktisch aus der Wandelanleihe finanziert _(Einschätzung)_.
- **Stresstest:** Das EBIT ist bereits negativ. Ein um 30 % bzw. 50 % höherer Verlust entspräche −417,7 bzw. −482,0. Würde die Anleihe zu 6,5 % refinanziert, kämen rund 93 Zinsen pro Jahr dazu, mehr als das Doppelte des LTM-FCF von 43,1. Hypothetische Rechnung.

### 12. Buchwert je Aktie
- 6,10 (GJ 2022) → 4,25 USD (GJ 2026), **−8,6 % p. a.**, ohne Dividenden. Frühere Jahre sind wegen des negativen Eigenkapitals nicht vergleichbar.
- **Wenig aussagekräftig:** kapitalarme Softwarefirma, Goodwill 912,7 von 1.437,1 Eigenkapital. Das Eigenkapital stammt aus dem Börsengang und SBC-Gutschriften, nicht aus Gewinnen. Der sinkende Wert zeigt dennoch, dass Verluste je Aktie Substanz kosteten.

### 13. Geschäftsmodell
- **Modell:** Software im Abo schützt Geräte, Cloud-Systeme und Benutzerkonten vor Angriffen, meist je Gerät abgerechnet, Laufzeit ein bis drei Jahre. Verkauf fast ausschließlich über Partner.
- **Moat laut Datei „schmal“**, eher als Obergrenze _(Einschätzung)_: Wechselkosten und Technologie mittel; Marke, Netzwerk- und Skaleneffekte schwach. Branche „Frühphase“.
- **Passt zu den Zahlen:** Bruttomarge über 70 %, Wachstum über 20 % und Kundenvorauszahlungen stützen einen gewissen Schutz.
- **Spannung:** ROIC −46 %, Vertriebskosten von 52 % des Umsatzes, nicht mehr bezifferte NRR und sinkende Bruttomarge **belegen keinen Burggraben**. Auch „schmal“ ist durch die Finanzzahlen nicht bestätigt.
- **Hohe Risiken laut Datei:** Wettbewerb (u. a. Microsoft, CrowdStrike, Palo Alto Networks), Technologie/KI, fehlende Profitabilität, Abhängigkeit von Vertriebspartnern.

### 14. Innerer Wert
- **Nicht belastbar bestimmbar.** Die Owner Earnings sind in 7 von 7 Jahren negativ (3-Jahres-Schnitt −261,7), und die Branche ist als Frühphase eingestuft. Beides führt in der Dashboard-Prüfung zu **„KAUM BEWERTBAR“**: kein Wert, keine Sicherheitsmarge, kein Reverse DCF.
- **Hypothetische Szenarien** (`_bewertung.json`): Wachstum einer **noch nicht vorhandenen** positiven Basis über sieben Jahre, danach ewig. Zusätzlich zeigt die Datei, welche Owner-Earnings-Marge nach SBC und Steuern **sofort** nötig wäre, damit die Rechnung den Kurs von 39,41 USD ergibt (Abzinsung 7,06 % = US-Treasury 5,06 % + 2 Punkte; nachgerechnet und bestätigt):

| Szenario (hypothetisch) | Wachstum Start → Ende | Nötige Marge, 7 Jahre | Nötige Marge, 10 Jahre |
|---|---|---:|---:|
| Pessimistisch | 5 % → 1 % | 62,5 % | 59,8 % |
| Basis | 15 % → 2,5 % | 35,8 % | 30,9 % |
| Optimistisch | 19 % → 3 % | 28,6 % | 23,6 % |
| **Tatsächlich GJ 2026** | | **−23,9 %** | |

- **Lesart:** Das sind **keine inneren Werte und keine Prognosen**. Die Tabelle zeigt nur, dass der Kurs eine Ertragskraft voraussetzt, die bisher nicht belegt ist. Mit gesperrten und noch nicht zugeteilten Aktien (+45,4 Mio.) wären die Margen höher (70,8 / 40,5 / 32,4 %). Zum Vergleich: Das undatierte Managementziel von 20 % und mehr zählt ohne SBC.
- „Trotzdem rechnen“ im Dashboard nicht verwenden: Es ließe Verluste wachsen, sodass das optimistische Szenario den schlechtesten Wert ergäbe.

---

## Stärken
- **Wachstum:** Umsatz in jedem Jahr gestiegen, zuletzt +21,5 % (Q3 GJ 2027); ARR 1.276,1.
- **Kostenhebel:** EBIT-Marge −130,5 % (GJ 2022) → −32,1 % (GJ 2026) → −13,1 % (Q3 GJ 2027).
- **Wiederkehrender Umsatz:** Abos mit ein bis drei Jahren Laufzeit, zugesagter Umsatz 2,2 Mrd.; kein Endkunde ab 10 %.
- **Kapitalarm im Betrieb:** Capex 2,5 % vom Umsatz, Invested Capital ohne Goodwill negativ.
- **Liquidität:** 1.637,2 Cash und kurzfristige Anlagen, keine Finanzschuld vor 2031 fällig, 0 % Kupon.
- **OCF und FCF seit GJ 2025 positiv** (vor SBC-Kosten).

## Risiken
- **Keine Ertragskraft:** Owner Earnings −239,2, noch nie ein Jahresgewinn.
- **Verwässerung:** SBC 29,7 % vom Umsatz, dazu bis zu 46,1 Mio. Aktien aus der Wandelanleihe und 43,4 Mio. RSU/PSU.
- **Gedrehte Bilanz:** Bereinigtes Nettocash nur noch rund 39; eine einzige Fälligkeit über 1.437,5 im Jahr 2031.
- **Druck auf die Bruttomarge:** 72,2 % nach 74,7 % in neun Monaten.
- **Wettbewerb:** Größere Anbieter können bündeln und Preise drücken.
- **Klumpen:** zwei Partner mit 30 % des Umsatzes, Abhängigkeit von AWS, neue Partnerzusagen weit in der Zukunft.
- **Zukäufe:** Goodwill 912,7 ohne belegte Rendite, Wertminderungsrisiko.
- **Management:** schwache Treffsicherheit beim Umsatz, Anreize ohne SBC, ROIC und FCF, häufige CFO-Wechsel.

## Widersprüche und Auffälligkeiten in den Dateien
1. **Rückgangsjahre falsch gezählt:** `SENTINELONE_wachstum.csv` und `_umsatz_vs_ebit.md/.csv` zählen negative Prozentwerte. Bei Verlusten bedeutet „−13 %“ aber einen **kleineren** Verlust. Richtig gezählt: EBIT 3 (GJ 2021–2023, nicht 2024–2026), Nettogewinn 4 statt 2, FCF 3 statt 2, EPS 2 statt 4.
2. **Text in `_umsatz_vs_ebit.md`:** „der CAGR ist dadurch stark überzeichnet“ passt nicht, denn ein EBIT-CAGR wurde gar nicht berechnet.
3. **Nettocash 628,7 / 199,7 / 39,4:** drei Werte je nach Datei. Kein Rechenfehler, sondern unterschiedlicher Stichtag und Abzug der ITA-Schuld. Maßgeblich ist hier 39,4. Das Dashboard arbeitet noch mit dem Stand vom 31.1.2026.
4. **PingSafe-Barteil:** 59,2 (`_kapital_notizen.md`) gegen 56,8 (`_akquisitionen.csv`). Beides steht im 10-K (AR_2026 S. 103–104); die Differenz entspricht dem Einbehalt von 2,45.
5. **ROIC:** Steuersatz 0 bei SentinelOne, aber 21 % (SNDK) und rund 28,9 % (PANW) in deren Verlustjahren. Die Dashboards sind an dieser Stelle nicht direkt vergleichbar.

## Fehlende Daten
- Circle-of-Competence-Antworten (`_kompetenz.json`) und eine eigene Konkurrenzdatei (`_konkurrenz.csv`); Marktanteile nennt der Bericht nicht.
- Eigene 10-K für GJ 2023 und GJ 2025 (Werte aus Vergleichsspalten); Bilanz zum 31.1.2020.
- Preis-/Mengen-Zerlegung, Ergebnis je Region oder Produkt, aktuelle NRR, Kundenverlustrate.
- Zinsaufwand GJ 2026 separat; Covenant-Grenzwerte, Zinssatz und Nutzung der Kreditlinie; Rating.
- Proxy 2026 nur teilweise: Aufteilung der CEO-Vergütung, Gewichte und Ziele der Kennzahlen, Stimmrechtsanteil, Verpfändungsstand.
- Kurse für mindestens fünf volle Geschäftsjahre (Börsengang erst Juni 2021).
- Directors' Dealings: nur zehn Meldungen gegen das Form 4 geprüft.

## Offene Fragen für die nächste Recherche
1. **Gewinn nach SBC:** Bleibt die EBIT-Marge von −13,1 % in Q4 GJ 2027 bestehen, und wann wird das GAAP-Ergebnis positiv? Gibt es ein Ziel für SBC in Prozent vom Umsatz?
2. **Bruttomarge:** Ist der Rückgang auf 72 % vorübergehend oder strukturell (Hosting, KI-Kosten)?
3. **Partnerzusagen:** Wie viel des Anstiegs der RPO auf 2,2 Mrd. stammt von wenigen Partnern, und warum sank zugleich die Deferred Revenue um 75,2?
4. **International:** Warum brach das Wachstum in Q3 GJ 2027 auf 7,5 % ein?
5. **Wandelanleihe:** Wofür wird der restliche Erlös verwendet, und wie hoch ist die Netto-Verwässerung nach Capped Calls?
6. **Beteiligungen:** Was ist Knight JV, und wer ist die private Firma hinter den Wandelanleihen?
7. **Auslagerung:** Welche Einsparung steht den 425,2 Mindestzahlung gegenüber?
8. **Zukäufe:** Umsatz- und Ergebnisbeitrag von Attivo, Observo und Prompt?

---

_Hinweis: Diese Auswertung ist eine Analysehilfe und keine Anlageberatung. Sie enthält keine Kauf- oder Verkaufsempfehlung. Eine Bewertung (Preis vs. innerer Wert) muss separat erfolgen und ist mit den vorliegenden Zahlen derzeit nicht belastbar möglich._
