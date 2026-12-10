"""
Research-Tab: deine eigenen Berichte (PDF) als Bibliothek auf der Website.

So legst du einen Bericht ab:
  - PDF in den Ordner  research/  im Repository legen (Unterordner = Kategorie,
    z. B. research/Wochen-Reports/ oder research/Analysen/).
  - Datum: am einfachsten vorne im Dateinamen, z. B. "2026-12-05 Gold und Silber.pdf".
    Sonst nimmt das Skript das Erstellungsdatum aus dem PDF.
  - Optional eine Textdatei mit gleichem Namen daneben ("2026-12-05 Gold und Silber.txt"):
        Titel: Gold und Silber – warum Edelmetalle steigen
        Datum: 2026-12-05
        Beschreibung: Ein Satz oder zwei, worum es geht.

Ergebnis: _site/research.json, _site/research/files/*.pdf, _site/research/thumbs/*.png
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "research"


def log(msg: str) -> None:
    print(msg, flush=True)


def _slug(text: str) -> str:
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    t = re.sub(r"[^A-Za-z0-9]+", "-", t).strip("-").lower()
    return t[:70] or "bericht"


def _sidecar(pdf: Path) -> dict:
    p = pdf.with_suffix(".txt")
    out: dict = {}
    if not p.exists():
        return out
    try:
        text = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = p.read_text(encoding="latin-1")
    rest = []
    for line in text.splitlines():
        m = re.match(r"\s*(titel|title|datum|date|beschreibung|description)\s*:\s*(.*)$", line, re.I)
        if m:
            k = {"title": "titel", "date": "datum", "description": "beschreibung"}.get(m.group(1).lower(), m.group(1).lower())
            out[k] = m.group(2).strip()
        elif line.strip():
            rest.append(line.strip())
    if rest and "beschreibung" in out:
        out["beschreibung"] = " ".join([out["beschreibung"], *rest]).strip()
    elif rest and "beschreibung" not in out:
        out["beschreibung"] = " ".join(rest)
    return out


def _pdf_info(pdf: Path) -> dict:
    """Seitenzahl, Titel und Datum aus dem PDF (pypdf)."""
    try:
        from pypdf import PdfReader
        r = PdfReader(str(pdf))
        meta = r.metadata or {}
        d = None
        raw = str(meta.get("/CreationDate") or meta.get("/ModDate") or "")
        m = re.search(r"(\d{4})(\d{2})(\d{2})", raw)
        if m:
            try:
                d = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            except ValueError:
                d = None
        return {"pages": len(r.pages), "title": str(meta.get("/Title") or "").strip(),
                "subject": str(meta.get("/Subject") or "").strip(), "date": d}
    except Exception as e:
        log(f"  {pdf.name}: PDF nicht lesbar ({str(e)[:80]})")
        return {"pages": None, "title": "", "subject": "", "date": None}


def _gute_meta_titel(t: str) -> bool:
    return bool(t) and len(t) >= 6 and not re.search(r"microsoft|untitled|unbenannt|\.(docx?|pptx?|pdf)$|^dokument\d*$", t, re.I)


def _date(text: str | None) -> dt.date | None:
    if not text:
        return None
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", text)
    if m:
        try:
            return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
    m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", text)
    if m:
        try:
            return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError:
            return None
    return None


def _thumb(pdf: Path, dst: Path) -> bool:
    """Erste Seite als PNG (pdftoppm aus poppler-utils)."""
    if not shutil.which("pdftoppm"):
        return False
    stem = dst.with_suffix("")
    try:
        subprocess.run(["pdftoppm", "-png", "-f", "1", "-l", "1", "-singlefile", "-scale-to", "600",
                        str(pdf), str(stem)], check=True, timeout=60, capture_output=True)
        return dst.exists()
    except Exception as e:
        log(f"  {pdf.name}: Vorschaubild nicht erstellt ({str(e)[:80]})")
        return False


def build(out_dir: Path, data_dir: Path, now: dt.datetime) -> dict:
    SRC.mkdir(exist_ok=True)
    # Datum der ersten Sichtung merken, falls weder Dateiname noch PDF ein Datum liefern
    seen_p = data_dir / "research_seen.json"
    try:
        seen = json.loads(seen_p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        seen = {}

    dst = out_dir / "research"
    if dst.exists():
        shutil.rmtree(dst)
    (dst / "files").mkdir(parents=True)
    (dst / "thumbs").mkdir()

    reports, used = [], set()
    for pdf in sorted(SRC.rglob("*")):
        if pdf.suffix.lower() != ".pdf" or not pdf.is_file():
            continue
        rel = pdf.relative_to(SRC)
        size = pdf.stat().st_size
        if size > 95 * 1024 * 1024:
            log(f"  {rel}: zu gross für GitHub (über 95 MB) – übersprungen")
            continue
        side, info = _sidecar(pdf), _pdf_info(pdf)
        name_ohne_datum = re.sub(r"^\s*\d{4}-\d{2}-\d{2}[\s_-]*", "", pdf.stem)
        titel = side.get("titel") or (info["title"] if _gute_meta_titel(info["title"]) else "") \
            or re.sub(r"[_]+", " ", name_ohne_datum).strip() or pdf.stem
        datum = _date(side.get("datum")) or _date(pdf.stem) or info["date"]
        if datum is None:
            datum = _date(seen.get(str(rel))) or now.date()
        seen[str(rel)] = datum.isoformat()
        kat = rel.parts[0] if len(rel.parts) > 1 else ""
        h = hashlib.sha1(str(rel).encode("utf-8")).hexdigest()[:6]
        slug = f"{datum.isoformat()}-{_slug(titel)}-{h}"
        while slug in used:
            slug += "x"
        used.add(slug)
        shutil.copy2(pdf, dst / "files" / f"{slug}.pdf")
        thumb = _thumb(pdf, dst / "thumbs" / f"{slug}.png")
        subj = info["subject"] if info["subject"].lower() not in ("unspecified", "untitled", "", titel.lower()) else ""
        reports.append({"id": slug, "title": titel, "desc": side.get("beschreibung") or subj,
                        "date": datum.isoformat(), "pages": info["pages"], "cat": kat,
                        "file": f"research/files/{slug}.pdf", "thumb": f"research/thumbs/{slug}.png" if thumb else None,
                        "size": size, "name": pdf.name})

    reports.sort(key=lambda r: (r["date"], r["title"]), reverse=True)
    try:
        seen_p.write_text(json.dumps(seen, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    except OSError:
        pass
    data = {"generated": now.isoformat(timespec="minutes"), "reports": reports,
            "cats": sorted({r["cat"] for r in reports if r["cat"]})}
    (out_dir / "research.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    log(f"Research: {len(reports)} Berichte, {sum(1 for r in reports if r['thumb'])} mit Vorschaubild")
    return data
