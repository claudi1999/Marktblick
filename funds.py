"""
Funds-Tab für Marktblick: ETFs finden, bewerten und vergleichen.

Quellen (kostenlos):
  - US-ETFs: Nasdaq-Verzeichnis aller in den USA gehandelten Wertpapiere (Spalte ETF = Y)
  - Schweiz/Europa: eigene Liste data/etf_europa.txt (erweiterbar, ein Yahoo-Ticker pro Zeile)
  - Kurse (wöchentlich, 5 Jahre) und Details (Gebühr, Grösse, Alter, Dividenden, Top-10) von Yahoo Finance

Die Details werden im Wechsel geholt (pro Lauf nur ein Teil, je ETF höchstens einmal pro Woche),
damit Yahoo nicht blockiert. Bis alle Details da sind, fehlen bei manchen ETFs einzelne Säulen.

Fonds-Punktzahl (0–100) mit den gemeinsam festgelegten Säulen:
  Kosten 25 · Rendite pro Risiko 20 · Dividende 20 (nur ausschüttende ETFs) · Grösse 15 · Erfahrung 10 · Streuung 10
Fehlt eine Säule (z. B. Dividende bei thesaurierenden ETFs), wird auf die übrigen Säulen umgerechnet.
"""
from __future__ import annotations

import datetime as dt
import gzip
import json
import math
import os
import re
import shutil
import statistics
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".cache" / "funds"
NASDAQ_URL = "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqtraded.txt"
PRICE_MAX_AGE_H = 20
DETAIL_MAX_AGE_D = 7
DETAIL_BUDGET_MIN = 12
DETAIL_MAX_PER_RUN = 900
VERSION = "1"

LEVERAGED = re.compile(r"\b(2x|3x|-1x|-2x|-3x|ultra|ultrapro|leveraged|inverse|short|bear|daily .*(bull|bear)|"
                       r"bull \dx|bear \dx|1\.5x|1\.25x)\b", re.I)

