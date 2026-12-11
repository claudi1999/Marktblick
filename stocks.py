"""
Stocks-Tab für Marktblick: bewertet alle US-Firmen, die bei der SEC Jahresberichte einreichen,
nach den Value-Kriterien aus dem value-analyst und erzeugt für jede Firma die Daten für das
eigene Dashboard (value/scripts/dashboard.py).

Ablauf:
  - Einmal pro Woche: alle Finanzdaten der SEC in einer Datei (companyfacts.zip, ca. 1,4 GB)
  - Bei jedem Lauf: SEC-Tagesverzeichnis lesen; nur Firmen mit neuem 10-K/10-Q werden neu geladen
  - Je Firma: Dateien wie von deinen Agenten (Bilanz, Steuern, Owner Earnings) aus den SEC-Daten,
    dann deine Skripte roic.py / owner_earnings.py / dashboard.py
  - Einmal pro Tag: Kurse (Yahoo) und Earnings-Termine (Nasdaq, Rückfall Yahoo)
Firmen mit eigener Tiefenanalyse (value/daten/<TICKER>.csv von den Agenten) werden bei jedem
Lauf neu gerechnet – dort gelten deine eigenen Zahlen statt der SEC-Daten.
"""
from __future__ import annotations

import datetime as dt
import io
import json
import math
import os
import re
import shutil
import statistics
import sys
import time
import zipfile
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VALUE = ROOT / "value"
SCRIPTS = VALUE / "scripts"
CACHE = ROOT / ".cache" / "stocks"
VERSION = "2"
MAX_AGE_H = 20

FACTS_ZIP_URL = "https://www.sec.gov/Archives/edgar/daily-index/xbrl/companyfacts.zip"
TICKER_URL = "https://www.sec.gov/files/company_tickers_exchange.json"
SP500_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
BROWSER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


def log(*a):
    print(*a, flush=True)


# ----------------------------------------------------------------------------
# Daten holen (im Test ersetzt)
# ----------------------------------------------------------------------------
def get_tickers(ua: str) -> list[dict]:
    import requests
    r = requests.get(TICKER_URL, headers={"User-Agent": ua}, timeout=60)
    j = r.json()
    idx = {f: i for i, f in enumerate(j["fields"])}
    seen, out = set(), []
    for row in j["data"]:
        cik, t, ex = int(row[idx["cik"]]), str(row[idx["ticker"]]).upper(), str(row[idx["exchange"]] or "")
        if cik in seen or ex in ("", "OTC") or not re.match(r"^[A-Z]{1,5}(-[A-Z]{1,2})?$", t):
            continue
        seen.add(cik)
        out.append({"cik": cik, "ticker": t, "name": row[idx["name"]], "exchange": ex})
    return out


SP500_CSV = "https://raw.githubusercontent.com/datasets/s-and-p-500-companies/main/data/constituents.csv"
SP500_API = "https://en.wikipedia.org/w/api.php?action=parse&page=List_of_S%26P_500_companies&prop=text&format=json&formatversion=2"


def get_sp500(data_dir: Path, ua: str | None = None) -> set[str]:
    """S&P-500-Liste: 1) gepflegte CSV auf GitHub, 2) Wikipedia-API, 3) zuletzt gespeicherte Liste."""
    import csv
    import requests
    path = data_dir / "sp500.txt"
    ticks: set[str] = set()
    try:
        r = requests.get(SP500_CSV, timeout=30)
        if r.status_code == 200:
            for row in csv.DictReader(io.StringIO(r.text)):
                t = (row.get("Symbol") or "").strip().upper().replace(".", "-")
                if t:
                    ticks.add(t)
        log(f"  S&P 500 (GitHub-Liste): {len(ticks)} Titel, Status {r.status_code}")
    except Exception as e:
        log(f"  S&P-500-Liste GitHub: {e}")
    if len(ticks) < 450:
        try:
            r = requests.get(SP500_API, headers={"User-Agent": f"Marktblick/1.0 ({ua or 'privat'})"}, timeout=30)
            html = r.json().get("parse", {}).get("text", "") if r.status_code == 200 else ""
            m = re.search(r'<table[^>]*id="constituents".*?</table>', html, re.S)
            found = set()
            if m:
                for t in re.findall(r"<tr>\s*<td[^>]*>\s*<a[^>]*>([A-Z.\-]{1,7})</a>", m.group(0)):
                    found.add(t.replace(".", "-"))
            log(f"  S&P 500 (Wikipedia): {len(found)} Titel, Status {r.status_code}")
            if len(found) >= 450:
                ticks = found
        except Exception as e:
            log(f"  S&P-500-Liste Wikipedia: {e}")
    if len(ticks) >= 450:
        path.write_text("\n".join(sorted(ticks)) + "\n", encoding="utf-8")
        return ticks
    log("  S&P-500-Liste nicht abrufbar – nutze gespeicherte Liste")
    return set(path.read_text(encoding="utf-8").split()) if path.exists() else set()


