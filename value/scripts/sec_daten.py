"""
Holt die Jahreszahlen einer US-Firma direkt von der SEC (XBRL "companyfacts") und schreibt sie
im Format des bericht-extraktor nach daten/<TICKER>.csv – ganz ohne PDFs.

Aufruf (in VS Code, im Ordner value/):
    python scripts/sec_daten.py AAPL                 # schreibt daten/AAPL.csv und daten/AAPL_schulden.csv
    python scripts/sec_daten.py AAPL --ueberschreiben  # vorhandene Dateien ersetzen

Gibt es daten/<TICKER>.csv schon (z. B. von den Agenten aus PDFs), wird NICHT ueberschrieben,
sondern daten/<TICKER>_sec.csv zum Vergleich geschrieben.

Die SEC verlangt Name + E-Mail: Umgebungsvariable SEC_USER_AGENT oder Datei value/sec_user_agent.txt
(eine Zeile, z. B. "Claudia Muster claudia@mail.ch"). Diese Datei wird nicht auf GitHub hochgeladen.

Regeln wie beim bericht-extraktor: nichts schaetzen. Was die SEC-Daten nicht eindeutig liefern
(Hybridkapital, Anlagenspiegel bei vielen Firmen), bleibt leer. Je Jahr gilt der zuletzt
eingereichte Wert (Restatements beruecksichtigt). Jahr = Kalenderjahr, in dem das Geschaeftsjahr endet.
Betraege in Mio., Aktien in Mio., EPS und Dividende je Aktie unveraendert.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATEN = ROOT / "daten"
TICKER_URL = "https://www.sec.gov/files/company_tickers_exchange.json"
FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"

ANNUAL_FORMS = {"10-K", "10-K/A", "10-KT", "10-KT/A", "20-F", "20-F/A", "40-F", "40-F/A"}

G, I = "us-gaap", "ifrs-full"
# Spalte -> Liste von Konzepten in Prioritaet (erstes mit Wert fuer das Jahr gewinnt)
FLOW = {
    "umsatz": [(G, "Revenues"), (G, "RevenueFromContractWithCustomerExcludingAssessedTax"),
               (G, "RevenueFromContractWithCustomerIncludingAssessedTax"), (G, "SalesRevenueNet"),
               (G, "SalesRevenueGoodsNet"), (G, "RevenuesNetOfInterestExpense"), (I, "Revenue"),
               (I, "RevenueFromContractsWithCustomers")],
    "bruttogewinn": [(G, "GrossProfit"), (I, "GrossProfit")],
    "operatives_ergebnis": [(G, "OperatingIncomeLoss"), (I, "ProfitLossFromOperatingActivities")],
    "nettogewinn": [(G, "NetIncomeLoss"), (G, "NetIncomeLossAvailableToCommonStockholdersBasic"),
                    (I, "ProfitLossAttributableToOwnersOfParent"), (G, "ProfitLoss"), (I, "ProfitLoss")],
    "operativer_cashflow": [(G, "NetCashProvidedByUsedInOperatingActivities"),
                            (G, "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"),
                            (I, "CashFlowsFromUsedInOperatingActivities")],
    "capex_ppe": [(G, "PaymentsToAcquirePropertyPlantAndEquipment"), (G, "PaymentsToAcquireProductiveAssets"),
                  (I, "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"),
                  (I, "PurchaseOfPropertyPlantAndEquipment")],
    "capex_software": [(G, "PaymentsToDevelopSoftware"), (G, "PaymentsForSoftware")],
    "d_und_a": [(G, "DepreciationDepletionAndAmortization"), (G, "DepreciationAmortizationAndAccretionNet"),
                (G, "DepreciationAndAmortization"), (I, "DepreciationAndAmortisationExpense"),
                (I, "DepreciationAmortisationAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss")],
    "dividenden_gezahlt": [(G, "PaymentsOfDividendsCommonStock"), (G, "PaymentsOfDividends"),
                           (I, "DividendsPaidClassifiedAsFinancingActivities")],
    "aktienrueckkaeufe": [(G, "PaymentsForRepurchaseOfCommonStock"), (I, "PaymentsToAcquireOrRedeemEntitysShares")],
    "zinsaufwand": [(G, "InterestExpense"), (G, "InterestExpenseNonoperating"), (G, "InterestExpenseDebt"),
                    (I, "InterestExpense"), (I, "FinanceCosts")],
    "zinsertrag": [(G, "InvestmentIncomeInterest"), (I, "InterestRevenueCalculatedUsingEffectiveInterestMethod")],
    "gezahlte_zinsen": [(G, "InterestPaidNet"), (G, "InterestPaid"), (I, "InterestPaidClassifiedAsOperatingActivities"),
                        (I, "InterestPaidClassifiedAsFinancingActivities")],
    "aufnahme_finanzschulden": [(G, "ProceedsFromIssuanceOfLongTermDebt"), (G, "ProceedsFromIssuanceOfDebt"),
                                (I, "ProceedsFromNoncurrentBorrowings")],
    "rueckzahlung_finanzschulden": [(G, "RepaymentsOfLongTermDebt"), (G, "RepaymentsOfDebt"),
                                    (I, "RepaymentsOfNoncurrentBorrowings")],
    "ergebnis_vor_steuern": [(G, "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"),
                             (G, "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"),
                             (I, "ProfitLossBeforeTax")],
    "ertragsteuern": [(G, "IncomeTaxExpenseBenefit"), (I, "IncomeTaxExpenseContinuingOperations")],
}
PER_SHARE = {
    "eps_verwaessert": [(G, "EarningsPerShareDiluted"), (G, "EarningsPerShareBasicAndDiluted"),
                        (I, "DilutedEarningsLossPerShare")],
    "dividende_je_aktie": [(G, "CommonStockDividendsPerShareDeclared"), (G, "CommonStockDividendsPerShareCashPaid")],
}
SHARES_FLOW = {
    "aktien_verwaessert": [(G, "WeightedAverageNumberOfDilutedSharesOutstanding"),
                           (I, "WeightedAverageNumberOfSharesOutstandingBasicAndDiluted")],
}
INSTANT = {
    "eigenkapital": [(G, "StockholdersEquity"), (I, "EquityAttributableToOwnersOfParent")],
    "bilanzsumme": [(G, "Assets"), (I, "Assets")],
    "langfristige_schulden": [(G, "LongTermDebtNoncurrent"), (G, "LongTermDebtAndCapitalLeaseObligations"),
                              (G, "LongTermDebt"), (I, "NoncurrentPortionOfNoncurrentBorrowings"),
                              (I, "LongtermBorrowings")],
    "sachanlagen": [(G, "PropertyPlantAndEquipmentNet"), (I, "PropertyPlantAndEquipment")],
    "sachanlagen_brutto": [(G, "PropertyPlantAndEquipmentGross")],
    "kumulierte_abschreibungen": [(G, "AccumulatedDepreciationDepletionAndAmortizationPropertyPlantAndEquipment")],
    "fluessige_mittel": [(G, "CashAndCashEquivalentsAtCarryingValue"), (I, "CashAndCashEquivalents")],
    "kurzfristige_finanzanlagen": [(G, "ShortTermInvestments"), (G, "MarketableSecuritiesCurrent"),
                                   (G, "AvailableForSaleSecuritiesDebtSecuritiesCurrent"), (I, "CurrentInvestments")],
    "lt_debt_current": [(G, "LongTermDebtCurrent"), (G, "LongTermDebtAndCapitalLeaseObligationsCurrent"),
                        (I, "CurrentPortionOfNoncurrentBorrowings")],
    "st_borrowings": [(G, "ShortTermBorrowings"), (G, "CommercialPaper"), (I, "ShorttermBorrowings")],
    "lease_op": [(G, "OperatingLeaseLiability")],
    "lease_fin": [(G, "FinanceLeaseLiability")],
    "lease_ifrs": [(I, "LeaseLiabilities")],
    "umlaufvermoegen": [(G, "AssetsCurrent"), (I, "CurrentAssets")],
    "vorraete": [(G, "InventoryNet"), (I, "Inventories")],
    "kurzfristige_verbindlichkeiten": [(G, "LiabilitiesCurrent"), (I, "CurrentLiabilities")],
}
SHARES_INSTANT = {
    "aktien_jahresende": [(G, "CommonStockSharesOutstanding")],
}

HAUPT_SPALTEN = ["firma", "waehrung", "einheit", "jahr", "umsatz", "bruttogewinn", "operatives_ergebnis", "nettogewinn",
                 "operativer_cashflow", "capex", "free_cashflow", "eps_verwaessert", "aktien_verwaessert",
                 "aktien_jahresende", "eigenkapital", "hybridkapital_ek", "hybrid_kupons", "bilanzsumme",
                 "langfristige_schulden", "sachanlagen", "sachanlagen_brutto", "kumulierte_abschreibungen",
                 "dividende_je_aktie", "dividenden_gezahlt", "aktienrueckkaeufe", "d_und_a", "quelle"]
SCHULDEN_SPALTEN = ["zinsaufwand", "aktivierte_zinsen", "zinsertrag", "gezahlte_zinsen", "finanzschulden_kurz",
                    "finanzschulden_lang", "leasingverbindlichkeiten", "fluessige_mittel", "kurzfristige_finanzanlagen",
                    "leasing_abschreibungen", "umlaufvermoegen", "vorraete", "kurzfristige_verbindlichkeiten",
                    "aufnahme_finanzschulden", "rueckzahlung_finanzschulden"]


def _days(a: str, b: str) -> int:
    return (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days


def _units(cf, tax, name):
    return cf.get("facts", {}).get(tax, {}).get(name, {}).get("units", {})


def _unit_ok(u: str, kind: str, cur: str | None) -> bool:
    if kind == "money":
        return len(u) == 3 and u.isupper() and (cur is None or u == cur)
    if kind == "per_share":
        return "/shares" in u and (cur is None or u.startswith(cur))
    return u == "shares"


def _collect(cf, cands, kind, cur, instant: bool):
    """{end_date: (val, filed, form)} je Konzept, in Prioritaetsreihenfolge zusammengefuehrt."""
    merged: dict[str, tuple] = {}
    for tax, name in cands:
        best: dict[str, tuple] = {}
        for u, arr in _units(cf, tax, name).items():
            if not _unit_ok(u, kind, cur):
                continue
            for f in arr:
                if f.get("form") not in ANNUAL_FORMS or f.get("val") is None:
                    continue
                if instant:
                    if "start" in f:
                        continue
                else:
                    if "start" not in f or not 330 <= _days(f["start"], f["end"]) <= 400:
                        continue
                e = f["end"]
                if e not in best or f.get("filed", "") > best[e][1]:
                    best[e] = (float(f["val"]), f.get("filed", ""), f.get("form", ""))
        for e, v in best.items():
            merged.setdefault(e, v)
    return merged


def _currency(cf) -> str:
    counts: dict[str, int] = {}
    for tax, name in FLOW["umsatz"] + FLOW["nettogewinn"]:
        for u, arr in _units(cf, tax, name).items():
            if len(u) == 3 and u.isupper():
                counts[u] = counts.get(u, 0) + len(arr)
    return max(counts, key=counts.get) if counts else "USD"


def _fy_ends(cf, cur) -> list[str]:
    ends = set()
    for col in ("nettogewinn", "umsatz", "operativer_cashflow"):
        ends |= set(_collect(cf, FLOW[col], "money", cur, False))
    out = []
    for e in sorted(ends, reverse=True):         # 52/53-Wochen-Jahre: nahe beieinander liegende Enden zusammenfassen
        if all(abs(_days(e, x)) > 20 for x in out):
            out.append(e)
    by_year: dict[int, str] = {}
    for e in out:
        by_year.setdefault(int(e[:4]), e)          # pro Kalenderjahr das spaeteste Ende
    return [by_year[y] for y in sorted(by_year)]


def _match(series: dict, end: str, tol: int = 10):
    if end in series:
        return series[end]
    for e, v in series.items():
        if abs(_days(e, end)) <= tol:
            return v
    return None


def branche(cf) -> str | None:
    g = cf.get("facts", {}).get(G, {})
    if "Deposits" in g or "InterestAndDividendIncomeOperating" in g or "LoansAndLeasesReceivableNetReportedAmount" in g:
        return "bank"
    if "PremiumsEarnedNet" in g or "LiabilityForFuturePolicyBenefits" in g:
        return "versicherung"
    return None


def aktuelle_aktien(cf) -> float | None:
    """Neueste Aktienzahl laut Deckblatt (dei), alle Aktienklassen zusammengezaehlt, in Mio."""
    arr = cf.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}).get("shares", [])
    if not arr:
        return None
    last = max(f["end"] for f in arr)
    by_filing: dict[str, float] = {}
    for f in arr:
        if f["end"] == last:
            by_filing[f.get("accn", "")] = by_filing.get(f.get("accn", ""), 0) + float(f["val"])
    return max(by_filing.values()) / 1e6 if by_filing else None


def extract(cf: dict, years: int = 11) -> dict | None:
    """Wandelt companyfacts in Jahreszeilen um. None, wenn keine Jahreszahlen vorhanden sind."""
    cur = _currency(cf)
    ends = _fy_ends(cf, cur)[-years:]
    if not ends:
        return None
    S = {}
    for col, c in FLOW.items():
        S[col] = _collect(cf, c, "money", cur, False)
    for col, c in PER_SHARE.items():
        S[col] = _collect(cf, c, "per_share", cur, False)
    for col, c in SHARES_FLOW.items():
        S[col] = _collect(cf, c, "shares", cur, False)
    for col, c in INSTANT.items():
        S[col] = _collect(cf, c, "money", cur, True)
    for col, c in SHARES_INSTANT.items():
        S[col] = _collect(cf, c, "shares", cur, True)

    def v(col, e, scale=1e6):
        x = _match(S[col], e)
        return None if x is None else x[0] / scale

    rows, schulden, steuern = [], [], []
    firma = cf.get("entityName", "")
    for e in ends:
        y = int(e[:4])
        r = {"firma": firma, "waehrung": cur, "einheit": "Mio.", "jahr": y}
        for col in ("umsatz", "bruttogewinn", "operatives_ergebnis", "nettogewinn", "operativer_cashflow",
                    "dividenden_gezahlt", "aktienrueckkaeufe"):
            r[col] = v(col, e)
        cx, sw = v("capex_ppe", e), v("capex_software", e)
        r["capex"] = None if cx is None else abs(cx) + abs(sw or 0)
        r["free_cashflow"] = (r["operativer_cashflow"] - r["capex"]
                              if r["operativer_cashflow"] is not None and r["capex"] is not None else None)
        r["eps_verwaessert"] = v("eps_verwaessert", e, 1)
        r["dividende_je_aktie"] = v("dividende_je_aktie", e, 1)
        r["aktien_verwaessert"] = v("aktien_verwaessert", e)
        r["aktien_jahresende"] = v("aktien_jahresende", e)
        for col in ("eigenkapital", "bilanzsumme", "langfristige_schulden", "sachanlagen", "sachanlagen_brutto",
                    "kumulierte_abschreibungen"):
            r[col] = v(col, e)
        if r["dividenden_gezahlt"] is not None:
            r["dividenden_gezahlt"] = abs(r["dividenden_gezahlt"])
        if r["aktienrueckkaeufe"] is not None:
            r["aktienrueckkaeufe"] = abs(r["aktienrueckkaeufe"])
        r["hybridkapital_ek"] = None
        r["hybrid_kupons"] = None
        r["d_und_a"] = v("d_und_a", e)
        src = _match(S["nettogewinn"], e) or _match(S["umsatz"], e)
        r["quelle"] = f"SEC {src[2]} eingereicht {src[1]} (XBRL)" if src else "SEC XBRL"
        if r["umsatz"] is None and r["nettogewinn"] is None:
            continue
        rows.append(r)

        s = {"jahr": y}
        for col in ("zinsaufwand", "zinsertrag", "gezahlte_zinsen", "aufnahme_finanzschulden",
                    "rueckzahlung_finanzschulden"):
            s[col] = None if v(col, e) is None else abs(v(col, e))
        for col in ("fluessige_mittel", "kurzfristige_finanzanlagen", "umlaufvermoegen", "vorraete",
                    "kurzfristige_verbindlichkeiten"):
            s[col] = v(col, e)
        ltc, stb = v("lt_debt_current", e), v("st_borrowings", e)
        s["finanzschulden_kurz"] = None if ltc is None and stb is None else (ltc or 0) + (stb or 0)
        s["finanzschulden_lang"] = r["langfristige_schulden"]
        lo, lf, li = v("lease_op", e), v("lease_fin", e), v("lease_ifrs", e)
        s["leasingverbindlichkeiten"] = li if li is not None else (None if lo is None and lf is None else (lo or 0) + (lf or 0))
        s["aktivierte_zinsen"] = None
        s["leasing_abschreibungen"] = None
        s["quelle"] = r["quelle"]
        schulden.append(s)
        steuern.append({"jahr": y, "ergebnis_vor_steuern": v("ergebnis_vor_steuern", e),
                        "ertragsteuern": v("ertragsteuern", e)})
    if not rows:
        return None
    return {"firma": firma, "waehrung": cur, "rows": rows, "schulden": schulden, "steuern": steuern,
            "branche": branche(cf), "aktien_aktuell": aktuelle_aktien(cf)}


# ----------------------------------------------------------------------------
# Kommandozeile (VS Code)
# ----------------------------------------------------------------------------
def _user_agent() -> str:
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    f = ROOT / "sec_user_agent.txt"
    if not ua and f.exists():
        ua = f.read_text(encoding="utf-8").strip()
    if "@" not in ua:
        sys.exit("Bitte Name und E-Mail fuer die SEC hinterlegen: Datei value/sec_user_agent.txt mit einer Zeile wie\n"
                 "  Claudia Muster claudia@mail.ch")
    return ua


def _get_json(url: str, ua: str):
    import requests
    r = requests.get(url, headers={"User-Agent": ua, "Accept-Encoding": "gzip, deflate"}, timeout=60)
    if r.status_code != 200:
        sys.exit(f"SEC antwortet mit {r.status_code} fuer {url}")
    return r.json()


def cik_fuer(ticker: str, ua: str) -> int | None:
    j = _get_json(TICKER_URL, ua)
    idx = {f: i for i, f in enumerate(j["fields"])}
    t = ticker.upper().replace(".", "-")
    for row in j["data"]:
        if str(row[idx["ticker"]]).upper() == t:
            return int(row[idx["cik"]])
    return None


def _write_csv(path: Path, rows: list[dict], cols: list[str]):
    import csv
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            out = []
            for c in cols:
                x = r.get(c)
                if x is None:
                    out.append("")
                elif isinstance(x, float):
                    out.append(f"{x:.4f}".rstrip("0").rstrip("."))
                else:
                    out.append(x)
            w.writerow(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return
    ueber = "--ueberschreiben" in sys.argv
    ua = _user_agent()
    DATEN.mkdir(exist_ok=True)
    for t in (a.upper() for a in args):
        cik = cik_fuer(t, ua)
        if cik is None:
            print(f"{t}: nicht bei der SEC gefunden (keine US-Meldepflicht?). Dann bitte PDFs verwenden.")
            continue
        res = extract(_get_json(FACTS_URL.format(cik=cik), ua))
        if res is None:
            print(f"{t}: keine Jahreszahlen in den SEC-Daten.")
            continue
        haupt = DATEN / f"{t}.csv"
        ziel = haupt if ueber or not haupt.exists() else DATEN / f"{t}_sec.csv"
        _write_csv(ziel, res["rows"], HAUPT_SPALTEN)
        sch = DATEN / f"{t}_schulden.csv"
        if ueber or not sch.exists():
            _write_csv(sch, res["schulden"], ["jahr"] + SCHULDEN_SPALTEN + ["quelle"])
        jahre = [r["jahr"] for r in res["rows"]]
        leer = [c for c in HAUPT_SPALTEN[4:-1] if all(r.get(c) is None for r in res["rows"])]
        print(f"{t}: {res['firma']} – {len(jahre)} Jahre ({jahre[0]}–{jahre[-1]}), Waehrung {res['waehrung']} -> {ziel.relative_to(ROOT)}")
        if leer:
            print(f"   ohne Werte (bitte bei Bedarf aus den Berichten ergaenzen): {', '.join(leer)}")
        if res["branche"]:
            print(f"   Hinweis: sieht nach {res['branche']} aus – das Dashboard ist dafuer nur bedingt geeignet.")


if __name__ == "__main__":
    main()
