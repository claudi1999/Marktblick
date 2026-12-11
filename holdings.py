"""
Vollständige Positionen der US-ETFs aus den SEC-Daten (Formular N-PORT).

Die SEC veröffentlicht die N-PORT-Daten einmal pro Quartal als grosse ZIP-Datei
(https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets). Darin meldet jeder US-Fonds
sein komplettes Portfolio zum Ende eines Quartalsmonats. Die Daten sind deshalb meist 2–4 Monate alt.

Ablauf:
  - höchstens einmal pro Woche prüfen, ob es ein neueres Quartal gibt; nur dann die ZIP-Datei laden
  - ETF-Ticker -> SEC-Serie über company_tickers_mf.json
  - je ETF die neuste Meldung, Positionen nach Gewicht (höchstens 1'000, der Rest zusammengefasst)
  - Ergebnis im Zwischenspeicher .cache/holdings/, auf der Website als f/h/<TICKER>.json

Europäische/Schweizer ETFs (UCITS) melden nicht an die SEC – dort bleiben die 10 grössten Positionen von Yahoo.
"""
from __future__ import annotations

import csv
import datetime as dt
import gzip
import heapq
import io
import json
import os
import re
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / ".cache" / "holdings"
ZIP_URLS = ["https://www.sec.gov/files/dera/data/form-n-port-data-sets/{q}_nport.zip",
            "https://dcm.sec.gov/files/dera/data/form-n-port-data-sets/{q}_nport.zip"]
MF_TICKERS = "https://www.sec.gov/files/company_tickers_mf.json"
MAX_ROWS = 1000
CHECK_DAYS = 7
VERSION = "1"

ANLAGEKLASSE = {"EC": "Aktie", "EP": "Vorzugsaktie", "DBT": "Anleihe", "ABS-MBS": "Hypothekenpapier",
                "ABS-O": "Verbriefung", "ABS-CBDO": "Verbriefung", "ABS-APCP": "Verbriefung", "STIV": "Liquidität/Geldmarkt",
                "RE": "Immobilien", "LON": "Kredit", "COMM": "Rohstoff", "DCO": "Derivat", "DCR": "Derivat",
                "DE": "Derivat", "DFE": "Devisen-Derivat", "DIR": "Zins-Derivat", "DO": "Derivat", "SN": "Strukturiertes Produkt",
                "OTHER": "Sonstiges"}

csv.field_size_limit(min(sys.maxsize, 2 ** 31 - 1))


def log(*a):
    print(*a, flush=True)


# ----------------------------------------------------------------------------
def _quartale(today: dt.date, n: int = 5) -> list[str]:
    """Abgeschlossene Quartale, neustes zuerst: z. B. ['2026q3', '2026q2', ...]."""
    y, q = today.year, (today.month - 1) // 3 + 1
    out = []
    for _ in range(n):
        q -= 1
        if q == 0:
            y, q = y - 1, 4
        out.append(f"{y}q{q}")
    return out


def _session(ua: str):
    import requests
    s = requests.Session()
    s.headers.update({"User-Agent": ua, "Accept-Encoding": "gzip, deflate"})
    return s


def _download(s, q: str, ziel: Path) -> bool:
    for url in ZIP_URLS:
        u = url.format(q=q)
        try:
            with s.get(u, stream=True, timeout=120) as r:
                if r.status_code != 200:
                    continue
                n = 0
                with open(ziel, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
                        n += len(chunk)
                log(f"  N-PORT {q}: {n / 1e6:.0f} MB von {u.split('/')[2]}")
                return zipfile.is_zipfile(ziel)
        except Exception as e:
            log(f"  N-PORT {q}: {u.split('/')[2]} nicht erreichbar ({str(e)[:80]})")
    return False


def _serien(s) -> tuple[dict, dict]:
    """ETF-/Fonds-Ticker -> SEC-Serie bzw. (bei Unit Investment Trusts ohne Serie) -> CIK."""
    r = s.get(MF_TICKERS, timeout=60)
    r.raise_for_status()
    j = r.json()
    f = j.get("fields") or ["cik", "seriesId", "classId", "symbol"]
    i_cik, i_ser, i_sym = f.index("cik"), f.index("seriesId"), f.index("symbol")
    by_series, by_cik = {}, {}
    for row in j.get("data", []):
        sym = str(row[i_sym] or "").upper().strip()
        if not sym:
            continue
        ser = str(row[i_ser] or "").strip()
        if ser:
            by_series.setdefault(ser, set()).add(sym)
        else:
            by_cik.setdefault(str(int(row[i_cik])), set()).add(sym)
    return by_series, by_cik


def _tabelle(z: zipfile.ZipFile, name: str):
    """Zeilen einer Tabelle als dict (Spaltennamen aus der Kopfzeile)."""
    kandidaten = [m for m in z.namelist() if re.search(rf"(^|/){name}\.(tsv|txt|csv)$", m, re.I)]
    if not kandidaten:
        kandidaten = [m for m in z.namelist() if re.search(rf"(^|/){name}[^/]*$", m, re.I) and not m.endswith("/")]
    if not kandidaten:
        raise RuntimeError(f"Tabelle {name} nicht in der ZIP-Datei ({', '.join(z.namelist()[:8])} …)")
    with z.open(kandidaten[0]) as raw:
        rd = csv.reader(io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline=""),
                        delimiter="\t", quoting=csv.QUOTE_NONE)
        kopf = [h.strip().upper() for h in next(rd)]
        if "ACCESSION_NUMBER" not in kopf and "HOLDING_ID" not in kopf:
            raise RuntimeError(f"Tabelle {name}: unerwartete Kopfzeile {kopf[:6]}")
        for zeile in rd:
            yield dict(zip(kopf, zeile))


