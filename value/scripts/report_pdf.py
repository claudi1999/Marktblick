"""
Macht aus einem Bericht in Markdown (report/<ordner>/bericht.md) ein PDF im Marktblick-Design
und legt es im Research-Ordner ab, mit Textdatei fuer Titel, Datum und Beschreibung.

Aufruf:   python scripts/report_pdf.py report/2026-12-07-gold/bericht.md
          python scripts/report_pdf.py report/2026-12-07-gold/bericht.md --nur-vorschau   (nur HTML)

Ergebnis: report/<ordner>/bericht.html            (Vorschau im Browser)
          ../research/Research-Reports/<Datum> <Titel>.pdf  + .txt   (erscheint nach Push im Research-Tab)

Das PDF druckt Microsoft Edge oder Google Chrome im Hintergrund (ist auf Windows schon installiert).
Anderer Browser: Pfad in der Umgebungsvariable MARKTBLICK_BROWSER angeben.

Der Aufbau des Markdowns ist in report/BAUPLAN.md beschrieben.
"""
from __future__ import annotations

import datetime as dt
import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT.parent / "research"
STANDARD_KATEGORIE = "Research-Reports"

MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober",
          "November", "Dezember"]

DISCLAIMER = ("Dieser Bericht dient ausschliesslich Lern- und Informationszwecken und ist keine Anlageberatung. "
              "Er ist keine Empfehlung, Wertpapiere zu kaufen oder zu verkaufen. Jede Anlage ist mit Risiken "
              "verbunden, bis hin zum Verlust des eingesetzten Kapitals. Vergangene Wertentwicklungen sind kein "
              "verlässlicher Hinweis auf künftige Ergebnisse. Alle Zahlen stammen aus öffentlich zugänglichen "
              "Quellen, die im Bericht genannt sind; sie wurden sorgfältig geprüft, Fehler sind dennoch möglich.")

CSS = r"""
@page { size: A4; margin: 17mm 16mm 18mm 16mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif; font-size: 10.4pt; line-height: 1.5;
       color: #1d1b16; margin: 0; }
.wrap { max-width: 178mm; margin: 0 auto; }
h1, h2, h3, .serif { font-family: Georgia, "Times New Roman", serif; }
a { color: #8a5f12; text-decoration: none; }
.cover { background: #151410; color: #efe9dd; padding: 14mm 12mm 12mm; border-radius: 3mm; }
.brand { display: flex; justify-content: space-between; align-items: center; font-size: 8.5pt; letter-spacing: .16em;
         text-transform: uppercase; color: #c9922e; font-weight: 700; }
.brand .logo { display: inline-block; width: 10pt; height: 10pt; border-radius: 50%; border: 2.4pt solid #c9922e;
               margin-right: 6pt; vertical-align: -1.5pt; }
.cover .sektor { margin-top: 12mm; font-size: 9pt; letter-spacing: .14em; text-transform: uppercase; color: #d6cfc1; }
.cover h1 { font-size: 27pt; line-height: 1.12; margin: 3mm 0 3mm; color: #fff; font-weight: 700; }
.cover .unter { font-size: 12.5pt; color: #d6cfc1; margin: 0 0 9mm; font-family: Georgia, serif; font-style: italic; }
.cover .meta { font-size: 9pt; color: #9f978a; border-top: 1px solid #3a372f; padding-top: 3mm; }
.disc { font-size: 7.6pt; color: #6b655a; border: 1px solid #ddd6c8; background: #faf7f0; padding: 2.5mm 3.5mm;
        margin: 5mm 0; border-radius: 2mm; }
.disc b { color: #1d1b16; }
.bl { border-left: 4pt solid #c9922e; background: #fbf4e6; padding: 4mm 5mm; margin: 5mm 0; border-radius: 0 2mm 2mm 0; }
.bl .k, .box .k { font-size: 8.5pt; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: #8a5f12;
                  margin-bottom: 1.5mm; }
.bl p { margin: 0 0 2mm; } .bl p:last-child { margin-bottom: 0; }
.toc { columns: 2; column-gap: 8mm; font-size: 9.5pt; margin: 3mm 0 0; padding: 0; list-style: none; }
.toc li { padding: 1.2mm 0; border-bottom: 1px dotted #d8d1c2; break-inside: avoid; }
.toc b { color: #c9922e; display: inline-block; min-width: 7mm; }
.covered { font-size: 9pt; background: #f3efe6; padding: 3mm 4mm; border-radius: 2mm; margin-top: 4mm; }
h2 { font-size: 16pt; margin: 8mm 0 3mm; padding-bottom: 1.5mm; border-bottom: 1.5pt solid #151410; break-after: avoid;
     text-transform: uppercase; letter-spacing: .02em; }
h2 .nr { color: #c9922e; margin-right: 2mm; }
h3 { font-size: 12pt; margin: 5mm 0 1.5mm; break-after: avoid; }
h4 { font-size: 10.4pt; margin: 4mm 0 1mm; break-after: avoid; }
p { margin: 0 0 2.6mm; text-align: left; orphans: 3; widows: 3; }
ul, ol { margin: 0 0 3mm; padding-left: 5.5mm; } li { margin: 0 0 1.2mm; }
table { width: 100%; border-collapse: collapse; margin: 2mm 0 1.5mm; font-size: 8.6pt; break-inside: auto; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th { background: #151410; color: #efe9dd; text-align: left; padding: 1.6mm 2mm; font-weight: 600; }
td { padding: 1.4mm 2mm; border-bottom: 1px solid #e4ded1; vertical-align: top; }
tbody tr:nth-child(even) td { background: #f8f5ee; }
.quelle { font-size: 7.6pt; color: #7a7366; margin: 0 0 4mm; font-style: italic; }
.kpis { display: flex; gap: 3mm; margin: 3mm 0 4mm; break-inside: avoid; }
.kpi { flex: 1; border: 1px solid #e0d9ca; border-top: 3pt solid #c9922e; padding: 2.5mm 3mm; border-radius: 1.5mm; }
.kpi .v { font-family: Georgia, serif; font-size: 16pt; font-weight: 700; line-height: 1.1; }
.kpi .l { font-size: 7.8pt; color: #6b655a; text-transform: uppercase; letter-spacing: .06em; margin-top: 1mm; }
.box { border: 1px solid #e0d9ca; background: #faf8f3; padding: 3.5mm 4.5mm; margin: 3mm 0 4mm; border-radius: 2mm;
       break-inside: avoid; }
.box.fazit { background: #151410; color: #efe9dd; border: 0; }
.box.fazit .k { color: #c9922e; }
.box.hinweis { border-left: 3pt solid #2e93d6; }
.box p:last-child { margin-bottom: 0; }
blockquote { margin: 3mm 0; padding: 2.5mm 4mm; border-left: 3pt solid #c9922e; background: #fbf7ee; font-style: italic; }
blockquote p:last-child { margin: 0; }
img { max-width: 100%; display: block; margin: 2mm auto; }
.bild { break-inside: avoid; margin: 3mm 0; } .bild .cap { font-size: 7.8pt; color: #7a7366; text-align: center; }
.pb { break-after: page; height: 0; }
.ende { margin-top: 8mm; padding-top: 3mm; border-top: 1px solid #d8d1c2; font-size: 8pt; color: #7a7366; }
.ende b { color: #1d1b16; }
"""


