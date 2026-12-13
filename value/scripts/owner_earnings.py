"""
Berechnet die Owner Earnings aus den Dateien des Agenten owner-earnings-analyst.

    Owner Earnings = Nettogewinn - Sondereinfluesse (nach Steuern)
                   + D&A
                   + Non-cash Charges (Testfrage: wird der Aufwand je zu einem echten
                     Cash-Abfluss oder echten wirtschaftlichen Verlust fuer die Eigentuemer?
                     Nur bei NEIN wird er hinzuaddiert)
                   - Maintenance Capex
                   - Veraenderung Net Working Capital zum Vorjahr

    Maintenance Capex (Erhaltungs-Capex) je Jahr, Methode nach Bruce Greenwald mit Untergrenze:
                       Wachstums-Capex = (Sachanlagen / Umsatz, Durchschnitt aller Jahre) x Umsatzzuwachs
                       Erhaltung       = Capex - Wachstums-Capex, mindestens D&A, hoechstens Capex
                                         (investiert die Firma weniger als sie abschreibt, zaehlt trotzdem D&A:
                                          Buffett - der Erhalt kostet wegen der Inflation eher MEHR als D&A).
                       Ohne Sachanlagen oder Umsatz: Erhaltung = D&A.
                       Davon der Durchschnitt aller Jahre; dieser gilt fuer jedes Jahr.
    Net Working Capital: Bilanzwerte der Positionen, die in der Cashflow-Rechnung unter
                       "Veraenderung der Vermoegenswerte und Schulden" stehen
                       (Aktiva - Passiva). Ohne Vorjahr: Wert aus der Cashflow-Rechnung.
    SBC (aktienbasierte Verguetung) wird NIE hinzuaddiert: Die Verwaesserung ist ein echter
                       wirtschaftlicher Verlust fuer die Eigentuemer. Das Skript sperrt das,
                       auch wenn SBC versehentlich als Non-cash Charge erfasst wurde.
    Leasing (IFRS 16): Abschreibungen auf Nutzungsrechte werden standardmaessig von D&A
                       abgezogen, weil die Leasingzahlungen nicht im Capex stecken.

Eingaben:  daten/<TICKER>.csv, daten/<TICKER>_owner_earnings.csv,
           daten/<TICKER>_sondereinfluesse.csv, daten/<TICKER>_working_capital.csv,
           daten/<TICKER>_non_cash.csv
Aufruf:    python scripts/owner_earnings.py BASF  [--leasing=behalten]
Ergebnis:  Tabelle im Terminal + charts/<TICKER>_owner_earnings.csv
"""
import re
import statistics
import sys
from pathlib import Path

import pandas as pd

try:
    from roic import lade_steuern, steuerquoten
except ImportError:          # roic.py nicht vorhanden
    lade_steuern = steuerquoten = None

ROOT = Path(__file__).resolve().parent.parent
DATEN = ROOT / "daten"
CHARTS = ROOT / "charts"
STANDARD_STEUER = 25.0       # falls keine Steuerdaten vorhanden
SBC_MUSTER = re.compile(r"aktienbasiert|anteilsbasiert|stock[- ]?based|share[- ]?based|\bsbc\b|"
                        r"aktienoption|mitarbeiteraktie|restricted stock|\brsu", re.I)


def ist_sbc(text: str) -> bool:
    return bool(SBC_MUSTER.search(text or ""))


def _z(x):
    try:
        return None if x is None or pd.isna(x) else float(x)
    except (TypeError, ValueError):
        return None


def _csv(name):
    p = DATEN / name
    return pd.read_csv(p, comment="#") if p.exists() else None


def normale_steuerquote(ticker: str):
    """Normalisierte Steuerquote in % (gleiche Regel wie beim ROIC) fuer geschaetzte Steuereffekte."""
    if lade_steuern is None:
        return STANDARD_STEUER, "Standardwert"
    st = lade_steuern(ticker)
    if not st:
        return STANDARD_STEUER, "Standardwert"
    _, info = steuerquoten(st, sorted(st))
    return info["normal"], info["normal_art"]


