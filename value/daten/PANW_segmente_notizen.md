## Schwache Segmente
- PANW hat nur EIN berichtspflichtiges Segment; der CODM steuert über das Konzern-Nettoergebnis, ein Segment-EBIT gibt es nicht (PANW_PXY_2026 S. 281, gedr. 103). Beurteilung daher nur über Bruttomarge je Umsatzart (PANW_segmente_bruttomarge.csv).
- Subscription and support: Bruttomarge sank von 73.4 % (GJ 2024) über 72.5 % (2025) auf 69.2 % (2026); Gründe laut Management: höhere Abschreibungen auf erworbene immaterielle Werte (CyberArk, Chronosphere) und steigende Cloud-Hosting-Kosten (PANW_PXY_2026 S. 228-229).
- Product: Marge 78.3 % (2024) -> 77.1 % (2025) -> 75.1 % (2026); niedrigere Hardware-Margen, Lieferkettenprobleme, mehr Abschreibungen, teils ausgeglichen durch CyberArk-Softwarelizenzen (PANW_PXY_2026 S. 229). Schon GJ 2022 fiel die Product-Marge auf 66.6 % (2021: 72.5 %) wegen Lieferkettenkosten (Palo Alto 2022 Report S. 186).
- Hardware-Umsatz zyklisch: GJ 2020 Product -2.9 % (Produktmix, Preise; PANW 2020 Report S. 144); GJ 2024 nur +1.6 %, weil Nachfrage nach der alten Hardware-Generation sank (PANW 2024 Report S. 217).
- Zukäufe belasten GJ 2026: CyberArk + Chronosphere brachten 930 Mio. Umsatz, aber -797 Mio. operatives Ergebnis (PANW_PXY_2026 S. 261, gedr. 83). Konzern-EBIT sank von 1'243 auf 695 Mio.; G&A +103 % u. a. durch beschleunigte Aktienvergütung, Abfindungen, Akquisitionskosten (S. 226, S. 230).

## Starke Segmente
- Subscription and support ist der Wachstumsträger: 707.7 Mio. (GJ 2016) -> 9'200 Mio. (2026), Anteil am Umsatz 51 % -> 80 % (PANW 2018 Report S. 181; PANW_PXY_2026 S. 253). Subscription allein 357 -> 6'239 Mio.
- GJ 2026 (inkl. Zukäufe): Subscription +25 %, Support +21 %, getrieben von Nachfrage plus CyberArk/Chronosphere (PANW_PXY_2026 S. 227). Organischer Umsatz 10'548 Mio. ohne 932 Mio. aus Zukäufen (Proxy 2026 S. 157).
- NGS ARR (Plattform-/Next-Gen-Geschäft, keine GAAP-Größe): 0.65 Mrd. (GJ 2020), 1.18 (2021), 1.89 (2022), 2.95 (2023), 4.22 (2024), 5.58 (2025), 9.10 Mrd. (2026; ohne CyberArk 7.69) (Palo Alto 2022 Report S. 8; PANW 2024 Report S. 10; PANW_PXY_2026 S. 3, S. 92). Ziel 20 Mrd. bis GJ 2030 (S. 3).
- Product-Marge erholte sich nach der Lieferkettenphase: 66.6 % (2022) -> 73.5 % (2023) -> 78.3 % (2024) durch mehr Software und Entspannung der Lieferketten (PANW 2024 Report S. 219).
- Regionen wachsen gleichmäßig: GJ 2026 Americas +24 %, EMEA +27 %, APAC +25 % (PANW_PXY_2026 S. 228); USA 62 % des Umsatzes (7'108 von 11'480 Mio., S. 253).

## Hinweise
- Die "Segmente" in PANW_segmente.csv sind Umsatzarten (Product / Subscription and support), keine Geschäftssegmente; ebit leer. Feinere Aufteilung (Subscription, Support, Regionen USA/Other Americas/EMEA/APAC) in PANW_segmente_umsatzaufteilung.csv (art = umsatzart bzw. region; nicht mit der Hauptdatei addieren).
- Bruttomarge vor allen Opex; Vertrieb (34 %), F&E (22 %) und G&A (8 %) vom Umsatz werden nicht nach Umsatzart verteilt (PANW_PXY_2026 S. 226).
- GJ 2016/2017 nach ASC 605 (PANW 2018 Report S. 132, S. 181); nach ASC 606 wäre GJ 2017 Umsatz 1'755.1 statt 1'761.6 Mio. (S. 160). Ab GJ 2018 ASC 606 (PANW 2020 Report S. 175).
- GJ 2020: Regionszuordnung im 10-K 2022 geändert (Americas 2'318.0 statt 2'327.9 Mio.); verwendet ist die neuere Zahl.
- GJ 2024 aus dem 10-K 2026 (ganze Mio., z. B. Umsatz 8'027 statt 8'027.5). Ab GJ 2026 enthalten CyberArk (ab 11.02.2026, ca. 6 % des Konzernumsatzes; S. 283) und Chronosphere (Jan. 2026).
- Kontrolle: Product + Subscription and support = berichteter Konzernumsatz in allen Jahren 2016-2026 (Abweichung 0); Regionen summieren sich ebenfalls zum Umsatz (Rundung <= 1 Mio.). daten/PANW.csv existiert noch nicht, daher kein Abgleich mit der Hauptdatei.