# --------------------------------------------------------------------------- Markdown (kleiner Umsetzer)
def inline(t: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
    return t


def tabelle(zeilen: list[str]) -> str:
    def zellen(z):
        z = z.strip()
        if z.startswith("|"):
            z = z[1:]
        if z.endswith("|"):
            z = z[:-1]
        return [c.strip() for c in z.split("|")]
    kopf = zellen(zeilen[0])
    rumpf = [zellen(z) for z in zeilen[2:]] if len(zeilen) > 1 and re.match(r"^\s*\|?\s*:?-{2,}", zeilen[1]) \
        else [zellen(z) for z in zeilen[1:]]
    h = "<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in kopf) + "</tr></thead><tbody>"
    for r in rumpf:
        r = r + [""] * (len(kopf) - len(r))
        h += "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r[:len(kopf)]) + "</tr>"
    return h + "</tbody></table>"


def md_zu_html(text: str, basis: Path, toc: list) -> str:
    lines = text.replace("\r\n", "\n").split("\n")
    out, i, nr = [], 0, 0
    absatz: list[str] = []

    def flush():
        if absatz:
            out.append("<p>" + inline(" ".join(absatz)) + "</p>")
            absatz.clear()

    while i < len(lines):
        z = lines[i]
        s = z.strip()
        if not s:
            flush(); i += 1; continue
        if s in ("\\newpage", "---seitenumbruch---", "<!-- seitenumbruch -->"):
            flush(); out.append('<div class="pb"></div>'); i += 1; continue
        m = re.match(r"^:::\s*(\w+)\s*(.*)$", s)
        if m:
            flush()
            art, titel = m.group(1).lower(), m.group(2).strip()
            j = i + 1
            inhalt = []
            while j < len(lines) and lines[j].strip() != ":::":
                inhalt.append(lines[j]); j += 1
            i = j + 1
            if art == "kpi":
                kp = []
                for l in inhalt:
                    if "|" in l:
                        v, lab = l.split("|", 1)
                        kp.append(f'<div class="kpi"><div class="v">{inline(v.strip())}</div><div class="l">{inline(lab.strip())}</div></div>')
                out.append('<div class="kpis">' + "".join(kp[:5]) + "</div>")
            elif art == "quelle":
                out.append(f'<p class="quelle">{inline(" ".join(l.strip() for l in inhalt))}</p>')
            else:
                k = {"fazit": "Fazit", "hinweis": "Hinweis", "bottomline": "Bottom Line"}.get(art, art.capitalize())
                klasse = {"bottomline": "bl"}.get(art, "box " + art)
                out.append(f'<div class="{klasse}"><div class="k">{inline(titel or k)}</div>'
                           + md_zu_html("\n".join(inhalt), basis, []) + "</div>")
            continue
        if s.startswith("## "):
            flush(); nr += 1
            t = s[3:].strip()
            toc.append(t)
            out.append(f'<h2 id="k{nr}"><span class="nr">{nr}.</span>{inline(t)}</h2>'); i += 1; continue
        if s.startswith("### "):
            flush(); out.append(f"<h3>{inline(s[4:])}</h3>"); i += 1; continue
        if s.startswith("#### "):
            flush(); out.append(f"<h4>{inline(s[5:])}</h4>"); i += 1; continue
        if s.startswith("# "):
            flush(); i += 1; continue          # Titel kommt aus dem Kopf
        if s.startswith("|"):
            flush()
            t = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                t.append(lines[i]); i += 1
            out.append(tabelle(t)); continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", s)
        if m:
            flush()
            p = (basis / m.group(2)).resolve()
            out.append(f'<div class="bild"><img src="{p.as_uri() if p.exists() else html.escape(m.group(2))}">'
                       + (f'<div class="cap">{inline(m.group(1))}</div>' if m.group(1) else "") + "</div>")
            i += 1; continue
        if s.startswith(">"):
            flush()
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(lines[i].strip()[1:].strip()); i += 1
            out.append("<blockquote>" + md_zu_html("\n".join(q), basis, []) + "</blockquote>"); continue
        if re.match(r"^([-*]|\d+[.)])\s+", s):
            flush()
            geordnet = bool(re.match(r"^\d+[.)]", s))
            items = []
            while i < len(lines) and re.match(r"^\s*([-*]|\d+[.)])\s+", lines[i]):
                item = re.sub(r"^\s*([-*]|\d+[.)])\s+", "", lines[i]); i += 1
                while i < len(lines) and lines[i].startswith(("  ", "\t")) and lines[i].strip() \
                        and not re.match(r"^\s*([-*]|\d+[.)])\s+", lines[i]):
                    item += " " + lines[i].strip(); i += 1
                items.append(f"<li>{inline(item)}</li>")
            tag = "ol" if geordnet else "ul"
            out.append(f"<{tag}>{''.join(items)}</{tag}>"); continue
        absatz.append(s); i += 1
    flush()
    return "\n".join(out)


def kopf_lesen(text: str) -> tuple[dict, str]:
    meta = {}
    if text.startswith("---"):
        ende = text.find("\n---", 3)
        if ende > 0:
            for l in text[3:ende].splitlines():
                if ":" in l:
                    k, v = l.split(":", 1)
                    meta[k.strip().lower()] = v.strip().strip('"')
            text = text[ende + 4:]
    return meta, text


def datum_lang(d: dt.date) -> str:
    return f"{d.day}. {MONATE[d.month - 1]} {d.year}"


def baue_html(md_pfad: Path) -> tuple[str, dict]:
    meta, body = kopf_lesen(md_pfad.read_text(encoding="utf-8"))
    for pflicht in ("titel", "datum"):
        if not meta.get(pflicht):
            raise SystemExit(f"Im Kopf von {md_pfad.name} fehlt '{pflicht}:' (siehe report/BAUPLAN.md).")
    d = dt.date.fromisoformat(meta["datum"])
    autor = meta.get("autor") or ""
    ap = ROOT / "report" / "autor.txt"
    if not autor and ap.exists():
        autor = ap.read_text(encoding="utf-8").strip()
    autor = autor or "Marktblick Research"

    # Bottom Line nach vorne holen
    bl = ""
    m = re.search(r"^:::\s*bottomline.*?\n(.*?)\n:::\s*$", body, re.S | re.M)
    if m:
        bl = md_zu_html(f":::bottomline\n{m.group(1)}\n:::", md_pfad.parent, [])
        body = body[:m.start()] + body[m.end():]
    toc: list = []
    inhalt = md_zu_html(body, md_pfad.parent, toc)
    abgedeckt = []
    if meta.get("aktien"):
        abgedeckt.append(f"<b>Aktien:</b> {html.escape(meta['aktien'])}")
    if meta.get("etfs"):
        abgedeckt.append(f"<b>ETFs:</b> {html.escape(meta['etfs'])}")
    titel = html.escape(meta["titel"])
    doc = f"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>{titel}</title><style>{CSS}</style></head>
<body><div class="wrap">
<div class="cover">
  <div class="brand"><span><span class="logo"></span>Marktblick Research</span><span>{datum_lang(d)}</span></div>
  <div class="sektor">{html.escape(meta.get('sektor', ''))}</div>
  <h1>{titel}</h1>
  {f'<p class="unter">{html.escape(meta["untertitel"])}</p>' if meta.get('untertitel') else ''}
  <div class="meta">{html.escape(autor)} · Veröffentlicht am {datum_lang(d)}{' · Datenstand ' + html.escape(meta['datenstand']) if meta.get('datenstand') else ''}</div>
</div>
<div class="disc"><b>Wichtiger Hinweis:</b> {DISCLAIMER}</div>
{bl}
{('<h3>Inhalt</h3><ol class="toc">' + ''.join(f'<li><b>{n}</b>{inline(t)}</li>' for n, t in enumerate(toc, 1)) + '</ol>') if toc else ''}
{f'<div class="covered">{" &nbsp;·&nbsp; ".join(abgedeckt)}</div>' if abgedeckt else ''}
<div class="pb"></div>
{inhalt}
<div class="ende"><b>Marktblick Research</b> · {html.escape(autor)} · {datum_lang(d)}<br>{DISCLAIMER}</div>
</div></body></html>"""
    return doc, meta


def browser() -> str | None:
    if os.environ.get("MARKTBLICK_BROWSER"):
        return os.environ["MARKTBLICK_BROWSER"]
    kandidaten = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for k in kandidaten:
        if os.path.exists(k):
            return k
    for n in ("msedge", "google-chrome", "chrome", "chromium", "chromium-browser"):
        p = shutil.which(n)
        if p:
            return p
    return None


def drucke(html_pfad: Path, pdf_pfad: Path) -> None:
    exe = browser()
    if not exe:
        raise SystemExit("Kein Edge oder Chrome gefunden. Pfad in der Umgebungsvariable MARKTBLICK_BROWSER angeben.")
    pdf_pfad.parent.mkdir(parents=True, exist_ok=True)
    if pdf_pfad.exists():
        pdf_pfad.unlink()
    tmp_profil = html_pfad.parent / "_browserprofil"
    cmd = [exe, "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer", "--print-to-pdf-no-header",
           f"--user-data-dir={tmp_profil}", f"--print-to-pdf={pdf_pfad}", html_pfad.resolve().as_uri()]
    try:
        subprocess.run(cmd, check=False, timeout=180, capture_output=True)
    finally:
        shutil.rmtree(tmp_profil, ignore_errors=True)
    if not pdf_pfad.exists() or pdf_pfad.stat().st_size < 1000:
        raise SystemExit(f"PDF konnte nicht erstellt werden (Browser: {exe}).")


def dateiname(titel: str) -> str:
    t = re.sub(r'[<>:"/\\|?*\n\r\t]+', " ", titel)
    t = re.sub(r"\s+", " ", t).strip().rstrip(".")
    return t[:110]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return
    md = Path(args[0])
    if not md.is_absolute():
        md = (Path.cwd() / md) if (Path.cwd() / md).exists() else ROOT / md
    if not md.exists():
        raise SystemExit(f"Datei nicht gefunden: {md}")
    doc, meta = baue_html(md)
    hp = md.with_suffix(".html")
    hp.write_text(doc, encoding="utf-8")
    print(f"Vorschau: {hp}")
    if "--nur-vorschau" in sys.argv:
        return
    kat = meta.get("kategorie") or STANDARD_KATEGORIE
    name = f"{meta['datum']} {dateiname(meta['titel'])}"
    pdf = RESEARCH / kat / f"{name}.pdf"
    drucke(hp, pdf)
    txt = [f"Titel: {meta['titel']}", f"Datum: {meta['datum']}"]
    if meta.get("beschreibung"):
        txt.append(f"Beschreibung: {meta['beschreibung']}")
    pdf.with_suffix(".txt").write_text("\n".join(txt) + "\n", encoding="utf-8")
    try:
        from pypdf import PdfReader
        seiten = len(PdfReader(str(pdf)).pages)
    except Exception:
        seiten = "?"
    print(f"PDF: {pdf}  ({seiten} Seiten)")
    print("Nächster Schritt: PDF durchlesen, dann in GitHub Desktop Commit + Push origin.")


if __name__ == "__main__":
    main()
