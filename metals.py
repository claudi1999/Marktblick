"""
Metals-Tab für Marktblick.

Sammelt Kurse (Gold, Silber, Platin, Palladium, Kupfer, Minen-ETFs, Gold in Franken),
die wöchentliche CFTC-Positionierung der Profis, die Lagerbestände der COMEX in New York
und schreibt daraus jeden Tag die "Metals Minute" – eine Kolumne auf Deutsch.
Alle Texte entstehen regelbasiert aus den Zahlen, ohne KI und ohne Kosten.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import os
import re

METALS = [  # Schlüssel, Name, Yahoo-Symbol, Einheit
    ("gold", "Gold", "GC=F", "Unze"),
    ("silver", "Silber", "SI=F", "Unze"),
    ("platinum", "Platin", "PL=F", "Unze"),
    ("palladium", "Palladium", "PA=F", "Unze"),
    ("copper", "Kupfer", "HG=F", "Pfund"),
]
EXTRA = [
    ("gdx", "Goldminen (GDX)", "GDX"),
    ("sil", "Silberminen (SIL)", "SIL"),
    ("usdchf", "USD/CHF", "USDCHF=X"),
    ("tnx", "US 10J", "^TNX"),
    ("dxy", "Dollar-Index", "DX-Y.NYB"),
]
COT_CODES = {"gold": "088691", "silver": "084691", "copper": "085692"}
COT_URL = "https://publicreporting.cftc.gov/resource/72hh-3qpy.json"
VAULT_URLS = {
    "gold": "https://www.cmegroup.com/delivery_reports/Gold_Stocks.xls",
    "silver": "https://www.cmegroup.com/delivery_reports/Silver_stocks.xls",
}
BROWSER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
NEWS_RE = re.compile(r"\b(gold|silver|copper|platinum|palladium|bullion|precious metals?|miners?|mining)\b", re.I)

WEEKDAYS = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September",
          "Oktober", "November", "Dezember"]
MONTHS_SHORT = ["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sep.", "Okt.", "Nov.", "Dez."]


def log(*a):
    print(*a, flush=True)


# ----------------------------------------------------------------------------
# Formatierung
# ----------------------------------------------------------------------------
def num(x: float, dec: int = 2) -> str:
    return f"{x:,.{dec}f}".replace(",", "’")


def usd(x: float, dec: int = 2) -> str:
    return "$" + num(x, dec)


def pct(x: float, dec: int = 1) -> str:
    return f"{abs(x) * 100:.{dec}f}%"


def spct(x: float, dec: int = 1) -> str:
    return ("+" if x > 0 else "−" if x < 0 else "±") + pct(x, dec)


def d_long(iso: str) -> str:
    d = dt.date.fromisoformat(iso[:10])
    return f"{d.day}. {MONTHS[d.month - 1]}"


def d_short(iso: str) -> str:
    d = dt.date.fromisoformat(iso[:10])
    return f"{d.day}. {MONTHS_SHORT[d.month - 1]}"


def weekday(iso: str) -> str:
    return WEEKDAYS[dt.date.fromisoformat(iso[:10]).weekday()]


def round_level(price: float) -> int:
    step = 100 if price >= 1000 else 10 if price >= 100 else 1
    return step


# ----------------------------------------------------------------------------
# Daten holen (diese Funktionen werden im Test ersetzt)
# ----------------------------------------------------------------------------
def get_series(years: int = 6) -> dict[str, list[tuple[str, float]]]:
    """Tägliche Schlusskurse aller Metalle und Vergleichswerte."""
    import pandas as pd
    import yfinance as yf
    syms = {k: s for k, _, s, _ in METALS} | {k: s for k, _, s in EXTRA}
    df = yf.download(list(syms.values()), period=f"{years}y", auto_adjust=False, progress=False,
                     group_by="ticker", threads=True)
    out = {}
    for key, sym in syms.items():
        try:
            col = df[sym]["Close"] if isinstance(df.columns, pd.MultiIndex) else df["Close"]
            s = col.dropna()
            out[key] = [(i.strftime("%Y-%m-%d"), float(v)) for i, v in s.items()]
        except (KeyError, TypeError):
            pass
    if "tnx" in out and out["tnx"] and out["tnx"][-1][1] > 20:
        out["tnx"] = [(d, v / 10) for d, v in out["tnx"]]
    return out


def get_cot(years: int = 3) -> dict[str, list[dict]]:
    """Wöchentliche CFTC-Berichte (Disaggregated, nur Futures)."""
    import requests
    since = (dt.date.today() - dt.timedelta(days=365 * years)).isoformat()
    out = {}
    for metal, code in COT_CODES.items():
        params = {"cftc_contract_market_code": code, "$order": "report_date_as_yyyy_mm_dd ASC",
                  "$where": f"report_date_as_yyyy_mm_dd >= '{since}'", "$limit": "1000"}
        try:
            r = requests.get(COT_URL, params=params, timeout=30, headers={"User-Agent": BROWSER_UA})
            rows = r.json() if r.status_code == 200 else []
        except Exception as e:
            log(f"  CFTC {metal}: {e}")
            rows = []
        series = []
        for x in rows:
            try:
                ml, ms = float(x["m_money_positions_long_all"]), float(x["m_money_positions_short_all"])
                sl, ss = float(x["swap_positions_long_all"]), float(x["swap__positions_short_all"])
                series.append({"date": x["report_date_as_yyyy_mm_dd"][:10], "mm_long": ml, "mm_short": ms,
                               "swap_long": sl, "swap_short": ss, "mm_net": ml - ms, "swap_net": sl - ss,
                               "oi": float(x.get("open_interest_all", 0) or 0)})
            except (KeyError, ValueError, TypeError):
                pass
        log(f"  CFTC {metal}: {len(series)} Wochen")
        if series:
            out[metal] = series
    return out


def get_vault() -> dict[str, dict]:
    """Aktueller Lagerbestand der COMEX (registriert / berechtigt / total) in Unzen."""
    import requests
    out = {}
    for metal, url in VAULT_URLS.items():
        try:
            r = requests.get(url, timeout=30, headers={"User-Agent": BROWSER_UA, "Accept": "*/*",
                                                         "Referer": "https://www.cmegroup.com/"})
            if r.status_code != 200 or len(r.content) < 2000:
                log(f"  COMEX {metal}: nicht erreichbar ({r.status_code})")
                continue
            vals = parse_vault_xls(r.content)
            if vals:
                out[metal] = vals
                log(f"  COMEX {metal}: {vals}")
        except Exception as e:
            log(f"  COMEX {metal}: {e}")
    return out


def parse_vault_xls(blob: bytes) -> dict | None:
    import pandas as pd
    df = pd.read_excel(io.BytesIO(blob), header=None)
    res = {}
    for _, row in df.iterrows():
        cells = [c for c in row.tolist() if not (isinstance(c, float) and c != c)]
        if not cells:
            continue
        label = str(cells[0]).strip().lower()
        nums = [float(c) for c in cells[1:] if isinstance(c, (int, float))]
        if not nums:
            continue
        if "total registered" in label:
            res["registered"] = nums[-1]
        elif "total eligible" in label:
            res["eligible"] = nums[-1]
        elif "combined total" in label or label == "total":
            res["total"] = nums[-1]
    if "registered" in res and "eligible" in res and "total" not in res:
        res["total"] = res["registered"] + res["eligible"]
    return res or None


# ----------------------------------------------------------------------------
# Hilfsrechnungen
# ----------------------------------------------------------------------------
def value_on(series, day: str):
    best = None
    for d, v in series:
        if d <= day:
            best = v
        else:
            break
    return best


def perf(series) -> dict:
    if len(series) < 2:
        return {}
    last_d, last = series[-1]
    ld = dt.date.fromisoformat(last_d)
    out = {"1T": last / series[-2][1] - 1}
    for k, days in (("1W", 7), ("1M", 30), ("3M", 91), ("1J", 365), ("5J", 365 * 5)):
        v = value_on(series, (ld - dt.timedelta(days=days)).isoformat())
        if v and series[0][0] <= (ld - dt.timedelta(days=days)).isoformat():
            out[k] = last / v - 1
    v = value_on(series, f"{ld.year - 1}-12-31")
    if v:
        out["YTD"] = last / v - 1
    return {k: round(x, 5) for k, x in out.items()}


def ratio_series(a, b):
    bd = dict(b)
    return [(d, round(v / bd[d], 4)) for d, v in a if d in bd and bd[d]]


def multiply_fx(a, fx):
    out, j, cur = [], 0, None
    for d, v in a:
        while j < len(fx) and fx[j][0] <= d:
            cur = fx[j][1]
            j += 1
        if cur:
            out.append((d, round(v * cur, 2)))
    return out


def tail(series, days: int):
    if not series:
        return []
    start = (dt.date.fromisoformat(series[-1][0]) - dt.timedelta(days=days)).isoformat()
    return [(d, v) for d, v in series if d >= start]


def compact(series, rnd=4):
    return [[d, round(v, rnd)] for d, v in series]


# ----------------------------------------------------------------------------
# Lagerbestand: Verlauf selbst aufbauen (die COMEX liefert nur den aktuellen Tag)
# ----------------------------------------------------------------------------
def update_vault_history(data_dir: str, today: str, current: dict) -> dict[str, list[dict]]:
    path = os.path.join(data_dir, "vault.csv")
    rows = []
    if os.path.exists(path):
        with open(path, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
    for metal, v in current.items():
        rows = [r for r in rows if not (r["date"] == today and r["metal"] == metal)]
        rows.append({"date": today, "metal": metal, "registered": v.get("registered", ""),
                     "eligible": v.get("eligible", ""), "total": v.get("total", "")})
    rows.sort(key=lambda r: (r["metal"], r["date"]))
    if current:
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["date", "metal", "registered", "eligible", "total"])
            w.writeheader()
            w.writerows(rows)
    out: dict[str, list[dict]] = {}
    for r in rows:
        try:
            out.setdefault(r["metal"], []).append({"date": r["date"], "registered": float(r["registered"] or 0),
                                                   "eligible": float(r["eligible"] or 0), "total": float(r["total"] or 0)})
        except ValueError:
            pass
    return out


# ----------------------------------------------------------------------------
# Die Metals Minute
# ----------------------------------------------------------------------------
def write_column(S: dict, cot: dict, vault: dict, news: list[dict]) -> dict:
    g, s, c = S.get("gold", []), S.get("silver", []), S.get("copper", [])
    if len(g) < 3:
        return {}
    gd, gl = g[-1]
    gp = g[-2][1]
    gchg = gl / gp - 1
    gprev_chg = g[-2][1] / g[-3][1] - 1
    sl = s[-1][1] if s else None
    schg = (s[-1][1] / s[-2][1] - 1) if len(s) > 1 else 0
    sprev = (s[-2][1] / s[-3][1] - 1) if len(s) > 2 else 0
    cl = c[-1][1] if c else None
    cchg = (c[-1][1] / c[-2][1] - 1) if len(c) > 1 else 0
    y1 = tail(g, 365)
    hi_d, hi = max(y1, key=lambda x: x[1])
    lo_d, lo = min(y1, key=lambda x: x[1])

    def verb(x, strong=0.02):
        if x >= strong:
            return "springt"
        if x >= 0.005:
            return "steigt"
        if x > 0.001:
            return "legt leicht zu"
        if x <= -strong:
            return "rutscht ab"
        if x <= -0.005:
            return "fällt"
        if x < -0.001:
            return "gibt leicht nach"
        return "tritt an Ort"

    # --- Schlagzeile ---
    step = round_level(gl)
    lvl_now, lvl_prev = int(gl // step) * step, int(gp // step) * step
    if gl >= hi and gchg > 0:
        headline = f"Gold markiert ein neues Jahreshoch bei {usd(gl, 0)}"
    elif lvl_now > lvl_prev and gchg > 0:
        headline = f"Gold klettert über {usd(lvl_now, 0)}"
    elif lvl_now < lvl_prev and gchg < 0:
        headline = f"Gold fällt unter {usd(lvl_prev, 0)}"
    elif gprev_chg >= 0.015 and gchg <= -0.008:
        headline = f"Gold gibt den Sprung vom {weekday(g[-2][0])} wieder ab"
    elif gprev_chg <= -0.015 and gchg >= 0.008:
        headline = f"Gold holt den Rückschlag vom {weekday(g[-2][0])} auf"
    elif s and abs(schg) >= 0.025 and abs(schg) >= 2 * abs(gchg):
        headline = f"Silber {verb(schg)} um {pct(schg)}, Gold {verb(gchg, 0.015)}"
    elif s and c and all(x >= 0.005 for x in (gchg, schg, cchg)):
        headline = "Alle drei Metalle legen zu"
    elif s and c and all(x <= -0.005 for x in (gchg, schg, cchg)):
        headline = "Alle drei Metalle geben nach"
    else:
        headline = f"Gold {verb(gchg)}" + (f" auf {usd(gl, 0)}" if abs(gchg) > 0.001 else f" bei {usd(gl, 0)}")

    dek = f"Gold {verb(gchg)} {'um ' + pct(gchg) + ' ' if abs(gchg) > 0.001 else ''}auf {usd(gl)}"
    if gprev_chg and abs(gprev_chg) >= 0.01:
        dek += f", nachdem es am Vortag {pct(gprev_chg)} {'gewonnen' if gprev_chg > 0 else 'verloren'} hatte"
    dek += "."
    extra = []
    if s:
        extra.append(f"Silber {spct(schg)}")
    if c:
        extra.append(f"Kupfer {spct(cchg)}")
    if extra:
        dek += " " + ", ".join(extra) + "."

    P = []
    # 1) Gold heute
    p = (f"Gold steht bei {usd(gl)}. Das ist {'ein Plus' if gchg > 0 else 'ein Minus' if gchg < 0 else 'keine Veränderung'}"
         f"{' von ' + pct(gchg) if abs(gchg) > 0.0005 else ''} gegenüber dem Schlusskurs von {usd(gp)} am {weekday(g[-2][0])}.")
    if abs(gprev_chg) >= 0.01:
        if (gprev_chg > 0) != (gchg > 0) and abs(gchg) >= 0.3 * abs(gprev_chg):
            share = min(abs(gchg) / abs(gprev_chg), 1)
            how = "Fast der ganze" if share > 0.8 else "Ein guter Teil des" if share > 0.4 else "Ein Teil des"
            p += (f" Dabei hatte Gold am Vortag noch {pct(gprev_chg)} "
                  f"{'zugelegt' if gprev_chg > 0 else 'verloren'}. {how} {'Gewinns' if gprev_chg > 0 else 'Verlusts'} ist wieder weg.")
        elif (gprev_chg > 0) == (gchg > 0):
            p += f" Schon am {weekday(g[-2][0])} hatte Gold {spct(gprev_chg)} gemacht – es ist der zweite {'starke' if gprev_chg > 0 else 'schwache'} Tag in Folge."
    P.append(p)

    # 2) Zinsen und Dollar
    t, x = S.get("tnx", []), S.get("dxy", [])
    if len(t) > 1:
        bp = round((t[-1][1] - t[-2][1]) * 100)
        p = f"Im Hintergrund: Die Rendite zehnjähriger US-Staatsanleihen liegt bei {t[-1][1]:.2f}% ({'+' if bp > 0 else '−' if bp < 0 else '±'}{abs(bp)} Basispunkte)"
        if len(x) > 1:
            xc = x[-1][1] / x[-2][1] - 1
            p += f", der Dollar-Index bei {x[-1][1]:.1f} ({spct(xc, 2)})"
        p += ". Gold zahlt keine Zinsen. "
        if bp > 0:
            p += ("Steigen die Renditen, muss Gold mit Anleihen konkurrieren, die verlässlich zahlen – das ist meist Gegenwind. ")
        elif bp < 0:
            p += "Sinken die Renditen, wird es billiger, Gold statt Anleihen zu halten – das ist meist Rückenwind. "
        else:
            p += "Bleiben die Renditen stabil, kommt von dieser Seite kaum Druck. "
        if len(x) > 1:
            p += ("Ein stärkerer Dollar macht Gold für Käufer ausserhalb der USA zudem teurer." if x[-1][1] > x[-2][1]
                  else "Ein schwächerer Dollar macht Gold für Käufer ausserhalb der USA zudem günstiger.")
        P.append(p.strip())

    # 3) Das grössere Bild
    gap = 1 - gl / hi
    if gap < 0.005:
        p = f"Das grössere Bild: Gold notiert auf dem höchsten Stand der letzten zwölf Monate."
    else:
        p = (f"Das grössere Bild: Gold liegt {pct(gap)} unter seinem 12-Monats-Hoch von {usd(hi, 0)}, "
             f"erreicht am {d_long(hi_d)} {hi_d[:4]}.")
        if lo_d > hi_d:
            p += f" Der Tiefpunkt seither lag bei {usd(lo, 0)} am {d_long(lo_d)}; seitdem {'hat es ' + pct(gl / lo - 1) + ' aufgeholt' if gl > lo else 'gab es keine Erholung'}."
    pf = perf(g)
    if "YTD" in pf:
        p += f" Seit Jahresbeginn steht Gold bei {spct(pf['YTD'])}."
    P.append(p)

    # 4) Wer wettet worauf (CFTC)
    gc = cot.get("gold", [])
    if len(gc) >= 2:
        a, b = gc[-1], gc[-2]
        mm, sw, swb = a["mm_net"], a["swap_net"], b["swap_net"]
        p = (f"Wer wettet worauf? Laut dem wöchentlichen Bericht der US-Aufsicht CFTC (Stand {d_long(a['date'])}) "
             f"halten Hedgefonds netto {num(abs(mm), 0)} Kontrakte {'auf steigendes' if mm > 0 else 'auf fallendes'} Gold. "
             f"Die grossen Banken halten netto {num(abs(sw), 0)} Kontrakte {'auf fallendes' if sw < 0 else 'auf steigendes'} Gold.")
        if abs(sw - swb) >= 1000:
            p += (f" Eine Woche zuvor waren es {num(abs(swb), 0)} – sie haben ihre Wette also "
                  f"{'ausgebaut' if abs(sw) > abs(swb) else 'etwas zurückgefahren'}.")
        idx = cot_index(gc)
        if idx is not None and idx >= 0.85:
            p += " Die Hedgefonds sind so optimistisch wie selten in den letzten drei Jahren. Wenn fast alle in dieselbe Richtung setzen, wird der Ausgang eng – kippt die Stimmung, kann der Kurs heftig reagieren."
        elif idx is not None and idx <= 0.15:
            p += " Die Hedgefonds sind so vorsichtig wie selten in den letzten drei Jahren. Das heisst oft: Viele Verkäufer sind schon draussen."
        P.append(p)

    # 5) Lager in New York
    vg = vault.get("gold", [])
    if len(vg) >= 2:
        now_, first = vg[-1], vg[0]
        p = (f"Physisches Gold in den Lagern der COMEX in New York: {num(now_['total'] / 1e6, 2)} Millionen Unzen, "
             f"davon {num(now_['registered'] / 1e6, 2)} Millionen sofort lieferbar. Am {d_long(first['date'])} {first['date'][:4]} "
             f"waren es insgesamt {num(first['total'] / 1e6, 2)} Millionen. ")
        p += ("Weniger Metall im Lager heisst: Es wurde abgezogen, oft weil jemand echte Barren haben will." if now_["total"] < first["total"]
              else "Mehr Metall im Lager heisst: Es wird eingelagert, der physische Markt ist entspannt.")
        P.append(p)

    # 6) Silber
    if sl:
        p = f"Silber steht bei {usd(sl)}, {spct(schg)} gegenüber dem Vortag."
        if abs(sprev) >= 0.02:
            same = (sprev > 0) == (schg > 0)
            p += (f" Schon am {weekday(s[-2][0])} hatte Silber {spct(sprev)} gemacht." if same
                  else f" Am {weekday(s[-2][0])} hatte Silber noch {spct(sprev)} gemacht – {'fast alles davon ist wieder weg' if abs(schg) >= 0.8 * abs(sprev) else 'ein Teil davon ist wieder weg'}.")
        P.append(p)

    # 7) Gold-Silber-Verhältnis
    gs = ratio_series(g, s) if s else []
    if len(gs) > 70:
        r_now = gs[-1][1]
        r_1m = value_on(gs, (dt.date.fromisoformat(gs[-1][0]) - dt.timedelta(days=30)).isoformat())
        r_3m = value_on(gs, (dt.date.fromisoformat(gs[-1][0]) - dt.timedelta(days=91)).isoformat())
        p = (f"Für eine Unze Gold braucht es gerade {num(r_now, 1)} Unzen Silber. Vor einem Monat waren es "
             f"{num(r_1m, 1)}, vor drei Monaten {num(r_3m, 1)}. ")
        if r_now > r_1m > r_3m:
            p += "Die Zahl steigt seit Wochen: Silber fällt Schritt für Schritt hinter Gold zurück – oft ein Zeichen, dass Anleger vorsichtig sind."
        elif r_now < r_1m < r_3m:
            p += "Die Zahl sinkt seit Wochen: Silber holt gegenüber Gold auf – oft ein Zeichen, dass Anleger mutiger werden."
        elif r_now > r_1m:
            p += "Im letzten Monat ist Silber hinter Gold zurückgefallen."
        else:
            p += "Im letzten Monat hat Silber gegenüber Gold aufgeholt."
        P.append(p)

    # 8) Platin und Palladium
    pl, pa = S.get("platinum", []), S.get("palladium", [])
    if len(pl) > 1:
        p = f"Platin steht bei {usd(pl[-1][1])} ({spct(pl[-1][1] / pl[-2][1] - 1)})"
        if len(pa) > 1:
            p += f", Palladium bei {usd(pa[-1][1])} ({spct(pa[-1][1] / pa[-2][1] - 1)})"
        gp_ = ratio_series(g, pl)
        if len(gp_) > 250:
            ya = value_on(gp_, (dt.date.fromisoformat(gp_[-1][0]) - dt.timedelta(days=365)).isoformat())
            p += f". Eine Unze Gold entspricht {num(gp_[-1][1], 2)} Unzen Platin, vor einem Jahr waren es {num(ya, 2)}"
        P.append(p + ".")

    # 9) Kupfer
    if cl:
        p = f"Kupfer {verb(cchg)}{' um ' + pct(cchg) if abs(cchg) > 0.001 else ''} auf {usd(cl)} pro Pfund. "
        p += "Kupfer hängt an Fabriken, Bau und Stromnetzen. Es reagiert schnell auf Signale, wie es der Wirtschaft geht."
        P.append(p)

    # 10) Die Woche
    ld = dt.date.fromisoformat(gd)
    wk_start = ld - dt.timedelta(days=ld.weekday())
    base_day = (wk_start - dt.timedelta(days=1)).isoformat()
    gw = value_on(g, base_day)
    if gw and ld.weekday() >= 1:
        p = f"Auf Wochensicht: Gold kommt von {usd(gw)} zum Wochenstart und steht jetzt bei {usd(gl)} ({spct(gl / gw - 1)})."
        sw_ = value_on(s, base_day) if s else None
        cw_ = value_on(c, base_day) if c else None
        bits = []
        if sw_:
            bits.append(f"Silber {spct(sl / sw_ - 1)}")
        if cw_:
            bits.append(f"Kupfer {spct(cl / cw_ - 1)}")
        if bits:
            p += " In derselben Zeit: " + ", ".join(bits) + "."
        P.append(p)

    # 11) Franken und Minen
    chf = S.get("gold_chf", [])
    p = ""
    if len(chf) > 1:
        cc = chf[-1][1] / chf[-2][1] - 1
        p = f"In Franken kostet eine Unze Gold CHF {num(chf[-1][1], 0)} ({spct(cc)})."
        if abs(cc - gchg) >= 0.003:
            p += f" Der Unterschied zum Dollarpreis kommt vom Wechselkurs: {'Der Franken hat gegenüber dem Dollar zugelegt.' if cc < gchg else 'Der Dollar hat gegenüber dem Franken zugelegt.'}"
    gdx = S.get("gdx", [])
    if len(gdx) > 1:
        mc = gdx[-1][1] / gdx[-2][1] - 1
        p += f" Die Goldminen (GDX) machen {spct(mc)}"
        if abs(gchg) > 0.002 and (mc > 0) == (gchg > 0):
            lev = abs(mc) / abs(gchg)
            p += f" – {'stärker' if lev > 1.2 else 'ähnlich' if lev > 0.8 else 'schwächer'} als das Metall selbst"
        p += "."
    if p:
        P.append(p.strip())

    words = sum(len(x.split()) for x in P) + len(dek.split())
    return {"date": gd, "kicker": "Kolumne von heute · Gold, Silber, Kupfer", "headline": headline, "dek": dek,
            "paragraphs": P, "minutes": max(1, round(words / 200))}


def cot_index(series, weeks: int = 156):
    vals = [x["mm_net"] for x in series[-weeks:]]
    if len(vals) < 10:
        return None
    lo, hi = min(vals), max(vals)
    return (vals[-1] - lo) / (hi - lo) if hi > lo else 0.5


# ----------------------------------------------------------------------------
# Archiv früherer Kolumnen
# ----------------------------------------------------------------------------
def update_archive(data_dir: str, column: dict, keep: int = 60) -> list[dict]:
    path = os.path.join(data_dir, "metals_columns.json")
    try:
        with open(path, encoding="utf-8") as f:
            arch = json.load(f)
    except (OSError, ValueError):
        arch = []
    if column:
        arch = [a for a in arch if a.get("date") != column["date"]]
        arch.append(column)
        arch.sort(key=lambda a: a["date"])
        arch = arch[-keep:]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(arch, f, ensure_ascii=False, indent=0)
    return arch


# ----------------------------------------------------------------------------
# Alles zusammen
# ----------------------------------------------------------------------------
def build(data_dir: str, now: dt.datetime, news: list[dict] | None = None) -> dict:
    log("Metals: Kurse …")
    S = get_series()
    if "gold" in S and "usdchf" in S:
        S["gold_chf"] = multiply_fx(S["gold"], S["usdchf"])
    log("Metals: CFTC …")
    cot = get_cot()
    log("Metals: COMEX-Lager …")
    vnow = get_vault()
    vault = update_vault_history(data_dir, now.date().isoformat(), vnow)

    column = write_column(S, cot, vault, news or [])
    archive = update_archive(data_dir, column)

    names = {k: n for k, n, _, _ in METALS} | {k: n for k, n, _ in EXTRA} | {"gold_chf": "Gold in Franken"}
    units = {k: u for k, _, _, u in METALS}
    table = []
    for key in ("gold", "gold_chf", "silver", "platinum", "palladium", "copper", "gdx", "sil"):
        if len(S.get(key, [])) > 1:
            table.append({"key": key, "name": names[key], "unit": units.get(key, "Unze" if key == "gold_chf" else "Anteil"),
                          "cur": "CHF" if key == "gold_chf" else "USD", "last": round(S[key][-1][1], 4),
                          "date": S[key][-1][0], "perf": perf(S[key])})
    spot = [{"name": t["name"], "last": t["last"], "chg": t["perf"].get("1T", 0), "unit": t["unit"]}
            for t in table if t["key"] in ("gold", "silver", "copper", "platinum", "palladium")]

    charts = {}
    for key in ("gold", "gold_chf", "silver", "platinum", "palladium", "copper", "gdx", "sil"):
        if S.get(key):
            charts[key] = compact(tail(S[key], 365 * 5 + 10), 2)
    if S.get("gold") and S.get("silver"):
        charts["gold_silver"] = compact(tail(ratio_series(S["gold"], S["silver"]), 365 * 5 + 10), 2)
    if S.get("gold") and S.get("platinum"):
        charts["gold_platinum"] = compact(tail(ratio_series(S["gold"], S["platinum"]), 365 * 5 + 10), 3)

    cot_out = {}
    for metal, ser in cot.items():
        cot_out[metal] = {"latest": ser[-1], "prev": ser[-2] if len(ser) > 1 else None,
                          "index": cot_index(ser),
                          "weekly": [[x["date"], x["mm_net"], x["swap_net"]] for x in ser[-60:]]}

    metal_news = [n for n in (news or []) if NEWS_RE.search(n.get("title", "") + " " + n.get("summary", ""))][:6]

    return {"generated": now.isoformat(timespec="minutes"), "column": column,
            "archive": [{"date": a["date"], "headline": a["headline"]} for a in reversed(archive)],
            "archive_full": {a["date"]: a for a in archive[-30:]},
            "table": table, "spot": spot, "charts": charts, "cot": cot_out,
            "vault": {m: v[-400:] for m, v in vault.items()}, "news": metal_news}