def _f(x):
    try:
        v = float(x)
        return v if v == v else None
    except (TypeError, ValueError):
        return None


def auswerten(zpath: Path, by_series: dict, by_cik: dict, gesucht: set) -> dict:
    """Liest die ZIP-Datei und gibt {TICKER: {...}} für die gesuchten ETFs zurück."""
    t0 = time.monotonic()
    with zipfile.ZipFile(zpath) as z:
        sub = {}
        for r in _tabelle(z, "SUBMISSION"):
            sub[r["ACCESSION_NUMBER"]] = (r.get("REPORT_DATE") or r.get("REPORT_ENDING_PERIOD") or "", r.get("FILING_DATE") or "")
        cik = {r["ACCESSION_NUMBER"]: str(int(r["CIK"])) for r in _tabelle(z, "REGISTRANT") if (r.get("CIK") or "").strip().isdigit()}
        best = {}           # Ticker -> (Stichtag, Einreichung, Accession, Serienname, Nettovermögen)
        for r in _tabelle(z, "FUND_REPORTED_INFO"):
            acc = r["ACCESSION_NUMBER"]
            ser = (r.get("SERIES_ID") or "").strip()
            syms = by_series.get(ser) if ser else by_cik.get(cik.get(acc, ""))
            if not syms:
                continue
            rd, fd = sub.get(acc, ("", ""))
            key = (_datum(rd), _datum(fd), acc, (r.get("SERIES_NAME") or "").strip(), _f(r.get("NET_ASSETS")))
            for t in syms & gesucht:
                if t not in best or key[:2] > best[t][:2]:
                    best[t] = key
        accs = {}
        for t, k in best.items():
            accs.setdefault(k[2], []).append(t)
        log(f"  N-PORT: {len(best)} gesuchte ETFs gefunden ({time.monotonic() - t0:.0f} s)")

        top = {a: [] for a in accs}            # kleinste Gewichte zuerst (Heap)
        anzahl = {a: 0 for a in accs}
        summe = {a: 0.0 for a in accs}
        for r in _tabelle(z, "FUND_REPORTED_HOLDING"):
            a = r.get("ACCESSION_NUMBER")
            if a not in top:
                continue
            p = _f(r.get("PERCENTAGE"))
            if p is None:
                continue
            anzahl[a] += 1
            summe[a] += p
            eintrag = (abs(p), p, r.get("HOLDING_ID") or "", (r.get("ISSUER_NAME") or r.get("ISSUER_TITLE") or "").strip(),
                       (r.get("ASSET_CAT") or "").strip(), (r.get("INVESTMENT_COUNTRY") or "").strip(),
                       (r.get("ISSUER_CUSIP") or "").strip())
            h = top[a]
            if len(h) < MAX_ROWS:
                heapq.heappush(h, eintrag)
            elif eintrag[0] > h[0][0]:
                heapq.heapreplace(h, eintrag)
        log(f"  N-PORT: Positionen gelesen ({time.monotonic() - t0:.0f} s)")

        ids = {e[2] for h in top.values() for e in h if e[2]}
        ident = {}
        try:
            for r in _tabelle(z, "IDENTIFIERS"):
                hid = r.get("HOLDING_ID")
                if hid in ids:
                    tk = (r.get("IDENTIFIER_TICKER") or "").strip().upper()
                    isin = (r.get("IDENTIFIER_ISIN") or "").strip().upper()
                    if tk or isin:
                        alt = ident.get(hid, ("", ""))
                        ident[hid] = (tk or alt[0], isin or alt[1])
        except RuntimeError as e:
            log(f"  N-PORT: keine Ticker der Positionen ({e})")

    out = {}
    for a, tickers in accs.items():
        rows = sorted(top[a], key=lambda e: -e[0])
        stichtag, _, _, name, na = best[tickers[0]]
        gezeigt = sum(e[1] for e in rows)
        data = {"d": stichtag, "series": name, "na": na, "n": anzahl[a], "sum": round(summe[a], 3),
                "rest": round(summe[a] - gezeigt, 3) if anzahl[a] > len(rows) else 0,
                "rows": [[e[3], ident.get(e[2], ("", ""))[0], round(e[1] / 100, 6), e[4], e[5], ident.get(e[2], ("", ""))[1] or e[6]]
                         for e in rows]}
        for t in tickers:
            out[t] = data
    log(f"  N-PORT: fertig, {len(out)} ETFs ({time.monotonic() - t0:.0f} s)")
    return out