PPE_MUSTER = r"sachanlag|property, plant|property plant|\bppe\b"
OHNE_PPE = r"nutzungsrecht|right-of-use|leasing|als finanzinvestition"


def sachanlagen_umsatz(ticker: str, jahre: list):
    """Sachanlagen (netto) und Umsatz je Jahr: Hauptdaten, sonst Bilanz des roic-analyst."""
    haupt = pd.read_csv(DATEN / f"{ticker}.csv", comment="#").drop_duplicates("jahr", keep="last").set_index("jahr")
    def spalte(sp):
        if sp in haupt and haupt[sp].notna().any():
            return {j: _z(haupt.at[j, sp]) if j in haupt.index else None for j in jahre}
        return None
    ppe, umsatz = spalte("sachanlagen"), spalte("umsatz") or {}
    if ppe is None:
        b = _csv(f"{ticker}_bilanz.csv")
        if b is not None:
            pos = b["position"].astype(str)
            m = (b["seite"].astype(str).str.lower() == "aktiv") & pos.str.contains(PPE_MUSTER, case=False, regex=True) \
                & ~pos.str.contains(OHNE_PPE, case=False, regex=True)
            g = b[m].groupby("jahr")["betrag"].sum()
            if len(g):
                ppe = {j: float(g[j]) if j in g.index else None for j in jahre}
    return ppe or {}, umsatz


def erhaltungs_capex(jahre, capex, da, ppe, umsatz):
    """Erhaltungs-Capex je Jahr (siehe Kopf der Datei). Gibt (dict je Jahr, Kapitalbindung, Methode) zurueck."""
    q = [ppe[j] / umsatz[j] for j in jahre if ppe.get(j) and umsatz.get(j)]
    k = statistics.mean(q) if q else None
    erg = {}
    for j in jahre:
        c, d = capex.get(j), da.get(j)
        if c is None or d is None:
            continue
        if k is not None and umsatz.get(j) is not None and umsatz.get(j - 1) is not None:
            wachstum = k * max(umsatz[j] - umsatz[j - 1], 0)
            erg[j] = max(d, min(c, c - wachstum))
        else:
            erg[j] = d
    return erg, k, "Greenwald (Sachanlagen/Umsatz x Umsatzzuwachs), mindestens D&A" if k is not None else "D&A (Sachanlagen fehlen)"


