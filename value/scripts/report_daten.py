"""
Holt die Zahlen aus deiner Marktblick-Website fuer einen Research-Bericht und schreibt sie
als Tabellen in <ordner>/daten.md. Diese Zahlen sind geprueft (SEC-Daten, deine Value-Regeln)
und haben im Bericht Vorrang vor Zahlen aus dem Web.

Aufruf:   python scripts/report_daten.py report/2026-12-07-gold AAPL MSFT NVDA --etf SPY QQQ
Website:  Standard https://claudi1999.github.io/Marktblick/
          (anderer Ort: Datei report/website.txt mit der Adresse anlegen)

Was drinsteht (je Aktie): Value-Punktzahl und Saeulen, Kennzahlen (Wachstum, Margen, ROIC nach deiner
Methode, Owner-Earnings-Rendite, Schulden, Bewertung), die letzten 5 Geschaeftsjahre, Insider-Kaeufe und
-Verkaeufe der letzten 90 Tage, naechste Earnings. Je ETF: Fonds-Punktzahl, Gebuehr, Groesse, Rendite,
Dividende, groesste Positionen.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STANDARD_SITE = "https://claudi1999.github.io/Marktblick/"
CACHE = ROOT / "report" / "_cache"


def site_url() -> str:
    p = ROOT / "report" / "website.txt"
    if p.exists():
        u = p.read_text(encoding="utf-8").strip()
        if u:
            return u if u.endswith("/") else u + "/"
    return STANDARD_SITE


def hole(pfad: str, max_alter_h: float = 6):
    """JSON von der Website, kurz zwischengespeichert. None, wenn es die Datei nicht gibt."""
    CACHE.mkdir(parents=True, exist_ok=True)
    cp = CACHE / pfad.replace("/", "_")
    if cp.exists() and time.time() - cp.stat().st_mtime < max_alter_h * 3600:
        return json.loads(cp.read_text(encoding="utf-8"))
    url = site_url() + pfad
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Marktblick-Report/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read().decode("utf-8")
    except Exception as e:
        if cp.exists():
            return json.loads(cp.read_text(encoding="utf-8"))
        if "404" in str(e):
            return None
        raise SystemExit(f"Website nicht erreichbar ({url}): {e}")
    cp.write_text(data, encoding="utf-8")
    return json.loads(data)


def pct(x, d=1):
    return "–" if x is None else f"{x * 100:.{d}f} %"


def zahl(x, d=0):
    if x is None:
        return "–"
    return f"{x:,.{d}f}".replace(",", "'")


def mio(x):
    """Betrag in Mio. -> lesbar."""
    if x is None:
        return "–"
    return f"{x / 1000:,.1f} Mrd.".replace(",", "'") if abs(x) >= 1000 else f"{x:,.0f} Mio.".replace(",", "'")


def x_(v, d=1):
    return "–" if v is None else f"{v:.{d}f}x"


SAEULEN = ["Wachstum", "Qualität", "Rendite", "Bilanz", "Preis"]


def aktie(t: str, rows: dict, heute: dt.date) -> list[str]:
    r = rows.get(t)
    out = [f"## {t}" + (f" – {r['n']}" if r else "")]
    if not r:
        out.append("Nicht im Value-Radar (keine US-Firma mit vollständigen SEC-Jahreszahlen). "
                   "Zahlen für diese Firma nur aus Quartalsberichten/Web, mit Quelle.\n")
        return out
    k = r.get("k") or {}
    pill = "–" if r.get("sc") is None else f"{r['sc']}/100"
    art = "geprüft, Tiefenanalyse" if r.get("deep") else "automatisch aus SEC-Daten"
    out.append(f"- Value-Punktzahl: **{pill}** ({art}); Säulen je 20: "
               + ", ".join(f"{n} {p}" for n, p in zip(SAEULEN, r.get("p") or [])))
    out.append(f"- Kurs: {zahl(r.get('px'), 2)} USD (Stand {r.get('pd') or '–'}), Börsenwert: {mio(r.get('mc'))} USD, "
               f"Zahlen der Geschäftsjahre {r.get('y') or '–'}" + (", S&P 500" if r.get("sp") else ""))
    if r.get("ed"):
        out.append(f"- Nächste Earnings: {r['ed']}" + (f" ({'vor Börsenstart' if r.get('et') == 'vor' else 'nach Börsenschluss'})"
                                                     if r.get("et") in ("vor", "nach") else ""))
    if r.get("nf"):
        out.append(f"- Neuster SEC-Bericht: {r['nf']['f']} vom {r['nf']['d']}")
    out.append("")
    out.append("| Kennzahl | Wert | Kennzahl | Wert |")
    out.append("|---|---|---|---|")
    paare = [
        ("Umsatzwachstum (CAGR)", pct(k.get("u_cagr")), "Gewinn je Aktie (CAGR)", pct(k.get("eps_cagr"))),
        ("EBIT-Marge (letztes Jahr)", pct(k.get("ebit_margin")), "Free Cashflow / Nettogewinn", x_(k.get("fcf_ni"), 2)),
        ("ROIC" + (" (deine Methode, Ø 5 J.)" if k.get("roic_m") else " (vereinfacht, Ø 5 J.)"), pct(k.get("roic")),
         "ROIC ohne Goodwill", pct(k.get("roic_og"))),
        ("Eigenkapitalrendite (Ø 5 J.)", pct(k.get("roe")), "Zinsdeckung (EBIT/Zinsen)", x_(k.get("int_cov"))),
        ("Nettoschulden / EBITDA", x_(k.get("nd_ebitda")), "Jahre Schulden mit FCF tilgen", x_(k.get("debt_fcf"))),
        ("Owner-Earnings-Rendite", pct(k.get("oe_yield")), "Free-Cashflow-Rendite", pct(k.get("fcf_yield"))),
        ("KGV", x_(k.get("pe")), "KBV", x_(k.get("pb"))),
        ("Dividendenrendite", pct(k.get("div_yield")), "Capex / Umsatz", pct(k.get("capex_u"))),
    ]
    for a, b, c, d in paare:
        out.append(f"| {a} | {b} | {c} | {d} |")
    if r.get("w"):
        out.append("\nWarnzeichen: " + "; ".join(r["w"]))
    if r.get("h"):
        out.append("\nHinweise zur Datenqualität: " + "; ".join(r["h"]))

    D = hole(f"value/d/{t}.json")
    if D and D.get("jahre"):
        j = D["jahre"][-5:]
        R = D.get("reihen", {})
        einheit = f"{D.get('waehrung', '')} {D.get('einheit', '')}".strip()
        out.append(f"\nGeschäftsjahre ({einheit}, Quelle: {'deine Auswertung' if D.get('quelle_typ') != 'sec' else 'SEC 10-K'}):\n")
        out.append("| Kennzahl | " + " | ".join(str(y) for y in j) + " |")
        out.append("|---|" + "---|" * len(j))
        for key, name in [("umsatz", "Umsatz"), ("bruttogewinn", "Bruttogewinn"), ("operatives_ergebnis", "Operatives Ergebnis"),
                          ("nettogewinn", "Nettogewinn"), ("free_cashflow", "Free Cashflow"),
                          ("eps_verwaessert", "Gewinn je Aktie"), ("langfristige_schulden", "Langfristige Schulden")]:
            w = (R.get(key) or {}).get("werte")
            if not w:
                continue
            w = w[-len(j):]
            fmt = (lambda v: "–" if v is None else f"{v:.2f}") if key == "eps_verwaessert" else \
                  (lambda v: zahl(v))
            out.append(f"| {name} | " + " | ".join(fmt(v) for v in w) + " |")

    ins = hole(f"t/{t}.json")
    if ins and ins.get("rows"):
        keys = ins["keys"]
        seit = (heute - dt.timedelta(days=90)).isoformat()
        tr = [dict(zip(keys, x)) for x in ins["rows"] if x[keys.index("tdate")] >= seit]
        kauf = [x for x in tr if x["code"] == "P"]
        verk = [x for x in tr if x["code"] == "S"]
        out.append(f"\nInsider (Form 4, letzte 90 Tage): {len(kauf)} Käufe über {zahl(sum(x['value'] or 0 for x in kauf))} USD, "
                   f"{len(verk)} Verkäufe über {zahl(sum(x['value'] or 0 for x in verk))} USD.")
        for x in sorted(kauf, key=lambda x: -(x["value"] or 0))[:3]:
            out.append(f"- Kauf {x['tdate']}: {x['owner']} ({x['role']}), {zahl(x['value'])} USD"
                       + (" – Plan 10b5-1" if str(x.get("plan")) == "1" else ""))
    out.append("")
    return out


def etf(t: str, rows: dict) -> list[str]:
    r = rows.get(t)
    out = [f"## ETF {t}" + (f" – {r['n']}" if r else "")]
    if not r:
        out.append("Nicht im Funds-Tab. Zahlen nur aus dem Factsheet des Anbieters, mit Quelle.\n")
        return out
    out.append(f"- Fonds-Punktzahl: {r.get('sc') if r.get('sc') is not None else '–'}/100 ({r.get('lab') or '–'})")
    ter = "–" if r.get("ter") is None else f"{r['ter']:.2f} %"     # im Funds-Tab bereits in Prozent
    out.append(f"- Gebühr (TER): {ter}, Grösse: {zahl((r.get('aum') or 0) / 1e6)} Mio. {r.get('cur') or ''}, "
               f"Alter: {zahl(r.get('age'), 1)} Jahre, Domizil: {r.get('dom') or '–'}")
    out.append(f"- Rendite 1 Jahr: {pct(r.get('r1'))}, 3 Jahre p. a.: {pct(r.get('r3'))}, Schwankung: {pct(r.get('vol'))}")
    if r.get("dist"):
        out.append(f"- Ausschüttend, Dividendenrendite {pct(r.get('dy'))}, Wachstum 5 J.: {pct(r.get('g5'))}, Kürzungen 10 J.: {'–' if r.get('cuts') is None else r['cuts']}")
    else:
        out.append("- Thesaurierend (schüttet nicht aus)")
    if r.get("top"):
        top = [f"{s} {n} {pct(w)}" if isinstance(w, (int, float)) else f"{s} {n}" for s, n, w in r["top"][:10]]
        out.append("- Grösste Positionen: " + "; ".join(top))
    if r.get("w"):
        out.append("- Warnhinweise: " + "; ".join(r["w"]))
    out.append("")
    return out


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        print(__doc__)
        return
    ordner = Path(args[0])
    if not ordner.is_absolute():
        ordner = ROOT / ordner
    aktien, etfs = [], []
    ziel = aktien
    for a in args[1:]:
        if a == "--etf":
            ziel = etfs
            continue
        ziel.append(a.upper())
    heute = dt.date.today()
    st = hole("stocks.json") or {"rows": []}
    rows = {r["t"]: r for r in st["rows"]}
    out = [f"# Marktblick-Daten (abgerufen {heute.isoformat()}, Website-Stand {st.get('generated', '–')})", "",
           "Geprüfte Zahlen aus deinem System. Haben Vorrang vor Web-Zahlen. Jahreszahlen = Geschäftsjahre aus den "
           "SEC-Jahresberichten (10-K), nicht Quartale.", ""]
    for t in aktien:
        out += aktie(t, rows, heute)
    if etfs:
        fd = hole("funds.json") or {"rows": []}
        frows = {r["t"]: r for r in fd["rows"]}
        for t in etfs:
            out += etf(t, frows)
    ordner.mkdir(parents=True, exist_ok=True)
    (ordner / "daten.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))
    print(f"\n-> {ordner / 'daten.md'}")


if __name__ == "__main__":
    main()
