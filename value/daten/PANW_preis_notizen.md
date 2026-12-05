# Palo Alto Networks (PANW) – Preissetzungsmacht: Notizen

Geschaeftsjahr endet am 31. Juli; Betraege in USD. Quellen: 10-Ks FY2018, FY2020, FY2022, FY2024 (Seitenbilder) und FY2026 samt Proxy. Fuer FY2023 und FY2025 liegt kein eigener 10-K vor; die Werte stammen aus den Vergleichsspalten der Folgeberichte.

## Einordnung
- PANW veroeffentlicht keine Preis-/Mengen-Bruecke, und Waehrungseffekte werden nicht beziffert, weil die Preise weltweit in USD festgelegt sind (PANW 2018 Annual Report & Proxy.pdf S. 105, gedr. S. 25). `_preis_volumen.csv` enthaelt deshalb nur das Umsatzwachstum je Umsatzart (Product, Subscription, Support). Die Felder `volumen` und `preis` bleiben in allen Jahren leer, `preis_berechnet` = nein. Die einzige bezifferte Komponente ist der Akquisitionsbeitrag in FY2026 (Portfolio +10,1 Pp.).
- Qualitative Preisangaben gibt es nur in den aelteren Berichten:
  - FY2017/FY2018: Der Preiseffekt war bei Produkten und bei Subscription & Support "not significant"; das Wachstum kam aus Menge und Nachfrage (PANW 2018 Annual Report & Proxy.pdf S. 130, gedr. S. 50).
  - FY2020: Der Produktumsatz sank um 2,9 % "due to product mix and pricing", obwohl die Stueckzahlen stiegen. Bei Subscription & Support war der Preiseffekt "not significant" (PANW 2020 Annual Report & Proxy.pdf S. 144-145, gedr. S. 53-54).
  - Ab dem 10-K FY2022 fehlen solche Saetze; begruendet wird nur noch mit "increased demand".
- Das Wachstum ist im Kern ein Volumen- und Cross-Selling-Wachstum: Bestehende und neue Kunden kaufen mehr Module. Belege fuer durchgesetzte Listenpreiserhoehungen finden sich in den Berichten nicht. Eine Ausnahme ist der Hinweis von 2026, Zoelle koennten "further" Preiserhoehungen bei Hardware noetig machen (PANW_PXY_2026 Combo_WO55_WR (Final) (1).pdf S. 208, gedr. S. 30). Er deutet auf fruehere Hardware-Preiserhoehungen hin, beziffert sie aber nicht.
- Hinweise auf Kundenbindung bzw. Nachfrage (keine Preis-Kennzahlen):
  - NGS ARR (Next-Generation Security Annualized Recurring Revenue, jaehrlich wiederkehrender Umsatz):
    - FY2020 651 Mio., FY2021 1.180 Mio., FY2022 1.893 Mio. USD (Palo Alto Networks 2022 Proxy and Annual Report_Combo_FINAL.pdf S. 8)
    - FY2023 2,95 Mrd., FY2024 4,22 Mrd. USD (PANW -- 2024 Annual Report and Proxy.pdf S. 10)
    - FY2025 5,58 Mrd., FY2026 9,10 Mrd. USD (PANW_PXY_2026 ... S. 14; S. 224, gedr. S. 46)
  - RPO (Remaining Performance Obligations, vertraglich gebundener kuenftiger Umsatz):
    - FY2020 4,3 Mrd. USD (PANW 2020 Annual Report & Proxy.pdf S. 175, gedr. S. 84)
    - FY2022 8,2 Mrd., FY2023 10,6 Mrd., FY2024 12,7 Mrd. USD (2024er Proxy S. 10; FY2022 auch Palo Alto Networks 2022 ... S. 210, gedr. S. 75-76)
    - FY2025 15,8 Mrd., FY2026 21,2 Mrd. USD (PANW_PXY_2026 ... S. 224 und S. 253, gedr. S. 75)
  - Endkunden: nur 2018 beziffert (>54.000; PANW 2018 ... S. 126, gedr. S. 46); spaeter nur "over 180 countries".
  - Das Netto-Kundenwachstum, Retention-/Churn-Raten und Durchschnittspreise je Kunde werden nicht berichtet.
