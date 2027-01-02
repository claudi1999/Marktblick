# SentinelOne – ROIC-Notizen (Bilanzen GJ2021–GJ2026, Stichtag 31. Januar, USD Mio.; Seiten = PDF-Seiten)

## Wichtige Entscheidungen
- Steuerquote 0 %: In `_steuern.csv` steht bei `erwartete_steuerquote` bewusst 0 statt des gesetzlichen US-Satzes von 21 % (AR_2026 S. 119). Alle Jahre haben Verlust, und die US-Verlustvortraege sind voll wertberichtigt (AR_2026 S. 120). Mit 21 % saehe der ROIC durch einen unterstellten Steuervorteil zu gut aus (GJ2026: -36,5 % statt -46,2 %). Sobald SentinelOne Gewinne macht, muss der Satz neu gesetzt werden.
- Deferred Revenue (GJ2026 zusammen 633,1) ist operativ: Vorauszahlungen der Kunden. Aktivierte Vertragskosten (160,6) sind ebenfalls operativ, weil ihre Amortisation im EBIT steckt.
- Cash, Wertpapiere, strategische Beteiligungen und restricted cash sind nicht operativ. Ihre Ertraege stehen unterhalb des EBIT.
- Leasing: Nutzungsrechte operativ, Leasingverbindlichkeiten nicht operativ (Finanzierung).
- Israel-Steuerschuld (ITA) GJ2026: 184,8 (40,9 kurz-, 144,0 langfristig, AR_2026 S. 110) ist nicht operativ, weil es Ertragsteuern sind.
- Attivo-Escrow GJ2023/GJ2024: Der Bericht nennt die Verbindlichkeit nicht als Betrag. Angesetzt sind 61,3 in Hoehe des kurzfristigen restricted cash, das vor allem dafuer gehalten wird (AR_2024 S. 85, 101). Als operative Schuld gezaehlt, waere der ROIC GJ2024 rund -86 % statt -75 %.
- Aktive latente Steuern GJ2025 (1,5) und GJ2026 (13,9) sind aus dem Steueranhang abgeleitet (AR_2026 S. 110, 120); der Ausweis in Other assets ist angenommen.
- GJ2021: Vorzugsaktien (621,1) sind `eigenkapital`. Der Fehlbetrag (320,5) steht auf der Aktivseite, daher zeigt das Skript 841,1 statt der Bilanzsumme 520,6.

## Sondereffekte
- GJ2021/GJ2022: Das durchschnittliche Invested Capital ist negativ, ein ROIC ist nicht sinnvoll. Ohne Goodwill ist es in allen Jahren negativ (GJ2026: -71,0 am Stichtag).
- GJ2023: Attivo (Goodwill 432,1, AR_2024 S. 107) hebt das Invested Capital von 1,4 auf 521,5. Der Durchschnitt ist dadurch klein und der ROIC von -154 % kaum aussagekraeftig. Steuerertrag durch einmalige Aufloesung der Wertberichtigung (9,7, AR_2024 S. 82).
- GJ2022 Scalyr (Goodwill 108,2); GJ2025 PingSafe (72,9) und Stride (7,3); GJ2026 Observo (151,8) und Prompt (131,3), Kaufpreisaufteilung noch vorlaeufig (AR_2026 S. 101). Beide zaehlen nur anteilig zum GJ2026-Ergebnis.
- GJ2026: Steueraufwand 171,0 trotz Verlust, vor allem durch die Einigung mit der ITA (180,9, AR_2026 S. 77). Im NOPAT nicht enthalten.
- EBIT enthaelt Aktienverguetung (GJ2026: 297,6, AR_2026 S. 90) und Restrukturierung (GJ2024: 6,7; GJ2026: 12,3).
