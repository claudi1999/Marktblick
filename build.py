#!/usr/bin/env python3
"""
Insider-Dashboard: holt SEC-Form-4-Meldungen, wertet sie aus und baut die Website.

Aufruf:
    python build.py                  # Daten holen und Seite bauen
    python build.py --no-fetch       # nur die Seite aus den gespeicherten Daten bauen

Benötigt die Umgebungsvariable SEC_USER_AGENT, z. B. "Vorname Nachname name@mail.ch".
Die SEC verlangt, dass sich jedes Programm mit Name und E-Mail ausweist.

Datenquellen (alle kostenlos, direkt von der SEC):
  - Quartals-Datensätze "Insider Transactions Data Sets" für die Vorgeschichte (2 Jahre)
  - Tägliche EDGAR-Indexdateien + Form-4-XML für die neuesten Meldungen
Kurse ("Aktie seither") kommen von Yahoo Finance über das Paket yfinance.
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import gzip
import io
import json
import math
import os
import re
import shutil
import sys
import threading
import time
import zipfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("Europe/Zurich")
except Exception:  # pragma: no cover
    TZ = dt.timezone.utc

# ----------------------------------------------------------------------------
# Einstellungen
# ----------------------------------------------------------------------------
ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT, "data")
OUT_DIR = os.path.join(ROOT, "_site")
STATE_FILE = os.path.join(DATA_DIR, "state.json")
FOLLOW_FILE = os.path.join(ROOT, "following.txt")
TEMPLATE = os.path.join(ROOT, "index.html")

SITE_NAME = os.environ.get("SITE_NAME", "Marktblick")
HISTORY_DAYS = 730          # so weit zurück reicht "in unseren Daten" (2 Jahre)
WINDOW_DAYS = 30            # Betrachtungszeitraum der Seite
MIN_VALUE = 10_000          # kleinere Transaktionen werden ignoriert (in USD)
DAILY_INDEX_MAX_AGE = 120   # ältere Lücken werden über Quartals-Datensätze gefüllt
FEATURED = 10               # Anzahl Einträge pro Abschnitt

SEC = "https://www.sec.gov"
DATASET_URLS = [
    SEC + "/files/datastandardsinnovation/data/insider-transactions-data-sets/{q}_form345.zip",
    SEC + "/files/structureddata/data/insider-transactions-data-sets/{q}_form345.zip",
]
FIELDS = ["acc", "filed", "tdate", "ticker", "issuer", "issuer_cik", "owner_cik", "owner",
          "dir", "off", "ten", "title", "code", "shares", "price", "value", "plan"]

# Bekannte Namen, die in "Die Lage" eine eigene Zeile bekommen, wenn sie gehandelt haben.
# (Anzeigename, Suchmuster im SEC-Namen)
FAMOUS = [
    ("Buffett", r"BERKSHIRE HATHAWAY"),
    ("Musk", r"\bMUSK ELON"),
    ("Jassy", r"\bJASSY\b"),
    ("Bezos", r"\bBEZOS\b"),
    ("Zuckerberg", r"\bZUCKERBERG\b"),
    ("Huang", r"\bHUANG JEN"),
    ("Dimon", r"\bDIMON JAMES"),
    ("Icahn", r"\bICAHN\b"),
    ("Ackman", r"\bACKMAN\b|PERSHING SQUARE"),
    ("Thiel", r"\bTHIEL PETER"),
]

# Startseite: Indizes und weitere Märkte (Anzeigename, Yahoo-Symbol, Art)
INDICES = [
    ("S&P 500", "^GSPC", "idx"), ("Nasdaq", "^IXIC", "idx"), ("Dow", "^DJI", "idx"),
    ("SMI", "^SSMI", "idx"), ("DAX", "^GDAXI", "idx"), ("FTSE 100", "^FTSE", "idx"),
    ("Nikkei", "^N225", "idx"), ("Hang Seng", "^HSI", "idx"),
]
ASSETS = [
    ("Gold", "GC=F", "usd"), ("Silber", "SI=F", "usd"), ("Öl (WTI)", "CL=F", "usd"),
    ("US 10J", "^TNX", "yield"), ("VIX", "^VIX", "pts"), ("USD/CHF", "USDCHF=X", "fx"),
    ("EUR/CHF", "EURCHF=X", "fx"), ("Bitcoin", "BTC-USD", "usd"),
]
# Nachrichtenquellen (RSS). Fällt eine aus, wird sie einfach übersprungen.
NEWS_FEEDS = [
    ("MarketWatch", "https://feeds.content.dowjones.io/public/rss/mw_topstories"),
    ("MarketWatch", "https://feeds.content.dowjones.io/public/rss/mw_marketpulse"),
    ("CNBC", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114"),
    ("CNBC", "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258"),
    ("Federal Reserve", "https://www.federalreserve.gov/feeds/press_all.xml"),
]
TICKER_NEWS_URL = "https://feeds.finance.yahoo.com/rss/2.0/headline?s={t}&region=US&lang=en-US"
BROWSER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

MONTHS_SHORT = ["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sep.", "Okt.", "Nov.", "Dez."]
MONTHS_LONG = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
               "September", "Oktober", "November", "Dezember"]
TICKER_RE = re.compile(r"^[A-Z]{1,5}([.\-][A-Z]{1,2})?$")


def log(*a):
    print(*a, flush=True)


# ----------------------------------------------------------------------------
# Hilfsfunktionen: Formatierung
# ----------------------------------------------------------------------------
def money(v: float) -> str:
    a = abs(v)
    if a >= 1e9:
        s = f"{a / 1e9:.2f}B"
    elif a >= 1e7:
        s = f"{a / 1e6:.1f}M"
    elif a >= 999_500:
        s = f"{a / 1e6:.2f}M"
    elif a >= 1e3:
        s = f"{a / 1e3:.0f}K"
    else:
        s = f"{a:.0f}"
    return "$" + s


def pct_text(p: float | None) -> str:
    if p is None:
        return ""
    n = round(p * 100)
    if n > 0:
        return f"+{n}%"
    if n < 0:
        return f"−{abs(n)}%"
    return "0%"


def date_short(iso: str) -> str:
    y, m, d = (int(x) for x in iso[:10].split("-"))
    return f"{d}. {MONTHS_SHORT[m - 1]}"


def month_long(ym: str) -> str:
    y, m = ym[:7].split("-")
    return f"{MONTHS_LONG[int(m) - 1]} {y}"


def count_ch(n: int) -> str:
    return f"{n:,}".replace(",", "’")


def join_und(parts: list[str]) -> str:
    parts = [p for p in parts if p]
    if len(parts) <= 1:
        return "".join(parts)
    return ", ".join(parts[:-1]) + " und " + parts[-1]


ENTITY_RE = re.compile(
    r"\b(LP|L\.P\.|LLC|L\.L\.C\.|INC|INC\.|CORP|CORP\.|CORPORATION|CO\.|COMPANY|LTD|LTD\.|LIMITED|FUNDS?|"
    r"TRUST|HOLDINGS?|CAPITAL|PARTNERS|MANAGEMENT|ADVISORS?|ADVISERS?|GROUP|INVESTMENTS?|VENTURES?|BANK|"
    r"PLC|S\.A\.|SA|AG|GMBH|FOUNDATION|ASSOCIATES|LLP|N\.V\.|B\.V\.|MASTER|OPPORTUNIT(Y|IES)|EQUITY|SPV|"
    r"FAMILY|ESTATE|INVESTORS|SECURITIES|FINANCIAL|ENTERPRISES|INTERNATIONAL)\b",
    re.I,
)
SUFFIXES = {"JR", "JR.", "SR", "SR.", "II", "III", "IV", "V", "MD", "M.D.", "PHD", "PH.D."}
KEEP_UPPER = {"LP", "LLC", "LLP", "II", "III", "IV", "PLC", "AG", "SA", "NV", "BV", "USA", "US", "MD", "PHD"}


def smart_case(s: str) -> str:
    if not (s.isupper() or s.islower()):
        return s
    out = []
    for w in s.split(" "):
        bare = w.strip(".,").upper()
        if bare in KEEP_UPPER:
            out.append(w.upper())
        elif len(bare) == 1:
            out.append(w.upper())
        else:
            out.append("-".join(p[:1].upper() + p[1:].lower() for p in w.split("-")))
    res = " ".join(out)
    res = re.sub(r"\bMc([a-z])", lambda m: "Mc" + m.group(1).upper(), res)
    res = re.sub(r"\bO'([a-z])", lambda m: "O'" + m.group(1).upper(), res)
    return res


def pretty_name(raw: str) -> str:
    s = " ".join((raw or "").split())
    if not s:
        return "Unbekannt"
    if ENTITY_RE.search(s) or "&" in s:
        return smart_case(s)
    parts = s.split(" ")
    suffix = []
    while len(parts) > 2 and parts[-1].upper() in SUFFIXES:
        suffix.insert(0, parts.pop())
    if len(parts) >= 2:
        parts = parts[1:] + parts[:1]
    return smart_case(" ".join(parts + suffix))


TITLE_MAP = [
    (r"chief executive|\bceo\b", "CEO"),
    (r"chief financial|\bcfo\b", "CFO"),
    (r"chief operating|\bcoo\b", "COO"),
    (r"chief technology|\bcto\b", "CTO"),
    (r"chief accounting|principal accounting|\bcao\b", "CAO"),
    (r"chief legal|\bclo\b", "CLO"),
    (r"general counsel", "General Counsel"),
    (r"chief information|chief investment|\bcio\b", "CIO"),
    (r"chief marketing|\bcmo\b", "CMO"),
    (r"chief commercial|\bcco\b", "CCO"),
    (r"chief scientific|\bcso\b", "CSO"),
    (r"chief (people|human)", "CHRO"),
    (r"chief medical", "Chief Medical Officer"),
    (r"executive chair", "Executive Chair"),
    (r"\bchair", "Chair"),
    (r"founder", "Founder"),
    (r"executive vice president|\bevp\b", "EVP"),
    (r"senior vice president|\bsvp\b", "SVP"),
    (r"vice president|\bvp\b", "VP"),
    (r"president|\bpres\b", "President"),
    (r"treasurer", "Treasurer"),
    (r"secretary", "Secretary"),
]
LEADERS = {"CEO", "CFO", "COO", "President", "Chair", "Executive Chair", "Founder"}


def title_parts(title: str) -> list[str]:
    s = " ".join((title or "").split())
    if not s:
        return []
    out: list[str] = []
    for seg in re.split(r"\s*(?:,|/|&|;|\band\b|\s-\s)\s*", s, flags=re.I):
        seg = seg.strip(" .")
        if not seg:
            continue
        low = seg.lower()
        hit = None
        for pat, rep in TITLE_MAP:
            if re.search(pat, low):
                hit = rep
                break
        if hit is None:
            if low in ("director", "officer", "see remarks", "see remarks below", "other"):
                continue
            hit = smart_case(seg)[:34]
        if hit not in out:
            out.append(hit)
    return out[:3]


def role_parts(r: dict) -> list[str]:
    parts = title_parts(r.get("title", ""))
    if not parts and r.get("off"):
        parts.append("Officer")
    if r.get("dir") and "Director" not in parts:
        parts.append("Director")
    if r.get("ten"):
        parts.append("10%-Aktionär")
    return parts or ["Insider"]


def role_text(r: dict) -> str:
    return join_und(role_parts(r))


def valid_ticker(t: str) -> str:
    t = (t or "").strip().upper()
    t = t.replace(" ", "")
    return t if TICKER_RE.match(t) else ""


def truthy(v) -> bool:
    return str(v).strip().lower() in ("1", "true", "yes", "y")


def to_float(v) -> float:
    try:
        x = float(str(v).replace(",", "").strip())
        return x if math.isfinite(x) else 0.0
    except (TypeError, ValueError):
        return 0.0


def quarter_of(d: dt.date) -> str:
    return f"{d.year}q{(d.month - 1) // 3 + 1}"


def quarter_range(q: str) -> tuple[dt.date, dt.date]:
    y, n = int(q[:4]), int(q[5])
    start = dt.date(y, 3 * (n - 1) + 1, 1)
    end = dt.date(y + (n == 4), (3 * n) % 12 + 1, 1) - dt.timedelta(days=1)
    return start, end


def quarters_between(a: dt.date, b: dt.date) -> list[str]:
    out, d = [], dt.date(a.year, 3 * ((a.month - 1) // 3) + 1, 1)
    while d <= b:
        out.append(quarter_of(d))
        d = quarter_range(quarter_of(d))[1] + dt.timedelta(days=1)
    return out


# ----------------------------------------------------------------------------
# SEC-Zugriff (höchstens ~8 Anfragen pro Sekunde, wie von der SEC verlangt: max. 10)
# ----------------------------------------------------------------------------
class Sec:
    def __init__(self, user_agent: str, rate: float = 8.0):
        import requests
        self.requests = requests
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"})
        self.lock = threading.Lock()
        self.interval = 1.0 / rate
        self.next_t = 0.0

    def get(self, url: str, binary: bool = False, tries: int = 5):
        for i in range(tries):
            with self.lock:
                now = time.monotonic()
                if self.next_t > now:
                    time.sleep(self.next_t - now)
                self.next_t = max(now, self.next_t) + self.interval
            try:
                r = self.s.get(url, timeout=60)
            except self.requests.RequestException:
                time.sleep(2 ** i)
                continue
            if r.status_code == 200:
                return r.content if binary else r.text
            if r.status_code == 404:
                return None
            if r.status_code in (403, 429) or r.status_code >= 500:
                time.sleep(min(60, 5 * 2 ** i))
                continue
            return None
        return None


# ----------------------------------------------------------------------------
# Speicher: eine gzip-CSV-Datei pro Quartal unter data/
# ----------------------------------------------------------------------------
class Store:
    def __init__(self):
        self.rows: dict[str, list[dict]] = collections.defaultdict(list)
        self.keys: set[tuple] = set()
        self.accs: set[str] = set()
        self.dirty: set[str] = set()

    @staticmethod
    def path(q: str) -> str:
        return os.path.join(DATA_DIR, f"trades-{q}.csv.gz")

    def load(self):
        if not os.path.isdir(DATA_DIR):
            return
        for fn in sorted(os.listdir(DATA_DIR)):
            m = re.match(r"trades-(\d{4}q\d)\.csv\.gz$", fn)
            if not m:
                continue
            with gzip.open(os.path.join(DATA_DIR, fn), "rt", encoding="utf-8", newline="") as f:
                for rec in csv.DictReader(f):
                    self._add(m.group(1), self._parse(rec))
        log(f"Gespeicherte Transaktionen geladen: {count_ch(len(self.keys))}")

    @staticmethod
    def _parse(rec: dict) -> dict:
        r = dict(rec)
        for k in ("shares", "price", "value"):
            r[k] = to_float(r.get(k))
        for k in ("dir", "off", "ten"):
            r[k] = truthy(r.get(k))
        return r

    def _add(self, q: str, r: dict) -> bool:
        key = (r["acc"], r["owner_cik"], r["code"])
        if key in self.keys:
            return False
        self.keys.add(key)
        self.accs.add(r["acc"])
        self.rows[q].append(r)
        return True

    def add(self, r: dict) -> bool:
        q = quarter_of(dt.date.fromisoformat(r["filed"]))
        ok = self._add(q, r)
        if ok:
            self.dirty.add(q)
        return ok

    def save(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        for q in sorted(self.dirty):
            rows = sorted(self.rows[q], key=lambda r: (r["filed"], r["acc"], r["owner_cik"], r["code"]))
            tmp = self.path(q) + ".tmp"
            with gzip.open(tmp, "wt", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
                w.writeheader()
                for r in rows:
                    out = dict(r)
                    for k in ("dir", "off", "ten"):
                        out[k] = "1" if r[k] else "0"
                    out["shares"] = f"{r['shares']:.4f}".rstrip("0").rstrip(".")
                    out["price"] = f"{r['price']:.4f}".rstrip("0").rstrip(".")
                    out["value"] = f"{r['value']:.2f}"
                    w.writerow(out)
            os.replace(tmp, self.path(q))
        self.dirty.clear()

    def prune(self, keep_from: dt.date):
        first_q = quarter_of(keep_from)
        for q in list(self.rows):
            if q < first_q:
                del self.rows[q]
                if os.path.exists(self.path(q)):
                    os.remove(self.path(q))
                log(f"Alte Daten entfernt: {q}")

    def all(self):
        for q in sorted(self.rows):
            yield from self.rows[q]


def make_rows(acc, filed, ticker, issuer, issuer_cik, plan, owners, agg) -> list[dict]:
    """agg: code -> dict(shares, value, tdate). Eine Zeile pro Meldender Person und Art (Kauf/Verkauf)."""
    out = []
    ticker = valid_ticker(ticker)
    if not ticker:
        return out
    for code, a in agg.items():
        if a["value"] <= 0:
            continue
        price = a["value"] / a["shares"] if a["shares"] else 0.0
        for o in owners:
            out.append({
                "acc": acc, "filed": filed, "tdate": a["tdate"] or filed, "ticker": ticker,
                "issuer": " ".join((issuer or "").split()), "issuer_cik": (issuer_cik or "").lstrip("0"),
                "owner_cik": (o["cik"] or "").lstrip("0") or o["name"], "owner": " ".join(o["name"].split()),
                "dir": o["dir"], "off": o["off"], "ten": o["ten"], "title": " ".join((o["title"] or "").split()),
                "code": code, "shares": a["shares"], "price": price, "value": a["value"], "plan": plan,
            })
    return out


# ----------------------------------------------------------------------------
# Form-4-XML einer einzelnen Meldung
# ----------------------------------------------------------------------------
def _t(node, path: str) -> str:
    if node is None:
        return ""
    el = node.find(path)
    return (el.text or "").strip() if el is not None and el.text else ""


def parse_form4(text: str, acc: str, filed: str) -> list[dict]:
    m = re.search(r"<ownershipDocument>.*?</ownershipDocument>", text, re.S)
    if not m:
        return []
    try:
        root = ET.fromstring(m.group(0))
    except ET.ParseError:
        return []
    if _t(root, "documentType") not in ("4", ""):
        return []
    issuer = root.find("issuer")
    plan_raw = _t(root, "aff10b5One")
    plan = "1" if truthy(plan_raw) else ("0" if plan_raw else "")
    owners = []
    for ro in root.findall("reportingOwner"):
        rel = ro.find("reportingOwnerRelationship")
        owners.append({
            "cik": _t(ro, "reportingOwnerId/rptOwnerCik"),
            "name": _t(ro, "reportingOwnerId/rptOwnerName"),
            "dir": truthy(_t(rel, "isDirector")), "off": truthy(_t(rel, "isOfficer")),
            "ten": truthy(_t(rel, "isTenPercentOwner")),
            "title": _t(rel, "officerTitle") or _t(rel, "otherText"),
        })
    agg: dict[str, dict] = {}
    for tr in root.findall("nonDerivativeTable/nonDerivativeTransaction"):
        code = _t(tr, "transactionCoding/transactionCode").upper()
        if code not in ("P", "S"):
            continue
        shares = to_float(_t(tr, "transactionAmounts/transactionShares/value"))
        price = to_float(_t(tr, "transactionAmounts/transactionPricePerShare/value"))
        tdate = _t(tr, "transactionDate/value")[:10]
        a = agg.setdefault(code, {"shares": 0.0, "value": 0.0, "tdate": ""})
        a["shares"] += shares
        a["value"] += shares * price
        if tdate and (not a["tdate"] or tdate > a["tdate"]):
            a["tdate"] = tdate
    if not owners or not agg:
        return []
    return make_rows(acc, filed, _t(issuer, "issuerTradingSymbol"), _t(issuer, "issuerName"),
                     _t(issuer, "issuerCik"), plan, owners, agg)


# ----------------------------------------------------------------------------
# Quartals-Datensätze (Vorgeschichte)
# ----------------------------------------------------------------------------
def parse_sec_date(s: str) -> str:
    s = (s or "").strip()
    for fmt in ("%d-%b-%Y", "%Y-%m-%d", "%m/%d/%Y"):
        try:
            return dt.datetime.strptime(s.title() if fmt == "%d-%b-%Y" else s, fmt).date().isoformat()
        except ValueError:
            pass
    return ""


def parse_dataset(blob: bytes) -> list[dict]:
    z = zipfile.ZipFile(io.BytesIO(blob))
    names = z.namelist()
    csv.field_size_limit(10 ** 8)

    def table(name):
        fn = next((n for n in names if os.path.basename(n).upper().split(".")[0] == name), None)
        if fn is None:
            raise RuntimeError(f"Tabelle {name} fehlt im Datensatz")
        with z.open(fn) as f:
            reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8", errors="replace", newline=""),
                                delimiter="\t", quoting=csv.QUOTE_NONE)
            header = [h.strip().upper() for h in next(reader)]
            for rec in reader:
                yield dict(zip(header, rec))

    subs = {}
    for r in table("SUBMISSION"):
        if r.get("DOCUMENT_TYPE", "").strip() != "4":
            continue
        filed = parse_sec_date(r.get("FILING_DATE", ""))
        if not filed:
            continue
        plan_raw = r.get("AFF10B5ONE", "")
        subs[r["ACCESSION_NUMBER"]] = {
            "filed": filed, "ticker": r.get("ISSUERTRADINGSYMBOL", ""), "issuer": r.get("ISSUERNAME", ""),
            "icik": r.get("ISSUERCIK", ""), "plan": "1" if truthy(plan_raw) else ("0" if plan_raw else ""),
        }
    owners = collections.defaultdict(list)
    for r in table("REPORTINGOWNER"):
        acc = r.get("ACCESSION_NUMBER")
        if acc not in subs:
            continue
        rel = r.get("RPTOWNER_RELATIONSHIP", "").lower()
        owners[acc].append({
            "cik": r.get("RPTOWNERCIK", ""), "name": r.get("RPTOWNERNAME", ""),
            "dir": "director" in rel, "off": "officer" in rel, "ten": "tenpercent" in rel.replace(" ", ""),
            "title": r.get("RPTOWNER_TITLE", "") or r.get("RPTOWNER_TXT", ""),
        })
    aggs: dict[str, dict] = collections.defaultdict(dict)
    for r in table("NONDERIV_TRANS"):
        acc = r.get("ACCESSION_NUMBER")
        code = r.get("TRANS_CODE", "").strip().upper()
        if acc not in subs or code not in ("P", "S"):
            continue
        shares = to_float(r.get("TRANS_SHARES"))
        price = to_float(r.get("TRANS_PRICEPERSHARE"))
        tdate = parse_sec_date(r.get("TRANS_DATE", ""))
        a = aggs[acc].setdefault(code, {"shares": 0.0, "value": 0.0, "tdate": ""})
        a["shares"] += shares
        a["value"] += shares * price
        if tdate and tdate > a["tdate"]:
            a["tdate"] = tdate
    rows = []
    for acc, agg in aggs.items():
        s = subs[acc]
        if owners.get(acc):
            rows += make_rows(acc, s["filed"], s["ticker"], s["issuer"], s["icik"], s["plan"], owners[acc], agg)
    return rows


# ----------------------------------------------------------------------------
# Tägliche EDGAR-Indexdateien
# ----------------------------------------------------------------------------
def index_url(d: dt.date) -> str:
    return f"{SEC}/Archives/edgar/daily-index/{d.year}/QTR{(d.month - 1) // 3 + 1}/form.{d:%Y%m%d}.idx"


def parse_index(text: str) -> list[str]:
    files = set()
    for line in text.splitlines():
        if not line.startswith("4 "):
            continue
        parts = line.split()
        if parts and parts[-1].endswith(".txt"):
            files.add(parts[-1])
    return sorted(files)


def fetch_filing(sec: Sec, path: str, filed: str) -> list[dict]:
    acc = os.path.basename(path)[:-4]
    text = sec.get(f"{SEC}/Archives/{path}")
    if not text:
        return []
    try:
        return parse_form4(text, acc, filed)
    except Exception as e:  # einzelne kaputte Meldung soll den Lauf nicht stoppen
        log(f"  Meldung {acc} übersprungen: {e}")
        return []


# ----------------------------------------------------------------------------
# Aktualisierung
# ----------------------------------------------------------------------------
def load_state() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            st = json.load(f)
    except (OSError, ValueError):
        st = {}
    st.setdefault("datasets", [])
    st.setdefault("days", [])
    return st


def save_state(st: dict, keep_from: dt.date):
    st["days"] = sorted(d for d in set(st["days"]) if d >= keep_from.isoformat())
    st["datasets"] = sorted(set(st["datasets"]))
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=1)


def update(sec: Sec, store: Store, st: dict, today: dt.date, deadline: float, workers: int):
    hist_start = today - dt.timedelta(days=HISTORY_DAYS)
    days_done = set(st["days"])
    current_q = quarter_of(today)

    # Verbindung und User-Agent prüfen
    probe = None
    for back in range(1, 10):
        d = today - dt.timedelta(days=back)
        if d.weekday() < 5:
            probe = sec.get(index_url(d))
            if probe is not None:
                break
    if probe is None:
        log("WARNUNG: Die SEC antwortet nicht. Ist SEC_USER_AGENT korrekt (Name + E-Mail)?")

    # 1) Vorgeschichte über Quartals-Datensätze
    for q in quarters_between(hist_start, today):
        if q == current_q or q in st["datasets"]:
            continue
        qs, qe = quarter_range(q)
        if time.monotonic() > deadline:
            break
        log(f"Quartals-Datensatz {q} wird geladen …")
        blob = None
        for tmpl in DATASET_URLS:
            blob = sec.get(tmpl.format(q=q), binary=True)
            if blob:
                break
        if not blob:
            log(f"  {q} ist (noch) nicht veröffentlicht – wird über die Tagesindizes ergänzt.")
            continue
        try:
            rows = parse_dataset(blob)
        except Exception as e:
            log(f"  {q} konnte nicht gelesen werden: {e}")
            continue
        added = sum(store.add(r) for r in rows)
        st["datasets"].append(q)
        store.save()
        save_state(st, hist_start)
        log(f"  {q}: {count_ch(added)} neue Transaktionen")

    # 2) Lücken über die Tagesindizes füllen (neueste zuerst)
    todo = []
    d = today
    while d >= max(hist_start, today - dt.timedelta(days=DAILY_INDEX_MAX_AGE)):
        if d.weekday() < 5 and d.isoformat() not in days_done and quarter_of(d) not in st["datasets"]:
            todo.append(d)
        d -= dt.timedelta(days=1)
    log(f"Tagesindizes zu verarbeiten: {len(todo)}")
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for d in todo:
            if time.monotonic() > deadline:
                log("Zeitbudget erreicht – der Rest folgt beim nächsten Lauf.")
                break
            text = sec.get(index_url(d))
            if text is None:
                if (today - d).days > 4:
                    st["days"].append(d.isoformat())  # Feiertag o. Ä.
                continue
            paths = [p for p in parse_index(text) if os.path.basename(p)[:-4] not in store.accs]
            added = 0
            for rows in ex.map(lambda p: fetch_filing(sec, p, d.isoformat()), paths):
                for r in rows:
                    added += store.add(r)
            st["days"].append(d.isoformat())
            store.save()
            save_state(st, hist_start)
            log(f"  {d}: {len(paths)} Meldungen, {added} Käufe/Verkäufe")
    store.save()
    save_state(st, hist_start)


# ----------------------------------------------------------------------------
# Kurse
# ----------------------------------------------------------------------------
def get_prices(tickers: set[str], start: dt.date) -> dict[str, list[tuple[str, float]]]:
    """Schlusskurse ab `start` von Yahoo Finance. Fehler werden still übergangen."""
    try:
        import pandas as pd
        import yfinance as yf
    except ImportError:
        log("yfinance nicht installiert – 'Aktie seither' bleibt leer.")
        return {}
    out: dict[str, list[tuple[str, float]]] = {}
    tl = sorted(tickers)
    ymap = {t: t.replace(".", "-") for t in tl}
    for i in range(0, len(tl), 150):
        chunk = tl[i:i + 150]
        try:
            df = yf.download([ymap[t] for t in chunk], start=start.isoformat(), auto_adjust=False,
                             progress=False, group_by="ticker", threads=True)
        except Exception as e:
            log(f"  Kursabruf fehlgeschlagen ({chunk[0]} …): {e}")
            continue
        if df is None or df.empty:
            continue
        for t in chunk:
            try:
                if isinstance(df.columns, pd.MultiIndex):
                    col = df[ymap[t]]["Close"]
                else:
                    col = df["Close"]
                s = col.dropna()
                if len(s):
                    out[t] = [(idx.strftime("%Y-%m-%d"), float(v)) for idx, v in s.items()]
            except (KeyError, TypeError):
                pass
        log(f"  Kurse {min(i + 150, len(tl))}/{len(tl)}")
    return out


def close_on(series, day: str):
    best = None
    for d, v in series:
        if d <= day:
            best = v
        else:
            break
    return best


# ----------------------------------------------------------------------------
# Auswertung
# ----------------------------------------------------------------------------
def analyze(store: Store, asof: dt.date, following: list[str], prices_fn=None) -> dict:
    prices_fn = prices_fn or get_prices
    hist_start = (asof - dt.timedelta(days=HISTORY_DAYS)).isoformat()
    win_start = (asof - dt.timedelta(days=WINDOW_DAYS - 1)).isoformat()
    asof_s = asof.isoformat()

    trades = [r for r in store.all() if hist_start <= r["filed"] <= asof_s]
    by_key = collections.defaultdict(list)          # (owner, ticker) -> Trades
    for r in trades:
        by_key[(r["owner_cik"], r["ticker"])].append(r)
    for v in by_key.values():
        v.sort(key=lambda r: r["filed"])

    # Positionen im 30-Tage-Fenster: pro Person, Ticker und Richtung zusammengefasst
    pos: dict[tuple, dict] = {}
    for r in trades:
        if r["filed"] < win_start:
            continue
        k = (r["owner_cik"], r["ticker"], r["code"])
        p = pos.get(k)
        if p is None:
            p = pos[k] = {"owner_cik": r["owner_cik"], "ticker": r["ticker"], "code": r["code"],
                          "value": 0.0, "shares": 0.0, "accs": set(), "first": r["filed"], "last": r["filed"],
                          "max_filing": 0.0, "plans": set(), "rec": r}
        p["value"] += r["value"]
        p["shares"] += r["shares"]
        p["accs"].add(r["acc"])
        p["max_filing"] = max(p["max_filing"], r["value"])
        p["plans"].add(r.get("plan", ""))
        p["first"] = min(p["first"], r["filed"])
        if r["filed"] >= p["last"]:
            p["last"] = r["filed"]
            p["rec"] = r
    positions = [p for p in pos.values() if p["value"] >= MIN_VALUE]

    # Kurse
    tickers = {p["ticker"] for p in positions} | set(following)
    price_start = asof - dt.timedelta(days=WINDOW_DAYS + 130)
    log(f"Kurse für {len(tickers)} Ticker werden geladen …")
    prices = prices_fn(tickers, price_start) if tickers else {}

    def since(ticker, day):
        s = prices.get(ticker)
        if not s:
            return None
        c0, c1 = close_on(s, day), s[-1][1]
        return (c1 / c0 - 1) if c0 else None

    def drop_before(ticker, day):
        s = prices.get(ticker)
        if not s:
            return None
        lo = (dt.date.fromisoformat(day) - dt.timedelta(days=90)).isoformat()
        window = [v for d, v in s if lo <= d <= day]
        c = close_on(s, day)
        if not window or not c:
            return None
        peak = max(window)
        return 1 - c / peak if peak else None

    # Cluster: verschiedene Käufer pro Ticker
    buyers = collections.defaultdict(set)
    for p in positions:
        if p["code"] == "P":
            buyers[p["ticker"]].add(p["owner_cik"])

    def base(p):
        r = p["rec"]
        return {
            "ticker": p["ticker"], "issuer": smart_case(r["issuer"]), "owner": pretty_name(r["owner"]),
            "role": role_text(r), "code": p["code"], "value": round(p["value"]), "filings": len(p["accs"]),
            "filed": p["last"], "since": since(p["ticker"], p["last"]), "cik": p["owner_cik"],
        }

    buys, sells, flips, all_pos = [], [], [], []
    for p in positions:
        r = p["rec"]
        hist = [h for h in by_key[(p["owner_cik"], p["ticker"])] if h["filed"] < p["first"]]
        item = base(p)
        all_pos.append(item)
        parts = role_parts(r)
        leader = any(x in LEADERS for x in parts)
        only_holder = parts == ["10%-Aktionär"]

        # Seitenwechsel: gegenteiliger Trade derselben Person im selben Titel innerhalb von 2 Jahren
        opp = "S" if p["code"] == "P" else "P"
        lo = (dt.date.fromisoformat(p["first"]) - dt.timedelta(days=HISTORY_DAYS)).isoformat()
        opps = [h for h in hist if h["code"] == opp and h["filed"] >= lo and h["value"] >= MIN_VALUE]
        if opps:
            month = max(h["filed"][:7] for h in opps)
            prior_val = sum(h["value"] for h in opps if h["filed"][:7] == month)
            f = dict(item, prior={"code": opp, "value": round(prior_val), "month": month}, tags=[])
            if p["code"] == "P":
                dr = drop_before(p["ticker"], p["first"])
                if dr is not None and dr >= 0.15:
                    f["tags"].append(f"Nach {round(dr * 100)}% Rückgang")
            flips.append(f)

        if p["code"] == "P":
            tags, score = [], math.log10(p["value"])
            n = len(buyers[p["ticker"]])
            if n >= 3:
                tags.append(f"{n} Insider kaufen, 30 Tage")
                score += 1.2 + 0.1 * min(n, 10)
            if not any(h["code"] == "P" for h in hist):
                tags.append("Erster Kauf in unseren Daten")
                score += 1.0
            dr = drop_before(p["ticker"], p["first"])
            if dr is not None and dr >= 0.15:
                tags.append(f"Nach {round(dr * 100)}% Rückgang")
                score += 0.5
            if leader:
                score += 0.8
            if only_holder:
                score -= 1.0
            if p["value"] >= 50_000:
                buys.append(dict(item, tags=tags[:2], score=score))
        else:
            prior_sales = [h for h in hist if h["code"] == "S"]
            year_ago = (dt.date.fromisoformat(p["first"]) - dt.timedelta(days=365)).isoformat()
            months = {h["filed"][:7] for h in prior_sales if h["filed"] >= year_ago}
            plan = p["plans"] == {"1"}
            routine = plan or len(months) >= 3
            if routine or only_holder or p["value"] < 250_000:
                continue
            tags, score = [], math.log10(p["value"])
            if not prior_sales:
                tags.append("Erster Verkauf in unseren Daten")
                score += 0.6
            elif p["max_filing"] > max(h["value"] for h in prior_sales):
                tags.append("Grösster Verkauf in unseren Daten")
                score += 1.0
            if leader:
                score += 0.8
            sells.append(dict(item, tags=tags, score=score))

    # Chefs kaufen eigene Aktien: Officers/Directors, letzte 14 Tage, ohne Fonds und Grossaktionäre
    boss_from = (asof - dt.timedelta(days=13)).isoformat()
    bosses = []
    for p in positions:
        r = p["rec"]
        if p["code"] != "P" or p["last"] < boss_from or p["value"] < 100_000:
            continue
        if not (r["off"] or r["dir"]) or ENTITY_RE.search(r["owner"]) or "&" in r["owner"]:
            continue
        b = base(p)
        b["leader"] = any(x in LEADERS for x in role_parts(r))
        b["first_buy"] = not any(h["code"] == "P" for h in by_key[(p["owner_cik"], p["ticker"])] if h["filed"] < p["first"])
        bosses.append(b)
    bosses.sort(key=lambda x: -x["value"])
    bosses = bosses[:7]
    if bosses:
        b = bosses[0]
        n = b["filings"]
        how = "in einer einzigen Transaktion" if n == 1 else f"verteilt auf {n} Meldungen"
        first = " Es ist der erste Kauf dieser Person in unseren Daten." if b["first_buy"] else ""
        b["story"] = (f"{b['owner']} ({b['role']}) hat {money(b['value'])} aus der eigenen Tasche in Aktien von "
                      f"{b['issuer']} gesteckt, {how}. Unter allen Firmenchefs, Managern und Verwaltungsräten "
                      f"in den USA ist das der grösste Kauf am offenen Markt der letzten zwei Wochen.{first}")

    def top(items):
        seen, out = set(), []
        for it in sorted(items, key=lambda x: -x["score"]):
            if it["ticker"] in seen:
                continue
            seen.add(it["ticker"])
            it = dict(it)
            it.pop("score", None)
            out.append(it)
            if len(out) >= FEATURED:
                break
        return out

    flips.sort(key=lambda x: -x["value"])
    n_buys = sum(1 for p in positions if p["code"] == "P")
    n_sells = len(positions) - n_buys

    # Die Lage
    read = []
    pb = [x for x in all_pos if x["code"] == "P"]
    if pb:
        b = max(pb, key=lambda x: x["value"])
        read.append({"label": "Grösster Kauf", "text": f"{b['owner']}, {b['role']}, {money(b['value'])} von {b['ticker']}."})
    if buyers:
        t, owners_set = max(buyers.items(), key=lambda kv: (len(kv[1]), kv[0]))
        if len(owners_set) >= 2:
            iss = next((x["issuer"] for x in pb if x["ticker"] == t), t)
            s = since(t, max(x["filed"] for x in pb if x["ticker"] == t))
            extra = f", Aktie {pct_text(s)} seither" if s is not None else ""
            read.append({"label": "Breitester Cluster", "text": f"{iss} ({t}), {len(owners_set)} Käufer{extra}."})
    ps = [x for x in all_pos if x["code"] == "S"]
    if ps:
        s_ = max(ps, key=lambda x: x["value"])
        read.append({"label": "Grösster Verkauf", "text": f"{s_['owner']}, {s_['role']}, {money(s_['value'])} von {s_['ticker']}."})
    if flips:
        f0 = flips[0]
        verb = "kaufte" if f0["code"] == "P" else "verkaufte"
        before = "Verkäufen" if f0["code"] == "P" else "Käufen"
        read.append({"label": "Seitenwechsel", "text": (
            f"{count_ch(len(flips))} Insider haben die Seite gewechselt. Der grösste: {f0['owner']}, {f0['role']}, "
            f"{verb} {money(f0['value'])} {f0['ticker']} nach {before} im {month_long(f0['prior']['month'])}.")})
    for label, pat in FAMOUS:
        hits = [p for p in positions if re.search(pat, p["rec"]["owner"].upper())]
        if not hits:
            continue
        hits.sort(key=lambda p: -p["value"])
        texts = []
        for p in hits[:2]:
            verb = "kaufte" if p["code"] == "P" else "verkaufte"
            n = len(p["accs"])
            texts.append(f"{verb} {p['ticker']}, {money(p['value'])}" + (f" über {n} Meldungen" if n > 1 else ""))
        read.append({"label": label, "text": "; ".join(texts) + "."})

    clusters = []
    for t, s in sorted(buyers.items(), key=lambda kv: -len(kv[1]))[:FEATURED]:
        if len(s) < 3:
            break
        tb = [x for x in pb if x["ticker"] == t]
        clusters.append({"ticker": t, "issuer": tb[0]["issuer"], "buyers": len(s),
                         "value": sum(x["value"] for x in tb), "since": since(t, max(x["filed"] for x in tb))})

    # Kursinfos für Detailseiten
    quotes = {}
    for t, s in prices.items():
        if s:
            quotes[t] = {"last": round(s[-1][1], 4), "date": s[-1][0]}

    return {
        "asof": asof_s, "window_start": win_start, "history_start": hist_start,
        "counts": {"buys": n_buys, "sells": n_sells, "flips": len(flips)},
        "read": read, "buys": top(buys), "sells": top(sells), "flips": flips[:FEATURED],
        "clusters": clusters, "bosses": bosses, "all": all_pos, "all_flips": flips, "quotes": quotes, "trades": trades,
    }


# ----------------------------------------------------------------------------
# Startseite: Märkte, Nachrichten, "Der Markt in einer Minute"
# ----------------------------------------------------------------------------
def get_markets() -> list[dict]:
    """Letzter und vorheriger Schlusskurs für Indizes, Rohstoffe, Zinsen, Währungen."""
    try:
        import pandas as pd
        import yfinance as yf
    except ImportError:
        return []
    items = [(n, s, k, "idx") for n, s, k in INDICES] + [(n, s, k, "asset") for n, s, k in ASSETS]
    try:
        df = yf.download([s for _, s, _, _ in items], period="15d", auto_adjust=False,
                         progress=False, group_by="ticker", threads=True)
    except Exception as e:
        log(f"Marktdaten nicht verfügbar: {e}")
        return []
    out = []
    for name, sym, kind, group in items:
        try:
            col = df[sym]["Close"] if isinstance(df.columns, pd.MultiIndex) else df["Close"]
            s = col.dropna()
            if len(s) < 2:
                continue
            last, prev = float(s.iloc[-1]), float(s.iloc[-2])
            if kind == "yield" and last > 20:   # ältere Yahoo-Notation (Rendite × 10)
                last, prev = last / 10, prev / 10
            out.append({"name": name, "sym": sym, "kind": kind, "group": group, "last": round(last, 4),
                        "prev": round(prev, 4), "chg": round(last / prev - 1, 6) if prev else 0.0,
                        "date": s.index[-1].strftime("%Y-%m-%d")})
        except (KeyError, TypeError, ValueError):
            pass
    log(f"Marktdaten: {len(out)} Werte")
    return out


def _clean_text(s: str, limit: int = 240) -> str:
    import html as _html
    s = _html.unescape(re.sub(r"<[^>]+>", " ", _html.unescape(s or "")))
    s = " ".join(s.split())
    if len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0].rstrip(",;:–-") + " …"
    return s


def _parse_date(s: str):
    from email.utils import parsedate_to_datetime
    s = (s or "").strip()
    if not s:
        return None
    try:
        d = parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc)


def parse_feed(blob: bytes, source: str) -> list[dict]:
    try:
        root = ET.fromstring(blob)
    except ET.ParseError:
        return []
    A = "{http://www.w3.org/2005/Atom}"
    out = []
    entries = root.findall(".//item") or root.findall(f".//{A}entry")
    for it in entries:
        title = _t(it, "title") or _t(it, f"{A}title")
        link = _t(it, "link")
        if not link:
            el = it.find(f"{A}link")
            link = el.get("href", "") if el is not None else ""
        desc = _t(it, "description") or _t(it, f"{A}summary") or _t(it, f"{A}content")
        date = _parse_date(_t(it, "pubDate") or _t(it, f"{A}updated") or _t(it, f"{A}published"))
        if title and link.startswith("http"):
            out.append({"title": _clean_text(title, 160), "summary": _clean_text(desc), "link": link,
                        "source": source, "time": date.isoformat(timespec="minutes") if date else ""})
    return out


def get_news(following: list[str], issuers: dict[str, str]) -> tuple[list[dict], dict[str, list[dict]]]:
    try:
        import requests
    except ImportError:
        return [], {}
    s = requests.Session()
    s.headers.update({"User-Agent": BROWSER_UA, "Accept": "application/rss+xml, application/xml, text/xml, */*"})

    def fetch(url):
        try:
            r = s.get(url, timeout=20)
            return r.content if r.status_code == 200 else None
        except requests.RequestException:
            return None

    items = []
    for source, url in NEWS_FEEDS:
        blob = fetch(url)
        got = parse_feed(blob, source) if blob else []
        log(f"  Nachrichten {source}: {len(got)}")
        items += got
    now = dt.datetime.now(dt.timezone.utc)

    def fresh(lst, hours):
        seen, out = set(), []
        for it in sorted(lst, key=lambda x: x["time"], reverse=True):
            key = re.sub(r"\W+", "", it["title"].lower())[:80]
            if key in seen:
                continue
            seen.add(key)
            if it["time"] and (now - dt.datetime.fromisoformat(it["time"])).total_seconds() > hours * 3600:
                continue
            out.append(it)
        return out

    news = fresh(items, 48)[:16]

    names = {}
    for t in following[:20]:
        blob = fetch(TICKER_NEWS_URL.format(t=t))
        got = parse_feed(blob, "Yahoo Finance") if blob else []
        word = _issuer_word(issuers.get(t, ""))
        pat = re.compile(rf"\b{re.escape(t)}\b" + (rf"|\b{re.escape(word)}\b" if word else ""), re.I)
        got += [dict(it) for it in items if pat.search(it["title"])]
        lst = fresh(got, 24 * 7)[:4]
        if lst:
            names[t] = lst
    return news, names


NEWS_KEEP_DAYS = 14   # so viele Tage bleiben ältere Schlagzeilen gespeichert


def update_news_archive(news: list[dict], now: dt.datetime) -> dict[str, list[dict]]:
    """Schlagzeilen pro Tag sammeln (Schweizer Zeit), damit ältere Tage nachlesbar bleiben."""
    path = os.path.join(DATA_DIR, "news_archive.json")
    try:
        with open(path, encoding="utf-8") as f:
            arch = json.load(f)
    except (OSError, ValueError):
        arch = {}
    seen = {re.sub(r"\W+", "", it["title"].lower())[:80] for day in arch.values() for it in day}
    for it in news:
        key = re.sub(r"\W+", "", it["title"].lower())[:80]
        if key in seen:
            continue
        seen.add(key)
        when = dt.datetime.fromisoformat(it["time"]).astimezone(TZ) if it.get("time") else now
        arch.setdefault(when.date().isoformat(), []).append(it)
    cutoff = (now.date() - dt.timedelta(days=NEWS_KEEP_DAYS - 1)).isoformat()
    arch = {d: sorted(v, key=lambda x: x.get("time", ""), reverse=True)
            for d, v in sorted(arch.items(), reverse=True) if d >= cutoff}
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(arch, f, ensure_ascii=False, indent=0)
    return arch


def _issuer_word(issuer: str) -> str:
    w = re.split(r"[\s,.]+", issuer.strip())[0] if issuer else ""
    return w if len(w) >= 4 and w.upper() not in {"THE", "FIRST", "UNITED", "AMERICAN", "GLOBAL"} else ""


def fmt_num(x: float, dec: int = 0) -> str:
    return f"{x:,.{dec}f}".replace(",", "’")


def pct2(p: float) -> str:
    s = f"{abs(p) * 100:.2f}%"
    return ("+" if p > 0 else "−" if p < 0 else "±") + s


def market_story(markets: list[dict], bosses: list[dict], res_read: list[dict]) -> dict:
    m = {x["name"]: x for x in markets}
    if not m:
        return {}

    def move(x, big=0.02, mid=0.005):
        c = x["chg"]
        if c >= big:
            return "springt"
        if c <= -big:
            return "bricht ein" if c <= -0.04 else "fällt deutlich"
        if c >= mid:
            return "steigt"
        if c <= -mid:
            return "fällt"
        return "leicht im Plus" if c > 0 else "leicht im Minus" if c < 0 else "unverändert"

    # Schlagzeile: die zwei auffälligsten Bewegungen
    cands = [m[n] for n in ("S&P 500", "Nasdaq", "Dow", "SMI", "DAX", "Gold", "Silber", "Öl (WTI)", "Bitcoin") if n in m]
    weight = lambda x: abs(x["chg"]) * (1.6 if x["group"] == "idx" else 1.0) * (0.5 if x["name"] == "Bitcoin" else 1)
    top2 = sorted(cands, key=weight, reverse=True)[:2]
    parts = []
    for x in top2:
        mv = move(x)
        parts.append(f"{x['name']} {mv}" + (f" {abs(x['chg']) * 100:.1f}%" if abs(x["chg"]) >= 0.005 else ""))
    headline = ", ".join(parts)

    def verb(x):
        c = x["chg"]
        if abs(c) < 0.001:
            return "blieb nahezu unverändert"
        return f"{'stieg' if c > 0 else 'fiel'} um {abs(c) * 100:.2f}%"

    paras = []
    us = [m[n] for n in ("S&P 500", "Dow", "Nasdaq") if n in m]
    if us:
        ups = sum(x["chg"] > 0 for x in us)
        intro = ("Die US-Börsen legten zu" if ups == len(us) else
                 "Die US-Börsen gaben nach" if ups == 0 else "Die US-Börsen gingen getrennte Wege")
        p = intro + ": " + ", ".join(f"{x['name']} {pct2(x['chg'])} auf {fmt_num(x['last'], 2)}" for x in us) + "."
        eu = [m[n] for n in ("SMI", "DAX", "FTSE 100") if n in m]
        if eu:
            p += " Europa: " + ", ".join(f"{x['name']} {pct2(x['chg'])}" for x in eu) + "."
        asia = [m[n] for n in ("Nikkei", "Hang Seng") if n in m]
        if asia:
            p += " Asien: " + ", ".join(f"{x['name']} {pct2(x['chg'])}" for x in asia) + "."
        paras.append(p)
    p = []
    if "Gold" in m:
        g = m["Gold"]
        p.append(f"Gold {verb(g)} auf ${fmt_num(g['last'], 2)}")
        if "Silber" in m:
            s_ = m["Silber"]
            p[-1] += f", Silber {verb(s_)} auf ${fmt_num(s_['last'], 2)}"
        p[-1] += "."
    if "Öl (WTI)" in m:
        o = m["Öl (WTI)"]
        p.append(f"Ein Fass Öl (WTI) kostet ${fmt_num(o['last'], 2)} ({pct2(o['chg'])}).")
    if "US 10J" in m:
        y = m["US 10J"]
        bp = round((y["last"] - y["prev"]) * 100)
        p.append(f"Die Rendite zehnjähriger US-Staatsanleihen liegt bei {y['last']:.2f}% "
                 f"({'+' if bp > 0 else '−' if bp < 0 else '±'}{abs(bp)} Basispunkte).")
    if "VIX" in m:
        v = m["VIX"]["last"]
        lvl = "tief" if v < 14 else "moderat" if v < 20 else "erhöht" if v < 30 else "hoch"
        p.append(f"Der VIX steht bei {v:.1f}, die erwartete Schwankung ist damit {lvl}.")
    if "USD/CHF" in m:
        p.append(f"Ein Dollar kostet {m['USD/CHF']['last']:.4f} Franken.")
    if p:
        paras.append(" ".join(p))
    if bosses:
        b = bosses[0]
        paras.append(f"Bei den Insidern sticht {b['owner']} heraus: {b['role']} bei {b['issuer']}, "
                     f"{money(b['value'])} aus eigener Tasche in den letzten zwei Wochen.")

    # Stimmungszeile
    idx = [x for x in markets if x["group"] == "idx"]
    ups = sum(x["chg"] > 0 for x in idx)
    if not idx:
        tone = "Märkte"
    elif ups >= 0.75 * len(idx):
        tone = "Märkte überwiegend fester"
    elif ups <= 0.25 * len(idx):
        tone = "Märkte überwiegend schwächer"
    else:
        tone = "Märkte ausgeglichen"
    vix = m.get("VIX", {}).get("last")
    if vix:
        tone += " – Volatilität " + ("tief" if vix < 14 else "moderat" if vix < 20 else "erhöht" if vix < 30 else "hoch")
    return {"headline": headline, "paragraphs": paras, "mood": tone + "."}


# ----------------------------------------------------------------------------
# Website schreiben
# ----------------------------------------------------------------------------
def read_following() -> list[str]:
    """Ticker aus following.txt (eine Zeile pro Ticker)."""
    return _read_follow_file()[0]


def read_following_people() -> list[str]:
    """Insider aus following.txt: Zeilen wie '@1211060 Peter Thiel' (CIK der Person)."""
    return _read_follow_file()[1]


def _read_follow_file():
    tickers, people = [], []
    try:
        with open(FOLLOW_FILE, encoding="utf-8") as f:
            for line in f:
                raw = line.split("#")[0].strip()
                m = re.match(r"^@\s*0*(\d{1,10})\b", raw)
                if m:
                    if m.group(1) not in people:
                        people.append(m.group(1))
                    continue
                t = valid_ticker(raw)
                if t and t not in tickers:
                    tickers.append(t)
    except OSError:
        pass
    return tickers, people


def r4(x):
    return None if x is None else round(x, 4)


def write_site(res: dict, following: list[str], now: dt.datetime, history_from: str, home: dict | None = None):
    if os.path.isdir(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    os.makedirs(os.path.join(OUT_DIR, "t"))

    with open(TEMPLATE, encoding="utf-8") as f:
        html = f.read().replace("__SITE_NAME__", SITE_NAME)
    with open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    open(os.path.join(OUT_DIR, ".nojekyll"), "w").close()

    def clean(items):
        out = []
        for it in items:
            it = dict(it)
            it["since"] = r4(it.get("since"))
            out.append(it)
        return out

    data = {
        "site": {"name": SITE_NAME, "generated": now.isoformat(timespec="minutes"),
                 "asof": res["asof"], "window_start": res["window_start"], "history_from": history_from},
        "counts": res["counts"], "read": res["read"],
        "buys": clean(res["buys"]), "sells": clean(res["sells"]), "flips": clean(res["flips"]),
        "clusters": clean(res["clusters"]), "following": following,
        "following_people": read_following_people(),
        "bosses": clean(res.get("bosses", [])),
    }
    data.update(home or {})
    dump(os.path.join(OUT_DIR, "data.json"), data)

    # Alle Positionen der letzten 30 Tage (für die vollständigen Listen und "Following")
    keys = ["ticker", "issuer", "owner", "role", "code", "value", "filings", "filed", "since", "cik"]
    rows = [[it[k] if k != "since" else r4(it[k]) for k in keys]
            for it in sorted(res["all"], key=lambda x: -x["value"])]
    flips = [[f["ticker"], f["issuer"], f["owner"], f["role"], f["code"], f["value"], f["filings"], f["filed"],
              r4(f["since"]), f["prior"]["code"], f["prior"]["value"], f["prior"]["month"], f["cik"]] for f in res["all_flips"]]
    dump(os.path.join(OUT_DIR, "all.json"), {"keys": keys, "rows": rows, "flips": flips})

    # Eine Datei pro Ticker mit der gesamten Historie
    per = collections.defaultdict(list)
    for r in res["trades"]:
        per[r["ticker"]].append(r)
    for t, rs in per.items():
        rs.sort(key=lambda r: (r["filed"], r["value"]), reverse=True)
        doc = {
            "ticker": t, "issuer": smart_case(rs[0]["issuer"]), "quote": res["quotes"].get(t),
            "keys": ["filed", "tdate", "owner", "role", "code", "shares", "price", "value", "plan", "cik"],
            "rows": [[r["filed"], r["tdate"], pretty_name(r["owner"]), role_text(r), r["code"], round(r["shares"]),
                      round(r["price"], 2), round(r["value"]), r.get("plan", ""), r["owner_cik"]] for r in rs],
        }
        dump(os.path.join(OUT_DIR, "t", f"{t}.json"), doc)

    # Personenverzeichnis: alle Insider der letzten 2 Jahre (für Suche und "Following")
    people = {}
    for r in sorted(res["trades"], key=lambda r: r["filed"], reverse=True):
        if r["value"] < MIN_VALUE:
            continue
        p = people.get(r["owner_cik"])
        if p is None:
            p = people[r["owner_cik"]] = {"name": pretty_name(r["owner"]), "role": role_text(r), "last": r["filed"],
                                          "tickers": [], "issuers": [], "b": 0, "s": 0}
        if r["ticker"] not in p["tickers"] and len(p["tickers"]) < 12:
            p["tickers"].append(r["ticker"])
            p["issuers"].append(smart_case(r["issuer"]))
        p["b" if r["code"] == "P" else "s"] += 1
    dump(os.path.join(OUT_DIR, "people.json"), {
        "keys": ["cik", "name", "role", "last", "tickers", "issuers", "buys", "sells"],
        "rows": [[c, p["name"], p["role"], p["last"], p["tickers"], p["issuers"][:3], p["b"], p["s"]]
                 for c, p in people.items()]})
    log(f"Website geschrieben: {len(per)} Ticker, {count_ch(len(rows))} Positionen im Fenster.")


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))


# ----------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description="Insider-Dashboard bauen")
    ap.add_argument("--no-fetch", action="store_true", help="keine neuen Daten holen")
    ap.add_argument("--time-budget", type=float, default=300, help="Minuten für den Datenabruf")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--today", help="Datum überschreiben (JJJJ-MM-TT), nur für Tests")
    ap.add_argument("--stocks-neu", action="store_true", help="Stocks-Tab sofort komplett neu aufbauen")
    args = ap.parse_args(argv)

    start = time.monotonic()
    now = dt.datetime.now(TZ)
    today = dt.date.fromisoformat(args.today) if args.today else now.date()
    hist_start = today - dt.timedelta(days=HISTORY_DAYS)

    store = Store()
    store.load()
    st = load_state()

    if not args.no_fetch:
        ua = os.environ.get("SEC_USER_AGENT", "").strip()
        if "@" not in ua:
            sys.exit("Fehler: Die Umgebungsvariable SEC_USER_AGENT fehlt oder enthält keine E-Mail-Adresse.\n"
                     "Auf GitHub: Settings → Secrets and variables → Actions → New repository secret,\n"
                     "Name SEC_USER_AGENT, Wert z. B. 'Vorname Nachname name@mail.ch'.")
        update(Sec(ua), store, st, today, start + args.time_budget * 60, args.workers)

    store.prune(hist_start)
    save_state(st, hist_start)

    latest = max((r["filed"] for r in store.all()), default=None)
    if latest is None:
        sys.exit("Fehler: Noch keine Daten vorhanden.")
    asof = min(dt.date.fromisoformat(latest), today)
    following = read_following()
    res = analyze(store, asof, following)

    # Startseite: Märkte und Nachrichten (Fehler hier dürfen den Rest nie stoppen)
    home = {"markets": [], "news": [], "names_news": {}, "story": {}}
    try:
        home["markets"] = get_markets()
    except Exception as e:
        log(f"Marktdaten übersprungen: {e}")
    try:
        issuers = {x["ticker"]: x["issuer"] for x in res["all"]}
        for r in res["trades"]:
            issuers.setdefault(r["ticker"], r["issuer"])
        home["news"], home["names_news"] = get_news(following, issuers)
    except Exception as e:
        log(f"Nachrichten übersprungen: {e}")
    home["story"] = market_story(home["markets"], res.get("bosses", []), res["read"])
    news_archive = {}
    try:
        news_archive = update_news_archive(home["news"], now)
    except Exception as e:
        log(f"Schlagzeilen-Archiv übersprungen: {e}")

    # Metals-Tab
    mdata = None
    try:
        import metals
        mdata = metals.build(DATA_DIR, now, home["news"])
        home["spot"] = mdata.get("spot", [])
    except Exception as e:
        log(f"Metals übersprungen: {e}")

    earliest = min((r["filed"] for r in store.all()), default=asof.isoformat())
    write_site(res, following, now, max(earliest, hist_start.isoformat()), home)
    if mdata:
        dump(os.path.join(OUT_DIR, "metals.json"), mdata)
    dump(os.path.join(OUT_DIR, "news_archive.json"), news_archive)

    # Stocks-Tab: Value-Screener (einmal täglich neu, sonst aus dem Zwischenspeicher)
    try:
        from pathlib import Path
        import stocks
        ua = os.environ.get("SEC_USER_AGENT", "").strip() if not args.no_fetch else ""
        stocks.build(Path(OUT_DIR), Path(DATA_DIR), now, ua or None, force=args.stocks_neu)
    except Exception as e:
        log(f"Stocks übersprungen: {e}")

    # Funds-Tab: ETFs (Kurse einmal täglich, Details im Wechsel)
    try:
        from pathlib import Path
        import funds
        funds.build(Path(OUT_DIR), Path(DATA_DIR), now, online=not args.no_fetch)
    except Exception as e:
        log(f"Funds übersprungen: {e}")

    # Research-Tab: deine eigenen Berichte aus dem Ordner research/
    try:
        from pathlib import Path
        import research
        research.build(Path(OUT_DIR), Path(DATA_DIR), now)
    except Exception as e:
        log(f"Research übersprungen: {e}")
    log(f"Fertig in {(time.monotonic() - start) / 60:.1f} Minuten. Stand: {asof}")


if __name__ == "__main__":
    main()