# Themen wie bei Winston: (Gruppe, Name, Suchmuster in Name/Kategorie)
THEMES = [
    ("Stil", "Quality", r"\bquality\b"),
    ("Stil", "Momentum", r"\bmomentum\b"),
    ("Stil", "Value", r"\bvalue\b"),
    ("Stil", "Growth", r"\bgrowth\b(?!.*dividend)"),
    ("Themen", "AI", r"\b(artificial intelligence|\bai\b|a\.i\.)"),
    ("Themen", "Halbleiter", r"semiconductor|\bsemi\b|chip"),
    ("Themen", "Verteidigung", r"defen[cs]e|aerospace"),
    ("Themen", "Energie", r"\benergy\b(?!.*clean)|oil|\bgas\b|exploration"),
    ("Themen", "Nuklear", r"nuclear"),
    ("Themen", "Uran", r"uranium"),
    ("Themen", "Gold", r"\bgold\b(?!.*min)"),
    ("Themen", "Silber", r"\bsilver\b(?!.*min)"),
    ("Themen", "Kupfer", r"\bcopper\b(?!.*min)"),
    ("Themen", "Goldminen", r"gold min|junior gold|gold explor"),
    ("Themen", "Silberminen", r"silver min"),
    ("Themen", "Kupferminen", r"copper min"),
    ("Themen", "Bitcoin / Krypto", r"bitcoin|ether|crypto|blockchain|digital asset"),
    ("Themen", "Cybersecurity", r"cyber"),
    ("Themen", "Robotik", r"robot|automation"),
    ("Themen", "Raumfahrt", r"\bspace\b"),
    ("Themen", "Lithium / E-Autos", r"lithium|battery|electric vehicle|\bev\b"),
    ("Themen", "Saubere Energie", r"clean energy|solar|wind|renewable|hydrogen"),
    ("Themen", "Quantencomputing", r"quantum"),
    ("Themen", "Infrastruktur", r"infrastructure"),
    ("Themen", "Biotech", r"biotech|genomic"),
    ("Themen", "Gesundheit", r"health ?care|medical|pharma"),
    ("Themen", "Bau", r"homebuild|construction"),
    ("Themen", "Industrie", r"industrial"),
    ("Themen", "Basiskonsum", r"consumer staples"),
    ("Themen", "Zykl. Konsum", r"consumer discretionary"),
    ("Themen", "Finanzen", r"financial|\bbank"),
    ("Themen", "Versorger", r"utilit"),
    ("Themen", "Technologie", r"technology|\btech\b|nasdaq[- ]?100|internet|software"),
    ("Themen", "Rohstoffe", r"materials|commodit|metals"),
    ("Einkommen", "Covered Call", r"covered call|buy-?write|option income|premium income|enhanced income"),
    ("Einkommen", "Dividende", r"dividend|high yield equity|income"),
    ("Einkommen", "Dividendenwachstum", r"dividend growth|dividend appreciation|aristocrat|dividend grower"),
    ("Einkommen", "Immobilien (REITs)", r"\breit|real estate"),
    ("Einkommen", "Anleihen", r"\bbond|fixed income|aggregate|corporate|municipal|high yield(?! equity)|credit|clo\b"),
    ("Einkommen", "Staatsanleihen", r"treasur|government bond|gilt|bund|\bt-bill"),
    ("Märkte", "USA Large Cap", r"s&p 500|large[- ]cap|russell 1000|total (us )?(stock )?market|\bdow\b"),
    ("Märkte", "USA Small Cap", r"small[- ]cap|russell 2000|smallcap"),
    ("Märkte", "Europa", r"europe|euro ?stoxx|stoxx|emu\b"),
    ("Märkte", "Grossbritannien", r"ftse 100|ftse 250|\buk\b|united kingdom"),
    ("Märkte", "Schweiz", r"\bsmi\b|\bspi\b|swiss|switzerland|\(ch\)"),
    ("Märkte", "Japan", r"japan|nikkei|topix"),
    ("Märkte", "China", r"china|chinese|hang seng|csi 300"),
    ("Märkte", "Indien", r"india"),
    ("Märkte", "Schwellenländer", r"emerging"),
    ("Märkte", "Welt", r"\bworld\b|all[- ]world|acwi|global|total world"),
]
THEME_RE = [(g, n, re.compile(p, re.I)) for g, n, p in THEMES]


def log(*a):
    print(*a, flush=True)


def market_of(sym: str) -> str:
    s = sym.upper()
    if s.endswith(".SW"):
        return "CH"
    if s.endswith(".L"):
        return "UK"
    if re.search(r"\.(DE|AS|PA|MI|F|MC|BR|VI)$", s):
        return "EU"
    return "US"


