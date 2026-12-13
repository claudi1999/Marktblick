# SNDK – Preissetzungsmacht (Notizen)

## Datenbasis
- Sandisk zerlegt die Umsatzveraenderung in Exabytes verkauft (Menge) und ASP bzw. Umsatz je Gigabyte (Preis), je Konzern und Endmarkt (SNDK_AR_2025 S. 51, SNDK_AR_2026 S. 48, 10-Qs). Waehrungs- und Portfolioeffekte werden nicht genannt.
- Ganze Geschaeftsjahre mit Zahlen: GJ 2025 (Konzern + 3 Endmaerkte). GJ 2026: nur Umsatz Konzern (+175 %) und Datacenter/Edge-Preis; Menge Konzern nur verbal "mid-teens percent", Consumer ganz verbal ("mid-teens" Mengenminus, "low-fifties" Preisplus) -> nicht als Zahl erfasst (SNDK_AR_2026 S. 48). GJ 2024 und frueher: keine Zerlegung in den vorliegenden Berichten.
- Quartale (3 Monate vs. Vorjahresquartal) als eigene Ebenen erfasst: Q2 GJ 2026 (Datei SNDK_Q1_2026 S. 39), Q3 GJ 2026 (SNDK_Q2_2026 S. 43), Q1 GJ 2027 (SNDK_Q3_2026 S. 36). Achtung: Dateinamen der 10-Qs entsprechen nicht den Geschaeftsquartalen (GJ endet Ende Juni/Anfang Juli). Q1 GJ 2026 liegt nicht vor.
- Endmaerkte wurden mit dem 10-K 2026 umbenannt: Cloud -> Datacenter, Client -> Edge; die Umsaetze 2025 sind identisch (960 bzw. 4.127 Mio. USD, SNDK_AR_2025 S. 50 vs. SNDK_AR_2026 S. 47), daher einheitliche Namen.
- Ab GJ 2026 meist Naeherungsangaben ("almost", "more than"); eingetragen als genannte Grenze und in der Quelle markiert.

## Plausibilitaet
- Menge und Preis wirken multiplikativ: (1 + Menge) x (1 + Preis) - 1 = Umsatz. Bei kleinen Raten passt die Summe (GJ 2025 Konzern 6 + 4 = 10, Edge -7 + 8 = 1, Consumer 6 - 7 = -1 vs. 0: alle innerhalb ± 1 Pp.).
- Bei den grossen Raten ab 2026 klafft die additive Summe weit auseinander (z. B. Datacenter GJ 2026: 120 + 150 = 270 vs. 437; Q1 GJ 2027: 330 + 320 = 650 vs. 1.685). Multiplikativ passt es (2,2 x 2,5 = 5,5 -> +450 % vs. +437 %; 4,3 x 4,2 -> +1.706 % vs. +1.685 %); Rest = Rundung/"almost". Sonstiges bewusst leer gelassen, kein Kreuzeffekt erfunden.
- Kleinere Rest-Abweichungen auch multiplikativ in Q2 GJ 2026 (Konzern 1,22 x 1,36 -> +66 % vs. +61 %; Edge +71 % vs. +63 %), vermutlich Mix/Rundung, im Bericht nicht erklaert.
- Konzern Q1 GJ 2027: nur Umsatz (+378 %) und Menge (knapp +10 %) genannt -> preis_berechnet = ja. Das Dashboard rechnet additiv (ca. 368 %), richtig waere multiplikativ ca. 335 % (4,78 / 1,10). Wert also mit Vorsicht lesen.
- Konzern GJ 2026 hat keinen Preiswert; der Dashboard-Durchschnitt des Preiseffekts beruht daher nur auf GJ 2025 (+4 %).

## Einordnung
- Sandisk ist ein klassischer Preisnehmer im NAND-Zyklus: Die Preise folgen Angebot/Nachfrage der Branche, nicht der eigenen Marke. Der Bericht selbst nennt austauschbare Produkte, historisch fallende ASPs, Ueberkapazitaeten und aggressive Wettbewerber (SNDK_AR_2025 S. 22, SNDK_AR_2026 S. 19-21).
- GJ 2025: leichte Erholung (+4 % ASP), aber Consumer mit -7 % ASP "due to pricing pressure", dazu Produktionsdrosselung und 75 Mio. USD Unterauslastungskosten (SNDK_AR_2025 S. 49, 51).
- GJ 2026 bis Q1 GJ 2027: extremer Preisaufschwung durch KI-Nachfrage (Umsatz je GB +150 % bis +450 %), selbst bei sinkender Menge (Edge, Consumer) steigen Umsatz und Marge. Bruttomarge von 30 % (2025) auf 71 % (2026, berechnet aus daten/SNDK.csv) bzw. +4.100 Basispunkte (SNDK_AR_2026 S. 48). Rabatt-/Preisschutzprogramme fielen von 19 % auf 11 % bzw. 9 % der Bruttoumsaetze (SNDK_AR_2026 S. 48, SNDK_Q3_2026 S. 36).
- Das ist zyklische Knappheitsmacht, keine dauerhafte Preissetzungsmacht: Der ASP-Anstieg kommt laut Bericht von "favorable pricing conditions in the industry" (SNDK_Q1_2026 S. 39, SNDK_Q2_2026 S. 43). Keine Rohstoff-Kostenweitergabe – die Preise stiegen viel staerker als die Kosten je GB, daher massive Margenausweitung.
- Segmente: Datacenter waechst ueber Menge und Preis; Edge vor allem ueber Preis; Consumer verliert stark an Menge (Q1 GJ 2027: Exabytes mehr als -70 %, Umsatz -39 %), weil Sandisk die knappe Ware strategisch zu Datacenter/Edge umleitet (SNDK_Q3_2026 S. 33, 36). Consumer war schon 2025 das preisschwaechste Segment.
- Strukturelle Gegenbewegung: Langfristvertraege (NBMs) mit festen/variablen Preiskomponenten und Garantien sollen die Zyklik daempfen (SNDK_AR_2026 S. 46), binden aber Volumen und begrenzen die Nutzung kuenftiger Preisspitzen (SNDK_AR_2026 S. 24). Ob die Preise im naechsten Abschwung gehalten werden, belegen die Berichte noch nicht.
- Einschaetzung: Die Dashboard-Pruefliste wird wegen der aktuellen Hochkonjunktur positiv ausfallen; fuer eine Value-Betrachtung sollte die Preissetzungsmacht ueber einen ganzen Zyklus (inkl. 2023/2024 mit Abschreibungen wegen fallender Marktpreise, SNDK_AR_2026 S. 20) beurteilt werden.
