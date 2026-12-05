# Value-Agenten für VS Code

Geschäftsberichte als PDF ablegen → Agenten extrahieren die Zahlen →
Charts zu Umsatz-, Gewinn- und Free-Cashflow-Wachstum über 7–10 Jahre.

## Einmalig einrichten

```bash
# 1. Ordner in VS Code öffnen, dann im Terminal:
pip install -r requirements.txt

# 2. Test mit Beispieldaten
python scripts/charts.py BEISPIEL
# -> charts/BEISPIEL_fundamentaldaten.png
```

## Benutzung

1. PDFs in `berichte/` legen, z. B. `NESN_AR_2016.pdf` … `NESN_AR_2025.pdf`
   (ein Bericht enthält meist 2–3 Jahre, also reichen oft 4–5 Berichte für 10 Jahre).
2. Im Terminal `claude` starten (oder Claude-Code-Panel in VS Code öffnen).
3. Eingeben:

```
/analyse NESN
```

Das macht alles in einem Durchgang. Einzelschritte gehen auch:

```
> Nutze den bericht-extraktor für NESN
> Führe python scripts/charts.py NESN aus
> Nutze den value-analyst für NESN
```

## Ergebnisse
- `daten/NESN.csv` – alle Jahreszahlen mit Quellenangabe (Seite im Bericht)
- `charts/NESN_fundamentaldaten.png` – 6 Charts: Umsatz, Nettogewinn, FCF, EPS, Wachstumsindex, Margen
- `charts/NESN_wachstum.csv` – CAGR, Ø Wachstum, Jahre mit Rückgang
- `charts/NESN_analyse.md` – Value-Einschätzung

## Hinweise
- Gescannte PDFs (Bilder statt Text) brauchen OCR – das Skript warnt dann.
- Zahlen stichprobenartig mit dem Bericht vergleichen; die Spalte `quelle` zeigt die Seite.
- Keine Anlageberatung.