# ----------------------------------------------------------------------------
# Daten holen (im Test ersetzt)
# ----------------------------------------------------------------------------
def get_us_etfs() -> list[dict]:
    import requests
    r = requests.get(NASDAQ_URL, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    lines = r.text.splitlines()
    head = lines[0].split("|")
    idx = {h: i for i, h in enumerate(head)}
    out = []
    for ln in lines[1:]:
        p = ln.split("|")
        if len(p) < len(head):
            continue
        if p[idx["ETF"]] != "Y" or p[idx["Test Issue"]] == "Y":
            continue
        sym = p[idx["Symbol"]].strip().replace(".", "-")
        if not re.match(r"^[A-Z]{1,5}(-[A-Z])?$", sym):
            continue
        out.append({"t": sym, "n": p[idx["Security Name"]].strip(), "dom": "USA"})
    return out


def read_europe_list(data_dir: Path) -> list[dict]:
    """data/etf_europa.txt: 'TICKER  DOMIZIL  # Name' – Domizil optional (IE, LU, CH, DE, FR)."""
    p = data_dir / "etf_europa.txt"
    if not p.exists():
        p.write_text(DEFAULT_EUROPE, encoding="utf-8")
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        body, _, name = line.partition("#")
        parts = body.split()
        if not parts:
            continue
        out.append({"t": parts[0].upper(), "n": name.strip(), "dom": {"IE": "Irland", "LU": "Luxemburg", "CH": "Schweiz",
                                                                     "DE": "Deutschland", "FR": "Frankreich"}.get(
            parts[1].upper(), parts[1]) if len(parts) > 1 else ""})
    return out


def get_weekly(tickers: list[str]) -> dict[str, dict]:
    """Wöchentliche Kurse 5 Jahre: {'adj': [(datum, kurs inkl. Dividenden)], 'close': [(datum, kurs)]}"""
    import pandas as pd
    import yfinance as yf
    out = {}
    for i in range(0, len(tickers), 200):
        chunk = tickers[i:i + 200]
        try:
            df = yf.download(chunk, period="5y", interval="1wk", auto_adjust=False, progress=False,
                             group_by="ticker", threads=True)
        except Exception as e:
            log(f"  ETF-Kurse {chunk[0]} …: {e}")
            continue
        for t in chunk:
            try:
                sub = df[t] if isinstance(df.columns, pd.MultiIndex) else df
                a, c = sub["Adj Close"].dropna(), sub["Close"].dropna()
                if len(a) >= 8:
                    out[t] = {"adj": [(d.strftime("%Y-%m-%d"), round(float(v), 4)) for d, v in a.items()],
                              "close": [(d.strftime("%Y-%m-%d"), round(float(v), 4)) for d, v in c.items()]}
            except (KeyError, TypeError):
                pass
        if i % 1000 == 0:
            log(f"  ETF-Kurse {min(i + 200, len(tickers))}/{len(tickers)}")
    return out


class RateLimited(Exception):
    pass


def get_details(sym: str) -> dict:
    """Gebühr, Grösse, Alter, Kategorie, Anbieter, Dividenden (10 J.), Top-10 einer ETF von Yahoo Finance."""
    import yfinance as yf
    try:
        tk = yf.Ticker(sym)
        info = tk.info or {}
    except Exception as e:
        if "rate" in str(e).lower() or "too many" in str(e).lower():
            raise RateLimited(str(e))
        return {"ok": False}
    ter = info.get("netExpenseRatio")
    if ter is None:
        ter = info.get("annualReportExpenseRatio")
    if ter is not None:
        ter = float(ter)
        if ter < 0.01:          # als Anteil statt Prozent geliefert
            ter *= 100
    d = {"ok": True, "name": info.get("longName") or info.get("shortName"), "ter": ter,
         "aum": info.get("totalAssets") or info.get("netAssets"), "cat": info.get("category"),
         "fam": info.get("fundFamily"), "cur": info.get("currency"), "inc": info.get("fundInceptionDate"),
         "qt": info.get("quoteType")}
    try:
        div = tk.dividends
        d["div"] = [(i.strftime("%Y-%m-%d"), round(float(v), 6)) for i, v in div.items()
                    if i.year >= dt.date.today().year - 11]
    except Exception:
        d["div"] = []
    try:
        th = tk.funds_data.top_holdings
        d["top"] = [[str(s), str(r.get("Name", s)), round(float(r.get("Holding Percent", 0)), 5)]
                    for s, r in th.iterrows()][:10]
    except Exception:
        d["top"] = []
    return d


# ----------------------------------------------------------------------------
# Rechnen
# ----------------------------------------------------------------------------
def _ret(series, weeks):
    if len(series) <= weeks:
        return None
    a, b = series[-weeks - 1][1], series[-1][1]
    return b / a - 1 if a else None


def perf(px: dict) -> dict:
    adj = px["adj"]
    r1, r3, r5 = _ret(adj, 52), _ret(adj, 156), _ret(adj, 260)
    w = [b[1] / a[1] - 1 for a, b in zip(adj[-157:], adj[-156:]) if a[1]]
    vol = statistics.pstdev(w) * math.sqrt(52) if len(w) >= 26 else None
    r3a = (1 + r3) ** (1 / 3) - 1 if r3 is not None and r3 > -1 else None
    close = px["close"]
    sub5 = (close[-1][1] / close[0][1] - 1) if len(close) >= 200 and close[0][1] else None
    return {"r1": r1, "r3": r3a, "r5": r5, "vol": vol, "rr": (r3a / vol) if r3a is not None and vol else None,
            "px": close[-1][1], "pxd": close[-1][0], "sub5": sub5}


def dividend_stats(div: list, price: float | None, today: dt.date) -> dict:
    if not div:
        return {"dist": "T"}
    last15 = (today - dt.timedelta(days=455)).isoformat()
    if not any(d >= last15 for d, _ in div):
        return {"dist": "T"}
    y12 = (today - dt.timedelta(days=365)).isoformat()
    ttm = sum(v for d, v in div if d >= y12)
    n12 = sum(1 for d, _ in div if d >= y12)
    freq = "monatlich" if n12 >= 10 else "quartalsweise" if n12 >= 3 else "halbjährlich" if n12 == 2 else "jährlich"
    yearly = {}
    for d, v in div:
        yearly[int(d[:4])] = yearly.get(int(d[:4]), 0) + v
    full = [y for y in sorted(yearly) if y < today.year]
    g5 = None
    if len(full) >= 6 and yearly[full[-6]] > 0 and yearly[full[-1]] > 0:
        g5 = (yearly[full[-1]] / yearly[full[-6]]) ** (1 / 5) - 1
    last10 = full[-10:]
    cuts = sum(1 for a, b in zip(last10, last10[1:]) if yearly[b] < yearly[a] * 0.9)
    return {"dist": "A", "dy": (ttm / price) if price else None, "freq": freq, "g5": g5, "cuts": cuts,
            "years": len(last10)}


def themes_of(text: str) -> list[str]:
    return [n for g, n, r in THEME_RE if r.search(text or "")]


def _step(x, steps):
    if x is None:
        return None
    for s, p in steps:
        if x >= s:
            return p
    return 0


def score(f: dict, rr_pct: float | None) -> dict:
    P = {}
    ter = f.get("ter")
    P["K"] = None if ter is None else 25 if ter <= 0.10 else 20 if ter <= 0.20 else 14 if ter <= 0.40 else 7 if ter <= 0.75 else 0
    P["R"] = None if rr_pct is None else round(rr_pct * 20)
    if f.get("dist") == "A":
        dy = f.get("dy")
        h = None if dy is None else 2 if dy > 0.08 else 8 if dy >= 0.03 and dy <= 0.06 else 5 if (0.02 <= dy < 0.03 or 0.06 < dy <= 0.08) else 2 if dy >= 0.01 else 0
        g = None if f.get("g5") is None else _step(f["g5"], [(0.07, 5), (0.03, 3), (0.0, 1)])
        c = None if f.get("years", 0) < 4 else 4 if f["cuts"] == 0 else 3 if f["cuts"] == 1 else 1 if f["cuts"] == 2 else 0
        s = None if f.get("sub5") is None else 3 if f["sub5"] >= 0 else 1 if f["sub5"] >= -0.10 else 0
        parts = [(h, 8), (g, 5), (c, 4), (s, 3)]
        have = [(v, m) for v, m in parts if v is not None]
        P["D"] = round(sum(v for v, _ in have) / sum(m for _, m in have) * 20) if have and h is not None else None
    else:
        P["D"] = None
    aum = f.get("aum")
    P["G"] = None if not aum else 15 if aum >= 10e9 else 11 if aum >= 1e9 else 7 if aum >= 250e6 else 3 if aum >= 50e6 else 0
    age = f.get("age")
    P["E"] = None if age is None else 10 if age >= 10 else 7 if age >= 5 else 4 if age >= 3 else 1 if age >= 1 else 0
    top = f.get("top") or []
    w10 = sum(x[2] for x in top) if top else None
    single = bool(top) and len(top) <= 2 and w10 and w10 > 0.9
    P["S"] = None if w10 is None or single else 10 if w10 <= 0.20 else 7 if w10 <= 0.35 else 4 if w10 <= 0.50 else 2 if w10 <= 0.70 else 0
    MAX = {"K": 25, "R": 20, "D": 20, "G": 15, "E": 10, "S": 10}
    have = {k: v for k, v in P.items() if v is not None}
    if "K" not in have and "G" not in have:
        return {"sc": None, "lab": "Daten folgen", "p": P}
    sc = round(sum(have.values()) / sum(MAX[k] for k in have) * 100)
    lab = "Hervorragend" if sc >= 85 else "Gut" if sc >= 70 else "Solide" if sc >= 50 else "Schwach"
    warn = []
    if f.get("dy") and f["dy"] > 0.08:
        warn.append("Ausschüttung über 8 % – oft aus Optionsprämien oder Substanz")
    if f.get("lev"):
        warn.append("Gehebelt oder invers – für kurzfristiges Trading gebaut, nicht zum Halten")
    if f.get("aum") and f["aum"] < 50e6:
        warn.append("Sehr kleiner Fonds – erhöhtes Risiko einer Schliessung")
    return {"sc": sc, "lab": lab, "p": P, "warn": warn}


def look_through(top: list, stock_scores: dict) -> tuple:
    if not top:
        return None, None
    cov = [(stock_scores[s.upper().replace(".", "-")], w) for s, _, w in top
           if stock_scores.get(s.upper().replace(".", "-")) is not None]
    if not cov:
        return None, 0.0
    tw = sum(w for _, w in cov)
    return round(sum(sc * w for sc, w in cov) / tw), round(tw, 4)


# ----------------------------------------------------------------------------
def _load_json(p: Path, default):
    try:
        with gzip.open(p, "rt", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _save_json(p: Path, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(p, "wt", encoding="utf-8") as f:
        json.dump(obj, f, separators=(",", ":"))


def build(out_dir: Path, data_dir: Path, now: dt.datetime, online: bool = True) -> dict | None:
    CACHE.mkdir(parents=True, exist_ok=True)
    try:
        (CACHE / "rebuilt").unlink()
    except OSError:
        pass
    meta = _load_json(CACHE / "meta.json.gz", {})
    universe = _load_json(CACHE / "universe.json.gz", [])
    prices = _load_json(CACHE / "prices.json.gz", {})
    details = _load_json(CACHE / "details.json.gz", {})
    changed = False
    age_h = (now.timestamp() - meta.get("prices_ts", 0)) / 3600

    if online and (age_h > PRICE_MAX_AGE_H or meta.get("version") != VERSION or not universe):
        log("Funds: Verzeichnis und Kurse …")
        try:
            us = get_us_etfs()
            log(f"  US-ETFs: {len(us)}")
        except Exception as e:
            log(f"  US-Verzeichnis nicht abrufbar: {e}")
            us = [u for u in universe if market_of(u["t"]) == "US"]
        eu = read_europe_list(data_dir)
        universe = us + eu
        prices_new = get_weekly([u["t"] for u in universe])
        if len(prices_new) > 0.5 * len(prices or {1: 1}) or not prices:
            prices = prices_new
        log(f"  Kurse: {len(prices)}")
        meta.update(version=VERSION, prices_ts=now.timestamp())
        changed = True
    elif not universe:
        log("Funds: keine Daten und offline – übersprungen.")
        return None

    if online:
        # Details im Wechsel: zuerst nie geholte, dann die ältesten; grosse Fonds (laut Kursdaten) zuerst
        today = now.date()
        due = []
        for u in universe:
            if u["t"] not in prices:
                continue
            d = details.get(u["t"])
            age = (today - dt.date.fromisoformat(d["upd"])).days if d and d.get("upd") else 999
            if age >= DETAIL_MAX_AGE_D:
                due.append((age, u["t"]))
        due.sort(reverse=True)
        t0, n = time.monotonic(), 0
        log(f"Funds: Details fällig für {len(due)} ETFs")
        for _, t in due[:DETAIL_MAX_PER_RUN]:
            if time.monotonic() - t0 > DETAIL_BUDGET_MIN * 60:
                break
            try:
                d = get_details(t)
            except RateLimited:
                log("  Yahoo bremst – Rest folgt beim nächsten Lauf.")
                break
            d["upd"] = today.isoformat()
            details[t] = d
            n += 1
            changed = True
            time.sleep(0.25)
        log(f"  Details aktualisiert: {n}")

    if changed:
        _save_json(CACHE / "meta.json.gz", meta)
        _save_json(CACHE / "universe.json.gz", universe)
        _save_json(CACHE / "prices.json.gz", prices)
        _save_json(CACHE / "details.json.gz", details)
        (CACHE / "rebuilt").write_text("1", encoding="utf-8")

    # Value-Punktzahlen aus dem Stocks-Tab für die Spalte "Value Top-10"
    stock_scores = {}
    sp = out_dir / "stocks.json"
    if sp.exists():
        for r in json.loads(sp.read_text(encoding="utf-8")).get("rows", []):
            stock_scores[r["t"]] = r.get("sc")

    today = now.date()
    funds = []
    for u in universe:
        t = u["t"]
        px = prices.get(t)
        if not px:
            continue
        d = details.get(t, {})
        name = d.get("name") or u.get("n") or t
        f = {"t": t, "n": name, "mk": market_of(t), "dom": u.get("dom") or "", "cat": d.get("cat"), "fam": d.get("fam"),
             "cur": d.get("cur") or ("USD" if market_of(t) == "US" else ""), "ter": d.get("ter"), "aum": d.get("aum"),
             "top": d.get("top") or [], "upd": d.get("upd")}
        f["lev"] = bool(LEVERAGED.search(name))
        inc = d.get("inc")
        f["age"] = round((now.timestamp() - inc) / (365.25 * 86400), 1) if isinstance(inc, (int, float)) and inc > 0 else None
        f.update(perf(px))
        f.update(dividend_stats(d.get("div") or [], f["px"], today))
        f["th"] = themes_of(f"{name} {d.get('cat') or ''}")
        funds.append(f)

    # Rendite pro Risiko: Rang innerhalb des Hauptthemas (sonst innerhalb aller Fonds)
    groups = {}
    for f in funds:
        if f.get("rr") is not None and not f["lev"]:
            groups.setdefault(f["th"][0] if f["th"] else "_", []).append(f["rr"])
    allrr = sorted(x for v in groups.values() for x in v)

    def pct(f):
        if f.get("rr") is None:
            return None
        g = sorted(groups.get(f["th"][0] if f["th"] else "_", []))
        ref = g if len(g) >= 5 else allrr
        if not ref:
            return None
        below = sum(1 for x in ref if x < f["rr"])
        return below / max(1, len(ref) - 1) if len(ref) > 1 else 0.5

    rows = []
    fdir = out_dir / "f"
    if fdir.exists():
        shutil.rmtree(fdir)
    fdir.mkdir(parents=True)
    for f in funds:
        s = score(f, pct(f))
        vt, vtc = look_through(f["top"], stock_scores)
        r4 = lambda x: None if x is None else round(x, 4)
        row = {"t": f["t"], "n": f["n"], "mk": f["mk"], "dom": f["dom"], "lev": f["lev"], "th": f["th"],
               "sc": s["sc"], "lab": s["lab"], "p": s["p"], "w": s.get("warn", []),
               "ter": r4(f["ter"]), "aum": None if not f["aum"] else round(f["aum"]), "r1": r4(f["r1"]), "r3": r4(f["r3"]),
               "vol": r4(f["vol"]), "dy": r4(f.get("dy")), "dist": f["dist"], "freq": f.get("freq"), "g5": r4(f.get("g5")),
               "cuts": f.get("cuts"), "sub5": r4(f.get("sub5")), "age": f["age"], "cat": f["cat"], "fam": f["fam"],
               "cur": f["cur"], "px": f["px"], "pxd": f["pxd"], "vt": vt, "vtc": vtc, "top": f["top"], "upd": f["upd"]}
        rows.append(row)
        adj = prices[f["t"]]["adj"]
        (fdir / f"{f['t']}.json").write_text(json.dumps({"t": f["t"], "adj": adj}, separators=(",", ":")), encoding="utf-8")
    # Alle Positionen der US-ETFs (SEC N-PORT, vierteljährlich)
    try:
        import holdings
        hinfo = holdings.build(out_dir, now, online, {r["t"] for r in rows if r["mk"] == "US"})
        for r in rows:
            if r["t"] in hinfo:
                r["hn"], r["hd"] = hinfo[r["t"]]
    except Exception as e:
        log(f"  Alle Positionen übersprungen: {e}")
    themes = [[g, n] for g, n, _ in THEMES]
    (out_dir / "funds.json").write_text(json.dumps({"generated": now.isoformat(timespec="minutes"), "themes": themes,
                                                    "rows": rows}, ensure_ascii=False, separators=(",", ":")),
                                        encoding="utf-8")
    rated = sum(1 for r in rows if r["sc"] is not None)
    withd = sum(1 for r in rows if r["upd"])
    log(f"Funds: {len(rows)} ETFs, {rated} mit Punktzahl, Details für {withd}")
    return {"count": len(rows), "rated": rated}


DEFAULT_EUROPE = """# Schweizer und europäische ETFs (UCITS), die Marktblick zusätzlich zu allen US-ETFs bewertet.
# Eine Zeile pro ETF:  YAHOO-TICKER  DOMIZIL  # Name
# Domizil: IE = Irland, LU = Luxemburg, CH = Schweiz, DE = Deutschland, FR = Frankreich
# Börsenkürzel bei Yahoo: .SW = SIX Swiss Exchange, .L = London, .DE = Xetra, .AS = Amsterdam
# Du kannst jederzeit Zeilen ergänzen. Stimmt ein Ticker nicht, wird er einfach übersprungen.

# --- SIX Swiss Exchange ---
CSSPX.SW   IE   # iShares Core S&P 500 UCITS ETF
CSNDX.SW   IE   # iShares Nasdaq 100 UCITS ETF
VWRL.SW    IE   # Vanguard FTSE All-World UCITS ETF (ausschüttend)
EIMI.SW    IE   # iShares Core MSCI EM IMI UCITS ETF
CHSPI.SW   CH   # iShares Core SPI (CH)
CSSMI.SW   CH   # iShares SMI (CH)
CHDVD.SW   CH   # iShares Swiss Dividend (CH)
SPICHA.SW  CH   # UBS ETF (CH) SPI
ZGLD.SW    CH   # ZKB Gold ETF
ZSIL.SW    CH   # ZKB Silver ETF

# --- Xetra ---
EUNL.DE    IE   # iShares Core MSCI World UCITS ETF
VWCE.DE    IE   # Vanguard FTSE All-World UCITS ETF (thesaurierend)
SXR8.DE    IE   # iShares Core S&P 500 UCITS ETF
IS3N.DE    IE   # iShares Core MSCI EM IMI UCITS ETF
XDWD.DE    IE   # Xtrackers MSCI World UCITS ETF
SPPW.DE    IE   # SPDR MSCI World UCITS ETF

# --- London / Amsterdam ---
VUSA.L     IE   # Vanguard S&P 500 UCITS ETF (ausschüttend)
VWRL.L     IE   # Vanguard FTSE All-World UCITS ETF (ausschüttend)
CSPX.L     IE   # iShares Core S&P 500 UCITS ETF
SWDA.L     IE   # iShares Core MSCI World UCITS ETF
ISF.L      IE   # iShares Core FTSE 100 UCITS ETF
IWDA.AS    IE   # iShares Core MSCI World UCITS ETF
"""