def lade_rohdaten(ticker: str):
    """Liest alle Eingaben; None, wenn die Grunddatei fehlt."""
    oe = _csv(f"{ticker}_owner_earnings.csv")
    if oe is None:
        return None
    haupt = pd.read_csv(DATEN / f"{ticker}.csv", comment="#").set_index("jahr")
    oe = oe.set_index("jahr")
    jahre = sorted(int(j) for j in oe.index)

    def wert(sp, j, fallback=None):
        v = _z(oe.at[j, sp]) if sp in oe and j in oe.index else None
        if v is None and fallback and fallback in haupt and j in haupt.index:
            v = _z(haupt.at[j, fallback])
        return v

    grund = {j: {"ni": wert("nettogewinn", j, "nettogewinn"), "da": wert("d_und_a", j),
                 "rou": wert("davon_nutzungsrechte", j), "impair": wert("wertminderungen", j),
                 "capex": wert("capex", j, "capex"), "dnwc_cf": wert("veraenderung_nwc_cashflow", j),
                 "sbc": wert("sbc", j),
                 "aktien": _z(haupt.at[j, "aktien_verwaessert"]) if "aktien_verwaessert" in haupt and j in haupt.index else None,
                 "quelle": str(oe.at[j, "quelle"]) if "quelle" in oe and pd.notna(oe.at[j, "quelle"]) else ""}
             for j in jahre}

    sonder = []
    s = _csv(f"{ticker}_sondereinfluesse.csv")
    if s is not None:
        for r in s.itertuples():
            sonder.append({"jahr": int(r.jahr), "beschreibung": str(r.beschreibung),
                           "kategorie": str(getattr(r, "kategorie", "") or ""),
                           "vor": _z(getattr(r, "wirkung_vor_steuern", None)),
                           "nach": _z(getattr(r, "wirkung_nach_steuern", None)),
                           "bereinigen": str(getattr(r, "bereinigen", "ja")).strip().lower() in ("ja", "yes", "true", "1"),
                           "sicherheit": str(getattr(r, "sicherheit", "mittel") or "mittel").strip().lower(),
                           "begruendung": str(getattr(r, "begruendung", "") or ""),
                           "quelle": str(getattr(r, "quelle", "") or "")})
    nwc = []
    w = _csv(f"{ticker}_working_capital.csv")
    if w is not None:
        for r in w.itertuples():
            nwc.append({"jahr": int(r.jahr), "position": str(r.position),
                        "seite": str(r.seite).strip().lower(), "betrag": _z(r.betrag) or 0.0,
                        "cf": str(getattr(r, "cashflow_zeile", "") or ""),
                        "quelle": str(getattr(r, "quelle", "") or "")})
    nc = []
    n = _csv(f"{ticker}_non_cash.csv")
    if n is not None:
        for r in n.itertuples():
            text = str(r.beschreibung)
            sbc = ist_sbc(text) or str(getattr(r, "kategorie", "")).strip().lower() == "sbc"
            nc.append({"jahr": int(r.jahr), "beschreibung": text,
                       "betrag": _z(getattr(r, "betrag", None)) or 0.0,
                       "hinzurechnen": (not sbc) and str(getattr(r, "hinzurechnen", "ja")).strip().lower() in ("ja", "yes", "true", "1"),
                       "antwort": str(getattr(r, "testfrage_antwort", "") or ""),
                       "sicherheit": str(getattr(r, "sicherheit", "mittel") or "mittel").strip().lower(),
                       "quelle": str(getattr(r, "quelle", "") or ""), "sbc": sbc})
    notiz = DATEN / f"{ticker}_owner_earnings_notizen.md"
    steuer, steuer_art = normale_steuerquote(ticker)
    ppe, umsatz = sachanlagen_umsatz(ticker, sorted(set(jahre) | {min(jahre) - 1}))
    return {"jahre": jahre, "grund": grund, "sonder": sonder, "nwc": nwc, "nc": nc, "ppe": ppe, "umsatz": umsatz,
            "steuer": steuer, "steuer_art": steuer_art,
            "notizen": notiz.read_text(encoding="utf-8") if notiz.exists() else ""}