- Bruttomarge (GAAP) als indirekter Preisindikator:
  - FY2016 73,2 %, FY2017 72,9 %, FY2018 71,6 % (PANW 2018 ... S. 132, gedr. S. 52)
  - FY2019 72,1 %, FY2020 70,7 % (PANW 2020 ... S. 146, gedr. S. 55)
  - FY2021 70,0 %, FY2022 68,8 % (Palo Alto Networks 2022 ... S. 186, gedr. S. 51-52)
  - FY2023 72,3 %, FY2024 74,3 % (PANW -- 2024 ... S. 219, gedr. S. 50)
  - FY2025 73,4 %, FY2026 70,4 % (PANW_PXY_2026 ... S. 229, gedr. S. 51)
  - Non-GAAP: FY2024 77,6 %, FY2025 76,4 %, FY2026 75,8 % (PANW Supplemental Financial Information Q4'26_vF.pdf S. 4)
  - Ueber zehn Jahre bleibt die Marge in einem Band von etwa 69-74 %. Das ist ein hohes Niveau und spricht fuer eine differenzierte Software. Ein Trend zu steigenden Margen, der auf wachsende Preissetzungsmacht hindeuten wuerde, ist aber nicht erkennbar. Die Schwankungen erklaert PANW mit Lieferkettenkosten, Mix, Cloud-Hosting und Akquisitionsabschreibungen, nicht mit Preisen.
- Platformization (seit H2 FY2024):
  - Nach dem ersten Halbjahr FY2024 hat PANW bewusst kurzfristige Ergebnisse geopfert, um die Plattform-Konsolidierung bei Kunden zu beschleunigen (PANW -- 2024 Annual Report and Proxy.pdf S. 5).
  - Das Billings-Wachstum fiel von 23,1 % auf 11,0 % (S. 214, gedr. S. 45). Billings werden seit FY2025 nicht mehr berichtet (S. 215, gedr. S. 46).
  - Die Berichte nennen keine konkreten Konditionen wie kostenlose Nutzungszeitraeume, Rabatte oder Gutschriften beim Wechsel. Der Rueckgang der Billings passt zu Zugestaendnissen an Kunden, ist aber kein Beleg dafuer (Einschaetzung).
  - Finanzierungsforderungen an Kunden (2-5 Jahre Laufzeit) machen Zahlungsziele zu einem weiteren Hebel: kurzfristig 592 Mio. und langfristig 944 Mio. USD per 31.07.2026 (PANW_PXY_2026 ... S. 241, gedr. S. 63 (Bilanz); S. 248, gedr. S. 70 und S. 257, gedr. S. 79 (Note 5)).
- Risikofaktoren (alle Jahre fast gleichlautend): Preisdruck durch Wettbewerber, Rabatte, Promotionen, Buendelung, Null-/Negativmargen und sinkende Preise ueber den Produktlebenszyklus. Neu seit 2026 sind Hyperscaler, die Sicherheitsfunktionen zu geringen oder ohne Zusatzkosten buendeln, KI-Modellanbieter als Konkurrenten und das Optimierungsverhalten von Kunden bei verbrauchsabhaengiger Abrechnung (PANW_PXY_2026 ... S. 199-202, gedr. S. 21-24).
- Gesamturteil (Einschaetzung): Die Preissetzungsmacht ist moderat und nicht direkt belegt.
  - Fuer PANW sprechen das stabile, hohe Bruttomargenniveau, das starke Wachstum bei Subscriptions, der steigende RPO und die geringe Kundenabwanderung, die sich implizit aus dem wiederkehrenden Umsatz ergibt.
  - Gegen PANW sprechen der Produktpreisrueckgang FY2020, Margeneinbussen bei Kostenschueben (FY2022 Lieferkette, FY2026 Speicher/Zoelle) und die Platformization-Strategie, die zunaechst kurzfristige Ergebnisse kostete.
  - Das Wachstum entsteht durch Menge, Cross-Selling und Akquisitionen, nicht durch Preiserhoehungen.

## Unterschiede zwischen Umsatzarten
- Product (Hardware-Firewalls und Software-Lizenzen) waechst deutlich schwaecher und schwankt staerker: FY2017 +5,7 %, FY2020 -2,9 %, FY2021 +5,3 %, FY2024 +1,6 %. Hier zeigt sich der einzige berichtete negative Preiseffekt (FY2020). Kostenschuebe druecken die Hardware-Marge: Die Produktmarge sank FY2022 von 72,5 % auf 66,6 % und FY2026 von 77,1 % auf 75,1 % (GAAP). Der Produktanteil am Umsatz fiel von 31,2 % (FY2020) auf 19,9 % (FY2026) (PANW 2020 ... S. 140, gedr. S. 49; PANW_PXY_2026 ... S. 226, gedr. S. 48).
- Subscription waechst stetig um 19-54 % p. a. Ein Preiseffekt wurde nur bis FY2020 explizit als "not significant" genannt.
- Support waechst langsamer (FY2025 +9,3 %, FY2024 +13,0 %). Er haengt an der installierten Hardware-Basis.
- Segmente im engeren Sinn berichtet PANW nicht (ein Segment). Daher gibt es keine Zerlegung nach Network/Cloud/SecOps. Die Teil-ARRs (Cloud >700 Mio., Cortex >900 Mio. USD, FY2024) stehen nur im Aktionaersbrief (PANW -- 2024 Annual Report and Proxy.pdf S. 3).

## Sondereffekte und Plausibilitaet
- FY2026: Umsatz +24,5 % = Portfolio +10,1 Pp. (932 Mio. USD Umsatz erworbener Firmen, v. a. CyberArk und Chronosphere) + organisch +14,4 %. Die Summe stimmt rechnerisch (10,1 + 14,4 = 24,5). Der organische Teil ist nicht in Menge und Preis zerlegt und steht deshalb weder in `volumen` noch in `preis` (Quelle: PANW_PXY_2026 ... S. 157 Proxy Appendix A; S. 261, gedr. S. 83). Der Akquisitionsanteil je Umsatzart (Product/Subscription/Support) ist nicht beziffert. Die Wachstumsraten der Umsatzarten 2026 enthalten deshalb Akquisitionseffekte.
- Alle anderen Jahre: Ausser `umsatz_veraenderung` ist keine Komponente bekannt. Die Plausibilitaetspruefung (Menge + Preis + Waehrung + Portfolio + Sonstiges = Umsatz) ist daher nicht anwendbar. Kleinere Uebernahmen (u. a. Demisto, Twistlock, Expanse, Bridgecrew, Talon, Dig) sind in keinem Bericht als Umsatzbeitrag beziffert.
- Die Prozentwerte FY2017-FY2024 sind die im Bericht ausgewiesenen Werte (eine Nachkommastelle). Die Werte FY2025/FY2026 sind aus Mio.-Betraegen berechnet, weil der 2026er-Bericht nur ganze Prozent ausweist. Abweichungen: FY2025 Subscription & Support 15,5 % berechnet vs. 16 % im Bericht; FY2026 Gesamtumsatz 24 % (S. 225) vs. 25 % (Geografie-Tabelle S. 228).
- FY2018: Der 2018er-Bericht basiert auf ASC 605 (Product 871,5 Mio. USD), der 2020er-Bericht auf ASC 606 bzw. mit Umgliederung (Product 879,8 Mio. USD). Die Wachstumsrate FY2018 stammt aus dem 2018er-Bericht, weil der neuere Bericht keinen Vorjahresvergleich zu FY2017 enthaelt.
- Die NGS-ARR-Definition wurde erweitert. Bis FY2024 umfasste sie Prisma, Cortex inkl. VM-Series und bestimmte Cloud-Services. Im 2026er-Bericht zaehlen alle Produkte, Subscriptions und Support-Angebote ohne Hardware, Legacy-Attached-Subscriptions, Support und Professional Services dazu (PANW_PXY_2026 ... S. 225, gedr. S. 47). Die Reihe ist daher nur eingeschraenkt vergleichbar. Der Sprung FY2026 (+63 %) enthaelt ausserdem CyberArk; fuer die Verguetung (PSU) wird CyberArk herausgerechnet (S. 87 ff. Proxy).
- Inflation bzw. Kostenschuebe: In FY2022 und FY2026 fielen die Hardware-Margen. PANW konnte die hoeheren Komponentenkosten also nicht sofort voll weitergeben. In FY2024 erholte sich die Produktmarge auf 78,3 %, als die Lieferkettenkosten nachliessen (PANW -- 2024 ... S. 219, gedr. S. 50).