def download_facts(ua: str, target: Path) -> Path:
    import requests
    if target.exists() and time.time() - target.stat().st_mtime < MAX_AGE_H * 3600:
        return target
    log("  Lade companyfacts.zip von der SEC …")
    with requests.get(FACTS_ZIP_URL, headers={"User-Agent": ua}, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(target, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    log(f"  {target.stat().st_size / 1e6:.0f} MB geladen")
    return target


def iter_facts(zip_path: Path, ciks: list[int]):
    with zipfile.ZipFile(zip_path) as z:
        names = set(z.namelist())
        for cik in ciks:
            n = f"CIK{cik:010d}.json"
            if n in names:
                try:
                    yield cik, json.loads(z.read(n))
                except ValueError:
                    pass


def get_last_prices(tickers: list[str]) -> dict[str, tuple[float, str]]:
    try:
        import pandas as pd
        import yfinance as yf
    except ImportError:
        return {}
    out = {}
    for i in range(0, len(tickers), 200):
        chunk = tickers[i:i + 200]
        try:
            df = yf.download(chunk, period="7d", auto_adjust=False, progress=False, group_by="ticker", threads=True)
        except Exception as e:
            log(f"  Kurse {chunk[0]} …: {e}")
            continue
        for t in chunk:
            try:
                col = df[t]["Close"] if isinstance(df.columns, pd.MultiIndex) else df["Close"]
                s = col.dropna()
                if len(s):
                    out[t] = (float(s.iloc[-1]), s.index[-1].strftime("%Y-%m-%d"))
            except (KeyError, TypeError):
                pass
        if i % 1000 == 0:
            log(f"  Kurse {min(i + 200, len(tickers))}/{len(tickers)}")
    return out


# ----------------------------------------------------------------------------
# Punktzahl nach den Schwellen des value-analyst
# ----------------------------------------------------------------------------
def _f(x):
    try:
        return None if x is None or (isinstance(x, float) and math.isnan(x)) else float(x)
    except (TypeError, ValueError):
        return None


def _cagr(vals: list, years: list):
    pts = [(y, v) for y, v in zip(years, vals) if v is not None]
    if len(pts) < 2:
        return None
    (y0, a), (y1, b) = pts[0], pts[-1]
    if a <= 0 or b <= 0 or y1 <= y0:
        return None
    return (b / a) ** (1 / (y1 - y0)) - 1


def _step(x, steps):
    """steps: [(schwelle, punkte), ...] absteigend; erste erfüllte Schwelle zählt."""
    if x is None:
        return None
    for s, p in steps:
        if x >= s:
            return p
    return 0


def score(rows: list[dict], sch: list[dict], price: float | None, shares_now: float | None,
          cur: str, branche: str | None, calc: dict | None = None) -> dict:
    """calc: Ergebnisse aus deinen Skripten roic.py und owner_earnings.py (siehe value_calc)."""
    calc = calc or {}
    rows = sorted(rows, key=lambda r: r["jahr"])[-10:]
    d: dict = {}
    if branche:
        return {"sc": None, "why": "Bank/Versicherung – Kennzahlen nicht vergleichbar", "p": [None] * 5, "d": d}
    if len(rows) < 5:
        return {"sc": None, "why": "weniger als 5 Jahre Daten", "p": [None] * 5, "d": d}
    Y = [r["jahr"] for r in rows]
    g = lambda k: [_f(r.get(k)) for r in rows]
    U, EBIT, NI, OCF, CX, FCF, EPS, EK, LTD = (g("umsatz"), g("operatives_ergebnis"), g("nettogewinn"),
                                               g("operativer_cashflow"), g("capex"), g("free_cashflow"),
                                               g("eps_verwaessert"), g("eigenkapital"), g("langfristige_schulden"))
    DA = g("d_und_a")
    sb = {s["jahr"]: s for s in sch}
    ZA = [_f(sb.get(y, {}).get("zinsaufwand")) for y in Y]
    CASH = [(_f(sb.get(y, {}).get("fluessige_mittel")) or 0) + (_f(sb.get(y, {}).get("kurzfristige_finanzanlagen")) or 0)
            if sb.get(y) else None for y in Y]
    FSK = [_f(sb.get(y, {}).get("finanzschulden_kurz")) for y in Y]

    # --- W: Wachstum und Beständigkeit
    uc, ec = _cagr(U, Y), _cagr(EPS, Y)
    if ec is None:
        ec = _cagr(NI, Y)
    declines = sum(1 for a, b in zip(U, U[1:]) if a is not None and b is not None and b < a)
    d.update(u_cagr=uc, eps_cagr=ec, declines=declines, years=f"{Y[0]}–{Y[-1]}")
    W = None
    if uc is not None:
        W = _step(uc, [(0.10, 8), (0.05, 6), (0.02, 4), (0.0, 2)]) + (_step(ec, [(0.10, 6), (0.05, 4), (0.0, 2)]) or 0) \
            + (6 if declines == 0 else 4 if declines == 1 else 2 if declines == 2 else 0)

    # --- Q: Gewinnqualität
    l5 = slice(-5, None)
    ni5, fcf5 = [x for x in NI[l5] if x is not None], [x for x in FCF[l5] if x is not None]
    Q = None
    if len(ni5) >= 3 and len(fcf5) >= 3:
        sni, sfcf = sum(ni5), sum(fcf5)
        ratio = sfcf / sni if sni > 0 else None
        d["fcf_ni"] = ratio
        pts = 0 if ratio is None else 10 if 0.8 <= ratio <= 1.3 else 6 if 0.6 <= ratio <= 2.0 else 2
        pos = sum(1 for x in fcf5 if x > 0)
        pts += 6 if pos == len(fcf5) else 4 if pos >= len(fcf5) - 1 else 2 if pos >= len(fcf5) - 2 else 0
        ebc = _cagr(EBIT, Y)
        d["ebit_cagr"] = ebc
        if uc is not None and ebc is not None and uc <= ebc:
            pts += 4
        Q = pts

    # --- R: Kapitalrendite
    roes, roics, margins = [], [], []
    for i in range(1, len(rows)):
        if NI[i] is not None and EK[i] and EK[i - 1] and EK[i] > 0 and EK[i - 1] > 0:
            roes.append(NI[i] / ((EK[i] + EK[i - 1]) / 2))
        if EBIT[i] is not None and EK[i] is not None:
            ic = EK[i] + (LTD[i] or 0) + (FSK[i] or 0) - (CASH[i] or 0)
            if ic > 0:
                roics.append(EBIT[i] * (1 - 0.21) / ic)
    for i in range(len(rows)):
        if EBIT[i] is not None and U[i]:
            margins.append(EBIT[i] / U[i])
    R = None
    roe = statistics.mean(roes[-5:]) if roes else None
    roic = statistics.mean(roics[-5:]) if roics else None
    d["roic_m"] = 0
    if calc.get("roic5") is not None:          # deine Methode aus roic.py
        roic, d["roic_m"] = calc["roic5"], 1
        d["roic_og"] = calc.get("roic_og5")
    d.update(roe=roe, roic=roic, ebit_margin=margins[-1] if margins else None)
    if roe is not None or roic is not None:
        R = (_step(roe, [(0.20, 10), (0.15, 8), (0.10, 5), (0.05, 2)]) or 0) \
            + (_step(roic, [(0.15, 6), (0.10, 4), (0.06, 2)]) or 0)
        if len(margins) >= 5:
            sd = statistics.pstdev(margins[-5:])
            R += 4 if sd <= 0.03 else 2 if sd <= 0.06 else 0
        if roe is None and EK[-1] is not None and EK[-1] <= 0:
            d["roe_hinweis"] = "negatives Eigenkapital"

    # --- B: Bilanz und Verschuldung
    B = None
    covs = [EBIT[i] / ZA[i] for i in range(len(rows))[-3:] if EBIT[i] is not None and ZA[i]]
    debt = (LTD[-1] or 0) + (FSK[-1] or 0)
    ebitda = (EBIT[-1] + (DA[-1] or 0)) if EBIT[-1] is not None else None
    nd = debt - (CASH[-1] or 0) if CASH[-1] is not None else None
    fcf3 = [x for x in FCF[-3:] if x is not None]
    if EBIT[-1] is not None:
        cov = min(covs) if covs else None
        if cov is None and debt <= 0:
            cov = 99.0
        ndx = (nd / ebitda) if nd is not None and ebitda and ebitda > 0 else (0.0 if nd is not None and nd <= 0 else None)
        payback = debt / statistics.mean(fcf3) if fcf3 and statistics.mean(fcf3) > 0 else (0.0 if debt <= 0 else None)
        d.update(int_cov=cov, nd_ebitda=ndx, debt_fcf=payback)
        B = (_step(cov, [(8, 8), (5, 6), (3, 4), (2, 2)]) or 0) \
            + (0 if ndx is None else 6 if ndx < 1 else 4 if ndx < 2 else 2 if ndx < 3 else 0) \
            + (0 if payback is None else 6 if payback <= 3 else 4 if payback <= 5 else 2 if payback <= 8 else 0)

    # --- P: Bewertung (nur wenn Kurs und Zahlen in USD)
    P = None
    mc = price * shares_now if price and shares_now else None
    d["mc"] = mc
    if mc and cur == "USD":
        fy = statistics.mean(fcf3) / mc if fcf3 else None
        oe_avg = calc.get("oe_avg")
        oy = oe_avg / mc if oe_avg is not None else None   # Owner-Earnings-Rendite wie in deinem Dashboard
        d["oe_yield"] = oy
        pe = mc / NI[-1] if NI[-1] and NI[-1] > 0 else None
        pb = mc / EK[-1] if EK[-1] and EK[-1] > 0 else None
        dps = _f(rows[-1].get("dividende_je_aktie"))
        d.update(fcf_yield=fy, pe=pe, pb=pb, div_yield=(dps / price) if dps and price else None)
        P = (_step(oy if oy is not None else fy, [(0.08, 10), (0.06, 8), (0.04, 6), (0.02, 3)]) or 0) \
            + (0 if pe is None else 6 if pe <= 12 else 4 if pe <= 18 else 2 if pe <= 25 else 0) \
            + (0 if pb is None else 4 if pb <= 1.5 else 2 if pb <= 3 else 0)
    elif cur != "USD":
        d["bew_hinweis"] = f"Zahlen in {cur}, Kurs in USD – Bewertung nicht vergleichbar"

    capex_u = [CX[i] / U[i] for i in range(len(rows)) if CX[i] is not None and U[i]]
    d["capex_u"] = statistics.mean(capex_u[-5:]) if capex_u else None
    d["div_growth"] = sum(1 for a, b in zip(g("dividende_je_aktie"), g("dividende_je_aktie")[1:]) if a and b and b > a)

    parts = [W, Q, R, B, P]
    have = [p for p in parts if p is not None]
    if len(have) < 4 or W is None or Q is None:
        return {"sc": None, "why": "zu viele fehlende Kennzahlen", "p": parts, "d": d}
    total = sum(have) / (20 * len(have)) * 100
    warn = []
    if d.get("int_cov") is not None and d["int_cov"] < 2:
        warn.append("Zinsdeckung unter 2")
    if d.get("nd_ebitda") is not None and d["nd_ebitda"] > 4:
        warn.append("Nettoschulden über 4× EBITDA")
    if sum(1 for x in fcf5 if x < 0) >= 3:
        warn.append("Free Cashflow in 3 von 5 Jahren negativ")
    if len([x for x in NI[-3:] if x is not None and x < 0]) >= 2:
        warn.append("Verluste in 2 der letzten 3 Jahre")
    return {"sc": round(total), "why": "" if P is not None else "ohne Bewertung (kein USD-Kurs)", "p": parts,
            "d": d, "warn": warn}


# ----------------------------------------------------------------------------
# Dashboard-Daten (mit deinem dashboard.py)
# ----------------------------------------------------------------------------
def dashboard_data(ticker: str, rows: list[dict], sch: list[dict], markt: dict | None, deep: bool) -> dict:
    import pandas as pd
    import dashboard as dsh
    import sec_daten
    if deep:
        df = dsh.lade(ticker)
    else:
        df = pd.DataFrame(rows)
        for c in sec_daten.HAUPT_SPALTEN:
            if c not in df:
                df[c] = None
        df = df.sort_values("jahr")
    D = json.loads(dsh.daten_json(ticker, df))
    jahre = D["jahre"]
    if not D.get("verschuldung") and sch:
        sb = {s["jahr"]: s for s in sch}
        reihen = {}
        for c in sec_daten.SCHULDEN_SPALTEN:
            vals = [_f(sb.get(j, {}).get(c)) for j in jahre]
            if any(v is not None for v in vals):
                reihen[c] = vals
        D["verschuldung"] = {"reihen": reihen, "qualitativ": None} if reihen else None
    if not D.get("markt") and markt:
        D["markt"] = markt
    D["quelle_typ"] = "tiefenanalyse" if deep else "sec"
    return D


def viewer_html() -> str:
    """Dein Dashboard als eine Seite, die die Daten je Firma nachlädt: value/dashboard.html?t=AAPL"""
    import dashboard as dsh
    loader = ("(() => { const t = (new URLSearchParams(location.search).get('t') || '').toUpperCase().replace(/[^A-Z0-9.\\-]/g, '');"
              " const x = new XMLHttpRequest(); x.open('GET', 'd/' + t + '.json', false); x.send();"
              " if (x.status !== 200) { document.body.innerHTML = '<p style=\"padding:40px;font:16px system-ui\">Keine Daten für ' + t + '. <a href=\"../#stocks\">Zurück</a></p>'; throw new Error('keine Daten'); }"
              " return JSON.parse(x.responseText); })()")
    bar = ('<div id="mb-bar" style="display:flex;gap:14px;align-items:center;flex-wrap:wrap;padding:10px 16px;'
           'background:#151410;color:#efe6d4;font:14px system-ui"><a id="mb-back" href="../#stocks" '
           'style="color:#e5a33a;text-decoration:none;font-weight:600">← Marktblick</a><span id="mb-src"></span></div>')
    fix = ("<script>(function(){var t=(new URLSearchParams(location.search).get('t')||'').toUpperCase();"
           "document.getElementById('mb-back').href='../#t/'+t;var s=document.getElementById('mb-src');"
           "try{if(D.quelle_typ==='sec'){s.innerHTML='<b style=\"background:#3a2f15;color:#f0c360;padding:2px 8px;border-radius:5px;font-size:12px\">AUTOMATISCH – UNGEPRÜFT</b> Aus den SEC-Daten, ROIC und Owner Earnings nach deinen Regeln – ohne Prüfung durch deine Agenten (Bilanz-Zuordnung fest, Sondereinflüsse nicht bereinigt).'"
           "+((D.hinweise_auto||[]).length?'<span style=\"display:block;color:#f0a097;margin-top:4px\">'+D.hinweise_auto.map(function(h){return '⚠ '+h;}).join(' · ')+'</span>':'');"
           "var f=document.querySelector('footer');if(f)f.textContent='Quelle: SEC-Finanzdaten (XBRL) der Jahresberichte, automatisch übernommen · Analysehilfe, keine Anlageberatung.';}"
           "else{s.innerHTML='<b style=\"background:#1f3324;color:#7fd6a0;padding:2px 8px;border-radius:5px;font-size:12px\">GEPRÜFT</b> Tiefenanalyse aus deinen eigenen Auswertungen der Geschäftsberichte.';}document.title=D.ticker+' – Dashboard';}catch(e){}})();</script>")
    html = dsh.VORLAGE.replace("const D = __DATEN__;", "const D = " + loader + ";").replace("__TITEL__", "Dashboard")
    html = html.replace("<body>", "<body>" + bar, 1).replace("</body>", fix + "</body>", 1)
    # Suchmaschinen: Seite nicht aufnehmen, Links nicht folgen
    html = re.sub(r"(<head[^>]*>)", r'\1<meta name="robots" content="noindex, nofollow">', html, count=1)
    return html


def deep_tickers() -> list[str]:
    """Firmen mit eigener Tiefenanalyse: Hauptdatei daten/<T>.csv UND mindestens eine weitere Agenten-Datei
    (Konkurrenz-Dateien, die nur aus <KONKURRENT>.csv bestehen, und BEISPIEL zählen nicht)."""
    d = VALUE / "daten"
    if not d.is_dir():
        return []
    out = []
    for p in d.glob("*.csv"):
        t = p.stem
        if "_" in t or t.upper() == "BEISPIEL":
            continue
        extra = [x for x in d.glob(f"{t}_*") if not x.name.endswith(("_sec.csv", "_markt.csv"))]
        if extra:
            out.append(t)
    return sorted(out)


def _deep_rows(t: str):
    import pandas as pd
    df = pd.read_csv(VALUE / "daten" / f"{t}.csv", comment="#")
    rows = [{k: (None if (isinstance(v, float) and math.isnan(v)) else v) for k, v in r.items()}
            for r in df.to_dict("records")]
    sch = []
    p = VALUE / "daten" / f"{t}_schulden.csv"
    if p.exists():
        sch = [{k: (None if (isinstance(v, float) and math.isnan(v)) else v) for k, v in r.items()}
               for r in pd.read_csv(p, comment="#").to_dict("records")]
    cur = str(rows[0].get("waehrung") or "USD") if rows else "USD"
    einheit = str(rows[0].get("einheit") or "Mio.").lower() if rows else "mio."
    f = 1000 if einheit.startswith("tsd") else 1 / 1e6 if einheit in ("", "einheiten", "1") else 1
    if f != 1:   # alles in Mio. umrechnen, damit Bewertung und Kennzahlen stimmen
        import sec_daten
        geld = [c for c in sec_daten.HAUPT_SPALTEN if c not in ("firma", "waehrung", "einheit", "jahr", "quelle",
                                                                 "eps_verwaessert", "dividende_je_aktie",
                                                                 "aktien_verwaessert", "aktien_jahresende")]
        for r in rows:
            for c in geld:
                if _f(r.get(c)) is not None:
                    r[c] = _f(r[c]) / f
        for r in sch:
            for c in sec_daten.SCHULDEN_SPALTEN:
                if _f(r.get(c)) is not None:
                    r[c] = _f(r[c]) / f
    return rows, sch, cur


def _row(t, name, ex, sp, res, rows, price, pdate, deep):
    eps = [_f(r.get("eps_verwaessert")) for r in sorted(rows, key=lambda r: r["jahr"])][-6:]
    d = res.get("d", {})
    r4 = lambda x: None if x is None else round(x, 4)
    return {"t": t, "n": name, "ex": ex, "sp": sp, "sc": res["sc"], "why": res.get("why", ""),
            "p": res["p"], "w": res.get("warn", []), "eps": [None if x is None else round(x, 2) for x in eps],
            "px": None if price is None else round(price, 2), "pd": pdate, "mc": None if d.get("mc") is None else round(d["mc"]),
            "deep": deep, "y": d.get("years", ""),
            "k": {k: r4(d.get(k)) for k in ("u_cagr", "eps_cagr", "fcf_ni", "roe", "roic", "roic_og", "roic_m", "int_cov",
                                           "nd_ebitda", "debt_fcf", "fcf_yield", "oe_yield", "pe", "pb", "div_yield",
                                           "capex_u", "ebit_margin")},
            "dec": d.get("declines"), "dg": d.get("div_growth")}


# ----------------------------------------------------------------------------
# Deine Rechnungen (roic.py, owner_earnings.py) auf automatisch erstellte Dateien anwenden
# ----------------------------------------------------------------------------
@contextmanager
def daten_ordner(path: Path):
    """Lässt roic.py, owner_earnings.py und dashboard.py vorübergehend aus `path` lesen."""
    import dashboard
    import owner_earnings
    import roic
    mods = [roic, owner_earnings, dashboard]
    old = [m.DATEN for m in mods]
    for m in mods:
        m.DATEN = path
    # Jede Rechnung nur einmal pro Firma (das Dashboard ruft sie sonst ein zweites Mal auf)
    orig_r, orig_o = roic.berechne_roic, owner_earnings.lade_rohdaten
    memo: dict = {}

    def memo_r(t, *a, **k):
        key = ("r", t, a, tuple(sorted(k.items())))
        if key not in memo:
            memo[key] = orig_r(t, *a, **k)
        return memo[key]

    def memo_o(t, *a, **k):
        key = ("o", t, a, tuple(sorted(k.items())))
        if key not in memo:
            memo[key] = orig_o(t, *a, **k)
        return memo[key]
    old_d = (dashboard.berechne_roic, dashboard.lade_owner)
    roic.berechne_roic = dashboard.berechne_roic = memo_r
    owner_earnings.lade_rohdaten = dashboard.lade_owner = memo_o
    try:
        yield
    finally:
        for m, o in zip(mods, old):
            m.DATEN = o
        roic.berechne_roic, owner_earnings.lade_rohdaten = orig_r, orig_o
        dashboard.berechne_roic, dashboard.lade_owner = old_d


def calc_aus_dateien(t: str) -> dict:
    """ROIC (Ø 5 Jahre) und Owner Earnings (Ø aller Jahre) mit deinen Skripten, aus dem aktuellen Daten-Ordner."""
    import owner_earnings
    import roic
    out: dict = {}
    try:
        r = roic.berechne_roic(t)
        if r is not None:
            tab = r["tabelle"]
            v = [_f(x) for x in tab["roic"].tolist()]
            vg = [_f(x) for x in tab["roic_ohne_goodwill"].tolist()]
            v, vg = [x for x in v if x is not None][-5:], [x for x in vg if x is not None][-5:]
            if v:
                out["roic5"] = statistics.mean(v) / 100
            if vg:
                out["roic_og5"] = statistics.mean(vg) / 100
    except Exception as e:
        out["fehler"] = f"ROIC: {str(e)[:100]}"
    try:
        roh = owner_earnings.lade_rohdaten(t)
        if roh is not None:
            tab, _ = owner_earnings.berechne(roh)
            # wie in deinem Dashboard: Ø Owner Earnings aller Jahre / Börsenwert
            oe = [_f(x) for x in tab["owner_earnings"].tolist()]
            oe = [x for x in oe if x is not None]
            if len(oe) >= 3:
                out["oe_avg"] = statistics.mean(oe)
    except Exception as e:
        out["fehler"] = f"Owner Earnings: {str(e)[:100]}"
    return out


def _zahl(x: float) -> str:
    return f"{x:,.0f}".replace(",", "'")


def hinweise(res: dict) -> list[str]:
    """Warnhinweise, wo automatische Zahlen täuschen können (ersetzt nicht das Urteil der Agenten)."""
    h: list[str] = []
    rows = sorted(res["rows"], key=lambda r: r["jahr"])
    if not rows:
        return h
    y3 = {r["jahr"] for r in rows[-3:]}
    by = {r["jahr"]: r for r in rows}
    for o in res.get("owner", []):
        imp, y = _f(o.get("wertminderungen")), o["jahr"]
        if imp and y in y3:
            ni, u = abs(_f(by[y].get("nettogewinn")) or 0), _f(by[y].get("umsatz")) or 0
            if imp >= max(0.25 * ni, 0.03 * u):
                h.append(f"Grosse Wertminderung {y} ({_zahl(imp)} Mio.) – Gewinn verzerrt, Sondereinfluss prüfen")
    gw = {p["jahr"]: p["betrag"] for p in res.get("bilanz", []) if p["position"] == "Goodwill"}
    for y in sorted(y3):
        tot = _f(by[y].get("bilanzsumme")) or 0
        if gw.get(y - 1) and gw.get(y) and gw[y] > 1.5 * gw[y - 1] and gw[y] > 0.1 * tot:
            h.append(f"Goodwill {y} stark gestiegen – vermutlich Übernahme, Wachstum teils zugekauft")
    for a, b in zip(rows[-3:], rows[-2:]):
        na, nb = _f(a.get("nettogewinn")), _f(b.get("nettogewinn"))
        if na and nb and na > 0 and nb > 2 * na:
            h.append(f"Gewinn {b['jahr']} mehr als verdoppelt – Einmaleffekt prüfen")
    last = rows[-1]["jahr"]
    rest = sum(p["betrag"] for p in res.get("bilanz", []) if p["jahr"] == last and p["position"].startswith("Übrige Aktiva"))
    tot = _f(rows[-1].get("bilanzsumme"))
    if tot and rest > 0.30 * tot:
        h.append("Grosser Teil der Bilanz keiner Standardposition zuzuordnen – ROIC unsicher")
    return h[:4]


def verarbeite(t: str, res: dict, tmp: Path, site_d: Path) -> dict:
    """Rechnet eine Firma: Dateien wie von den Agenten erzeugen, deine Skripte laufen lassen,
    Dashboard-Daten schreiben. Gibt die Kurzdaten für die Punktzahl zurück."""
    import sec_daten
    sec_daten.auto_dateien(t, res, tmp)
    try:
        with daten_ordner(tmp):
            calc = calc_aus_dateien(t)
            D = dashboard_data(t, res["rows"], res["schulden"], None, False)
        h = hinweise(res)
        D["hinweise_auto"] = h
        (site_d / f"{t}.json").write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    finally:
        for f in tmp.glob(f"{t}.csv"):
            f.unlink()
        for f in tmp.glob(f"{t}_*"):
            f.unlink()
    return {"rows": res["rows"], "sch": res["schulden"], "cur": res["waehrung"], "br": res["branche"],
            "sh": res["aktien_aktuell"], "calc": calc, "h": h}


# ----------------------------------------------------------------------------
# SEC-Auslöser: wer hat einen neuen 10-K / 10-Q eingereicht?
# ----------------------------------------------------------------------------
FULL_DAYS = 7               # alle SEC-Daten einmal pro Woche komplett neu (Sicherheitsnetz)
PRICE_MAX_AGE_H = 20        # Kurse einmal pro Tag
NEW_DAYS = 7                # so lange gilt ein Bericht als "neu"
MAX_FETCH = 1500            # höchstens so viele Firmen pro Lauf einzeln nachladen
REPORT_FORMS = {"10-K", "10-K/A", "10-KT", "10-KT/A", "10-Q", "10-Q/A", "20-F", "20-F/A", "40-F", "40-F/A"}
INDEX_URL = "https://www.sec.gov/Archives/edgar/daily-index/{y}/QTR{q}/form.{d:%Y%m%d}.idx"
FACTS_API = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"


class SecClient:
    """Höchstens ~7 Anfragen pro Sekunde (die SEC erlaubt 10)."""

    def __init__(self, ua: str):
        import requests
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": ua, "Accept-Encoding": "gzip, deflate"})
        self.next_t = 0.0

    def get(self, url: str, tries: int = 4):
        for i in range(tries):
            wait = self.next_t - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            self.next_t = time.monotonic() + 0.14
            try:
                r = self.s.get(url, timeout=60)
            except Exception:
                time.sleep(2 ** i)
                continue
            if r.status_code == 200:
                return r
            if r.status_code == 404:
                return None
            if r.status_code in (403, 429) or r.status_code >= 500:
                time.sleep(min(30, 3 * 2 ** i))
                continue
            return None
        return None


def parse_report_index(text: str) -> list[dict]:
    """Zeilen aus form.JJJJMMTT.idx: Formular, CIK, Datum, Accession-Nummer."""
    out = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) < 5 or parts[0] not in REPORT_FORMS or not parts[-3].isdigit():
            continue
        d = parts[-2]
        if re.fullmatch(r"\d{8}", d):
            d = f"{d[:4]}-{d[4:6]}-{d[6:]}"
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
            continue
        out.append({"f": parts[0], "cik": int(parts[-3]), "d": d, "acc": os.path.basename(parts[-1]).replace(".txt", "")})
    return out


def neue_berichte(sec, meta: dict, today: dt.date) -> list[dict]:
    """Liest die SEC-Tagesverzeichnisse, die noch nicht verarbeitet sind (höchstens 10 Tage zurück)."""
    done = set(meta.get("idx_done", []))
    found = []
    d = today - dt.timedelta(days=10)
    while d <= today:
        if d.weekday() < 5 and d.isoformat() not in done:
            r = sec.get(INDEX_URL.format(y=d.year, q=(d.month - 1) // 3 + 1, d=d))
            if r is not None:
                found += parse_report_index(r.text)
                done.add(d.isoformat())
            elif (today - d).days > 3:
                done.add(d.isoformat())          # Feiertag: kein Verzeichnis
        d += dt.timedelta(days=1)
    meta["idx_done"] = sorted(x for x in done if x >= (today - dt.timedelta(days=14)).isoformat())
    return found


def _hat_bericht(cf: dict, acc: str) -> bool:
    for tax in cf.get("facts", {}).values():
        for c in tax.values():
            for arr in c.get("units", {}).values():
                for f in arr:
                    if f.get("accn") == acc:
                        return True
    return False


# ----------------------------------------------------------------------------
# Earnings-Termine (nur zur Information)
# ----------------------------------------------------------------------------
NASDAQ_EARN = "https://api.nasdaq.com/api/calendar/earnings?date={d}"


def _earnings_nasdaq(today: dt.date) -> dict | None:
    """Nasdaq-Kalender: eine Anfrage pro Tag liefert alle Firmen. None, wenn die Seite blockiert."""
    import requests
    h = {"User-Agent": BROWSER_UA, "Accept": "application/json, text/plain, */*",
         "Origin": "https://www.nasdaq.com", "Referer": "https://www.nasdaq.com/"}
    out, ok, fail = {}, 0, 0
    for k in range(0, 36):
        d = today + dt.timedelta(days=k)
        if d.weekday() >= 5:
            continue
        try:
            r = requests.get(NASDAQ_EARN.format(d=d.isoformat()), headers=h, timeout=20)
            rows = ((r.json().get("data") or {}).get("rows") or []) if r.status_code == 200 else None
        except Exception:
            rows = None
        if rows is None:
            fail += 1
            if fail >= 3 and ok == 0:
                break
            continue
        ok += 1
        for x in rows:
            t = str(x.get("symbol") or "").strip().upper().replace(".", "-").replace("/", "-")
            if not t or t in out:
                continue
            tm = str(x.get("time") or "")
            out[t] = {"d": d.isoformat(), "z": "vor" if "pre" in tm else "nach" if "after" in tm else "",
                      "eps": str(x.get("epsForecast") or "").strip(), "src": "nasdaq"}
        time.sleep(0.3)
    log(f"  Earnings-Kalender Nasdaq: {ok} Tage gelesen, {len(out)} Termine")
    return out if ok >= 5 else None


def _earnings_yahoo(tickers: list[str], E: dict, today: dt.date, limit: int = 120) -> int:
    """Rückfall: Yahoo, nur für deine Firmen, im Wechsel (je Firma alle 5 Tage)."""
    try:
        import yfinance as yf
    except ImportError:
        return 0
    chk = E.setdefault("chk", {})
    old = (today - dt.timedelta(days=5)).isoformat()
    todo = sorted((t for t in tickers if chk.get(t, "") < old), key=lambda t: chk.get(t, ""))[:limit]
    n = 0
    for t in todo:
        try:
            cal = yf.Ticker(t).calendar
            ds = cal.get("Earnings Date") if isinstance(cal, dict) else None
            fut = sorted(x for x in (ds or []) if isinstance(x, dt.date) and x >= today)
            if fut:
                E["e"][t] = {"d": fut[0].isoformat(), "z": "", "eps": "", "src": "yahoo"}
                n += 1
        except Exception:
            pass
        chk[t] = today.isoformat()
    return n


def update_earnings(data_dir: Path, now: dt.datetime, wichtig: list[str], online: bool) -> dict:
    p = data_dir / "earnings.json"
    try:
        E = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        E = {}
    E.setdefault("e", {})
    today = now.date()
    E["e"] = {t: x for t, x in E["e"].items() if x.get("d", "") >= today.isoformat()}
    if online:
        if now.timestamp() - E.get("try", 0) > PRICE_MAX_AGE_H * 3600:
            E["try"] = now.timestamp()
            got = _earnings_nasdaq(today)
            if got:
                E["e"] = {**{t: x for t, x in E["e"].items() if x.get("src") != "nasdaq" and t not in got}, **got}
                E["ok"] = now.timestamp()
        if now.timestamp() - E.get("ok", 0) > 30 * 3600:
            n = _earnings_yahoo(wichtig, E, today)
            log(f"  Earnings-Termine Yahoo (Rückfall): {n} gefunden")
        try:
            p.write_text(json.dumps(E, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        except OSError:
            pass
    return E["e"]


def _following_tickers() -> list[str]:
    p = ROOT / "following.txt"
    out = []
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.split("#")[0].strip()
            if line and not line.startswith("@"):
                out.append(line.split()[0].upper())
    return out


# ----------------------------------------------------------------------------
def _load_gz(p: Path, default):
    import gzip
    try:
        with gzip.open(p, "rt", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError, EOFError):
        return default


def _save_gz(p: Path, obj):
    import gzip
    with gzip.open(p, "wt", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))


def _markt(px, pdate, sh, cur):
    if px and sh and cur == "USD":
        return {"datum": pdate, "kurs": px, "aktien": round(sh, 3), "boersenwert": round(px * sh, 1),
                "waehrung": "USD", "quelle": "Kurs: Yahoo Finance, Aktienzahl: SEC"}
    return None


def build(out_dir: Path, data_dir: Path, now: dt.datetime, ua: str | None, force: bool = False) -> dict | None:
    """Schreibt out_dir/stocks.json und out_dir/value/… . Gibt eine kurze Zusammenfassung zurück.

    Einmal pro Woche: alle SEC-Daten komplett (companyfacts.zip). Dazwischen bei jedem Lauf nur die Firmen,
    die laut SEC-Tagesverzeichnis einen neuen 10-K/10-Q eingereicht haben. Kurse einmal pro Tag."""
    site = CACHE / "site"
    site_d = site / "value" / "d"
    meta_p, firms_p, px_p = CACHE / "meta.json", CACHE / "firms.json.gz", CACHE / "prices.json"
    tmp = CACHE / "tmp"
    try:
        (CACHE / "rebuilt").unlink()
    except OSError:
        pass
    try:
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        meta = {}
    meta_vorher = json.dumps(meta, sort_keys=True)
    firms = _load_gz(firms_p, {}) if meta.get("version") == VERSION else {}
    try:
        prices = json.loads(px_p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        prices = {}
    today = now.date()
    full_age_d = (now.timestamp() - meta.get("full_ts", 0)) / 86400
    need_full = force or meta.get("version") != VERSION or full_age_d > FULL_DAYS or not firms
    changed: set[str] = set()
    t0 = time.monotonic()

    if ua and need_full:
        log("Stocks: kompletter Neuaufbau aller SEC-Daten …")
        CACHE.mkdir(parents=True, exist_ok=True)
        if site.exists():
            shutil.rmtree(site)
        site_d.mkdir(parents=True)
        ticks = get_tickers(ua)
        log(f"  {len(ticks)} Firmen an US-Börsen")
        uni = {str(x["cik"]): [x["ticker"], x["name"], x["exchange"]] for x in ticks}
        zpath = download_facts(ua, CACHE / "companyfacts.zip")
        import sec_daten
        firms = {}
        for i, (cik, cf) in enumerate(iter_facts(zpath, [x["cik"] for x in ticks])):
            t = uni[str(cik)][0]
            try:
                res = sec_daten.extract(cf)
                if res and len(res["rows"]) >= 2 and int(res["rows"][-1]["jahr"]) >= now.year - 2:
                    firms[t] = {"cik": cik, **verarbeite(t, res, tmp, site_d)}
            except Exception as e:
                log(f"  {t}: übersprungen ({e})")
            if i % 500 == 0:
                log(f"  SEC-Daten verarbeitet: {i} ({(time.monotonic() - t0) / 60:.1f} Min.)")
        log(f"  Firmen mit aktuellen Jahreszahlen: {len(firms)}")
        meta = {"version": VERSION, "full_ts": now.timestamp(), "uni": uni, "filings": {},
                "idx_done": [], "pending": {}}
        prices = {}
        changed = set(firms)
        try:
            os.remove(zpath)
        except OSError:
            pass
        # Tagesverzeichnisse nur noch für die Markierung "Neue Berichte" lesen (Zahlen sind frisch)
        sec = SecClient(ua)
        for b in neue_berichte(sec, meta, today):
            t = uni.get(str(b["cik"]), [None])[0]
            if t and b["d"] >= meta["filings"].get(t, {}).get("d", ""):
                meta["filings"][t] = {"f": b["f"], "d": b["d"]}
    elif ua and firms:
        sec = SecClient(ua)
        uni = meta.get("uni", {})
        pend = meta.setdefault("pending", {})
        for b in neue_berichte(sec, meta, today):
            if str(b["cik"]) in uni:
                pend[str(b["cik"])] = {"f": b["f"], "d": b["d"], "acc": b["acc"], "n": 0}
        log(f"Stocks: {len(pend)} Firmen mit neuem Bericht seit dem letzten Lauf")
        import sec_daten
        site_d.mkdir(parents=True, exist_ok=True)
        for cik in sorted(pend, key=lambda c: pend[c]["d"])[:MAX_FETCH]:
            b, (t, name, ex) = pend[cik], uni[cik]
            r = sec.get(FACTS_API.format(cik=int(cik)))
            if r is None:
                b["n"] += 1
                if b["n"] >= 3:
                    pend.pop(cik)
                continue
            try:
                cf = r.json()
            except ValueError:
                continue
            if not _hat_bericht(cf, b["acc"]) and b["n"] < 2:
                b["n"] += 1          # SEC-Daten noch nicht nachgeführt – nächster Lauf
                continue
            pend.pop(cik)
            meta.setdefault("filings", {})[t] = {"f": b["f"], "d": b["d"]}
            try:
                res = sec_daten.extract(cf)
                if res and len(res["rows"]) >= 2 and int(res["rows"][-1]["jahr"]) >= now.year - 2:
                    firms[t] = {"cik": int(cik), **verarbeite(t, res, tmp, site_d)}
                    changed.add(t)
            except Exception as e:
                log(f"  {t}: übersprungen ({e})")
        log(f"  neu gerechnet: {len(changed)} Firmen ({(time.monotonic() - t0) / 60:.1f} Min.)"
            + (f", {len(pend)} folgen beim nächsten Lauf" if pend else ""))
    elif not firms or not site_d.exists():
        log("Stocks: noch keine Daten und kein SEC_USER_AGENT – übersprungen.")
        return None
    else:
        log("Stocks: ohne Internet – aus dem Zwischenspeicher")

    # Kurse: einmal pro Tag alle, sonst nur für neu gerechnete Firmen ohne Kurs
    if ua:
        if now.timestamp() - meta.get("price_ts", 0) > PRICE_MAX_AGE_H * 3600:
            got = get_last_prices(sorted(firms))
            log(f"  Kurse: {len(got)}")
            if got:
                prices = {t: list(v) for t, v in got.items()}
                meta["price_ts"] = now.timestamp()
                changed |= set(firms)
        else:
            miss = sorted(t for t in changed if t not in prices)
            if miss:
                prices.update({t: list(v) for t, v in get_last_prices(miss).items()})
    # Kurs ins Dashboard jeder geänderten Firma schreiben
    for t in changed:
        p = site_d / f"{t}.json"
        f = firms.get(t)
        if not f or not p.exists():
            continue
        try:
            D = json.loads(p.read_text(encoding="utf-8"))
            px, pdate = prices.get(t, (None, ""))
            D["markt"] = _markt(px, pdate, f.get("sh"), f.get("cur"))
            p.write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        except (OSError, ValueError):
            pass

    if changed or need_full or (ua and json.dumps(meta, sort_keys=True) != meta_vorher):
        meta["version"] = VERSION
        meta_p.write_text(json.dumps(meta), encoding="utf-8")
        _save_gz(firms_p, firms)
        px_p.write_text(json.dumps(prices), encoding="utf-8")
        (CACHE / "rebuilt").write_text("1", encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)

    # In die Website kopieren
    dst = out_dir / "value"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(site / "value", dst)
    sp_now = get_sp500(data_dir, ua) if ua else (set((data_dir / "sp500.txt").read_text(encoding="utf-8").split())
                                                if (data_dir / "sp500.txt").exists() else set())
    uni = meta.get("uni", {})
    names = {v[0]: (v[1], v[2]) for v in uni.values()}
    rows = {}
    for t, f in firms.items():
        px, pdate = prices.get(t, (None, ""))
        s = score(f["rows"], f["sch"], px, f.get("sh"), f["cur"], f.get("br"), f.get("calc"))
        n, ex = names.get(t, (str(f["rows"][-1].get("firma") or t), ""))
        rows[t] = _row(t, n, ex, t in sp_now, s, f["rows"], px, pdate, False)
        if f.get("h"):
            rows[t]["h"] = f["h"]

    # Tiefenanalysen bei jedem Lauf frisch (deine eigenen Dateien haben Vorrang)
    for t in deep_tickers():
        try:
            drows, dsch, cur = _deep_rows(t)
            old = rows.get(t, {})
            px = old.get("px")
            sh = None
            mp = VALUE / "daten" / f"{t}_markt.csv"
            markt = None
            if mp.exists():
                import pandas as pd
                m = pd.read_csv(mp, comment="#")
                if len(m):
                    last = m.iloc[-1]
                    sh = _f(last.get("aktien"))
                    px = _f(last.get("kurs")) or px
            if sh is None and old.get("mc") and old.get("px"):
                sh = old["mc"] / old["px"]
            if px and sh and cur == "USD" and not mp.exists():
                markt = {"datum": old.get("pd", ""), "kurs": px, "aktien": round(sh, 3), "boersenwert": round(px * sh, 1),
                         "waehrung": "USD", "quelle": "Kurs: Yahoo Finance"}
            with daten_ordner(VALUE / "daten"):
                calc = calc_aus_dateien(t)
                D = dashboard_data(t, drows, dsch, markt, True)
            s = score(drows, dsch, px, sh, cur, None, calc)
            (dst / "d" / f"{t}.json").write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            rows[t] = _row(t, old.get("n") or str(drows[0].get("firma") or t), old.get("ex", ""), old.get("sp", t in sp_now),
                           s, drows, px, old.get("pd", ""), True)
        except Exception as e:
            log(f"  Tiefenanalyse {t}: {e}")

    # Neue Berichte und Earnings-Termine anhängen
    frist = (today - dt.timedelta(days=NEW_DAYS)).isoformat()
    for t, b in meta.get("filings", {}).items():
        if t in rows and b.get("d", "") >= frist:
            rows[t]["nf"] = b
    wichtig = sorted(set(_following_tickers()) | set(deep_tickers()) | {t for t, r in rows.items() if r["sp"]})
    try:
        ern = update_earnings(data_dir, now, wichtig, bool(ua))
    except Exception as e:
        log(f"  Earnings-Termine übersprungen: {e}")
        ern = {}
    for t, e in ern.items():
        if t in rows:
            rows[t]["ed"], rows[t]["et"] = e["d"], e.get("z", "")

    data = {"generated": now.isoformat(timespec="minutes"),
            "full": dt.datetime.fromtimestamp(meta.get("full_ts", 0), dt.timezone.utc).isoformat(timespec="minutes"),
            "rows": list(rows.values())}
    (out_dir / "stocks.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    try:
        (dst / "dashboard.html").write_text(viewer_html(), encoding="utf-8")
    except Exception as e:
        log(f"  Dashboard-Seite nicht erstellt: {e}")
    rated = sum(1 for r in data["rows"] if r["sc"] is not None)
    mine = sum(1 for r in data["rows"] if (r.get("k") or {}).get("roic_m"))
    log(f"Stocks: {len(data['rows'])} Firmen, davon {rated} mit Punktzahl, {mine} mit deinem ROIC, "
        f"{sum(1 for r in data['rows'] if r.get('nf'))} mit neuem Bericht, {sum(1 for r in data['rows'] if r.get('ed'))} "
        f"mit Earnings-Termin, {len(deep_tickers())} Tiefenanalysen")
    return {"count": len(data["rows"]), "rated": rated}