def _datum(s: str) -> str:
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%d-%b-%Y", "%m/%d/%Y", "%Y%m%d", "%d-%b-%y"):
        try:
            return dt.datetime.strptime(s[:11], fmt).date().isoformat()
        except ValueError:
            continue
    return s


# ----------------------------------------------------------------------------
NAME_ENDUNGEN = re.compile(r"\b(INCORPORATED|INC|CORPORATION|CORP|COMPANY|CO|LIMITED|LTD|PLC|LLC|LP|L P|SA|AG|NV|N V|SE|"
                           r"HOLDINGS?|GROUP|THE|CLASS [A-Z]|CL [A-Z]|ORDINARY SHARES|COMMON STOCK|SHS|NEW|DEL|/DE|/MD)\b")


def name_key(n: str) -> str:
    n = re.sub(r"[^A-Z0-9 ]+", " ", (n or "").upper().replace("&", " AND "))
    n = NAME_ENDUNGEN.sub(" ", n)
    return re.sub(r"\s+", " ", n).strip()


def verknuepfen(rows: list, stocks: dict, by_name: dict) -> list:
    """Ergänzt je Position den Ticker aus deinem Value-Radar (über Ticker oder Firmennamen)."""
    out = []
    for name, tk, w, cat, land, isin in rows:
        link = None
        if cat in ("EC", "EP", ""):
            k = tk.replace(".", "-").replace("/", "-")
            if k and k in stocks:
                link = k
            else:
                link = by_name.get(name_key(name))
        out.append([name, tk, w, ANLAGEKLASSE.get(cat, cat or "–"), land, link])
    return out


def build(out_dir: Path, now: dt.datetime, online: bool, etfs: set) -> dict:
    """Schreibt out_dir/f/h/<T>.json. Gibt {T: (Anzahl, Stichtag)} zurück."""
    CACHE.mkdir(parents=True, exist_ok=True)
    meta_p = CACHE / "meta.json"
    try:
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        meta = {}
    if meta.get("version") != VERSION:
        meta = {"version": VERSION}
    data_p = CACHE / "holdings.json.gz"
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    alt_d = (now.timestamp() - meta.get("check", 0)) / 86400
    if online and ua and (alt_d > CHECK_DAYS or not data_p.exists()):
        meta["check"] = now.timestamp()
        try:
            s = _session(ua)
            for q in _quartale(now.date()):
                if q == meta.get("q") and data_p.exists():
                    log(f"  N-PORT: {q} ist bereits das neuste Quartal")
                    break
                zp = CACHE / f"{q}_nport.zip"
                if not _download(s, q, zp):
                    continue
                by_series, by_cik = _serien(s)
                res = auswerten(zp, by_series, by_cik, set(etfs))
                try:
                    zp.unlink()
                except OSError:
                    pass
                if res:
                    with gzip.open(data_p, "wt", encoding="utf-8") as f:
                        json.dump(res, f, separators=(",", ":"))
                    meta["q"] = q
                    (CACHE / "rebuilt").write_text("1", encoding="utf-8")
                    break
        except Exception as e:
            log(f"  N-PORT übersprungen: {str(e)[:200]}")
        meta_p.write_text(json.dumps(meta), encoding="utf-8")
        (CACHE / "rebuilt").write_text("1", encoding="utf-8")

    if not data_p.exists():
        return {}
    with gzip.open(data_p, "rt", encoding="utf-8") as f:
        alle = json.load(f)

    stocks, by_name = set(), {}
    sp = out_dir / "stocks.json"
    if sp.exists():
        for r in json.loads(sp.read_text(encoding="utf-8")).get("rows", []):
            stocks.add(r["t"])
            k = name_key(r.get("n", ""))
            if k and k not in by_name:
                by_name[k] = r["t"]
    hdir = out_dir / "f" / "h"
    hdir.mkdir(parents=True, exist_ok=True)
    info = {}
    for t, d in alle.items():
        if t not in etfs:
            continue
        doc = {"t": t, "d": d["d"], "q": meta.get("q"), "series": d["series"], "na": d["na"], "n": d["n"],
               "rest": d["rest"], "rows": verknuepfen(d["rows"], stocks, by_name)}
        (hdir / f"{t}.json").write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        info[t] = (d["n"], d["d"])
    log(f"Funds: alle Positionen für {len(info)} ETFs (SEC N-PORT {meta.get('q', '–')})")
    return info
