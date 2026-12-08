# Bauplan für Marktblick-Research-Berichte

Vorbild sind die Research-Reports aus dem Winston-Research-Tab: ein Thema, 3–6 Firmen und 2–4 ETFs,
für Einsteiger verständlich, jede Zahl mit Quelle. Übernommen wird nur der **Aufbau**, nie Texte,
Logos, Namen oder Werbung anderer Anbieter. Der Bericht erscheint als „Marktblick Research“.

## Feste Regeln

1. **Sprache:** Deutsch, Schweizer Schreibweise (ss statt ß). Kurze Sätze. Fachwörter beim ersten Auftreten
   in Klammern erklären, z. B. „Bruttomarge (wie viel vom Umsatz nach den Herstellkosten übrig bleibt)“.
2. **Aktualität:** Firmenzahlen nur aus Quartals- und Jahresberichten, Earnings Calls und Medienmitteilungen
   der **letzten 3 Monate** vor dem Berichtsdatum. Ältere Zahlen nur als Vergleich und als solche bezeichnet.
3. **Zahlen-Vorrang:** Zahlen aus `daten.md` (Marktblick: SEC-Daten und deine Value-Regeln) gehen vor
   Web-Zahlen. Widersprechen sich Quellen, beide nennen oder die offizielle Firmenquelle nehmen und im
   Kapitel „Grenzen dieser Analyse“ erwähnen.
4. **Keine erfundenen Zahlen.** Was nicht belegt ist, kommt nicht hinein. Fehlt eine wichtige Zahl,
   wird die Lücke offen genannt („in den Quellen nicht verfügbar“).
5. **Quellen:** Jede Zahl muss sich einer Quelle im Kapitel „Quellen“ zuordnen lassen. Unter jeder Tabelle
   eine Quellenzeile (`:::quelle`).
6. **Keine Kursziele, keine Kauf-/Verkaufsempfehlungen.** Erlaubt: Einordnung, Vergleich, Szenarien,
   Entscheidungshilfen („für wen passt was“).
7. **„Was heisst das?“:** Jede wichtige Feststellung bekommt einen Satz, warum sie für Anleger zählt.
8. **Einsteiger-Vergleiche:** pro Bericht 2–4 einfache Bilder aus dem Alltag (z. B. „Burggraben wie
   die Mauer um eine Burg“), nicht mehr.
9. **Länge:** 10–25 Seiten PDF, je nach Thema. Lieber weniger Firmen gründlich als viele oberflächlich.

## Prüfschema für jede Firma (deine fünf Säulen)

Für jede Firma dieselben Fragen in dieser Reihenfolge, mit den Schwellen aus deinem `value-analyst`
(`.claude/agents/value-analyst.md`):

1. **Wachstum:** Wächst der Umsatz und der Gewinn je Aktie beständig? (Quartal ggü. Vorjahr, mehrjähriger CAGR aus `daten.md`)
2. **Qualität:** Wird der Gewinn zu Cash? (Free Cashflow / Nettogewinn, Bruttomarge, operative Marge)
3. **Rendite:** Wie gut verzinst sich das eingesetzte Kapital? (ROIC nach deiner Methode, Eigenkapitalrendite)
4. **Bilanz:** Wie sicher ist die Firma? (Nettoschulden/EBITDA, Zinsdeckung, Jahre zur Schuldentilgung)
5. **Preis:** Was kostet das? (Owner-Earnings-Rendite, FCF-Rendite, KGV, KBV – nur einordnen, kein Kursziel)

Danach: **Burggraben** (Kostenvorteil, Grösse, Wechselkosten, Netzwerkeffekte, Marken/Patente/Lizenzen)
und **Management** (Gründer/CEO beteiligt? Kapitalallokation). Dazu die Marktblick-Infos aus `daten.md`:
Value-Punktzahl, Insider-Käufe/-Verkäufe der letzten 90 Tage, nächste Earnings.

## Aufbau (Kapitel in dieser Reihenfolge)

Kopf der Datei (zwischen `---`):

```
---
titel: Gold und Silber 2026
untertitel: Warum Edelmetalle steigen – und welche Minen davon profitieren
sektor: Rohstoffe · Edelmetalle
datum: 2026-12-07
datenstand: 6. Dezember 2026
aktien: NEM, AEM, WPM
etfs: GLD, GDX, SIL
beschreibung: Ein bis zwei Sätze für die Karte im Research-Tab.
---
```

1. `:::bottomline` – Kernaussage in 1–2 Absätzen (wird automatisch auf die erste Seite gesetzt)
2. `## Das Wichtigste in Kürze` – 5–10 nummerierte Erkenntnisse, jede mit **Was heisst das?**
3. `## Das Thema einfach erklärt` – Grundlagen für Einsteiger, warum das Thema jetzt wichtig ist
4. `## Ausgangslage` – was in den letzten 3 Monaten passiert ist (Zahlen, Zeitachse, Treiber)
5. `## <Firma> (<TICKER>)` – je Firma ein Kapitel: Geschäftsmodell in 3 Sätzen, `:::kpi`-Kacheln,
   Quartalszahlen-Tabelle, die fünf Säulen, Burggraben, `:::fazit`
6. `## Vergleich` – eine grosse Tabelle aller Firmen nach den fünf Säulen, dann die Marktblick-Scorecard
   (✔ erfüllt / ~ teilweise / ✗ nicht erfüllt)
7. `## Risiken` und `## Chancen` – je 4–8 Punkte, konkret mit Zahlen
8. `## Szenarien` – Bull, Base, Bear in je einem Absatz, plus welche Kennzahlen man beobachten sollte
9. `## ETF-Alternativen` – Tabelle (Gebühr, Grösse, Ausrichtung, grösste Positionen), für wen welcher passt;
   wenn möglich auch ein in der Schweiz handelbarer (UCITS-)ETF
10. `## Entscheidungshilfe` – „Wenn dir … wichtig ist, schau dir … an“, ohne Kaufempfehlung
11. `## Grenzen dieser Analyse` – Datenlücken, widersprüchliche Quellen, was nicht geprüft wurde
12. `## Quellen` – nummerierte Liste: Titel, Herausgeber, Datum, Link

## Bausteine im Markdown

| Baustein | Schreibweise |
|---|---|
| Kapitel (wird nummeriert) | `## Titel` |
| Unterkapitel | `### Titel` |
| Fett / kursiv | `**fett**`, `*kursiv*` |
| Tabelle | normale Markdown-Tabelle (Spalten mit senkrechtem Strich getrennt) |
| Quelle unter Tabelle | `:::quelle` … `:::` |
| Kennzahl-Kacheln (max. 5) | `:::kpi`, dann je Zeile Wert, senkrechter Strich, Beschriftung (siehe Beispiel unten), dann `:::` |
| Fazit-Kasten (dunkel) | `:::fazit` … `:::` |
| Hinweis-Kasten | `:::hinweis` … `:::` |
| Zitat | `> Text` |
| Bild (z. B. Chart) | `![Beschriftung](chart.png)` – Pfad relativ zum Berichtsordner |
| Seitenumbruch | `\newpage` |

Zahlenformat: Tausender mit Apostroph (1'250), Dezimalkomma bei Prozent (12,5 %), Beträge
„81,6 Mrd. $“ oder „USD 81,6 Mrd.“ einheitlich innerhalb eines Berichts.

Beispiel Kennzahl-Kacheln:

```
:::kpi
81,6 Mrd. $ | Umsatz Q1 FY27
+85 % | Wachstum ggü. Vorjahr
75,0 % | Bruttomarge
:::
```