def berechne(roh: dict, leasing_abziehen=True):
    jahre, g = roh["jahre"], roh["grund"]
    q = roh["steuer"] / 100

    def da_verw(j):
        da = g[j]["da"]
        if da is None:
            return None
        return da - (g[j]["rou"] or 0) if leasing_abziehen else da

    mc_jahr, _, _ = erhaltungs_capex(jahre, {j: g[j]["capex"] for j in jahre}, {j: da_verw(j) for j in jahre},
                                     roh.get("ppe", {}), roh.get("umsatz", {}))
    mc_schnitt = statistics.mean(mc_jahr.values()) if mc_jahr else None

    # NWC je Stichtag (alle Jahre im Working-Capital-File, auch Vorjahre)
    nwc_jahr = {}
    for p in roh["nwc"]:
        nwc_jahr.setdefault(p["jahr"], 0.0)
        nwc_jahr[p["jahr"]] += p["betrag"] if p["seite"] == "aktiv" else -p["betrag"]

    zeilen = []
    for j in jahre:
        flags = []
        eff = [s for s in roh["sonder"] if s["jahr"] == j and s["bereinigen"]]
        sonder = 0.0
        for s in eff:
            if s["nach"] is not None:
                sonder += s["nach"]
            elif s["vor"] is not None:
                sonder += s["vor"] * (1 - q)
                flags.append(f"Steuereffekt geschaetzt ({roh['steuer']:.0f} %)")
        ni = g[j]["ni"]
        ni_ber = None if ni is None else ni - sonder
        if j in nwc_jahr and j - 1 in nwc_jahr:
            dnwc, quelle_nwc = nwc_jahr[j] - nwc_jahr[j - 1], "Bilanz"
        elif g[j]["dnwc_cf"] is not None:
            dnwc, quelle_nwc = -g[j]["dnwc_cf"], "Cashflow"
            flags.append("NWC-Veraenderung aus Cashflow-Rechnung (kein Vorjahr in der Bilanz)")
        else:
            dnwc, quelle_nwc = None, ""
            flags.append("NWC-Veraenderung fehlt")
        da = da_verw(j)
        nc = sum(x["betrag"] for x in roh["nc"] if x["jahr"] == j and x["hinzurechnen"] and not x["sbc"])
        if any(x["jahr"] == j and x["sbc"] for x in roh["nc"]):
            flags.append("SBC als Non-cash erfasst - gesperrt, wird nicht hinzuaddiert")
        teile = [ni_ber, da, mc_schnitt, dnwc]
        oe = None if any(t is None for t in teile) else ni_ber + da + nc - mc_schnitt - dnwc
        akt = g[j]["aktien"]
        zeilen.append({"jahr": j, "nettogewinn": ni, "sondereinfluesse": sonder, "nettogewinn_bereinigt": ni_ber,
                       "d_und_a": da, "non_cash": nc, "sbc_nicht_addiert": g[j]["sbc"], "capex": g[j]["capex"], "maintenance_capex_jahr": mc_jahr.get(j),
                       "maintenance_capex": mc_schnitt, "nwc": nwc_jahr.get(j), "delta_nwc": dnwc,
                       "delta_nwc_quelle": quelle_nwc,
                       "delta_nwc_cashflow": None if g[j]["dnwc_cf"] is None else -g[j]["dnwc_cf"],
                       "owner_earnings": oe, "oe_je_aktie": oe / akt if oe is not None and akt else None,
                       "hinweise": "; ".join(dict.fromkeys(flags))})
    return pd.DataFrame(zeilen), mc_schnitt


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print("Aufruf: python scripts/owner_earnings.py <TICKER> [--leasing=behalten]")
        return
    t = args[0].upper()
    roh = lade_rohdaten(t)
    if roh is None:
        print(f"Keine Datei daten/{t}_owner_earnings.csv - zuerst den Agenten owner-earnings-analyst laufen lassen.")
        return
    tab, mc = berechne(roh, "--leasing=behalten" not in sys.argv)
    CHARTS.mkdir(exist_ok=True)
    tab.to_csv(CHARTS / f"{t}_owner_earnings.csv", index=False)
    z = tab[["jahr", "nettogewinn", "sondereinfluesse", "nettogewinn_bereinigt", "d_und_a", "non_cash",
             "maintenance_capex", "delta_nwc", "owner_earnings", "oe_je_aktie", "sbc_nicht_addiert"]].copy()
    z.columns = ["Jahr", "Nettogewinn", "- Sonder", "= bereinigt", "+ D&A", "+ Non-cash", "- Maint.Capex",
                 "- dNWC", "Owner Earnings", "je Aktie", "SBC (nicht addiert)"]
    print(f"\n=== {t}: Owner Earnings ===")
    _, k, methode = erhaltungs_capex(roh["jahre"], {}, {}, roh.get("ppe", {}), roh.get("umsatz", {}))
    print(f"Maintenance Capex (Durchschnitt aller Jahre, Methode: {methode}"
          + (f", Sachanlagen/Umsatz {k:.2f}" if k is not None else "") + f"): {mc:,.0f}" if mc is not None
          else "Maintenance Capex: nicht berechenbar")
    print(f"Geschaetzte Steuereffekte mit {roh['steuer']:.1f} % ({roh['steuer_art']})")
    print(z.round(2).to_string(index=False))
    for _, r in tab.iterrows():
        if r["hinweise"]:
            print(f"  {int(r['jahr'])}: {r['hinweise']}")
        b, c = r["delta_nwc"], r["delta_nwc_cashflow"]
        if r["delta_nwc_quelle"] == "Bilanz" and c is not None and b is not None and abs(b - c) > max(abs(c) * 0.3, 1):
            print(f"  {int(r['jahr'])}: dNWC Bilanz {b:,.0f} vs. Cashflow {c:,.0f} - Abweichung pruefen")
    print(f"-> charts/{t}_owner_earnings.csv")


if __name__ == "__main__":
    main()
