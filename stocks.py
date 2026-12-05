"""
Stocks-Tab für Marktblick: bewertet alle US-Firmen, die bei der SEC Jahresberichte einreichen,
nach den Value-Kriterien aus dem value-analyst und erzeugt für jede Firma die Daten für das
eigene Dashboard (value/scripts/dashboard.py).

Ablauf (einmal pro Tag, danach aus dem Zwischenspeicher .cache/stocks):
  1. Tickerliste der SEC + S&P-500-Liste (Wikipedia, Rückfall: data/sp500.txt)
  2. Alle Finanzdaten der SEC in einer Datei (companyfacts.zip, ca. 1 GB)
  3. Kurse von Yahoo Finance
  4. Punktzahl je Firma, Dashboard-Daten je Firma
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
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VALUE = ROOT / "value"
SCRIPTS = VALUE / "scripts"
CACHE = ROOT / ".cache" / "stocks"
VERSION = "1"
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
          cur: str, branche: str | None) -> dict:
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
        pe = mc / NI[-1] if NI[-1] and NI[-1] > 0 else None
        pb = mc / EK[-1] if EK[-1] and EK[-1] > 0 else None
        dps = _f(rows[-1].get("dividende_je_aktie"))
        d.update(fcf_yield=fy, pe=pe, pb=pb, div_yield=(dps / price) if dps and price else None)
        P = (_step(fy, [(0.08, 10), (0.06, 8), (0.04, 6), (0.02, 3)]) or 0) \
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
           "try{if(D.quelle_typ==='sec'){s.textContent='Automatisch aus den SEC-Daten (10-K). Tiefenanalyse mit deinen Agenten in VS Code.';"
           "var f=document.querySelector('footer');if(f)f.textContent='Quelle: SEC-Finanzdaten (XBRL) der Jahresberichte, automatisch übernommen · Analysehilfe, keine Anlageberatung.';}"
           "else{s.textContent='Tiefenanalyse aus deinen eigenen Auswertungen der Geschäftsberichte.';}document.title=D.ticker+' – Dashboard';}catch(e){}})();</script>")
    html = dsh.VORLAGE.replace("const D = __DATEN__;", "const D = " + loader + ";").replace("__TITEL__", "Dashboard")
    html = html.replace("<body>", "<body>" + bar, 1).replace("</body>", fix + "</body>", 1)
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
            "k": {k: r4(d.get(k)) for k in ("u_cagr", "eps_cagr", "fcf_ni", "roe", "roic", "int_cov", "nd_ebitda",
                                           "debt_fcf", "fcf_yield", "pe", "pb", "div_yield", "capex_u", "ebit_margin")},
            "dec": d.get("declines"), "dg": d.get("div_growth")}


# ----------------------------------------------------------------------------
def build(out_dir: Path, data_dir: Path, now: dt.datetime, ua: str | None, force: bool = False) -> dict | None:
    """Schreibt out_dir/stocks.json und out_dir/value/… . Gibt eine kurze Zusammenfassung zurück."""
    site = CACHE / "site"
    meta_p = CACHE / "meta.json"
    try:
        (CACHE / "rebuilt").unlink()
    except OSError:
        pass
    try:
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        meta = {}
    age_h = (now.timestamp() - meta.get("ts", 0)) / 3600
    rebuild = force or meta.get("version") != VERSION or age_h > MAX_AGE_H or not (site / "stocks.json").exists()

    if rebuild and ua:
        log("Stocks: kompletter Neuaufbau …")
        CACHE.mkdir(parents=True, exist_ok=True)
        if site.exists():
            shutil.rmtree(site)
        (site / "value" / "d").mkdir(parents=True)
        ticks = get_tickers(ua)
        log(f"  {len(ticks)} Firmen an US-Börsen")
        sp = get_sp500(data_dir, ua)
        zpath = download_facts(ua, CACHE / "companyfacts.zip")
        by_cik = {x["cik"]: x for x in ticks}
        extracted = {}
        import sec_daten
        for i, (cik, cf) in enumerate(iter_facts(zpath, list(by_cik))):
            try:
                res = sec_daten.extract(cf)
            except Exception as e:
                log(f"  {by_cik[cik]['ticker']}: übersprungen ({e})")
                continue
            if res and len(res["rows"]) >= 2 and int(res["rows"][-1]["jahr"]) >= now.year - 2:
                extracted[by_cik[cik]["ticker"]] = (by_cik[cik], res)
            if i % 1000 == 0:
                log(f"  SEC-Daten gelesen: {i}")
        log(f"  Firmen mit aktuellen Jahreszahlen: {len(extracted)}")
        prices = get_last_prices(sorted(extracted))
        log(f"  Kurse: {len(prices)}")
        out_rows = []
        for t, (info, res) in extracted.items():
            px, pdate = prices.get(t, (None, ""))
            s = score(res["rows"], res["schulden"], px, res["aktien_aktuell"], res["waehrung"], res["branche"])
            markt = None
            if px and res["aktien_aktuell"] and res["waehrung"] == "USD":
                markt = {"datum": pdate, "kurs": px, "aktien": round(res["aktien_aktuell"], 3),
                         "boersenwert": round(px * res["aktien_aktuell"], 1), "waehrung": "USD",
                         "quelle": "Kurs: Yahoo Finance, Aktienzahl: SEC"}
            try:
                D = dashboard_data(t, res["rows"], res["schulden"], markt, False)
                (site / "value" / "d" / f"{t}.json").write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            except Exception as e:
                log(f"  Dashboard {t}: {e}")
            out_rows.append(_row(t, info["name"], info["exchange"], t in sp, s, res["rows"], px, pdate, False))
        (site / "stocks.json").write_text(json.dumps({"generated": now.isoformat(timespec="minutes"), "rows": out_rows},
                                                     ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        meta = {"version": VERSION, "ts": now.timestamp(), "built": now.isoformat(timespec="minutes")}
        meta_p.write_text(json.dumps(meta), encoding="utf-8")
        (CACHE / "rebuilt").write_text("1", encoding="utf-8")
        try:
            os.remove(zpath)
        except OSError:
            pass
    elif not (site / "stocks.json").exists():
        log("Stocks: noch keine Daten und kein SEC_USER_AGENT – übersprungen.")
        return None
    else:
        log(f"Stocks: aus dem Zwischenspeicher ({age_h:.1f} Std. alt)")

    # In die Website kopieren
    dst = out_dir / "value"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(site / "value", dst)
    data = json.loads((site / "stocks.json").read_text(encoding="utf-8"))
    rows = {r["t"]: r for r in data["rows"]}
    # S&P-Kennzeichen bei jedem Lauf frisch (eine kleine Datei, unabhängig vom Zwischenspeicher)
    sp_now = get_sp500(data_dir, ua) if ua else (set((data_dir / "sp500.txt").read_text(encoding="utf-8").split())
                                                if (data_dir / "sp500.txt").exists() else set())
    if sp_now:
        for r in rows.values():
            r["sp"] = r["t"] in sp_now

    # Tiefenanalysen bei jedem Lauf frisch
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
            s = score(drows, dsch, px, sh, cur, None)
            D = dashboard_data(t, drows, dsch, markt, True)
            (dst / "d" / f"{t}.json").write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            rows[t] = _row(t, old.get("n") or str(drows[0].get("firma") or t), old.get("ex", ""), old.get("sp", False),
                           s, drows, px, old.get("pd", ""), True)
        except Exception as e:
            log(f"  Tiefenanalyse {t}: {e}")
    data["rows"] = list(rows.values())
    (out_dir / "stocks.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    try:
        (dst / "dashboard.html").write_text(viewer_html(), encoding="utf-8")
    except Exception as e:
        log(f"  Dashboard-Seite nicht erstellt: {e}")
    rated = sum(1 for r in data["rows"] if r["sc"] is not None)
    log(f"Stocks: {len(data['rows'])} Firmen, davon {rated} mit Punktzahl, {len(deep_tickers())} Tiefenanalysen")
    return {"count": len(data["rows"]), "rated": rated}
