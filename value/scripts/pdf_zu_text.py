"""
Wandelt alle PDF-Berichte in berichte/ in Textdateien in text/ um,
damit die Agenten sie lesen koennen.

Aufruf:  python scripts/pdf_zu_text.py
         python scripts/pdf_zu_text.py berichte/AAPL_10K_2024.pdf   (nur eine Datei)
"""
import sys
from pathlib import Path

import pdfplumber

ROOT = Path(__file__).resolve().parent.parent
BERICHTE = ROOT / "berichte"
TEXT = ROOT / "text"


def konvertiere(pdf_pfad: Path) -> Path:
    ziel = TEXT / (pdf_pfad.stem + ".txt")
    if ziel.exists() and ziel.stat().st_mtime > pdf_pfad.stat().st_mtime:
        print(f"  uebersprungen (schon aktuell): {ziel.name}")
        return ziel

    teile = []
    with pdfplumber.open(pdf_pfad) as pdf:
        for nr, seite in enumerate(pdf.pages, start=1):
            text = seite.extract_text() or ""
            teile.append(f"\n\n===== SEITE {nr} =====\n{text}")
            # Tabellen zusaetzlich als Pipe-getrennte Zeilen ausgeben,
            # damit Zahlenspalten sauber lesbar bleiben
            for t_nr, tabelle in enumerate(seite.extract_tables(), start=1):
                teile.append(f"\n--- Tabelle {nr}.{t_nr} ---")
                for zeile in tabelle:
                    teile.append(" | ".join((zelle or "").strip() for zelle in zeile))

        seiten = len(pdf.pages)

    inhalt = "\n".join(teile)
    if len(inhalt.strip()) < 200:
        print(f"  WARNUNG: {pdf_pfad.name} enthaelt kaum Text "
              f"(evtl. gescanntes PDF -> OCR noetig)")
    ziel.write_text(inhalt, encoding="utf-8")
    print(f"  {pdf_pfad.name} -> text/{ziel.name}  ({seiten} Seiten)")
    return ziel


def main():
    TEXT.mkdir(exist_ok=True)
    dateien = [Path(a) for a in sys.argv[1:]] or sorted(BERICHTE.glob("*.pdf"))
    if not dateien:
        print("Keine PDFs gefunden. Lege deine Geschaeftsberichte in den Ordner 'berichte/'.")
        return
    print(f"Konvertiere {len(dateien)} PDF(s) ...")
    for pdf in dateien:
        try:
            konvertiere(pdf)
        except Exception as fehler:
            print(f"  FEHLER bei {pdf.name}: {fehler}")


if __name__ == "__main__":
    main()
