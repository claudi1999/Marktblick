"""
Erstellt ein interaktives Dashboard (HTML-Seite) aus daten/<TICKER>.csv
und oeffnet es im Browser.

Aufruf:  python scripts/dashboard.py BEISPIEL
         python scripts/dashboard.py BEISPIEL --nicht-oeffnen

Optional:  daten/<TICKER>_markt.csv (datum,kurs,aktien,boersenwert,waehrung,quelle)
           -> Owner Earnings Yield; Kurs/Boersenwert auch direkt im Dashboard eingebbar.
           daten/<TICKER>_owner_earnings.csv (+ _sondereinfluesse.csv, _working_capital.csv)
           vom Agenten owner-earnings-analyst -> Bereich "Owner Earnings".
           daten/<TICKER>_bilanz.csv (+ _steuern.csv) vom Agenten roic-analyst
           -> zusaetzlicher Bereich "Kapitalrendite (ROIC)".
           daten/<TICKER>_segmente.csv (+ _segmente_notizen.md) vom Agenten
           segment-analyst -> zusaetzlicher Bereich "Segmente" im Dashboard.

Ergebnis: charts/<TICKER>_dashboard.html  (Doppelklick oeffnet sie jederzeit wieder)
Hinweis:  Die Seite laedt die Chart-Bibliothek aus dem Internet (Chart.js).
"""
import json
import sys
import webbrowser
from pathlib import Path

import pandas as pd

from owner_earnings import lade_rohdaten as lade_owner
from roic import (MAD_FAKTOR, PLAUSIBEL, SCHWELLE_PP, STANDARD_QUOTE,
                  TOLERANZ_BILANZ, berechne_roic)

ROIC_HUERDE = 10   # Orientierungslinie in % (Faustregel fuer Kapitalkosten)

ROOT = Path(__file__).resolve().parent.parent
DATEN = ROOT / "daten"
CHARTS = ROOT / "charts"

SPALTEN = {  # Spalte -> Anzeigename
    "umsatz": "Umsatz",
    "bruttogewinn": "Bruttogewinn",
    "operatives_ergebnis": "Operatives Ergebnis (EBIT)",
    "nettogewinn": "Nettogewinn",
    "operativer_cashflow": "Operativer Cashflow",
    "capex": "Investitionen (Capex)",
    "free_cashflow": "Free Cashflow",
    "eps_verwaessert": "Gewinn je Aktie (verwässert)",
    "aktien_verwaessert": "Aktien verwässert (Mio.)",
    "aktien_jahresende": "Aktien am Jahresende (Mio.)",
    "bilanzsumme": "Bilanzsumme",
    "hybridkapital_ek": "Hybridkapital (im Eigenkapital gebucht)",
    "hybrid_kupons": "Ergebnisanteil Hybridkapitalgeber",
    "eigenkapital": "Eigenkapital der Aktionäre",
    "langfristige_schulden": "Langfristige Schulden",
    "sachanlagen": "Sachanlagen (netto, ohne Leasing)",
    "sachanlagen_brutto": "Sachanlagen Anschaffungskosten",
    "kumulierte_abschreibungen": "Kumulierte Abschreibungen Sachanlagen",
    "d_und_a": "Abschreibungen (D&A, ohne Leasing)",
    "nettofinanzschulden": "Nettofinanzschulden",
    "dividende_je_aktie": "Dividende je Aktie",
    "dividenden_gezahlt": "Bezahlte Dividenden",
    "aktienrueckkaeufe": "Aktienrückkäufe",
}


def lade(ticker: str) -> pd.DataFrame:
    df = pd.read_csv(DATEN / f"{ticker}.csv", comment="#").sort_values("jahr")
    if ("free_cashflow" not in df or df["free_cashflow"].isna().all()) \
            and {"operativer_cashflow", "capex"} <= set(df.columns):
        df["free_cashflow"] = df["operativer_cashflow"] - df["capex"].abs()
    return df


def daten_json(ticker: str, df: pd.DataFrame) -> str:
    erst = df.iloc[0]
    reihen = {}
    for spalte, name in SPALTEN.items():
        if spalte in df and df[spalte].notna().any():
            reihen[spalte] = {
                "name": name,
                "werte": [None if pd.isna(v) else float(v) for v in df[spalte]],
            }
    return json.dumps({
        "ticker": ticker,
        "firma": str(erst.get("firma", ticker)),
        "waehrung": str(erst.get("waehrung", "")),
        "einheit": str(erst.get("einheit", "")),
        "jahre": [int(j) for j in df["jahr"]],
        "quellen": [str(q) for q in df["quelle"]] if "quelle" in df else [],
        "reihen": reihen,
        "segmente": segmente_json(ticker, [int(j) for j in df["jahr"]]),
        "roic": roic_json(ticker, [int(j) for j in df["jahr"]]),
        "owner": owner_json(ticker, [int(j) for j in df["jahr"]]),
        "markt": markt_json(ticker),
        "kapital": kapital_json(ticker, df),
        "konkurrenz": konkurrenz_json(ticker, df),
        "preis": preis_json(ticker),
        "management": management_json(ticker),
        "geschaeftsmodell": geschaeftsmodell_json(ticker),
        "bewertung": bewertung_json(ticker),
        "kompetenz": kompetenz_json(ticker),
        "verschuldung": verschuldung_json(ticker, [int(j) for j in df["jahr"]]),
        "quartale": quartale_json(ticker, df),
        "kurse": kurse_json(ticker, [int(j) for j in df["jahr"]], str(erst.get("waehrung", ""))),
    }, ensure_ascii=False)


def roic_json(ticker: str, jahre: list):
    """Rohdaten fuer die ROIC-Rechnung im Browser (dort interaktiv anpassbar)."""
    r = berechne_roic(ticker)
    if r is None:
        return None
    st = r["steuern"]
    return {
        "positionen": r["positionen"],
        "steuern": {k: [st.get(j, {}).get(k) for j in jahre] for k in ("ebt", "tax", "erwartet")},
        "notizen": r["notizen"],
        "hinweise": r["hinweise"],
        "huerde": ROIC_HUERDE,
        "steuer_standard": {"modus": "bereinigt", "schwelle": SCHWELLE_PP, "satz": 25,
                            "mad_faktor": MAD_FAKTOR, "plausibel": list(PLAUSIBEL),
                            "standard_quote": STANDARD_QUOTE},
        "toleranz": TOLERANZ_BILANZ * 100,
    }


PPE_MUSTER = r"sachanlag|property, plant|property plant|\bppe\b"
OHNE_PPE = r"nutzungsrecht|right-of-use|leasing|als finanzinvestition"


def kapital_json(ticker: str, df: pd.DataFrame):
    """Sachanlagen, D&A (ohne Leasing) und Anlagenspiegel fuer den Bereich Kapitalintensitaet."""
    jahre = [int(j) for j in df["jahr"]]
    hd = df.set_index("jahr")

    def spalte(sp):
        if sp in hd and hd[sp].notna().any():
            return [None if pd.isna(hd.at[j, sp]) else float(hd.at[j, sp]) for j in jahre]
        return None

    ppe, ppe_q = spalte("sachanlagen"), "Hauptdaten (bericht-extraktor)"
    if ppe is None:                                  # Rueckfall: Bilanz des roic-analyst
        pfad = DATEN / f"{ticker}_bilanz.csv"
        if pfad.exists():
            b = pd.read_csv(pfad, comment="#")
            pos = b["position"].astype(str)
            m = (b["seite"].astype(str).str.lower() == "aktiv") & pos.str.contains(PPE_MUSTER, case=False, regex=True) \
                & ~pos.str.contains(OHNE_PPE, case=False, regex=True)
            g = b[m].groupby("jahr")["betrag"].sum()
            if len(g):
                ppe = [float(g[j]) if j in g.index else None for j in jahre]
                ppe_q = "Bilanz (roic-analyst)"
    da, da_q = None, ""
    oe = lade_owner(ticker)
    if oe is not None:
        da = [None if oe["grund"].get(j, {}).get("da") is None
              else oe["grund"][j]["da"] - (oe["grund"][j].get("rou") or 0) for j in jahre]
        da_q = "owner-earnings-analyst, ohne Leasing-Abschreibungen"
    if (da is None or all(v is None for v in da)) and spalte("d_und_a"):
        da, da_q = spalte("d_und_a"), "Hauptdaten"
    notiz = DATEN / f"{ticker}_kapital_notizen.md"
    return {"ppe": ppe, "ppe_quelle": ppe_q if ppe else "", "da": da, "da_quelle": da_q if da else "",
            "brutto": spalte("sachanlagen_brutto"), "kum": spalte("kumulierte_abschreibungen"),
            "notizen": notiz.read_text(encoding="utf-8") if notiz.exists() else ""}


def _vergleichsreihen(df: pd.DataFrame, jahre: list, ppe=None, da=None):
    """Rohwerte fuer den Konkurrenzvergleich, nach Jahr ausgerichtet auf die Hauptfirma."""
    hd = df.set_index("jahr")

    def sp(name):
        if name not in hd:
            return None
        return [None if j not in hd.index or pd.isna(hd.at[j, name]) else float(hd.at[j, name]) for j in jahre]
    fcf = sp("free_cashflow")
    if fcf is None or all(v is None for v in fcf):
        ocf, cx = sp("operativer_cashflow"), sp("capex")
        if ocf and cx:
            fcf = [None if a is None or b is None else a - abs(b) for a, b in zip(ocf, cx)]
    return {"umsatz": sp("umsatz"), "ebit": sp("operatives_ergebnis"), "ni": sp("nettogewinn"), "fcf": fcf,
            "capex": sp("capex"), "da": sp("d_und_a") or da, "ppe": sp("sachanlagen") or ppe,
            "ek": sp("eigenkapital"), "nfs": sp("nettofinanzschulden")}


def konkurrenz_json(ticker: str, df: pd.DataFrame):
    """Konkurrenten aus daten/<TICKER>_konkurrenz.csv und deren Daten (daten/<KONKURRENT>.csv)."""
    pfad = DATEN / f"{ticker}_konkurrenz.csv"
    if not pfad.exists():
        return None
    k = pd.read_csv(pfad, comment="#").fillna("")
    jahre = [int(j) for j in df["jahr"]]
    kap = kapital_json(ticker, df)
    firmen, vorschlaege = [], []
    for r in k.itertuples():
        t = str(r.ticker).strip().upper()
        if not t or t == ticker:
            continue
        eintrag = {"ticker": t, "firma": str(r.firma) or t, "begruendung": str(getattr(r, "begruendung", "")),
                   "quelle": str(getattr(r, "quelle", ""))}
        vorschlaege.append(eintrag)
        dp = DATEN / f"{t}.csv"
        if dp.exists():
            pdf = pd.read_csv(dp, comment="#")
            if "jahr" in pdf and "umsatz" in pdf:
                firmen.append({**eintrag, "reihen": _vergleichsreihen(pdf, jahre)})
    notiz = DATEN / f"{ticker}_konkurrenz_notizen.md"
    return {"haupt": _vergleichsreihen(df, jahre, ppe=kap["ppe"], da=kap["da"]),
            "firmen": firmen, "vorschlaege": vorschlaege,
            "notizen": notiz.read_text(encoding="utf-8") if notiz.exists() else ""}


MANAGEMENT_DATEIEN = {  # Schluessel im Dashboard -> Dateiendung daten/<TICKER>_<...>.csv
    "prognosen": "prognosen", "ziele": "ziele", "kapitalallokation": "kapitalallokation",
    "akquisitionen": "akquisitionen", "verguetung": "verguetung", "verguetung_kennzahlen": "verguetung_kennzahlen",
    "personen": "management_personen", "aussagen": "management_aussagen", "governance": "governance",
    "directors_dealings": "directors_dealings",
}


def management_json(ticker: str):
    """Alle Dateien des management-analyst; None, wenn keine vorhanden ist."""
    out, gefunden = {}, False
    for schluessel, name in MANAGEMENT_DATEIEN.items():
        pfad = DATEN / f"{ticker}_{name}.csv"
        if pfad.exists():
            gefunden = True
            df = pd.read_csv(pfad, comment="#")
            out[schluessel] = json.loads(df.to_json(orient="records", force_ascii=False))
        else:
            out[schluessel] = []
    notiz = DATEN / f"{ticker}_management_notizen.md"
    if notiz.exists():
        gefunden = True
    out["notizen"] = notiz.read_text(encoding="utf-8") if notiz.exists() else ""
    return out if gefunden else None


SCHULDEN_SPALTEN = ["zinsaufwand", "aktivierte_zinsen", "zinsertrag", "gezahlte_zinsen", "finanzschulden_kurz",
                    "finanzschulden_lang", "leasingverbindlichkeiten", "fluessige_mittel", "kurzfristige_finanzanlagen",
                    "leasing_abschreibungen", "umlaufvermoegen", "vorraete", "kurzfristige_verbindlichkeiten",
                    "aufnahme_finanzschulden", "rueckzahlung_finanzschulden"]


def verschuldung_json(ticker: str, jahre: list):
    """Zinsen/Schulden je Jahr (_schulden.csv) und Faelligkeiten, Zinsstruktur, Covenants (_verschuldung.json)."""
    out, gefunden = {"reihen": None, "qualitativ": None}, False
    pfad = DATEN / f"{ticker}_schulden.csv"
    if pfad.exists():
        gefunden = True
        df = pd.read_csv(pfad, comment="#").drop_duplicates("jahr", keep="last").set_index("jahr")
        out["reihen"] = {sp: [None if j not in df.index or pd.isna(df.at[j, sp]) else float(df.at[j, sp]) for j in jahre]
                         for sp in SCHULDEN_SPALTEN if sp in df and df[sp].notna().any()}
    js = DATEN / f"{ticker}_verschuldung.json"
    if js.exists():
        gefunden = True
        try:
            out["qualitativ"] = json.loads(js.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as e:
            out["qualitativ"] = {"fehler": f"Zeile {e.lineno}, Spalte {e.colno}: {e.msg}"}
    return out if gefunden else None


def kompetenz_json(ticker: str):
    """Rueckmeldung des Agenten kompetenz-pruefer zu den Circle-of-Competence-Antworten; None, wenn nicht vorhanden."""
    pfad = DATEN / f"{ticker}_kompetenz.json"
    if not pfad.exists():
        return None
    try:
        return json.loads(pfad.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        return {"fehler": f"Zeile {e.lineno}, Spalte {e.colno}: {e.msg}"}


def bewertung_json(ticker: str):
    """Annahmen fuer den inneren Wert (Agent bewertungs-analyst); None, wenn nicht vorhanden."""
    pfad = DATEN / f"{ticker}_bewertung.json"
    if not pfad.exists():
        return None
    try:
        return json.loads(pfad.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        return {"fehler": f"Zeile {e.lineno}, Spalte {e.colno}: {e.msg}"}


Q_FLUSS = ["umsatz", "bruttogewinn", "operatives_ergebnis", "nettogewinn", "operativer_cashflow", "capex",
          "free_cashflow", "d_und_a", "zinsaufwand", "gezahlte_zinsen", "eps_verwaessert"]
Q_BESTAND = ["fluessige_mittel", "kurzfristige_finanzanlagen", "finanzschulden_kurz", "finanzschulden_lang",
             "leasingverbindlichkeiten", "eigenkapital", "umlaufvermoegen", "vorraete", "kurzfristige_verbindlichkeiten"]


def quartale_json(ticker: str, df: pd.DataFrame):
    """Quartals- oder Halbjahreszahlen (Agent quartals-extraktor). Fehlt das letzte Quartal eines Jahres,
    wird es aus Jahreszahl minus Summe der uebrigen Quartale abgeleitet (Bestaende = Jahresende)."""
    pfad = DATEN / f"{ticker}_quartale.csv"
    if not pfad.exists():
        return None
    q = pd.read_csv(pfad, comment="#")
    q["periode"] = q["periode"].astype(str).str.upper().str.strip()
    art = "H" if q["periode"].str.startswith("H").any() else "Q"
    L = 2 if art == "H" else 4
    q["teil"] = q["periode"].str[1:].astype(int)
    q = q.drop_duplicates(["jahr", "teil"], keep="last").set_index(["jahr", "teil"]).sort_index()
    spalten = [c for c in Q_FLUSS + Q_BESTAND if c in q]
    if "free_cashflow" not in spalten and {"operativer_cashflow", "capex"} <= set(spalten):
        q["free_cashflow"] = q["operativer_cashflow"] - q["capex"].abs()
        spalten.append("free_cashflow")
    # Jahreswerte fuer die Ableitung des letzten Quartals
    jahr_df = df.set_index("jahr")
    sch = DATEN / f"{ticker}_schulden.csv"
    sch_df = pd.read_csv(sch, comment="#").drop_duplicates("jahr", keep="last").set_index("jahr") if sch.exists() else pd.DataFrame()
    oe = DATEN / f"{ticker}_owner_earnings.csv"
    oe_df = pd.read_csv(oe, comment="#").drop_duplicates("jahr", keep="last").set_index("jahr") if oe.exists() else pd.DataFrame()
    if "d_und_a" in oe_df and "davon_nutzungsrechte" in oe_df:   # D&A ohne Leasing, wie im Rest des Dashboards
        oe_df = oe_df.assign(d_und_a=oe_df["d_und_a"] - oe_df["davon_nutzungsrechte"].fillna(0))
    def jahreswert(j, sp):
        for quelle in (jahr_df, sch_df, oe_df):
            if sp in quelle and j in quelle.index and pd.notna(quelle.at[j, sp]):
                return float(quelle.at[j, sp])
        return None
    j0, t0 = q.index[0]; j1, t1 = q.index[-1]
    # bis zum Ende des letzten Jahres mit Jahreszahlen auffuellen
    jmax_jahr = int(df["jahr"].max())
    if jmax_jahr > j1 or (jmax_jahr == j1 and t1 < L):
        j1, t1 = jmax_jahr, L
    labels, jahre, teile, abgel, quellen = [], [], [], [], []
    reihen = {sp: [] for sp in spalten}
    j, t = j0, t0
    while (j, t) <= (j1, t1):
        da = (j, t) in q.index
        info = ""
        werte = {sp: (None if not da or pd.isna(q.at[(j, t), sp]) else float(q.at[(j, t), sp])) for sp in spalten}
        if t == L and (not da or all(werte[sp] is None for sp in ("umsatz", "nettogewinn") if sp in werte)):
            andere = [(j, k) for k in range(1, L)]
            if all(x in q.index for x in andere):
                for sp in spalten:
                    jw = jahreswert(j, sp)
                    if jw is None:
                        continue
                    if sp in Q_BESTAND:
                        werte[sp] = jw
                    else:
                        teilw = [q.at[x, sp] for x in andere]
                        if all(pd.notna(v) for v in teilw):
                            werte[sp] = jw - float(sum(teilw))
                if any(v is not None for v in werte.values()):
                    info = f"abgeleitet: Jahr {j} minus {'H1' if L == 2 else 'Q1–Q3'}"
        labels.append(f"{'H' if L == 2 else 'Q'}{t} {str(j)[2:]}")
        jahre.append(int(j)); teile.append(int(t)); abgel.append(info)
        quellen.append(str(q.at[(j, t), "quelle"]) if da and "quelle" in q and pd.notna(q.at[(j, t), "quelle"]) else "")
        for sp in spalten:
            reihen[sp].append(werte[sp])
        t += 1
        if t > L:
            j, t = j + 1, 1
    return {"art": art, "L": L, "labels": labels, "jahre": jahre, "teile": teile, "abgeleitet": abgel,
            "quellen": quellen, "reihen": {k: v for k, v in reihen.items() if any(x is not None for x in v)}}


def geschaeftsmodell_json(ticker: str):
    """Beschreibung des Geschaeftsmodells (Agent geschaeftsmodell-analyst); None, wenn nicht vorhanden."""
    pfad = DATEN / f"{ticker}_geschaeftsmodell.json"
    if not pfad.exists():
        return None
    try:
        return json.loads(pfad.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        return {"fehler": f"Zeile {e.lineno}, Spalte {e.colno}: {e.msg}"}


def preis_json(ticker: str):
    """Menge/Preis-Zerlegung und Aussagen zur Preissetzungsmacht (Agent preis-analyst)."""
    def lies(name):
        pfad = DATEN / f"{ticker}_{name}.csv"
        return pd.read_csv(pfad, comment="#") if pfad.exists() else None

    def z(v):
        try:
            return None if v is None or pd.isna(v) or v == "" else float(v)
        except (TypeError, ValueError):
            return None
    pv, aus = [], []
    t = lies("preis_volumen")
    if t is not None:
        for r in t.to_dict("records"):
            pv.append({"jahr": int(r["jahr"]), "ebene": str(r.get("ebene") or "Konzern"),
                       **{k: z(r.get(k)) for k in ("umsatz_veraenderung", "volumen", "preis", "waehrung", "portfolio", "sonstiges")},
                       "preis_berechnet": str(r.get("preis_berechnet", "")).strip().lower() in ("ja", "yes", "true", "1"),
                       "quelle": "" if pd.isna(r.get("quelle")) else str(r.get("quelle"))})
    t = lies("preis_aussagen")
    if t is not None:
        for r in t.fillna("").to_dict("records"):
            aus.append({"jahr": int(r["jahr"]) if str(r["jahr"]).strip() else 0, "thema": str(r.get("thema", "")),
                        "richtung": str(r.get("richtung", "neutral")).strip().lower(),
                        "aussage": str(r.get("aussage", "")), "quelle": str(r.get("quelle", ""))})
    notiz = DATEN / f"{ticker}_preis_notizen.md"
    return {"pv": pv, "aussagen": aus, "notizen": notiz.read_text(encoding="utf-8") if notiz.exists() else ""}


def kurse_json(ticker: str, jahre: list, waehrung: str):
    """Historische Aktienkurse zum Geschaeftsjahresende (daten/<TICKER>_kurse.csv, Agent bewertungs-analyst),
    je Stammaktie in Berichtswaehrung. Ohne Wechselkurs bei abweichender Waehrung: None."""
    pfad = DATEN / f"{ticker}_kurse.csv"
    if not pfad.exists():
        return None
    k = pd.read_csv(pfad, comment="#").drop_duplicates("jahr", keep="last").set_index("jahr")
    werte, fehlt = [], []
    for j in jahre:
        if j not in k.index or pd.isna(k.at[j, "kurs"]):
            werte.append(None); continue
        kw = str(k.at[j, "waehrung"]).upper().strip() if "waehrung" in k and pd.notna(k.at[j, "waehrung"]) else waehrung.upper()
        fx = 1.0
        if waehrung and kw != waehrung.upper():
            if "wechselkurs" in k and pd.notna(k.at[j, "wechselkurs"]):
                fx = float(k.at[j, "wechselkurs"])
            else:
                werte.append(None); fehlt.append(int(j)); continue
        pro = float(k.at[j, "aktien_je_titel"]) if "aktien_je_titel" in k and pd.notna(k.at[j, "aktien_je_titel"]) else 1.0
        werte.append(float(k.at[j, "kurs"]) * fx / pro)
    return {"werte": werte, "ohne_wechselkurs": fehlt,
            "quelle": str(k["quelle"].dropna().iloc[-1]) if "quelle" in k and k["quelle"].notna().any() else ""}


def markt_json(ticker: str):
    """Aktueller Kurs / Boersenwert aus daten/<TICKER>_markt.csv (letzte Zeile), falls vorhanden."""
    pfad = DATEN / f"{ticker}_markt.csv"
    if not pfad.exists():
        return None
    m = pd.read_csv(pfad, comment="#")
    if m.empty:
        return None
    r = m.iloc[-1]
    def z(sp):
        return None if sp not in m or pd.isna(r[sp]) else float(r[sp])
    def t(sp):
        return "" if sp not in m or pd.isna(r[sp]) else str(r[sp])
    return {"datum": t("datum"), "kurs": z("kurs"), "aktien": z("aktien"),
            "boersenwert": z("boersenwert"), "waehrung": t("waehrung"), "quelle": t("quelle"),
            # 1 Einheit Kurswaehrung = wechselkurs Einheiten Berichtswaehrung (nur noetig, wenn die Waehrungen abweichen)
            "wechselkurs": z("wechselkurs"), "wk_datum": t("wk_datum"), "wk_quelle": t("wk_quelle"),
            # wie viele Aktien ein gehandelter Titel verkoerpert (ADR: z. B. 0.5); Vorgabe 1
            "aktien_je_titel": z("aktien_je_titel")}


def owner_json(ticker: str, jahre: list):
    """Rohdaten fuer die Owner Earnings (Rechnung im Browser, interaktiv anpassbar)."""
    r = lade_owner(ticker)
    if r is None:
        return None
    g = r["grund"]
    return {
        "grund": {k: [g.get(j, {}).get(k) for j in jahre] for k in ("ni", "da", "rou", "capex", "dnwc_cf", "aktien", "sbc")},
        "sonder": r["sonder"],
        "nc": r["nc"],
        "nwc": r["nwc"],
        "steuer": r["steuer"],
        "steuer_art": r["steuer_art"],
        "notizen": r["notizen"],
    }


MAX_SEGMENTE = 7   # mehr Segmente werden zu "Uebrige Segmente" zusammengefasst


def segmente_json(ticker: str, jahre: list):
    """Liest daten/<TICKER>_segmente.csv (vom Agenten segment-analyst) falls vorhanden."""
    pfad = DATEN / f"{ticker}_segmente.csv"
    if not pfad.exists():
        return None
    s = pd.read_csv(pfad, comment="#")
    if "art" not in s:
        s["art"] = "segment"
    s["art"] = s["art"].fillna("segment").str.lower().str.strip()
    # Ergebnisgroesse: bereinigtes EBIT bevorzugen, wenn durchgehend vorhanden
    nutze_ber = "ebit_bereinigt" in s and s["ebit_bereinigt"].notna().sum() >= s.get("ebit", pd.Series(dtype=float)).notna().sum()
    s["ergebnis"] = s["ebit_bereinigt"] if nutze_ber else s.get("ebit")
    # Zu viele Segmente -> kleinste (nach Umsatz im letzten Jahr) zusammenfassen
    echte = s[s["art"] == "segment"]
    if echte["segment"].nunique() > MAX_SEGMENTE:
        letzt = echte[echte["jahr"] == echte["jahr"].max()].groupby("segment")["umsatz"].sum()
        behalten = set(letzt.sort_values(ascending=False).index[:MAX_SEGMENTE - 1])
        maske = (s["art"] == "segment") & ~s["segment"].isin(behalten)
        s.loc[maske, "segment"] = "Übrige Segmente"
    s = s.groupby(["segment", "art", "jahr"], as_index=False)[["umsatz", "ergebnis"]].sum(min_count=1)
    reihenfolge = (s[s["jahr"] == s["jahr"].max()].sort_values(["art", "umsatz"], ascending=[True, False])
                   ["segment"].tolist())
    reihenfolge += [x for x in s["segment"].unique() if x not in reihenfolge]
    out = []
    for name in reihenfolge:
        teil = s[s["segment"] == name].set_index("jahr")
        def werte(sp):
            return [None if j not in teil.index or pd.isna(teil.at[j, sp]) else float(teil.at[j, sp])
                    for j in jahre]
        out.append({"name": name, "art": teil["art"].iloc[0],
                    "umsatz": werte("umsatz"), "ergebnis": werte("ergebnis")})
    notizen_pfad = DATEN / f"{ticker}_segmente_notizen.md"
    return {
        "liste": out,
        "ergebnis_name": "EBIT vor Sondereinflüssen" if nutze_ber else "EBIT",
        "notizen": notizen_pfad.read_text(encoding="utf-8") if notizen_pfad.exists() else "",
    }


VORLAGE = r"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITEL__</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
:root {
  color-scheme: light;
  --bg: #f4f3f0; --surface: #fcfcfb; --border: #e4e3df;
  --text-1: #0b0b0b; --text-2: #52514e; --text-3: #7a7974;
  --s1: #2a78d6; --s2: #eb6834; --s3: #1baf7a; --s4: #eda100;
  --s5: #e87ba4; --s6: #008300; --s7: #6250d6; --s8: #e34948; --s-grau: #a3a29b;
  --warn: #8a5a00; --warn-bg: #fdf3dc;
  --good: #0f7a3d; --good-bg: #e6f4ea; --bad: #b42318; --bad-bg: #fdecea;
  --neutral-bg: #efeee9;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --bg: #121211; --surface: #1a1a19; --border: #2e2d2b;
    --text-1: #f0efec; --text-2: #c3c2b7; --text-3: #94938b;
    --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500;
    --s5: #d55181; --s6: #008300; --s7: #9085e9; --s8: #e66767; --s-grau: #6f6e68;
    --warn: #f2c66d; --warn-bg: #3a2e12;
    --good: #6fcf97; --good-bg: #16301f; --bad: #f28b82; --bad-bg: #3a1a17;
    --neutral-bg: #262624;
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --bg: #121211; --surface: #1a1a19; --border: #2e2d2b;
  --text-1: #f0efec; --text-2: #c3c2b7; --text-3: #94938b;
  --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500;
  --s5: #d55181; --s6: #008300; --s7: #9085e9; --s8: #e66767; --s-grau: #6f6e68;
  --warn: #f2c66d; --warn-bg: #3a2e12;
  --good: #6fcf97; --good-bg: #16301f; --bad: #f28b82; --bad-bg: #3a1a17;
  --neutral-bg: #262624;
}
* { box-sizing: border-box; }
[hidden] { display: none !important; }
body { margin: 0; background: var(--bg); color: var(--text-1);
  font: 15px/1.45 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
.wrap { max-width: 1480px; margin: 0 auto; padding: 24px 16px 48px; }
header { display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-end;
  justify-content: space-between; margin-bottom: 20px; }
h1 { margin: 0; font-size: 28px; letter-spacing: -0.01em; }
.ticker { color: var(--text-3); font-weight: 500; }
.sub { color: var(--text-2); margin-top: 4px; font-size: 14px; }
.controls { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.seg { display: inline-flex; background: var(--surface); border: 1px solid var(--border);
  border-radius: 10px; padding: 3px; }
.seg button, .btn { border: 0; background: transparent; color: var(--text-2);
  font: inherit; font-size: 13px; padding: 6px 12px; border-radius: 7px; cursor: pointer; }
.seg button[aria-pressed="true"] { background: var(--neutral-bg); color: var(--text-1); font-weight: 600; }
.btn { border: 1px solid var(--border); background: var(--surface); }
.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px; margin-bottom: 16px; }
.card { background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: 16px; }
.kpi .label { font-size: 13px; color: var(--text-2); }
.kpi .value { font-size: 26px; font-weight: 650; margin-top: 4px; font-variant-numeric: tabular-nums; }
.kpi .hint { font-size: 12px; color: var(--text-3); margin-top: 2px; }
.kpi .hint.pos { color: var(--good); } .kpi .hint.neg { color: var(--bad); }
.kpi .hint span.neg { color: var(--warn); }
.q-sek, .q-hinweis { display: none; }
body:not(.q-an) .q-hinweis { display: none !important; }
body.q-an .tab-panel.q-faehig > .q-sek { display: block; }
body.q-an .tab-panel.q-faehig > :not(.q-sek) { display: none !important; }
body.q-an .q-hinweis { display: block; margin-bottom: 16px; }
#q-tab td, #q-tab th { text-align: right; white-space: nowrap; } #q-tab td:first-child, #q-tab th:first-child { text-align: left; }
.verdict { display: flex; gap: 16px; align-items: flex-start; margin-bottom: 16px; }
.badge { flex: none; font-weight: 700; font-size: 13px; padding: 6px 10px; border-radius: 8px;
  letter-spacing: 0.02em; display: inline-flex; gap: 6px; align-items: center; }
.badge.good { color: var(--good); background: var(--good-bg); }
.badge.bad { color: var(--bad); background: var(--bad-bg); }
.badge.na { color: var(--text-2); background: var(--neutral-bg); }
.verdict h2 { margin: 0 0 4px; font-size: 16px; }
.verdict p { margin: 0; color: var(--text-2); font-size: 14px; }
.grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
.grid .wide { grid-column: 1 / -1; }
.grid > *, .tab-inhalt, .tab-panel { min-width: 0; }
.table-wrap { overflow-x: auto; }
@media (max-width: 820px) { .grid { grid-template-columns: 1fr; } }
.chead { display: flex; justify-content: space-between; gap: 12px; align-items: flex-start;
  flex-wrap: wrap; margin-bottom: 8px; }
.chead h3 { margin: 0; font-size: 16px; }
.chead .note { color: var(--text-2); font-size: 13px; }
select { font: inherit; font-size: 13px; color: var(--text-1); background: var(--surface);
  border: 1px solid var(--border); border-radius: 8px; padding: 6px 10px; }
.canvas { position: relative; height: 300px; }
.table-wrap { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-size: 13px; font-variant-numeric: tabular-nums; }
th, td { padding: 7px 10px; text-align: right; border-bottom: 1px solid var(--border); white-space: nowrap; }
th:first-child, td:first-child { text-align: left; position: sticky; left: 0; background: var(--surface); }
thead th { color: var(--text-2); font-weight: 600; }
td.neg { color: var(--bad); }
#tabelle { width: auto; }
#peer-tabelle td:first-child, #peer-tabelle th:first-child { text-align: left; }
#roiic-tabelle, #kbw-tabelle { width: auto; }
#kbw-tabelle th, #kbw-tabelle td { padding-left: 18px; }
#roiic-tabelle th, #roiic-tabelle td { padding-left: 18px; }
#tabelle th:not(:first-child), #tabelle td:not(:first-child) { min-width: 84px; padding-left: 20px; }
#tabelle td:first-child { padding-right: 28px; }
#tabelle tr.quelle td:not(:first-child) { white-space: normal; max-width: 96px; line-height: 1.3; overflow-wrap: anywhere; }
.yoy { display: block; font-size: 11px; color: var(--text-3); }
.badge.warn { color: var(--warn); background: var(--warn-bg); }
.calc { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }
.calc .zeile { background: var(--neutral-bg); border-radius: 10px; padding: 12px 14px; font-size: 14px; color: var(--text-2); }
.calc .zeile b { display: block; color: var(--text-1); font-size: 18px; margin-top: 2px; font-variant-numeric: tabular-nums; }
tr.gruppe td { background: var(--neutral-bg); font-weight: 600; color: var(--text-1); }
tr.gruppe td:first-child { background: var(--neutral-bg); }
tr.summe td { font-weight: 650; border-top: 2px solid var(--border); }
.sicher { font-size: 11px; padding: 2px 7px; border-radius: 6px; background: var(--neutral-bg); color: var(--text-2); }
.sicher.niedrig { background: var(--warn-bg); color: var(--warn); }
.banner { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
  background: var(--warn-bg); color: var(--warn); border-radius: 12px; padding: 10px 14px; margin-bottom: 16px; font-size: 14px; }
.banner .aktionen { display: flex; gap: 8px; flex-wrap: wrap; }
.banner button { border: 1px solid currentColor; background: transparent; color: inherit; font: inherit; font-size: 13px;
  border-radius: 8px; padding: 5px 10px; cursor: pointer; }
.export { width: 100%; min-height: 120px; margin-top: 10px; font: 12px/1.4 ui-monospace, Consolas, monospace;
  background: var(--surface); color: var(--text-1); border: 1px solid var(--border); border-radius: 8px; padding: 8px; }
.steuer-ctl { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; font-size: 13px; color: var(--text-2); }
.steuer-ctl input[type="checkbox"] { width: 16px; height: 16px; padding: 0; accent-color: var(--s1); }
.steuer-ctl input:not([type="checkbox"]) { width: 64px; font: inherit; color: var(--text-1); background: var(--surface);
  border: 1px solid var(--border); border-radius: 8px; padding: 5px 8px; }
#roic-tabelle td:nth-child(2), #roic-tabelle th:nth-child(2) { text-align: left; white-space: normal; min-width: 220px; }
td.chk, th.chk { text-align: center; width: 44px; }
td.chk input { width: 16px; height: 16px; cursor: pointer; accent-color: var(--s1); }
tr.aus td { color: var(--text-3); }
tr.aus td.betrag { text-decoration: line-through; }
.geaendert { font-size: 11px; padding: 2px 7px; border-radius: 6px; background: var(--warn-bg); color: var(--warn); margin-left: 6px; }
.neu-form td { background: var(--neutral-bg); }
.neu-form input, .neu-form select { font: inherit; font-size: 13px; color: var(--text-1); background: var(--surface);
  border: 1px solid var(--border); border-radius: 8px; padding: 5px 8px; width: 100%; }
.neu-form button, .loeschen { font: inherit; font-size: 13px; border: 1px solid var(--border); background: var(--surface);
  color: var(--text-1); border-radius: 8px; padding: 5px 10px; cursor: pointer; white-space: nowrap; }
tr.gesperrt td { color: var(--text-2); background: var(--neutral-bg); }
.schloss { font-size: 11px; padding: 2px 7px; border-radius: 6px; background: var(--bad-bg); color: var(--bad); margin-left: 6px; white-space: nowrap; }
.yield { display: grid; grid-template-columns: minmax(220px, 1fr) 2fr; gap: 20px; align-items: center; margin-bottom: 16px; }
@media (max-width: 820px) { .yield { grid-template-columns: 1fr; } }
.yield .gross { font-size: 40px; font-weight: 700; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; line-height: 1.1; }
.yield .label { font-size: 13px; color: var(--text-2); }
.yield .hint { font-size: 12px; color: var(--text-3); margin-top: 4px; }
.yield .eingabe { display: flex; flex-wrap: wrap; gap: 10px 14px; align-items: flex-end; font-size: 13px; color: var(--text-2); }
.yield .eingabe label { display: flex; flex-direction: column; gap: 4px; }
.yield .eingabe input { width: 140px; font: inherit; color: var(--text-1); background: var(--surface);
  border: 1px solid var(--border); border-radius: 8px; padding: 6px 8px; }
.yield .eingabe button { font: inherit; font-size: 13px; border: 1px solid var(--border); background: var(--surface);
  color: var(--text-1); border-radius: 8px; padding: 6px 10px; cursor: pointer; }
.yield .rechnung { flex-basis: 100%; font-size: 13px; color: var(--text-2); }
.jahres-chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
.jahres-chips span { font-size: 12px; padding: 4px 8px; border-radius: 8px; background: var(--neutral-bg); color: var(--text-2); font-variant-numeric: tabular-nums; }
.jahres-chips span b { color: var(--text-1); font-weight: 600; margin-right: 4px; }
.jahres-chips span.im { background: var(--good-bg); color: var(--good); }
.jahres-chips span.unter { background: var(--bad-bg); color: var(--bad); }
.jahres-chips span.ueber { background: var(--warn-bg); color: var(--warn); }
.pruef-zeile { display: grid; grid-template-columns: 240px 1fr; gap: 4px 12px; padding: 6px 0; border-top: 1px solid var(--border); font-size: 14px; color: var(--text-2); }
.pruef-zeile span { grid-column: 2; font-size: 13px; color: var(--text-3); }
.pruef-zeile.ja b { color: var(--text-1); }
.pruef-zeile.ja { color: var(--text-1); }
@media (max-width: 820px) { .pruef-zeile { grid-template-columns: 1fr; } .pruef-zeile span { grid-column: 1; } }
#kapital-pruef-karte:has(#kapital-pruef:empty) { display: none; }
.tabs { position: sticky; top: 0; z-index: 10; display: flex; gap: 2px; overflow-x: auto; scrollbar-width: thin;
  background: var(--bg); border-bottom: 1px solid var(--border); margin: 0 -16px 20px; padding: 6px 16px 0; }
.tabs button { flex: none; border: 0; background: transparent; color: var(--text-2); font: inherit; font-size: 14px;
  padding: 10px 14px 11px; cursor: pointer; border-bottom: 2px solid transparent; margin-bottom: -1px; white-space: nowrap; }
.tabs button:hover { color: var(--text-1); }
.tabs button[aria-selected="true"] { color: var(--text-1); font-weight: 600; border-bottom-color: var(--s1); }
.tabs button:focus-visible { outline: 2px solid var(--s1); outline-offset: -2px; border-radius: 6px; }
.tab-panel > .seg-head:first-child { margin-top: 0; }
/* Seitenleiste links (breite Bildschirme) */
.tab-gruppe { display: none; }
@media (min-width: 901px) {
  .tab-layout { display: grid; grid-template-columns: 210px minmax(0, 1fr); gap: 28px; align-items: start; }
  .tabs { flex-direction: column; gap: 1px; top: 16px; margin: 0; padding: 4px 0 12px; border-bottom: 0; border-right: 1px solid var(--border);
    max-height: calc(100vh - 32px); overflow-y: auto; overflow-x: hidden; background: transparent; }
  .tabs button { text-align: left; white-space: normal; padding: 7px 12px 7px 14px; margin: 0; border-bottom: 0;
    border-left: 3px solid transparent; border-radius: 0 8px 8px 0; margin-right: 10px; line-height: 1.3; }
  .tabs button:hover { background: var(--neutral-bg); }
  .tabs button[aria-selected="true"] { border-left-color: var(--s1); background: var(--neutral-bg); }
  .tab-gruppe { display: block; font-size: 11px; font-weight: 600; letter-spacing: .05em; text-transform: uppercase;
    color: var(--text-3); padding: 14px 14px 4px; }
  .tab-gruppe:first-child { padding-top: 4px; }
  .tab-gruppe[hidden] { display: none; }
}
@media (max-width: 600px) { .callout, .verdict { flex-direction: column; gap: 10px; } }
.aussage { display: flex; gap: 12px; align-items: flex-start; padding: 10px 0; border-top: 1px solid var(--border); }
.aussage:first-child { border-top: 0; }
.aussage .badge { flex: none; font-size: 11px; padding: 3px 8px; }
.aussage b { font-size: 13px; color: var(--text-1); }
.aussage p { margin: 2px 0; font-size: 14px; color: var(--text-2); }
#preis-pv-tabelle { width: auto; }
#preis-pv-tabelle th, #preis-pv-tabelle td { padding-left: 16px; }
.pruef-bereich { margin: 12px 0 2px; font-size: 13px; font-weight: 650; color: var(--text-1); }
.mgmt-tab td .badge { font-size: 11px; padding: 2px 7px; white-space: nowrap; }
.mgmt-tab td.links { min-width: 90px; }
.seg-head { margin: 28px 0 12px; display: flex; justify-content: space-between; align-items: flex-end; flex-wrap: wrap; gap: 8px; }
.seg-head h2 { margin: 0; font-size: 20px; }
.seg-head p { margin: 2px 0 0; color: var(--text-2); font-size: 14px; }
.callout { display: flex; gap: 14px; align-items: flex-start; margin-bottom: 16px; }
.callout h3 { margin: 0 0 4px; font-size: 16px; }
.callout p { margin: 0; color: var(--text-2); font-size: 14px; }
.swatch { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 8px; vertical-align: 0; }
td .badge { font-size: 11px; padding: 3px 7px; }
td.links { text-align: left; white-space: normal; min-width: 180px; color: var(--text-2); }
.notizen h4 { margin: 14px 0 6px; font-size: 14px; }
.notizen h4:first-child { margin-top: 0; }
.notizen ul { margin: 0; padding-left: 18px; color: var(--text-2); font-size: 14px; }
.notizen li { margin: 3px 0; }
footer { margin-top: 24px; color: var(--text-3); font-size: 12px; }
.vs-balken { display: flex; height: 30px; border-radius: 8px; overflow: hidden; font-size: 12px; font-weight: 600; color: #fff; margin-bottom: 6px; }
.vs-stress td, .vs-stress th { text-align: center; } .vs-stress td:first-child, .vs-stress th:first-child { text-align: left; }
.vs-balken div { display: flex; align-items: center; justify-content: center; white-space: nowrap; }
#anwendbar td, #anwendbar th { white-space: normal; vertical-align: top; text-align: left; }
#anwendbar td:nth-child(2) { white-space: nowrap; }
#anwendbar tr.diese td { background: var(--neutral-bg); }
.iw-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 18px; }
.iw-form h4 { margin: 0 0 8px; font-size: 14px; }
.iw-form .steuer-ctl { margin: 6px 0; }
.iw-form input { font: inherit; color: var(--text-1); background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 3px 6px; }
#iw .note { font-size: 12px; color: var(--text-3); }
#iw tr.diese td { background: var(--neutral-bg); }
#iw-tabelle td, #iw-tabelle th, #iw-sens td, #iw-sens th { text-align: center; }
#iw-tabelle td:first-child, #iw-tabelle th:first-child { text-align: left; }
.iw-gut { background: var(--good-bg); } .iw-mittel { background: var(--warn-bg); } .iw-schlecht { background: var(--bad-bg); }
.iw-mitte { font-weight: 700; outline: 2px solid var(--text-1); outline-offset: -2px; }
.bc-frage .chead { align-items: flex-start; flex-wrap: nowrap; gap: 12px; }
.bc-frage .chead > div { flex: 1; }
.bc-frage .chead > .badge { white-space: nowrap; }
.bc-link { margin: 4px 6px 0 0; font-size: 12px; padding: 4px 10px; }
.bc-coc-frage { margin: 14px 0; }
.bc-coc-frage label { display: block; margin-bottom: 6px; }
.bc-coc-frage label .note { display: block; font-size: 12px; color: var(--text-3); font-weight: 400; }
.bc-coc-frage textarea { width: 100%; box-sizing: border-box; font: inherit; font-size: 14px; color: var(--text-1); background: var(--surface);
  border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; resize: vertical; }
.bc-fb { margin-top: 6px; font-size: 13px; }
.bc-aktionen { display: flex; flex-wrap: wrap; gap: 14px; align-items: center; margin-top: 8px; }
#buffett .note { font-size: 12px; color: var(--text-3); }
#liq .note { font-size: 12px; color: var(--text-3); }
#vs .note { font-size: 12px; color: var(--text-3); }
#epsroe .note { font-size: 12px; color: var(--text-3); }
/* Geschäftsmodell */
.gm-block { margin-bottom: 14px; }
.gm-block h4 { margin: 0 0 4px; font-size: 14px; color: var(--text-2); font-weight: 600; }
.gm-block p { margin: 0; line-height: 1.55; }
.gm-quelle { display: inline-block; margin-top: 6px; font-size: 11px; color: var(--text-3); border: 1px solid var(--border); border-radius: 999px; padding: 1px 8px; }
.gm-quelle.einsch { color: var(--warn); border-color: var(--warn); }
.gm-kacheln { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 14px; margin-bottom: 16px; }
.gm-kachel, .gm-risiko { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px; }
.gm-kachel p, .gm-risiko p { margin: 8px 0 0; font-size: 13px; line-height: 1.5; }
.gm-frage { font-weight: 600; font-size: 14px; margin-bottom: 8px; }
.gm-zahl { color: var(--text-2); font-size: 12px !important; }
.gm-moatliste { display: grid; gap: 10px; }
.gm-moat { display: flex; gap: 10px; align-items: flex-start; }
.gm-moat p { margin: 2px 0 0; font-size: 13px; }
.gm-moat .badge { min-width: 56px; text-align: center; }
.gm-belege { display: grid; gap: 6px; }
.gm-beleg { display: flex; gap: 10px; align-items: center; font-size: 13px; flex-wrap: wrap; }
.gm-risiken { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 12px; }
#gmod-fazit h4 { margin: 0 0 6px; } #gmod-fazit p { margin: 0; line-height: 1.55; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1 id="titel"></h1>
      <div class="sub" id="untertitel"></div>
    </div>
    <div class="controls">
      <div class="seg" id="periodik" role="group" aria-label="Jahres- oder Quartalszahlen" hidden>
        <button data-pm="J">Jahre</button><button data-pm="Q">Quartale</button><button data-pm="T" title="Rollierend: Summe der letzten 12 Monate">12 Monate</button>
      </div>
      <div class="seg" id="zeitraum" role="group" aria-label="Zeitraum">
        <button data-n="3">3 J</button><button data-n="5">5 J</button><button data-n="0" aria-pressed="true">Alle</button>
      </div>
      <button class="btn" id="thema" title="Hell/Dunkel umschalten">Hell / Dunkel</button>
    </div>
  </header>
  <div id="branche-banner"></div>
  <nav class="tabs" id="tabs" role="tablist" aria-label="Bereiche"></nav>

  <section id="buffett" hidden>
    <div class="seg-head">
      <div><h2>Buffett-Check</h2><p>Buffetts vier Fragen: ein Geschäft, das ich verstehe – mit guten langfristigen Aussichten – geführt von ehrlichen, fähigen Leuten – zu einem vernünftigen Preis. Bei Buffett genügt ein einziges Nein.</p></div>
    </div>
    <div class="card callout" id="bc-urteil" style="margin-bottom:16px"></div>
    <div class="grid" id="bc-fragen"></div>
    <div class="card callout" id="bc-finanz" style="margin:16px 0"></div>
    <div class="card" id="bc-coc"></div>
  </section>

  <section class="kpis" id="kpis"></section>

  <section class="card verdict" id="urteil"></section>
  <section class="card" id="anwendbar" style="margin-top:16px"></section>

  <section class="grid">
    <div class="card wide">
      <div class="chead">
        <div><h3 id="k-titel">Kennzahl im Zeitverlauf</h3><div class="note" id="k-note"></div></div>
        <select id="kennzahl" aria-label="Kennzahl wählen"></select>
      </div>
      <div class="canvas"><canvas id="c-kennzahl"></canvas></div>
    </div>
    <div class="card wide">
      <div class="chead"><div><h3>Gross Margin &amp; Operating Margin</h3>
        <div class="note" id="gm-note">Bruttomarge und operative Marge (EBIT) in % vom Umsatz</div></div></div>
      <div class="canvas"><canvas id="c-gm"></canvas></div>
    </div>
    <div class="card wide" id="fcfni">
      <div class="chead"><div><h3>Gewinnqualität: Free Cashflow vs. Nettogewinn</h3>
        <div class="note">Sind die Gewinne echt oder nur buchhalterisch? FCF ≈ Nettogewinn heisst: FCF zwischen 80 % und 120 % des Nettogewinns</div></div></div>
      <div class="callout" id="fcfni-urteil" style="margin-bottom:14px"></div>
      <div class="calc" id="fcfni-kpis" style="margin-bottom:14px"></div>
      <div class="canvas"><canvas id="c-fcfni"></canvas></div>
      <div class="jahres-chips" id="fcfni-jahre"></div>
    </div>
    <div class="card wide" id="epsroe" hidden>
      <div class="chead"><div><h3>Ist das EPS-Wachstum profitabel? Gewinn je Aktie vs. Eigenkapitalrendite</h3>
        <div class="note">Ein steigendes EPS allein sagt wenig: Wer jedes Jahr Gewinne einbehält, steigert das EPS fast automatisch – wie ein Sparkonto. Entscheidend ist, wie viel zusätzlicher Gewinn jeder einbehaltene Franken bringt.</div></div></div>
      <div class="callout" id="epsroe-urteil" style="margin-bottom:14px"></div>
      <div class="calc" id="epsroe-kpis" style="margin-bottom:14px"></div>
      <div id="epsroe-pruef" style="margin-bottom:16px"></div>
      <h4 style="margin:0 0 6px;font-size:14px">EPS-Wachstum, ROE und mögliches Wachstum</h4>
      <div class="canvas"><canvas id="c-epsroe"></canvas></div>
      <div class="note" style="margin:4px 0 14px">Mögliches Wachstum = ROE × (1 − Ausschüttungsquote). Liegt das EPS-Wachstum dauerhaft darüber, stammt es aus Rückkäufen, Schulden oder Sondereffekten.</div>
      <div id="epsroe-roic-wrap" hidden>
        <h4 style="margin:0 0 6px;font-size:14px">ROE vs. ROIC</h4>
        <div class="canvas"><canvas id="c-epsroe-roic"></canvas></div>
        <div class="note" style="margin:4px 0 14px">Liegt der ROE weit über dem ROIC, kommt ein Teil der Rendite aus Schulden (Hebel) oder einem durch Rückkäufe verkleinerten Eigenkapital.</div>
      </div>
      <h4 style="margin:0 0 6px;font-size:14px">Einbehaltene Gewinne je Jahr</h4>
      <div class="table-wrap"><table id="epsroe-tabelle"></table></div>
      <div class="note" style="margin-top:6px">Ein-Dollar-Test (Buffett, Brief 1984) = Kursanstieg je Aktie ÷ Summe der einbehaltenen Gewinne je Aktie (EPS − Dividende) über mindestens 5 Jahre. ≥ 1.00 bestanden: Jeder einbehaltene Franken hat mindestens einen Franken Börsenwert geschaffen. Je Aktie gerechnet, damit Aktienrückkäufe nicht verfälschen; Kurse in Berichtswährung.</div>
    </div>
    <div class="card wide" id="bvps" hidden>
      <div class="chead"><div><h3>Buchwert je Aktie – wächst die Substanz?</h3>
        <div class="note">Für die langfristige Bewertung: Wie schnell wächst das Eigenkapital je Aktie? (Buchwert heute / Buchwert am Anfang)^(1 / Jahre) − 1</div></div></div>
      <div class="callout" id="bvps-urteil" style="margin-bottom:14px"></div>
      <div class="calc" id="bvps-kpis" style="margin-bottom:14px"></div>
      <div class="canvas"><canvas id="c-bvps"></canvas></div>
      <div class="note" id="bvps-note" style="margin-top:6px;font-size:12px;color:var(--text-3)"></div>
    </div>
    <div class="card">
      <div class="chead"><div><h3>Wachstum Jahr für Jahr</h3><div class="note">Umsatz vs. EBIT, Veränderung zum Vorjahr</div></div></div>
      <div class="canvas"><canvas id="c-yoy"></canvas></div>
    </div>
    <div class="card">
      <div class="chead"><div><h3>Margen</h3><div class="note">in % vom Umsatz</div></div></div>
      <div class="canvas"><canvas id="c-margen"></canvas></div>
    </div>
    <div class="card">
      <div class="chead"><div><h3>Wachstum im Vergleich</h3><div class="note" id="idx-note"></div></div></div>
      <div class="canvas"><canvas id="c-index"></canvas></div>
    </div>
    <div class="card">
      <div class="chead"><div><h3>Qualität</h3><div class="note">Eigenkapitalrendite und Cash-Umwandlung</div></div></div>
      <div class="canvas"><canvas id="c-qualitaet"></canvas></div>
    </div>
    <div class="card wide">
      <div class="chead"><div><h3>Alle Zahlen</h3><div class="note" id="t-note"></div></div></div>
      <div class="table-wrap"><table id="tabelle"></table></div>
    </div>
  </section>

  <section id="kapital" hidden>
    <div class="seg-head">
      <div><h2>Kapitalintensität</h2><p>Capex / Umsatz · PPE / Umsatz · Capex / D&amp;A – wie viel Kapital braucht das Geschäft?</p></div>
    </div>
    <div class="card callout" id="kapital-urteil"></div>
    <div class="calc" id="kapital-kpis" style="margin-bottom:16px"></div>
    <div class="card" id="kapital-pruef-karte" style="margin-bottom:16px"><div id="kapital-pruef"></div></div>
    <div class="grid">
      <div class="card">
        <div class="chead"><div><h3>Capex / Umsatz</h3><div class="note">&lt; 5 % kapitalarm · 5–10 % moderat · &gt; 10 % kapitalintensiv</div></div></div>
        <div class="canvas"><canvas id="c-cxu"></canvas></div>
      </div>
      <div class="card" id="kapital-ppe-karte">
        <div class="chead"><div><h3>PPE / Umsatz (Sachanlagenintensität)</h3><div class="note">&lt; 20 % anlagenarm · 20–50 % moderat · &gt; 50 % anlagenintensiv · sinkend = Geschäft skaliert</div></div></div>
        <div class="canvas"><canvas id="c-ppeu"></canvas></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>Capex / D&amp;A</h3><div class="note">0,8–1,2× = Substanz wird erhalten · darüber Wachstum oder Ersatzbedarf · darunter siehe Szenarien</div></div></div>
        <div class="canvas"><canvas id="c-cxda"></canvas></div>
      </div>
      <div class="card" id="kapital-grad-karte" hidden>
        <div class="chead"><div><h3>Anlagenabnutzungsgrad</h3><div class="note">Kumulierte Abschreibungen / Anschaffungskosten der Sachanlagen · steigend = Anlagen veralten</div></div></div>
        <div class="canvas"><canvas id="c-grad"></canvas></div>
      </div>
      <div class="card" id="kapital-ict-karte" hidden>
        <div class="chead"><div><h3>Invested Capital Turnover</h3>
          <div class="note">Umsatz / Ø Invested Capital · je grösser der Umsatz im Verhältnis zum investierten Kapital, desto kapitalärmer · zeigt, wie effizient Kapital in Umsatz umgewandelt wird</div></div></div>
        <div class="canvas"><canvas id="c-ict"></canvas></div>
        <div class="note" id="kapital-ict-note" style="margin-top:10px;font-size:13px;color:var(--text-2)"></div>
      </div>
      <div class="card" id="kapital-ebitppe-karte" hidden>
        <div class="chead"><div><h3>EBIT / PPE (Sachanlagenrendite)</h3>
          <div class="note">Operatives Ergebnis je Franken Sachanlagen (Ø Anfang/Ende Jahr) · &lt; 10 % tief · 10–25 % mittel · &gt; 25 % hoch</div></div></div>
        <div class="canvas"><canvas id="c-ebitppe"></canvas></div>
        <div class="note" id="kapital-ebitppe-note" style="margin-top:10px;font-size:13px;color:var(--text-2)"></div>
      </div>
      <div class="card wide" id="kfcfni" hidden>
        <div class="chead"><div><h3>Free Cashflow vs. Nettogewinn</h3>
          <div class="note">Gleicher Vergleich wie im Tab Gewinnqualität · FCF dauerhaft unter Nettogewinn deutet auf ein kapitalintensives Geschäft hin</div></div></div>
        <div class="callout" id="kfcfni-urteil" style="margin-bottom:14px"></div>
        <div class="calc" id="kfcfni-kpis" style="margin-bottom:14px"></div>
        <div class="canvas"><canvas id="c-kfcfni"></canvas></div>
        <div class="jahres-chips" id="kfcfni-jahre"></div>
      </div>
      <div class="card wide" id="kapital-reinv-karte" hidden>
        <div class="chead"><div><h3>Reinvestitionsrate &amp; Wachstum</h3>
          <div class="note">Reinvestitionsrate = Δ Invested Capital / NOPAT · Wachstum = Reinvestitionsrate × ROIC · verwendet ROIC und Invested Capital aus dem Tab Kapitalrendite</div></div></div>
        <div class="calc" id="kreinv-kpis" style="margin-bottom:14px"></div>
        <div class="canvas"><canvas id="c-kreinv"></canvas></div>
        <div class="note" id="kreinv-note" style="margin-top:10px;font-size:13px;color:var(--text-2)"></div>
      </div>
      <div class="card wide" id="kapital-peer-karte" hidden>
        <div class="chead"><div><h3>Vergleich mit Konkurrenz</h3>
          <div class="note">Gleiche Definitionen für alle Firmen · Summen über die Jahre im gewählten Zeitraum · ▼ = kapitalintensiver als der Median, ✓ = kapitalärmer</div></div>
          <select id="peer-kennzahl" aria-label="Kennzahl für den Vergleich"></select></div>
        <div class="callout" id="peer-urteil" style="margin-bottom:14px"></div>
        <div class="table-wrap"><table id="peer-tabelle"></table></div>
        <div class="note" style="margin:8px 0 14px;font-size:12px;color:var(--text-3)">* IC Turnover hier vereinfacht: Umsatz / (Eigenkapital + Nettofinanzschulden), damit alle Firmen gleich gerechnet werden. Weicht deshalb vom detaillierten Wert oben ab.</div>
        <div class="canvas" style="height:260px"><canvas id="c-peer"></canvas></div>
        <div class="note" id="peer-chart-note" style="margin-top:6px;font-size:12px;color:var(--text-3)"></div>
        <div class="notizen" id="peer-vorschlaege" style="margin-top:14px"></div>
        <div class="notizen" id="peer-notizen" style="margin-top:10px"></div>
      </div>
      <div class="card wide notizen" id="kapital-notizen-karte" hidden>
        <div class="chead"><div><h3>Investitionen, Wettbewerb &amp; Marktanteile</h3><div class="note">Was das Management sagt – Notizen des Agenten</div></div></div>
        <div id="kapital-notizen"></div>
      </div>
    </div>
    <div class="note" id="kapital-quelle" style="margin-top:8px;font-size:12px;color:var(--text-3)"></div>
  </section>

  <section id="roic" hidden>
    <div class="seg-head">
      <div><h2>Kapitalrendite (ROIC)</h2><p id="roic-sub">ROIC = NOPAT / Invested Capital · NOPAT = EBIT × (1 − Steuerquote) · Invested Capital = operative Aktiva − operative Passiva</p></div>
    </div>
    <div class="banner" id="roic-banner" hidden>
      <span id="roic-banner-text"></span>
      <span class="aktionen"><button id="roic-export">Für Claude Code kopieren</button><button id="roic-reset">Alles zurücksetzen</button></span>
      <textarea class="export" id="roic-export-text" hidden readonly></textarea>
    </div>
    <section class="kpis" id="roic-kpis"></section>
    <div class="card callout" id="roic-urteil"></div>
    <div class="grid">
      <div class="card wide">
        <div class="chead"><div><h3>ROIC im Zeitverlauf</h3><div class="note" id="roic-note"></div></div></div>
        <div class="canvas"><canvas id="c-roic"></canvas></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>Woraus das Invested Capital besteht</h3><div class="note">Operative Aktiva minus operative Passiva</div></div></div>
        <div class="canvas"><canvas id="c-ic"></canvas></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>NOPAT vs. Invested Capital</h3><div class="note" id="nopat-note"></div></div></div>
        <div class="canvas"><canvas id="c-nopat"></canvas></div>
      </div>
      <div class="card wide">
        <div class="chead">
          <div><h3>Steuerquote für NOPAT</h3><div class="note" id="steuer-note"></div></div>
          <div class="steuer-ctl">
            <select id="steuer-modus" aria-label="Steuerquote">
              <option value="bereinigt">Ausreisser normalisieren</option>
              <option value="normal">Immer normalisiert</option>
              <option value="effektiv">Immer effektiv</option>
              <option value="fest">Fester Satz</option>
            </select>
            <label id="steuer-schwelle-l">Ausreisser ab ± <input type="number" id="steuer-schwelle" min="1" max="30" step="0.5"> Pp.</label>
            <label id="steuer-satz-l" hidden>Satz <input type="number" id="steuer-satz" min="0" max="60" step="0.5"> %</label>
          </div>
        </div>
        <div class="canvas" style="height:240px"><canvas id="c-steuer"></canvas></div>
      </div>
      <div class="card wide">
        <div class="chead">
          <div><h3>So wird gerechnet</h3><div class="note" id="roic-calc-note"></div></div>
          <select id="roic-jahr" aria-label="Jahr wählen"></select>
        </div>
        <div class="calc" id="roic-calc"></div>
      </div>
      <div class="card wide" id="roeb" hidden>
        <div class="chead"><div><h3>ROE bereinigt vs. ROIC – woher kommt die Rendite?</h3>
          <div class="note">ROE nach Buffett: Gewinn ohne Sondereffekte auf das Ø Eigenkapital. Liegt er nahe am ROIC und gibt es kaum Nettoschulden, kommt die Rendite aus dem Geschäft – nicht aus Schulden.</div></div></div>
        <div class="callout" id="roeb-urteil" style="margin-bottom:14px"></div>
        <div class="calc" id="roeb-kpis" style="margin-bottom:14px"></div>
        <h4 style="margin:0 0 6px;font-size:14px">ROE (ausgewiesen, bereinigt, materiell) und ROIC</h4>
        <div class="canvas"><canvas id="c-roeb"></canvas></div>
        <h4 style="margin:14px 0 6px;font-size:14px">Bilanzstruktur: Eigenkapitalquote und Nettoverschuldung</h4>
        <div class="canvas"><canvas id="c-roeb-bilanz"></canvas></div>
        <h4 style="margin:14px 0 6px;font-size:14px">Zerlegung: Wie viel ROE kommt aus dem Geschäft, wie viel aus Schulden?</h4>
        <div class="table-wrap"><table id="roeb-tabelle"></table></div>
        <div class="note" id="roeb-note" style="margin-top:6px;font-size:12px;color:var(--text-3)"></div>
      </div>
      <div class="card wide">
        <div class="chead"><div><h3>Einordnung jeder Bilanzposition</h3>
          <div class="note">Häkchen = zählt zum Invested Capital. Häkchen entfernen nimmt eine Position heraus, Häkchen setzen nimmt sie auf – gilt für alle Jahre. Fehlt eine Position ganz, unten ergänzen. Jahr oben wählen.</div></div></div>
        <div class="table-wrap"><table id="roic-tabelle"></table></div>
      </div>
      <div class="card wide notizen" id="roic-notizen-karte" hidden>
        <div class="chead"><div><h3>Ermessensentscheidungen &amp; Sondereffekte</h3><div class="note">Notizen des Agenten</div></div></div>
        <div id="roic-notizen"></div>
      </div>
    </div>
  </section>

  <section id="gmod" hidden>
    <div class="seg-head">
      <div><h2>Geschäftsmodell</h2><p>Was macht das Unternehmen, wie verdient es Geld, wie gut ist es geschützt – und was könnte es bedrohen?</p></div>
    </div>
    <div id="gmod-fehler"></div>
    <div class="grid">
      <div class="card wide" id="gmod-was-karte" hidden>
        <div class="chead"><div><h3>Das Geschäft in Kürze</h3><div class="note">Zusammenfassung des Agenten aus dem Geschäftsbericht</div></div></div>
        <div id="gmod-was"></div>
      </div>
      <div class="card" id="gmod-umsatz-karte" hidden>
        <div class="chead"><div><h3>Woher kommt der Umsatz?</h3><div class="note" id="gmod-umsatz-note"></div></div></div>
        <div class="chart" style="height:240px"><canvas id="c-gmod-umsatz"></canvas></div>
        <div id="gmod-kunden-wrap" hidden>
          <h4 style="margin:14px 0 6px;font-size:14px">Wer sind die Kunden?</h4>
          <div class="chart" style="height:200px"><canvas id="c-gmod-kunden"></canvas></div>
        </div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>Zyklisch oder stabil?</h3><div class="note" id="gmod-zyklik-note"></div></div></div>
        <div class="chart"><canvas id="c-gmod-zyklik"></canvas></div>
      </div>
    </div>
    <h3 style="margin:8px 0 10px">Eigenschaften des Geschäfts</h3>
    <div class="gm-kacheln" id="gmod-merkmale"></div>
    <div class="grid">
      <div class="card wide">
        <div class="chead"><div><h3>Wettbewerbsvorteil (Moat)</h3><div class="note">Einschätzung des Agenten, geprüft an den Zahlen</div></div></div>
        <div id="gmod-moat"></div>
      </div>
      <div class="card wide">
        <div class="chead"><div><h3>Disruptionsrisiken</h3><div class="note">Technologischer Wandel, Substitution, Regulierung, Wettbewerb</div></div></div>
        <div id="gmod-risiken"></div>
      </div>
      <div class="card wide callout" id="gmod-fazit" hidden></div>
    </div>
  </section>

  <section id="vs" hidden>
    <div class="seg-head">
      <div><h2>Verschuldung</h2><p>Kann das Unternehmen seine Zinsen bezahlen und seine Schulden zurückzahlen – auch in einem schlechten Jahr?</p></div>
      <div style="display:flex;flex-direction:column;gap:6px"><label class="steuer-ctl" id="vs-leasing-l"><input type="checkbox" id="vs-leasing"> Leasing einbeziehen (Schulden und EBITDA)</label>
      <label class="steuer-ctl" id="vs-hybrid-l" hidden><input type="checkbox" id="vs-hybrid"> Hybridkapital nur zu 50 % als Schulden (wie Ratingagenturen)</label></div>
    </div>
    <div id="vs-hinweis"></div>
    <div class="card callout" id="vs-urteil" style="margin-bottom:16px"></div>
    <div class="calc" id="vs-kpis" style="margin-bottom:16px"></div>
    <div class="grid">
      <div class="card wide">
        <div class="chead"><div><h3>Zinsdeckung</h3><div class="note" id="vs-icr-note"></div></div></div>
        <div id="vs-icr-text"></div>
        <div class="canvas"><canvas id="c-vs-icr"></canvas></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>Verschuldungsgrade</h3><div class="note" id="vs-grade-note"></div></div></div>
        <div class="canvas"><canvas id="c-vs-grade"></canvas></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>Schulden, Cash und Nettoschulden</h3><div class="note" id="vs-schulden-note"></div></div></div>
        <div class="canvas"><canvas id="c-vs-schulden"></canvas></div>
      </div>
      <div class="card wide" id="vs-faellig-karte" hidden>
        <div class="chead"><div><h3>Wann werden die Schulden fällig?</h3><div class="note">Fälligkeitsprofil der Finanzschulden, Deckung durch Cash und Free Cashflow, Klumpenrisiko</div></div></div>
        <div class="canvas"><canvas id="c-vs-faellig"></canvas></div>
        <div id="vs-faellig-text" style="margin-top:10px"></div>
      </div>
      <div class="card wide" id="vs-zins-karte" hidden>
        <div class="chead"><div><h3>Zinsstruktur und Refinanzierung</h3><div class="note">Fix oder variabel? Was passiert, wenn alte Schulden zu heutigen Zinsen erneuert werden?</div></div></div>
        <div id="vs-zins"></div>
      </div>
      <div class="card wide" id="vs-bed-karte" hidden>
        <div class="chead"><div><h3>Kreditbedingungen, Rating und Kreditlinien</h3><div class="note">Covenants mit Spielraum, Rating-Trigger, Sicherheiten, Change-of-Control</div></div></div>
        <div id="vs-bed"></div>
      </div>
      <div class="card wide callout" id="vs-roe"></div>
      <div class="card wide notizen" id="vs-notizen-karte" hidden>
        <div class="chead"><div><h3>Notizen des Agenten</h3></div></div>
        <div id="vs-notizen"></div>
      </div>
    </div>
  </section>

  <section id="liq" hidden>
    <div class="seg-head">
      <div><h2>Liquidität</h2><p>Geht dem Unternehmen kurzfristig das Geld aus? Wie lange hält es durch – und braucht es ständig neue Kredite?</p></div>
    </div>
    <div id="liq-hinweis"></div>
    <div class="card callout" id="liq-urteil" style="margin-bottom:16px"></div>
    <h3 style="margin:4px 0 10px">Reicht das Geld kurzfristig?</h3>
    <div class="calc" id="liq-kpis1" style="margin-bottom:16px"></div>
    <h3 style="margin:4px 0 10px">Reserven und laufender Geldzufluss</h3>
    <div class="calc" id="liq-kpis2" style="margin-bottom:16px"></div>
    <div class="grid">
      <div class="card" id="liq-ratios-karte">
        <div class="chead"><div><h3>Kurzfristige Zahlungsfähigkeit</h3><div class="note">Current, Quick und Cash Ratio sowie Cash / kurzfristige Finanzschulden</div></div></div>
        <div class="canvas"><canvas id="c-liq-ratios"></canvas></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>Operative Liquidität</h3><div class="note">Operativer Cashflow / Nettogewinn – kommt genug Geld aus dem täglichen Geschäft?</div></div></div>
        <div class="canvas"><canvas id="c-liq-ocf"></canvas></div>
      </div>
      <div class="card wide" id="liq-ff-karte" hidden>
        <div class="chead"><div><h3>Braucht das Unternehmen ständig Fremdkapital?</h3><div class="note">Was nach Dividenden und Aktienrückkäufen vom Free Cashflow übrig bleibt – und wie viel neue Schulden aufgenommen wurden</div></div></div>
        <div class="canvas"><canvas id="c-liq-ff"></canvas></div>
        <div id="liq-ff-text" style="margin-top:10px"></div>
      </div>
      <div class="card wide"><div id="liq-hinweise"></div></div>
    </div>
  </section>

  <section id="iw" hidden>
    <div class="seg-head">
      <div><h2>Innerer Wert</h2><p>Was ist das Unternehmen wert – nach Buffett die abgezinsten Geldflüsse an die Eigentümer? Eine Bandbreite, keine exakte Zahl.</p></div>
    </div>
    <div id="iw-hinweis"></div>
    <div class="card callout" id="iw-urteil" style="margin-bottom:16px"></div>
    <div class="grid">
      <div class="card wide" id="iw-bewertbar"></div>
      <div class="card wide">
        <div class="chead"><div><h3>Deine Annahmen</h3><div class="note">Alle Felder sind änderbar und bleiben in diesem Browser gespeichert.</div></div></div>
        <div id="iw-annahmen"></div>
      </div>
      <div class="card wide">
        <div class="chead"><div><h3>Innerer Wert je Aktie</h3><div class="note" id="iw-kurs"></div></div></div>
        <div class="table-wrap"><table class="mgmt-tab" id="iw-tabelle"></table></div>
        <div class="canvas" style="height:220px;margin-top:14px"><canvas id="c-iw-band"></canvas></div>
      </div>
      <div class="card wide" id="iw-reverse"></div>
      <div class="card wide" id="iw-gegen"></div>
      <div class="card wide">
        <div class="chead"><div><h3>Wie empfindlich ist das Ergebnis?</h3><div class="note">Innerer Wert je Aktie im Basis-Szenario bei anderem Wachstum (Zeilen) und anderer Abzinsung (Spalten). Grün = genug Sicherheitsmarge, gelb = unter dem Wert, rot = Kurs darüber. Umrandet = deine Annahme.</div></div></div>
        <div class="table-wrap"><table class="mgmt-tab" id="iw-sens"></table></div>
      </div>
      <div class="card wide" id="iw-agent-karte" hidden>
        <div class="chead"><div><h3>Begründung der Annahmen</h3><div class="note">bewertungs-analyst</div></div></div>
        <div id="iw-agent"></div>
      </div>
      <div class="card wide"><p class="note" style="margin:0">Rechenhilfe für die eigene Einschätzung – keine Anlageberatung und kein Kursziel. Der innere Wert hängt vollständig an den Annahmen; kleine Änderungen bei Wachstum oder Abzinsung verändern ihn stark (siehe Tabelle oben). Buffett: «Lieber ungefähr richtig als genau falsch.»</p></div>
    </div>
  </section>

  <section id="mgmt" hidden>
    <div class="seg-head">
      <div><h2>Management</h2><p>Hält es, was es verspricht? Wie geht es mit dem Kapital um? Passen die Anreize? Ist es ehrlich und stabil?</p></div>
    </div>
    <div class="card callout" id="mgmt-urteil"></div>
    <div class="calc" id="mgmt-kpis" style="margin-bottom:16px"></div>
    <div class="card" style="margin-bottom:16px"><div id="mgmt-pruef"></div></div>
    <div class="grid">
      <div class="card wide">
        <div class="chead"><div><h3>1. Prognosen: versprochen vs. erreicht</h3><div class="note">Ausblick aus dem Geschäftsbericht verglichen mit dem Ist im Folgejahr · Quartalsberichte zeigen, ob unterjährig gesenkt wurde</div></div></div>
        <div class="table-wrap"><table id="mgmt-prognosen" class="mgmt-tab"></table></div>
      </div>
      <div class="card" id="mgmt-prog-karte">
        <div class="chead"><div><h3>Trefferquote je Jahr</h3><div class="note">Anzahl Prognosen nach Ergebnis</div></div></div>
        <div class="canvas"><canvas id="c-mgmt-prog"></canvas></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>Mittelfristziele</h3><div class="note">Erreicht, verfehlt, verschoben oder still fallengelassen?</div></div></div>
        <div class="table-wrap"><table id="mgmt-ziele" class="mgmt-tab"></table></div>
      </div>
      <div class="card wide" id="mgmt-ka-karte">
        <div class="chead"><div><h3>2. Kapitalallokation: wohin floss das Geld?</h3><div class="note" id="mgmt-ka-note"></div></div></div>
        <div class="canvas" style="height:300px"><canvas id="c-mgmt-ka"></canvas></div>
        <div class="table-wrap" style="margin-top:14px"><table id="mgmt-akq" class="mgmt-tab"></table></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>3. Vergütung: wofür gibt es Bonus?</h3><div class="note" id="mgmt-verg-note"></div></div></div>
        <div class="table-wrap"><table id="mgmt-verg" class="mgmt-tab"></table></div>
      </div>
      <div class="card" id="mgmt-pay-karte">
        <div class="chead"><div><h3>CEO-Vergütung vs. Nettogewinn</h3><div class="note">Index, erstes Jahr = 100 · steigt die Vergütung schneller als der Gewinn?</div></div></div>
        <div class="canvas"><canvas id="c-mgmt-pay"></canvas></div>
      </div>
      <div class="card wide notizen">
        <div class="chead"><div><h3>4. Kommunikation: was das Management sagt</h3><div class="note">Fehler eingestanden oder Ausreden? Besonders der Aktionärsbrief</div></div></div>
        <div id="mgmt-aussagen"></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>5. Führung</h3><div class="note">CEO, CFO, Vorsitz Aufsichtsrat</div></div></div>
        <div class="table-wrap"><table id="mgmt-personen" class="mgmt-tab"></table></div>
      </div>
      <div class="card notizen">
        <div class="chead"><div><h3>Governance</h3><div class="note">Wirtschaftsprüfer, Bestätigungsvermerk, Rechtsfälle</div></div></div>
        <div id="mgmt-gov"></div>
      </div>
      <div class="card wide">
        <div class="chead"><div><h3>Directors' Dealings</h3><div class="note">Käufe und Verkäufe von Vorstand und Aufsichtsrat (Internet, letzte 3 Jahre) · Käufe mit eigenem Geld sind ein starkes Vertrauenssignal</div></div></div>
        <div class="table-wrap"><table id="mgmt-dd" class="mgmt-tab"></table></div>
      </div>
      <div class="card wide notizen"><div id="mgmt-notizen"></div></div>
    </div>
  </section>

  <section id="kbw" hidden>
    <div class="seg-head">
      <div><h2>Wie viel zusätzliches Kapital braucht Wachstum?</h2><p>Δ Invested Capital / Δ Umsatz · Kapital je zusätzlichem Franken Umsatz</p></div>
    </div>
    <div class="card callout" id="kbw-urteil"></div>
    <div class="calc" id="kbw-kpis" style="margin-bottom:16px"></div>
    <div class="card" style="margin-bottom:16px;border-left:3px solid var(--good)">
      <b>Idealfall:</b> Die Kennzahl ist <b>niedrig</b> und über die Zeit <b>stabil oder sogar fallend</b> – dann wird Wachstum mit jedem Jahr günstiger.
      <div class="note" style="margin-top:6px">Orientierung: &lt; 0,2 sehr kapitalarm (0,05 = extrem kapitalarm) · 0,2–0,5 kapitalarm · 0,5–0,9 moderat · ≥ 0,9 kapitalintensiv · negativ = Wachstum setzt Kapital frei</div>
    </div>
    <div class="grid">
      <div class="card wide">
        <div class="chead"><div><h3>Δ IC / Δ Umsatz im Zeitverlauf</h3>
          <div class="note">Linie: rollierend über 3 Jahre · graue Balken: einzelne Jahre (Extremwerte abgeschnitten) · orange gestrichelt: Kapital je Franken Umsatz im Bestand</div></div></div>
        <div class="canvas" style="height:320px"><canvas id="c-kbw"></canvas></div>
      </div>
      <div class="card wide">
        <div class="chead"><div><h3>Zusammenhang mit dem ROIIC</h3><div class="note">Wachstum = Δ IC / NOPAT (Reinvestitionsrate) × ROIIC</div></div></div>
        <div id="kbw-verbindung"></div>
      </div>
      <div class="card wide">
        <div class="chead"><div><h3>Jahr für Jahr</h3><div class="note">Invested Capital aus dem Tab Kapitalrendite (inkl. deiner Anpassungen) · ist der Umsatz gesunken, ist die Kennzahl nicht sinnvoll</div></div></div>
        <div class="table-wrap"><table id="kbw-tabelle"></table></div>
      </div>
    </div>
  </section>

  <section id="preis" hidden>
    <div class="seg-head">
      <div><h2>Preissetzungsmacht</h2><p>Kann das Unternehmen Preise erhöhen, ohne Kunden zu verlieren? Margen, ROIC, Menge vs. Preis und Aussagen im Bericht</p></div>
    </div>
    <div class="card callout" id="preis-urteil"></div>
    <div class="calc" id="preis-kpis" style="margin-bottom:16px"></div>
    <div class="card" style="margin-bottom:16px"><div id="preis-pruef"></div></div>
    <div class="grid">
      <div class="card">
        <div class="chead"><div><h3>Bruttomarge &amp; operative Marge</h3><div class="note">Stabile oder steigende Margen trotz Kostendruck = Preise lassen sich durchsetzen</div></div></div>
        <div class="canvas"><canvas id="c-pm-margen"></canvas></div>
      </div>
      <div class="card" id="preis-roic-karte">
        <div class="chead"><div><h3>ROIC</h3><div class="note">Dauerhaft hoher ROIC ist nur mit Preissetzungsmacht möglich – sonst würde Wettbewerb die Rendite drücken</div></div></div>
        <div class="canvas"><canvas id="c-pm-roic"></canvas></div>
      </div>
      <div class="card wide" id="preis-pv-karte">
        <div class="chead"><div><h3>Umsatzwachstum: Menge vs. Preis</h3><div class="note" id="preis-pv-note"></div></div>
          <select id="preis-ebene" aria-label="Ebene"></select></div>
        <div class="canvas" style="height:300px"><canvas id="c-pm-pv"></canvas></div>
        <div class="table-wrap" style="margin-top:14px"><table id="preis-pv-tabelle"></table></div>
      </div>
      <div class="card wide notizen" id="preis-aussagen-karte" hidden>
        <div class="chead"><div><h3>Was der Bericht über Preise sagt</h3><div class="note">Aussagen des Managements zu Preiserhöhungen, Preisdruck und Kostenweitergabe</div></div></div>
        <div id="preis-aussagen"></div>
        <div id="preis-notizen" style="margin-top:12px"></div>
      </div>
    </div>
  </section>

  <section id="roiic" hidden>
    <div class="seg-head">
      <div><h2>Return on Incremental Invested Capital (ROIIC)</h2><p>ROIIC = Δ NOPAT / Δ Invested Capital · Wie viel zusätzlichen Gewinn bringt jeder zusätzlich investierte Franken?</p></div>
      <label class="steuer-ctl">Zeitliche Zuordnung
        <select id="roiic-lag" aria-label="Zeitliche Zuordnung">
          <option value="0">gleiches Jahr</option>
          <option value="1">1 Jahr Verzögerung</option>
        </select></label>
    </div>
    <div class="card callout" id="roiic-urteil"></div>
    <div class="calc" id="roiic-kpis" style="margin-bottom:16px"></div>
    <div class="grid">
      <div class="card wide">
        <div class="chead"><div><h3>ROIIC im Zeitverlauf</h3>
          <div class="note">Linie: rollierend über 3 Jahre · graue Balken: einzelne Jahre (bei Extremwerten abgeschnitten) · zum Vergleich der ROIC</div></div></div>
        <div class="canvas" style="height:320px"><canvas id="c-roiic"></canvas></div>
      </div>
      <div class="card wide">
        <div class="chead"><div><h3>Jahr für Jahr</h3><div class="note">NOPAT und Invested Capital aus dem Tab Kapitalrendite (inkl. deiner Anpassungen)</div></div></div>
        <div class="table-wrap"><table id="roiic-tabelle"></table></div>
        <div class="note" id="roiic-hinweis" style="margin-top:10px;font-size:13px;color:var(--text-2)"></div>
      </div>
    </div>
  </section>

  <section id="oe" hidden>
    <div class="seg-head">
      <div><h2>Owner Earnings</h2><p>Bereinigter Nettogewinn + D&amp;A + Non-cash Charges − Maintenance Capex − Veränderung Net Working Capital · SBC wird nie hinzuaddiert</p></div>
    </div>
    <div class="banner" id="oe-banner" hidden>
      <span id="oe-banner-text"></span>
      <span class="aktionen"><button id="oe-export">Für Claude Code kopieren</button><button id="oe-reset">Alles zurücksetzen</button></span>
      <textarea class="export" id="oe-export-text" hidden readonly></textarea>
    </div>
    <section class="kpis" id="oe-kpis"></section>
    <div class="card yield" id="oe-yield">
      <div>
        <div class="label">Owner Earnings Yield</div>
        <div class="gross" id="oe-yield-wert">–</div>
        <div class="hint" id="oe-yield-hint">Ø aller Owner Earnings / Börsenwert heute</div>
      </div>
      <div class="eingabe">
        <label>Aktienkurs heute<input id="markt-kurs" type="number" step="any" min="0" placeholder="z. B. 45.20"></label>
        <label>oder Börsenwert<input id="markt-wert" type="number" step="any" min="0" placeholder="in Mio."></label>
        <label>Stand<input id="markt-datum" type="date"></label>
        <button id="markt-ok">Übernehmen</button>
        <button id="markt-reset" hidden>Wert aus Datei</button>
        <div class="rechnung" id="oe-yield-rechnung"></div>
      </div>
    </div>
    <div class="card callout" id="oe-urteil"></div>
    <div class="grid">
      <div class="card wide">
        <div class="chead"><div><h3>Owner Earnings vs. Nettogewinn</h3><div class="note">Balken: Owner Earnings · Linien: ausgewiesener und um Sondereinflüsse bereinigter Nettogewinn</div></div></div>
        <div class="canvas"><canvas id="c-oe"></canvas></div>
      </div>
      <div class="card wide">
        <div class="chead">
          <div><h3>Vom Nettogewinn zu den Owner Earnings</h3><div class="note" id="oe-calc-note"></div></div>
          <select id="oe-jahr" aria-label="Jahr wählen"></select>
        </div>
        <div class="canvas" style="height:260px"><canvas id="c-oe-bruecke"></canvas></div>
        <div class="calc" id="oe-calc" style="margin-top:14px"></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>Maintenance Capex</h3><div class="note" id="oe-mc-note">Erhaltungs-Capex je Jahr = Capex − Wachstums-Capex, mindestens D&amp;A – der Durchschnitt aller Jahre gilt für jedes Jahr</div></div>
          <label class="steuer-ctl" id="oe-leasing-l"><input type="checkbox" id="oe-leasing"> Leasing-Abschreibungen abziehen</label></div>
        <div class="canvas"><canvas id="c-mcapex"></canvas></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>Veränderung Net Working Capital</h3><div class="note">Aus der Bilanz berechnet (verwendet) vs. laut Cashflow-Rechnung – grosse Abweichung = prüfen</div></div></div>
        <div class="canvas"><canvas id="c-nwc"></canvas></div>
      </div>
      <div class="card wide">
        <div class="chead"><div><h3>Sondereinflüsse im Nettogewinn</h3>
          <div class="note">Häkchen = wird aus dem Nettogewinn herausgerechnet. Der Agent empfiehlt „nein“, wenn ein Posten wiederkehrend ist. ≈ = Steuereffekt mit normalisierter Quote geschätzt. Fehlt ein Posten, unten ergänzen.</div></div></div>
        <div class="table-wrap"><table id="oe-sonder"></table></div>
      </div>
      <div class="card wide">
        <div class="chead"><div><h3>Non-cash Charges</h3>
          <div class="note">Testfrage: Wird der Aufwand je zu einem echten Cash-Abfluss oder zu einem echten wirtschaftlichen Verlust für die Eigentümer? Nur bei „Nein“ wird er hinzuaddiert (Häkchen). D&amp;A und Sondereinflüsse stehen nicht hier, sonst würden sie doppelt gezählt. SBC ist gesperrt.</div></div></div>
        <div class="table-wrap"><table id="oe-nc"></table></div>
      </div>
      <div class="card wide">
        <div class="chead"><div><h3>Net Working Capital im gewählten Jahr</h3><div class="note" id="oe-nwc-note"></div></div></div>
        <div class="table-wrap"><table id="oe-nwc"></table></div>
      </div>
      <div class="card wide notizen" id="oe-notizen-karte" hidden>
        <div class="chead"><div><h3>Entscheidungen &amp; Auffälligkeiten</h3><div class="note">Notizen des Agenten</div></div></div>
        <div id="oe-notizen"></div>
      </div>
    </div>
  </section>

  <section id="segmente" hidden>
    <div class="seg-head">
      <div><h2>Segmente</h2><p id="seg-sub"></p></div>
    </div>
    <div class="card callout" id="seg-urteil"></div>
    <div class="grid">
      <div class="card wide">
        <div class="chead"><div><h3 id="seg-beitrag-titel">Ergebnisbeitrag je Segment</h3>
          <div class="note">Gestapelt; Segmente unter der Nulllinie ziehen das Konzernergebnis nach unten</div></div></div>
        <div class="canvas" style="height:340px"><canvas id="c-seg-beitrag"></canvas></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>Marge je Segment</h3><div class="note" id="seg-marge-note"></div></div></div>
        <div class="canvas"><canvas id="c-seg-marge"></canvas></div>
      </div>
      <div class="card">
        <div class="chead"><div><h3>Konzernmarge ohne Segment</h3><div class="note" id="seg-ohne-note"></div></div></div>
        <div class="canvas"><canvas id="c-seg-ohne"></canvas></div>
      </div>
      <div class="card wide">
        <div class="chead"><div><h3>Segmente im Überblick</h3><div class="note" id="seg-t-note"></div></div></div>
        <div class="table-wrap"><table id="seg-tabelle"></table></div>
      </div>
      <div class="card wide notizen" id="seg-notizen-karte" hidden>
        <div class="chead"><div><h3>Was das Management sagt</h3><div class="note">Notizen des Agenten aus den Berichten</div></div></div>
        <div id="seg-notizen"></div>
      </div>
    </div>
  </section>
  <footer>Quelle: eigene Auswertung der Geschäftsberichte · CAGR = durchschnittliche jährliche Wachstumsrate · Analysehilfe, keine Anlageberatung.</footer>
</div>

<script>
const D = __DATEN__;
const R = D.reihen;
const EINHEIT = (D.waehrung + " " + D.einheit).trim();
let n = 0;              // 0 = alle Jahre
const charts = {};

// ---------- Hilfen ----------
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const fmt = (v, d = 0) => v == null || isNaN(v) ? "–" :
  (Math.abs(v) < 0.5 * Math.pow(10, -d) ? 0 : v).toLocaleString("de-CH", { minimumFractionDigits: d, maximumFractionDigits: d });
const pct = (v, d = 1, sign = true) => v == null || isNaN(v) ? "–" :
  (sign && v > 0 ? "+" : "") + fmt(v, d) + " %";

function bereich() {
  const len = D.jahre.length;
  const start = n === 0 ? 0 : Math.max(0, len - n - 1);   // n Wachstumsjahre
  return { start, jahre: D.jahre.slice(start) };
}
const serie = key => R[key] ? R[key].werte.slice(bereich().start) : null;
function cagr(w) {
  if (!w) return null;
  const g = w.map((v, i) => [i, v]).filter(([, v]) => v != null);
  if (g.length < 2) return null;
  const [i0, a] = g[0], [i1, b] = g[g.length - 1];
  if (a <= 0 || b <= 0) return null;
  return (Math.pow(b / a, 1 / (i1 - i0)) - 1) * 100;
}
const yoy = w => w ? w.map((v, i) => i === 0 || v == null || w[i-1] == null || w[i-1] === 0
  ? null : (v / w[i-1] - 1) * 100 * Math.sign(w[i-1])) : null;
function gueltig(w) {
  const j = bereich().jahre, i = w.map((v, k) => v == null ? -1 : k).filter(k => k >= 0);
  if (!i.length) return null;
  return { start: w[i[0]], ende: w[i[i.length-1]], jStart: j[i[0]], jEnde: j[i[i.length-1]] };
}
const ratio = (a, b, f = 100) => a && b ? a.map((v, i) => v == null || !b[i] ? null : v / b[i] * f) : null;

// ---------- Chart-Grundeinstellungen ----------
function basis(yFmt) {
  return {
    responsive: true, maintainAspectRatio: false, animation: { duration: 250 },
    interaction: { mode: "index", intersect: false },
    plugins: {
      legend: { position: "bottom", labels: { color: css("--text-2"), boxWidth: 12, boxHeight: 12,
        usePointStyle: true, pointStyle: "rectRounded", padding: 14 } },
      tooltip: { backgroundColor: css("--surface"), titleColor: css("--text-1"), bodyColor: css("--text-1"),
        borderColor: css("--border"), borderWidth: 1, padding: 10, boxPadding: 4,
        callbacks: { label: c => ` ${c.dataset.label}: ${yFmt(c.parsed.y)}` } }
    },
    scales: {
      x: { grid: { display: false }, border: { color: css("--border") }, ticks: { color: css("--text-2") } },
      y: { grid: { color: css("--border") }, border: { display: false },
           ticks: { color: css("--text-2"), callback: v => yFmt(v) } }
    }
  };
}
function zeichne(id, cfg) {
  if (charts[id]) charts[id].destroy();
  charts[id] = new Chart(document.getElementById(id), cfg);
}
const linie = (label, data, farbe) => ({ type: "line", label, data, borderColor: farbe, backgroundColor: farbe,
  borderWidth: 2, pointRadius: 3.5, pointHoverRadius: 6, spanGaps: false, tension: 0.15 });
const balken = (label, data, farbe) => ({ type: "bar", label, data, backgroundColor: farbe,
  borderRadius: 4, borderSkipped: "start", maxBarThickness: 46, categoryPercentage: 0.7, barPercentage: 0.9 });

// ---------- Bausteine ----------
function kopf() {
  const { jahre } = bereich();
  document.getElementById("titel").innerHTML = `${D.firma} <span class="ticker">${D.ticker}</span>`;
  document.getElementById("untertitel").textContent =
    `Fundamentaldaten ${jahre[0]}–${jahre[jahre.length-1]} · ${jahre.length - 1} Wachstumsjahre · Beträge in ${EINHEIT}` +
    (typeof QD !== "undefined" && QD && PM !== "J" ? ` · Ansicht: ${PM === "T" ? "rollierend 12 Monate" : QD.art === "H" ? "Halbjahre" : "Quartale"} bis ${QD.labels[QD.labels.length - 1]}` : "");
  document.title = `${D.ticker} – Dashboard`;
}

function cagrRobust(k) {
  // CAGR mit Schutz vor sehr kleiner Basis: Liegt der Startwert bei einer Marge unter 5 % (EPS: Nettomarge),
  // wird mit 3-Jahres-Durchschnitten am Anfang und Ende gerechnet.
  const w = serie(k); if (!w) return null;
  const roh = cagr(w), jahre = bereich().jahre, u = serie("umsatz");
  const gl = w.map((v, i) => [i, v]).filter(([, v]) => v != null);
  if (gl.length < 2 || k === "umsatz" || k.startsWith("aktien")) return { g: roh, klein: false };
  const [i0, a] = gl[0], [, b] = gl[gl.length - 1];
  const basisW = k.startsWith("eps") ? serie("nettogewinn") : w;
  const marge0 = basisW && u && u[i0] ? basisW[i0] / u[i0] * 100 : null;
  const klein = a <= 0 || (marge0 != null ? marge0 < 5 : b / a > 10);
  if (!klein) return { g: roh, klein: false };
  if (gl.length < 6) return { g: null, klein: true, roh, marge0, hinweis: "Startwert sehr klein – zu wenige Jahre für einen geglätteten Wert" };
  const A = gl.slice(0, 3), B = gl.slice(-3);
  const ma = A.reduce((s, [, v]) => s + v, 0) / 3, mb = B.reduce((s, [, v]) => s + v, 0) / 3;
  const n = jahre[B[1][0]] - jahre[A[1][0]];
  if (!(ma > 0 && mb > 0 && n > 0)) return { g: null, klein: true, roh, marge0, hinweis: "Startwerte nicht positiv" };
  return { g: (Math.pow(mb / ma, 1 / n) - 1) * 100, klein: true, roh, marge0,
    hinweis: `geglättet: Ø ${jahre[A[0][0]]}–${jahre[A[2][0]]} vs. Ø ${jahre[B[0][0]]}–${jahre[B[2][0]]}` };
}
function kpis() {
  const kacheln = [
    ["umsatz", "Umsatz"], ["operatives_ergebnis", "EBIT"], ["nettogewinn", "Nettogewinn"],
    ["free_cashflow", "Free Cashflow"], ["eps_verwaessert", "Gewinn je Aktie"]
  ].filter(([k]) => R[k]).map(([k, t]) => {
    const w = serie(k), c = cagrRobust(k), d = k.startsWith("eps") ? 2 : 0;
    return `<div class="card kpi"><div class="label">${t} · CAGR${c && c.klein ? " (geglättet)" : ""}</div>
      <div class="value">${pct(c ? c.g : null)}</div>
      <div class="hint">${fmt(w[0], d)} → ${fmt(w[w.length-1], d)}${c && c.klein ? `<br><span class="neg">⚠ sehr kleine Basis${c.marge0 != null ? ` (Marge ${fmt(c.marge0, 1)} %)` : ""} – ungeglättet ${pct(c.roh)}</span>` : ""}</div></div>`;
  });
  for (const [k, t] of [["bruttogewinn", "Gross Margin (Bruttomarge)"],
                        ["operatives_ergebnis", "Operating Margin (EBIT-Marge)"]]) {
    const m = ratio(serie(k), serie("umsatz"));
    if (!m) continue;
    const g = gueltig(m);
    if (!g) continue;
    const d = g.ende - g.start;
    kacheln.push(`<div class="card kpi"><div class="label">${t} ${g.jEnde}</div>
      <div class="value">${pct(g.ende, 1, false)}</div>
      <div class="hint">${d >= 0 ? "▲" : "▼"} ${fmt(Math.abs(d), 1)} Prozentpunkte seit ${g.jStart}</div></div>`);
  }
  document.getElementById("kpis").innerHTML = kacheln.join("");
}

function urteil() {
  const cu = cagrRobust("umsatz"), ce = cagrRobust("operatives_ergebnis");
  let gu = cu ? cu.g : null, ge = ce ? ce.g : null;
  if (ce && ce.klein && ce.g != null) {   // beide auf dieselbe geglättete Basis stellen
    const w = serie("umsatz"), J = bereich().jahre, gl = w.map((v, i) => [i, v]).filter(([, v]) => v != null);
    if (gl.length >= 6) { const A = gl.slice(0, 3), B = gl.slice(-3); gu = (Math.pow(B.reduce((s, [, v]) => s + v, 0) / A.reduce((s, [, v]) => s + v, 0), 1 / (J[B[1][0]] - J[A[1][0]])) - 1) * 100; }
  }
  let cls = "na", label = "NICHT BERECHENBAR", h = "Umsatz vs. operatives Ergebnis",
      t = "Für den Vergleich braucht es positive Werte für Umsatz und EBIT am Anfang und Ende des Zeitraums.";
  if (gu != null && ge != null) {
    h = `Umsatz-CAGR ${pct(gu)} ${gu <= ge ? "≤" : ">"} EBIT-CAGR ${pct(ge)}`;
    if (gu <= ge) {
      cls = "good"; label = "✓ GUTES ZEICHEN";
      t = "Das operative Ergebnis wächst mindestens so schnell wie der Umsatz. Die Margen sind gestiegen bzw. die Kosten konnten im Verhältnis gesenkt werden – Hinweis auf Skaleneffekte und Preissetzungsmacht.";
    } else {
      cls = "bad"; label = "! WARNSIGNAL";
      t = "Der Umsatz wächst schneller als das operative Ergebnis. Die Kosten sind stärker gestiegen bzw. die Margen gesunken – möglicher Hinweis auf fehlende Preissetzungsmacht.";
    }
  }
  if (ce && ce.klein) {
    h += " (geglättet)";
    t += ` <b>Achtung:</b> Das EBIT startete von einer sehr kleinen Basis${ce.marge0 != null ? ` (EBIT-Marge ${fmt(ce.marge0, 1)} %)` : ""} – der einfache CAGR (${pct(ce.roh)}) ist dadurch stark überzeichnet. Verglichen werden deshalb 3-Jahres-Durchschnitte (${ce.hinweis.replace("geglättet: ", "")}). Aussagekräftiger ist hier der Margenverlauf.`;
    if (cls === "good") label = "✓ GUTES ZEICHEN – BASIS KLEIN";
  }
  document.getElementById("urteil").innerHTML =
    `<span class="badge ${cls}">${label}</span><div><h2>${h}</h2><p>${t}</p></div>`;
}

function kennzahlChart() {
  const key = document.getElementById("kennzahl").value;
  const w = serie(key), g = yoy(w), eps = key.startsWith("eps"), aktien = key.startsWith("aktien");
  const einheit = eps ? `${D.waehrung} pro Aktie` : aktien ? "Mio. Stück" : EINHEIT;
  const yFmt = v => fmt(v, eps ? 2 : 0);
  document.getElementById("k-titel").textContent = R[key].name;
  const c = cagr(w);
  document.getElementById("k-note").textContent = `${einheit} · CAGR ${pct(c)}`;
  const cfg = { type: "bar", data: { labels: bereich().jahre, datasets: [balken(R[key].name, w, css("--s1"))] },
    options: basis(yFmt) };
  cfg.options.plugins.legend.display = false;
  cfg.options.plugins.tooltip.callbacks.label = ctx =>
    ` ${yFmt(ctx.parsed.y)} ${einheit}` + (g[ctx.dataIndex] != null ? `   (${pct(g[ctx.dataIndex])} zum Vorjahr)` : "");
  zeichne("c-kennzahl", cfg);
}

function yoyChart() {
  const lab = bereich().jahre.slice(1);
  const ds = [];
  if (R.umsatz) ds.push(balken("Umsatz", yoy(serie("umsatz")).slice(1), css("--s1")));
  if (R.operatives_ergebnis) ds.push(balken("EBIT", yoy(serie("operatives_ergebnis")).slice(1), css("--s2")));
  zeichne("c-yoy", { type: "bar", data: { labels: lab, datasets: ds }, options: basis(v => pct(v, 0)) });
  charts["c-yoy"].options.plugins.tooltip.callbacks.label = c => ` ${c.dataset.label}: ${pct(c.parsed.y)}`;
}

function margenChart() {
  const u = serie("umsatz");
  const ds = [["bruttogewinn", "Bruttomarge", "--s1"], ["operatives_ergebnis", "EBIT-Marge", "--s2"],
              ["nettogewinn", "Nettomarge", "--s3"], ["free_cashflow", "FCF-Marge", "--s4"]]
    .filter(([k]) => R[k]).map(([k, l, f]) => linie(l, ratio(serie(k), u), css(f)));
  zeichne("c-margen", { type: "line", data: { labels: bereich().jahre, datasets: ds },
    options: basis(v => pct(v, 1, false)) });
}

// --- Gewinnqualität: FCF vs. Nettogewinn
const BAND = [80, 120];
function fcfVsNi(p = "") {
  const karte = document.getElementById(p + "fcfni");
  if (!R.free_cashflow || !R.nettogewinn) { karte.hidden = true; return; }
  karte.hidden = false;
  const { jahre } = bereich();
  const fcf = serie("free_cashflow"), ni = serie("nettogewinn");
  const beide = jahre.map((j, i) => i).filter(i => fcf[i] != null && ni[i] != null);
  const quote = jahre.map((j, i) => fcf[i] != null && ni[i] != null && ni[i] > 0 ? fcf[i] / ni[i] * 100 : null);
  const qJ = beide.filter(i => quote[i] != null);
  const sF = beide.reduce((a, i) => a + fcf[i], 0), sN = beide.reduce((a, i) => a + ni[i], 0);
  const sQ = beide.length && sN > 0 ? sF / sN * 100 : null;
  const nIm = qJ.filter(i => quote[i] >= BAND[0] && quote[i] <= BAND[1]).length;
  const nUnter = qJ.filter(i => quote[i] < BAND[0]).length;
  const nUeber = qJ.filter(i => quote[i] > BAND[1]).length;
  const nVerlust = beide.length - qJ.length;
  const zwei3 = qJ.length * 2 / 3;

  let cls, lab, satz;
  if (sQ == null || !qJ.length) {
    [cls, lab, satz] = ["na", "NICHT BERECHENBAR", "Zu wenige Jahre mit positivem Nettogewinn im gewählten Zeitraum."];
  } else if (sQ >= BAND[0] && sQ <= BAND[1] && nIm >= zwei3) {
    [cls, lab, satz] = ["good", "✓ GEWINNE SIND ECHT", "Free Cashflow und Nettogewinn liegen in der Summe und in den meisten Jahren nahe beieinander – die Gewinne kommen als Geld in die Kasse. Sehr gutes Zeichen."];
  } else if (sQ < BAND[0] && nUnter >= zwei3) {
    [cls, lab, satz] = ["bad", "▼ KAPITALINTENSIV", "Der Free Cashflow liegt dauerhaft unter dem Nettogewinn: Ein grosser Teil des Gewinns muss wieder in Anlagen oder Working Capital investiert werden und steht den Eigentümern nicht frei zur Verfügung."];
  } else if (sQ > BAND[1] && nUeber >= zwei3) {
    [cls, lab, satz] = ["good", "▲ FCF DAUERHAFT ÜBER NETTOGEWINN", "Meist positiv, z. B. bei hohen Abschreibungen ohne gleich hohe Investitionen. Prüfen, ob das Unternehmen zu wenig investiert und damit seine Substanz verzehrt."];
  } else {
    [cls, lab, satz] = ["warn", "! GEMISCHT", "Kein einheitliches Bild: Die Jahre schwanken stark oder Summe und Einzeljahre zeigen in verschiedene Richtungen. Einzelne Jahre genauer anschauen (Working Capital, grosse Investitionen, Sondereffekte)."];
  }
  const j0 = beide.length ? jahre[beide[0]] : "", j1 = beide.length ? jahre[beide[beide.length - 1]] : "";
  document.getElementById(p + "fcfni-urteil").innerHTML = `<span class="badge ${cls}">${lab}</span><div>
    <h3>${sQ == null ? "Summe nicht berechenbar" : `Summe FCF = ${fmt(sQ, 0)} % der Summe Nettogewinn (${j0}–${j1})`}</h3><p>${satz}</p></div>`;

  const z = (t, w, s) => `<div class="zeile">${t}<b>${w}</b>${s ? `<span style="font-size:12px;color:var(--text-3)">${s}</span>` : ""}</div>`;
  document.getElementById(p + "fcfni-kpis").innerHTML =
    z("Summe Free Cashflow", fmt(sF), `${beide.length} Jahre · ${EINHEIT}`) +
    z("Summe Nettogewinn", fmt(sN), `${beide.length} Jahre · ${EINHEIT}`) +
    z("FCF ≈ Nettogewinn (80–120 %)", `${nIm} von ${qJ.length} Jahren`, "") +
    z("FCF unter / über Nettogewinn", `${nUnter} / ${nUeber} Jahre`, nVerlust ? `${nVerlust} Verlustjahr${nVerlust > 1 ? "e" : ""} nicht bewertet` : "");

  const cf = basis(v => fmt(v, 0));
  cf.plugins.tooltip.callbacks.afterBody = it => { const q = quote[it[0].dataIndex];
    return q == null ? (ni[it[0].dataIndex] != null && ni[it[0].dataIndex] <= 0 ? "\nVerlustjahr – keine Quote" : "") : `\nFCF = ${fmt(q, 0)} % des Nettogewinns`; };
  zeichne("c-" + p + "fcfni", { type: "bar", data: { labels: jahre, datasets: [
    balken("Free Cashflow", fcf, css("--s1")), balken("Nettogewinn", ni, css("--s2"))
  ] }, options: cf });

  document.getElementById(p + "fcfni-jahre").innerHTML = beide.map(i => {
    const q = quote[i];
    if (q == null) return `<span><b>${jahre[i]}</b>Verlust</span>`;
    const k = q < BAND[0] ? "unter" : q > BAND[1] ? "ueber" : "im";
    return `<span class="${k}" title="FCF ${fmt(fcf[i])} / Nettogewinn ${fmt(ni[i])}"><b>${jahre[i]}</b>${fmt(q, 0)} % ${k === "im" ? "✓" : k === "unter" ? "▼" : "▲"}</span>`;
  }).join("");
}

function gmChart() {
  const u = serie("umsatz");
  const reihen = [["bruttogewinn", "Gross Margin (Bruttomarge)", "--s1"],
                  ["operatives_ergebnis", "Operating Margin (EBIT-Marge)", "--s2"]]
    .filter(([k]) => R[k]).map(([k, l, f]) => [l, ratio(serie(k), u), f]);
  const ds = reihen.map(([l, w, f]) => linie(l, w, css(f)));
  const cfg = { type: "line", data: { labels: bereich().jahre, datasets: ds }, options: basis(v => pct(v, 1, false)) };
  cfg.options.plugins.tooltip.callbacks.label = c => {
    const w = c.dataset.data, i = c.dataIndex, v = w[i], vor = i > 0 ? w[i-1] : null;
    const d = v != null && vor != null ? `   (${v - vor >= 0 ? "+" : ""}${fmt(v - vor, 1)} Pp. zum Vorjahr)` : "";
    return ` ${c.dataset.label}: ${pct(v, 1, false)}${d}`;
  };
  zeichne("c-gm", cfg);
  const fehlt = reihen.length < 2 ? " · Bruttogewinn fehlt in den Daten" :
    reihen[0][1].some(v => v == null) ? " · Lücke = Wert nicht im Bericht" : "";
  document.getElementById("gm-note").textContent =
    "Bruttomarge und operative Marge (EBIT) in % vom Umsatz · Tooltip zeigt Veränderung in Prozentpunkten" + fehlt;
}

function indexChart() {
  const j = bereich().jahre;
  document.getElementById("idx-note").textContent = `Index, ${j[0]} = 100`;
  const ds = [["umsatz", "Umsatz", "--s1"], ["operatives_ergebnis", "EBIT", "--s2"],
              ["nettogewinn", "Nettogewinn", "--s3"], ["free_cashflow", "Free Cashflow", "--s4"]]
    .filter(([k]) => R[k] && serie(k)[0] > 0)
    .map(([k, l, f]) => { const w = serie(k); return linie(l, w.map(v => v == null ? null : v / w[0] * 100), css(f)); });
  zeichne("c-index", { type: "line", data: { labels: j, datasets: ds }, options: basis(v => fmt(v, 0)) });
}

function qualitaetChart() {
  const ds = [];
  if (R.nettogewinn && R.eigenkapital) ds.push(linie("Eigenkapitalrendite (ROE)", ratio(serie("nettogewinn"), serie("eigenkapital")), css("--s1")));
  if (R.free_cashflow && R.nettogewinn) ds.push(linie("FCF / Nettogewinn", ratio(serie("free_cashflow"), serie("nettogewinn")), css("--s2")));
  zeichne("c-qualitaet", { type: "line", data: { labels: bereich().jahre, datasets: ds },
    options: basis(v => pct(v, 0, false)) });
}

function tabelle() {
  const { start, jahre } = bereich();
  document.getElementById("t-note").textContent = `Beträge in ${EINHEIT} · kleine Zahl = Veränderung zum Vorjahr`;
  let h = "<thead><tr><th>Kennzahl</th>" + jahre.map(j => `<th>${j}</th>`).join("") + "</tr></thead><tbody>";
  for (const [k, r] of Object.entries(R)) {
    const w = serie(k), g = yoy(w), d = k.startsWith("eps") ? 2 : 0;
    h += `<tr><td>${r.name}</td>` + w.map((v, i) =>
      `<td class="${v != null && v < 0 ? "neg" : ""}">${fmt(v, d)}${g[i] != null ? `<span class="yoy">${pct(g[i], 1)}</span>` : ""}</td>`).join("") + "</tr>";
  }
  const u = serie("umsatz");
  for (const [k, name] of [["bruttogewinn", "Gross Margin %"], ["operatives_ergebnis", "Operating Margin %"]]) {
    if (!R[k] || !u) continue;
    const m = ratio(serie(k), u);
    h += `<tr><td><strong>${name}</strong></td>` + m.map((v, i) => {
      const d = i > 0 && v != null && m[i-1] != null ? v - m[i-1] : null;
      return `<td class="${v != null && v < 0 ? "neg" : ""}"><strong>${pct(v, 1, false)}</strong>${d != null ? `<span class="yoy">${d >= 0 ? "+" : ""}${fmt(d, 1)} Pp.</span>` : ""}</td>`;
    }).join("") + "</tr>";
  }
  if (D.quellen.length) h += `<tr class="quelle"><td>Quelle</td>` + D.quellen.slice(start).map(q => `<td style="font-size:11px;color:var(--text-3)">${q}</td>`).join("") + "</tr>";
  document.getElementById("tabelle").innerHTML = h + "</tbody>";
}


// ---------- Segmente ----------
const S = D.segmente;
const SEG_FARBEN = ["--s1", "--s2", "--s3", "--s4", "--s5", "--s6", "--s7", "--s8"];
function segFarbe(i, art) { return art === "sonstige" ? css("--s-grau") : css(SEG_FARBEN[i % SEG_FARBEN.length]); }
const esc = t => String(t).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function segBewertung() {
  const { start, jahre } = bereich();
  const ku = R.umsatz ? serie("umsatz") : null;
  const ke = R.operatives_ergebnis ? serie("operatives_ergebnis") : null;
  const liste = S.liste.map((sg, i) => {
    const u = sg.umsatz.slice(start), e = sg.ergebnis.slice(start);
    const m = ratio(e, u);
    const g = m ? gueltig(m) : null;
    let iL = -1; for (let k = e.length - 1; k >= 0; k--) if (e[k] != null && u[k] != null) { iL = k; break; }
    // Konzernsummen im letzten Jahr (aus Hauptdaten, sonst Summe der Segmente)
    const summe = (arr, k) => S.liste.reduce((a, x) => a + (x[arr].slice(start)[k] || 0), 0);
    const kU = iL >= 0 ? (ku && ku[iL] != null ? ku[iL] : summe("umsatz", iL)) : null;
    const kE = iL >= 0 ? (ke && ke[iL] != null ? ke[iL] : summe("ergebnis", iL)) : null;
    const kM = kU ? kE / kU * 100 : null;
    const ohne = iL >= 0 && kU - u[iL] > 0 ? (kE - e[iL]) / (kU - u[iL]) * 100 : null;
    const flags = [];
    if (sg.art === "segment" && iL >= 0) {
      if (e[iL] < 0) flags.push("Verlust");
      if (kM != null && m[iL] < kM) flags.push("unter Konzernmarge");
      if (g && g.ende - g.start <= -2) flags.push(`Marge −${fmt(g.start - g.ende, 1)} Pp.`);
      const eg = gueltig(e);
      if (eg && eg.jStart !== eg.jEnde && eg.ende < eg.start) flags.push("Ergebnis rückläufig");
    }
    let status = "na";
    if (sg.art === "segment" && iL >= 0) {
      const schwer = flags.includes("Verlust") ||
        (flags.includes("unter Konzernmarge") && flags.some(f => f.startsWith("Marge") || f === "Ergebnis rückläufig"));
      status = schwer ? "bad" : flags.length ? "warn" : "good";
    }
    return { ...sg, i, u, e, m, g, iL, jahr: iL >= 0 ? jahre[iL] : null, kM, ohne, flags, status,
             anteil: iL >= 0 && kU ? u[iL] / kU * 100 : null, cagrU: cagr(u), cagrE: cagr(e) };
  });
  return liste;
}

function segmente() {
  if (!S || !S.liste.length) return;
  document.getElementById("segmente").hidden = false;
  const { jahre } = bereich();
  const B = segBewertung();
  const EN = S.ergebnis_name;
  const echte = B.filter(b => b.art === "segment");
  document.getElementById("seg-sub").textContent =
    `${echte.length} Segmente · Ergebnisgrösse: ${EN} · Beträge in ${EINHEIT}`;
  document.getElementById("seg-beitrag-titel").textContent = `${EN} je Segment`;

  // --- Kernaussage
  const belastend = echte.filter(b => b.status === "bad").sort((a, b) => (b.ohne ?? 0) - (a.ohne ?? 0));
  const beobachten = echte.filter(b => b.status === "warn");
  let h;
  if (belastend.length) {
    const x = belastend[0];
    h = `<span class="badge bad">▼ BELASTET</span><div><h3>${belastend.map(b => esc(b.name)).join(", ")} ${belastend.length > 1 ? "ziehen" : "zieht"} das Konzernergebnis nach unten</h3>
      <p>${esc(x.name)} ${x.jahr}: ${EN} ${fmt(x.e[x.iL])}, Marge ${pct(x.m[x.iL], 1, false)} (Konzern ${pct(x.kM, 1, false)}).
      Ohne dieses Segment läge die Konzernmarge bei <strong>${pct(x.ohne, 1, false)}</strong> statt ${pct(x.kM, 1, false)}.</p></div>`;
  } else if (beobachten.length) {
    h = `<span class="badge warn">! BEOBACHTEN</span><div><h3>Kein Segment im Verlust, aber Schwächen bei ${beobachten.map(b => esc(b.name)).join(", ")}</h3>
      <p>${beobachten.map(b => `${esc(b.name)}: ${b.flags.join(", ")}`).join(" · ")}</p></div>`;
  } else {
    h = `<span class="badge good">✓ SOLIDE</span><div><h3>Alle Segmente entwickeln sich im gewählten Zeitraum ordentlich</h3>
      <p>Kein Segment mit Verlust, sinkender Marge oder rückläufigem Ergebnis.</p></div>`;
  }
  document.getElementById("seg-urteil").innerHTML = h;

  // --- Gestapelter Ergebnisbeitrag + Konzernlinie
  const ds = B.map(b => ({ type: "bar", label: b.name, data: b.e, backgroundColor: segFarbe(b.i, b.art),
    stack: "s", borderRadius: 2, borderColor: css("--surface"), borderWidth: 1, maxBarThickness: 56 }));
  if (R.operatives_ergebnis) ds.push({ ...linie("Konzern-EBIT (berichtet)", serie("operatives_ergebnis"), css("--text-1")),
    order: -1, borderDash: [5, 4], pointRadius: 3 });
  const cb = basis(v => fmt(v, 0));
  cb.scales.x.stacked = true; cb.scales.y.stacked = true;
  zeichne("c-seg-beitrag", { type: "bar", data: { labels: jahre, datasets: ds }, options: cb });

  // --- Marge je Segment (nur echte Segmente) + Konzern
  const dm = echte.map(b => linie(b.name, b.m, segFarbe(b.i, b.art)));
  if (R.operatives_ergebnis && R.umsatz) dm.push({ ...linie("Konzern", ratio(serie("operatives_ergebnis"), serie("umsatz")), css("--text-1")), borderDash: [5, 4] });
  zeichne("c-seg-marge", { type: "line", data: { labels: jahre, datasets: dm }, options: basis(v => pct(v, 0, false)) });
  document.getElementById("seg-marge-note").textContent = `${EN} in % vom Segmentumsatz`;

  // --- Konzernmarge ohne Segment (letztes Jahr)
  const mitOhne = echte.filter(b => b.ohne != null);
  const kM = mitOhne.length ? mitOhne[0].kM : null;
  const co = basis(v => pct(v, 1, false));
  co.indexAxis = "y";
  co.scales = { x: { ...co.scales.y, ticks: { ...co.scales.y.ticks } }, y: { ...co.scales.x } };
  co.plugins.legend.display = false;
  co.plugins.tooltip.callbacks.label = c => ` Konzernmarge ohne ${c.label}: ${pct(c.parsed.x, 1, false)}  (mit: ${pct(kM, 1, false)})`;
  zeichne("c-seg-ohne", { type: "bar", data: { labels: mitOhne.map(b => b.name),
    datasets: [{ label: "ohne Segment", data: mitOhne.map(b => b.ohne),
      backgroundColor: mitOhne.map(b => b.ohne > kM ? css("--bad") : css("--s1")), borderRadius: 4, maxBarThickness: 26 }] },
    options: co, plugins: [{ id: "konzernlinie", afterDatasetsDraw(ch) {
      if (kM == null) return; const x = ch.scales.x.getPixelForValue(kM), a = ch.chartArea, c = ch.ctx;
      c.save(); c.strokeStyle = css("--text-1"); c.setLineDash([5, 4]); c.beginPath(); c.moveTo(x, a.top); c.lineTo(x, a.bottom); c.stroke(); c.restore(); } }] });
  document.getElementById("seg-ohne-note").textContent = kM == null ? "" :
    `${mitOhne[0].jahr} · gestrichelt = tatsächliche Konzernmarge ${pct(kM, 1, false)} · rote Balken: Marge wäre ohne das Segment höher`;

  // --- Tabelle
  const badge = b => b.status === "bad" ? '<span class="badge bad">▼ Belastet</span>' :
    b.status === "warn" ? '<span class="badge warn">! Beobachten</span>' :
    b.status === "good" ? '<span class="badge good">✓ Stark</span>' : '<span class="badge na">–</span>';
  let t = `<thead><tr><th>Segment</th><th>Status</th><th>Umsatz</th><th>Anteil</th><th>${esc(EN)}</th><th>Marge</th>
    <th>Marge Δ</th><th>Umsatz-CAGR</th><th>Ergebnis-CAGR</th><th>Konzernmarge ohne</th><th style="text-align:left">Auffälligkeiten</th></tr></thead><tbody>`;
  for (const b of B) {
    const L = b.iL;
    t += `<tr><td><span class="swatch" style="background:${segFarbe(b.i, b.art)}"></span>${esc(b.name)}</td><td>${badge(b)}</td>
      <td>${L >= 0 ? fmt(b.u[L]) : "–"}</td><td>${pct(b.anteil, 0, false)}</td>
      <td class="${L >= 0 && b.e[L] < 0 ? "neg" : ""}">${L >= 0 ? fmt(b.e[L]) : "–"}</td>
      <td class="${L >= 0 && b.m[L] < 0 ? "neg" : ""}">${L >= 0 ? pct(b.m[L], 1, false) : "–"}</td>
      <td>${b.g && b.g.jStart !== b.g.jEnde ? (b.g.ende - b.g.start >= 0 ? "+" : "") + fmt(b.g.ende - b.g.start, 1) + " Pp." : "–"}</td>
      <td>${pct(b.cagrU)}</td><td>${pct(b.cagrE)}</td>
      <td>${b.art === "segment" ? pct(b.ohne, 1, false) : "–"}</td>
      <td class="links">${b.art === "sonstige" ? "Konzernkosten / Überleitung" : b.flags.join(", ") || "–"}</td></tr>`;
  }
  document.getElementById("seg-tabelle").innerHTML = t + "</tbody>";
  const jj = B.find(b => b.jahr) ? B.find(b => b.jahr).jahr : "";
  document.getElementById("seg-t-note").textContent =
    `Werte ${jj} · Δ und CAGR über den gewählten Zeitraum · „Belastet“ = Verlust oder Marge unter Konzern und sinkend`;

  // --- Notizen (einfaches Markdown: ## Titel, - Punkte)
  if (S.notizen && S.notizen.trim()) {
    let html = "", liste = false;
    for (const z of S.notizen.split(/\r?\n/)) {
      const r = z.trim();
      if (/^#{1,3}\s/.test(r)) { if (liste) { html += "</ul>"; liste = false; } if (!/^#\s/.test(r)) html += `<h4>${esc(r.replace(/^#+\s*/, ""))}</h4>`; }
      else if (/^[-*]\s/.test(r)) { if (!liste) { html += "<ul>"; liste = true; } html += `<li>${esc(r.slice(2)).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")}</li>`; }
      else if (r) { if (liste) { html += "</ul>"; liste = false; } html += `<p style="margin:4px 0;color:var(--text-2);font-size:14px">${esc(r)}</p>`; }
    }
    if (liste) html += "</ul>";
    document.getElementById("seg-notizen").innerHTML = html;
    document.getElementById("seg-notizen-karte").hidden = false;
  }
}

// ---------- ROIC ----------
const RO = D.roic;
const ROKEY = "roic-anpassungen-" + D.ticker;
let ANP = ladeAnp();      // Anpassungen der Nutzerin, im Browser gespeichert
let ROR = null;           // letzte Rechnung

function ladeAnp() {
  const leer = { klasse: {}, neu: [], steuer: RO ? { ...RO.steuer_standard } : {} };
  try {
    const x = JSON.parse(localStorage.getItem(ROKEY));
    if (x) return { klasse: x.klasse || {}, neu: x.neu || [], steuer: { ...leer.steuer, ...(x.steuer || {}) } };
  } catch (e) {}
  return leer;
}
function speichereAnp() { try { localStorage.setItem(ROKEY, JSON.stringify(ANP)); } catch (e) {} }

function mdListe(text) {
  let html = "", liste = false;
  for (const z of text.split(/\r?\n/)) {
    const r = z.trim();
    if (/^#{1,3}\s/.test(r)) { if (liste) { html += "</ul>"; liste = false; } if (!/^#\s/.test(r)) html += `<h4>${esc(r.replace(/^#+\s*/, ""))}</h4>`; }
    else if (/^[-*]\s/.test(r)) { if (!liste) { html += "<ul>"; liste = true; } html += `<li>${esc(r.slice(2)).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")}</li>`; }
    else if (r) { if (liste) { html += "</ul>"; liste = false; } html += `<p style="margin:4px 0;color:var(--text-2);font-size:14px">${esc(r)}</p>`; }
  }
  return html + (liste ? "</ul>" : "");
}
const median = w => { const a = w.filter(v => v != null).sort((x, y) => x - y); if (!a.length) return null;
  const m = Math.floor(a.length / 2); return a.length % 2 ? a[m] : (a[m - 1] + a[m]) / 2; };
const istOp = k => k === "operativ" || k === "operativ_goodwill";
const posKey = p => p.seite + "|" + p.position;

// --- Steuerquote: gleiche Regeln wie scripts/roic.py
function steuerquoten() {
  const st = RO.steuern, cfg = ANP.steuer, std = RO.steuer_standard;
  const [lo, hi] = std.plausibel;
  const eff = D.jahre.map((j, i) => { const e = st.ebt[i], t = st.tax[i]; return e != null && e > 0 && t != null ? t / e * 100 : null; });
  const plaus = eff.filter(q => q != null && q >= lo && q <= hi);
  const med = median(plaus);
  const mad = med == null ? null : median(plaus.map(q => Math.abs(q - med)));
  const erw = median(st.erwartet);
  let normal, art;
  if (plaus.length >= 3) { normal = med; art = "Median der effektiven Quoten"; }
  else if (erw != null) { normal = erw; art = "erwarteter Konzernsteuersatz"; }
  else if (med != null) { normal = med; art = "Median (wenige Jahre)"; }
  else { normal = std.standard_quote; art = "Standardwert"; }
  const grenze = Math.max(+cfg.schwelle || std.schwelle, std.mad_faktor * 1.4826 * (mad || 0));
  const jahre = eff.map((q, i) => {
    const ebt = st.ebt[i];
    let satz, grund;
    if (cfg.modus === "fest") { satz = +cfg.satz; grund = "fester Satz"; }
    else if (cfg.modus === "normal") { satz = normal; grund = "normalisiert"; }
    else if (q == null) { satz = normal; grund = ebt != null && ebt <= 0 ? "Verlust vor Steuern → normalisiert" : "keine Steuerdaten → normalisiert"; }
    else if (cfg.modus === "effektiv") { satz = q; grund = "effektiv"; }
    else if (q < lo || q > hi || (med != null && Math.abs(q - med) > grenze)) {
      satz = normal; grund = `Ausreisser (${fmt(q, 1)} % vs. Median ${fmt(med, 1)} %) → normalisiert`; }
    else { satz = q; grund = "effektiv"; }
    return { eff: q, satz, grund, ausreisser: grund.startsWith("Ausreisser") };
  });
  return { jahre, normal, art, med, grenze };
}

// --- Positionen eines Jahres inkl. Anpassungen
function positionenJahr(j) {
  const orig = (RO.positionen[String(j)] || []).map(p => {
    const k = ANP.klasse[posKey(p)];
    const klasse = k == null ? p.klasse : (k === "operativ" && p.klasse === "operativ_goodwill" ? "operativ_goodwill" : k);
    return { ...p, original: p.klasse, klasse, geaendert: k != null };
  });
  const neu = ANP.neu.filter(n => n.jahr === j).map(n => ({ seite: n.seite, position: n.position, betrag: n.betrag,
    klasse: "operativ", original: null, sicherheit: "manuell", begruendung: "Von dir ergänzt", quelle: "", manuell: true, id: n.id }));
  return orig.concat(neu);
}

// --- Komplette Rechnung über alle Jahre
function roicRechnung() {
  const sq = steuerquoten();
  const ebit = R.operatives_ergebnis ? R.operatives_ergebnis.werte : D.jahre.map(() => null);
  const keys = ["oa", "gw", "ol", "ic", "basis", "nopat", "roic", "roic_gw", "summeA", "summeP", "unsicher", "satz", "eff"];
  const o = Object.fromEntries(keys.map(k => [k, []]));
  o.hinweise = []; o.grund = [];
  const icJahr = {};
  D.jahre.forEach((j, i) => {
    const pos = positionenJahr(j);
    if (!pos.length) { keys.forEach(k => o[k].push(null)); o.hinweise.push(""); o.grund.push(""); return; }
    const sum = f => pos.filter(f).reduce((a, p) => a + p.betrag, 0);
    const oa = sum(p => p.seite === "aktiv" && istOp(p.klasse));
    const gw = sum(p => p.seite === "aktiv" && p.klasse === "operativ_goodwill");
    const ol = sum(p => p.seite === "passiv" && istOp(p.klasse));
    const ic = oa - ol;
    const sA = sum(p => p.seite === "aktiv"), sP = sum(p => p.seite === "passiv");
    const fl = [];
    const diff = sA ? (sA - sP) / sA * 100 : null;
    if (diff != null && Math.abs(diff) > RO.toleranz) fl.push(`Bilanz geht nicht auf (${pct(diff, 1)})`);
    let basis, basisGw;
    if (icJahr[j - 1]) { basis = (ic + icJahr[j - 1][0]) / 2; basisGw = (ic - gw + icJahr[j - 1][1]) / 2; }
    else { basis = ic; basisGw = ic - gw; fl.push("IC zum Stichtag (kein Vorjahr)"); }
    icJahr[j] = [ic, ic - gw];
    const q = sq.jahre[i];
    if (q.grund !== "effektiv") fl.push("Steuerquote: " + q.grund);
    const e = ebit[i];
    const nopat = e == null ? null : e * (1 - q.satz / 100);
    if (e == null) fl.push("EBIT fehlt");
    if (basis <= 0) fl.push("Invested Capital ≤ 0, ROIC nicht sinnvoll");
    const rend = n => nopat == null || n <= 0 ? null : nopat / n * 100;
    const uns = sum(p => istOp(p.klasse) && p.sicherheit === "niedrig");
    [["oa", oa], ["gw", gw], ["ol", ol], ["ic", ic], ["basis", basis], ["nopat", nopat], ["roic", rend(basis)],
     ["roic_gw", rend(basisGw)], ["summeA", sA], ["summeP", sP], ["unsicher", ic > 0 ? uns / ic * 100 : null],
     ["satz", q.satz], ["eff", q.eff]].forEach(([k, v]) => o[k].push(v));
    o.hinweise.push(fl.join("; ")); o.grund.push(q.grund);
  });
  o.steuer = sq;
  return o;
}

function anzahlAnpassungen() { return Object.keys(ANP.klasse).length + ANP.neu.length +
  (ANP.steuer.modus !== RO.steuer_standard.modus || +ANP.steuer.schwelle !== RO.steuer_standard.schwelle ? 1 : 0); }

function roic() {
  if (!RO) return;
  document.getElementById("roic").hidden = false;
  ROR = roicRechnung();
  const { start, jahre } = bereich();
  const cut = k => ROR[k].slice(start);
  const r = cut("roic"), rg = cut("roic_gw"), H = RO.huerde;
  const g = gueltig(r), gg = gueltig(rg);
  const werte = r.filter(v => v != null);
  const schnitt = werte.length ? werte.reduce((a, b) => a + b, 0) / werte.length : null;
  const ic = gueltig(cut("ic"));

  // --- Banner bei Anpassungen
  const n = anzahlAnpassungen();
  document.getElementById("roic-banner").hidden = n === 0;
  document.getElementById("roic-banner-text").textContent =
    `Du hast ${n} Anpassung${n === 1 ? "" : "en"} vorgenommen – der ROIC weicht von der Rechnung des Agenten ab. Gespeichert in diesem Browser.`;

  // --- Kacheln
  const k = [];
  if (g) k.push(`<div class="card kpi"><div class="label">ROIC ${g.jEnde}</div><div class="value">${pct(g.ende, 1, false)}</div>
    <div class="hint">${g.jStart !== g.jEnde ? (g.ende - g.start >= 0 ? "▲ " : "▼ ") + fmt(Math.abs(g.ende - g.start), 1) + " Pp. seit " + g.jStart : "ein Jahr Daten"}</div></div>`);
  if (gg) k.push(`<div class="card kpi"><div class="label">ROIC ohne Goodwill ${gg.jEnde}</div><div class="value">${pct(gg.ende, 1, false)}</div>
    <div class="hint">Rendite auf das betriebliche Kapital</div></div>`);
  if (schnitt != null) k.push(`<div class="card kpi"><div class="label">Ø ROIC ${g.jStart}–${g.jEnde}</div><div class="value">${pct(schnitt, 1, false)}</div>
    <div class="hint">${werte.filter(v => v >= H).length} von ${werte.length} Jahren ≥ ${H} %</div></div>`);
  if (ic) k.push(`<div class="card kpi"><div class="label">Invested Capital ${ic.jEnde}</div><div class="value">${fmt(ic.ende)}</div>
    <div class="hint">${EINHEIT}${ic.jStart !== ic.jEnde ? " · CAGR " + pct(cagr(cut("ic"))) : ""}</div></div>`);
  document.getElementById("roic-kpis").innerHTML = k.join("");

  // --- Urteil
  let h;
  if (!g) {
    h = `<span class="badge na">NICHT BERECHENBAR</span><div><h3>Für den gewählten Zeitraum fehlen Bilanzdaten</h3><p>Zeitraum auf „Alle“ stellen oder Berichte ergänzen.</p></div>`;
  } else {
    const trend = g.jStart !== g.jEnde ? g.ende - g.start : 0;
    const trendTxt = trend >= 1 ? "steigend" : trend <= -1 ? "fallend" : "stabil";
    const basis = schnitt ?? g.ende;
    const [cls, lab, satz] = basis >= 15 ? ["good", "✓ HOHE KAPITALRENDITE", "Das Unternehmen verdient deutlich mehr als typische Kapitalkosten – ein Hinweis auf einen Burggraben."]
      : basis >= H ? ["warn", "! ORDENTLICH", `Die Rendite liegt über der Orientierungsmarke von ${H} %, aber ohne grossen Puffer.`]
      : ["bad", "▼ NIEDRIGE KAPITALRENDITE", `Die Rendite liegt unter ${H} % – das Unternehmen verdient seine Kapitalkosten womöglich nicht.`];
    const gwTxt = gg ? ` Ohne Goodwill: ${pct(gg.ende, 1, false)} – ${gg.ende - g.ende > 3 ? "Zukäufe drücken die Rendite spürbar." : "Zukäufe spielen kaum eine Rolle."}` : "";
    h = `<span class="badge ${cls}">${lab}</span><div><h3>Ø ROIC ${pct(schnitt, 1, false)}, zuletzt ${pct(g.ende, 1, false)} (${trendTxt})</h3><p>${satz}${gwTxt}</p></div>`;
  }
  document.getElementById("roic-urteil").innerHTML = h;

  // --- ROIC-Chart
  const ds = [linie("ROIC", r, css("--s1")), linie("ROIC ohne Goodwill", rg, css("--s3")),
    { ...linie(`Orientierung ${H} %`, jahre.map(() => H), css("--text-3")), borderDash: [5, 4], pointRadius: 0, pointHoverRadius: 0, borderWidth: 1.5 }];
  const cr = basis(v => pct(v, 0, false));
  const hin = cut("hinweise");
  cr.plugins.tooltip.callbacks.afterBody = items => { const t = hin[items[0].dataIndex]; return t ? "\n" + t.split("; ").join("\n") : ""; };
  zeichne("c-roic", { type: "line", data: { labels: jahre, datasets: ds }, options: cr });
  document.getElementById("roic-note").textContent =
    `NOPAT / durchschnittliches Invested Capital · gestrichelt: ${H} % als grobe Orientierung für Kapitalkosten`;

  // --- IC-Zusammensetzung
  const oa = cut("oa"), gw = cut("gw"), ol = cut("ol");
  const ci = basis(v => fmt(v, 0));
  ci.scales.x.stacked = true; ci.scales.y.stacked = true;
  zeichne("c-ic", { type: "bar", data: { labels: jahre, datasets: [
    { ...balken("Operative Aktiva (ohne Goodwill)", oa.map((v, i) => v == null ? null : v - (gw[i] || 0)), css("--s1")), stack: "a" },
    { ...balken("Goodwill", gw, css("--s7")), stack: "a" },
    { ...balken("Operative Passiva (abgezogen)", ol.map(v => v == null ? null : -v), css("--s2")), stack: "a" },
    { ...linie("Invested Capital", cut("ic"), css("--text-1")), type: "line", stack: "ic", order: -1 }
  ] }, options: ci });

  // --- NOPAT vs IC indexiert: Basis = erstes Jahr, in dem beide positiv sind
  const np = cut("nopat"), icw = cut("ic");
  const b = np.findIndex((v, i) => v != null && v > 0 && icw[i] != null && icw[i] > 0);
  const idx = w => b < 0 ? w.map(() => null) : w.map(v => v == null ? null : v / w[b] * 100);
  zeichne("c-nopat", { type: "line", data: { labels: jahre, datasets: [
    linie("NOPAT", idx(np), css("--s1")), linie("Invested Capital", idx(icw), css("--s2")),
    { ...linie("Basis 100", jahre.map(() => 100), css("--text-3")), borderDash: [5, 4], pointRadius: 0, pointHoverRadius: 0, borderWidth: 1 }
  ] }, options: basis(v => fmt(v, 0)) });
  charts["c-nopat"].options.plugins.tooltip.callbacks.label = c => c.datasetIndex === 2 ? null :
    ` ${c.dataset.label}: Index ${fmt(c.parsed.y, 0)}  (${fmt([np, icw][c.datasetIndex][c.dataIndex])} ${EINHEIT})`;
  const vorher = np.some(v => v != null && v < 0);
  document.getElementById("nopat-note").textContent = b < 0
    ? "Kein Jahr mit positivem NOPAT im gewählten Zeitraum – Index nicht berechenbar"
    : `Index, ${jahre[b]} = 100 · Wächst der Gewinn schneller als das gebundene Kapital?` +
      (vorher ? ` · Werte unter 0 = operativer Verlust` : "");


  // --- Steuer-Chart
  steuerKarte(jahre, cut);

  // --- Jahr-Auswahl + Detail
  const sel = document.getElementById("roic-jahr");
  const verf = D.jahre.filter((j, i) => ROR.ic[i] != null);
  const alt = sel.value;
  sel.innerHTML = verf.slice().reverse().map(j => `<option value="${j}">${j}</option>`).join("");
  if (alt && verf.includes(+alt)) sel.value = alt;
  roicDetail();
  if (RO.notizen && RO.notizen.trim()) {
    document.getElementById("roic-notizen").innerHTML = mdListe(RO.notizen);
    document.getElementById("roic-notizen-karte").hidden = false;
  }
}

function reinvest(start, jahre, p = "") {
  // Jahreswerte aus der ROIC-Rechnung (inkl. deiner Anpassungen)
  const n = D.jahre.length;
  const dic = [], rr = [], gr = [], hin = [];
  for (let i = 0; i < n; i++) {
    const ic = ROR.ic[i], vor = i > 0 ? ROR.ic[i - 1] : null, np = ROR.nopat[i], ro = ROR.roic[i];
    const d = ic != null && vor != null && D.jahre[i - 1] === D.jahre[i] - 1 ? ic - vor : null;
    let r = null, g = null, h = "";
    if (d != null && np != null) {
      if (np <= 0) h = "NOPAT ≤ 0 – Reinvestitionsrate nicht sinnvoll";
      else { r = d / np * 100; if (ro != null) g = r / 100 * ro; }
      if (d < 0 && np > 0) h = "Invested Capital gesunken – Kapital wird freigesetzt (negative Rate)";
    }
    dic.push(d); rr.push(r); gr.push(g); hin.push(h);
  }
  // Erstes Jahr des Zeitraums ist das Basisjahr (wie bei der CAGR) – dort kein ΔIC
  const c = a => a.slice(start).map((v, i) => i === 0 ? null : v);
  const D_ = c(dic), RR = c(rr), G = c(gr), NP = ROR.nopat.slice(start), RO = ROR.roic.slice(start), H = c(hin);

  // Durchschnitt über den Zeitraum: Summe ΔIC / Summe NOPAT (robuster als Mittel der Jahresquoten)
  const idx = D_.map((d, i) => i).filter(i => i >= 1 && D_[i] != null && NP[i] != null && RO[i] != null);
  const sD = idx.reduce((a, i) => a + D_[i], 0), sN = idx.reduce((a, i) => a + NP[i], 0);
  const rrAgg = idx.length && sN > 0 ? sD / sN * 100 : null;
  const roAgg = idx.length ? idx.reduce((a, i) => a + RO[i], 0) / idx.length : null;
  const gAgg = rrAgg != null && roAgg != null ? rrAgg / 100 * roAgg : null;
  const j0 = idx.length ? jahre[idx[0]] : null, j1 = idx.length ? jahre[idx[idx.length - 1]] : null;
  // Tatsächliches NOPAT-Wachstum im selben Zeitraum zum Vergleich
  const npReihe = idx.length ? NP.slice(idx[0] - 1, idx[idx.length - 1] + 1) : [];
  const ist = npReihe.length > 1 ? cagr(npReihe) : null;

  const z = (t, w, s) => `<div class="zeile">${t}<b>${w}</b>${s ? `<span style="font-size:12px;color:var(--text-3)">${s}</span>` : ""}</div>`;
  document.getElementById(p + "reinv-kpis").innerHTML = idx.length ?
    z(`Ø Reinvestitionsrate ${j0}–${j1}`, pct(rrAgg, 1, false), `Σ ΔIC ${fmt(sD)} / Σ NOPAT ${fmt(sN)}`) +
    z(`Ø ROIC ${j0}–${j1}`, pct(roAgg, 1, false), "") +
    z("Implizites Wachstum", pct(gAgg, 1), "= Reinvestitionsrate × ROIC") +
    z("Tatsächliches NOPAT-Wachstum", pct(ist, 1), ist == null ? "nicht berechenbar (negative Werte)" : "CAGR im selben Zeitraum")
    : `<div class="zeile">Für Reinvestitionsrate und Wachstum braucht es mindestens zwei aufeinanderfolgende Jahre mit Bilanzdaten.</div>`;

  const cr = basis(v => pct(v, 0, false));
  cr.plugins.tooltip.callbacks.label = ctx => ctx.datasetIndex === 0
    ? ` Reinvestitionsrate: ${pct(ctx.parsed.y, 1, false)}  (ΔIC ${fmt(D_[ctx.dataIndex])} / NOPAT ${fmt(NP[ctx.dataIndex])})`
    : ` Wachstum: ${pct(ctx.parsed.y, 1)}  (× ROIC ${pct(RO[ctx.dataIndex], 1, false)})`;
  cr.plugins.tooltip.callbacks.afterBody = it => { const t = H[it[0].dataIndex]; return t ? "\n" + t : ""; };
  zeichne("c-" + p + "reinv", { type: "bar", data: { labels: jahre, datasets: [
    { ...balken("Reinvestitionsrate", RR, css("--s1")), order: 2 },
    { ...linie("Wachstum = Rate × ROIC", G, css("--s2")), type: "line", order: 1 }
  ] }, options: cr });

  let txt = "";
  if (gAgg != null && ist != null) {
    const diff = ist - gAgg;
    txt = Math.abs(diff) <= 2
      ? "Das tatsächliche Wachstum passt gut zum impliziten: Das Wachstum wird durch Reinvestitionen zu dieser Rendite getragen."
      : diff > 2
        ? "Das tatsächliche Wachstum liegt über dem impliziten – es kam zusätzlich aus steigenden Margen, Erholung von einem schwachen Startjahr oder Kapital, das nicht im Invested Capital erfasst ist."
        : "Das tatsächliche Wachstum liegt unter dem impliziten – das reinvestierte Kapital hat (noch) nicht die erwartete Rendite gebracht, oder die Rendite auf das bestehende Kapital ist gesunken.";
  }
  document.getElementById(p + "reinv-note").textContent = (txt ? txt + " " : "") +
    "Einzelne Jahre schwanken stark (z. B. bei Akquisitionen); aussagekräftiger ist der Durchschnitt über mehrere Jahre.";
}

function steuerKarte(jahre, cut) {
  const cfg = ANP.steuer, sq = ROR.steuer;
  document.getElementById("steuer-modus").value = cfg.modus;
  document.getElementById("steuer-schwelle").value = cfg.schwelle;
  document.getElementById("steuer-satz").value = cfg.satz;
  document.getElementById("steuer-schwelle-l").hidden = cfg.modus !== "bereinigt";
  document.getElementById("steuer-satz-l").hidden = cfg.modus !== "fest";
  const eff = cut("eff"), satz = cut("satz"), grund = cut("grund");
  const aus = grund.map(g => g.startsWith("Ausreisser") || g.includes("normalisiert") && g !== "normalisiert");
  const effDs = { ...linie("Effektive Steuerquote", eff, css("--text-3")), showLine: false, pointRadius: 5, pointHoverRadius: 7,
    pointStyle: "rectRot", pointBackgroundColor: eff.map((v, i) => aus[i] ? css("--bad") : css("--text-3")),
    pointBorderColor: eff.map((v, i) => aus[i] ? css("--bad") : css("--text-3")) };
  const cs = basis(v => pct(v, 0, false));
  cs.plugins.tooltip.callbacks.afterBody = items => "\n" + grund[items[0].dataIndex];
  zeichne("c-steuer", { type: "line", data: { labels: jahre, datasets: [
    linie("Verwendete Steuerquote", satz, css("--s1")), effDs,
    { ...linie(`Normalisiert ${fmt(sq.normal, 1)} %`, jahre.map(() => sq.normal), css("--s3")), borderDash: [5, 4], pointRadius: 0, pointHoverRadius: 0, borderWidth: 1.5 }
  ] }, options: cs });
  const nAus = grund.filter(g => g.startsWith("Ausreisser")).length;
  const modusTxt = { bereinigt: `Ausreisser = Abweichung vom Median (${fmt(sq.med, 1)} %) um mehr als ${fmt(sq.grenze, 1)} Pp.`,
    normal: "Alle Jahre mit normalisierter Quote", effektiv: "Effektive Quote ohne Korrektur – Ausreisser verzerren den ROIC",
    fest: `Fester Satz ${fmt(+cfg.satz, 1)} % für alle Jahre` }[cfg.modus];
  document.getElementById("steuer-note").textContent =
    `Normalisiert: ${fmt(sq.normal, 1)} % (${sq.art}) · ${modusTxt}` + (cfg.modus === "bereinigt" ? ` · ${nAus} Ausreisser ersetzt (rot)` : "");
}

function roicDetail() {
  const j = +document.getElementById("roic-jahr").value;
  const i = D.jahre.indexOf(j);
  if (i < 0 || !ROR) return;
  const v = k => ROR[k][i];
  const ebit = R.operatives_ergebnis ? R.operatives_ergebnis.werte[i] : null;
  document.getElementById("roic-calc").innerHTML = `
    <div class="zeile">EBIT<b>${fmt(ebit)}</b></div>
    <div class="zeile">× (1 − Steuerquote ${pct(v("satz"), 1, false)}${ROR.grund[i] !== "effektiv" ? "*" : ""})<b>NOPAT ${fmt(v("nopat"))}</b></div>
    <div class="zeile">Operative Aktiva − operative Passiva<b>${fmt(v("oa"))} − ${fmt(v("ol"))} = ${fmt(v("ic"))}</b></div>
    <div class="zeile">NOPAT / Ø Invested Capital (${fmt(v("basis"))})<b>ROIC ${pct(v("roic"), 1, false)}</b></div>`;
  const diff = v("summeA") ? (v("summeA") - v("summeP")) / v("summeA") * 100 : null;
  document.getElementById("roic-calc-note").textContent =
    `${j} · Bilanzkontrolle: Aktiva ${fmt(v("summeA"))} / Passiva ${fmt(v("summeP"))} ` +
    (diff != null && Math.abs(diff) <= RO.toleranz ? "✓ geht auf" : `⚠ Abweichung ${pct(diff, 1)}`) +
    (ROR.grund[i] !== "effektiv" ? ` · *Steuerquote: ${ROR.grund[i]}` : "") +
    (v("unsicher") ? ` · unsichere Positionen: ${pct(v("unsicher"), 0, false)} des IC` : "");

  // --- Positionstabelle mit Häkchen
  const pos = positionenJahr(j);
  const gruppen = [
    ["Operative Aktiva", p => p.seite === "aktiv" && istOp(p.klasse) && !p.manuell],
    ["Operative Passiva (werden abgezogen)", p => p.seite === "passiv" && istOp(p.klasse) && !p.manuell],
    ["Von dir ergänzt", p => p.manuell],
    ["Nicht operativ – Aktiva", p => p.seite === "aktiv" && p.klasse === "nicht_operativ"],
    ["Nicht operativ – Passiva", p => p.seite === "passiv" && p.klasse === "nicht_operativ"],
    ["Eigenkapital", p => p.klasse === "eigenkapital"]];
  let t = `<thead><tr><th class="chk">im IC</th><th>Position</th><th>Betrag</th><th style="text-align:left">Sicherheit</th>
    <th style="text-align:left">Begründung</th><th style="text-align:left">Quelle</th></tr></thead><tbody>`;
  for (const [titel, f] of gruppen) {
    const teil = pos.filter(f);
    if (!teil.length) continue;
    t += `<tr class="gruppe"><td></td><td>${titel}</td><td>${fmt(teil.reduce((a, p) => a + p.betrag, 0))}</td><td colspan="3"></td></tr>`;
    for (const p of teil) {
      const drin = istOp(p.klasse);
      const chk = p.klasse === "eigenkapital" ? "" : p.manuell
        ? `<button class="loeschen" data-id="${p.id}" title="Entfernen">✕</button>`
        : `<input type="checkbox" data-key="${esc(posKey(p))}" data-orig="${esc(p.original)}" ${drin ? "checked" : ""} aria-label="${esc(p.position)} im Invested Capital">`;
      const seiteTxt = p.manuell ? ` <span class="sicher">${p.seite === "aktiv" ? "Aktiva" : "Passiva"}</span>` : "";
      t += `<tr class="${!drin && p.geaendert ? "aus" : ""}"><td class="chk">${chk}</td>
        <td>${esc(p.position)}${p.klasse === "operativ_goodwill" ? ' <span class="sicher">Goodwill</span>' : ""}${seiteTxt}${p.geaendert ? '<span class="geaendert">von dir geändert</span>' : ""}</td>
        <td class="betrag">${fmt(p.betrag)}</td><td class="links"><span class="sicher ${p.sicherheit === "niedrig" ? "niedrig" : ""}">${esc(p.sicherheit)}</span></td>
        <td class="links">${esc(p.begruendung)}</td><td class="links" style="font-size:11px;color:var(--text-3)">${esc(p.quelle)}</td></tr>`;
    }
  }
  t += `<tr class="summe"><td></td><td>Invested Capital</td><td>${fmt(v("ic"))}</td><td colspan="3"></td></tr>`;
  t += `<tr class="neu-form"><td class="chk">＋</td>
    <td><input id="neu-name" placeholder="Fehlende Position, z. B. Emissionsrechte"></td>
    <td><input id="neu-betrag" type="number" step="any" placeholder="Betrag"></td>
    <td><select id="neu-seite"><option value="aktiv">Aktiva (erhöht IC)</option><option value="passiv">Passiva (senkt IC)</option></select></td>
    <td class="links" style="font-size:12px;color:var(--text-2)">Wird als operativ für ${j} gezählt</td>
    <td><button id="neu-add">Hinzufügen</button></td></tr>`;
  document.getElementById("roic-tabelle").innerHTML = t + "</tbody>";
}

// --- Bedienung
function neuRechnen() { speichereAnp(); roic(); roeBereinigt(); }
document.getElementById("roic-jahr").addEventListener("change", roicDetail);
document.getElementById("roic-tabelle").addEventListener("change", e => {
  const c = e.target;
  if (c.type !== "checkbox") return;
  const orig = c.dataset.orig, opOrig = istOp(orig);
  if (c.checked === opOrig) delete ANP.klasse[c.dataset.key];
  else ANP.klasse[c.dataset.key] = c.checked ? "operativ" : "nicht_operativ";
  neuRechnen();
});
document.getElementById("roic-tabelle").addEventListener("click", e => {
  if (e.target.classList.contains("loeschen")) {
    ANP.neu = ANP.neu.filter(n => n.id !== e.target.dataset.id); neuRechnen();
  } else if (e.target.id === "neu-add") {
    const name = document.getElementById("neu-name").value.trim();
    const betrag = parseFloat(document.getElementById("neu-betrag").value);
    if (!name || isNaN(betrag)) { document.getElementById(name ? "neu-betrag" : "neu-name").focus(); return; }
    ANP.neu.push({ id: String(Date.now()), jahr: +document.getElementById("roic-jahr").value,
      seite: document.getElementById("neu-seite").value, position: name, betrag });
    neuRechnen();
  }
});
document.getElementById("roic-tabelle").addEventListener("keydown", e => {
  if (e.key === "Enter" && e.target.closest(".neu-form")) document.getElementById("neu-add").click();
});
document.getElementById("steuer-modus").addEventListener("change", e => { ANP.steuer.modus = e.target.value; neuRechnen(); });
document.getElementById("steuer-schwelle").addEventListener("change", e => { const x = +e.target.value; if (x > 0) { ANP.steuer.schwelle = x; neuRechnen(); } });
document.getElementById("steuer-satz").addEventListener("change", e => { const x = +e.target.value; if (x >= 0) { ANP.steuer.satz = x; neuRechnen(); } });
document.getElementById("roic-reset").addEventListener("click", () => {
  ANP = { klasse: {}, neu: [], steuer: { ...RO.steuer_standard } };
  try { localStorage.removeItem(ROKEY); } catch (e) {}
  document.getElementById("roic-export-text").hidden = true;
  roic(); roeBereinigt();
});
document.getElementById("roic-export").addEventListener("click", () => {
  const z = [`Übernimm folgende ROIC-Anpassungen für ${D.ticker} dauerhaft in daten/${D.ticker}_bilanz.csv bzw. _steuern.csv`,
    `und führe danach python scripts/roic.py ${D.ticker} und python scripts/dashboard.py ${D.ticker} aus:`];
  for (const [k, kl] of Object.entries(ANP.klasse)) {
    const [seite, name] = k.split(/\|(.*)/s);
    z.push(`- "${name}" (${seite === "aktiv" ? "Aktiva" : "Passiva"}): in allen Jahren als ${kl} einordnen, Begründung: "Manuelle Anpassung"`);
  }
  for (const n of ANP.neu) z.push(`- Neue Position "${n.position}" (${n.seite === "aktiv" ? "Aktiva" : "Passiva"}), ${n.jahr}: Betrag ${n.betrag}, operativ – bitte im Bericht prüfen und Quelle ergänzen`);
  const s = ANP.steuer, d = RO.steuer_standard;
  if (s.modus !== d.modus || +s.schwelle !== d.schwelle)
    z.push(`- Steuerquote: Modus "${s.modus}"${s.modus === "fest" ? `, Satz ${s.satz} %` : ""}${s.modus === "bereinigt" ? `, Schwelle ${s.schwelle} Pp.` : ""} (Konstanten in scripts/roic.py anpassen)`);
  const txt = z.join("\n");
  const feld = document.getElementById("roic-export-text");
  feld.value = txt; feld.hidden = false; feld.select();
  const knopf = document.getElementById("roic-export");
  const ok = () => { knopf.textContent = "✓ Kopiert"; setTimeout(() => knopf.textContent = "Für Claude Code kopieren", 2000); };
  try { navigator.clipboard.writeText(txt).then(ok, () => { document.execCommand("copy"); ok(); }); }
  catch (e) { try { document.execCommand("copy"); ok(); } catch (e2) {} }
});

// ---------- Owner Earnings ----------
const OE = D.owner;
const OEKEY = "oe-anpassungen-" + D.ticker;
let OANP = ladeOanp();
let OER = null;

function ladeOanp() {
  const leer = { sonder: {}, neu: [], nwc: {}, leasing: true, nc: {}, ncNeu: [] };
  try { const x = JSON.parse(localStorage.getItem(OEKEY)); if (x) return { ...leer, ...x }; } catch (e) {}
  return leer;
}
function speichereOanp() { try { localStorage.setItem(OEKEY, JSON.stringify(OANP)); } catch (e) {} }
const sKey = s => s.jahr + "|" + s.beschreibung;
const nKey = p => p.seite + "|" + p.position;
const SBC_MUSTER = /aktienbasiert|anteilsbasiert|stock[- ]?based|share[- ]?based|\bsbc\b|aktienoption|mitarbeiteraktie|restricted stock|\brsu/i;

function ncListe() {
  const orig = (OE.nc || []).map(x => {
    const o = OANP.nc[sKey(x)];
    return { ...x, add: x.sbc ? false : (o == null ? x.hinzurechnen : o), geaendert: !x.sbc && o != null };
  });
  const neu = OANP.ncNeu.map(n => ({ jahr: n.jahr, beschreibung: n.beschreibung, betrag: n.betrag, kategorie: "manuell",
    antwort: "Von dir ergänzt", sicherheit: "manuell", quelle: "", manuell: true, id: n.id,
    sbc: SBC_MUSTER.test(n.beschreibung), add: !SBC_MUSTER.test(n.beschreibung) }));
  return orig.concat(neu).sort((a, b) => b.jahr - a.jahr);
}

function sonderListe() {
  const q = OE.steuer / 100;
  const orig = OE.sonder.map(s => {
    const o = OANP.sonder[sKey(s)];
    const ber = o == null ? s.bereinigen : o;
    const geschaetzt = s.nach == null && s.vor != null;
    return { ...s, ber, geaendert: o != null, wirkung: s.nach != null ? s.nach : s.vor != null ? s.vor * (1 - q) : 0, geschaetzt };
  });
  const neu = OANP.neu.map(n => ({ jahr: n.jahr, beschreibung: n.beschreibung, kategorie: "manuell", vor: null, nach: n.nach,
    bereinigen: true, ber: true, sicherheit: "manuell", begruendung: "Von dir ergänzt", quelle: "", manuell: true, id: n.id,
    wirkung: n.nach, geschaetzt: false }));
  return orig.concat(neu).sort((a, b) => b.jahr - a.jahr);
}

function oeRechnung() {
  const g = OE.grund;
  const daV = D.jahre.map((j, i) => g.da[i] == null ? null : g.da[i] - (OANP.leasing ? (g.rou[i] || 0) : 0));
  // Erhaltungs-Capex nach Greenwald, mindestens D&A, höchstens Capex (wie scripts/owner_earnings.py)
  const PPE = D.kapital && D.kapital.ppe ? D.kapital.ppe : null, UMS = R.umsatz ? R.umsatz.werte : null;
  const kq = PPE && UMS ? D.jahre.map((j, i) => PPE[i] && UMS[i] ? PPE[i] / UMS[i] : null).filter(v => v != null) : [];
  const kBind = kq.length ? kq.reduce((a, b) => a + b, 0) / kq.length : null;
  const wachsCx = D.jahre.map((j, i) => kBind != null && UMS && i > 0 && UMS[i] != null && UMS[i - 1] != null && D.jahre[i - 1] === j - 1 ? kBind * Math.max(UMS[i] - UMS[i - 1], 0) : null);
  const mcJ = D.jahre.map((j, i) => g.capex[i] == null || daV[i] == null ? null
    : wachsCx[i] == null ? daV[i] : Math.max(daV[i], Math.min(g.capex[i], g.capex[i] - wachsCx[i])));
  const mcW = mcJ.filter(v => v != null);
  const mc = mcW.length ? mcW.reduce((a, b) => a + b, 0) / mcW.length : null;
  const altW = D.jahre.map((j, i) => g.capex[i] != null && daV[i] != null ? Math.min(g.capex[i], daV[i]) : null).filter(v => v != null);
  const mcAlt = altW.length ? altW.reduce((a, b) => a + b, 0) / altW.length : null;
  const nwcJ = {};
  for (const p of OE.nwc) {
    if (OANP.nwc[nKey(p)] === false) continue;
    nwcJ[p.jahr] = (nwcJ[p.jahr] || 0) + (p.seite === "aktiv" ? p.betrag : -p.betrag);
  }
  const sl = sonderListe();
  const nl = ncListe();
  const o = { daV, mcJ, mc, mcAlt, kBind, wachsCx, mcAnzahl: mcW.length, nwcJ, sonder: sl, ncl: nl, nc: [], ni: [], sond: [], niBer: [], dnwc: [], dnwcQ: [], dnwcCf: [], oe: [], oeAktie: [], hinweise: [] };
  D.jahre.forEach((j, i) => {
    const fl = [];
    const eff = sl.filter(s => s.jahr === j && s.ber);
    const sond = eff.reduce((a, s) => a + s.wirkung, 0);
    if (eff.some(s => s.geschaetzt)) fl.push(`Steuereffekt geschätzt (${fmt(OE.steuer, 0)} %)`);
    const ni = g.ni[i], niBer = ni == null ? null : ni - sond;
    let dnwc = null, q = "";
    if (nwcJ[j] != null && nwcJ[j - 1] != null) { dnwc = nwcJ[j] - nwcJ[j - 1]; q = "Bilanz"; }
    else if (g.dnwc_cf[i] != null) { dnwc = -g.dnwc_cf[i]; q = "Cashflow"; fl.push("ΔNWC aus Cashflow-Rechnung (kein Vorjahr in der Bilanz)"); }
    else if (ni != null) fl.push("ΔNWC fehlt");
    const nc = nl.filter(x => x.jahr === j && x.add && !x.sbc).reduce((a, x) => a + x.betrag, 0);
    if (nl.some(x => x.jahr === j && x.sbc)) fl.push("SBC als Non-cash erfasst – gesperrt, nicht hinzuaddiert");
    o.nc.push(ni == null ? null : nc);
    const teile = [niBer, daV[i], mc, dnwc];
    const oe = teile.some(t => t == null) ? null : niBer + daV[i] + nc - mc - dnwc;
    o.ni.push(ni); o.sond.push(ni == null ? null : sond); o.niBer.push(niBer); o.dnwc.push(dnwc); o.dnwcQ.push(q);
    o.dnwcCf.push(g.dnwc_cf[i] == null ? null : -g.dnwc_cf[i]);
    o.oe.push(oe); o.oeAktie.push(oe != null && g.aktien[i] ? oe / g.aktien[i] : null);
    o.hinweise.push(ni == null ? "" : fl.join("; "));
  });
  return o;
}

// --- Owner Earnings Yield
const MKEY = "markt-" + D.ticker;
function ladeMarkt() {
  try { const x = JSON.parse(localStorage.getItem(MKEY)); if (x) return { ...x, herkunft: "manuell" }; } catch (e) {}
  return D.markt ? { ...D.markt, herkunft: "datei" } : null;
}
let MARKT = ladeMarkt();
function letzteAktien() {
  const a = R.aktien_verwaessert ? R.aktien_verwaessert.werte : [];
  for (let i = a.length - 1; i >= 0; i--) if (a[i] != null) return [a[i], D.jahre[i]];
  return [null, null];
}
// Währung: Kurs und Börsenwert immer in die Berichtswährung umrechnen, bevor verglichen wird
function waehrungsFaktor() {
  if (!MARKT) return null;
  const kw = String(MARKT.waehrung || "").toUpperCase().trim(), bw = String(D.waehrung || "").toUpperCase().trim();
  if (MARKT.herkunft === "manuell" || !kw || !bw || kw === bw) return { fx: 1, umgerechnet: false, text: "" };
  if (MARKT.wechselkurs > 0) return { fx: MARKT.wechselkurs, umgerechnet: true,
    text: `1 ${kw} = ${fmt(MARKT.wechselkurs, 4)} ${bw}${MARKT.wk_datum ? ", " + MARKT.wk_datum : ""}${MARKT.wk_quelle ? ", " + MARKT.wk_quelle : ""}` };
  return { fehlt: true, grund: `Kurs in ${kw}, Berichte in ${bw} – es fehlt ein datierter Wechselkurs in der Kursdatei (Spalten wechselkurs, wk_datum, wk_quelle).` };
}
function kursJeAktie() {
  // Kurs je Stammaktie in Berichtswährung (berücksichtigt Wechselkurs und ADR-Verhältnis)
  if (!MARKT) return null;
  const f = waehrungsFaktor(); if (f.fehlt) return { fehlt: true, grund: f.grund };
  const proTitel = MARKT.aktien_je_titel > 0 ? MARKT.aktien_je_titel : 1;
  const adr = proTitel !== 1 ? `1 Titel = ${fmt(proTitel, 4)} Aktien` : "";
  const text = [f.text, adr].filter(Boolean).join(" · ");
  if (MARKT.kurs) return { kurs: MARKT.kurs * f.fx / proTitel, umgerechnet: f.umgerechnet || proTitel !== 1, text };
  const [akt] = MARKT.aktien ? [MARKT.aktien] : letzteAktien();
  if (MARKT.boersenwert && akt) return { kurs: MARKT.boersenwert * f.fx / akt, umgerechnet: f.umgerechnet, text: f.text };
  return null;
}
function boersenwert() {
  // in derselben Einheit und Währung wie die Owner Earnings (Mio. oder Tsd.)
  if (!MARKT) return null;
  const f = waehrungsFaktor(); if (f.fehlt) return { fehlt: true, grund: f.grund };
  const faktor = /tsd|tausend/i.test(D.einheit) ? 1000 : 1;
  if (MARKT.boersenwert) return { wert: MARKT.boersenwert * faktor * f.fx, art: "Börsenwert", fxText: f.text };
  const [akt, jahr] = MARKT.aktien ? [MARKT.aktien, null] : letzteAktien();
  const proTitel = MARKT.aktien_je_titel > 0 ? MARKT.aktien_je_titel : 1;
  if (MARKT.kurs && akt) return { wert: MARKT.kurs / proTitel * f.fx * akt * faktor, art: "Kurs × Aktien", akt, jahr, fxText: f.text };
  return null;
}
function oeYield() {
  const alle = OER.oe.map((v, i) => [v, D.jahre[i]]).filter(([v]) => v != null);
  const avg = alle.length ? alle.reduce((a, [v]) => a + v, 0) / alle.length : null;
  const bw = boersenwert();
  const y = avg != null && bw && bw.wert > 0 ? avg / bw.wert * 100 : null;
  document.getElementById("oe-yield-wert").textContent = y == null ? "–" : pct(y, 1, false);
  document.getElementById("oe-yield-hint").textContent = alle.length
    ? `Ø Owner Earnings ${alle[0][1]}–${alle[alle.length - 1][1]} (${alle.length} Jahre) / Börsenwert heute`
    : "Keine Owner Earnings vorhanden";
  const kursFeld = document.getElementById("markt-kurs"), wertFeld = document.getElementById("markt-wert");
  if (MARKT && document.activeElement !== kursFeld && document.activeElement !== wertFeld) {
    kursFeld.value = MARKT.kurs ?? ""; wertFeld.value = MARKT.boersenwert ?? "";
    document.getElementById("markt-datum").value = /^\d{4}-\d{2}-\d{2}$/.test(MARKT.datum || "") ? MARKT.datum : "";
  }
  document.getElementById("markt-reset").hidden = !(MARKT && MARKT.herkunft === "manuell" && D.markt);
  let r;
  if (bw && bw.fehlt) r = `⚠ ${bw.grund} Ohne Umrechnung wäre die Rendite falsch – deshalb nicht berechnet.`;
  else if (!bw) r = "Trage den heutigen Aktienkurs oder Börsenwert ein – oder lass ihn von Claude Code holen.";
  else {
    const multiple = y ? `Kehrwert: Börsenwert = ${fmt(100 / y, 1)} × Ø Owner Earnings` : "";
    r = `${fmt(avg)} / ${fmt(bw.wert)} ${EINHEIT}` +
      (bw.art === "Kurs × Aktien" ? ` (Börsenwert = Kurs ${fmt(MARKT.kurs, 2)}${MARKT.waehrung ? " " + MARKT.waehrung : ""} × ${fmt(bw.akt, 0)} Mio. Aktien${bw.jahr ? " verwässert " + bw.jahr : ""})` : "") +
      ` · ${multiple}` +
      ` · Stand ${MARKT.datum || "unbekannt"}${MARKT.herkunft === "datei" && MARKT.quelle ? ", Quelle: " + MARKT.quelle : MARKT.herkunft === "manuell" ? ", von dir eingetragen" : ""}` +
      (bw.fxText ? ` · umgerechnet: ${bw.fxText}` : "");
  }
  document.getElementById("oe-yield-rechnung").textContent = r;
  buchwert();   // Kurs/Buchwert aktualisieren
  if (typeof innererWert === "function" && document.getElementById("iw")) try { innererWert(); } catch (e) {}
}
document.getElementById("markt-ok").addEventListener("click", () => {
  const kurs = parseFloat(document.getElementById("markt-kurs").value);
  const wert = parseFloat(document.getElementById("markt-wert").value);
  const datum = document.getElementById("markt-datum").value || new Date().toISOString().slice(0, 10);
  if (!(kurs > 0) && !(wert > 0)) { document.getElementById("markt-kurs").focus(); return; }
  MARKT = { kurs: kurs > 0 ? kurs : null, boersenwert: wert > 0 ? wert : null, aktien: null, datum,
            waehrung: D.waehrung, quelle: "", herkunft: "manuell" };
  try { localStorage.setItem(MKEY, JSON.stringify(MARKT)); } catch (e) {}
  document.activeElement.blur();
  oeYield();
});
document.getElementById("markt-reset").addEventListener("click", () => {
  try { localStorage.removeItem(MKEY); } catch (e) {}
  MARKT = ladeMarkt(); oeYield();
});
["markt-kurs", "markt-wert"].forEach(id => document.getElementById(id).addEventListener("keydown", e => {
  if (e.key === "Enter") document.getElementById("markt-ok").click();
}));

function oeAnzahl() { return Object.keys(OANP.sonder).length + OANP.neu.length +
  Object.keys(OANP.nwc).length + (OANP.leasing ? 0 : 1) + Object.keys(OANP.nc).length + OANP.ncNeu.length; }

function owner() {
  if (!OE) return;
  document.getElementById("oe").hidden = false;
  OER = oeRechnung();
  const { start, jahre } = bereich();
  const cut = k => OER[k].slice(start);
  const oe = cut("oe"), ni = cut("ni"), nib = cut("niBer");
  const g = gueltig(oe);
  const paare = oe.map((v, i) => [v, ni[i]]).filter(([a, b]) => a != null && b != null);
  const sOE = paare.reduce((a, p) => a + p[0], 0), sNI = paare.reduce((a, p) => a + p[1], 0);
  const n = paare.length;

  const anz = oeAnzahl();
  document.getElementById("oe-banner").hidden = anz === 0;
  document.getElementById("oe-banner-text").textContent =
    `Du hast ${anz} Anpassung${anz === 1 ? "" : "en"} vorgenommen – die Owner Earnings weichen von der Rechnung des Agenten ab. Gespeichert in diesem Browser.`;

  // --- Kacheln
  const k = [];
  if (g) {
    const ia = D.jahre.indexOf(g.jEnde);
    k.push(`<div class="card kpi"><div class="label">Owner Earnings ${g.jEnde}</div><div class="value">${fmt(g.ende)}</div>
      <div class="hint">${EINHEIT}${g.jStart !== g.jEnde ? " · CAGR " + pct(cagr(oe)) : ""}</div></div>`);
    if (OER.oeAktie[ia] != null) k.push(`<div class="card kpi"><div class="label">Owner Earnings je Aktie ${g.jEnde}</div>
      <div class="value">${fmt(OER.oeAktie[ia], 2)}</div><div class="hint">${D.waehrung} je verwässerte Aktie</div></div>`);
  }
  if (n) k.push(`<div class="card kpi"><div class="label">Ø Owner Earnings</div><div class="value">${fmt(sOE / n)}</div>
    <div class="hint">${n} Jahre · Ø Nettogewinn ${fmt(sNI / n)}</div></div>`);
  if (OER.mc != null) k.push(`<div class="card kpi"><div class="label">Maintenance Capex</div><div class="value">${fmt(OER.mc)}</div>
    <div class="hint">Ø aus ${OER.mcAnzahl} Jahren, gilt für alle Jahre</div></div>`);
  document.getElementById("oe-kpis").innerHTML = k.join("");
  oeYield();

  // --- Urteil: Deckung des Nettogewinns
  let h;
  if (!n || sNI <= 0) {
    h = `<span class="badge na">NICHT BERECHENBAR</span><div><h3>Zu wenige Jahre mit Owner Earnings und positivem Nettogewinn</h3><p>Zeitraum auf „Alle“ stellen oder Daten ergänzen.</p></div>`;
  } else {
    const r = sOE / sNI * 100;
    const [cls, lab, satz] = r >= 100 ? ["good", "✓ GEWINNE DURCH CASH GEDECKT", "Den Eigentümern bleibt mindestens so viel übrig, wie der ausgewiesene Gewinn verspricht – hohe Gewinnqualität."]
      : r >= 80 ? ["warn", "! ÜBERWIEGEND GEDECKT", "Ein Teil des ausgewiesenen Gewinns fliesst in Investitionen, Working Capital oder stammt aus Sondereffekten."]
      : ["bad", "▼ BUCHGEWINN > OWNER EARNINGS", "Der ausgewiesene Gewinn überzeichnet, was den Eigentümern tatsächlich bleibt. Gewinnqualität genau prüfen."];
    h = `<span class="badge ${cls}">${lab}</span><div><h3>Owner Earnings = ${fmt(r, 0)} % des ausgewiesenen Nettogewinns (Summe ${n} Jahre)</h3><p>${satz}</p></div>`;
  }
  document.getElementById("oe-urteil").innerHTML = h;

  // --- Hauptchart
  const co = basis(v => fmt(v, 0));
  const hin = cut("hinweise");
  co.plugins.tooltip.callbacks.afterBody = it => { const t = hin[it[0].dataIndex]; return t ? "\n" + t.split("; ").join("\n") : ""; };
  zeichne("c-oe", { type: "bar", data: { labels: jahre, datasets: [
    { ...balken("Owner Earnings", oe, css("--s1")), order: 2 },
    { ...linie("Nettogewinn (ausgewiesen)", ni, css("--s2")), type: "line", order: 1 },
    { ...linie("Nettogewinn bereinigt", nib, css("--s3")), type: "line", order: 1, borderDash: [5, 4] }
  ] }, options: co });

  // --- Maintenance Capex
  const cm = basis(v => fmt(v, 0));
  zeichne("c-mcapex", { type: "bar", data: { labels: jahre, datasets: [
    balken("Capex", cut("mcJ").map((v, i) => OE.grund.capex[start + i]), css("--s1")),
    balken(OANP.leasing ? "D&A (ohne Leasing)" : "D&A", cut("daV"), css("--s3")),
    { ...balken("Erhaltungs-Capex je Jahr", cut("mcJ"), css("--s2")) },
    { ...linie(`Ø Maintenance Capex ${fmt(OER.mc)}`, jahre.map(() => OER.mc), css("--text-1")), type: "line", borderDash: [5, 4], pointRadius: 0, pointHoverRadius: 0, borderWidth: 1.5 }
  ] }, options: cm });
  document.getElementById("oe-mc-note").innerHTML = OER.kBind != null
    ? `Erhaltungs-Capex = Capex − Wachstums-Capex (Sachanlagen/Umsatz ${fmt(OER.kBind, 2)} × Umsatzzuwachs, Methode Greenwald), mindestens D&amp;A, höchstens Capex. Buffett: Der Erhalt kostet wegen der Inflation eher mehr als die Abschreibungen. Ø aller Jahre gilt für jedes Jahr.` +
      (OER.mcAlt != null && Math.abs(OER.mcAlt - OER.mc) > 0.5 ? ` Zum Vergleich die frühere Methode min(Capex, D&amp;A): Ø ${fmt(OER.mcAlt)}.` : "")
    : `Sachanlagen fehlen – Erhaltungs-Capex = D&amp;A (Untergrenze nach Buffett). Ø aller Jahre gilt für jedes Jahr.`;
  document.getElementById("oe-leasing").checked = OANP.leasing;
  const hatRou = OE.grund.rou.some(v => v);
  document.getElementById("oe-leasing-l").hidden = !hatRou;

  // --- ΔNWC Bilanz vs Cashflow
  const cn = basis(v => fmt(v, 0));
  zeichne("c-nwc", { type: "bar", data: { labels: jahre, datasets: [
    balken("ΔNWC (Bilanz, verwendet)", cut("dnwc").map((v, i) => cut("dnwcQ")[i] === "Bilanz" ? v : null), css("--s1")),
    { ...linie("ΔNWC laut Cashflow-Rechnung", cut("dnwcCf"), css("--s2")), type: "line", showLine: false, pointRadius: 5, pointStyle: "rectRot" }
  ] }, options: cn });

  // --- Jahr-Auswahl
  const sel = document.getElementById("oe-jahr");
  const verf = D.jahre.filter((j, i) => OER.ni[i] != null);
  const alt = sel.value;
  sel.innerHTML = verf.slice().reverse().map(j => `<option value="${j}">${j}</option>`).join("");
  if (alt && verf.includes(+alt)) sel.value = alt;
  oeDetail();
  oeSonderTabelle();
  oeNcTabelle();
  if (OE.notizen && OE.notizen.trim()) {
    document.getElementById("oe-notizen").innerHTML = mdListe(OE.notizen);
    document.getElementById("oe-notizen-karte").hidden = false;
  }
}

function oeDetail() {
  const j = +document.getElementById("oe-jahr").value;
  const i = D.jahre.indexOf(j);
  if (i < 0 || !OER) return;
  const ni = OER.ni[i], s = OER.sond[i], da = OER.daV[i], nc = OER.nc[i] || 0, mc = OER.mc, d = OER.dnwc[i], oe = OER.oe[i];
  const vorMc = ni - s + da + nc;
  // Brücke (schwebende Balken)
  const schritte = [["Nettogewinn", 0, ni, "--s1"], ["Sondereinflüsse", ni, ni - s, s > 0 ? "--s2" : "--s3"],
    ["+ D&A", ni - s, ni - s + da, "--s3"], ["+ Non-cash", ni - s + da, vorMc, "--s3"],
    ["− Maintenance Capex", vorMc, vorMc - mc, "--s2"],
    ["− ΔNWC", vorMc - mc, oe, d > 0 ? "--s2" : "--s3"], ["Owner Earnings", 0, oe, "--s1"]];
  const ok = schritte.every(x => x[1] != null && x[2] != null && !isNaN(x[1]) && !isNaN(x[2]));
  const cb = basis(v => fmt(v, 0));
  cb.plugins.legend.display = false;
  cb.plugins.tooltip.callbacks.label = c => { const [a, b] = c.raw || [0, 0];
    return c.dataIndex === 0 || c.dataIndex === 6 ? ` ${fmt(b)} ${EINHEIT}` : ` ${b - a >= 0 ? "+" : ""}${fmt(b - a)} ${EINHEIT}`; };
  zeichne("c-oe-bruecke", { type: "bar", data: { labels: schritte.map(x => x[0]),
    datasets: [{ label: "Brücke", data: ok ? schritte.map(x => [x[1], x[2]]) : [], backgroundColor: schritte.map(x => css(x[3])),
      borderRadius: 4, borderSkipped: false, maxBarThickness: 64 }] }, options: cb });

  const z = (t, w) => `<div class="zeile">${t}<b>${w}</b></div>`;
  document.getElementById("oe-calc").innerHTML =
    z("Nettogewinn (Aktionäre)", fmt(ni)) +
    z(`− Sondereinflüsse nach Steuern`, `${s >= 0 ? "−" : "+"} ${fmt(Math.abs(s || 0))}`) +
    z(`+ D&A${OANP.leasing && OE.grund.rou[i] ? " (ohne Leasing " + fmt(OE.grund.rou[i]) + ")" : ""}`, `+ ${fmt(da)}`) +
    z("+ Non-cash Charges", `+ ${fmt(nc)}`) +
    z("− Maintenance Capex (Ø)", `− ${fmt(mc)}`) +
    z(`− ΔNWC (${OER.dnwcQ[i] || "–"})`, `${d > 0 ? "−" : "+"} ${fmt(Math.abs(d || 0))}`) +
    z("= Owner Earnings", fmt(oe));
  const sbc = OE.grund.sbc[i];
  document.getElementById("oe-calc-note").textContent = `${j}` + (OER.hinweise[i] ? " · " + OER.hinweise[i] : "") +
    (sbc ? ` · SBC ${fmt(sbc)} nicht hinzuaddiert` : "") +
    (OER.dnwcCf[i] != null && OER.dnwcQ[i] === "Bilanz" ? ` · ΔNWC laut Cashflow-Rechnung: ${fmt(OER.dnwcCf[i])}` : "");

  // Working-Capital-Tabelle für j und j-1
  const pos = {};
  for (const p of OE.nwc) if (p.jahr === j || p.jahr === j - 1) {
    const k = nKey(p);
    pos[k] = pos[k] || { ...p, akt: null, vor: null };
    if (p.jahr === j) pos[k].akt = p.betrag; else pos[k].vor = p.betrag;
  }
  const liste = Object.values(pos).sort((a, b) => a.seite === b.seite ? 0 : a.seite === "aktiv" ? -1 : 1);
  let t = `<thead><tr><th class="chk">im NWC</th><th style="text-align:left">Position</th><th style="text-align:left">Cashflow-Zeile</th>
    <th>${j - 1}</th><th>${j}</th><th>Veränderung</th><th style="text-align:left">Quelle</th></tr></thead><tbody>`;
  for (const [titel, seite] of [["Kurzfristige Vermögenswerte (+)", "aktiv"], ["Kurzfristige Schulden (−)", "passiv"]]) {
    const teil = liste.filter(p => p.seite === seite);
    if (!teil.length) continue;
    t += `<tr class="gruppe"><td></td><td colspan="6" class="links">${titel}</td></tr>`;
    for (const p of teil) {
      const drin = OANP.nwc[nKey(p)] !== false;
      const dv = p.akt != null && p.vor != null ? p.akt - p.vor : null;
      t += `<tr class="${drin ? "" : "aus"}"><td class="chk"><input type="checkbox" data-nwc="${esc(nKey(p))}" ${drin ? "checked" : ""} aria-label="${esc(p.position)} im NWC"></td>
        <td class="links">${esc(p.position)}${drin ? "" : '<span class="geaendert">von dir entfernt</span>'}</td><td class="links">${esc(p.cf)}</td>
        <td class="betrag">${fmt(p.vor)}</td><td class="betrag">${fmt(p.akt)}</td><td>${dv == null ? "–" : (dv >= 0 ? "+" : "") + fmt(dv)}</td>
        <td class="links" style="font-size:11px;color:var(--text-3)">${esc(p.quelle)}</td></tr>`;
    }
  }
  const nv = OER.nwcJ[j - 1], na = OER.nwcJ[j];
  t += `<tr class="summe"><td></td><td class="links">Net Working Capital</td><td></td><td>${fmt(nv)}</td><td>${fmt(na)}</td>
    <td>${na != null && nv != null ? (na - nv >= 0 ? "+" : "") + fmt(na - nv) : "–"}</td><td></td></tr>`;
  document.getElementById("oe-nwc").innerHTML = t + "</tbody>";
  document.getElementById("oe-nwc-note").textContent =
    `Bilanzwerte der Positionen aus „Veränderung der Vermögenswerte und Schulden“ · NWC gestiegen = Geld gebunden = mindert Owner Earnings` +
    (nv == null ? ` · Für ${j - 1} fehlen Bilanzwerte – ΔNWC stammt aus der Cashflow-Rechnung` : "");
}

function oeSonderTabelle() {
  const sl = OER.sonder;
  let t = `<thead><tr><th class="chk">bereinigen</th><th>Jahr</th><th style="text-align:left">Sondereinfluss</th><th style="text-align:left">Art</th>
    <th>vor Steuern</th><th>nach Steuern</th><th style="text-align:left">Agent</th><th style="text-align:left">Begründung</th><th style="text-align:left">Quelle</th></tr></thead><tbody>`;
  for (const s of sl) {
    const chk = s.manuell ? `<button class="loeschen" data-oe-id="${s.id}" title="Entfernen">✕</button>`
      : `<input type="checkbox" data-sonder="${esc(sKey(s))}" data-orig="${s.bereinigen ? 1 : 0}" ${s.ber ? "checked" : ""} aria-label="${esc(s.beschreibung)} bereinigen">`;
    t += `<tr class="${s.ber ? "" : "aus"}"><td class="chk">${chk}</td><td>${s.jahr}</td>
      <td class="links">${esc(s.beschreibung)}${s.geaendert ? '<span class="geaendert">von dir geändert</span>' : ""}</td>
      <td class="links">${esc(s.kategorie)}</td>
      <td class="${s.vor < 0 ? "neg" : ""}">${s.vor == null ? "–" : (s.vor > 0 ? "+" : "") + fmt(s.vor)}</td>
      <td class="${s.wirkung < 0 ? "neg" : ""}">${s.geschaetzt ? "≈ " : ""}${(s.wirkung > 0 ? "+" : "") + fmt(s.wirkung)}</td>
      <td class="links"><span class="sicher ${s.sicherheit === "niedrig" ? "niedrig" : ""}">${s.manuell ? "manuell" : (s.bereinigen ? "ja" : "nein") + " · " + esc(s.sicherheit)}</span></td>
      <td class="links">${esc(s.begruendung)}</td><td class="links" style="font-size:11px;color:var(--text-3)">${esc(s.quelle)}</td></tr>`;
  }
  const jahre = D.jahre.filter((j, i) => OER.ni[i] != null).reverse();
  t += `<tr class="neu-form"><td class="chk">＋</td>
    <td><select id="oe-neu-jahr" style="min-width:78px">${jahre.map(j => `<option>${j}</option>`).join("")}</select></td>
    <td colspan="2"><input id="oe-neu-name" placeholder="Fehlender Sondereinfluss, z. B. Versicherungsentschädigung"></td>
    <td colspan="2"><input id="oe-neu-betrag" type="number" step="any" placeholder="nach Steuern: + erhöht, − senkt Gewinn"></td>
    <td colspan="3" class="links"><button id="oe-neu-add">Hinzufügen</button></td></tr>`;
  document.getElementById("oe-sonder").innerHTML = t + "</tbody>";
}

function oeNcTabelle() {
  const nl = OER.ncl;
  let t = `<thead><tr><th class="chk">hinzu-<br>addieren</th><th>Jahr</th><th style="text-align:left">Aufwand</th><th>Betrag</th>
    <th style="text-align:left">Testfrage: Cash-Abfluss oder echter Verlust?</th><th style="text-align:left">Sicherheit</th><th style="text-align:left">Quelle</th></tr></thead><tbody>`;
  for (const x of nl) {
    const chk = x.sbc ? "🔒" : x.manuell ? `<button class="loeschen" data-nc-id="${x.id}" title="Entfernen">✕</button>`
      : `<input type="checkbox" data-nc="${esc(sKey(x))}" data-orig="${x.hinzurechnen ? 1 : 0}" ${x.add ? "checked" : ""} aria-label="${esc(x.beschreibung)} hinzuaddieren">`;
    t += `<tr class="${x.sbc ? "gesperrt" : x.add ? "" : "aus"}"><td class="chk">${chk}</td><td>${x.jahr}</td>
      <td class="links">${esc(x.beschreibung)}${x.sbc ? '<span class="schloss">SBC – nie hinzuaddiert</span>' : ""}${x.geaendert ? '<span class="geaendert">von dir geändert</span>' : ""}</td>
      <td class="betrag">${fmt(x.betrag)}</td>
      <td class="links">${x.sbc ? "Ja – Verwässerung ist ein echter wirtschaftlicher Verlust für die Eigentümer" : esc(x.antwort)}</td>
      <td class="links"><span class="sicher ${x.sicherheit === "niedrig" ? "niedrig" : ""}">${esc(x.sicherheit)}</span></td>
      <td class="links" style="font-size:11px;color:var(--text-3)">${esc(x.quelle)}</td></tr>`;
  }
  // SBC je Jahr (Information, gesperrt)
  const sbcJ = D.jahre.map((j, i) => [j, OE.grund.sbc[i]]).filter(([, v]) => v != null).reverse();
  if (sbcJ.length) t += `<tr class="gesperrt"><td class="chk">🔒</td><td>alle</td>
    <td class="links">Aktienbasierte Vergütung (SBC)<span class="schloss">nie hinzuaddiert</span></td>
    <td class="links" colspan="4" style="font-size:12px">${sbcJ.map(([j, v]) => `${j}: ${fmt(v)}`).join(" · ")} – bleibt im Nettogewinn abgezogen, weil die Verwässerung die Eigentümer echt kostet</td></tr>`;
  const jahre = D.jahre.filter((j, i) => OER.ni[i] != null).reverse();
  t += `<tr class="neu-form"><td class="chk">＋</td>
    <td><select id="oe-nc-jahr" style="min-width:78px">${jahre.map(j => `<option>${j}</option>`).join("")}</select></td>
    <td><input id="oe-nc-name" placeholder="Fehlender Non-cash-Aufwand"></td>
    <td><input id="oe-nc-betrag" type="number" step="any" placeholder="Betrag" style="min-width:90px"></td>
    <td colspan="3" class="links"><button id="oe-nc-add">Hinzufügen</button> <span id="oe-nc-msg" style="font-size:12px;color:var(--bad)"></span></td></tr>`;
  document.getElementById("oe-nc").innerHTML = t + "</tbody>";
}

// --- Bedienung
function oeNeu() { speichereOanp(); owner(); roeBereinigt(); innererWert(); }
document.getElementById("oe-jahr").addEventListener("change", oeDetail);
document.getElementById("oe-leasing").addEventListener("change", e => { OANP.leasing = e.target.checked; oeNeu(); });
document.getElementById("oe-nwc").addEventListener("change", e => {
  const k = e.target.dataset.nwc; if (!k) return;
  if (e.target.checked) delete OANP.nwc[k]; else OANP.nwc[k] = false;
  oeNeu();
});
document.getElementById("oe-sonder").addEventListener("change", e => {
  const k = e.target.dataset.sonder; if (!k) return;
  if (e.target.checked === (e.target.dataset.orig === "1")) delete OANP.sonder[k]; else OANP.sonder[k] = e.target.checked;
  oeNeu();
});
document.getElementById("oe-sonder").addEventListener("click", e => {
  if (e.target.dataset.oeId) { OANP.neu = OANP.neu.filter(n => n.id !== e.target.dataset.oeId); oeNeu(); }
  else if (e.target.id === "oe-neu-add") {
    const name = document.getElementById("oe-neu-name").value.trim();
    const b = parseFloat(document.getElementById("oe-neu-betrag").value);
    if (!name || isNaN(b)) { document.getElementById(name ? "oe-neu-betrag" : "oe-neu-name").focus(); return; }
    OANP.neu.push({ id: String(Date.now()), jahr: +document.getElementById("oe-neu-jahr").value, beschreibung: name, nach: b });
    oeNeu();
  }
});
document.getElementById("oe-sonder").addEventListener("keydown", e => {
  if (e.key === "Enter" && e.target.closest(".neu-form")) document.getElementById("oe-neu-add").click();
});
document.getElementById("oe-nc").addEventListener("change", e => {
  const k = e.target.dataset.nc; if (!k) return;
  if (e.target.checked === (e.target.dataset.orig === "1")) delete OANP.nc[k]; else OANP.nc[k] = e.target.checked;
  oeNeu();
});
document.getElementById("oe-nc").addEventListener("click", e => {
  if (e.target.dataset.ncId) { OANP.ncNeu = OANP.ncNeu.filter(n => n.id !== e.target.dataset.ncId); oeNeu(); }
  else if (e.target.id === "oe-nc-add") {
    const name = document.getElementById("oe-nc-name").value.trim();
    const b = parseFloat(document.getElementById("oe-nc-betrag").value);
    if (!name || isNaN(b)) { document.getElementById(name ? "oe-nc-betrag" : "oe-nc-name").focus(); return; }
    if (SBC_MUSTER.test(name)) { document.getElementById("oe-nc-msg").textContent = "SBC wird nie hinzuaddiert."; return; }
    OANP.ncNeu.push({ id: String(Date.now()), jahr: +document.getElementById("oe-nc-jahr").value, beschreibung: name, betrag: b });
    oeNeu();
  }
});
document.getElementById("oe-nc").addEventListener("keydown", e => {
  if (e.key === "Enter" && e.target.closest(".neu-form")) document.getElementById("oe-nc-add").click();
});
document.getElementById("oe-reset").addEventListener("click", () => {
  OANP = { sonder: {}, neu: [], nwc: {}, leasing: true, nc: {}, ncNeu: [] };
  try { localStorage.removeItem(OEKEY); } catch (e) {}
  document.getElementById("oe-export-text").hidden = true;
  owner(); roeBereinigt(); innererWert();
});
document.getElementById("oe-export").addEventListener("click", () => {
  const z = [`Übernimm folgende Owner-Earnings-Anpassungen für ${D.ticker} dauerhaft in die Dateien in daten/`,
    `und führe danach python scripts/owner_earnings.py ${D.ticker} und python scripts/dashboard.py ${D.ticker} aus:`];
  for (const [k, v] of Object.entries(OANP.sonder)) {
    const [jahr, name] = k.split(/\|(.*)/s);
    z.push(`- _sondereinfluesse.csv: "${name}" (${jahr}) bereinigen = ${v ? "ja" : "nein"}`);
  }
  for (const n of OANP.neu) z.push(`- _sondereinfluesse.csv: neuer Sondereinfluss "${n.beschreibung}" (${n.jahr}), Wirkung nach Steuern ${n.nach} – bitte im Bericht prüfen und Quelle ergänzen`);
  for (const k of Object.keys(OANP.nwc)) { const [seite, name] = k.split(/\|(.*)/s);
    z.push(`- _working_capital.csv: Position "${name}" (${seite === "aktiv" ? "Aktiva" : "Passiva"}) in allen Jahren entfernen`); }
  for (const [k, v] of Object.entries(OANP.nc)) { const [jahr, name] = k.split(/\|(.*)/s);
    z.push(`- _non_cash.csv: "${name}" (${jahr}) hinzurechnen = ${v ? "ja" : "nein"}`); }
  for (const n of OANP.ncNeu) z.push(`- _non_cash.csv: neuer Non-cash-Aufwand "${n.beschreibung}" (${n.jahr}), Betrag ${n.betrag} – bitte im Bericht prüfen, Testfrage beantworten und Quelle ergänzen`);
  if (!OANP.leasing) z.push(`- Leasing-Abschreibungen NICHT von D&A abziehen (in scripts/owner_earnings.py Standard ändern oder --leasing=behalten verwenden)`);
  const txt = z.join("\n");
  const feld = document.getElementById("oe-export-text");
  feld.value = txt; feld.hidden = false; feld.select();
  const knopf = document.getElementById("oe-export");
  const ok = () => { knopf.textContent = "✓ Kopiert"; setTimeout(() => knopf.textContent = "Für Claude Code kopieren", 2000); };
  try { navigator.clipboard.writeText(txt).then(ok, () => { document.execCommand("copy"); ok(); }); }
  catch (e) { try { document.execCommand("copy"); ok(); } catch (e2) {} }
});

// ---------- Kapitalintensität ----------
const KA = D.kapital;
const KI = { capexU: [5, 10], ppeU: [20, 50], band: [0.8, 1.2], spitze: 1.3, expansion: 5, stagnation: 2,
             zyklusJahre: 5, zyklusSchnitt: 0.9, roicHuerde: 10 };

function kapital() {
  KAP_RES = null;
  const sek = document.getElementById("kapital");
  if (!R.umsatz || !R.capex) { sek.hidden = true; return; }
  sek.hidden = false;
  const { start, jahre } = bereich();
  const cut = a => a ? a.slice(start) : jahre.map(() => null);
  const U = serie("umsatz"), CX = serie("capex");
  const PPE = cut(KA && KA.ppe), DA = cut(KA && KA.da);
  const FCF = R.free_cashflow ? serie("free_cashflow") : jahre.map(() => null);
  const NI = R.nettogewinn ? serie("nettogewinn") : jahre.map(() => null);
  const BR = cut(KA && KA.brutto), KUM = cut(KA && KA.kum);
  const ROI = typeof ROR !== "undefined" && ROR ? ROR.roic.slice(start) : jahre.map(() => null);
  const q = (a, b, f = 100) => a.map((v, i) => v != null && b[i] ? v / b[i] * f : null);
  const summe = (a, b) => { const i = a.map((v, k) => k).filter(k => a[k] != null && b[k] != null);
    const sb = i.reduce((s, k) => s + b[k], 0); return i.length && sb > 0 ? i.reduce((s, k) => s + a[k], 0) / sb : null; };

  const cxU = q(CX, U), ppeU = q(PPE, U), cxDa = q(CX, DA, 1), grad = q(KUM, BR);
  const cxUAvg = summe(CX, U) == null ? null : summe(CX, U) * 100;
  const cxDaAvg = summe(CX, DA);
  const gU = cagr(U);
  const pg = gueltig(ppeU), gg = gueltig(grad), lg = gueltig(cxDa);
  const ppeAvg = (() => { const w = ppeU.filter(v => v != null); return w.length ? w.reduce((a, b) => a + b, 0) / w.length : null; })();
  const fcfNi = summe(FCF, NI);
  const roiW = ROI.filter(v => v != null), roiAvg = roiW.length ? roiW.reduce((a, b) => a + b, 0) / roiW.length : null;
  const nDa = cxDa.filter(v => v != null).length;

  // --- Einstufungen
  const stufe = (v, [a, b], t) => v == null ? ["na", "–"] : v < a ? ["good", t[0]] : v <= b ? ["warn", t[1]] : ["bad", t[2]];
  const [c1, s1] = stufe(cxUAvg, KI.capexU, ["kapitalarm", "moderat", "kapitalintensiv"]);
  const [c2, s2] = stufe(ppeAvg, KI.ppeU, ["anlagenarm", "moderat", "anlagenintensiv"]);
  const s3 = cxDaAvg == null ? "–" : cxDaAvg < KI.band[0] ? "Capex < D&A" : cxDaAvg <= KI.band[1] ? "Capex ≈ D&A" : "Capex > D&A";

  // --- Prüfreihenfolge
  const pruef = [];
  let fall = null;
  const letzte = lg ? lg.ende : null;
  // Spitze: höchstes Capex/D&A ≥ 1,3, vor dem letzten Jahr
  let iSp = -1;
  cxDa.forEach((v, i) => { if (v != null && v >= KI.spitze && (iSp < 0 || v > cxDa[iSp])) iSp = i; });
  const iLetzt = (() => { for (let i = cxDa.length - 1; i >= 0; i--) if (cxDa[i] != null) return i; return -1; })();
  if (iSp === iLetzt) iSp = -1;
  const uSeit = iSp >= 0 ? cagr(U.slice(iSp, iLetzt + 1)) : null;
  const capexUnter = letzte != null && (letzte < KI.band[0] || (cxDaAvg != null && cxDaAvg < KI.band[0]));

  if (cxDaAvg == null) {
    fall = ["na", "NICHT BEURTEILBAR", "Für Capex/D&A fehlen die Abschreibungen – den owner-earnings-analyst laufen lassen (liefert D&A ohne Leasing)."];
  } else if (capexUnter) {
    // 1. Substanzverzehr
    const ok1 = gU != null && gU < 0;
    pruef.push(["Substanzverzehr", ok1, gU == null ? "Umsatzwachstum unbekannt" :
      `Umsatz-CAGR ${pct(gU, 1)}${gg && gg.jStart !== gg.jEnde ? ` · Anlagenabnutzung ${pct(gg.start, 0, false)} → ${pct(gg.ende, 0, false)}` : ""}`]);
    if (ok1) fall = ["bad", "▼ SUBSTANZVERZEHR", "Das Unternehmen investiert weniger als es abschreibt, und der Umsatz sinkt. Die Anlagen werden nicht erneuert – Wettbewerbsfähigkeit und künftige Ertragskraft leiden." +
      (gg && gg.ende - gg.start > 2 ? ` Der Anlagenabnutzungsgrad ist von ${pct(gg.start, 0, false)} auf ${pct(gg.ende, 0, false)} gestiegen: Die Anlagen veralten.` : "")];
    // 2. Investitionszyklus
    const genug = nDa >= KI.zyklusJahre;
    const ok2 = !fall && genug && iSp >= 0 && letzte < KI.band[0] && cxDaAvg >= KI.zyklusSchnitt && uSeit != null && uSeit < KI.expansion;
    pruef.push(["Investitionszyklus", ok2, !genug ? `zu wenige Jahre (${nDa}, nötig ${KI.zyklusJahre})` :
      iSp < 0 ? "keine Investitionsspitze (Capex/D&A ≥ 1,3)" :
      `Spitze ${jahre[iSp]} (${fmt(cxDa[iSp], 2)}×), aktuell ${fmt(letzte, 2)}×, Ø ${fmt(cxDaAvg, 2)}×, Umsatz seither ${pct(uSeit, 1)} p.a.`]);
    if (ok2) fall = ["bad", "▼ INVESTITIONSZYKLUS – KAPITALINTENSIV", `Auf die Investitionswelle ${jahre[iSp]} folgen Jahre mit tiefen Capex, ohne dass der Umsatz deutlich gewachsen ist. Über den Zyklus ersetzt das Unternehmen seine Anlagen (Ø ${fmt(cxDaAvg, 2)}×). Vorsicht: Der Free Cashflow im Tal-Jahr sieht zu gut aus – die nächste Welle kommt. Für die Bewertung den Durchschnitt über den ganzen Zyklus verwenden.`];
    // 3. Expansion abgeschlossen
    const ok3 = !fall && iSp >= 0 && uSeit != null && uSeit >= KI.stagnation;
    pruef.push(["Expansion abgeschlossen", ok3, iSp < 0 ? "keine Investitionsspitze" : `Umsatz seit ${jahre[iSp]}: ${pct(uSeit, 1)} p.a.`]);
    if (ok3) fall = ["good", "✓ EXPANSION ABGESCHLOSSEN", `Nach der Investitionsphase um ${jahre[iSp]} sinken die Capex, der Umsatz wächst aber weiter (${pct(uSeit, 1)} p.a.). Die Investitionen tragen Früchte. Wichtig: Beobachten, ob der Umsatz weiter zunimmt – sonst droht Substanzverzehr.`];
    // 4. Kapitalarm
    const fcfOk = fcfNi != null && fcfNi >= 0.8;
    const ok4 = !fall && fcfOk && ((cxUAvg != null && cxUAvg < KI.capexU[0]) || (gU != null && gU > 0));
    pruef.push(["Kapitalarm", ok4, `FCF/Nettogewinn ${fcfNi == null ? "–" : fmt(fcfNi * 100, 0) + " %"} · Capex/Umsatz ${pct(cxUAvg, 1, false)} · Umsatz ${pct(gU, 1)} p.a.`]);
    if (ok4) fall = ["good", "✓ KAPITALARM", "Das Geschäft braucht wenig Investitionen: Der Free Cashflow deckt den Gewinn, und trotz Capex unter den Abschreibungen " +
      (gU > 0 ? "wächst der Umsatz." : "bleibt das Geschäft stabil.") + " Hinweis: Capex < D&A kann auch an Amortisation zugekaufter immaterieller Werte liegen, die nie durch Capex ersetzt wird."];
    if (!fall) fall = ["warn", "! CAPEX UNTER D&A – UNKLAR", "Keines der vier Szenarien trifft eindeutig zu. Einzelne Jahre und die Notizen des Agenten prüfen."];
  } else if (cxDaAvg > KI.band[1]) {
    if (gU != null && gU >= KI.expansion) fall = ["good", "▲ EXPANSION", `Capex über den Abschreibungen (Ø ${fmt(cxDaAvg, 2)}×) bei kräftigem Umsatzwachstum (${pct(gU, 1)} p.a.): Das Unternehmen investiert in Wachstum.`];
    else if (gU != null && gU < KI.stagnation) fall = ["bad", "▼ KAPITALINTENSIV – HOHER ERSATZBEDARF", `Capex über den Abschreibungen (Ø ${fmt(cxDaAvg, 2)}×), obwohl der Umsatz kaum wächst (${pct(gU, 1)} p.a.): Ein grosser Teil fliesst in den Erhalt der Anlagen.`];
    else fall = ["warn", "! CAPEX > D&A – GEMISCHT", `Capex über den Abschreibungen (Ø ${fmt(cxDaAvg, 2)}×) bei moderatem Umsatzwachstum (${pct(gU, 1)} p.a.): teils Wachstum, teils Ersatzbedarf.`];
    if (gU != null && gU >= KI.stagnation && roiAvg != null)
      fall[2] += roiAvg >= KI.roicHuerde ? ` Mit Ø ROIC ${pct(roiAvg, 1, false)} schafft dieses Wachstum Wert.`
        : ` Achtung: Ø ROIC nur ${pct(roiAvg, 1, false)} – das Wachstum verdient seine Kapitalkosten womöglich nicht.`;
  } else {
    fall = ["good", "✓ STABIL – CAPEX ≈ D&A", `Das Unternehmen investiert etwa so viel, wie es abschreibt (Ø ${fmt(cxDaAvg, 2)}×): Die Substanz wird erhalten.` +
      (cxDaAvg > 1.05 ? " Ein Wert leicht über 1 ist bei Inflation normal (Ersatz zu heutigen Preisen)." : "")];
  }
  const j0 = jahre[0], j1 = jahre[jahre.length - 1];
  KAP_RES = { cls: fall[0], kurz: fall[1].replace(/^[✓▼▲!]\s*/, ""), text: fall[2] };
  document.getElementById("kapital-urteil").innerHTML = `<span class="badge ${fall[0]}">${fall[1]}</span><div><h3>Kapitalintensität ${j0}–${j1}</h3><p>${fall[2]}</p></div>`;

  // --- Kennzahlen
  const z = (t, w, s, c) => `<div class="zeile">${t}<b>${w}</b><span class="sicher ${c === "bad" ? "niedrig" : ""}" style="margin-top:6px;display:inline-block">${s}</span></div>`;
  document.getElementById("kapital-kpis").innerHTML =
    z("Ø Capex / Umsatz", pct(cxUAvg, 1, false), s1, c1) +
    z("Ø PPE / Umsatz", pct(ppeAvg, 0, false), pg && pg.jStart !== pg.jEnde ? `${s2} · ${pg.ende - pg.start >= 0 ? "▲" : "▼"} ${fmt(Math.abs(pg.ende - pg.start), 1)} Pp. seit ${pg.jStart}` : s2, c2) +
    z("Ø Capex / D&A", cxDaAvg == null ? "–" : fmt(cxDaAvg, 2) + "×", s3, "") +
    z("Umsatzwachstum", pct(gU, 1), "CAGR im Zeitraum", "") +
    (typeof ROR !== "undefined" && ROR && ROR.ic.some(v => v != null) ? (() => {
      const icb = ROR.basis.slice(start), v = summe(U, icb);
      return v == null ? "" : z("Ø IC Turnover", fmt(v, 2) + "×", v >= 2 ? "kapitalarm" : v >= 1 ? "moderat" : "kapitalintensiv", v < 1 ? "bad" : "");
    })() : "") +
    (gg ? z("Anlagenabnutzungsgrad", pct(gg.ende, 0, false), gg.jStart !== gg.jEnde ? `${gg.ende - gg.start >= 0 ? "▲ älter" : "▼ jünger"} (${pct(gg.start, 0, false)} in ${gg.jStart})` : "kum. Abschr. / Anschaffungskosten", gg.ende - gg.start > 2 ? "bad" : "") : "");

  // --- Prüfreihenfolge anzeigen (nur bei Capex < D&A)
  document.getElementById("kapital-pruef").innerHTML = pruef.length ?
    `<div class="note" style="margin-bottom:6px">Capex unter D&amp;A – Szenarien in Prüfreihenfolge (das erste zutreffende gilt):</div>` +
    pruef.map(([n, ok, t], i) => `<div class="pruef-zeile ${ok ? "ja" : ""}"><b>${i + 1}. ${n}</b> ${ok ? "✓ trifft zu" : "–"}<span>${t}</span></div>`).join("") : "";

  // --- Charts
  const linieH = (lab, wert) => ({ ...linie(lab, jahre.map(() => wert), css("--text-3")), borderDash: [5, 4], pointRadius: 0, pointHoverRadius: 0, borderWidth: 1.2 });
  zeichne("c-cxu", { type: "bar", data: { labels: jahre, datasets: [
    { ...balken("Capex / Umsatz", cxU, css("--s1")), order: 2 }, { ...linieH("5 %", 5), type: "line" }, { ...linieH("10 %", 10), type: "line" }
  ] }, options: basis(v => pct(v, 0, false)) });
  zeichne("c-ppeu", { type: "line", data: { labels: jahre, datasets: [
    linie("PPE / Umsatz", ppeU, css("--s3")), linieH("20 %", 20), linieH("50 %", 50)
  ] }, options: basis(v => pct(v, 0, false)) });
  const cd = basis(v => fmt(v, 1) + "×");
  cd.plugins.tooltip.callbacks.label = c => c.datasetIndex === 0 ? ` Capex / D&A: ${fmt(c.parsed.y, 2)}×  (Capex ${fmt(CX[c.dataIndex])}, D&A ${fmt(DA[c.dataIndex])})` : ` ${c.dataset.label}`;
  zeichne("c-cxda", { type: "bar", data: { labels: jahre, datasets: [
    { ...balken("Capex / D&A", cxDa, cxDa.map(v => v == null ? css("--s1") : v < KI.band[0] ? css("--s2") : v > KI.band[1] ? css("--s7") : css("--s1"))), order: 2 },
    { ...linieH("0,8×", 0.8), type: "line" }, { ...linieH("1,2×", 1.2), type: "line" }
  ] }, options: cd });
  charts["c-cxda"].options.plugins.legend.display = false;
  document.getElementById("kapital-ppe-karte").hidden = !ppeU.some(v => v != null);
  // --- Invested Capital Turnover und EBIT / PPE
  const hatRoic = typeof ROR !== "undefined" && ROR && ROR.ic.some(v => v != null);
  const ICB = hatRoic ? ROR.basis.slice(start) : jahre.map(() => null);
  const ict = U.map((u, i) => u != null && ICB[i] > 0 ? u / ICB[i] : null);
  const ictAvg = summe(U, ICB);
  document.getElementById("kapital-ict-karte").hidden = !ict.some(v => v != null);
  if (ict.some(v => v != null)) {
    const ci = basis(v => fmt(v, 1) + "×");
    ci.plugins.tooltip.callbacks.label = c => ` Umsatz / Ø IC: ${fmt(c.parsed.y, 2)}×  (${fmt(U[c.dataIndex])} / ${fmt(ICB[c.dataIndex])})`;
    zeichne("c-ict", { type: "bar", data: { labels: jahre, datasets: [
      { ...balken("IC Turnover", ict, css("--s1")), order: 2 }, { ...linieH("1×", 1), type: "line" }, { ...linieH("2×", 2), type: "line" }
    ] }, options: ci });
    charts["c-ict"].options.plugins.legend.display = false;
    const ig = gueltig(ict);
    const npm = R.operatives_ergebnis && roiAvg != null && ictAvg ? roiAvg / ictAvg : null;
    document.getElementById("kapital-ict-note").textContent =
      `Ø ${fmt(ictAvg, 2)}× – ${ictAvg >= 2 ? "kapitalarm" : ictAvg >= 1 ? "moderat" : "kapitalintensiv"} (Orientierung: < 1× kapitalintensiv, 1–2× moderat, > 2× kapitalarm)` +
      (ig && ig.jStart !== ig.jEnde ? ` · ${ig.ende >= ig.start ? "steigend – das Kapital wird effizienter genutzt" : "sinkend – jeder Franken Umsatz braucht mehr Kapital"}` : "") +
      (npm != null ? ` · Zusammenhang: ROIC ${pct(roiAvg, 1, false)} = NOPAT-Marge ${pct(npm, 1, false)} × Turnover ${fmt(ictAvg, 2)}×` : "");
  }
  const EB = R.operatives_ergebnis ? serie("operatives_ergebnis") : jahre.map(() => null);
  const ppeVoll = KA && KA.ppe ? KA.ppe : [];
  const ppeAvgJ = jahre.map((j, i) => { const k = start + i, a = ppeVoll[k], v = k > 0 ? ppeVoll[k - 1] : null;
    return a == null ? null : v != null ? (a + v) / 2 : a; });
  const eppe = EB.map((e, i) => e != null && ppeAvgJ[i] > 0 ? e / ppeAvgJ[i] * 100 : null);
  const eppeAvg = summe(EB, ppeAvgJ) == null ? null : summe(EB, ppeAvgJ) * 100;
  document.getElementById("kapital-ebitppe-karte").hidden = !eppe.some(v => v != null);
  if (eppe.some(v => v != null)) {
    zeichne("c-ebitppe", { type: "line", data: { labels: jahre, datasets: [
      linie("EBIT / PPE", eppe, css("--s3")), linieH("10 %", 10), linieH("25 %", 25)
    ] }, options: basis(v => pct(v, 0, false)) });
    const eg = gueltig(eppe);
    document.getElementById("kapital-ebitppe-note").textContent =
      `Ø ${pct(eppeAvg, 1, false)} – ${eppeAvg > 25 ? "hoch: die Anlagen verdienen viel" : eppeAvg >= 10 ? "mittel" : "tief: viel Anlagevermögen für wenig Ertrag"}` +
      (eg && eg.jStart !== eg.jEnde ? ` · ${eg.ende >= eg.start ? "steigend" : "fallend"} (${pct(eg.start, 0, false)} → ${pct(eg.ende, 0, false)})` : "") +
      " · vor Steuern, daher nicht direkt mit dem ROIC vergleichbar";
  }
  // --- FCF vs. Nettogewinn (gleiche Rechnung wie Tab Gewinnqualität)
  fcfVsNi("k");

  document.getElementById("kapital-reinv-karte").hidden = !hatRoic;
  if (hatRoic) reinvest(start, jahre, "k");
  const hatGrad = grad.some(v => v != null);
  document.getElementById("kapital-grad-karte").hidden = !hatGrad;
  if (hatGrad) zeichne("c-grad", { type: "line", data: { labels: jahre, datasets: [linie("Anlagenabnutzungsgrad", grad, css("--s5"))] },
    options: basis(v => pct(v, 0, false)) });
  document.getElementById("kapital-quelle").textContent =
    `PPE: ${KA && KA.ppe_quelle ? KA.ppe_quelle : "keine Daten"} · D&A: ${KA && KA.da_quelle ? KA.da_quelle : "keine Daten"}`;
  if (KA && KA.notizen && KA.notizen.trim()) {
    document.getElementById("kapital-notizen").innerHTML = mdListe(KA.notizen);
    document.getElementById("kapital-notizen-karte").hidden = false;
  }
}

// ---------- Tabs ----------
const TABS = [   // [id, Name, Inhalt, Gruppe in der Seitenleiste]
  ["buffett", "Buffett-Check", () => [document.getElementById("buffett")], "Überblick"],
  ["uebersicht", "Übersicht", () => [document.getElementById("kpis"), document.getElementById("urteil"), document.querySelector(".wrap > section.grid"), document.getElementById("anwendbar")], "Überblick"],
  ["gmod", "Geschäftsmodell", () => [document.getElementById("gmod")], "Überblick"],
  ["qualitaet", "Gewinnqualität", () => [document.getElementById("fcfni"), document.getElementById("epsroe"), document.getElementById("bvps")], "Qualität des Geschäfts"],
  ["kapital", "Kapitalintensität", () => [document.getElementById("kapital")], "Qualität des Geschäfts"],
  ["roic", "Kapitalrendite (ROIC)", () => [document.getElementById("roic")], "Qualität des Geschäfts"],
  ["roiic", "ROIIC", () => [document.getElementById("roiic")], "Qualität des Geschäfts"],
  ["kbw", "Kapitalbedarf Wachstum", () => [document.getElementById("kbw")], "Qualität des Geschäfts"],
  ["preis", "Preissetzungsmacht", () => [document.getElementById("preis")], "Qualität des Geschäfts"],
  ["segmente", "Segmente", () => [document.getElementById("segmente")], "Qualität des Geschäfts"],
  ["mgmt", "Management", () => [document.getElementById("mgmt")], "Qualität des Geschäfts"],
  ["vs", "Verschuldung", () => [document.getElementById("vs")], "Finanzkraft"],
  ["liq", "Liquidität", () => [document.getElementById("liq")], "Finanzkraft"],
  ["oe", "Owner Earnings", () => [document.getElementById("oe")], "Bewertung"],
  ["iw", "Innerer Wert", () => [document.getElementById("iw")], "Bewertung"],
  ["zahlen", "Alle Zahlen", () => [document.getElementById("tabelle").closest(".card")], "Daten"],
];
const TABKEY = "tab-" + D.ticker;
let aktiverTab = null;

function tabsAufbauen() {
  const nav = document.getElementById("tabs"), footer = document.querySelector(".wrap > footer");
  // Seitenleiste links, Inhalt rechts
  const layout = document.createElement("div"), bereichEl = document.createElement("div");
  layout.className = "tab-layout"; bereichEl.className = "tab-inhalt";
  nav.before(layout); layout.append(nav, bereichEl);
  let gruppe = null;
  for (const [id, name, inhalt, gr] of TABS) {
    if (gr && gr !== gruppe) { gruppe = gr; const h = document.createElement("div"); h.className = "tab-gruppe"; h.textContent = gr; h.dataset.gruppe = gr; nav.appendChild(h); }
    const panel = document.createElement("div");
    panel.className = "tab-panel"; panel.id = "tab-" + id; panel.setAttribute("role", "tabpanel");
    panel.hidden = true;
    for (const el of inhalt()) if (el) panel.appendChild(el);
    bereichEl.appendChild(panel);
    const b = document.createElement("button");
    b.type = "button"; b.textContent = name; b.dataset.tab = id; if (gr) b.dataset.gruppe = gr;
    b.setAttribute("role", "tab"); b.setAttribute("aria-controls", panel.id);
    b.addEventListener("click", () => zeigeTab(id, true));
    nav.appendChild(b);
  }
  nav.addEventListener("keydown", e => {
    if (!["ArrowRight", "ArrowLeft", "ArrowDown", "ArrowUp"].includes(e.key)) return;
    e.preventDefault();
    const sichtbar = [...nav.querySelectorAll("button:not([hidden])")];
    const i = sichtbar.indexOf(document.activeElement);
    if (i < 0) return;
    const vor = e.key === "ArrowRight" || e.key === "ArrowDown";
    const n = sichtbar[(i + (vor ? 1 : -1) + sichtbar.length) % sichtbar.length];
    n.focus(); zeigeTab(n.dataset.tab, true);
  });
  window.addEventListener("hashchange", () => { const h = location.hash.slice(1); if (h && h !== aktiverTab) zeigeTab(h, false); });
}

function tabsSichtbarkeit() {
  // Tabs ohne Inhalt ausblenden (z. B. Segmente, wenn der Agent noch nicht gelaufen ist)
  for (const [id] of TABS) {
    const panel = document.getElementById("tab-" + id);
    const leer = [...panel.children].every(el => el.hidden || el.classList.contains("q-sek") || el.classList.contains("q-hinweis"));
    document.querySelector(`#tabs button[data-tab="${id}"]`).hidden = leer;
  }
  for (const h of document.querySelectorAll("#tabs .tab-gruppe"))
    h.hidden = ![...document.querySelectorAll(`#tabs button[data-gruppe="${h.dataset.gruppe}"]`)].some(b => !b.hidden);
  if (!aktiverTab) {
    let start = location.hash.slice(1);
    if (!start) try { start = localStorage.getItem(TABKEY) || ""; } catch (e) {}
    zeigeTab(start || "uebersicht", false);
  } else if (document.querySelector(`#tabs button[data-tab="${aktiverTab}"]`).hidden) zeigeTab("uebersicht", false);
}

function zeigeTab(id, vonNutzerin) {
  const knopf = document.querySelector(`#tabs button[data-tab="${id}"]`);
  if (!knopf || knopf.hidden) id = "uebersicht";
  aktiverTab = id;
  for (const [t] of TABS) {
    document.getElementById("tab-" + t).hidden = t !== id;
    document.querySelector(`#tabs button[data-tab="${t}"]`).setAttribute("aria-selected", t === id);
  }
  try { localStorage.setItem(TABKEY, id); } catch (e) {}
  if (vonNutzerin) {
    history.replaceState(null, "", "#" + id);
    const nav = document.getElementById("tabs");
    if (nav.getBoundingClientRect().top < 0 || window.scrollY > nav.offsetTop) window.scrollTo({ top: nav.offsetTop, behavior: "auto" });
  }
  // Charts in einem vorher versteckten Tab an die Grösse anpassen
  requestAnimationFrame(() => Object.values(charts).forEach(c => { try { c.resize(); } catch (e) {} }));
}

// ---------- Vergleich mit Konkurrenz ----------
const KO = D.konkurrenz;
const VK = [  // Kennzahl, Anzeige, Format, was heisst "kapitalintensiver"
  ["capexU", "Capex / Umsatz", v => pct(v, 1, false), "hoch"],
  ["ppeU", "PPE / Umsatz", v => pct(v, 0, false), "hoch"],
  ["capexDa", "Capex / D&A", v => v == null ? "–" : fmt(v, 2) + "×", null],
  ["ict", "IC Turnover*", v => v == null ? "–" : fmt(v, 2) + "×", "tief"],
  ["ebitPpe", "EBIT / PPE", v => pct(v, 0, false), "tief"],
  ["fcfNi", "FCF / Nettogewinn", v => pct(v, 0, false), "tief"],
];

function vergleichsKennzahlen(r, start) {
  const c = k => r[k] ? r[k].slice(start) : [];
  const U = c("umsatz"), EB = c("ebit"), NI = c("ni"), FCF = c("fcf"), CX = c("capex"), DA = c("da"),
        PPE = c("ppe"), EK = c("ek"), NFS = c("nfs");
  const IC = U.map((_, i) => EK[i] != null && NFS[i] != null ? EK[i] + NFS[i] : null);
  const s2 = (a, b, f = 1) => { const i = a.map((_, k) => k).filter(k => a[k] != null && b[k] != null);
    const sb = i.reduce((s, k) => s + b[k], 0); return i.length && sb > 0 ? i.reduce((s, k) => s + a[k], 0) / sb * f : null; };
  return { capexU: s2(CX, U, 100), ppeU: s2(PPE, U, 100), capexDa: s2(CX, DA), ict: s2(U, IC),
           ebitPpe: s2(EB, PPE, 100), fcfNi: s2(FCF, NI, 100), jahre: U.filter(v => v != null).length };
}

function konkurrenz() {
  const karte = document.getElementById("kapital-peer-karte");
  if (!KO || (!KO.firmen.length && !KO.vorschlaege.length)) { karte.hidden = true; return; }
  karte.hidden = false;
  const { start, jahre } = bereich();
  const haupt = { ticker: D.ticker, firma: D.firma, ...vergleichsKennzahlen(KO.haupt, start), haupt: true };
  const peers = KO.firmen.map(f => ({ ticker: f.ticker, firma: f.firma, ...vergleichsKennzahlen(f.reihen, start) }))
    .filter(p => p.jahre > 0);
  const median = {};
  for (const [k] of VK) median[k] = (() => { const w = peers.map(p => p[k]).filter(v => v != null).sort((a, b) => a - b);
    if (!w.length) return null; const m = Math.floor(w.length / 2); return w.length % 2 ? w[m] : (w[m - 1] + w[m]) / 2; })();

  // --- Urteil: bei wie vielen Kennzahlen ist die Firma kapitalintensiver als der Median?
  const geprueft = VK.filter(([k, , , r]) => r && haupt[k] != null && median[k] != null);
  const mehr = geprueft.filter(([k, , , r]) => r === "hoch" ? haupt[k] > median[k] : haupt[k] < median[k]);
  let h;
  if (!peers.length) {
    h = `<span class="badge na">NOCH KEINE KONKURRENZDATEN</span><div><h3>Wettbewerber vorgeschlagen – Berichte fehlen noch</h3>
      <p>Lade die Geschäftsberichte der Konkurrenten in den Ordner <code>berichte</code> und gib in Claude Code <code>/konkurrenz ${esc(D.ticker)}</code> ein.</p></div>`;
  } else {
    const anteil = mehr.length / Math.max(geprueft.length, 1);
    const [cls, lab] = anteil >= 0.6 ? ["bad", "▼ KAPITALINTENSIVER ALS DIE KONKURRENZ"] : anteil <= 0.4 ? ["good", "✓ KAPITALÄRMER ALS DIE KONKURRENZ"] : ["warn", "! IM BRANCHENSCHNITT"];
    h = `<span class="badge ${cls}">${lab}</span><div><h3>${esc(D.firma)} ist bei ${mehr.length} von ${geprueft.length} Kennzahlen kapitalintensiver als der Median von ${peers.length} Konkurrent${peers.length > 1 ? "en" : ""}</h3>
      <p>${mehr.length ? "Kapitalintensiver bei: " + mehr.map(([, n]) => n.replace("*", "")).join(", ") + "." : "Bei keiner Kennzahl kapitalintensiver als der Median."} Zeitraum ${jahre[0]}–${jahre[jahre.length - 1]}, Summen über die verfügbaren Jahre.</p></div>`;
  }
  document.getElementById("peer-urteil").innerHTML = h;

  // --- Tabelle
  const zeilen = [haupt, ...peers];
  const pfeil = (k, r) => { if (!r || haupt[k] == null || median[k] == null) return "";
    const intensiver = r === "hoch" ? haupt[k] > median[k] : haupt[k] < median[k];
    return intensiver ? ' <span class="schloss" title="kapitalintensiver als der Median">▼</span>' : ' <span class="geaendert" style="background:var(--good-bg);color:var(--good)" title="kapitalärmer als der Median">✓</span>'; };
  let t = `<thead><tr><th>Firma</th>${VK.map(([, n]) => `<th>${n}</th>`).join("")}<th>Jahre</th></tr></thead><tbody>`;
  for (const z of zeilen) t += `<tr${z.haupt ? ' class="summe"' : ""}><td>${esc(z.firma)} <span class="ticker" style="font-size:12px">${esc(z.ticker)}</span></td>` +
    VK.map(([k, , f, r]) => `<td>${f(z[k])}${z.haupt ? pfeil(k, r) : ""}</td>`).join("") + `<td>${z.jahre}</td></tr>`;
  if (peers.length) t += `<tr class="gruppe"><td>Median Konkurrenz</td>${VK.map(([k, , f]) => `<td>${f(median[k])}</td>`).join("")}<td></td></tr>`;
  document.getElementById("peer-tabelle").innerHTML = t + "</tbody>";

  // --- Chart je Kennzahl
  const sel = document.getElementById("peer-kennzahl");
  if (!sel.options.length) sel.innerHTML = VK.map(([k, n]) => `<option value="${k}">${n.replace("*", "")}</option>`).join("");
  const k = sel.value, def = VK.find(x => x[0] === k);
  const werte = zeilen.map(z => z[k]);
  const cp = basis(v => k === "capexDa" || k === "ict" ? fmt(v, 1) + "×" : pct(v, 0, false));
  cp.plugins.legend.display = false;
  cp.plugins.tooltip.callbacks.label = c => c.datasetIndex === 0 ? ` ${def[2](c.parsed.y)}` : ` Median Konkurrenz: ${def[2](median[k])}`;
  zeichne("c-peer", { type: "bar", data: { labels: zeilen.map(z => z.ticker), datasets: [
    { ...balken(def[1], werte, zeilen.map(z => z.haupt ? css("--s1") : css("--s-grau"))), order: 2 },
    ...(median[k] != null ? [{ ...linie("Median", zeilen.map(() => median[k]), css("--text-1")), type: "line", borderDash: [5, 4], pointRadius: 0, pointHoverRadius: 0, borderWidth: 1.5 }] : [])
  ] }, options: cp });
  document.getElementById("peer-chart-note").textContent = def[3] === "hoch" ? "Höher = kapitalintensiver" :
    def[3] === "tief" ? "Tiefer = kapitalintensiver" : "Kein besser/schlechter – zeigt, ob mehr investiert als abgeschrieben wird";

  // --- Vorschläge ohne Daten
  const offen = KO.vorschlaege.filter(v => !peers.some(p => p.ticker === v.ticker));
  document.getElementById("peer-vorschlaege").innerHTML = offen.length ?
    `<h4>Vom Agenten vorgeschlagen – noch keine Daten</h4><ul>${offen.map(v => `<li><strong>${esc(v.firma)}</strong> (${esc(v.ticker)}) – ${esc(v.begruendung)}${v.quelle ? ` <span style="color:var(--text-3);font-size:12px">${esc(v.quelle)}</span>` : ""}</li>`).join("")}</ul>
     <p style="margin:6px 0 0;color:var(--text-2);font-size:13px">Berichte als z. B. <code>${esc(offen[0].ticker)}_AR_2024.pdf</code> in <code>berichte</code> legen, dann in Claude Code <code>/konkurrenz ${esc(D.ticker)}</code>.</p>` : "";
  document.getElementById("peer-notizen").innerHTML = KO.notizen && KO.notizen.trim() ? mdListe(KO.notizen) : "";
}
document.getElementById("peer-kennzahl").addEventListener("change", konkurrenz);

// ---------- ROIIC ----------
let ROIIC_LAG = 0;
try { ROIIC_LAG = +(localStorage.getItem("roiic-lag-" + D.ticker) || 0); } catch (e) {}

function roiic() {
  const sek = document.getElementById("roiic");
  const ok = typeof ROR !== "undefined" && ROR && ROR.ic.some(v => v != null);
  sek.hidden = !ok;
  if (!ok) return;
  const { start, jahre } = bereich();
  const L = ROIIC_LAG, N = D.jahre.length, NP = ROR.nopat, IC = ROR.ic, RO = ROR.roic;
  const H = D.roic && D.roic.huerde ? D.roic.huerde : 10;
  document.getElementById("roiic-lag").value = String(L);
  const folge = (a, b) => D.jahre[b] - D.jahre[a] === b - a;   // lückenlose Jahre
  // ROIIC über k Jahre bis Index i: ΔNOPAT(i-k → i) / ΔIC(i-k-L → i-L)
  const roiicK = (i, k) => {
    const a = i - k, ia = a - L, ib = i - L;
    if (a < 0 || ia < 0 || !folge(ia, i)) return { r: null };
    const dn = NP[i] != null && NP[a] != null ? NP[i] - NP[a] : null;
    const di = IC[ib] != null && IC[ia] != null ? IC[ib] - IC[ia] : null;
    if (dn == null || di == null) return { r: null, dn, di };
    if (di <= 0) return { r: null, dn, di, frei: true };
    const klein = IC[ib] ? di / IC[ib] < 0.01 : false;   // < 1 % des Kapitals → instabil
    return { r: dn / di * 100, dn, di, klein };
  };
  const jahr1 = [...Array(N).keys()].map(i => roiicK(i, 1));
  const roll3 = [...Array(N).keys()].map(i => roiicK(i, 3));

  // --- Zeitraum: erstes bis letztes Jahr im Filter mit Daten
  const idx = [...Array(N).keys()].filter(i => i >= start && NP[i] != null && IC[i] != null);
  let per = { r: null };
  if (idx.length >= 2 + L) {
    // Mit Verzögerung beginnt der Gewinnvergleich ein Jahr später (das Kapital des Startjahres wirkt im Folgejahr)
    const a = idx[0] + L, b = idx[idx.length - 1];
    per = roiicK(b, b - a);
    per.j0 = D.jahre[a]; per.j1 = D.jahre[b];
  }
  const roW = RO.slice(start).filter(v => v != null);
  const roAvg = roW.length ? roW.reduce((x, y) => x + y, 0) / roW.length : null;

  // --- Urteil
  let cls, lab, satz;
  if (per.r == null && per.frei) {
    [cls, lab, satz] = ["na", "KAPITAL FREIGESETZT", `Das Invested Capital ist von ${per.j0} bis ${per.j1} gesunken (${fmt(per.di)}). Ein ROIIC ist dann nicht sinnvoll. NOPAT hat sich im selben Zeitraum um ${fmt(per.dn)} verändert.`];
  } else if (per.r == null) {
    [cls, lab, satz] = ["na", "NICHT BERECHENBAR", "Für den gewählten Zeitraum fehlen NOPAT oder Invested Capital (mindestens zwei Jahre nötig; mit Verzögerung ein Jahr mehr)."];
  } else if (per.r < 0) {
    [cls, lab, satz] = ["bad", "▼ MEHR KAPITAL, WENIGER GEWINN", "Das Unternehmen hat zusätzliches Kapital investiert, der operative Gewinn ist aber gesunken. Das neue Kapital hat bisher keine Rendite gebracht – oder das bestehende Geschäft hat an Ertragskraft verloren."];
  } else if (per.r < H) {
    [cls, lab, satz] = ["bad", "▼ NEUES KAPITAL VERDIENT SEINE KOSTEN NICHT", `Jeder zusätzlich investierte Franken bringt nur ${pct(per.r, 1, false)} mehr NOPAT – weniger als die Orientierungsmarke von ${H} %. Wachstum auf diesem Weg vernichtet eher Wert.`];
  } else if (roAvg != null && per.r < roAvg) {
    [cls, lab, satz] = ["warn", "! RENTABEL, ABER UNTER DEM BISHERIGEN ROIC", `Das neue Kapital verdient ${pct(per.r, 1, false)} – über ${H} %, aber unter dem Ø ROIC von ${pct(roAvg, 1, false)}. Der ROIC wird tendenziell sinken, je mehr investiert wird.`];
  } else {
    [cls, lab, satz] = ["good", "✓ NEUES KAPITAL VERDIENT MEHR ALS DAS BESTEHENDE", `Jeder zusätzlich investierte Franken bringt ${pct(per.r, 1, false)} mehr NOPAT${roAvg != null ? ` – mehr als der Ø ROIC von ${pct(roAvg, 1, false)}` : ""}. Das spricht für einen Burggraben mit Wachstumsmöglichkeiten: Reinvestieren schafft Wert.`];
  }
  document.getElementById("roiic-urteil").innerHTML = `<span class="badge ${cls}">${lab}</span><div>
    <h3>${per.r == null ? "ROIIC" : `ROIIC ${per.j0}–${per.j1}: ${pct(per.r, 1, false)}`}</h3><p>${satz}</p></div>`;

  const z = (t, w, s) => `<div class="zeile">${t}<b>${w}</b>${s ? `<span style="font-size:12px;color:var(--text-3)">${s}</span>` : ""}</div>`;
  document.getElementById("roiic-kpis").innerHTML =
    z(`ROIIC ${per.j0 || ""}–${per.j1 || ""}`, per.r == null ? "–" : pct(per.r, 1, false), per.dn != null && per.di != null ? `ΔNOPAT ${fmt(per.dn)} / ΔIC ${fmt(per.di)}` : "") +
    z("Ø ROIC im Zeitraum", pct(roAvg, 1, false), "Rendite auf das gesamte Kapital") +
    z("ROIIC − ROIC", per.r != null && roAvg != null ? (per.r - roAvg >= 0 ? "+" : "") + fmt(per.r - roAvg, 1) + " Pp." : "–", per.r != null && roAvg != null ? (per.r >= roAvg ? "ROIC dürfte steigen" : "ROIC dürfte sinken") : "") +
    z("Orientierung", H + " %", "grobe Marke für Kapitalkosten");

  // --- Chart: rollierender 3-Jahres-ROIIC, ROIC, Orientierung
  const c = a => a.slice(start);
  const r3 = c(roll3.map(x => x.r)), r1 = c(jahr1.map(x => x.r));
  const grenze = v => v == null ? null : Math.max(-100, Math.min(150, v));
  const cr = basis(v => pct(v, 0, false));
  cr.plugins.tooltip.callbacks.label = ctx => {
    if (ctx.datasetIndex === 0) { const x = roll3[start + ctx.dataIndex]; return ` ROIIC 3 Jahre: ${pct(x.r, 1, false)}  (ΔNOPAT ${fmt(x.dn)} / ΔIC ${fmt(x.di)})`; }
    if (ctx.datasetIndex === 1) { const x = jahr1[start + ctx.dataIndex]; return ` ROIIC Jahr: ${pct(x.r, 1, false)}${x.r != null && (x.r > 150 || x.r < -100) ? " (im Chart abgeschnitten)" : ""}`; }
    return ` ${ctx.dataset.label}: ${pct(ctx.parsed.y, 1, false)}`;
  };
  zeichne("c-roiic", { type: "bar", data: { labels: jahre, datasets: [
    { ...linie("ROIIC 3 Jahre rollierend", r3.map(grenze), css("--s1")), type: "line", order: 1, borderWidth: 2.5 },
    { ...balken("ROIIC einzelnes Jahr", r1.map(grenze), css("--s-grau")), order: 3 },
    { ...linie("ROIC", c(RO), css("--s2")), type: "line", order: 2 },
    { ...linie(`Orientierung ${H} %`, jahre.map(() => H), css("--text-3")), type: "line", borderDash: [5, 4], pointRadius: 0, pointHoverRadius: 0, borderWidth: 1.2, order: 0 }
  ] }, options: cr });

  // --- Tabelle
  let t = `<thead><tr><th>Jahr</th><th>NOPAT</th><th>ΔNOPAT</th><th>Invested Capital</th><th>ΔIC${L ? " (Vorjahr)" : ""}</th>
    <th>ROIIC Jahr</th><th>ROIIC 3 J.</th><th>ROIC</th><th style="text-align:left">Hinweis</th></tr></thead><tbody>`;
  for (let i = N - 1; i >= start; i--) {
    if (NP[i] == null && IC[i] == null) continue;
    const x = jahr1[i], y = roll3[i];
    const hin = x.frei ? "Kapital freigesetzt (ΔIC ≤ 0)" : x.klein ? "ΔIC < 1 % des Kapitals – Wert instabil" : NP[i] != null && NP[i] <= 0 ? "NOPAT negativ" : "";
    t += `<tr><td>${D.jahre[i]}</td><td>${fmt(NP[i])}</td><td class="${x.dn < 0 ? "neg" : ""}">${x.dn == null ? "–" : (x.dn > 0 ? "+" : "") + fmt(x.dn)}</td>
      <td>${fmt(IC[i])}</td><td class="${x.di < 0 ? "neg" : ""}">${x.di == null ? "–" : (x.di > 0 ? "+" : "") + fmt(x.di)}</td>
      <td class="${x.r < 0 ? "neg" : ""}">${pct(x.r, 0, false)}</td><td class="${y.r < 0 ? "neg" : ""}"><strong>${pct(y.r, 0, false)}</strong></td>
      <td>${pct(RO[i], 1, false)}</td><td class="links" style="font-size:12px">${hin}</td></tr>`;
  }
  document.getElementById("roiic-tabelle").innerHTML = t + "</tbody>";
  document.getElementById("roiic-hinweis").textContent =
    "Einzelne Jahre schwanken stark: Wird in einem Jahr wenig investiert, entstehen extreme Werte. Aussagekräftig sind der rollierende 3-Jahres-Wert und der Wert über den ganzen Zeitraum. " +
    "Das Startjahr prägt das Ergebnis: Beginnt der Zeitraum in einem schwachen Jahr (z. B. Krise), wirkt der ROIIC zu gut. Akquisitionen erhöhen das Kapital sofort, der Gewinn folgt oft erst später – dafür gibt es die Option „1 Jahr Verzögerung“.";
}
document.getElementById("roiic-lag").addEventListener("change", e => {
  ROIIC_LAG = +e.target.value;
  try { localStorage.setItem("roiic-lag-" + D.ticker, ROIIC_LAG); } catch (x) {}
  roiic();
});

// ---------- Preissetzungsmacht ----------
const PR = D.preis;

function pvZeilen() {
  // Preis ergänzen, wenn nur Umsatz und Menge bekannt sind
  return (PR && PR.pv ? PR.pv : []).map(r => {
    let preis = r.preis, berechnet = false;
    if (preis == null && r.umsatz_veraenderung != null && r.volumen != null) {
      preis = r.umsatz_veraenderung - r.volumen - (r.waehrung || 0) - (r.portfolio || 0) - (r.sonstiges || 0);
      berechnet = true;
    }
    return { ...r, preis, berechnet: berechnet || r.preis_berechnet };
  });
}

function preis() {
  PREIS_RES = null;
  const sek = document.getElementById("preis");
  const hatMargen = R.umsatz && (R.bruttogewinn || R.operatives_ergebnis);
  if (!hatMargen) { sek.hidden = true; return; }
  sek.hidden = false;
  const { start, jahre } = bereich();
  const U = serie("umsatz");
  const gm = R.bruttogewinn ? ratio(serie("bruttogewinn"), U) : jahre.map(() => null);
  const om = R.operatives_ergebnis ? ratio(serie("operatives_ergebnis"), U) : jahre.map(() => null);
  const ro = typeof ROR !== "undefined" && ROR ? ROR.roic.slice(start) : jahre.map(() => null);
  const stats = w => { const v = w.filter(x => x != null); if (!v.length) return null;
    const m = v.reduce((a, b) => a + b, 0) / v.length;
    const sd = Math.sqrt(v.reduce((a, b) => a + (b - m) ** 2, 0) / v.length);
    const g = gueltig(w); return { m, sd, min: Math.min(...v), max: Math.max(...v), trend: g.ende - g.start, j0: g.jStart, j1: g.jEnde, n: v.length }; };
  const sG = stats(gm), sO = stats(om), sR = stats(ro);

  // --- Menge vs. Preis (Konzern)
  const alle = pvZeilen();
  const konz = alle.filter(r => /^(konzern|gesamt|group|total)$/i.test(String(r.ebene).trim()));
  const pvJ = jahre.map(j => konz.find(r => r.jahr === j) || null);
  const pr = pvJ.filter(r => r && r.preis != null);
  const prAvg = pr.length ? pr.reduce((a, r) => a + r.preis, 0) / pr.length : null;
  const prPos = pr.filter(r => r.preis >= 0).length;
  const volRueck = pr.filter(r => r.volumen != null && r.volumen < 0);
  const gehalten = volRueck.filter(r => r.preis >= 0).length;

  // --- Aussagen
  const aus = (PR && PR.aussagen) ? PR.aussagen : [];
  const nPos = aus.filter(a => a.richtung === "positiv").length, nNeg = aus.filter(a => a.richtung === "negativ").length;

  // --- Prüfliste
  const P = [];
  const add = (name, wert, text) => P.push([name, wert, text]);
  add("Bruttomarge stabil oder steigend", sG ? (sG.trend >= -1 && sG.sd <= 3 ? 1 : 0) : null,
    sG ? `Ø ${pct(sG.m, 1, false)}, Schwankung ±${fmt(sG.sd, 1)} Pp., ${sG.trend >= 0 ? "+" : ""}${fmt(sG.trend, 1)} Pp. seit ${sG.j0}` : "keine Bruttogewinn-Daten");
  add("Bruttomarge hoch (> 40 %)", sG ? (sG.m > 40 ? 1 : sG.m >= 25 ? 0.5 : 0) : null,
    sG ? `Ø ${pct(sG.m, 1, false)} – branchenabhängig, im Konkurrenzvergleich prüfen` : "–");
  add("Operative Marge stabil oder steigend", sO ? (sO.trend >= -1 && sO.sd <= 3 ? 1 : 0) : null,
    sO ? `Ø ${pct(sO.m, 1, false)}, Schwankung ±${fmt(sO.sd, 1)} Pp., ${sO.trend >= 0 ? "+" : ""}${fmt(sO.trend, 1)} Pp. seit ${sO.j0}` : "–");
  add("ROIC hoch (≥ 15 %)", sR ? (sR.m >= 15 ? 1 : sR.m >= 10 ? 0.5 : 0) : null,
    sR ? `Ø ROIC ${pct(sR.m, 1, false)}` : "keine ROIC-Daten");
  add("Preise steigen (auch bei sinkender Menge)", pr.length ? (prAvg >= 1 && prPos >= pr.length * 2 / 3 ? 1 : prAvg < 0 ? 0 : 0.5) : null,
    pr.length ? `Ø Preiseffekt ${pct(prAvg, 1)} p.a., ${prPos} von ${pr.length} Jahren ≥ 0` +
      (volRueck.length ? ` · in ${gehalten} von ${volRueck.length} Jahren mit Mengenrückgang Preise gehalten oder erhöht` : "") : "keine Zerlegung Menge/Preis im Bericht");
  add("Aussagen im Bericht", aus.length ? (nPos > nNeg ? 1 : nNeg > nPos ? 0 : 0.5) : null,
    aus.length ? `${nPos} positiv, ${nNeg} negativ, ${aus.length - nPos - nNeg} neutral` : "keine Aussagen erfasst");
  const bewertet = P.filter(p => p[1] != null);
  const score = bewertet.length ? bewertet.reduce((a, p) => a + p[1], 0) / bewertet.length : null;
  let cls, lab, satz;
  if (score == null) [cls, lab, satz] = ["na", "NICHT BEURTEILBAR", "Zu wenige Daten."];
  else if (score >= 0.67) [cls, lab, satz] = ["good", "✓ HINWEISE AUF STARKE PREISSETZUNGSMACHT", "Margen und Rendite halten sich, und die Preise lassen sich durchsetzen – ein typisches Zeichen für einen Burggraben (Marke, Spezialisierung, Wechselkosten)."];
  else if (score <= 0.34) [cls, lab, satz] = ["bad", "▼ SCHWACHE PREISSETZUNGSMACHT", "Margen schwanken oder sinken, und Preise lassen sich kaum durchsetzen – das Unternehmen ist eher Preisnehmer, typisch für austauschbare Produkte oder Überkapazitäten."];
  else [cls, lab, satz] = ["warn", "! GEMISCHTES BILD", "Teils Hinweise auf Preissetzungsmacht, teils nicht. Die Prüfliste zeigt, wo die Schwächen liegen; die Aussagen des Managements helfen bei der Einordnung."];
  PREIS_RES = score == null ? null : { cls, kurz: { good: "Hinweise auf starke Preissetzungsmacht", bad: "Schwache Preissetzungsmacht", warn: "Gemischtes Bild" }[cls] };
  document.getElementById("preis-urteil").innerHTML = `<span class="badge ${cls}">${lab}</span><div>
    <h3>${score == null ? "Preissetzungsmacht" : `${fmt(score * bewertet.length, 1).replace(".0", "")} von ${bewertet.length} Kriterien erfüllt`}</h3><p>${satz}</p></div>`;
  document.getElementById("preis-pruef").innerHTML = `<div class="note" style="margin-bottom:6px">Prüfliste (✓ erfüllt · ½ teilweise · ✗ nicht erfüllt · – keine Daten)</div>` +
    P.map(([n, w, t]) => `<div class="pruef-zeile ${w === 1 ? "ja" : ""}"><b>${w == null ? "–" : w === 1 ? "✓" : w === 0.5 ? "½" : "✗"} ${n}</b><span>${t}</span></div>`).join("");

  const z = (t, w, s) => `<div class="zeile">${t}<b>${w}</b>${s ? `<span style="font-size:12px;color:var(--text-3)">${s}</span>` : ""}</div>`;
  document.getElementById("preis-kpis").innerHTML =
    z("Ø Bruttomarge", sG ? pct(sG.m, 1, false) : "–", sG ? `Spanne ${pct(sG.min, 1, false)} – ${pct(sG.max, 1, false)}` : "") +
    z("Ø Operative Marge", sO ? pct(sO.m, 1, false) : "–", sO ? `Spanne ${pct(sO.min, 1, false)} – ${pct(sO.max, 1, false)}` : "") +
    z("Ø ROIC", sR ? pct(sR.m, 1, false) : "–", sR ? `Spanne ${pct(sR.min, 1, false)} – ${pct(sR.max, 1, false)}` : "") +
    z("Ø Preiseffekt", pr.length ? pct(prAvg, 1) : "–", pr.length ? `p.a., ${pr.length} Jahre${pr.some(r => r.berechnet) ? ", teils berechnet" : ""}` : "nicht im Bericht");

  // --- Charts
  const linieH = (lab, w) => ({ ...linie(lab, jahre.map(() => w), css("--text-3")), borderDash: [5, 4], pointRadius: 0, pointHoverRadius: 0, borderWidth: 1.2 });
  zeichne("c-pm-margen", { type: "line", data: { labels: jahre, datasets: [
    linie("Bruttomarge", gm, css("--s1")), linie("Operative Marge (EBIT)", om, css("--s2"))
  ] }, options: basis(v => pct(v, 0, false)) });
  const hatRo = ro.some(v => v != null);
  document.getElementById("preis-roic-karte").hidden = !hatRo;
  if (hatRo) zeichne("c-pm-roic", { type: "line", data: { labels: jahre, datasets: [
    linie("ROIC", ro, css("--s1")), linieH("10 %", 10), linieH("15 %", 15)
  ] }, options: basis(v => pct(v, 0, false)) });

  const hatPv = konz.length > 0;
  document.getElementById("preis-pv-karte").hidden = !hatPv && !alle.length;
  if (hatPv) {
    const reihe = k => pvJ.map(r => r && r[k] != null ? r[k] : null);
    const cp = basis(v => pct(v, 0));
    cp.scales.x.stacked = true; cp.scales.y.stacked = true;
    cp.plugins.tooltip.callbacks.label = c => {
      const r = pvJ[c.dataIndex]; if (c.dataset.stack === "u") return ` Umsatz gesamt: ${pct(c.parsed.y, 1)}`;
      return ` ${c.dataset.label}: ${pct(c.parsed.y, 1)}${c.dataset.label === "Preis" && r && r.berechnet ? " (berechnet)" : ""}`; };
    zeichne("c-pm-pv", { type: "bar", data: { labels: jahre, datasets: [
      { ...balken("Menge", reihe("volumen"), css("--s1")), stack: "s" },
      { ...balken("Preis", reihe("preis"), css("--s2")), stack: "s" },
      { ...balken("Währung", reihe("waehrung"), css("--s-grau")), stack: "s" },
      { ...balken("Portfolio", reihe("portfolio"), css("--s7")), stack: "s" },
      { ...linie("Umsatz gesamt", reihe("umsatz_veraenderung"), css("--text-1")), type: "line", stack: "u", order: -1 }
    ] }, options: cp });
  }
  document.getElementById("preis-pv-note").textContent = !hatPv ? (alle.length ? "Keine Zerlegung auf Konzernebene – siehe Tabelle für Segmente." :
    "Der Bericht zerlegt das Umsatzwachstum nicht in Menge und Preis. Den preis-analyst laufen lassen oder ältere Berichte prüfen.") :
    "Beispiel: Umsatz +8 %, Menge +2 % → rund 6 % kommen aus höheren Preisen (abzüglich Währung und Portfolio). Wo der Bericht den Preiseffekt nicht nennt, wird er so berechnet.";

  // --- Tabelle Menge/Preis inkl. Segmente
  const sel = document.getElementById("preis-ebene");
  const ebenen = [...new Set(alle.map(r => r.ebene))];
  const alt = sel.value;
  sel.innerHTML = `<option value="">Alle Ebenen</option>` + ebenen.map(e => `<option>${esc(e)}</option>`).join("");
  if (ebenen.includes(alt)) sel.value = alt;
  sel.hidden = ebenen.length < 2;
  const zeigen = alle.filter(r => !sel.value || r.ebene === sel.value).sort((a, b) => b.jahr - a.jahr || String(a.ebene).localeCompare(b.ebene));
  const p1 = v => v == null ? "–" : (v > 0 ? "+" : "") + fmt(v, 1) + " %";
  document.getElementById("preis-pv-tabelle").innerHTML = zeigen.length ? `<thead><tr><th>Jahr</th><th style="text-align:left">Ebene</th><th>Umsatz</th><th>Menge</th><th>Preis</th><th>Währung</th><th>Portfolio</th><th style="text-align:left">Quelle</th></tr></thead><tbody>` +
    zeigen.map(r => `<tr><td>${r.jahr}</td><td class="links">${esc(r.ebene)}</td><td>${p1(r.umsatz_veraenderung)}</td><td class="${r.volumen < 0 ? "neg" : ""}">${p1(r.volumen)}</td>
      <td class="${r.preis < 0 ? "neg" : ""}"><strong>${p1(r.preis)}</strong>${r.berechnet ? ' <span class="sicher">berechnet</span>' : ""}</td><td>${p1(r.waehrung)}</td><td>${p1(r.portfolio)}</td>
      <td class="links" style="font-size:11px;color:var(--text-3)">${esc(r.quelle || "")}</td></tr>`).join("") + "</tbody>" : "";

  // --- Aussagen
  const badge = r => r === "positiv" ? '<span class="badge good">▲ positiv</span>' : r === "negativ" ? '<span class="badge bad">▼ negativ</span>' : '<span class="badge na">neutral</span>';
  document.getElementById("preis-aussagen-karte").hidden = !aus.length && !(PR && PR.notizen);
  document.getElementById("preis-aussagen").innerHTML = aus.slice().sort((a, b) => b.jahr - a.jahr).map(a =>
    `<div class="aussage">${badge(a.richtung)}<div><b>${a.jahr} · ${esc(({ preiserhoehung: "Preiserhöhung", preisdruck: "Preisdruck", kostenweitergabe: "Kostenweitergabe",
      wettbewerb: "Wettbewerb", marke_premium: "Marke / Premium", sonstiges: "Sonstiges" })[a.thema] || a.thema)}</b><p>${esc(a.aussage)}</p>
     <span style="font-size:11px;color:var(--text-3)">${esc(a.quelle || "")}</span></div></div>`).join("");
  document.getElementById("preis-notizen").innerHTML = PR && PR.notizen && PR.notizen.trim() ? mdListe(PR.notizen) : "";
}
document.getElementById("preis-ebene").addEventListener("change", preis);

// ---------- Kapitalbedarf für Wachstum ----------
const KBW = { sehrArm: 0.2, arm: 0.5, moderat: 0.9, extrem: 0.05 };   // Schwellen ΔIC / ΔUmsatz

function kbwStufe(v) {
  if (v == null) return ["na", "–"];
  if (v < 0) return ["good", "kapitalfreisetzend"];
  if (v <= KBW.extrem) return ["good", "extrem kapitalarm"];
  if (v < KBW.sehrArm) return ["good", "sehr kapitalarm"];
  if (v < KBW.arm) return ["good", "kapitalarm"];
  if (v < KBW.moderat) return ["warn", "moderat"];
  return ["bad", "kapitalintensiv"];
}

function kapitalbedarf() {
  KBW_RES = null;
  const sek = document.getElementById("kbw");
  const ok = typeof ROR !== "undefined" && ROR && ROR.ic.some(v => v != null) && R.umsatz;
  sek.hidden = !ok;
  if (!ok) return;
  const { start, jahre } = bereich();
  const N = D.jahre.length, U = R.umsatz.werte, IC = ROR.ic, NP = ROR.nopat;
  const folge = (a, b) => D.jahre[b] - D.jahre[a] === b - a;
  const dk = (i, k) => {   // ΔIC / ΔUmsatz über k Jahre bis Index i
    const a = i - k;
    if (a < 0 || !folge(a, i) || IC[i] == null || IC[a] == null || U[i] == null || U[a] == null) return { r: null };
    const di = IC[i] - IC[a], du = U[i] - U[a];
    if (du <= 0) return { r: null, di, du, umsatzWeg: true };
    return { r: di / du, di, du };
  };
  const j1 = [...Array(N).keys()].map(i => dk(i, 1)), r3 = [...Array(N).keys()].map(i => dk(i, 3));

  // --- Zeitraum
  const idx = [...Array(N).keys()].filter(i => i >= start && IC[i] != null && U[i] != null);
  let per = { r: null }, a = null, b = null;
  if (idx.length >= 2) { a = idx[0]; b = idx[idx.length - 1]; per = dk(b, b - a); }
  const icU = (() => { const i = idx.filter(k => IC[k] != null && U[k]); const su = i.reduce((s, k) => s + U[k], 0);
    return su > 0 ? i.reduce((s, k) => s + IC[k], 0) / su : null; })();
  const dNP = a != null && NP[a] != null && NP[b] != null ? NP[b] - NP[a] : null;
  const roiicP = per.di > 0 && dNP != null ? dNP / per.di * 100 : null;
  const margeInkr = per.du > 0 && dNP != null ? dNP / per.du * 100 : null;
  // Reinvestitionsrate über die Jahre a+1..b: Σ ΔIC / Σ NOPAT
  const jj = a == null ? [] : [...Array(b - a).keys()].map(k => a + 1 + k).filter(i => IC[i] != null && IC[i - 1] != null && NP[i] != null);
  const sN = jj.reduce((s, i) => s + NP[i], 0);
  const rr = jj.length && sN > 0 ? jj.reduce((s, i) => s + IC[i] - IC[i - 1], 0) / sN * 100 : null;
  const gImpl = rr != null && roiicP != null ? rr / 100 * roiicP : null;
  const gIst = a != null && NP[a] > 0 && NP[b] > 0 ? (Math.pow(NP[b] / NP[a], 1 / (D.jahre[b] - D.jahre[a])) - 1) * 100 : null;

  // --- Trend des rollierenden Werts
  const r3W = r3.slice(start).map(x => x.r);
  const tg = gueltig(r3W);
  const trend = tg && tg.jStart !== tg.jEnde ? tg.ende - tg.start : null;
  const trendTxt = trend == null ? "" : trend < -0.05 ? "fallend – Wachstum wird kapitalsparender" : trend > 0.05 ? "steigend – Wachstum braucht zunehmend mehr Kapital" : "stabil";

  // --- Urteil
  const [cls0, stufe] = kbwStufe(per.r);
  let cls = cls0, lab, satz;
  if (per.r == null && per.umsatzWeg) {
    cls = per.di > 0 ? "bad" : "na";
    lab = per.di > 0 ? "▼ KAPITAL STEIGT, UMSATZ NICHT" : "UMSATZ GESUNKEN";
    satz = per.di > 0 ? `Von ${D.jahre[a]} bis ${D.jahre[b]} ist das Invested Capital um ${fmt(per.di)} gestiegen, der Umsatz aber nicht. Das zusätzliche Kapital hat kein Wachstum gebracht.`
      : `Der Umsatz ist im Zeitraum nicht gewachsen – die Kennzahl ist nicht sinnvoll.`;
  } else if (per.r == null) {
    cls = "na"; lab = "NICHT BERECHENBAR"; satz = "Es braucht mindestens zwei Jahre mit Invested Capital und Umsatz.";
  } else if (per.r < 0) {
    lab = "✓ WACHSTUM SETZT KAPITAL FREI";
    satz = `Der Umsatz ist gestiegen, während das Invested Capital gesunken ist (${fmt(per.di)}). Das Wachstum hat kein zusätzliches Kapital gebraucht – ausgezeichnet, aber prüfen, ob das nachhaltig ist (z. B. Verkauf von Geschäftsteilen, Working-Capital-Abbau).`;
  } else {
    lab = (cls === "good" ? "✓ " : cls === "warn" ? "! " : "▼ ") + stufe.toUpperCase();
    satz = `Für jeden zusätzlichen Franken Umsatz waren ${fmt(per.r, 2)} Franken zusätzliches Kapital nötig.` +
      (trendTxt ? ` Rollierend über 3 Jahre ${trendTxt}.` : "") +
      (icU != null ? ` Zum Vergleich: Im Bestand stecken ${fmt(icU, 2)} Franken Kapital je Franken Umsatz – ${per.r < icU ? "das Wachstum ist kapitalsparender als das bestehende Geschäft (Skaleneffekte)." : "das Wachstum braucht mehr Kapital als das bestehende Geschäft."}` : "");
  }
  KBW_RES = { r: per.r, stufe: per.r == null ? "–" : per.r < 0 ? "setzt Kapital frei" : stufe };
  document.getElementById("kbw-urteil").innerHTML = `<span class="badge ${cls}">${lab}</span><div>
    <h3>${per.r == null ? "Δ Invested Capital / Δ Umsatz" : `Δ Invested Capital / Δ Umsatz ${D.jahre[a]}–${D.jahre[b]}: ${fmt(per.r, 2)}`}</h3><p>${satz}</p></div>`;

  const z = (t, w, s) => `<div class="zeile">${t}<b>${w}</b>${s ? `<span style="font-size:12px;color:var(--text-3)">${s}</span>` : ""}</div>`;
  document.getElementById("kbw-kpis").innerHTML =
    z("Δ IC / Δ Umsatz", per.r == null ? "–" : fmt(per.r, 2), per.di != null && per.du != null ? `ΔIC ${fmt(per.di)} / ΔUmsatz ${fmt(per.du)}` : "") +
    z("IC / Umsatz (Bestand)", icU == null ? "–" : fmt(icU, 2), "Kapital je Franken Umsatz heute") +
    z("ROIIC im Zeitraum", pct(roiicP, 1, false), "Δ NOPAT / Δ IC") +
    z("Trend (3 Jahre rollierend)", trend == null ? "–" : (trend > 0 ? "+" : "") + fmt(trend, 2), trendTxt || "zu wenige Jahre");

  // --- Zusammenhang mit ROIIC
  document.getElementById("kbw-verbindung").innerHTML = per.r == null || roiicP == null ? "" :
    `<div class="calc">
      ${z("Δ IC / Δ Umsatz", fmt(per.r, 2), "Kapital je zusätzlichem Franken Umsatz")}
      ${z("= inkrementelle NOPAT-Marge / ROIIC", `${pct(margeInkr, 1, false)} / ${pct(roiicP, 1, false)}`, "Je höher der ROIIC, desto weniger Kapital braucht Wachstum")}
      ${z("Wachstum = Reinvestitionsrate × ROIIC", `${pct(rr, 1, false)} × ${pct(roiicP, 1, false)} = ${pct(gImpl, 1)}`, "Reinvestitionsrate = Σ ΔIC / Σ NOPAT")}
      ${z("Tatsächliches NOPAT-Wachstum", pct(gIst, 1), "CAGR im selben Zeitraum")}
    </div>
    <p class="note" style="margin:10px 0 0;font-size:13px;color:var(--text-2)">Wenn der ROIIC hoch ist, braucht das Unternehmen wenig zusätzliches Kapital für Wachstum und kann einen grossen Teil des Gewinns ausschütten. Ist der ROIIC tief, muss viel Kapital nachgeschossen werden, um überhaupt zu wachsen. ${gImpl != null && gIst != null ? (Math.abs(gImpl - gIst) <= 2 ? "Implizites und tatsächliches Wachstum passen gut zusammen." : "Die Abweichung zum tatsächlichen Wachstum entsteht, weil die Reinvestitionsrate auf die Summe der Gewinne bezogen ist und Startjahr-Effekte mitspielen.") : ""}</p>`;

  // --- Chart
  const grenze = v => v == null ? null : Math.max(-1, Math.min(3, v));
  const linieH = (lab, w) => ({ ...linie(lab, jahre.map(() => w), css("--text-3")), type: "line", borderDash: [5, 4], pointRadius: 0, pointHoverRadius: 0, borderWidth: 1.2, order: 0 });
  const cc = basis(v => fmt(v, 1));
  cc.plugins.tooltip.callbacks.label = c => {
    if (c.datasetIndex === 0) { const x = r3[start + c.dataIndex]; return ` 3 Jahre: ${x.r == null ? "–" : fmt(x.r, 2)}  (ΔIC ${fmt(x.di)} / ΔUmsatz ${fmt(x.du)})`; }
    if (c.datasetIndex === 1) { const x = j1[start + c.dataIndex]; return ` Jahr: ${x.r == null ? (x.umsatzWeg ? "Umsatz gesunken" : "–") : fmt(x.r, 2)}${x.r != null && (x.r > 3 || x.r < -1) ? " (im Chart abgeschnitten)" : ""}`; }
    return ` ${c.dataset.label}`;
  };
  zeichne("c-kbw", { type: "bar", data: { labels: jahre, datasets: [
    { ...linie("Δ IC / Δ Umsatz, 3 Jahre rollierend", r3W.map(grenze), css("--s1")), type: "line", order: 1, borderWidth: 2.5 },
    { ...balken("einzelnes Jahr", j1.slice(start).map(x => grenze(x.r)), css("--s-grau")), order: 3 },
    linieH("0,9 kapitalintensiv", KBW.moderat), linieH("0,5 moderat", KBW.arm), linieH("0,05 extrem kapitalarm", KBW.extrem),
    ...(icU != null ? [{ ...linieH(`IC / Umsatz Bestand ${fmt(icU, 2)}`, icU), borderColor: css("--s2"), backgroundColor: css("--s2") }] : [])
  ] }, options: cc });

  // --- Tabelle
  let t = `<thead><tr><th>Jahr</th><th>Umsatz</th><th>Δ Umsatz</th><th>Invested Capital</th><th>Δ IC</th><th>Δ IC / Δ Umsatz</th><th>3 J. rollierend</th><th>Einstufung</th></tr></thead><tbody>`;
  for (let i = N - 1; i >= start; i--) {
    if (IC[i] == null) continue;
    const x = j1[i], y = r3[i], [c3, s3] = kbwStufe(y.r);
    t += `<tr><td>${D.jahre[i]}</td><td>${fmt(U[i])}</td><td class="${x.du < 0 ? "neg" : ""}">${x.du == null ? "–" : (x.du > 0 ? "+" : "") + fmt(x.du)}</td>
      <td>${fmt(IC[i])}</td><td class="${x.di < 0 ? "neg" : ""}">${x.di == null ? "–" : (x.di > 0 ? "+" : "") + fmt(x.di)}</td>
      <td>${x.r == null ? (x.umsatzWeg ? '<span class="sicher">Umsatz ↓</span>' : "–") : fmt(x.r, 2)}</td>
      <td><strong>${y.r == null ? "–" : fmt(y.r, 2)}</strong></td><td class="links">${y.r == null ? "" : `<span class="badge ${c3}" style="font-size:11px;padding:2px 7px">${s3}</span>`}</td></tr>`;
  }
  document.getElementById("kbw-tabelle").innerHTML = t + "</tbody>";
}

// ---------- Management ----------
const MG = D.management;
const num = v => v === null || v === undefined || v === "" || isNaN(+v) ? null : +v;

function prognoseErgebnis(p) {
  const m = String(p.ergebnis_manuell || "").trim().toLowerCase();
  if (["erreicht", "uebertroffen", "übertroffen", "verfehlt"].includes(m)) return m.replace("ü", "ue");
  const von = num(p.von), bis = num(p.bis), ist = num(p.ist);
  if (ist == null || (von == null && bis == null)) return null;
  const lo = Math.min(von ?? bis, bis ?? von), hi = Math.max(von ?? bis, bis ?? von);
  const tief = String(p.besser).toLowerCase() === "tief";
  if (ist >= lo && ist <= hi) return "erreicht";
  if (tief) return ist < lo ? "uebertroffen" : "verfehlt";
  return ist > hi ? "uebertroffen" : "verfehlt";
}

let MGMT_RES = null, ER_RES = null, VS_URTEIL = null, LIQ_URTEIL = null;
function management() {
  MGMT_RES = null;
  const sek = document.getElementById("mgmt");
  if (!MG) { sek.hidden = true; return; }
  sek.hidden = false;
  const { start, jahre } = bereich();
  const j0 = jahre[0], j1 = jahre[jahre.length - 1];
  const imZeitraum = j => num(j) == null || (num(j) >= j0 && num(j) <= j1);
  const z = (t, w, s) => `<div class="zeile">${t}<b>${w}</b>${s ? `<span style="font-size:12px;color:var(--text-3)">${s}</span>` : ""}</div>`;
  const P = [];   // Prüfliste
  const add = (bereich, name, wert, text) => P.push([bereich, name, wert, text]);

  // ===== 1. Prognosen =====
  const prog = (MG.prognosen || []).filter(p => imZeitraum(p.fuer_jahr)).map(p => ({ ...p, erg: prognoseErgebnis(p) }));
  const jahresP = prog.filter(p => String(p.quelle_typ || "jahresbericht").toLowerCase().startsWith("jahr"));
  const bew = jahresP.filter(p => p.erg);
  const nE = bew.filter(p => p.erg === "erreicht").length, nU = bew.filter(p => p.erg === "uebertroffen").length, nV = bew.filter(p => p.erg === "verfehlt").length;
  const quote = bew.length ? (nE + nU) / bew.length * 100 : null;
  const quart = prog.filter(p => /^q[1-3]/i.test(String(p.quelle_typ || "")) && p.aenderung);
  const gesenkt = quart.filter(p => String(p.aenderung).toLowerCase() === "gesenkt").length;
  const angehoben = quart.filter(p => String(p.aenderung).toLowerCase() === "angehoben").length;
  add("Versprechen", "Prognosen meist erreicht", quote == null ? null : quote >= 70 ? 1 : quote >= 50 ? 0.5 : 0,
    quote == null ? "keine prüfbaren Prognosen" : `${nE + nU} von ${bew.length} erreicht oder übertroffen (${fmt(quote, 0)} %)`);
  add("Versprechen", "Keine systematische Überschätzung", bew.length ? (nV <= bew.length * 0.3 ? 1 : nV <= bew.length * 0.5 ? 0.5 : 0) : null,
    bew.length ? `${nV} verfehlt, ${nU} übertroffen` + (nU > bew.length * 0.6 ? " – Ziele evtl. bewusst tief angesetzt" : "") : "–");
  add("Versprechen", "Prognosen unterjährig selten gesenkt", quart.length ? (gesenkt === 0 ? 1 : gesenkt <= quart.length / 3 ? 0.5 : 0) : null,
    quart.length ? `${gesenkt}× gesenkt, ${angehoben}× angehoben, ${quart.length - gesenkt - angehoben}× bestätigt (Quartalsberichte)` : "keine Quartalsberichte ausgewertet");

  const ziele = (MG.ziele || []);
  const zAbg = ziele.filter(x => x.status && x.status !== "laufend");
  const zOk = zAbg.filter(x => x.status === "erreicht").length;
  add("Versprechen", "Mittelfristziele erreicht", zAbg.length ? (zOk >= zAbg.length * 2 / 3 ? 1 : zOk >= zAbg.length / 3 ? 0.5 : 0) : null,
    zAbg.length ? `${zOk} von ${zAbg.length} erreicht` + (ziele.filter(x => x.status === "fallengelassen").length ? `, ${ziele.filter(x => x.status === "fallengelassen").length} still fallengelassen` : "") : "keine abgeschlossenen Ziele");

  // ===== 2. Kapitalallokation =====
  const ka = (MG.kapitalallokation || []).filter(r => imZeitraum(r.jahr)).sort((a, b) => a.jahr - b.jahr);
  const sum = k => ka.reduce((s, r) => s + (num(r[k]) || 0), 0);
  const akq = (MG.akquisitionen || []);
  const kp = akq.reduce((s, a) => s + (num(a.kaufpreis) || 0), 0), wm = akq.reduce((s, a) => s + (num(a.wertminderung) || 0), 0);
  add("Kapital", "Akquisitionen ohne grosse Wertminderungen", akq.length ? (kp > 0 && wm / kp < 0.1 ? 1 : kp > 0 && wm / kp < 0.3 ? 0.5 : 0) : null,
    akq.length ? `Wertminderungen ${fmt(wm)} auf Kaufpreise ${fmt(kp)} (${kp ? fmt(wm / kp * 100, 0) : "–"} %)` : "keine Akquisitionen erfasst");
  let roiic = null, roicAvg = null;
  if (typeof ROR !== "undefined" && ROR) {
    const ii = D.jahre.map((j, i) => i).filter(i => i >= start && ROR.nopat[i] != null && ROR.ic[i] != null);
    if (ii.length >= 2) { const a = ii[0], b = ii[ii.length - 1], di = ROR.ic[b] - ROR.ic[a];
      if (di > 0) roiic = (ROR.nopat[b] - ROR.nopat[a]) / di * 100; }
    const rw = ROR.roic.slice(start).filter(v => v != null); roicAvg = rw.length ? rw.reduce((x, y) => x + y, 0) / rw.length : null;
  }
  add("Kapital", "Reinvestiertes Kapital rentiert (ROIIC ≥ 10 %)", roiic == null ? null : roiic >= Math.max(10, roicAvg || 0) ? 1 : roiic >= 10 ? 0.5 : 0,
    roiic == null ? "kein ROIIC berechenbar" : `ROIIC ${pct(roiic, 1, false)}${roicAvg != null ? `, Ø ROIC ${pct(roicAvg, 1, false)}` : ""}`);
  const fcfSum = R.free_cashflow ? serie("free_cashflow").reduce((s, v) => s + (v || 0), 0) : null;
  const divSum = ka.length ? sum("dividenden") : null, rkSum = ka.length ? sum("aktienrueckkaeufe") : null;
  add("Kapital", "Ausschüttungen durch Free Cashflow gedeckt", divSum != null && fcfSum != null && ka.length ? (divSum + rkSum <= fcfSum ? 1 : divSum <= fcfSum ? 0.5 : 0) : null,
    divSum != null && fcfSum != null ? `Dividenden ${fmt(divSum)} + Rückkäufe ${fmt(rkSum)} vs. Free Cashflow ${fmt(fcfSum)}` : "–");
  const akt = R.aktien_verwaessert ? serie("aktien_verwaessert") : null, ga = akt ? gueltig(akt) : null;
  const aktVeraend = ga && ga.start ? (ga.ende / ga.start - 1) * 100 : null;
  add("Kapital", "Aktienzahl stabil oder sinkend", aktVeraend == null ? null : aktVeraend <= 1 ? 1 : aktVeraend <= 5 ? 0.5 : 0,
    aktVeraend == null ? "–" : `${pct(aktVeraend, 1)} seit ${ga.jStart} (${aktVeraend < -1 ? "Rückkäufe wirken" : aktVeraend > 1 ? "Verwässerung" : "stabil"})`);

  // ===== 3. Vergütung =====
  const vk = (MG.verguetung_kennzahlen || []);
  const gw = x => num(x.gewicht) ?? 1;
  const gGes = vk.reduce((s, x) => s + gw(x), 0), gGut = vk.filter(x => x.bewertung === "gut").reduce((s, x) => s + gw(x), 0);
  const gBed = vk.filter(x => x.bewertung === "bedenklich").reduce((s, x) => s + gw(x), 0);
  add("Anreize", "Bonus an aktionärsfreundliche Kennzahlen gekoppelt", vk.length ? (gGut / gGes >= 0.5 && gBed / gGes < 0.3 ? 1 : gGut / gGes >= 0.3 ? 0.5 : 0) : null,
    vk.length ? `${fmt(gGut / gGes * 100, 0)} % gut, ${fmt(gBed / gGes * 100, 0)} % bedenklich gewichtet` : "keine Bonus-Kennzahlen erfasst");
  const ceo = (MG.verguetung || []).filter(v => /ceo|vorsitz/i.test(v.rolle)).sort((a, b) => a.jahr - b.jahr);
  let payTxt = "–", payW = null;
  if (ceo.length >= 2 && R.nettogewinn) {
    const a = ceo[0], b = ceo[ceo.length - 1], ni = R.nettogewinn.werte, ia = D.jahre.indexOf(+a.jahr), ib = D.jahre.indexOf(+b.jahr);
    const dp = num(a.gesamt) ? (num(b.gesamt) / num(a.gesamt) - 1) * 100 : null;
    const dn = ia >= 0 && ib >= 0 && ni[ia] > 0 && ni[ib] != null ? (ni[ib] / ni[ia] - 1) * 100 : null;
    if (dp != null && dn != null) { payW = dp <= dn + 10 ? 1 : dp <= dn + 30 ? 0.5 : 0;
      payTxt = `CEO-Vergütung ${pct(dp, 0)} vs. Nettogewinn ${pct(dn, 0)} (${a.jahr}–${b.jahr})`; }
  }
  add("Anreize", "Vergütung folgt dem Erfolg", payW, payTxt);

  // ===== 4. Ehrlichkeit =====
  const aus = (MG.aussagen || []);
  const fehler = aus.filter(a => a.thema === "fehler_eingestanden").length, ausrede = aus.filter(a => a.thema === "ausrede").length;
  const aPos = aus.filter(a => a.richtung === "positiv").length, aNeg = aus.filter(a => a.richtung === "negativ").length;
  add("Ehrlichkeit", "Offene Kommunikation (Fehler eingestanden)", aus.length ? (fehler > 0 && aPos >= aNeg ? 1 : aNeg > aPos ? 0 : 0.5) : null,
    aus.length ? `${fehler}× Fehler eingestanden, ${ausrede}× Ausreden · ${aPos} positiv, ${aNeg} negativ` : "keine Aussagen erfasst");
  let wied = null;
  if (D.owner && D.owner.sonder) { const s = D.owner.sonder; const kat = {}; s.forEach(x => { kat[x.kategorie] = (kat[x.kategorie] || new Set()).add(x.jahr); });
    wied = Object.entries(kat).filter(([, v]) => v.size >= 3).map(([k]) => k); }
  add("Ehrlichkeit", "Keine wiederkehrenden „Einmaleffekte“", wied == null ? null : wied.length ? 0 : 1,
    wied == null ? "keine Sondereinflüsse erfasst (Owner-Earnings-Agent)" : wied.length ? `wiederkehrend: ${wied.join(", ")}` : "keine Kategorie in ≥ 3 Jahren");

  // ===== 5. Stabilität & Governance =====
  const pers = (MG.personen || []);
  const ceos = pers.filter(p => /^ceo|vorstandsvorsitz/i.test(p.rolle));
  const aktCeo = ceos.find(p => !num(p.bis));
  const amt = aktCeo && num(aktCeo.von) ? new Date().getFullYear() - num(aktCeo.von) : null;
  const wechsel = ceos.filter(p => num(p.von) && num(p.von) > j0 && num(p.von) <= j1).length;
  add("Stabilität", "Stabile Führung", ceos.length ? (wechsel <= 1 && (amt == null || amt >= 2) ? 1 : wechsel <= 2 ? 0.5 : 0) : null,
    ceos.length ? `${wechsel} CEO-Wechsel im Zeitraum${aktCeo ? `, ${aktCeo.name} seit ${aktCeo.von}` : ""}` : "keine Personen erfasst");
  const gov = (MG.governance || []), gNeg = gov.filter(g => g.richtung === "negativ");
  add("Stabilität", "Keine Governance-Warnsignale", gov.length ? (gNeg.length === 0 ? 1 : gNeg.length === 1 ? 0.5 : 0) : null,
    gov.length ? (gNeg.length ? gNeg.map(g => g.thema).join(", ") : "keine negativen Punkte") : "keine Governance-Punkte erfasst");
  const dd = (MG.directors_dealings || []);
  const vol = art => dd.filter(d => String(d.art).toLowerCase() === art).reduce((s, d) => s + (num(d.volumen) || (num(d.anzahl) || 0) * (num(d.kurs) || 0)), 0);
  const kV = vol("kauf"), vV = vol("verkauf");
  add("Stabilität", "Insider kaufen eher, als sie verkaufen", dd.length ? (kV > vV ? 1 : kV === 0 && vV === 0 ? 0.5 : kV >= vV * 0.5 ? 0.5 : 0) : null,
    dd.length ? `Käufe ${fmt(kV)} vs. Verkäufe ${fmt(vV)} (${dd.length} Meldungen)` : "keine Directors' Dealings gefunden");

  // ===== Urteil =====
  const bewertet = P.filter(p => p[2] != null), score = bewertet.length ? bewertet.reduce((s, p) => s + p[2], 0) / bewertet.length : null;
  const [cls, lab, satz] = score == null ? ["na", "NICHT BEURTEILBAR", "Den management-analyst laufen lassen: /management " + D.ticker]
    : score >= 0.7 ? ["good", "✓ VERTRAUENSWÜRDIGES MANAGEMENT", "Das Management hält meist, was es verspricht, geht sorgfältig mit dem Kapital um und hat Anreize, die zu den Aktionären passen."]
    : score >= 0.45 ? ["warn", "! GEMISCHT", "Teils überzeugend, teils mit Schwächen – die Prüfliste zeigt, wo genau. Diese Punkte im nächsten Bericht gezielt beobachten."]
    : ["bad", "▼ VORSICHT BEIM MANAGEMENT", "Versprechen werden oft nicht gehalten, Kapital wird wenig wertschaffend eingesetzt oder die Anreize passen nicht zu den Aktionären."];
  MGMT_RES = { cls, lab, score };
  document.getElementById("mgmt-urteil").innerHTML = `<span class="badge ${cls}">${lab}</span><div><h3>${score == null ? "Management" :
    `${fmt(bewertet.reduce((s, p) => s + p[2], 0), 1).replace(".0", "")} von ${bewertet.length} Kriterien erfüllt`}</h3><p>${satz}</p></div>`;
  const ber = [...new Set(P.map(p => p[0]))];
  document.getElementById("mgmt-pruef").innerHTML = `<div class="note" style="margin-bottom:6px">Prüfliste (✓ erfüllt · ½ teilweise · ✗ nicht erfüllt · – keine Daten)</div>` +
    ber.map(b => `<div class="pruef-bereich">${b === "Versprechen" ? "1. Hält es, was es verspricht?" : b === "Kapital" ? "2. Kapitalallokation" : b === "Anreize" ? "3. Anreize & Vergütung" : b === "Ehrlichkeit" ? "4. Ehrlichkeit" : "5. Stabilität & Governance"}</div>` +
      P.filter(p => p[0] === b).map(([, n, w, t]) => `<div class="pruef-zeile ${w === 1 ? "ja" : ""}"><b>${w == null ? "–" : w === 1 ? "✓" : w === 0.5 ? "½" : "✗"} ${n}</b><span>${t}</span></div>`).join("")).join("");

  document.getElementById("mgmt-kpis").innerHTML =
    z("Trefferquote Prognosen", quote == null ? "–" : fmt(quote, 0) + " %", bew.length ? `${bew.length} Prognosen` : "") +
    z("Mittelfristziele erreicht", zAbg.length ? `${zOk} / ${zAbg.length}` : "–", "") +
    z("Aktienzahl", aktVeraend == null ? "–" : pct(aktVeraend, 1), ga ? `seit ${ga.jStart}` : "") +
    z("Insider netto", dd.length ? (kV - vV >= 0 ? "+" : "−") + fmt(Math.abs(kV - vV)) : "–", dd.length ? "Käufe minus Verkäufe" : "keine Daten");

  // ===== Prognose-Tabelle & Chart =====
  const ergB = e => e === "uebertroffen" ? '<span class="badge good">▲ übertroffen</span>' : e === "erreicht" ? '<span class="badge good">✓ erreicht</span>' : e === "verfehlt" ? '<span class="badge bad">✗ verfehlt</span>' : '<span class="badge na">offen</span>';
  const fz = v => v == null ? "–" : fmt(v, Number.isInteger(v) ? 0 : 1);
  const bereichTxt = p => { const v = num(p.von), b = num(p.bis);
    if (v == null && b == null) return ""; if (v == null) return "bis " + fz(b); if (b == null) return "ab " + fz(v);
    return v === b ? fz(v) : `${fz(v)} – ${fz(b)}`; };
  document.getElementById("mgmt-prognosen").innerHTML = prog.length ? `<thead><tr><th>Für</th><th style="text-align:left">Quelle</th><th style="text-align:left">Kennzahl</th><th style="text-align:left">Prognose</th><th>Ist</th><th style="text-align:left">Ergebnis</th></tr></thead><tbody>` +
    prog.sort((a, b) => b.fuer_jahr - a.fuer_jahr || String(a.kennzahl).localeCompare(b.kennzahl) || String(a.quelle_typ).localeCompare(b.quelle_typ)).map(p =>
      `<tr><td>${p.fuer_jahr}</td><td class="links">${esc(p.quelle_typ || "")} ${p.prognose_jahr && p.prognose_jahr != p.fuer_jahr ? esc(p.prognose_jahr) : ""}</td><td class="links">${esc(p.kennzahl)}</td>
       <td class="links">${esc(p.prognose_text || "")}${bereichTxt(p) ? ` <span class="sicher">${bereichTxt(p)}</span>` : ""}${p.aenderung ? ` <span class="${String(p.aenderung).toLowerCase() === "gesenkt" ? "schloss" : "sicher"}">${esc(p.aenderung)}</span>` : ""}</td>
       <td>${fz(num(p.ist))}</td><td class="links">${/^q/i.test(String(p.quelle_typ)) ? "" : ergB(p.erg)}</td></tr>`).join("") + "</tbody>"
    : "<tbody><tr><td>Noch keine Prognosen erfasst.</td></tr></tbody>";
  const pj = [...new Set(jahresP.map(p => +p.fuer_jahr))].sort();
  const cnt = e => pj.map(j => jahresP.filter(p => +p.fuer_jahr === j && p.erg === e).length);
  document.getElementById("mgmt-prog-karte").hidden = !pj.length;
  if (pj.length) { const cp = basis(v => fmt(v, 0)); cp.scales.x.stacked = true; cp.scales.y.stacked = true;
    zeichne("c-mgmt-prog", { type: "bar", data: { labels: pj, datasets: [
      { ...balken("übertroffen", cnt("uebertroffen"), css("--s3")), stack: "p" }, { ...balken("erreicht", cnt("erreicht"), css("--s1")), stack: "p" },
      { ...balken("verfehlt", cnt("verfehlt"), css("--s8")), stack: "p" } ] }, options: cp }); }

  // ===== Ziele =====
  const zb = s => s === "erreicht" ? "good" : s === "laufend" ? "na" : s === "verschoben" ? "warn" : "bad";
  document.getElementById("mgmt-ziele").innerHTML = ziele.length ? `<thead><tr><th style="text-align:left">Ziel</th><th>gesetzt</th><th>bis</th><th style="text-align:left">Zielwert</th><th style="text-align:left">Ist</th><th style="text-align:left">Status</th></tr></thead><tbody>` +
    ziele.map(x => `<tr><td class="links">${esc(x.ziel)}<div style="font-size:11px;color:var(--text-3)">${esc(x.begruendung || "")} ${esc(x.quelle || "")}</div></td><td>${esc(x.gesetzt_jahr ?? "")}</td><td>${esc(x.zieljahr ?? "")}</td>
      <td class="links">${esc(x.zielwert ?? "")}</td><td class="links">${esc(x.ist ?? "")}</td><td class="links"><span class="badge ${zb(x.status)}" style="font-size:11px">${esc(x.status)}</span></td></tr>`).join("") + "</tbody>"
    : "<tbody><tr><td>Keine Mittelfristziele erfasst.</td></tr></tbody>";

  // ===== Kapitalallokation =====
  document.getElementById("mgmt-ka-karte").hidden = !ka.length;
  if (ka.length) {
    const lab2 = ka.map(r => r.jahr), r2 = k => ka.map(r => num(r[k]));
    const ck = basis(v => fmt(v, 0)); ck.scales.x.stacked = true; ck.scales.y.stacked = true;
    zeichne("c-mgmt-ka", { type: "bar", data: { labels: lab2, datasets: [
      { ...balken("Capex", r2("capex"), css("--s1")), stack: "k" }, { ...balken("Akquisitionen", r2("akquisitionen"), css("--s7")), stack: "k" },
      { ...balken("Dividenden", r2("dividenden"), css("--s3")), stack: "k" }, { ...balken("Aktienrückkäufe", r2("aktienrueckkaeufe"), css("--s4")), stack: "k" },
      { ...balken("Schuldenabbau", r2("schuldenabbau"), css("--s-grau")), stack: "k" } ] }, options: ck });
    const tot = ["capex", "akquisitionen", "dividenden", "aktienrueckkaeufe", "schuldenabbau"].map(k => [k, sum(k)]);
    const t2 = tot.reduce((s, [, v]) => s + Math.max(v, 0), 0);
    document.getElementById("mgmt-ka-note").textContent = t2 ? "Anteile im Zeitraum: " + tot.filter(([, v]) => v > 0).map(([k, v]) =>
      `${{ capex: "Capex", akquisitionen: "Akquisitionen", dividenden: "Dividenden", aktienrueckkaeufe: "Rückkäufe", schuldenabbau: "Schuldenabbau" }[k]} ${fmt(v / t2 * 100, 0)} %`).join(" · ") +
      (sum("desinvestitionen") ? ` · Desinvestitionen (Zufluss) ${fmt(sum("desinvestitionen"))}` : "") : "";
  }
  document.getElementById("mgmt-akq").innerHTML = akq.length ? `<thead><tr><th>Jahr</th><th style="text-align:left">Zukauf</th><th>Kaufpreis</th><th>Goodwill</th><th>Wertminderung</th><th style="text-align:left">Quelle</th></tr></thead><tbody>` +
    akq.sort((a, b) => b.jahr - a.jahr).map(a => `<tr><td>${a.jahr}</td><td class="links">${esc(a.ziel)}</td><td>${fmt(num(a.kaufpreis))}</td><td>${fmt(num(a.goodwill))}</td>
      <td class="${num(a.wertminderung) ? "neg" : ""}">${num(a.wertminderung) ? fmt(num(a.wertminderung)) + (a.wertminderung_jahr ? ` (${a.wertminderung_jahr})` : "") : "–"}</td>
      <td class="links" style="font-size:11px;color:var(--text-3)">${esc(a.quelle || "")}</td></tr>`).join("") + "</tbody>" : "";

  // ===== Vergütung =====
  const vb = b => b === "gut" ? "good" : b === "bedenklich" ? "bad" : "na";
  document.getElementById("mgmt-verg").innerHTML = vk.length ? `<thead><tr><th style="text-align:left">Bonus-Kennzahl</th><th style="text-align:left">Komponente</th><th>Gewicht</th><th style="text-align:left">Bewertung</th><th style="text-align:left">Begründung</th></tr></thead><tbody>` +
    vk.map(x => `<tr><td class="links">${esc(x.kennzahl)}</td><td class="links">${esc(x.komponente || "")}</td><td>${num(x.gewicht) == null ? "–" : fmt(num(x.gewicht), 0) + " %"}</td>
      <td class="links"><span class="badge ${vb(x.bewertung)}" style="font-size:11px">${esc(x.bewertung)}</span></td><td class="links" style="font-size:13px">${esc(x.begruendung || "")}</td></tr>`).join("") + "</tbody>" : "";
  document.getElementById("mgmt-verg-note").textContent = payTxt !== "–" ? payTxt : "";
  const hatCeo = ceo.length >= 2 && R.nettogewinn;
  document.getElementById("mgmt-pay-karte").hidden = !hatCeo;
  if (hatCeo) {
    const ia = D.jahre.indexOf(+ceo[0].jahr), basisNi = ia >= 0 ? R.nettogewinn.werte[ia] : null, basisP = num(ceo[0].gesamt);
    const lj = ceo.map(c => c.jahr);
    zeichne("c-mgmt-pay", { type: "line", data: { labels: lj, datasets: [
      linie("CEO-Vergütung (Index)", ceo.map(c => basisP ? num(c.gesamt) / basisP * 100 : null), css("--s1")),
      linie("Nettogewinn (Index)", lj.map(j => { const i = D.jahre.indexOf(+j); return basisNi > 0 && i >= 0 && R.nettogewinn.werte[i] != null ? R.nettogewinn.werte[i] / basisNi * 100 : null; }), css("--s2"))
    ] }, options: basis(v => fmt(v, 0)) });
  }

  // ===== Personen, Aussagen, Governance, Insider =====
  document.getElementById("mgmt-personen").innerHTML = pers.length ? `<thead><tr><th style="text-align:left">Name</th><th style="text-align:left">Rolle</th><th>von</th><th>bis</th></tr></thead><tbody>` +
    pers.sort((a, b) => (num(b.von) || 0) - (num(a.von) || 0)).map(p => `<tr><td class="links">${esc(p.name)}</td><td class="links">${esc(p.rolle)}</td><td>${esc(p.von ?? "")}</td><td>${num(p.bis) ? esc(p.bis) : '<span class="sicher">im Amt</span>'}</td></tr>`).join("") + "</tbody>" : "";
  const rb = r => r === "positiv" ? '<span class="badge good">▲ positiv</span>' : r === "negativ" ? '<span class="badge bad">▼ negativ</span>' : '<span class="badge na">neutral</span>';
  const thema = t => ({ fehler_eingestanden: "Fehler eingestanden", ausrede: "Ausrede", kapitalallokation: "Kapitalallokation", strategie: "Strategie", aktionaere: "Aktionäre",
    pruefer: "Wirtschaftsprüfer", bestaetigungsvermerk: "Bestätigungsvermerk", rechtsfall: "Rechtsfall", interessenkonflikt: "Interessenkonflikt", sonstiges: "Sonstiges" })[t] || t;
  const liste = (arr, feld) => arr.slice().sort((a, b) => (b.jahr || 0) - (a.jahr || 0)).map(a => `<div class="aussage">${rb(a.richtung)}<div><b>${a.jahr || ""} · ${esc(thema(a.thema))}</b><p>${esc(a[feld])}</p>
    <span style="font-size:11px;color:var(--text-3)">${esc(a.quelle || "")}</span></div></div>`).join("");
  document.getElementById("mgmt-aussagen").innerHTML = aus.length ? liste(aus, "aussage") : '<p class="note">Keine Aussagen erfasst.</p>';
  document.getElementById("mgmt-gov").innerHTML = gov.length ? liste(gov, "beschreibung") : '<p class="note">Keine Governance-Punkte erfasst.</p>';
  document.getElementById("mgmt-dd").innerHTML = dd.length ? `<thead><tr><th>Datum</th><th style="text-align:left">Person</th><th style="text-align:left">Art</th><th>Anzahl</th><th>Kurs</th><th>Volumen</th><th style="text-align:left">Quelle</th></tr></thead><tbody>` +
    dd.slice().sort((a, b) => String(b.datum).localeCompare(String(a.datum))).map(d => { const a = String(d.art).toLowerCase();
      return `<tr><td>${esc(d.datum)}</td><td class="links">${esc(d.person)}<div style="font-size:11px;color:var(--text-3)">${esc(d.rolle || "")}</div></td>
      <td class="links"><span class="badge ${a === "kauf" ? "good" : a === "verkauf" ? "bad" : "na"}" style="font-size:11px">${esc(d.art)}</span></td>
      <td>${fmt(num(d.anzahl))}</td><td>${num(d.kurs) == null ? "–" : fmt(num(d.kurs), 2)}</td><td>${fmt(num(d.volumen) ?? (num(d.anzahl) || 0) * (num(d.kurs) || 0))} ${esc(d.waehrung || "")}</td>
      <td class="links" style="font-size:11px">${/^https?:/.test(d.quelle || "") ? `<a href="${esc(d.quelle)}" target="_blank" rel="noopener">Link</a>` : esc(d.quelle || "")}</td></tr>`; }).join("") + "</tbody>"
    : "<tbody><tr><td>Keine Directors' Dealings gefunden.</td></tr></tbody>";
  document.getElementById("mgmt-notizen").innerHTML = MG.notizen && MG.notizen.trim() ? mdListe(MG.notizen) : "";
}

// ---------- Geschäftsmodell ----------
const GM = D.geschaeftsmodell;
let KAP_RES = null, KBW_RES = null, PREIS_RES = null;   // werden von den anderen Tabs gesetzt

function geschaeftsmodell() {
  const sek = document.getElementById("gmod");
  sek.hidden = false;
  const { start, jahre } = bereich();
  const g = GM && !GM.fehler ? GM : null;
  const t = (v) => esc(v || "");
  const quelleTxt = q => q ? `<span class="gm-quelle ${/einsch/i.test(q) ? "einsch" : ""}">${/einsch/i.test(q) ? "Einschätzung" : esc(q)}</span>` : "";

  document.getElementById("gmod-fehler").innerHTML = GM && GM.fehler
    ? `<div class="banner" style="margin-bottom:16px">Die Datei <code>daten/${esc(D.ticker)}_geschaeftsmodell.json</code> ist fehlerhaft: ${esc(GM.fehler)} – in Claude Code: „Prüfe und korrigiere die Geschäftsmodell-Datei für ${esc(D.ticker)}“.</div>`
    : !GM ? `<div class="banner" style="margin-bottom:16px">Noch keine Beschreibung vorhanden – in Claude Code: <code>Nutze den geschaeftsmodell-analyst für ${esc(D.ticker)}</code>. Die Kennzahlen unten stammen bereits aus der Analyse.</div>` : "";

  // --- Was, wie, wer
  document.getElementById("gmod-was").innerHTML = g ? `
    <div class="gm-block"><h4>Was macht das Unternehmen?</h4><p>${t(g.kurzbeschreibung)}</p></div>
    <div class="gm-block"><h4>Wie verdient es Geld?</h4><p>${t(g.wie_verdient_es_geld)}</p></div>
    <div class="gm-block"><h4>Wer zahlt – und warum?</h4><p>${t(g.wer_zahlt_und_warum)}</p></div>
    ${quelleTxt(g.quelle_beschreibung)}` : "";
  document.getElementById("gmod-was-karte").hidden = !g;

  // --- Umsatzquellen & Kunden (Balken)
  const quellen = g && g.umsatzquellen ? g.umsatzquellen.filter(u => u.anteil != null) : [];
  const kunden = g && g.kundengruppen ? g.kundengruppen.filter(u => u.anteil != null) : [];
  document.getElementById("gmod-umsatz-karte").hidden = !quellen.length && !kunden.length;
  const balkenH = (id, liste, farbe) => {
    const sortiert = liste.slice().sort((a, b) => b.anteil - a.anteil);
    const cb = basis(v => fmt(v, 0) + " %");
    cb.indexAxis = "y"; cb.plugins.legend.display = false;
    cb.scales = { x: { ...cb.scales.y, ticks: { ...cb.scales.y.ticks } }, y: { ...cb.scales.x } };
    cb.plugins.tooltip.callbacks.label = c => ` ${fmt(c.parsed.x, 1)} %${sortiert[c.dataIndex].beschreibung ? " – " + sortiert[c.dataIndex].beschreibung : ""}`;
    zeichne(id, { type: "bar", data: { labels: sortiert.map(u => u.name), datasets: [{ label: "Anteil", data: sortiert.map(u => u.anteil),
      backgroundColor: css(farbe), borderRadius: 4, maxBarThickness: 22 }] }, options: cb });
    return sortiert;
  };
  if (quellen.length) { const s = balkenH("c-gmod-umsatz", quellen, "--s1");
    document.getElementById("gmod-umsatz-note").innerHTML = "Umsatzanteile · " + [...new Set(s.map(u => u.quelle).filter(Boolean))].map(q => esc(q)).join(" · "); }
  document.getElementById("gmod-kunden-wrap").hidden = !kunden.length;
  if (kunden.length) balkenH("c-gmod-kunden", kunden, "--s3");

  // --- Zyklik aus den Zahlen
  const U = R.umsatz ? serie("umsatz") : [];
  const yoyU = yoy(U).slice(1).filter(v => v != null);
  const om = R.operatives_ergebnis && R.umsatz ? ratio(serie("operatives_ergebnis"), U) : [];
  const omW = om.filter(v => v != null);
  const minus = yoyU.filter(v => v < 0).length, maxDrop = yoyU.length ? Math.min(...yoyU) : null;
  const omSpanne = omW.length ? Math.max(...omW) - Math.min(...omW) : null;
  let zZahl = null;
  if (yoyU.length >= 3) zZahl = (maxDrop <= -10 || (omSpanne != null && omSpanne > 8)) ? "zyklisch" : (minus <= 1 && maxDrop > -5 && (omSpanne == null || omSpanne <= 4)) ? "stabil" : "teilweise";
  const zTxt = yoyU.length ? `${minus} von ${yoyU.length} Jahren mit Umsatzrückgang, grösster Rückgang ${pct(maxDrop, 1)}${omSpanne != null ? `, EBIT-Marge schwankte um ${fmt(omSpanne, 1)} Pp.` : ""}` : "zu wenige Jahre";
  zeichne("c-gmod-zyklik", { type: "bar", data: { labels: jahre.slice(1), datasets: [
    { ...balken("Umsatz zum Vorjahr", yoy(U).slice(1), yoy(U).slice(1).map(v => v != null && v < 0 ? css("--s8") : css("--s1"))), order: 2 },
    ...(om.length ? [{ ...linie("EBIT-Marge", om.slice(1), css("--s2")), type: "line", order: 1 }] : [])
  ] }, options: basis(v => pct(v, 0, false)) });
  document.getElementById("gmod-zyklik-note").textContent = zZahl ? `Aus den Zahlen: ${zZahl === "zyklisch" ? "zyklisch" : zZahl === "stabil" ? "strukturell stabil" : "teilweise zyklisch"} – ${zTxt}` : zTxt;

  // --- Merkmale (Kacheln)
  const m = g && g.merkmale ? g.merkmale : {};
  const ab = (a, positivBeiJa = true) => { const x = String(a || "unklar").toLowerCase();
    if (x === "teilweise") return ["warn", "teilweise"];
    if (x === "unklar" || !a) return ["na", "unklar"];
    const ja = x === "ja"; return [ja === positivBeiJa ? "good" : "bad", ja ? "ja" : "nein"]; };
  const kachel = (frage, [cls, antwort], text, quelle, extra = "") => `<div class="gm-kachel"><div class="gm-frage">${frage}</div>
    <span class="badge ${cls}">${antwort}</span><p>${text}</p>${extra}${quelleTxt(quelle)}</div>`;
  const zy = m.zyklik ? String(m.zyklik.antwort || "").toLowerCase() : null;
  const zyAgent = zy === "stabil" ? ["good", "strukturell stabil"] : zy === "zyklisch" ? ["bad", "zyklisch"] : zy === "teilweise" ? ["warn", "teilweise zyklisch"] : ["na", "unklar"];
  const zyBadge = zy ? zyAgent : zZahl === "stabil" ? ["good", "strukturell stabil"] : zZahl === "zyklisch" ? ["bad", "zyklisch"] : zZahl ? ["warn", "teilweise zyklisch"] : ["na", "unklar"];
  const kap = KAP_RES, kbw = KBW_RES;
  const kapBadge = kap ? [kap.cls === "good" ? "good" : kap.cls === "bad" ? "bad" : "warn", kap.kurz] : ["na", "keine Daten"];
  document.getElementById("gmod-merkmale").innerHTML = [
    kachel("Ist die Nachfrage wiederkehrend?", ab(m.wiederkehrend && m.wiederkehrend.antwort), t(m.wiederkehrend && m.wiederkehrend.begruendung), m.wiederkehrend && m.wiederkehrend.quelle),
    kachel("Gibt es Abos oder langfristige Verträge?", ab(m.abos_vertraege && m.abos_vertraege.antwort), t(m.abos_vertraege && m.abos_vertraege.begruendung), m.abos_vertraege && m.abos_vertraege.quelle),
    kachel("Deckt es ein Grundbedürfnis?", ab(m.grundbeduerfnis && m.grundbeduerfnis.antwort), t(m.grundbeduerfnis && m.grundbeduerfnis.begruendung), m.grundbeduerfnis && m.grundbeduerfnis.quelle),
    kachel("Gibt es ein regulatorisches Monopol?", ab(m.regulatorisches_monopol && m.regulatorisches_monopol.antwort), t(m.regulatorisches_monopol && m.regulatorisches_monopol.begruendung), m.regulatorisches_monopol && m.regulatorisches_monopol.quelle),
    kachel("Hat es starke Vermögenswerte?", ab(m.starke_vermoegenswerte && m.starke_vermoegenswerte.antwort), t(m.starke_vermoegenswerte && m.starke_vermoegenswerte.begruendung), m.starke_vermoegenswerte && m.starke_vermoegenswerte.quelle),
    kachel("Zyklisch oder strukturell stabil?", zyBadge, t(m.zyklik && m.zyklik.begruendung) || "", m.zyklik && m.zyklik.quelle,
      zZahl ? `<p class="gm-zahl">Zahlen: ${zTxt}${zy && zZahl && ((zy === "stabil") !== (zZahl === "stabil")) ? " – <b>weicht von der Einschätzung ab</b>" : ""}</p>` : ""),
    kachel("Wie kapitalintensiv ist es?", kapBadge, kap ? kap.text : "Kapitalintensität noch nicht berechenbar.", "",
      `<p class="gm-zahl">Aus der Analyse (Tab Kapitalintensität${kbw && kbw.r != null ? " und Kapitalbedarf Wachstum" : ""})${kbw && kbw.r != null ? ` · Δ IC / Δ Umsatz ${fmt(kbw.r, 2)} (${kbw.stufe})` : ""}</p>`)
  ].join("");

  // --- Moat
  const moat = g && g.moat ? g.moat : null;
  const mG = moat ? String(moat.gesamt || "unklar").toLowerCase() : null;
  const mCls = mG === "breit" ? "good" : mG === "schmal" ? "warn" : mG === "keiner" ? "bad" : "na";
  const artName = a => ({ marke: "Marke", netzwerkeffekt: "Netzwerkeffekt", wechselkosten: "Wechselkosten", kostenvorteil: "Kostenvorteil",
    skaleneffekte: "Skaleneffekte", patente_technologie: "Patente / Technologie", lizenzen_regulierung: "Lizenzen / Regulierung", standort_verbund: "Standort / Verbund" })[a] || a;
  const roW = typeof ROR !== "undefined" && ROR ? ROR.roic.slice(start).filter(v => v != null) : [];
  const roAvg = roW.length ? roW.reduce((a, b) => a + b, 0) / roW.length : null;
  const belege = [
    roAvg != null ? [roAvg >= 15 ? "good" : roAvg >= 10 ? "warn" : "bad", `Ø ROIC ${pct(roAvg, 1, false)}`, roAvg >= 15 ? "dauerhaft hohe Rendite – spricht für einen Moat" : roAvg >= 10 ? "solide, aber kein klarer Beleg" : "tief – Wettbewerb drückt die Rendite"] : null,
    PREIS_RES ? [PREIS_RES.cls, "Preissetzungsmacht", PREIS_RES.kurz] : null,
    kap ? [kap.cls, "Kapitalintensität", kap.kurz] : null,
  ].filter(Boolean);
  document.getElementById("gmod-moat").innerHTML = `
    <div class="callout" style="margin-bottom:12px"><span class="badge ${mCls}">${mG ? "MOAT: " + mG.toUpperCase() : "MOAT: NOCH NICHT BEURTEILT"}</span>
      <div><p>${moat ? t(moat.begruendung) : "Den geschaeftsmodell-analyst laufen lassen."}</p></div></div>
    ${moat && moat.quellen && moat.quellen.length ? `<div class="gm-moatliste">${moat.quellen.map(q => { const s = String(q.staerke || "").toLowerCase();
      return `<div class="gm-moat"><span class="badge ${s === "stark" ? "good" : s === "mittel" ? "warn" : "na"}">${esc(q.staerke || "–")}</span>
        <div><b>${esc(artName(q.art))}</b><p>${t(q.begruendung)}</p>${quelleTxt(q.quelle)}</div></div>`; }).join("")}</div>` : ""}
    ${belege.length ? `<h4 style="margin:14px 0 6px;font-size:14px">Belege aus den Zahlen</h4><div class="gm-belege">${belege.map(([c, n, x]) =>
      `<div class="gm-beleg"><span class="badge ${c}">${n}</span><span>${esc(x)}</span></div>`).join("")}</div>` : ""}`;

  // --- Disruptionsrisiken
  const ris = g && g.risiken ? g.risiken : [];
  const rName = a => ({ technologie: "Technologischer Wandel", substitution: "Substitution", regulierung: "Regulierung", wettbewerb: "Wettbewerb", sonstiges: "Sonstiges" })[a] || a;
  const ord = ["technologie", "substitution", "regulierung", "wettbewerb", "sonstiges"];
  const hoch = ris.filter(r => String(r.stufe).toLowerCase() === "hoch").length, mittel = ris.filter(r => String(r.stufe).toLowerCase() === "mittel").length;
  document.getElementById("gmod-risiken").innerHTML = ris.length ? `
    <div class="callout" style="margin-bottom:12px"><span class="badge ${hoch ? "bad" : mittel ? "warn" : "good"}">${hoch ? "▼ HOHES DISRUPTIONSRISIKO" : mittel ? "! MITTLERES DISRUPTIONSRISIKO" : "✓ GERINGES DISRUPTIONSRISIKO"}</span>
      <div><p>${hoch} hoch, ${mittel} mittel, ${ris.length - hoch - mittel} gering eingestuft.</p></div></div>
    <div class="gm-risiken">${ris.slice().sort((a, b) => ord.indexOf(a.art) - ord.indexOf(b.art)).map(r => { const s = String(r.stufe).toLowerCase();
      return `<div class="gm-risiko"><div class="gm-frage">${esc(rName(r.art))}</div><span class="badge ${s === "hoch" ? "bad" : s === "mittel" ? "warn" : "good"}">${esc(r.stufe)}</span>
        <p>${t(r.beschreibung)}</p>${quelleTxt(r.quelle)}</div>`; }).join("")}</div>`
    : '<p class="note">Noch keine Risiken erfasst.</p>';
  document.getElementById("gmod-fazit").innerHTML = g && g.fazit ? `<h4>Fazit</h4><p>${t(g.fazit)}</p>` : "";
  document.getElementById("gmod-fazit").hidden = !(g && g.fazit);
}

// ---------- EPS-Wachstum vs. Eigenkapitalrendite ----------
const ER = { gut: 15, ok: 10, hebel: [5, 10], luecke: [2, 5], trend: [-2, -5] };
function epsRoe() {
  ER_RES = null;
  const karte = document.getElementById("epsroe");
  const ok = R.eps_verwaessert && R.nettogewinn && R.eigenkapital;
  karte.hidden = !ok;
  if (!ok) return;
  const { start, jahre } = bereich();
  const N = D.jahre.length, J = D.jahre;
  const w = k => R[k] ? R[k].werte : Array(N).fill(null);
  const EPS = w("eps_verwaessert"), NI = w("nettogewinn"), EK = w("eigenkapital"), AK = w("aktien_verwaessert");
  const DIVG = w("dividenden_gezahlt"), RK = w("aktienrueckkaeufe");
  // Dividende je Aktie: direkt oder bezahlte Dividenden / Aktien
  const dpsQuelle = R.dividende_je_aktie ? "Bericht" : R.dividenden_gezahlt && R.aktien_verwaessert ? "berechnet" : null;
  const DPS = [...Array(N).keys()].map(i => R.dividende_je_aktie && R.dividende_je_aktie.werte[i] != null ? R.dividende_je_aktie.werte[i]
    : DIVG[i] != null && AK[i] ? Math.abs(DIVG[i]) / AK[i] : null);
  const folge = i => i > 0 && J[i] - J[i - 1] === 1;
  const negEK = [...Array(N).keys()].some(i => i >= start && EK[i] != null && EK[i] <= 0);
  const ROE = [...Array(N).keys()].map(i => {
    if (NI[i] == null || EK[i] == null || EK[i] <= 0) return null;
    const ek = folge(i) && EK[i - 1] != null && EK[i - 1] > 0 ? (EK[i] + EK[i - 1]) / 2 : EK[i];
    return NI[i] / ek * 100;
  });
  const RET = EPS.map((e, i) => e != null && DPS[i] != null ? e - DPS[i] : null);
  const BVPS = EK.map((e, i) => e != null && AK[i] ? e / AK[i] : null);
  const THEO = ROE.map((r, i) => r != null && EPS[i] > 0 && DPS[i] != null ? r * (1 - DPS[i] / EPS[i]) : null);

  // --- Zeitraum
  const idx = [...Array(N).keys()].filter(i => i >= start && EPS[i] != null);
  const a = idx.length >= 2 ? idx[0] : null, b = idx.length >= 2 ? idx[idx.length - 1] : null;
  const n = a != null ? J[b] - J[a] : 0;
  const zwischen = a != null ? [...Array(b - a).keys()].map(k => a + k) : [];      // Jahre a … b-1
  const retOk = zwischen.length && zwischen.every(i => RET[i] != null);
  const sumRet = retOk ? zwischen.reduce((s, i) => s + RET[i], 0) : null;
  const dEps = a != null ? EPS[b] - EPS[a] : null;
  // Buffetts Ein-Dollar-Test (Brief 1984): Hat jeder einbehaltene Franken mindestens einen Franken Börsenwert geschaffen?
  // Je Aktie gerechnet, damit Rückkäufe nicht verfälschen: Kursanstieg ÷ Summe der einbehaltenen Gewinne je Aktie (Jahre a+1 … b).
  const PK = D.kurse ? D.kurse.werte : Array(N).fill(null);
  const kIdx = [...Array(N).keys()].filter(i => i >= start && PK[i] != null && EPS[i] != null);
  const ka = kIdx.length >= 2 ? kIdx[0] : null, kb = kIdx.length >= 2 ? kIdx[kIdx.length - 1] : null;
  const kJahre = ka != null ? J[kb] - J[ka] : 0;
  const halteJ = ka != null ? [...Array(kb - ka).keys()].map(k => ka + 1 + k) : [];
  const hOk = halteJ.length && halteJ.every(i => RET[i] != null);
  const sumRetK = hOk ? halteJ.reduce((s, i) => s + RET[i], 0) : null;
  const dKurs = ka != null ? PK[kb] - PK[ka] : null;
  const dollar = sumRetK != null && sumRetK > 0 ? dKurs / sumRetK : null;
  const kgvA = ka != null && EPS[ka] > 0 ? PK[ka] / EPS[ka] : null, kgvB = kb != null && EPS[kb] > 0 ? PK[kb] / EPS[kb] : null;
  const rRet = dollar;   // Hauptkennzahl des Urteils
  const cg = (x, y) => x > 0 && y > 0 && n > 0 ? (Math.pow(y / x, 1 / n) - 1) * 100 : null;
  const gEps = a != null ? cg(EPS[a], EPS[b]) : null;
  const gNi = a != null ? cg(NI[a], NI[b]) : null;
  const gAk = a != null && AK[a] && AK[b] ? cg(AK[a], AK[b]) : null;
  const roeR = ROE.slice(start).filter(v => v != null);
  const roeAvg = roeR.length ? roeR.reduce((s, v) => s + v, 0) / roeR.length : null;
  const inP = idx.filter(i => EPS[i] > 0 && DPS[i] != null);
  const sE = inP.reduce((s, i) => s + EPS[i], 0), sD = inP.reduce((s, i) => s + DPS[i], 0);
  const quote = inP.length && sE > 0 ? sD / sE * 100 : null;
  const gTheo = roeAvg != null && quote != null ? roeAvg * (1 - quote / 100) : null;
  const k3 = Math.min(3, Math.floor(roeR.length / 2));
  const mittel = x => x.reduce((s, v) => s + v, 0) / x.length;
  const roeTrend = k3 >= 2 ? mittel(roeR.slice(-k3)) - mittel(roeR.slice(0, k3)) : null;
  const roW = typeof ROR !== "undefined" && ROR ? ROR.roic.slice(start).filter(v => v != null) : [];
  const roicAvg = roW.length ? mittel(roW) : null;
  const hebel = roeAvg != null && roicAvg != null ? roeAvg - roicAvg : null;
  const luecke = gEps != null && gTheo != null ? gEps - gTheo : null;
  const rkAnteil = gEps != null && gNi != null ? gEps - gNi : null;

  // --- Prüfliste
  const stufe3 = (v, gut, mittelW, hoeherBesser = true) => v == null ? null
    : hoeherBesser ? (v >= gut ? 1 : v >= mittelW ? 0.5 : 0) : (v <= gut ? 1 : v <= mittelW ? 0.5 : 0);
  const P = [
    ["Ein-Dollar-Test nach Buffett", dollar == null ? null : dollar >= 1 ? 1 : dollar >= 0.5 ? 0.5 : 0,
      !D.kurse ? "Historische Jahresend-Kurse fehlen – den bewertungs-analyst laufen lassen."
        : D.kurse.ohne_wechselkurs && D.kurse.ohne_wechselkurs.length && dollar == null ? `Kurse in anderer Währung ohne Wechselkurs (${D.kurse.ohne_wechselkurs.join(", ")}).`
        : !dpsQuelle ? "Dividende je Aktie fehlt – den bericht-extraktor erneut laufen lassen."
        : sumRetK != null && sumRetK <= 0 ? "Es wurde nichts einbehalten (alles ausgeschüttet) – Test nicht anwendbar."
        : dollar == null ? "Für einzelne Jahre fehlen Kurs, EPS oder Dividende."
        : `Kurs ${fmt(PK[ka], 2)} → ${fmt(PK[kb], 2)} (${dKurs >= 0 ? "+" : "−"}${fmt(Math.abs(dKurs), 2)}) bei ${fmt(sumRetK, 2)} einbehaltenem Gewinn je Aktie ${J[ka] + 1}–${J[kb]} · Ziel ≥ 1.00${kJahre < 5 ? " · ⚠ unter 5 Jahren – Kurse schwanken kurzfristig mit der Stimmung" : ""}`],
    ["ROE stabil oder steigend", roeTrend == null ? null : roeTrend >= ER.trend[0] ? 1 : roeTrend >= ER.trend[1] ? 0.5 : 0,
      roeTrend == null ? "Zu wenige Jahre." : `Ø ROE der letzten ${k3} Jahre ${roeTrend >= 0 ? "+" : "−"}${fmt(Math.abs(roeTrend), 1)} Pp. gegenüber den ersten ${k3}`],
    ["EPS-Wachstum durch ROE gedeckt", luecke == null ? null : luecke <= ER.luecke[0] ? 1 : luecke <= ER.luecke[1] ? 0.5 : 0,
      luecke == null ? "Braucht EPS-Wachstum, ROE und Ausschüttungsquote." : `EPS ${pct(gEps, 1)} p.a. vs. möglich ${pct(gTheo, 1)} p.a. (Ø ROE ${pct(roeAvg, 1, false)} × Einbehaltung ${fmt(100 - quote, 0)} %)`],
    ["ROE ohne starken Schuldenhebel", hebel == null ? null : hebel <= ER.hebel[0] ? 1 : hebel <= ER.hebel[1] ? 0.5 : 0,
      hebel == null ? "ROIC fehlt – den roic-analyst laufen lassen." : `Ø ROE ${pct(roeAvg, 1, false)} vs. Ø ROIC ${pct(roicAvg, 1, false)} (Differenz ${fmt(hebel, 1)} Pp.)`],
  ];

  // --- Urteil
  const WG = { CHF: ["Franken", "Rappen"], EUR: ["Euro", "Cent"], USD: ["Dollar", "Cent"], GBP: ["Pfund", "Pence"] }[D.waehrung] || [D.waehrung, "Hundertstel"];
  const tief = a != null && a > 0 && folge(a) && EPS[a - 1] > 0 && EPS[a] < EPS[a - 1] * 0.9;
  let cls, lab, satz;
  const haupt = rRet != null ? rRet : roeAvg;   // Ein-Dollar-Test, sonst Ø ROE
  if (negEK) [cls, lab, satz] = ["na", "NICHT AUSSAGEKRÄFTIG", "Das Eigenkapital ist im Zeitraum null oder negativ (z. B. nach hohen Aktienrückkäufen). Der ROE ist dann nicht interpretierbar – stattdessen den ROIC verwenden."];
  else if (haupt == null || a == null) [cls, lab, satz] = ["na", "NICHT BERECHENBAR", "Es braucht EPS, Nettogewinn und Eigenkapital für mindestens zwei Jahre."];
  else if (rRet != null) {
    const je = `Jeder einbehaltene ${WG[0]} hat ${J[ka]}–${J[kb]} rund ${fmt(rRet, 2)} ${WG[0]} Börsenwert je Aktie geschaffen`;
    if (rRet >= 1.5) [cls, lab, satz] = ["good", "✓ EIN-DOLLAR-TEST KLAR BESTANDEN", `${je}. Das Einbehalten hat sich für die Aktionäre deutlich gelohnt – genau, was Buffett verlangt.`];
    else if (rRet >= 1) [cls, lab, satz] = ["good", "✓ EIN-DOLLAR-TEST BESTANDEN", `${je}. Das Einbehalten hat mindestens so viel Wert geschaffen, wie eine Ausschüttung gebracht hätte.`];
    else if (rRet >= 0.5) [cls, lab, satz] = ["warn", "! EIN-DOLLAR-TEST KNAPP VERFEHLT", `${je} – weniger als einen. Eine Ausschüttung wäre für die Aktionäre besser gewesen.`];
    else [cls, lab, satz] = ["bad", "▼ EIN-DOLLAR-TEST NICHT BESTANDEN", `${je}. Das einbehaltene Geld hat an der Börse kaum Wert geschaffen – Buffett würde das Management hier kritisch sehen.`];
    if (kgvA != null && kgvB != null && Math.abs(kgvB / kgvA - 1) > 0.3)
      satz += ` Achtung: Das Kurs-Gewinn-Verhältnis hat sich von ${fmt(kgvA, 1)} auf ${fmt(kgvB, 1)} ${kgvB > kgvA ? "erhöht – ein Teil des Ergebnisses ist bessere Stimmung, nicht Leistung" : "verringert – das Ergebnis ist eher zu streng, weil die Börse die Aktie heute tiefer bewertet"}.`;
    if (kJahre < 5) satz += ` Der Zeitraum ist kürzer als 5 Jahre – Buffett misst über mindestens 5 Jahre, weil Kurse kurzfristig schwanken.`;
  }
  else if (haupt >= ER.gut) [cls, lab, satz] = ["good", "✓ HOHE EIGENKAPITALRENDITE", `Der Ø ROE liegt bei ${pct(roeAvg, 1, false)}. Den Ein-Dollar-Test kann das Dashboard erst mit historischen Kursen und der Dividende je Aktie rechnen.`];
  else if (haupt >= ER.ok) [cls, lab, satz] = ["warn", "! MITTELMÄSSIG", `Der Ø ROE liegt bei ${pct(roeAvg, 1, false)} – ordentlich, aber kein Beleg für besonders profitables Wachstum. Den Ein-Dollar-Test kann das Dashboard erst mit historischen Kursen rechnen.`];
  else [cls, lab, satz] = ["bad", "▼ TIEFE EIGENKAPITALRENDITE", `Der Ø ROE liegt nur bei ${pct(roeAvg, 1, false)} – steigende Gewinne je Aktie sind hier wenig wert.`];
  if (cls !== "na") {
    if (roeTrend != null && roeTrend < ER.trend[1]) { satz += ` Achtung: Der ROE ist gesunken (${fmt(roeTrend, 1)} Pp.) – das Wachstum braucht immer mehr Eigenkapital.`; if (cls === "good") { cls = "warn"; lab = "! PROFITABEL, ABER ROE SINKT"; } }
    if (tief) satz += ` Vorsicht: ${J[a]} war ein schwaches Jahr (EPS ${fmt(EPS[a], 2)} nach ${fmt(EPS[a - 1], 2)}) – ein Teil des Zuwachses ist Erholung, nicht Rendite auf neues Kapital. Zum Vergleich einen längeren Zeitraum wählen.`;
    if (luecke != null && luecke > ER.luecke[1] && !tief) satz += ` Das EPS wächst deutlich schneller, als der ROE allein erlaubt – das Wachstum kommt auch aus ${rkAnteil != null && rkAnteil > 1 ? "Aktienrückkäufen" : "anderen Quellen"} oder mehr Schulden.`;
    if (hebel != null && hebel > ER.hebel[1]) satz += ` Der ROE liegt weit über dem ROIC: Ein Teil der Eigenkapitalrendite stammt aus Fremdkapital.`;
  }
  ER_RES = { dollar: rRet, cls, lab, kJahre, roeAvg, roicAvg };
  document.getElementById("epsroe-urteil").innerHTML = `<span class="badge ${cls}">${lab}</span><div>
    <h3>${rRet != null ? `Ein-Dollar-Test ${J[ka]}–${J[kb]}: ${fmt(rRet, 2)} ${WG[0]} Börsenwert je einbehaltenem ${WG[0]}` : "EPS-Wachstum vs. Eigenkapitalrendite"}</h3><p>${satz}</p></div>`;

  const z = (t, wv, s) => `<div class="zeile">${t}<b>${wv}</b>${s ? `<span style="font-size:12px;color:var(--text-3)">${s}</span>` : ""}</div>`;
  document.getElementById("epsroe-kpis").innerHTML =
    z("EPS-Wachstum", pct(gEps, 1), "CAGR im Zeitraum") +
    z("Ø ROE", pct(roeAvg, 1, false), roeTrend == null ? "" : `Trend ${roeTrend >= 0 ? "▲" : "▼"} ${fmt(Math.abs(roeTrend), 1)} Pp.`) +
    z("Mögliches Wachstum", pct(gTheo, 1), quote == null ? "Dividende fehlt" : `ROE × Einbehaltung (Ausschüttung ${fmt(quote, 0)} %)`) +
    z("Nettogewinn vs. Aktienzahl", `${pct(gNi, 1)} / ${pct(gAk, 1)}`, rkAnteil == null ? "p.a." : `p.a. · ${fmt(Math.abs(rkAnteil), 1)} Pp. des EPS-Wachstums ${rkAnteil >= 0 ? "aus weniger Aktien" : "durch Verwässerung verloren"}`);

  document.getElementById("epsroe-pruef").innerHTML = `<div class="note" style="margin-bottom:6px">Prüfliste (✓ erfüllt · ½ teilweise · ✗ nicht erfüllt · – keine Daten)</div>` +
    P.map(([nm, v, t]) => `<div class="pruef-zeile ${v === 1 ? "ja" : ""}"><b>${v == null ? "–" : v === 1 ? "✓" : v === 0.5 ? "½" : "✗"} ${nm}</b><span>${t}</span></div>`).join("") +
    (dpsQuelle === "berechnet" ? `<div class="note" style="margin-top:6px">Dividende je Aktie berechnet aus bezahlten Dividenden / verwässerte Aktien.</div>` : "");

  // --- Charts
  const sl = x => x.slice(start);
  const c1 = basis(v => pct(v, 0, false));
  zeichne("c-epsroe", { type: "bar", data: { labels: jahre, datasets: [
    { ...balken("EPS-Wachstum zum Vorjahr", sl(yoy(EPS)), sl(yoy(EPS)).map(v => v != null && v < 0 ? css("--s8") : css("--s1"))), order: 3 },
    { ...linie("ROE", sl(ROE), css("--s2")), order: 1 },
    ...(THEO.some(v => v != null) ? [{ ...linie("Mögliches Wachstum (ROE × Einbehaltung)", sl(THEO), css("--s3")), borderDash: [5, 4], order: 2 }] : [])
  ] }, options: c1 });
  const roicK = document.getElementById("epsroe-roic-wrap");
  roicK.hidden = !roW.length;
  if (roW.length) zeichne("c-epsroe-roic", { type: "line", data: { labels: jahre, datasets: [
    linie("ROE", sl(ROE), css("--s2")), linie("ROIC", ROR.roic.slice(start), css("--s4"))
  ] }, options: basis(v => pct(v, 0, false)) });

  // --- Tabelle
  let kum = 0;
  const zeilen = [...Array(N).keys()].filter(i => i >= start).map(i => {
    const kumTxt = ka != null && i > ka && i <= kb && RET[i] != null ? fmt(kum += RET[i], 2) : "";
    return `<tr><td>${J[i]}</td><td>${fmt(PK[i], 2)}</td><td>${fmt(EPS[i], 2)}</td><td>${fmt(DPS[i], 2)}</td><td>${fmt(RET[i], 2)}</td><td>${kumTxt}</td>
      <td>${pct(ROE[i], 1, false)}</td><td>${fmt(BVPS[i], 2)}</td><td>${RK[i] == null ? "–" : fmt(Math.abs(RK[i]))}</td></tr>`;
  }).join("");
  document.getElementById("epsroe-tabelle").innerHTML = `<thead><tr><th>Jahr</th><th>Kurs Jahresende</th><th>EPS</th><th>Dividende je Aktie</th><th>Einbehalten je Aktie</th>
    <th>Kumuliert einbehalten</th><th>ROE</th><th>Eigenkapital je Aktie</th><th>Aktienrückkäufe (${EINHEIT})</th></tr></thead><tbody>${zeilen}</tbody>`;
}

// ---------- Verschuldung ----------
const VS = D.verschuldung;
const VSKEY = "vs-" + D.ticker;
let VSANP = (() => { try { return { leasing: false, refi: null, ...JSON.parse(localStorage.getItem(VSKEY) || "{}") }; } catch (e) { return { leasing: false, refi: null }; } })();
const speichereVs = () => { try { localStorage.setItem(VSKEY, JSON.stringify(VSANP)); } catch (e) {} };
const BRANCHEN = {
  bank: ["bad", "Bank", "nicht anwendbar", "Zinsen und Schulden sind das Geschäft selbst. EBIT, Free Cashflow, ROIC, Zinsdeckung und Liquiditätsgrade sind nicht aussagekräftig. Stattdessen: Rendite auf das materielle Eigenkapital (ROTE), harte Kernkapitalquote (CET1), Kosten-Ertrags-Verhältnis, Zinsmarge, Kreditausfälle."],
  versicherung: ["bad", "Versicherung", "nicht anwendbar", "Prämien fliessen vor den Schadenzahlungen, Kapitalanlagen und Rückstellungen dominieren die Bilanz. Stattdessen: Combined Ratio, Solvenzquote (SST/Solvency II), Kapitalanlagerendite, Reservequalität."],
  immobilien: ["warn", "Immobiliengesellschaft", "eingeschränkt", "Neubewertungsgewinne blähen den Gewinn auf, hohe Verschuldung ist üblich. Wichtiger: FFO (Mittelzufluss aus Vermietung), NAV/NTA je Aktie, Belehnungsgrad (LTV), Leerstand. Gewinnwachstum und ROE nur mit Vorsicht lesen."],
  holding: ["warn", "Holding / Beteiligungsgesellschaft", "eingeschränkt", "Der Wert steckt in den Beteiligungen; konsolidierte Kennzahlen vermischen sehr unterschiedliche Geschäfte. Besser: Summe der Teile (Sum of the Parts), Holding-Abschlag, Nettoinventarwert."],
  rohstoff: ["warn", "Rohstoffe / Bergbau / Öl & Gas", "eingeschränkt", "Gewinne folgen dem Rohstoffpreis. Kennzahlen immer über einen ganzen Zyklus mitteln, Spitzenjahre nicht hochrechnen. Wichtig zusätzlich: Reserven, Förderkosten je Einheit, Lebensdauer der Minen/Felder."],
  fruehphase: ["warn", "Wachstums- oder Frühphasenfirma ohne stabile Gewinne", "eingeschränkt", "Bei Verlusten sind CAGR, ROE, Zinsdeckung und Buchwertwachstum nicht sinnvoll. Massgebend: Cash-Reichweite (Tab Liquidität), Umsatzwachstum, Bruttomarge, Weg zur Gewinnschwelle."],
  industrie_mit_finanzsparte: ["warn", "Industrie mit eigener Finanzsparte (z. B. Autobank, Leasing)", "eingeschränkt", "Die Schulden der Finanzsparte (Kundenfinanzierung) verzerren Verschuldung, Liquidität und ROIC des Konzerns. Wenn möglich das Industriegeschäft separat betrachten – viele Berichte weisen es getrennt aus."],
  versorger: ["na", "Versorger / regulierte Netze", "anwendbar mit angepassten Massstäben", "Stabile, regulierte Erträge erlauben mehr Schulden: Zinsdeckung 3–4 und Nettoschulden/EBITDA bis 4 sind üblich. Häufig Hybridkapital."],
};
const brancheTyp = () => { const a = typeof VS !== "undefined" && VS && VS.qualitativ && !VS.qualitativ.fehler ? VS.qualitativ.branche_typ : null;
  const b = typeof GM !== "undefined" && GM && !GM.fehler ? GM.branche_typ : null; const t = String(a || b || "").toLowerCase(); return t === "finanz" ? "bank" : t; };
const istFinanzTyp = t => t === "bank" || t === "versicherung";
let VS_RES = null;   // Nettoschulden und Zinssatz je Jahr, für den ROE-Vergleich
const VSSKALA = { icr: [8, 5, 3, 2, 1], de: [0.3, 0.8] };

function icrStufe(v) {
  if (v == null) return ["na", "keine Daten", null];
  if (v < 1) return ["bad", "gefährlich", 3];
  if (v < 2) return ["bad", "kritisch", 3];
  if (v < 3) return ["bad", "schwach", 2];
  if (v < 5) return ["warn", "genauer prüfen", 1];
  if (v < 8) return ["good", "solide", 0];
  return ["good", "sehr gut", 0];
}
function ndStufe(v, typ) {
  if (v == null) return ["na", "keine Daten", null];
  if (v < 0) return ["good", "Nettocash", 0];
  if (v < 1) return ["good", "sehr stark", 0];
  if (v < 2) return ["good", "solide", 0];
  const zyk = typ === "zyklisch", stabil = typ === "versorger" || typ === "immobilien";
  if (v < 3) return zyk ? ["warn", "erhöht (zyklisch)", 2] : ["warn", "okay", 1];
  if (v < 4) return zyk ? ["bad", "riskant (zyklisch)", 3] : stabil ? ["warn", "für stabile Branchen noch okay", 1] : ["warn", "erhöht", 2];
  return ["bad", "riskant", 3];
}
function deStufe(v) {
  if (v == null) return ["na", "keine Daten", null];
  if (v < VSSKALA.de[0]) return ["good", "konservativ", 0];
  if (v <= VSSKALA.de[1]) return ["warn", "moderat", 1];
  return ["bad", "stark gehebelt", 2];
}

function verschuldung() {
  VS_RES = null; VS_URTEIL = null;
  const sek = document.getElementById("vs");
  const S = VS && VS.reihen ? VS.reihen : {};
  const Q = VS && VS.qualitativ && !VS.qualitativ.fehler ? VS.qualitativ : {};
  const hatDaten = R.operatives_ergebnis && (S.zinsaufwand || S.finanzschulden_lang || R.nettofinanzschulden || R.langfristige_schulden);
  sek.hidden = !hatDaten;
  if (!hatDaten) return;
  const { start, jahre } = bereich();
  const N = D.jahre.length, J = D.jahre;
  const s = k => S[k] || Array(N).fill(null);
  const r = k => R[k] ? R[k].werte : Array(N).fill(null);
  const nz = v => v == null ? 0 : Math.abs(v);
  const typ = brancheTyp();
  const HF = VSANP.hybrid50 ? 0.5 : 1;   // Anteil des Hybridkapitals, der als Schulden zählt
  const HY = R.hybridkapital_ek ? R.hybridkapital_ek.werte : Array(N).fill(null), HK = R.hybrid_kupons ? R.hybrid_kupons.werte : Array(N).fill(null);
  const EBIT = r("operatives_ergebnis"), OCF = r("operativer_cashflow"), FCF = r("free_cashflow"), EK = r("eigenkapital"), NI = r("nettogewinn");
  const DA0 = R.d_und_a ? R.d_und_a.werte : D.kapital && D.kapital.da ? D.kapital.da : Array(N).fill(null);
  const LDA = S.leasing_abschreibungen || (D.owner ? D.owner.grund.rou : null) || Array(N).fill(null);
  const L = VSANP.leasing;
  const zinsImOcf = Q.zinsen_im_operativen_cf;   // true / false / undefined

  // --- Jahreswerte
  const ZINS = [...Array(N).keys()].map(i => s("zinsaufwand")[i] == null ? null : nz(s("zinsaufwand")[i]) + nz(s("aktivierte_zinsen")[i]) + HF * nz(HK[i]));
  const ZBEZ = s("gezahlte_zinsen").map(v => v == null ? null : Math.abs(v));
  const ICR = ZINS.map((z, i) => z && EBIT[i] != null ? EBIT[i] / z : null);
  const CICR = ZBEZ.map((z, i) => z && OCF[i] != null ? (OCF[i] + (zinsImOcf === false ? 0 : z)) / z : null);
  const fsDa = s("finanzschulden_kurz").some(v => v != null) || s("finanzschulden_lang").some(v => v != null);
  const BRUTTO = [...Array(N).keys()].map(i => {
    if (fsDa) { const k = s("finanzschulden_kurz")[i], l = s("finanzschulden_lang")[i];
      if (k == null && l == null) return null; return nz(k) + nz(l) + (L ? nz(s("leasingverbindlichkeiten")[i]) : 0) + HF * nz(HY[i]); }
    return R.langfristige_schulden && R.langfristige_schulden.werte[i] != null ? R.langfristige_schulden.werte[i] + HF * nz(HY[i]) : null;
  });
  const CASH = [...Array(N).keys()].map(i => s("fluessige_mittel")[i] == null ? null : nz(s("fluessige_mittel")[i]) + nz(s("kurzfristige_finanzanlagen")[i]));
  let ndQuelle = "berechnet: verzinsliche Schulden − flüssige Mittel − kurzfristige Finanzanlagen";
  const ND = [...Array(N).keys()].map(i => fsDa && BRUTTO[i] != null && CASH[i] != null ? BRUTTO[i] - CASH[i] : null);
  if (!ND.some(v => v != null) && R.nettofinanzschulden) { R.nettofinanzschulden.werte.forEach((v, i) => ND[i] = v); ndQuelle = "wie im Bericht ausgewiesen (Nettofinanzschulden)"; }
  {
    const fsO = i => fsDa ? nz(s("finanzschulden_kurz")[i]) + nz(s("finanzschulden_lang")[i]) : null;
    VS_RES = { ND, zinssatz: ZINS.map((z, i) => { const f = fsO(i); if (z == null || !f) return null;
      const fv = i > 0 && J[i] - J[i - 1] === 1 && fsO(i - 1) ? (f + fsO(i - 1)) / 2 : f; return z / fv * 100; }) };
    // Hybridkapital: Wirkung auf Debt to Equity im letzten Jahr
    let iH = null; for (let i = N - 1; i >= 0; i--) if (HY[i] != null && R.eigenkapital && R.eigenkapital.werte[i] != null) { iH = i; break; }
    if (iH != null && nz(HY[iH]) > 0) {
      const ek = R.eigenkapital.werte[iH], h = nz(HY[iH]), b = BRUTTO[iH];
      VS_RES.hyb = { jahr: J[iH], betrag: h, anteil: ek + h > 0 ? h / (ek + h) * 100 : null, hf: HF,
        deVor: b != null && ek + h > 0 ? (b - HF * h) / (ek + h) : null, deNach: b != null && ek > 0 ? b / ek : null };
    }
  }
  const EBITDA = EBIT.map((e, i) => e == null || DA0[i] == null ? null : e + DA0[i] + (L ? nz(LDA[i]) : 0));
  const NDE = ND.map((n, i) => n == null || EBITDA[i] == null ? null : n < 0 ? (EBITDA[i] > 0 ? n / EBITDA[i] : -0.01) : EBITDA[i] > 0 ? n / EBITDA[i] : Infinity);
  const DE = BRUTTO.map((b, i) => b != null && EK[i] > 0 ? b / EK[i] : null);
  const negEK = EK.some((e, i) => i >= start && e != null && e <= 0);

  // --- Zeitraum-Kennzahlen
  const imZ = arr => arr.map((v, i) => [i, v]).filter(([i, v]) => i >= start && v != null && isFinite(v));
  const kenn = arr => { const x = imZ(arr); if (!x.length) return null;
    const tief = x.reduce((m, p) => p[1] < m[1] ? p : m); const last = x[x.length - 1];
    return { avg: x.reduce((a, p) => a + p[1], 0) / x.length, tief: tief[1], tiefJ: J[tief[0]], letzt: last[1], letztJ: J[last[0]], n: x.length }; };
  const kI = kenn(ICR), kC = kenn(CICR);
  const lastIdx = arr => { for (let i = N - 1; i >= start; i--) if (arr[i] != null) return i; return null; };
  const iND = lastIdx(ND), iDE = lastIdx(DE), iNDE = (() => { for (let i = N - 1; i >= start; i--) if (NDE[i] != null) return i; return null; })();
  const ndeL = iNDE == null ? null : NDE[iNDE];

  // --- Fälligkeiten
  const FA = (Q.faelligkeiten || []).filter(f => f.betrag != null);
  const faTotal = FA.reduce((a, f) => a + nz(f.betrag), 0);
  const jahrNum = f => parseInt(String(f.jahr).slice(0, 4));
  const stichtag = Q.stichtag || J[N - 1];
  const fa3 = FA.filter(f => !isNaN(jahrNum(f)) && jahrNum(f) <= stichtag + 3).reduce((a, f) => a + nz(f.betrag), 0);
  const fcfL = FCF.slice(-3).filter(v => v != null);
  const fcfAvg = fcfL.length ? fcfL.reduce((a, b) => a + b, 0) / fcfL.length : null;
  const cashL = CASH[N - 1];
  const verfuegbar3 = cashL != null ? cashL + 3 * Math.max(fcfAvg || 0, 0) : null;
  const deckung3 = fa3 > 0 && verfuegbar3 != null ? verfuegbar3 / fa3 : null;
  const groesst = FA.length ? FA.reduce((m, f) => nz(f.betrag) > nz(m.betrag) ? f : m) : null;
  const klumpenAnteil = groesst && faTotal > 0 ? nz(groesst.betrag) / faTotal * 100 : null;
  const klumpenAgent = (Q.klumpen || []);
  const kStufe = klumpenAnteil == null ? null : klumpenAnteil > 40 ? 2 : klumpenAnteil > 25 ? 1 : 0;
  const kAgentMax = klumpenAgent.reduce((m, k) => Math.max(m, ({ hoch: 2, mittel: 1 })[String(k.stufe).toLowerCase()] || 0), 0);
  const groesstGedeckt = groesst && cashL != null ? nz(groesst.betrag) <= cashL + Math.max(fcfAvg || 0, 0) : null;

  // --- Zinsstruktur & Refinanzierung
  const zs = Q.zinsstruktur || {};
  const iZ = lastIdx(ZINS);
  const fsOhneL = i => fsDa ? nz(s("finanzschulden_kurz")[i]) + nz(s("finanzschulden_lang")[i]) : BRUTTO[i];
  const avgZins = Q.durchschnittszins != null ? Q.durchschnittszins
    : iZ != null && fsOhneL(iZ) ? ZINS[iZ] / ((fsOhneL(iZ) + (iZ > 0 && fsOhneL(iZ - 1) ? fsOhneL(iZ - 1) : fsOhneL(iZ))) / 2) * 100 : null;
  const refiStd = Q.refinanzierungszins && Q.refinanzierungszins.wert != null ? Q.refinanzierungszins.wert : avgZins != null ? avgZins + 2 : null;
  const refi = VSANP.refi != null ? VSANP.refi : refiStd;
  // Instrumente mit bekanntem Zins, die in 3 Jahren fällig werden: deren Kupon statt Ø Zins
  const instr3 = (Q.instrumente || []).filter(x => x.betrag != null && x.zins != null && !isNaN(parseInt(x.faellig)) && parseInt(x.faellig) <= stichtag + 3);
  const instrSumme = instr3.reduce((a, x) => a + nz(x.betrag), 0);
  const restFa3 = Math.max(fa3 - instrSumme, 0);
  const mehrzins = refi == null || fa3 <= 0 || (avgZins == null && !instr3.length) ? null
    : instr3.reduce((a, x) => a + nz(x.betrag) * Math.max(refi - x.zins, 0) / 100, 0) + (avgZins != null ? restFa3 * Math.max(refi - avgZins, 0) / 100 : 0);
  const ebitL = iZ != null ? EBIT[iZ] : null;
  const icrNeu = mehrzins != null && ebitL != null && ZINS[iZ] ? ebitL / (ZINS[iZ] + mehrzins) : null;
  const varAnteil = zs.variabel_anteil != null ? zs.variabel_anteil : null;
  const brL = lastIdx(BRUTTO);
  const schock = varAnteil != null && brL != null ? fsOhneL(brL) * varAnteil / 100 * 0.01 : null;
  // Stresstest: EBIT unverändert / −X %, Zins heute / Refinanzierung 3 J / alles zum Refi-Zins
  const minus = VSANP.ebitMinus != null ? VSANP.ebitMinus : typ === "zyklisch" ? 50 : 30;
  const zH = iZ != null ? ZINS[iZ] : null, eH = ebitL;
  const zR3 = mehrzins != null && zH != null ? zH + mehrzins : null;
  const zAll = refi != null && avgZins && zH != null ? zH * Math.max(refi / avgZins, 1) : null;
  const eS = eH != null ? eH * (1 - minus / 100) : null;
  const zq = (e, z) => e != null && z ? e / z : null;
  const stressIcr = zq(eS, zR3 != null ? zR3 : zH);
  if (VS_RES) VS_RES.stress = { icr: stressIcr, minus, refi, jahr: iZ != null ? J[iZ] : null };

  // --- Bedingungen
  const cov = Q.covenants || [];
  const covEng = cov.some(c => String(c.spielraum).toLowerCase() === "eng");
  const covMittel = cov.some(c => String(c.spielraum).toLowerCase() === "mittel");

  // --- Gesamturteil
  const istFinanz = istFinanzTyp(typ);
  const iS = icrStufe(kI && kI.tief), cS = icrStufe(kC && kC.tief), nS = ndStufe(ndeL, typ), dS = negEK ? ["na", "Eigenkapital negativ", 2] : deStufe(iDE == null ? null : DE[iDE]);
  const fS = deckung3 == null ? null : deckung3 >= 1 ? 0 : deckung3 >= 0.5 ? 1 : 2;
  const befunde = [
    ["Zinsdeckung EBIT (Tiefstwert)", iS[2]], ["Zinsdeckung Cashflow (Tiefstwert)", cS[2]], ["Nettoschulden / EBITDA", nS[2]],
    ["Debt to Equity", dS[2]], ["Fälligkeiten 3 Jahre gedeckt", fS], ["Klumpenrisiko", kStufe == null && !klumpenAgent.length ? null : Math.max(kStufe || 0, kAgentMax)],
    ["Covenants", cov.length ? (covEng ? 2 : covMittel ? 1 : 0) : null],
    ["Stresstest (EBIT −" + minus + " %, höhere Zinsen)", stressIcr == null ? null : Math.min(icrStufe(stressIcr)[2], 2)],
  ].filter(b => b[1] != null);
  const maxS = befunde.reduce((m, b) => Math.max(m, b[1]), 0), sumS = befunde.reduce((a, b) => a + b[1], 0);
  let cls, lab, satz;
  if (istFinanz) [cls, lab, satz] = ["na", "NICHT ANWENDBAR", "Bei Banken und Versicherungen sind Zinsen und Schulden das Geschäft selbst. Zinsdeckung und Nettoschulden/EBITDA sind hier nicht aussagekräftig – stattdessen Eigenkapitalquoten (z. B. CET1, Solvenzquote) betrachten."];
  else if (!befunde.length) [cls, lab, satz] = ["na", "NICHT BEURTEILBAR", "Es fehlen Zinsen und Schulden – den schulden-analyst laufen lassen."];
  else if (maxS >= 3) [cls, lab, satz] = ["bad", "▼ HOHES FINANZIERUNGSRISIKO", "Mindestens eine Kennzahl liegt im kritischen Bereich. In einer schwachen Phase könnte das Unternehmen Mühe haben, Zinsen zu zahlen oder Schulden zu refinanzieren – das kann Aktionäre viel Geld kosten (Kapitalerhöhung, Dividendenkürzung)."];
  else if (!kI && !kC) [cls, lab, satz] = ["na", "NUR TEILWEISE BEURTEILBAR", `Ohne Zinsaufwand und bezahlte Zinsen fehlt die wichtigste Kennzahl, die Zinsdeckung. Beurteilt sind nur: ${befunde.map(b => b[0]).join(", ")} – den schulden-analyst laufen lassen.`];
  else if (maxS === 2 || sumS >= 3) [cls, lab, satz] = ["warn", "! GENAUER PRÜFEN", "Die Verschuldung ist tragbar, aber einzelne Punkte verdienen Aufmerksamkeit – vor allem, wie sich die Kennzahlen in einem schwachen Jahr verhalten."];
  else if (ndeL != null && ndeL < 0 && kI && kI.tief >= 8) [cls, lab, satz] = ["good", "✓ SEHR SOLIDE – NETTOCASH", "Das Unternehmen hat mehr flüssige Mittel als verzinsliche Schulden, und der Gewinn deckt die Zinsen auch im schwächsten Jahr bequem. Finanzierungsrisiko praktisch keines."];
  else [cls, lab, satz] = ["good", "✓ SOLIDE FINANZIERT", "Zinsen und Schulden sind gut gedeckt – auch im schwächsten Jahr des Zeitraums."];
  const kritisch = befunde.filter(b => b[1] >= 2).map(b => b[0]);
  if (kritisch.length && !istFinanz) satz += ` Auffällig: ${kritisch.join(", ")}.`;
  const beobachten = befunde.filter(b => b[1] === 1).map(b => b[0]);
  if (beobachten.length && !istFinanz) satz += ` Im Auge behalten: ${beobachten.join(", ")}.`;
  if (typ === "zyklisch" && !istFinanz) satz += " Zyklisches Geschäft: strengere Massstäbe bei Nettoschulden/EBITDA (ab 3 riskant).";
  if ((typ === "versorger" || typ === "immobilien") && !istFinanz) satz += " Stabile Branche: Zinsdeckung von 3–4 und Nettoschulden/EBITDA bis 4 sind hier üblich.";
  const hy = VS_RES && VS_RES.hyb;
  if (hy && hy.anteil != null) satz += hy.anteil >= 5
    ? ` <b>Hybridkapital:</b> ${fmt(hy.betrag)} ${EINHEIT} (${fmt(hy.anteil, 0)} % des ausgewiesenen Eigenkapitals) zählen hier ${hy.hf === 1 ? "voll" : "zur Hälfte"} als Schulden – Debt to Equity ${fmt(hy.deVor, 2)} → ${fmt(hy.deNach, 2)} (${hy.jahr}).`
    : ` Hybridkapital ist vorhanden, aber klein (${fmt(hy.anteil, 1)} % des Eigenkapitals).`;
  VS_URTEIL = { cls, lab, satz };
  document.getElementById("vs-urteil").innerHTML = `<span class="badge ${cls}">${lab}</span><div><h3>Verschuldung ${jahre[0]}–${jahre[jahre.length - 1]}</h3><p>${satz}</p></div>`;

  const fx = (v, d = 1) => v == null ? "–" : !isFinite(v) ? "∞" : fmt(v, d) + "×";
  const z = (t, w, b, sub) => `<div class="zeile">${t}<b>${w}</b>${b ? `<span class="badge ${b[0]}" style="margin-top:6px;display:inline-block">${b[1]}</span>` : ""}${sub ? `<span style="display:block;font-size:12px;color:var(--text-3);margin-top:4px">${sub}</span>` : ""}</div>`;
  document.getElementById("vs-kpis").innerHTML =
    z("Zinsdeckung EBIT", kI ? fx(kI.tief) : "–", kI ? iS : null, kI ? `Tiefstwert ${kI.tiefJ} · Ø ${fx(kI.avg)} · ${kI.letztJ}: ${fx(kI.letzt)}` : "Zinsaufwand fehlt") +
    z("Zinsdeckung Cashflow", kC ? fx(kC.tief) : "–", kC ? cS : null, kC ? `Tiefstwert ${kC.tiefJ} · Ø ${fx(kC.avg)} · ${kC.letztJ}: ${fx(kC.letzt)}` : "Bezahlte Zinsen fehlen") +
    z("Nettoschulden / EBITDA", ndeL == null ? "–" : ndeL < 0 ? "Nettocash" : fx(ndeL), ndeL == null ? null : nS, iNDE == null ? (!DA0.some(v => v != null) ? "Abschreibungen (D&A) fehlen – owner-earnings-analyst laufen lassen" : ND.some(v => v != null) ? "" : "Nettoschulden nicht berechenbar") : `${J[iNDE]} · Nettoschulden ${fmt(ND[iNDE])} ${EINHEIT}`) +
    z("Debt to Equity", iDE == null ? "–" : fmt(DE[iDE], 2), iDE == null && !negEK ? null : dS, iDE == null ? (negEK ? "Eigenkapital ≤ 0" : "") : `${J[iDE]} · verzinsliche Schulden / Eigenkapital`);
  document.getElementById("vs-leasing").checked = L;
  document.getElementById("vs-hybrid").checked = !!VSANP.hybrid50;
  document.getElementById("vs-hybrid-l").hidden = !(VS_RES && VS_RES.hyb);
  document.getElementById("vs-leasing-l").hidden = !fsDa || !s("leasingverbindlichkeiten").some(v => v != null);

  // --- Charts
  const sl = x => x.slice(start).map(v => v == null || !isFinite(v) ? null : v);
  const hl = (lab, w, farbe) => ({ ...linie(lab, jahre.map(() => w), farbe || css("--text-3")), borderDash: [5, 4], pointRadius: 0, pointHoverRadius: 0, borderWidth: 1.2 });
  const maxIcr = Math.max(...sl(ICR).concat(sl(CICR)).filter(v => v != null), 10);
  const ci = basis(v => fmt(v, v < 10 ? 1 : 0) + "×");
  if (maxIcr > 40) { ci.scales.y.type = "logarithmic"; ci.scales.y.min = 0.5; }
  ci.plugins.legend.labels.filter = it => !/^Grenze/.test(it.text);
  ci.plugins.tooltip.filter = it => !/^Grenze/.test(it.dataset.label);
  zeichne("c-vs-icr", { type: "line", data: { labels: jahre, datasets: [
    linie("EBIT / Zinsaufwand", sl(ICR), css("--s1")), linie("Operativer Cashflow / bezahlte Zinsen", sl(CICR), css("--s2")),
    hl("Grenze 8 (sehr gut)", 8, css("--good")), hl("Grenze 3 (prüfen)", 3, css("--warn")), hl("Grenze 1 (gefährlich)", 1, css("--bad"))
  ] }, options: ci });
  document.getElementById("vs-icr-note").innerHTML = `Skala: ≥ 8 sehr gut · 5–8 solide · 3–5 genauer prüfen · 2–3 schwach · 1–2 kritisch · &lt; 1 gefährlich. ` +
    `Zinsaufwand brutto inkl. aktivierter Zinsen${HK.some(v => v) ? ` und ${HF === 1 ? "" : "der Hälfte der "}Kupons auf Hybridkapital` : ""}. ` + (zinsImOcf === false ? "Bezahlte Zinsen stehen im Finanzierungs-Cashflow – OCF unverändert." :
      zinsImOcf === true ? "Bezahlte Zinsen sind im operativen Cashflow abgezogen und werden für die Deckung zurückgerechnet." :
      "<b>Annahme:</b> bezahlte Zinsen sind im operativen Cashflow abgezogen (wird zurückgerechnet) – vom schulden-analyst bestätigen lassen.");
  document.getElementById("vs-icr-text").innerHTML = `<p><b>EBIT / Zinsaufwand</b> beantwortet: Ist das Geschäft profitabel genug, um die Zinsen <i>theoretisch</i> zu decken? ` +
    `<b>Operativer Cashflow / bezahlte Zinsen</b> beantwortet: Kommt genug <i>echtes Geld</i> herein, um sie tatsächlich zu bezahlen? ` +
    `Massgebend ist der <b>Tiefstwert</b>: Er zeigt, wie viel Luft in einem schlechten Jahr bleibt.</p>`;

  const cg = basis(v => fmt(v, 1) + "×");
  cg.plugins.legend.labels.filter = it => !/^Grenze/.test(it.text);
  cg.plugins.tooltip.filter = it => !/^Grenze/.test(it.dataset.label);
  zeichne("c-vs-grade", { type: "line", data: { labels: jahre, datasets: [
    linie("Nettoschulden / EBITDA", sl(NDE), css("--s1")), linie("Debt to Equity", sl(DE), css("--s4")),
    hl("Grenze 2 (ND/EBITDA solide)", 2, css("--good")), hl(`Grenze ${typ === "zyklisch" ? 3 : 4} (riskant)`, typ === "zyklisch" ? 3 : 4, css("--bad"))
  ] }, options: cg });
  document.getElementById("vs-grade-note").innerHTML = `Nettoschulden/EBITDA: &lt; 1 sehr stark · 1–2 solide · 2–3 okay · 3–4 erhöht · &gt; 4 riskant (zyklisch ab 3 riskant, Versorger bis 4 okay). ` +
    `Debt to Equity: &lt; 0.3 konservativ · 0.3–0.8 moderat · &gt; 0.8 stark gehebelt. Negative Werte = Nettocash.`;
  const cs = basis(v => fmt(v));
  zeichne("c-vs-schulden", { type: "bar", data: { labels: jahre, datasets: [
    balken("Verzinsliche Schulden", sl(BRUTTO), css("--s8")), balken("Flüssige Mittel", sl(CASH), css("--s3")),
    { ...linie("Nettoschulden", sl(ND), css("--s1")), type: "line" }
  ] }, options: cs });
  document.getElementById("vs-schulden-note").innerHTML = `${EINHEIT} · Nettoschulden ${ndQuelle}${L ? " · inkl. Leasingverbindlichkeiten" : " · ohne Leasing"}` +
    (!fsDa && R.langfristige_schulden ? " · <b>Nur langfristige Schulden verfügbar</b> – Debt to Equity eher zu tief" : "");

  // --- Fälligkeiten
  document.getElementById("vs-faellig-karte").hidden = !FA.length;
  if (FA.length) {
    const cf = basis(v => fmt(v));
    zeichne("c-vs-faellig", { type: "bar", data: { labels: FA.map(f => String(f.jahr)), datasets: [
      balken("Fällige Schulden", FA.map(f => nz(f.betrag)), FA.map(f => f === groesst && klumpenAnteil > 25 ? css("--s8") : css("--s1"))),
      ...(cashL != null ? [{ ...linie("Flüssige Mittel + Ø FCF eines Jahres", FA.map(() => cashL + Math.max(fcfAvg || 0, 0)), css("--s3")), borderDash: [5, 4], pointRadius: 0 }] : [])
    ] }, options: cf });
    const dTxt = deckung3 == null ? "" : deckung3 >= 1 ? `✓ Die Fälligkeiten der nächsten 3 Jahre (${fmt(fa3)}) sind durch flüssige Mittel und Free Cashflow (${fmt(verfuegbar3)}) gedeckt (${fmt(deckung3 * 100, 0)} %) – keine Refinanzierung nötig.`
      : `! Die Fälligkeiten der nächsten 3 Jahre (${fmt(fa3)}) sind nur zu ${fmt(deckung3 * 100, 0)} % durch flüssige Mittel und Free Cashflow (${fmt(verfuegbar3)}) gedeckt – der Rest muss refinanziert werden.`;
    const kTxt = klumpenAnteil == null ? "" : klumpenAnteil > 25
      ? `${klumpenAnteil > 40 ? "▼" : "!"} Klumpenrisiko: ${fmt(klumpenAnteil, 0)} % aller Schulden werden ${esc(String(groesst.jahr))} fällig (${fmt(nz(groesst.betrag))}).${groesstGedeckt === false ? " Dieser Betrag übersteigt flüssige Mittel plus einen Jahres-FCF – er muss am Kapitalmarkt refinanziert werden, was in einer Krise teuer oder schwierig sein kann." : ""}`
      : `✓ Kein Klumpen: Das grösste Fälligkeitsjahr (${esc(String(groesst.jahr))}) macht ${fmt(klumpenAnteil, 0)} % der Schulden aus – gut verteilt.`;
    document.getElementById("vs-faellig-text").innerHTML = `<p>${dTxt}</p><p>${kTxt}</p>` +
      (klumpenAgent.length ? `<h4 style="margin:10px 0 4px;font-size:14px">Weitere Konzentrationen (Geldgeber, Instrumente)</h4>` + klumpenAgent.map(k =>
        `<div class="gm-beleg"><span class="badge ${({ hoch: "bad", mittel: "warn" })[String(k.stufe).toLowerCase()] || "good"}">${esc(k.stufe || "–")}</span><span>${esc(k.beschreibung)} ${k.quelle ? `<span class="gm-quelle">${esc(k.quelle)}</span>` : ""}</span></div>`).join("") : "") +
      `<p class="note">Fälligkeitsprofil per ${esc(String(stichtag))}${FA[0].quelle ? " · " + esc(FA[0].quelle) : ""} · Ø FCF der letzten ${fcfL.length} Jahre: ${fmt(fcfAvg)}. Klumpen: &gt; 25 % in einem Jahr.</p>`;
  }

  // --- Zinsstruktur
  const hatZs = zs.fix_anteil != null || zs.variabel_anteil != null || avgZins != null;
  document.getElementById("vs-zins-karte").hidden = !hatZs;
  if (hatZs) {
    const fix = zs.fix_anteil != null ? zs.fix_anteil : varAnteil != null ? 100 - varAnteil : null;
    document.getElementById("vs-zins").innerHTML =
      (fix != null ? `<div class="vs-balken"><div style="width:${fix}%;background:var(--s1)">fix ${fmt(fix, 0)} %</div><div style="width:${100 - fix}%;background:var(--s2)">${100 - fix >= 8 ? `variabel ${fmt(100 - fix, 0)} %` : ""}</div></div>
        <p class="note">${zs.nach_absicherung ? "Nach Zinsabsicherungen (Swaps). " : ""}${esc(zs.absicherung || "")} ${zs.quelle ? `<span class="gm-quelle">${esc(zs.quelle)}</span>` : ""}</p>` : "") +
      `<div class="calc" style="margin:12px 0">
        <div class="zeile">Ø Zinssatz heute<b>${avgZins == null ? "–" : pct(avgZins, 2, false)}</b><span style="font-size:12px;color:var(--text-3)">${Q.durchschnittszins != null ? "laut Bericht" : "Zinsaufwand / Ø Finanzschulden"}</span></div>
        <div class="zeile">Refinanzierung zu<b><span class="steuer-ctl"><input type="number" id="vs-refi" step="0.25" min="0" max="20" value="${refi == null ? "" : fmt(refi, 2).replace(/'/g, "")}"> %</span></b><span style="font-size:12px;color:var(--text-3)">${Q.refinanzierungszins && Q.refinanzierungszins.wert != null ? "Vorschlag Agent: " + pct(Q.refinanzierungszins.wert, 2, false) : "Annahme: Ø Zins + 2 Pp."}</span></div>
        <div class="zeile">Mehrzins pro Jahr<b>${mehrzins == null ? "–" : fmt(mehrzins)}</b><span style="font-size:12px;color:var(--text-3)">auf ${fmt(fa3)} fällige Schulden (3 Jahre)</span></div>
        <div class="zeile">Zinsdeckung danach<b>${icrNeu == null ? "–" : fx(icrNeu)}</b>${icrNeu == null ? "" : `<span class="badge ${icrStufe(icrNeu)[0]}" style="margin-top:6px;display:inline-block">${icrStufe(icrNeu)[1]}</span>`}</div>
      </div>` +
      `<p>${mehrzins == null ? "Für die Refinanzierungsrechnung braucht es Fälligkeiten und Zinsaufwand." :
        `Werden die in 3 Jahren fälligen Schulden zu ${pct(refi, 2, false)} statt ${instr3.length ? instr3.map(x => `${pct(x.zins, 2, false)} (${esc(x.name || "Instrument")}, ${fmt(nz(x.betrag))})`).join(", ") + (restFa3 > 0 && avgZins != null ? ` bzw. Ø ${pct(avgZins, 2, false)} für den Rest` : "") : pct(avgZins, 2, false)} erneuert, steigt der Zinsaufwand um rund ${fmt(mehrzins)} ${EINHEIT} pro Jahr – die EBIT-Zinsdeckung (${J[iZ]}) fiele von ${fx(ICR[iZ])} auf ${fx(icrNeu)}.`}` +
      `${schock != null ? ` Steigen die Zinsen um 1 Prozentpunkt, kostet der variable Teil (${fmt(varAnteil, 0)} %) rund ${fmt(schock)} ${EINHEIT} mehr pro Jahr.` : ""}</p>` +
      (Q.refinanzierungszins && Q.refinanzierungszins.begruendung ? `<p class="note">Refinanzierungszins: ${esc(Q.refinanzierungszins.begruendung)} ${Q.refinanzierungszins.quelle ? `<span class="gm-quelle">${esc(Q.refinanzierungszins.quelle)}</span>` : ""}</p>` : "") +
      (eH == null || !zH ? "" : (() => {
        const zelle = (e, z) => { const v = zq(e, z); if (v == null) return "<td>–</td>"; const st = icrStufe(v);
          return `<td><b>${fx(v)}</b><br><span class="badge ${st[0]}">${st[1]}</span></td>`; };
        const sSt = icrStufe(stressIcr);
        return `<h4 style="margin:18px 0 6px;font-size:14px">Stresstest: Was, wenn der Gewinn einbricht und die Zinsen steigen?</h4>
        <div class="steuer-ctl" style="margin-bottom:8px">EBIT-Rückgang im Stress <input type="number" id="vs-ebitminus" min="0" max="90" step="5" value="${minus}"> %
          <span class="note">${typ === "zyklisch" ? "Zyklisches Geschäft: Vorgabe −50 %." : "Vorgabe −30 %; für Zykliker −50 % wählen."}</span></div>
        <div class="table-wrap"><table class="mgmt-tab vs-stress"><thead><tr><th>EBIT-Zinsdeckung (${J[iZ]})</th><th>Zins heute<br><span class="note">${fmt(zH)} ${EINHEIT}</span></th>
          <th>Refinanzierung fälliger Schulden (3 J)<br><span class="note">${zR3 == null ? "–" : fmt(zR3) + " " + EINHEIT}</span></th>
          <th>Alle Schulden zu ${pct(refi, 2, false)}<br><span class="note">${zAll == null ? "–" : fmt(zAll) + " " + EINHEIT}</span></th></tr></thead><tbody>
          <tr><td>EBIT unverändert (${fmt(eH)})</td>${zelle(eH, zH)}${zelle(eH, zR3)}${zelle(eH, zAll)}</tr>
          <tr><td>EBIT −${fmt(minus, 0)} % (${fmt(eS)})</td>${zelle(eS, zH)}${zelle(eS, zR3)}${zelle(eS, zAll)}</tr></tbody></table></div>
        <p><span class="badge ${sSt[0]}">${stressIcr == null ? "–" : stressIcr >= 3 ? "✓ ROBUST" : stressIcr >= 2 ? "! KNAPP" : "▼ GEFÄHRDET"}</span>
          ${stressIcr == null ? "" : `Im Stressfall (EBIT −${fmt(minus, 0)} %, fällige Schulden zum Refinanzierungszins) läge die Zinsdeckung bei <b>${fx(stressIcr)}</b>. ` +
          (stressIcr >= 3 ? "Auch dann bleibt genug Luft – das Unternehmen übersteht einen Gewinneinbruch bei höheren Zinsen gut." : stressIcr >= 2 ? "Das wäre eng: Banken und Ratingagenturen würden nervös, die Refinanzierung teurer." : "Das wäre gefährlich: Der Gewinn reichte kaum noch für die Zinsen – Kapitalerhöhung oder Dividendenkürzung wären wahrscheinlich.")}
          Die Spalte «Alle Schulden» ist der Extremfall, wenn sämtliche Schulden neu finanziert werden müssten.</p>`; })());
    const em = document.getElementById("vs-ebitminus");
    if (em) em.onchange = () => { const v = parseFloat(em.value); VSANP.ebitMinus = isNaN(v) ? null : Math.min(Math.max(v, 0), 90); speichereVs(); verschuldung(); liquiditaet(); };
    const inp = document.getElementById("vs-refi");
    inp.onchange = () => { const v = parseFloat(inp.value); VSANP.refi = isNaN(v) ? null : v; speichereVs(); verschuldung(); liquiditaet(); };
  }

  // --- Kreditbedingungen
  const ratings = Array.isArray(Q.rating) ? Q.rating : Q.rating ? [Q.rating] : [];
  const kl = Q.kreditlinien, wr = Q.weitere_risiken || [];
  const hatBed = cov.length || ratings.length || kl || wr.length;
  document.getElementById("vs-bed-karte").hidden = !hatBed;
  if (hatBed) {
    const ratingCls = n => { const x = String(n || ""); return /^(BBB|Baa)/.test(x) ? "warn" : /^(B|C|D)/.test(x) ? "bad" : /^A/.test(x) ? "good" : "na"; };
    const spCls = x => ({ gross: "good", mittel: "warn", eng: "bad" })[String(x).toLowerCase()] || "na";
    document.getElementById("vs-bed").innerHTML =
      (ratings.length ? `<div class="gm-belege" style="margin-bottom:12px">${ratings.map(rt => `<div class="gm-beleg"><span class="badge ${ratingCls(rt.note)}">${esc(rt.agentur || "Rating")} ${esc(rt.note || "–")}</span>
        <span>Ausblick ${esc(rt.ausblick || "–")}${rt.quelle ? ` <span class="gm-quelle">${esc(rt.quelle)}</span>` : ""}</span></div>`).join("")}
        <p class="note">Investment Grade bis BBB− / Baa3. Darunter (High Yield) ist Refinanzierung deutlich teurer.</p></div>` : "") +
      (cov.length ? `<div class="table-wrap"><table class="mgmt-tab"><thead><tr><th>Kreditbedingung (Covenant)</th><th>Grenze</th><th>Aktuell</th><th>Spielraum</th><th>Quelle</th></tr></thead><tbody>${cov.map(c =>
        `<tr><td>${esc(c.beschreibung)}</td><td>${esc(c.grenze ?? "–")}</td><td>${esc(c.aktuell ?? "–")}</td><td><span class="badge ${spCls(c.spielraum)}">${esc(c.spielraum || "unklar")}</span></td><td>${esc(c.quelle || "")}</td></tr>`).join("")}</tbody></table></div>`
        : `<p class="note">Keine Covenants im Bericht genannt.</p>`) +
      (kl ? `<p style="margin-top:12px"><b>Kreditlinien:</b> ${fmt(kl.betrag)} ${EINHEIT}${kl.genutzt != null ? `, davon genutzt ${fmt(kl.genutzt)}` : ""}${kl.laufzeit ? ` · Laufzeit bis ${esc(String(kl.laufzeit))}` : ""} ${kl.quelle ? `<span class="gm-quelle">${esc(kl.quelle)}</span>` : ""}</p>` : "") +
      (wr.length ? `<h4 style="margin:12px 0 6px;font-size:14px">Weitere Bedingungen und Risiken</h4>` + wr.map(w =>
        `<div class="gm-beleg" style="margin-bottom:6px"><span class="badge ${({ hoch: "bad", mittel: "warn" })[String(w.stufe).toLowerCase()] || "good"}">${esc(w.stufe || "–")}</span><span>${esc(w.beschreibung)} ${w.quelle ? `<span class="gm-quelle">${esc(w.quelle)}</span>` : ""}</span></div>`).join("") : "");
  }

  // --- Verbindung zum ROE
  const ROE = NI.map((n, i) => n == null || !(EK[i] > 0) ? null : n / (i > 0 && J[i] - J[i - 1] === 1 && EK[i - 1] > 0 ? (EK[i] + EK[i - 1]) / 2 : EK[i]) * 100);
  const roeW = imZ(ROE).map(p => p[1]), roeAvg = roeW.length ? roeW.reduce((a, b) => a + b, 0) / roeW.length : null;
  const roW = typeof ROR !== "undefined" && ROR ? ROR.roic.slice(start).filter(v => v != null) : [];
  const roicAvg = roW.length ? roW.reduce((a, b) => a + b, 0) / roW.length : null;
  const deL = iDE == null ? null : DE[iDE];
  let rc, rl, rt;
  if (roeAvg == null) [rc, rl, rt] = ["na", "ROE FEHLT", "Für die Verbindung braucht es Nettogewinn und Eigenkapital."];
  else if (roeAvg >= 15 && ((kI && kI.tief < 3) || (deL != null && deL > 0.8) || (roicAvg != null && roeAvg - roicAvg > 10)))
    [rc, rl, rt] = ["bad", "▼ ROE STARK GEHEBELT", `Der Ø ROE von ${pct(roeAvg, 1, false)} sieht gut aus, beruht aber zu einem grossen Teil auf Schulden${kI ? ` (Zinsdeckung im Tiefstwert ${fx(kI.tief)}` : " ("}${deL != null ? `, Debt to Equity ${fmt(deL, 2)}` : ""}${roicAvg != null ? `, ROIC nur ${pct(roicAvg, 1, false)}` : ""}). Das ist kein Zeichen von Stärke – in einer Krise kehrt sich der Hebel um.`];
  else if (roeAvg >= 15 && kI && kI.tief >= 8 && (deL == null || deL < VSSKALA.de[0]))
    [rc, rl, rt] = ["good", "✓ HOHER ROE OHNE HEBEL", `Ø ROE ${pct(roeAvg, 1, false)} bei einer Zinsdeckung von mindestens ${fx(kI.tief)}${deL != null ? ` und Debt to Equity ${fmt(deL, 2)}` : ""}: Die hohe Rendite kommt aus dem Geschäft, nicht aus Schulden – ein echtes Qualitätsmerkmal.`];
  else if (roeAvg >= 15)
    [rc, rl, rt] = ["warn", "! HOHER ROE, ETWAS HEBEL", `Ø ROE ${pct(roeAvg, 1, false)} mit moderater Verschuldung – ein Teil der Rendite stammt aus Fremdkapital.${roicAvg != null ? ` Zum Vergleich Ø ROIC ${pct(roicAvg, 1, false)}.` : ""}`];
  else [rc, rl, rt] = ["na", "ROE MODERAT", `Ø ROE ${pct(roeAvg, 1, false)}${deL != null && deL > 0.8 ? ` trotz Debt to Equity ${fmt(deL, 2)} – Schulden heben die Rendite kaum, das ist ein schlechtes Zeichen.` : " – ein Hebel-Effekt ist hier nicht das Thema."}`];
  document.getElementById("vs-roe").innerHTML = `<span class="badge ${rc}">${rl}</span><div><h3>Verbindung zum ROE</h3><p>${rt}</p></div>`;

  // --- Notizen / Hinweise
  document.getElementById("vs-notizen").innerHTML = Q.notizen ? mdListe(Q.notizen) : "";
  document.getElementById("vs-notizen-karte").hidden = !Q.notizen;
  document.getElementById("vs-hinweis").innerHTML = VS && VS.qualitativ && VS.qualitativ.fehler
    ? `<div class="banner" style="margin-bottom:16px">Die Datei <code>daten/${esc(D.ticker)}_verschuldung.json</code> ist fehlerhaft: ${esc(VS.qualitativ.fehler)}</div>`
    : !VS || !VS.reihen ? `<div class="banner" style="margin-bottom:16px">Zinsen, Fälligkeiten und Kreditbedingungen fehlen noch – in Claude Code: <code>Nutze den schulden-analyst für ${esc(D.ticker)}</code>. Bis dahin zeigt der Tab nur, was in den Hauptdaten steht.</div>` : "";
}
document.getElementById("vs-hybrid").addEventListener("change", e => { VSANP.hybrid50 = e.target.checked; speichereVs(); verschuldung(); roeBereinigt(); liquiditaet(); });
document.getElementById("vs-leasing").addEventListener("change", e => { VSANP.leasing = e.target.checked; speichereVs(); verschuldung(); roeBereinigt(); liquiditaet(); });

// ---------- Buchwert je Aktie ----------
function bvpsReihe() {
  if (!R.eigenkapital) return null;
  const ak = R.aktien_jahresende || R.aktien_verwaessert;
  if (!ak) return null;
  return { werte: R.eigenkapital.werte.map((e, i) => e != null && ak.werte[i] ? e / ak.werte[i] : null),
           aktienArt: R.aktien_jahresende ? "Aktien am Jahresende" : "Ø verwässerte Aktien (Jahresend-Anzahl fehlt)" };
}
function bvpsKachel() {
  const b = bvpsReihe(); if (!b) return "";
  const w = b.werte.slice(bereich().start), g = cagr(w);
  const gl = gueltig(w); if (!gl) return "";
  return `<div class="card kpi" id="kpi-bvps"><div class="label">Buchwert je Aktie · CAGR</div><div class="value">${pct(g)}</div>
    <div class="hint">${fmt(gl.start, 2)} → ${fmt(gl.ende, 2)}</div></div>`;
}
function bvpsEinstufung() {
  // Ist der Buchwert bei diesem Geschäft ein sinnvoller Massstab? (Buffett, Brief 2018/2019)
  const t = brancheTyp(), N = D.jahre.length, { start } = bereich();
  const EK = R.eigenkapital ? R.eigenkapital.werte : [];
  if (EK.some((e, i) => i >= start && e != null && e <= 0)) return { stufe: "wenig", cls: "bad", label: "wenig aussagekräftig", grund: "Eigenkapital null oder negativ" };
  if (["bank", "versicherung", "immobilien", "holding"].includes(t)) return { stufe: "aussagekraeftig", cls: "good", label: "aussagekräftig", grund: "der Wert steckt hier in der Bilanz (" + (BRANCHEN[t] ? BRANCHEN[t][1] : t) + ")" };
  const mit = arr => { const x = arr.filter(v => v != null && isFinite(v)); return x.length ? x.reduce((a, b) => a + b, 0) / x.length : null; };
  const U = R.umsatz ? R.umsatz.werte : [];
  const ppeU = D.kapital && D.kapital.ppe ? mit(D.kapital.ppe.map((v, i) => i >= start && v != null && U[i] ? v / U[i] : null)) : null;
  let gwEK = null; if (typeof ROR !== "undefined" && ROR && ROR.gw) for (let i = N - 1; i >= start; i--) if (ROR.gw[i] != null && EK[i] > 0) { gwEK = ROR.gw[i] / EK[i]; break; }
  const AK = (R.aktien_jahresende || R.aktien_verwaessert || { werte: [] }).werte;
  const ak = AK.map((v, i) => [i, v]).filter(([i, v]) => i >= start && v > 0);
  const akG = ak.length >= 2 ? (Math.pow(ak[ak.length - 1][1] / ak[0][1], 1 / (D.jahre[ak[ak.length - 1][0]] - D.jahre[ak[0][0]])) - 1) * 100 : null;
  const NI = R.nettogewinn ? R.nettogewinn.werte : [];
  const roe = mit(NI.map((n, i) => i >= start && n != null && EK[i] > 0 ? n / EK[i] * 100 : null));
  const plus = [], minus = [];
  if (ppeU != null && ppeU > 0.5) plus.push(`kapitalintensiv (Sachanlagen ${fmt(ppeU * 100, 0)} % des Umsatzes)`);
  if (ppeU != null && ppeU < 0.2) minus.push(`kapitalarm (Sachanlagen nur ${fmt(ppeU * 100, 0)} % des Umsatzes)`);
  if (gwEK != null && gwEK > 0.5) minus.push(`Goodwill = ${fmt(gwEK * 100, 0)} % des Eigenkapitals`);
  if (akG != null && akG < -1.5) minus.push(`viele Aktienrückkäufe (Aktienzahl ${pct(akG, 1)} p.a.)`);
  if (roe != null && roe > 30) minus.push(`sehr hoher ROE (Ø ${fmt(roe, 0)} %) – der Wert liegt weit über dem Buchwert`);
  const sc = plus.length - minus.length;
  const st = sc >= 1 ? "aussagekraeftig" : sc === 0 ? "eingeschraenkt" : "wenig";
  return { stufe: st, cls: { aussagekraeftig: "good", eingeschraenkt: "warn", wenig: "bad" }[st],
    label: { aussagekraeftig: "aussagekräftig", eingeschraenkt: "eingeschränkt aussagekräftig", wenig: "wenig aussagekräftig" }[st],
    grund: [...plus, ...minus].join(", ") || "keine besonderen Merkmale" };
}
function buchwert() {
  const karte = document.getElementById("bvps");
  const b = bvpsReihe();
  karte.hidden = !b;
  if (!b) return;
  const { start, jahre } = bereich();
  const J = D.jahre, N = J.length, BV = b.werte;
  const idx = [...Array(N).keys()].filter(i => i >= start && BV[i] != null);
  const a = idx.length >= 2 ? idx[0] : null, e = idx.length >= 2 ? idx[idx.length - 1] : null;
  const n = a != null ? J[e] - J[a] : 0;
  const neg = idx.some(i => BV[i] <= 0);
  const g = a != null && BV[a] > 0 && BV[e] > 0 ? (Math.pow(BV[e] / BV[a], 1 / n) - 1) * 100 : null;
  // Dividenden je Aktie (direkt oder bezahlte Dividenden / Aktien)
  const AK = (R.aktien_jahresende || R.aktien_verwaessert).werte;
  const DPS = [...Array(N).keys()].map(i => R.dividende_je_aktie && R.dividende_je_aktie.werte[i] != null ? R.dividende_je_aktie.werte[i]
    : R.dividenden_gezahlt && R.dividenden_gezahlt.werte[i] != null && AK[i] ? Math.abs(R.dividenden_gezahlt.werte[i]) / AK[i] : null);
  // kumulierte Dividenden ab dem Jahr nach dem Startjahr
  let kum = 0, divOk = a != null;
  const MIT = [...Array(N).keys()].map(i => {
    if (a == null || i < a || BV[i] == null) return null;
    if (i > a) { if (DPS[i] == null) divOk = false; else kum += DPS[i]; }
    return divOk ? BV[i] + kum : null;
  });
  const gMit = divOk && g != null && MIT[e] > 0 ? (Math.pow(MIT[e] / BV[a], 1 / n) - 1) * 100 : null;
  const eps = R.eps_verwaessert ? R.eps_verwaessert.werte : null;
  const gEps = eps && a != null && eps[a] > 0 && eps[e] > 0 ? (Math.pow(eps[e] / eps[a], 1 / n) - 1) * 100 : null;
  const bewertet = gMit != null ? gMit : g;

  const EIN = bvpsEinstufung();
  // Kachel in der Übersicht nur, wenn der Buchwert bei diesem Geschäft aussagekräftig ist
  const alt = document.getElementById("kpi-bvps"); if (alt) alt.remove();
  if (EIN.stufe === "aussagekraeftig") { const k = bvpsKachel(); if (k) document.getElementById("kpis").insertAdjacentHTML("beforeend", k); }
  let cls, lab, satz;
  if (neg) [cls, lab, satz] = ["na", "NICHT AUSSAGEKRÄFTIG", "Das Eigenkapital ist im Zeitraum null oder negativ (oft nach hohen Aktienrückkäufen). Der Buchwert taugt hier nicht als Massstab – besser Owner Earnings und ROIC betrachten."];
  else if (bewertet == null) [cls, lab, satz] = ["na", "NICHT BERECHENBAR", "Es braucht Eigenkapital und Aktienanzahl für mindestens zwei Jahre."];
  else if (bewertet >= 10) [cls, lab, satz] = ["good", "✓ STARKES WACHSTUM DES BUCHWERTS", `Der Wert je Aktie wächst${gMit != null ? " inkl. Dividenden" : ""} um 10 % oder mehr pro Jahr – ein Zeichen, dass das Unternehmen einbehaltene Gewinne gut anlegt und für die Aktionäre Substanz aufbaut.`];
  else if (bewertet >= 6) [cls, lab, satz] = ["good", "✓ SOLIDES WACHSTUM", "Der Buchwert je Aktie wächst ordentlich und deutlich über der Inflation."];
  else if (bewertet >= 0) [cls, lab, satz] = ["warn", "! SCHWACHES WACHSTUM", "Der Buchwert je Aktie wächst kaum schneller als die Inflation. Prüfen, ob viel ausgeschüttet wird, Abschreibungen oder Verluste das Eigenkapital belasten oder Aktien über dem Buchwert zurückgekauft werden."];
  else [cls, lab, satz] = ["bad", "▼ BUCHWERT SCHRUMPFT", "Der Buchwert je Aktie ist gesunken: Verluste, Wertberichtigungen, Verwässerung oder Ausschüttungen über dem Gewinn haben Substanz vernichtet."];
  if (gMit != null && g != null && gMit - g >= 2 && cls !== "na")
    satz += ` Ohne Dividenden wären es nur ${pct(g, 1)} p.a. – ein Teil des Werts ist bereits als Dividende an die Aktionäre geflossen, deshalb zählt die Rendite inkl. Dividenden.`;
  if (gEps != null && bewertet != null && cls !== "na" && Math.abs(gEps - g) > 4)
    satz += gEps > g && a > 0 && eps[a - 1] > 0 && eps[a] < eps[a - 1] * 0.9 ? ` Das EPS wächst deutlich schneller (${pct(gEps, 1)} p.a.), aber ${J[a]} war ein schwaches Gewinnjahr – der Vergleich ist überzeichnet.`
      : gEps > g ? ` Das EPS wächst deutlich schneller (${pct(gEps, 1)} p.a.) – typisch bei hohen Ausschüttungen oder Rückkäufen über dem Buchwert.`
      : ` Das EPS wächst deutlich langsamer (${pct(gEps, 1)} p.a.) – der Buchwert steigt, ohne dass die Ertragskraft mitzieht. Das spricht für sinkende Renditen auf das zusätzliche Kapital.`;
  const einTxt = `<p><span class="badge ${EIN.cls}">Buchwert hier ${EIN.label}</span> ${esc(EIN.grund)}.${EIN.stufe === "wenig" ? " Buffett hat den Buchwert 2018/2019 selbst als Massstab aufgegeben: Bei Geschäften, deren Wert in Marken, Software oder Netzwerken steckt, oder bei vielen Aktienrückkäufen sagt er wenig über den Wert aus – massgebend sind dann Owner Earnings, ROIC und innerer Wert." : EIN.stufe === "eingeschraenkt" ? " Nur zusammen mit Owner Earnings und ROIC lesen." : ""}</p>`;
  if (EIN.stufe === "wenig" && cls !== "na") { cls = "na"; lab = "WENIG AUSSAGEKRÄFTIG"; }
  document.getElementById("bvps-urteil").innerHTML = `<span class="badge ${cls}">${lab}</span><div>
    <h3>${g == null ? "Buchwert je Aktie" : `Buchwert je Aktie ${J[a]}–${J[e]}: ${pct(g, 1)} pro Jahr${gMit != null ? ` · inkl. Dividenden ${pct(gMit, 1)}` : ""}`}</h3>${einTxt}<p>${satz}</p></div>`;

  // Kurs-Buchwert-Verhältnis, falls Kurs bekannt
  const mk = typeof MARKT !== "undefined" && MARKT ? MARKT : null;
  const iL = idx.length ? idx[idx.length - 1] : null;
  const KJ = kursJeAktie();
  const kbv = KJ && !KJ.fehlt && iL != null && BV[iL] > 0 ? KJ.kurs / BV[iL] : null;
  const z = (t, w, s) => `<div class="zeile">${t}<b>${w}</b>${s ? `<span style="font-size:12px;color:var(--text-3)">${s}</span>` : ""}</div>`;
  document.getElementById("bvps-kpis").innerHTML =
    z("Buchwert je Aktie", a == null ? "–" : `${fmt(BV[a], 2)} → ${fmt(BV[e], 2)}`, a == null ? "" : `${J[a]} → ${J[e]} · ${D.waehrung}`) +
    z("Wachstum pro Jahr", pct(g, 1), a == null ? "" : `(${fmt(BV[e], 2)} / ${fmt(BV[a], 2)})^(1/${n}) − 1`) +
    z("Inkl. Dividenden", pct(gMit, 1), gMit == null ? (DPS.some(v => v != null) ? "Dividende fehlt in einzelnen Jahren" : "Dividende je Aktie fehlt") : `+ ${fmt(kum, 2)} ausgeschüttet je Aktie (ohne Wiederanlage)`) +
    z("Kurs / Buchwert", kbv == null ? "–" : fmt(kbv, 2) + "×", kbv == null ? (KJ && KJ.fehlt ? "Währung: Wechselkurs fehlt" : "Kurs im Tab Owner Earnings eintragen") : `Kurs ${mk.datum ? "vom " + esc(mk.datum) : ""}${KJ.umgerechnet ? " · umgerechnet" : ""}`);

  const c = basis(v => fmt(v, 2));
  zeichne("c-bvps", { type: "bar", data: { labels: jahre, datasets: [
    { ...balken("Buchwert je Aktie", BV.slice(start), css("--s1")), order: 2 },
    ...(MIT.some(v => v != null) ? [{ ...linie("Buchwert je Aktie + kumulierte Dividenden", MIT.slice(start), css("--s2")), order: 1 }] : []),
    ...(eps ? [{ ...linie("Gewinn je Aktie (EPS)", eps.slice(start), css("--s4")), borderDash: [5, 4], order: 1 }] : [])
  ] }, options: c });
  document.getElementById("bvps-note").innerHTML = `Buchwert je Aktie = Eigenkapital (Aktionäre) / ${b.aktienArt}. ` +
    `≥ 10 % p.a. stark · 6–10 % solide · 0–6 % schwach · &lt; 0 schrumpft. Massgebend ist der Wert inkl. Dividenden, sonst wird ein Unternehmen mit hoher Ausschüttung benachteiligt. ` +
    `Hinweis: Rückkäufe über dem Buchwert senken den Buchwert je Aktie, obwohl sie Aktionären nützen können; Goodwill aus Zukäufen bläht ihn auf.`;
}

// ---------- ROE bereinigt (Buffett) vs. ROIC ----------
function roeBereinigt() {
  const karte = document.getElementById("roeb");
  const ok = typeof ROR !== "undefined" && ROR && R.eigenkapital && R.nettogewinn;
  karte.hidden = !ok;
  if (!ok) return;
  const { start, jahre } = bereich();
  const J = D.jahre, N = J.length;
  const EK = R.eigenkapital.werte, NI = R.nettogewinn.werte;
  const hatOe = typeof OER !== "undefined" && OER && OER.niBer;
  const NIB = hatOe ? OER.niBer : NI;
  const GW = ROR.gw;
  const BS = R.bilanzsumme ? R.bilanzsumme.werte : ROR.summeA;
  const bsQuelle = R.bilanzsumme ? "Hauptdaten" : "Summe der Aktiven laut roic-analyst";
  const folge = i => i > 0 && J[i] - J[i - 1] === 1;
  const avg = (arr, i) => arr[i] == null ? null : folge(i) && arr[i - 1] != null ? (arr[i] + arr[i - 1]) / 2 : arr[i];
  const MAT = EK.map((e, i) => e == null ? null : e - (GW[i] || 0));
  const rq = (z, n) => z == null || n == null || n <= 0 ? null : z / n * 100;
  const ROE_A = NI.map((n, i) => rq(n, avg(EK, i)));
  const ROE_B = NIB.map((n, i) => rq(n, avg(EK, i)));
  const ROE_M = NIB.map((n, i) => rq(n, avg(MAT, i)));
  const ROIC = ROR.roic;
  // Nettoschulden und Zinssatz aus dem Tab Verschuldung (sonst Hauptdaten)
  const ND = VS_RES && VS_RES.ND ? VS_RES.ND : R.nettofinanzschulden ? R.nettofinanzschulden.werte : Array(N).fill(null);
  const GEAR = ND.map((n, i) => n != null && EK[i] > 0 ? n / EK[i] : null);
  const EKQ = EK.map((e, i) => e != null && BS[i] > 0 ? e / BS[i] * 100 : null);
  const ZS = VS_RES && VS_RES.zinssatz ? VS_RES.zinssatz : Array(N).fill(null);
  const ZSN = ZS.map((z, i) => z == null ? null : z * (1 - (ROR.satz[i] ?? 25) / 100));
  const FORMEL = ROIC.map((r, i) => r == null || GEAR[i] == null ? null : r + (r - (ZSN[i] ?? 0)) * GEAR[i]);
  const HEBEL = ROIC.map((r, i) => r == null || GEAR[i] == null ? null : (r - (ZSN[i] ?? 0)) * GEAR[i]);

  // Durchschnitte nur über Jahre, in denen ROE bereinigt und ROIC beide vorliegen (gleiche Basis)
  const C = [...Array(N).keys()].filter(i => i >= start && ROE_B[i] != null && ROIC[i] != null);
  const m = arr => { const x = C.map(i => arr[i]).filter(v => v != null && isFinite(v)); return x.length ? x.reduce((a, b) => a + b, 0) / x.length : null; };
  const aA = m(ROE_A), aB = m(ROE_B), aM = m(ROE_M), aR = m(ROIC), aG = m(GEAR);
  const basisTxt = C.length ? `Ø ${J[C[0]]}–${J[C[C.length - 1]]}` : "";
  const lastI = arr => { for (let i = N - 1; i >= start; i--) if (arr[i] != null) return i; return null; };
  const iQ = lastI(EKQ), iG = lastI(GEAR);
  const negEK = EK.some((e, i) => i >= start && e != null && e <= 0);
  const diff = aB != null && aR != null ? aB - aR : null;
  const sonder = aA != null && aB != null ? aA - aB : null;

  let cls, lab, satz;
  if (negEK) [cls, lab, satz] = ["na", "NICHT AUSSAGEKRÄFTIG", "Das Eigenkapital ist im Zeitraum null oder negativ – ein ROE ist dann nicht sinnvoll. Der ROIC zeigt die Qualität des Geschäfts."];
  else if (diff == null) [cls, lab, satz] = ["na", "NICHT BERECHENBAR", "Es braucht ROIC, Nettogewinn und Eigenkapital im gewählten Zeitraum."];
  else if (aG != null && aG < 0 && diff < -2) [cls, lab, satz] = ["good", "✓ NETTOCASH VERDÜNNT DEN ROE", `Das Unternehmen hat mehr Cash als Schulden. Das Cash bringt wenig Zins und drückt den ROE unter den ROIC (${pct(aB, 1, false)} vs. ${pct(aR, 1, false)}). Harmlos – der ROIC zeigt die wahre Qualität des Geschäfts, und das Cash ist eine Reserve.`];
  else if (Math.abs(diff) <= 3 && (aG == null || aG <= 0.3)) [cls, lab, satz] = ["good", "✓ RENDITE AUS DEM GESCHÄFT", `ROE bereinigt (${pct(aB, 1, false)}) und ROIC (${pct(aR, 1, false)}) liegen nahe beieinander, und die Nettoverschuldung ist gering. Die Rendite kommt aus dem Geschäft, nicht aus Schulden.` + (aB >= 15 ? " Bei einem ROE von 15 % und mehr ist das genau der Fall, den Buffett suchte." : "")];
  else if (diff > 8) [cls, lab, satz] = ["bad", aG != null && aG <= 0.3 ? "▼ ROE DURCH KLEINES EIGENKAPITAL ÜBERZEICHNET" : "▼ ROE VOR ALLEM DURCH HEBEL", aG != null && aG <= 0.3
      ? `Der ROE (${pct(aB, 1, false)}) liegt weit über dem ROIC (${pct(aR, 1, false)}), obwohl die Nettoschulden gering sind. Meist ist das Eigenkapital durch Aktienrückkäufe, Ausschüttungen oder Abschreibungen geschrumpft – oder Pensionen und andere Verbindlichkeiten wirken wie Schulden. Der hohe ROE ist kein Qualitätsbeleg; massgebend ist der ROIC.`
      : `Der ROE (${pct(aB, 1, false)}) liegt weit über dem ROIC (${pct(aR, 1, false)}). Ein grosser Teil der Eigenkapitalrendite stammt aus Fremdkapital (Ø Nettoverschuldung ${fmt(aG, 2)}× Eigenkapital). Kein Zeichen von Stärke – in schlechten Jahren wirkt der Hebel umgekehrt.`];
  else if (diff > 3) [cls, lab, satz] = ["warn", "! TEILWEISE GEHEBELT", `Der ROE (${pct(aB, 1, false)}) liegt ${fmt(diff, 1)} Pp. über dem ROIC (${pct(aR, 1, false)}). Ein Teil der Rendite kommt aus Schulden oder einem verkleinerten Eigenkapital – vertretbar, solange die Zinsdeckung gut ist (Tab Verschuldung).`];
  else if (diff < -3) [cls, lab, satz] = ["bad", "▼ SCHULDEN TEURER ALS DIE RENDITE", `Trotz Schulden liegt der ROE (${pct(aB, 1, false)}) unter dem ROIC (${pct(aR, 1, false)}): Das Fremdkapital kostet mehr, als das Geschäft damit verdient. Der Hebel vernichtet Wert.`];
  else [cls, lab, satz] = ["good", "✓ RENDITE AUS DEM GESCHÄFT", `ROE bereinigt (${pct(aB, 1, false)}) und ROIC (${pct(aR, 1, false)}) liegen nahe beieinander – der Hebel spielt nur eine kleine Rolle.`];
  if (cls !== "na" && sonder != null && Math.abs(sonder) >= 2)
    satz += ` Sondereffekte verzerren den ausgewiesenen ROE um ${sonder > 0 ? "+" : "−"}${fmt(Math.abs(sonder), 1)} Pp. (ausgewiesen ${pct(aA, 1, false)}).`;
  if (cls !== "na" && aM != null && aB != null && aM - aB >= 5)
    satz += ` Ohne Goodwill verdient das Geschäft ${pct(aM, 1, false)} auf das materielle Eigenkapital – die eigentliche Ertragskraft ist hoch, Zukäufe wurden teuer bezahlt.`;
  if (C.length && C.length < jahre.length - 1) satz += ` Verglichen werden nur die Jahre ${J[C[0]]}–${J[C[C.length - 1]]}, für die alle Daten vorliegen.`;
  if (R.hybridkapital_ek && C.length) {
    const HYw = R.hybridkapital_ek.werte, HKw = R.hybrid_kupons ? R.hybrid_kupons.werte : Array(N).fill(0);
    const EKmit = EK.map((e, i) => e == null ? null : e + Math.abs(HYw[i] || 0));
    const vor = m(NIB.map((n, i) => rq(n == null ? null : n + Math.abs(HKw[i] || 0), avg(EKmit, i))));
    const anteil = m(EK.map((e, i) => e == null || !HYw[i] ? null : Math.abs(HYw[i]) / (e + Math.abs(HYw[i])) * 100));
    if (anteil != null && anteil >= 5 && vor != null)
      satz += ` Bereinigt um Hybridkapital (Ø ${fmt(anteil, 0)} % des ausgewiesenen Eigenkapitals): Mit Hybridkapital im Eigenkapital läge der ROE bei ${pct(vor, 1, false)}, für die Aktionäre allein bei ${pct(aB, 1, false)}.`;
    else if (anteil != null && anteil > 0) satz += ` Hybridkapital ist klein (Ø ${fmt(anteil, 1)} % des Eigenkapitals) und verändert den ROE kaum.`;
  }
  if (!hatOe) satz += " Hinweis: Ohne owner-earnings-analyst ist der Gewinn nicht um Sondereffekte bereinigt.";
  document.getElementById("roeb-urteil").innerHTML = `<span class="badge ${cls}">${lab}</span><div><h3>Ø ROE bereinigt ${pct(aB, 1, false)} vs. Ø ROIC ${pct(aR, 1, false)}${basisTxt ? ` (${basisTxt.slice(2)})` : ""}</h3><p>${satz}</p></div>`;

  const z = (t, w, s) => `<div class="zeile">${t}<b>${w}</b>${s ? `<span style="font-size:12px;color:var(--text-3)">${s}</span>` : ""}</div>`;
  document.getElementById("roeb-kpis").innerHTML =
    z("Ø ROE ausgewiesen", pct(aA, 1, false), "Nettogewinn / Ø Eigenkapital") +
    z("Ø ROE bereinigt", pct(aB, 1, false), hatOe ? "ohne Sondereffekte (Owner Earnings)" : "nicht bereinigt") +
    z("Ø ROE materiell", pct(aM, 1, false), "auf Eigenkapital ohne Goodwill") +
    z("Ø ROIC", pct(aR, 1, false), "aus dem Geschäft, unabhängig von der Finanzierung") +
    z("Nettoverschuldung / EK", iG == null ? "–" : GEAR[iG] < 0 ? "Nettocash" : fmt(GEAR[iG], 2) + "×", iG == null ? "Nettoschulden fehlen – schulden-analyst" : `${J[iG]} · Ø ${fmt(aG, 2)}×`) +
    z("Eigenkapitalquote", iQ == null ? "–" : pct(EKQ[iQ], 1, false), iQ == null ? "Bilanzsumme fehlt" : `${J[iQ]} · Eigenkapital / Bilanzsumme`);

  const c1 = basis(v => pct(v, 0, false));
  zeichne("c-roeb", { type: "line", data: { labels: jahre, datasets: [
    linie("ROE bereinigt", ROE_B.slice(start), css("--s1")), linie("ROIC", ROIC.slice(start), css("--s4")),
    { ...linie("ROE materiell (ohne Goodwill)", ROE_M.slice(start), css("--s3")), borderDash: [5, 4] },
    { ...linie("ROE ausgewiesen", ROE_A.slice(start), css("--text-3")), borderWidth: 1.2, pointRadius: 2 }
  ] }, options: c1 });
  const c2 = basis(v => pct(v, 0, false));
  c2.scales.y2 = { position: "right", grid: { display: false }, border: { display: false }, ticks: { color: css("--text-2"), callback: v => fmt(v, 1) + "×" } };
  c2.plugins.tooltip.callbacks.label = c => c.dataset.yAxisID === "y2" ? ` ${c.dataset.label}: ${fmt(c.parsed.y, 2)}×` : ` ${c.dataset.label}: ${pct(c.parsed.y, 1, false)}`;
  zeichne("c-roeb-bilanz", { type: "bar", data: { labels: jahre, datasets: [
    { ...balken("Eigenkapitalquote (links)", EKQ.slice(start), css("--s2")), order: 2 },
    { ...linie("Nettoverschuldung / Eigenkapital (rechts)", GEAR.slice(start), css("--s8")), yAxisID: "y2", order: 1 }
  ] }, options: c2 });

  const zeilen = [...Array(N).keys()].filter(i => i >= start).map(i => `<tr><td>${J[i]}</td><td>${pct(ROE_A[i], 1, false)}</td><td><b>${pct(ROE_B[i], 1, false)}</b></td>
    <td>${pct(ROIC[i], 1, false)}</td><td>${pct(ZSN[i], 1, false)}</td><td>${GEAR[i] == null ? "–" : fmt(GEAR[i], 2) + "×"}</td>
    <td>${HEBEL[i] == null ? "–" : (HEBEL[i] >= 0 ? "+" : "−") + fmt(Math.abs(HEBEL[i]), 1) + " Pp."}</td>
    <td>${FORMEL[i] == null || ROE_B[i] == null ? "–" : (ROE_B[i] - FORMEL[i] >= 0 ? "+" : "−") + fmt(Math.abs(ROE_B[i] - FORMEL[i]), 1) + " Pp."}</td></tr>`).join("");
  document.getElementById("roeb-tabelle").innerHTML = `<thead><tr><th>Jahr</th><th>ROE ausgew.</th><th>ROE bereinigt</th><th>ROIC</th><th>Zins nach Steuern</th>
    <th>Nettoversch. / EK</th><th>Hebelbeitrag</th><th>Rest</th></tr></thead><tbody>${zeilen}</tbody>`;
  document.getElementById("roeb-note").innerHTML = `Zerlegung: ROE ≈ ROIC + (ROIC − Zins nach Steuern) × Nettoverschuldung / Eigenkapital. ` +
    `<b>Hebelbeitrag</b> = so viel Prozentpunkte ROE entstehen durch die Schulden. <b>Rest</b> = was die Formel nicht erklärt (Pensionen, Minderheiten, Beteiligungen, Unterschiede zwischen Eigenkapital und Invested Capital). ` +
    `Nettoschulden ${VS_RES && VS_RES.ND ? "aus dem Tab Verschuldung" + (VSANP.leasing ? " (inkl. Leasing)" : " (ohne Leasing)") : "laut Hauptdaten"} · Bilanzsumme: ${bsQuelle}.` +
    (ZS.some(v => v != null) ? "" : " Zinssatz fehlt (schulden-analyst) – Hebelbeitrag ohne Zinskosten gerechnet, also zu hoch.");
}

// ---------- Liquidität ----------
function liquiditaet() {
  LIQ_URTEIL = null;
  const sek = document.getElementById("liq");
  const S = VS && VS.reihen ? VS.reihen : {};
  const Q = VS && VS.qualitativ && !VS.qualitativ.fehler ? VS.qualitativ : {};
  const hat = S.fluessige_mittel || S.kurzfristige_verbindlichkeiten || (R.operativer_cashflow && R.nettogewinn);
  sek.hidden = !hat;
  if (!hat) return;
  const { start, jahre } = bereich();
  const J = D.jahre, N = J.length;
  const s = k => S[k] || Array(N).fill(null);
  const r = k => R[k] ? R[k].werte : Array(N).fill(null);
  const nz = v => v == null ? 0 : Math.abs(v);
  const q = (a, b) => a == null || b == null || b === 0 ? null : a / b;
  const UM = r("umsatz"), OCF = r("operativer_cashflow"), NI = r("nettogewinn"), FCF = r("free_cashflow");
  const CASH = [...Array(N).keys()].map(i => s("fluessige_mittel")[i] == null ? null : nz(s("fluessige_mittel")[i]) + nz(s("kurzfristige_finanzanlagen")[i]));
  const KV = s("kurzfristige_verbindlichkeiten"), UV = s("umlaufvermoegen"), VR = s("vorraete"), FSK = s("finanzschulden_kurz");
  const CR = CASH.map((c, i) => q(c, KV[i])), CUR = UV.map((u, i) => q(u, KV[i]));
  const QR = UV.map((u, i) => u == null || KV[i] == null ? null : q(u - nz(VR[i]), KV[i]));
  const CFSK = CASH.map((c, i) => c == null || FSK[i] == null ? null : FSK[i] === 0 ? Infinity : c / FSK[i]);
  const OCFNI = OCF.map((o, i) => o != null && NI[i] > 0 ? o / NI[i] : null);
  const DIV = r("dividenden_gezahlt").map(v => v == null ? null : Math.abs(v));
  const DPSd = R.dividende_je_aktie && (R.aktien_jahresende || R.aktien_verwaessert)
    ? R.dividende_je_aktie.werte.map((d, i) => d == null ? null : d * (R.aktien_jahresende || R.aktien_verwaessert).werte[i]) : null;
  const AUS = [...Array(N).keys()].map(i => { const d = DIV[i] != null ? DIV[i] : DPSd ? DPSd[i] : null;
    const rk = R.aktienrueckkaeufe ? R.aktienrueckkaeufe.werte[i] : null; return d == null && rk == null ? null : nz(d) + nz(rk); });
  const FREI = FCF.map((f, i) => f == null || AUS[i] == null ? null : f - AUS[i]);
  const NKA = [...Array(N).keys()].map(i => s("aufnahme_finanzschulden")[i] == null && s("rueckzahlung_finanzschulden")[i] == null ? null
    : nz(s("aufnahme_finanzschulden")[i]) - nz(s("rueckzahlung_finanzschulden")[i]));
  const ND = VS_RES && VS_RES.ND ? VS_RES.ND : R.nettofinanzschulden ? R.nettofinanzschulden.werte : Array(N).fill(null);

  const lastI = arr => { for (let i = N - 1; i >= start; i--) if (arr[i] != null) return i; return null; };
  const imZ = arr => arr.map((v, i) => [i, v]).filter(([i, v]) => i >= start && v != null && isFinite(v));
  const mw = arr => { const x = imZ(arr); return x.length ? x.reduce((a, p) => a + p[1], 0) / x.length : null; };
  const tief = arr => { const x = imZ(arr); return x.length ? x.reduce((m, p) => p[1] < m[1] ? p : m) : null; };
  const iC = lastI(CASH), iK = lastI(KV), iO = lastI(OCF);

  // --- Liquiditätsreserve
  const kl = Q.kreditlinien || null;
  const frei = kl && kl.betrag != null ? Math.max(nz(kl.betrag) - nz(kl.genutzt), 0) : null;
  const gebunden = (Q.gebundenes_cash || []).reduce((a, g) => a + nz(g.betrag), 0);
  const cashL = iC == null ? null : CASH[iC];
  const reserve = cashL == null ? null : cashL - gebunden + (frei || 0);
  const fcfL = FCF.slice(-3).filter(v => v != null), fcfAvg = fcfL.length ? fcfL.reduce((a, b) => a + b, 0) / fcfL.length : null;
  const reichweite = reserve != null && fcfAvg != null && fcfAvg < 0 ? reserve / -fcfAvg : null;

  // --- Einstufungen [klasse, text, schwere]
  const crL = iK == null || CR[iK] == null ? null : CR[iK];
  const cfskL = (() => { const i = lastI(CFSK); return i == null ? null : CFSK[i]; })();
  const curL = (() => { const i = lastI(CUR); return i == null ? null : CUR[i]; })();
  const qrL = (() => { const i = lastI(QR); return i == null ? null : QR[i]; })();
  const ocfAvg = mw(OCFNI), ocfTief = tief(OCFNI);
  const cfStark = (ocfAvg != null && ocfAvg >= 1) && (fcfAvg == null || fcfAvg > 0);
  const stCR = crL == null ? ["na", "keine Daten", null] : crL >= 1 ? ["good", "sehr stark", 0] : crL >= 0.5 ? ["good", "gut", 0] : crL >= 0.2 ? ["na", "normal", 0] : ["warn", "knapp", 1];
  const reserveDeckt = reserve != null && FSK[iC] != null && reserve >= FSK[iC];
  const stFSK = cfskL == null ? ["na", "keine Daten", null] : cfskL >= 1 ? ["good", cfskL === Infinity ? "keine kurzfr. Finanzschulden" : "gedeckt", 0]
    : reserveDeckt ? ["warn", "mit Kreditlinien gedeckt", 1] : cfskL >= 0.5 ? ["warn", "teilweise gedeckt", 2] : ["bad", "Refinanzierung nötig", 3];
  const stCUR = curL == null ? ["na", "keine Daten", null] : curL >= 2 ? ["good", "sehr komfortabel", 0] : curL >= 1.5 ? ["good", "gut", 0]
    : curL >= 1 ? ["na", "ausreichend", 0] : cfStark ? ["na", "unter 1 – Marktmacht?", 0] : ["bad", "knapp", 2];
  const stQR = qrL == null ? ["na", "keine Daten", null] : qrL >= 1 ? ["good", "gut", 0] : qrL >= 0.7 ? ["na", "ausreichend", 0]
    : cfStark ? ["na", "lagerabhängig, Cashflow stark", 0] : ["warn", "lagerabhängig", 1];
  const stOCF = ocfAvg == null ? ["na", "keine Daten", null] : ocfAvg < 0.8 ? ["bad", "Warnung", 2] : ocfAvg < 1 ? ["warn", "schwach", 1] : ocfAvg <= 1.2 ? ["good", "gut", 0] : ["good", "sehr gut", 0];
  const stR = reichweite == null ? null : reichweite < 1 ? ["bad", "unter 1 Jahr", 3] : reichweite < 2 ? ["warn", "1–2 Jahre", 2] : ["warn", "über 2 Jahre", 1];
  const cU = iC != null && UM[iC] ? CASH[iC] / UM[iC] * 100 : null;
  const cO = iC != null && OCF[iC] > 0 ? CASH[iC] / OCF[iC] : null;
  const stCU = cU == null ? ["na", "–"] : cU < 5 ? ["na", "operative Liquidität"] : cU < 15 ? ["good", "solide Reserve"] : ["good", "grosse Reserve"];
  const stCO = cO == null ? ["na", "–"] : cO < 0.25 ? ["na", "knapp ein Quartal"] : cO < 1 ? ["good", "solide Reserve"] : ["good", "grosse Reserve"];

  // --- Fremdfinanzierungsbedarf
  const fx = imZ(FREI), neg = fx.filter(p => p[1] < 0).length, sumF = fx.reduce((a, p) => a + p[1], 0);
  const ndA = (() => { const x = imZ(ND); return x.length >= 2 ? [x[0], x[x.length - 1]] : null; })();
  const ndAnstieg = ndA ? ndA[1][1] - ndA[0][1] : null;
  const nkaSum = imZ(NKA).reduce((a, p) => a + p[1], 0), hatNka = imZ(NKA).length > 0;
  let stFF = null, ffTxt = "";
  if (fx.length >= 3) {
    const anteil = neg / fx.length;
    if (anteil <= 0.2 && sumF >= 0) { stFF = ["good", "✓ FINANZIERT SICH SELBST", 0]; ffTxt = `In ${fx.length - neg} von ${fx.length} Jahren deckte der Free Cashflow Dividenden und Aktienrückkäufe vollständig. Das Unternehmen braucht kein Fremdkapital, um seine Aktionäre zu bezahlen.`; }
    else if (anteil >= 0.6 || (sumF < 0 && ndAnstieg != null && ndAnstieg > 0)) { stFF = ["bad", "▼ STÄNDIG AUF FREMDKAPITAL ANGEWIESEN", 2]; ffTxt = `In ${neg} von ${fx.length} Jahren reichte der Free Cashflow nicht für Dividenden und Rückkäufe (Summe ${fmt(sumF)} ${EINHEIT}). Die Lücke wurde mit Schulden oder Cash-Reserven gefüllt${ndAnstieg != null ? ` – die Nettoschulden stiegen um ${fmt(ndAnstieg)} ${EINHEIT}` : ""}. Das geht nur eine Weile gut: Entweder sinken die Ausschüttungen, oder die Verschuldung steigt weiter.`; }
    else { stFF = ["warn", "! GELEGENTLICH AUF KREDIT", 1]; ffTxt = `In ${neg} von ${fx.length} Jahren lagen Dividenden und Rückkäufe über dem Free Cashflow (Summe über den Zeitraum ${fmt(sumF)} ${EINHEIT}). Einzelne Jahre mit Lücke sind normal (z. B. Investitionsspitzen) – kein Dauerzustand.`; }
  }

  // --- Gesamturteil
  const stress = VS_RES && VS_RES.stress && VS_RES.stress.icr != null ? VS_RES.stress : null;
  const stS = stress ? icrStufe(stress.icr) : null;
  const bef = [["Cash Ratio", stCR[2]], ["Cash / kurzfristige Finanzschulden", stFSK[2]], ["Current Ratio", stCUR[2]], ["Quick Ratio", stQR[2]],
    ["OCF / Nettogewinn", stOCF[2]], ["Reichweite bei Mittelabfluss", stR ? stR[2] : null], ["Fremdfinanzierungsbedarf", stFF ? stFF[2] : null],
    ["Stresstest Zinsdeckung", stS ? Math.min(stS[2], 2) : null]].filter(b => b[1] != null);
  // Gewichtung: Cash, Current und Quick Ratio sind Graham-Kennzahlen – sie lösen allein kein Warnurteil aus
  const INFO = ["Cash Ratio", "Current Ratio", "Quick Ratio"];
  bef.forEach(b => { if (INFO.includes(b[0])) b[1] = Math.min(b[1], 1); });
  const maxS = bef.reduce((m, b) => Math.max(m, b[1]), 0), sumS = bef.filter(b => !INFO.includes(b[0])).reduce((a, b) => a + b[1], 0);
  const ndL = (() => { const i = lastI(ND); return i == null ? null : ND[i]; })();
  let cls, lab, satz;
  if (istFinanzTyp(brancheTyp())) [cls, lab, satz] = ["na", "NICHT ANWENDBAR", "Bei Banken und Versicherungen gelten eigene Liquiditätskennzahlen (z. B. LCR, NSFR)."];
  else if (!bef.length) [cls, lab, satz] = ["na", "NICHT BEURTEILBAR", "Es fehlen Bilanz- und Cashflow-Daten – den schulden-analyst laufen lassen."];
  else if (maxS >= 3) [cls, lab, satz] = ["bad", "▼ LIQUIDITÄT ANGESPANNT", "Mindestens ein Punkt ist kritisch: Das Unternehmen ist darauf angewiesen, dass Banken und Anleihegläubiger weiter Geld geben. In einer Krise kann das schnell gefährlich werden."];
  else if (maxS === 2 || sumS >= 3) [cls, lab, satz] = ["warn", "! GENAUER PRÜFEN", "Die Liquidität reicht im Normalfall, aber einzelne Punkte zeigen Abhängigkeiten – vor allem von neuen Krediten oder vom Lager."];
  else if (ndL != null && ndL < 0 && (cfskL == null || cfskL >= 1)) [cls, lab, satz] = ["good", "✓ SEHR LIQUIDE – NETTOCASH", "Mehr Cash als Schulden, kurzfristige Schulden voll gedeckt und genug Geld aus dem laufenden Geschäft. Liquiditätsrisiko praktisch keines."];
  else [cls, lab, satz] = ["good", "✓ GUT LIQUIDE", "Das laufende Geschäft bringt genug Geld, und die kurzfristigen Verpflichtungen sind gedeckt."];
  const auff = bef.filter(b => b[1] >= 2).map(b => b[0]), beob = bef.filter(b => b[1] === 1).map(b => b[0]);
  if (cls !== "na" || bef.length) { if (auff.length) satz += ` Auffällig: ${auff.join(", ")}.`; if (beob.length) satz += ` Im Auge behalten: ${beob.join(", ")}.`; }
  if (curL != null && curL < 1 && cfStark) satz += " Die Current Ratio unter 1 ist hier kein Alarmzeichen: Kunden zahlen schneller, als das Unternehmen seine Lieferanten bezahlt – oft ein Zeichen von Marktmacht.";
  LIQ_URTEIL = { cls, lab };
  document.getElementById("liq-urteil").innerHTML = `<span class="badge ${cls}">${lab}</span><div><h3>Liquidität ${jahre[0]}–${jahre[jahre.length - 1]}</h3><p>${satz}</p></div>`;

  const fz = (v, d = 2) => v == null ? "–" : !isFinite(v) ? "∞" : fmt(v, d);
  const k = (titel, wert, st, sub) => `<div class="zeile">${titel}<b>${wert}</b>${st ? `<span class="badge ${st[0]}" style="margin-top:6px;display:inline-block">${st[1]}</span>` : ""}${sub ? `<span style="display:block;font-size:12px;color:var(--text-3);margin-top:4px">${sub}</span>` : ""}</div>`;
  const jl = i => i == null ? "" : J[i] + " · ";
  document.getElementById("liq-kpis1").innerHTML =
    k("Cash Ratio", fz(crL), stCR, `${jl(iK)}Cash / kurzfristige Verbindlichkeiten`) +
    k("Cash / kurzfristige Finanzschulden", cfskL === Infinity ? "keine" : fz(cfskL), stFSK, `${jl(lastI(CFSK))}reicht das Cash für alles, was in 12 Monaten fällig wird?`) +
    k("Current Ratio", fz(curL), stCUR, `${jl(lastI(CUR))}Umlaufvermögen / kurzfristige Verbindlichkeiten`) +
    k("Quick Ratio", fz(qrL), stQR, `${jl(lastI(QR))}ohne Vorräte`);
  document.getElementById("liq-kpis2").innerHTML =
    k("Nettoschulden", ndL == null ? "–" : ndL < 0 ? "Nettocash " + fmt(-ndL) : fmt(ndL), ndL == null ? null : ndL < 0 ? ["good", "Cash > Schulden"] : ["na", "Details: Tab Verschuldung"], EINHEIT) +
    k("Cash / Umsatz", cU == null ? "–" : pct(cU, 1, false), stCU, `${jl(iC)}Reserve oder nur Betriebsliquidität?`) +
    k("Cash / operativer Cashflow", cO == null ? "–" : fmt(cO, 2) + " Jahre", stCO, "so viele Jahre OCF liegen als Reserve bereit") +
    k("Liquiditätsreserve", reserve == null ? "–" : fmt(reserve), stR || (reserve != null ? ["good", fcfAvg != null && fcfAvg >= 0 ? "kein Mittelabfluss" : "–"] : null),
      reserve == null ? "" : `Cash ${fmt(cashL)}${frei != null ? ` + freie Kreditlinien ${fmt(frei)}` : ""}${gebunden ? ` − gebunden ${fmt(gebunden)}` : ""}${reichweite != null ? ` · reicht ${fmt(reichweite, 1)} Jahre bei Ø FCF ${fmt(fcfAvg)}` : ""}`) +
    k("OCF / Nettogewinn", ocfAvg == null ? "–" : fmt(ocfAvg, 2) + "×", stOCF, ocfTief ? `Ø im Zeitraum · tiefster Wert ${fmt(ocfTief[1], 2)}× (${J[ocfTief[0]]})` : "") +
    k("Stresstest Zinsdeckung", stress ? fz(stress.icr, 1) + "×" : "–", stS, stress ? `EBIT −${fmt(stress.minus, 0)} %, fällige Schulden zu ${pct(stress.refi, 2, false)} · Tab Verschuldung` : "braucht Zinsen und Schulden (schulden-analyst)");

  // --- Charts
  const sl = x => x.slice(start).map(v => v == null || !isFinite(v) ? null : v);
  const hl = (lab, w, f) => ({ ...linie(lab, jahre.map(() => w), f || css("--text-3")), borderDash: [5, 4], pointRadius: 0, pointHoverRadius: 0, borderWidth: 1.2 });
  const c1 = basis(v => fmt(v, 1) + "×");
  c1.plugins.legend.labels.filter = it => !/^Grenze/.test(it.text);
  c1.plugins.tooltip.filter = it => !/^Grenze/.test(it.dataset.label);
  const hatBil = KV.some(v => v != null);
  document.getElementById("liq-ratios-karte").hidden = !hatBil;
  if (hatBil) zeichne("c-liq-ratios", { type: "line", data: { labels: jahre, datasets: [
    linie("Current Ratio", sl(CUR), css("--s1")), linie("Quick Ratio", sl(QR), css("--s2")), linie("Cash Ratio", sl(CR), css("--s3")),
    linie("Cash / kurzfr. Finanzschulden", sl(CFSK), css("--s4")), hl("Grenze 1", 1, css("--warn"))
  ] }, options: c1 });
  const c2 = basis(v => fmt(v, 1) + "×");
  c2.plugins.legend.labels.filter = it => !/^Grenze/.test(it.text);
  c2.plugins.tooltip.filter = it => !/^Grenze/.test(it.dataset.label);
  zeichne("c-liq-ocf", { type: "bar", data: { labels: jahre, datasets: [
    { ...balken("OCF / Nettogewinn", sl(OCFNI), sl(OCFNI).map(v => v == null ? null : v < 0.8 ? css("--s8") : v < 1 ? css("--warn") : css("--s1"))), order: 2 },
    { ...hl("Grenze 1", 1, css("--good")), order: 1 }, { ...hl("Grenze 0.8 (Warnung)", 0.8, css("--bad")), order: 1 }
  ] }, options: c2 });
  document.getElementById("liq-ff-karte").hidden = !fx.length;
  if (fx.length) {
    zeichne("c-liq-ff", { type: "bar", data: { labels: jahre, datasets: [
      { ...balken("Free Cashflow − Dividenden − Rückkäufe", sl(FREI), sl(FREI).map(v => v != null && v < 0 ? css("--s8") : css("--s3"))), order: 2 },
      ...(hatNka ? [{ ...linie("Nettokreditaufnahme", sl(NKA), css("--s1")), order: 1 }] : [])
    ] }, options: basis(v => fmt(v)) });
    document.getElementById("liq-ff-text").innerHTML = stFF ? `<div class="callout"><span class="badge ${stFF[0]}">${stFF[1]}</span><div><p>${ffTxt}</p>` +
      (hatNka ? `<p>Nettokreditaufnahme im Zeitraum: <b>${fmt(nkaSum)} ${EINHEIT}</b> (neue Finanzschulden minus Rückzahlungen).</p>` : "") +
      `<p class="note">Free Cashflow = operativer Cashflow − Capex; Akquisitionen sind nicht enthalten und kommen noch dazu.</p></div></div>` : '<p class="note">Zu wenige Jahre.</p>';
  }
  const geb = Q.gebundenes_cash || [];
  document.getElementById("liq-hinweise").innerHTML = (geb.length ? `<h4 style="margin:0 0 6px;font-size:14px">Nicht frei verfügbares Cash</h4>` + geb.map(g =>
      `<div class="gm-beleg" style="margin-bottom:6px"><span class="badge warn">${fmt(nz(g.betrag))}</span><span>${esc(g.beschreibung)} ${g.quelle ? `<span class="gm-quelle">${esc(g.quelle)}</span>` : ""}</span></div>`).join("") : "") +
    `<p class="note">Skalen: Cash Ratio ≥ 1 sehr stark · 0.5–1 gut · 0.2–0.5 normal · &lt; 0.2 knapp. Cash / kurzfristige Finanzschulden ≥ 1 gedeckt. ` +
    `Current Ratio ≥ 2 sehr komfortabel · 1.5–2 gut · 1–1.5 ausreichend · &lt; 1 knapp (ausser bei starkem Cashflow). Quick Ratio ≥ 1 gut · 0.7–1 ausreichend. ` +
    `OCF / Nettogewinn &lt; 0.8 Warnung · 0.8–1 schwach · 1–1.2 gut · &gt; 1.2 sehr gut. Achtung: Das Cash am Bilanzstichtag ist oft höher als unter dem Jahr.</p>`;
  document.getElementById("liq-hinweis").innerHTML = !VS || !VS.reihen || !S.kurzfristige_verbindlichkeiten
    ? `<div class="banner" style="margin-bottom:16px">Für Cash Ratio, Current Ratio und Quick Ratio fehlen Bilanzdaten – in Claude Code: <code>Nutze den schulden-analyst für ${esc(D.ticker)}</code>.</div>` : "";
}

// ---------- Anwendbarkeit nach Branche ----------
function branchenHinweis() {
  const t = brancheTyp(), b = BRANCHEN[t];
  const ban = document.getElementById("branche-banner");
  ban.innerHTML = b && b[0] !== "na" ? `<div class="card callout" style="margin:0 0 14px"><span class="badge ${b[0]}">${b[0] === "bad" ? "▼ DASHBOARD NICHT ANWENDBAR" : "! NUR EINGESCHRÄNKT ANWENDBAR"}</span>
    <div><h3>${esc(D.firma)} ist eingestuft als: ${esc(b[1])}</h3><p>${b[3]} <a href="#uebersicht" onclick="zeigeTab('uebersicht')">Mehr dazu in der Übersicht</a>.</p></div></div>` : "";
  const zusatz = [
    ["warn", "Negatives Eigenkapital (z. B. nach hohen Aktienrückkäufen)", "eingeschränkt", "ROE, Buchwert je Aktie und Debt to Equity sind dann nicht aussagekräftig – das Dashboard meldet es. ROIC, Owner Earnings und Zinsdeckung bleiben gültig."],
    ["warn", "Kurze Historie (weniger als 5 Jahre) oder Turnaround", "eingeschränkt", "Wachstumsraten und Durchschnitte hängen stark am Start- und Endjahr. Einzelne Jahre genau ansehen."],
  ];
  const zeilen = Object.entries(BRANCHEN).map(([k, v]) => [k, ...v]).concat(zusatz.map(z => ["", ...z]));
  document.getElementById("anwendbar").innerHTML = `<div class="chead"><div><h3>Für welche Unternehmen passt dieses Dashboard?</h3>
    <div class="note">Gebaut für Industrie-, Konsum-, Technologie- und Dienstleistungsunternehmen. Bei diesen Branchen gelten Einschränkungen:</div></div></div>
    <div class="table-wrap"><table class="mgmt-tab"><thead><tr><th>Branche / Situation</th><th>Anwendbar?</th><th>Warum – und was stattdessen zählt</th></tr></thead><tbody>
    ${zeilen.map(([k, c, n, st, txt]) => `<tr${k && k === t ? ' class="diese"' : ""}><td><b>${esc(n)}</b>${k && k === t ? ' <span class="sicher">diese Firma</span>' : ""}</td>
      <td><span class="badge ${c === "na" ? "good" : c}">${esc(st)}</span></td><td style="text-align:left">${txt}</td></tr>`).join("")}</tbody></table></div>
    <p class="note" style="margin-top:8px">Die Einstufung der Firma kommt vom schulden-analyst bzw. geschaeftsmodell-analyst (Feld <code>branche_typ</code>)${t ? `: <b>${esc(b ? b[1] : t)}</b>` : " – noch nicht eingestuft"}.</p>`;
}

// ---------- Innerer Wert ----------
const BW = D.bewertung && !D.bewertung.fehler ? D.bewertung : null;
const IWKEY = "iw2-" + D.ticker;   // neue Version der Einstellungen (alte Werte werden nicht übernommen)
function iwStandard() {
  const sz = BW && BW.szenarien ? BW.szenarien : {};
  const g = (k, f, d) => sz[k] && sz[k][f] != null ? +sz[k][f] : d;
  const sa = BW && BW.normalisierung && BW.normalisierung.startwert ? String(BW.normalisierung.startwert).toLowerCase() : null;
  return {
    normJahre: BW && BW.normalisierung && BW.normalisierung.jahre ? +BW.normalisierung.jahre : 5,
    startArt: sa === "aktuell" || sa === "schnitt" ? sa : null,          // null = automatisch (Zykliker: Schnitt)
    jahre1: BW && BW.jahre_phase1 ? +BW.jahre_phase1 : 10,
    verlauf: "abnehmend",
    pess: { g1: g("pessimistisch", "g1", null), g2: g("pessimistisch", "g2", 1) },
    basis: { g1: g("basis", "g1", null), g2: g("basis", "g2", 2) },
    opt: { g1: g("optimistisch", "g1", null), g2: g("optimistisch", "g2", 2.5) },
    anleihe: BW && BW.anleihenrendite && BW.anleihenrendite.wert != null ? +BW.anleihenrendite.wert : null,
    untergrenze: 4, zuschlag: 2, raten: "8, 9, 10",
    margeGutB: 20, margeVorsB: 30, margeGutM: 15, margeVorsM: 25,
    nettocash: true, trotzdem: false,
  };
}
let IWANP = (() => { const st = iwStandard(); try { const x = JSON.parse(localStorage.getItem(IWKEY) || "null"); return x ? { ...st, ...x } : st; } catch (e) { return st; } })();
const speichereIw = () => { try { localStorage.setItem(IWKEY, JSON.stringify(IWANP)); } catch (e) {} };
let IW_RES = null;   // für den Buffett-Check

function dcf(oe0, g1, g2, r, n, verlauf = "abnehmend") {
  // Wert je Aktie: n Jahre Wachstum (konstant g1 oder gleichmässig von g1 auf g2 sinkend), danach ewig g2; alles in %
  if (oe0 == null || r == null || !(r > g2)) return null;
  const R1 = 1 + r / 100; let pv = 0, oe = oe0;
  for (let t = 1; t <= n; t++) {
    const g = verlauf === "konstant" || n === 1 ? g1 : g1 + (g2 - g1) * (t - 1) / (n - 1);
    oe *= 1 + g / 100; pv += oe / Math.pow(R1, t);
  }
  const tv = oe * (1 + g2 / 100) / ((r - g2) / 100), pvTv = tv / Math.pow(R1, n);
  return { wert: pv + pvTv, tvAnteil: pvTv / (pv + pvTv) * 100 };
}

function innererWert() {
  IW_RES = null;
  const sek = document.getElementById("iw");
  const hatOe = typeof OER !== "undefined" && OER && OER.oe && OER.oe.some(v => v != null);
  const ok = hatOe || R.free_cashflow;
  sek.hidden = !ok;
  if (!ok) return;
  const { start } = bereich();
  const J = D.jahre, N = J.length, A = IWANP;
  const faktor = /tsd|tausend/i.test(D.einheit) ? 0.001 : 1;
  const basisReihe = hatOe ? OER.oe : R.free_cashflow.werte;
  const basisName = hatOe ? "Owner Earnings" : "Free Cashflow";
  const t = brancheTyp();

  // --- Aktien heute
  const aktR = R.aktien_jahresende || R.aktien_verwaessert;
  let aktien = MARKT && MARKT.aktien ? MARKT.aktien : null, aktQ = "Kursdatei";
  if (!aktien && aktR) for (let i = N - 1; i >= 0; i--) if (aktR.werte[i] != null) { aktien = aktR.werte[i]; aktQ = (R.aktien_jahresende ? "Aktien am Jahresende " : "Ø verwässerte Aktien ") + J[i]; break; }

  // --- Zyklik (für Startwert und Bewertbarkeit)
  const U = R.umsatz ? R.umsatz.werte.slice(start) : [];
  const yU = U.map((v, i) => i === 0 || v == null || U[i - 1] == null || !U[i - 1] ? null : (v / U[i - 1] - 1) * 100).filter(v => v != null);
  const om = R.operatives_ergebnis && R.umsatz ? R.operatives_ergebnis.werte.slice(start).map((e, i) => e != null && U[i] ? e / U[i] * 100 : null).filter(v => v != null) : [];
  const zyk = t === "zyklisch" || (yU.length >= 3 && (Math.min(...yU) <= -10 || (om.length && Math.max(...om) - Math.min(...om) > 8)));
  const rueck = yU.filter(v => v < 0).length;

  // --- Startwert: Ø der letzten n Jahre (Zykliker) oder aktueller Stand (stetige Firmen)
  const vorhanden = basisReihe.map((v, i) => [i, v]).filter(([, v]) => v != null);
  const startArt = A.startArt || (zyk ? "schnitt" : "aktuell");
  const letzte = vorhanden.slice(-Math.max(1, A.normJahre));
  const schnitt = letzte.length ? letzte.reduce((a, [, v]) => a + v, 0) / letzte.length : null;
  const akt = vorhanden.length ? vorhanden[vorhanden.length - 1] : null;
  const drei = vorhanden.slice(-3), schnitt3 = drei.length ? drei.reduce((a, [, v]) => a + v, 0) / drei.length : null;
  const startWert = startArt === "aktuell" ? (akt ? akt[1] : null) : schnitt;
  const ausreisser = startArt === "aktuell" && akt && schnitt3 && Math.abs(akt[1] / schnitt3 - 1) > 0.2;
  const oe0 = startWert != null && aktien ? startWert * faktor / aktien : null;

  // --- Nettocash je Aktie (nur Überschuss-Cash; Schulden sind über die Zinsen bereits in den Owner Earnings)
  const NDr = typeof VS_RES !== "undefined" && VS_RES && VS_RES.ND ? VS_RES.ND : R.nettofinanzschulden ? R.nettofinanzschulden.werte : null;
  let ndL = null, ndJ = null; if (NDr) for (let i = N - 1; i >= 0; i--) if (NDr[i] != null) { ndL = NDr[i]; ndJ = J[i]; break; }
  const cashPS = A.nettocash && ndL != null && ndL < 0 && aktien ? -ndL * faktor / aktien : 0;

  // --- Kurs in Berichtswährung
  const K = kursJeAktie();
  const kurs = K && !K.fehlt ? K.kurs : null;

  // --- Bisheriges und mögliches Wachstum
  const vz = vorhanden.filter(([i]) => i >= start);
  let gHist = null;
  if (vz.length >= 6) { const a = vz.slice(0, 3), b = vz.slice(-3), ma = a.reduce((s, [, v]) => s + v, 0) / 3, mb = b.reduce((s, [, v]) => s + v, 0) / 3;
    const dj = J[b[1][0]] - J[a[1][0]]; if (ma > 0 && mb > 0 && dj > 0) gHist = (Math.pow(mb / ma, 1 / dj) - 1) * 100; }
  else if (vz.length >= 2 && vz[0][1] > 0 && vz[vz.length - 1][1] > 0) gHist = (Math.pow(vz[vz.length - 1][1] / vz[0][1], 1 / (J[vz[vz.length - 1][0]] - J[vz[0][0]])) - 1) * 100;
  let gMoegl = null, rr = null, roicAvg = null;
  if (typeof ROR !== "undefined" && ROR) {
    const jj = [...Array(N).keys()].filter(i => i > start && ROR.ic[i] != null && ROR.ic[i - 1] != null && ROR.nopat[i] != null && J[i] - J[i - 1] === 1);
    const sN = jj.reduce((s, i) => s + ROR.nopat[i], 0);
    rr = jj.length && sN > 0 ? jj.reduce((s, i) => s + ROR.ic[i] - ROR.ic[i - 1], 0) / sN * 100 : null;
    const rw = ROR.roic.slice(start).filter(v => v != null); roicAvg = rw.length ? rw.reduce((a, b) => a + b, 0) / rw.length : null;
    if (rr != null && roicAvg != null) gMoegl = Math.max(rr, 0) / 100 * roicAvg;
  }
  const clip = (v, a, b) => Math.min(Math.max(v, a), b);
  const sz = { pess: { ...A.pess }, basis: { ...A.basis }, opt: { ...A.opt } };
  if (sz.basis.g1 == null) sz.basis.g1 = +clip(Math.min(gHist ?? 5, gMoegl ?? 99), 0, 12).toFixed(1);
  if (sz.pess.g1 == null) sz.pess.g1 = +Math.max(sz.basis.g1 - 3, -2).toFixed(1);
  if (sz.opt.g1 == null) sz.opt.g1 = +(sz.basis.g1 + 3).toFixed(1);
  const SZN = [["pess", "Pessimistisch"], ["basis", "Basis"], ["opt", "Optimistisch"]];

  // --- Bewertbarkeit
  const rGrund = A.anleihe != null ? Math.max(A.anleihe, A.untergrenze) : null;
  const tvTest = rGrund != null && oe0 > 0 ? dcf(oe0, sz.basis.g1, Math.min(sz.basis.g2, rGrund - 1), rGrund, A.jahre1, A.verlauf) : null;
  const oePos = vz.length ? vz.filter(([, v]) => v > 0).length / vz.length : null;
  const moat = typeof GM !== "undefined" && GM && GM.moat ? String(GM.moat.gesamt || "").toLowerCase() : null;
  const chk = [
    ["Positive " + basisName, oePos == null ? null : oePos === 1 ? 1 : oePos >= 0.8 ? 0.5 : 0, oePos == null ? "keine Daten" : `${Math.round(oePos * vz.length)} von ${vz.length} Jahren positiv`],
    ["Beständige Geschichte (Buffett)", yU.length < 3 ? null : zyk ? 0 : rueck <= 1 ? 1 : 0.5, yU.length < 3 ? "zu wenige Jahre" : zyk ? "Umsatz oder Marge schwanken stark – Startwert als Durchschnitt über den Zyklus" : `${rueck} von ${yU.length} Jahren mit Umsatzrückgang`],
    ["Wettbewerbsvorteil (Moat)", moat == null ? null : moat === "breit" ? 1 : moat === "schmal" ? 0.5 : 0, moat == null ? "geschaeftsmodell-analyst noch nicht gelaufen" : "Moat " + moat],
    ["Branche passt zum Modell", !t ? null : istFinanzTyp(t) || t === "fruehphase" ? 0 : ["immobilien", "holding", "rohstoff", "industrie_mit_finanzsparte", "zyklisch"].includes(t) ? 0.5 : 1, t ? (BRANCHEN[t] ? BRANCHEN[t][1] : t === "zyklisch" ? "zyklisch (laut Agent)" : t) : "nicht eingestuft"],
    ["Wenig Annahmen in der Endphase", tvTest ? (tvTest.tvAnteil <= 60 ? 1 : tvTest.tvAnteil <= 75 ? 0.5 : 0) : null, tvTest ? `${fmt(tvTest.tvAnteil, 0)} % des Werts entfallen auf die Zeit nach Jahr ${A.jahre1}` : "–"],
  ];
  const bew = chk.filter(c => c[1] != null), score = bew.length ? bew.reduce((a, c) => a + c[1], 0) / bew.length : null;
  const hart = chk[0][1] === 0 || chk[3][1] === 0;
  const bStufe = hart ? "kaum" : score == null ? "vorsicht" : score >= 0.75 ? "gut" : "vorsicht";
  const bCls = { gut: "good", vorsicht: "warn", kaum: "bad" }[bStufe];
  const bLab = { gut: "GUT BEWERTBAR", vorsicht: "MIT VORSICHT BEWERTBAR", kaum: "KAUM BEWERTBAR" }[bStufe];
  const rechnen = bStufe !== "kaum" || A.trotzdem;
  document.getElementById("iw-bewertbar").innerHTML = `<div class="chead"><div><h3>Ist die Firma überhaupt bewertbar?</h3><div class="note">Buffett bewertet nur Geschäfte, deren Zukunft er einigermassen vorhersehen kann. Die Stufe bestimmt Zinsaufschlag und verlangte Sicherheitsmarge.</div></div></div>
    <p><span class="badge ${bCls}">${bLab}</span> ${bStufe === "gut" ? `→ Abzinsung mit der US-Anleihe, Marge ${A.margeGutB} %` : bStufe === "vorsicht" ? `→ US-Anleihe + ${fmt(A.zuschlag, 1)} Prozentpunkte, Marge ${A.margeVorsB} %` : "→ keine Bewertung (zu unsicher)"}</p>` +
    chk.map(([n, v, x]) => `<div class="pruef-zeile ${v === 1 ? "ja" : ""}"><b>${v == null ? "–" : v === 1 ? "✓" : v === 0.5 ? "½" : "✗"} ${n}</b><span>${esc(x)}</span></div>`).join("") +
    (bStufe === "kaum" ? `<label class="steuer-ctl" style="margin-top:10px"><input type="checkbox" id="iw-trotzdem" ${A.trotzdem ? "checked" : ""}> Trotzdem rechnen (nur zur Information, mit Aufschlag und Marge wie «mit Vorsicht»)</label>` : "");
  const tz = document.getElementById("iw-trotzdem"); if (tz) tz.onchange = () => { IWANP.trotzdem = tz.checked; speichereIw(); innererWert(); };

  // --- Abzinsungen: Buffett (Anleihe + Aufschlag) und Vergleich mit dem Aktienmarkt
  const vorsicht = bStufe !== "gut";
  const rB = rGrund == null ? null : rGrund + (vorsicht ? A.zuschlag : 0);
  const mB = vorsicht ? A.margeVorsB : A.margeGutB, mM = vorsicht ? A.margeVorsM : A.margeGutM;
  const fest = String(A.raten).split(/[,;\s]+/).map(x => parseFloat(x.replace(",", "."))).filter(x => !isNaN(x) && x > 0 && x < 30).slice(0, 6);
  const zeilen = !rechnen ? [] : [
    ...(rB != null ? [{ art: "Buffett", r: rB, marge: mB, info: `US-Anleihe ${pct(A.anleihe, 2, false)}${A.anleihe < A.untergrenze ? ` → Untergrenze ${pct(A.untergrenze, 1, false)}` : ""}${vorsicht ? ` + ${fmt(A.zuschlag, 1)} Pp. Aufschlag` : ""}` }] : []),
    ...fest.map(r => ({ art: "Aktienmarkt", r, marge: mM, info: "Vergleich: lohnt sie sich gegenüber dem Gesamtmarkt?" }))];
  const res = zeilen.map(z => ({ ...z, w: SZN.map(([k]) => { const g2 = Math.min(sz[k].g2, z.r - 1);
    const d = dcf(oe0, sz[k].g1, g2, z.r, A.jahre1, A.verlauf); return d ? { ...d, wert: d.wert + cashPS, g2gekappt: g2 < sz[k].g2 } : { wert: null }; }) }));
  const haupt = res.find(z => z.art === "Buffett") || null;
  const markt1 = res.find(z => z.art === "Aktienmarkt") || null;
  const margeV = (w) => kurs && w ? (1 - kurs / w) * 100 : null;
  const mBasis = haupt ? margeV(haupt.w[1].wert) : null;

  // --- Urteil
  let cls, lab, satz;
  if (oe0 == null) [cls, lab, satz] = ["na", "NICHT BERECHENBAR", `Es fehlen ${basisName} oder die Aktienanzahl.`];
  else if (oe0 <= 0) [cls, lab, satz] = ["bad", "KEINE POSITIVEN " + basisName.toUpperCase(), "Das Unternehmen hat keine positiven Geldflüsse an die Eigentümer erzeugt – ein Ertragswert lässt sich so nicht sinnvoll rechnen."];
  else if (!rechnen) [cls, lab, satz] = ["na", "KEINE BEWERTUNG", "Die Firma ist kaum bewertbar (siehe unten). Buffett würde hier keinen inneren Wert schätzen, sondern sie in den Korb «zu schwierig» legen."];
  else if (!haupt || haupt.w[1].wert == null) [cls, lab, satz] = ["na", "ANLEIHENRENDITE FEHLT", "Bitte die Rendite der 10-jährigen US-Staatsanleihe eintragen oder den bewertungs-analyst laufen lassen."];
  else if (K && K.fehlt) [cls, lab, satz] = ["na", "WÄHRUNG NICHT VERGLEICHBAR", `Innerer Wert (Basis): ${fmt(haupt.w[1].wert, 2)} ${esc(D.waehrung)} je Aktie. ${K.grund} Ohne datierten Wechselkurs werden Sicherheitsmarge und Reverse DCF nicht berechnet.`];
  else if (kurs == null) [cls, lab, satz] = ["na", "KURS FEHLT", `Innerer Wert (Basis): ${fmt(haupt.w[1].wert, 2)} je Aktie. Für die Sicherheitsmarge den Kurs im Tab Owner Earnings eintragen oder den bewertungs-analyst laufen lassen.`];
  else {
    const p = haupt.w[0].wert, o = haupt.w[2].wert;
    if (mBasis >= mB) [cls, lab] = ["good", "✓ SICHERHEITSMARGE VORHANDEN"];
    else if (mBasis >= 0) [cls, lab] = ["warn", "! UNTER DEM WERT, ABER ZU WENIG MARGE"];
    else [cls, lab] = ["bad", "▼ KURS ÜBER DEM INNEREN WERT"];
    satz = `Kurs ${fmt(kurs, 2)} vs. innerer Wert ${fmt(haupt.w[1].wert, 2)} (Basis, abgezinst mit ${pct(haupt.r, 1, false)}) – Sicherheitsmarge ${mBasis >= 0 ? "" : "−"}${fmt(Math.abs(mBasis), 0)} % (verlangt: ${fmt(mB, 0)} %). ` +
      `Bandbreite ${fmt(p, 2)} (pessimistisch) bis ${fmt(o, 2)} (optimistisch).` + (p != null && kurs <= p ? " Der Kurs liegt sogar unter dem pessimistischen Wert." : o != null && kurs >= o ? " Der Kurs liegt sogar über dem optimistischen Wert." : "");
    if (markt1 && markt1.w[1].wert != null) { const m8 = margeV(markt1.w[1].wert);
      satz += m8 >= mM ? ` Auch gegenüber dem Aktienmarkt (${pct(markt1.r, 0, false)}) ist die Aktie attraktiv (Marge ${fmt(m8, 0)} %).`
        : m8 >= 0 ? ` Gegenüber dem Aktienmarkt (${pct(markt1.r, 0, false)}) bleibt nur wenig Marge (${fmt(m8, 0)} %).`
        : ` Gegenüber dem Aktienmarkt (${pct(markt1.r, 0, false)}) ist sie nicht günstig – besser als Anleihen, aber nicht unbedingt besser als ein Indexfonds.`; }
    if (bStufe === "kaum") satz += " Achtung: Die Firma ist eigentlich kaum bewertbar – diese Zahlen sind nur zur Information.";
  }
  if (cashPS && rechnen && haupt && haupt.w[1].wert != null) satz += ` Inklusive Nettocash von ${fmt(cashPS, 2)} je Aktie (${ndJ}).`;
  if (K && K.umgerechnet) satz += ` Kurs umgerechnet: ${K.text}.`;
  document.getElementById("iw-urteil").innerHTML = `<span class="badge ${cls}">${lab}</span><div><h3>Innerer Wert je Aktie (Buffett-Stil, ${basisName})</h3><p>${satz}</p></div>`;
  IW_RES = { cls, lab, bStufe, marge: mBasis, verlangt: mB, wert: haupt ? haupt.w[1].wert : null, kurs, rechnen };

  // --- Annahmen (Formular)
  const inp = (id, v, step = 0.5, w = 64) => `<input type="number" id="${id}" value="${v ?? ""}" step="${step}" style="width:${w}px">`;
  const sel = (id, v, opts) => `<select id="${id}">${opts.map(([k, n]) => `<option value="${k}"${k === v ? " selected" : ""}>${n}</option>`).join("")}</select>`;
  const bwq = BW && BW.anleihenrendite ? BW.anleihenrendite : null;
  document.getElementById("iw-annahmen").innerHTML = `
    <div class="iw-form">
      <div><h4>Ausgangswert</h4>
        <label class="steuer-ctl">Start ${sel("iw-startart", A.startArt || "auto", [["auto", `automatisch (${zyk ? "Durchschnitt – zyklisch" : "aktuell – stetig"})`], ["aktuell", "aktueller Stand (letztes Jahr)"], ["schnitt", "Durchschnitt mehrerer Jahre"]])}</label>
        ${startArt === "schnitt" ? `<label class="steuer-ctl">Ø der letzten ${inp("iw-norm", A.normJahre, 1, 54)} Jahre</label>` : ""}
        <p class="note">${startWert == null ? "–" : `${startArt === "aktuell" ? `${basisName} ${J[akt[0]]}` : `Ø ${basisName} ${J[letzte[0][0]]}–${J[letzte[letzte.length - 1][0]]}`}: ${fmt(startWert)} ${EINHEIT} / ${fmt(aktien, 1)} Mio. Aktien (${esc(aktQ)}) = <b>${fmt(oe0, 2)} je Aktie</b>`}
          ${ausreisser ? ` · ⚠ weicht über 20 % vom 3-Jahres-Schnitt (${fmt(schnitt3)}) ab – Ausreisserjahr?` : ""}${hatOe ? "" : " · ⚠ Owner Earnings fehlen – Free Cashflow als Ersatz"}
          <br>Stetige Firmen: aktueller Stand, sonst wird Wachstum doppelt bestraft. Zykliker: Durchschnitt über den Zyklus.</p>
        <label class="steuer-ctl"><input type="checkbox" id="iw-cash" ${A.nettocash ? "checked" : ""}> Nettocash dazuzählen ${ndL == null ? "(keine Daten)" : ndL < 0 ? `(${fmt(-ndL)} ${EINHEIT}, ${ndJ})` : "(keines – Nettoschulden sind über die Zinsen schon berücksichtigt)"}</label></div>
      <div><h4>Wachstum pro Jahr</h4>
        <label class="steuer-ctl">Verlauf in Phase 1 ${sel("iw-verlauf", A.verlauf, [["abnehmend", "abnehmend: g1 sinkt gleichmässig auf g2"], ["konstant", "konstant g1, danach g2"]])}</label>
        <label class="steuer-ctl">Phase 1 dauert ${inp("iw-n", A.jahre1, 1, 54)} Jahre</label>
        <table class="mgmt-tab iw-sz"><thead><tr><th></th><th>Start (g1)</th><th>danach (g2)</th></tr></thead><tbody>
        ${SZN.map(([k, n]) => `<tr><td>${n}</td><td>${inp("iw-" + k + "-g1", sz[k].g1)} %</td><td>${inp("iw-" + k + "-g2", sz[k].g2)} %</td></tr>`).join("")}</tbody></table>
        <p class="note">Bisher: ${basisName} ${gHist == null ? "–" : pct(gHist, 1)} p.a. · möglich aus ROIC × Reinvestition: ${gMoegl == null ? "–" : pct(gMoegl, 1)}${rr != null ? ` (Ø ROIC ${pct(roicAvg, 1, false)} × ${fmt(rr, 0)} %)` : ""}.
          ${A.verlauf === "abnehmend" ? `Beispiel Basis: Jahr 1 ${pct(sz.basis.g1, 1, false)}, Jahr ${Math.ceil(A.jahre1 / 2)} ${pct(sz.basis.g1 + (sz.basis.g2 - sz.basis.g1) * (Math.ceil(A.jahre1 / 2) - 1) / Math.max(A.jahre1 - 1, 1), 1, false)}, Jahr ${A.jahre1} ${pct(sz.basis.g2, 1, false)} – die Owner Earnings steigen trotzdem jedes Jahr, nur langsamer.` : ""}
          g2 sollte das langfristige Wirtschaftswachstum (2–3 %) nicht übersteigen.</p></div>
      <div><h4>Abzinsung (Buffett)</h4>
        <label class="steuer-ctl">Rendite 10-jährige US-Staatsanleihe ${inp("iw-anleihe", A.anleihe, 0.05, 70)} %</label>
        <p class="note">${bwq ? `${esc(bwq.laufzeit || "10 Jahre")} ${esc(bwq.land || "USA")} · ${esc(bwq.datum || "")} · ${esc(bwq.quelle || "")}` : "Wie Buffett: Rendite 10-jähriger US-Treasuries – vom bewertungs-analyst holen lassen oder selbst eintragen."}
          ${bwq && bwq.lokal && bwq.lokal.wert != null ? ` · Zum Vergleich ${esc(bwq.lokal.land || "lokal")}: ${pct(bwq.lokal.wert, 2, false)}` : ""}</p>
        <label class="steuer-ctl">Untergrenze ${inp("iw-unter", A.untergrenze, 0.5, 56)} % · Aufschlag «mit Vorsicht» ${inp("iw-zuschlag", A.zuschlag, 0.5, 56)} Pp.</label>
        <label class="steuer-ctl">Verlangte Marge: gut bewertbar ${inp("iw-mgb", A.margeGutB, 5, 52)} % · mit Vorsicht ${inp("iw-mvb", A.margeVorsB, 5, 52)} %</label>
        <h4 style="margin-top:12px">Vergleich mit dem Aktienmarkt</h4>
        <label class="steuer-ctl">Mindestrenditen <input type="text" id="iw-raten" value="${esc(A.raten)}" style="width:100px"> %</label>
        <label class="steuer-ctl">Verlangte Marge: gut ${inp("iw-mgm", A.margeGutM, 5, 52)} % · mit Vorsicht ${inp("iw-mvm", A.margeVorsM, 5, 52)} %</label>
        <p class="note">Die Anleihe enthält keine Risikoprämie – deshalb höhere Margen als bei 8–10 %, wo die Risikoprämie schon im Zinssatz steckt.</p></div>
    </div>
    <div style="margin-top:10px"><button class="btn" id="iw-reset">Vorschläge wiederherstellen</button></div>`;
  const setze = (id, f) => { const el = document.getElementById(id); if (el) el.onchange = () => { f(el.type === "checkbox" ? el.checked : el.value); speichereIw(); innererWert(); }; };
  const zahl = v => { const x = parseFloat(String(v).replace(",", ".")); return isNaN(x) ? null : x; };
  setze("iw-startart", v => IWANP.startArt = v === "auto" ? null : v);
  setze("iw-norm", v => IWANP.normJahre = Math.max(1, Math.round(zahl(v) || 5)));
  setze("iw-cash", v => IWANP.nettocash = v);
  setze("iw-verlauf", v => IWANP.verlauf = v);
  setze("iw-n", v => IWANP.jahre1 = Math.min(Math.max(Math.round(zahl(v) || 10), 1), 30));
  SZN.forEach(([k]) => { setze(`iw-${k}-g1`, v => IWANP[k] = { ...IWANP[k], g1: zahl(v) }); setze(`iw-${k}-g2`, v => IWANP[k] = { ...IWANP[k], g2: zahl(v) ?? 2 }); });
  setze("iw-anleihe", v => IWANP.anleihe = zahl(v));
  setze("iw-unter", v => IWANP.untergrenze = zahl(v) ?? 0);
  setze("iw-zuschlag", v => IWANP.zuschlag = zahl(v) ?? 0);
  setze("iw-raten", v => IWANP.raten = v);
  setze("iw-mgb", v => IWANP.margeGutB = zahl(v) ?? 20); setze("iw-mvb", v => IWANP.margeVorsB = zahl(v) ?? 30);
  setze("iw-mgm", v => IWANP.margeGutM = zahl(v) ?? 15); setze("iw-mvm", v => IWANP.margeVorsM = zahl(v) ?? 25);
  document.getElementById("iw-reset").onclick = () => { IWANP = iwStandard(); try { localStorage.removeItem(IWKEY); } catch (e) {} innererWert(); };

  // --- Ergebnistabelle
  const zelle = (w, vl) => { if (w.wert == null) return "<td>–</td>"; const m = margeV(w.wert);
    const c = m == null ? "na" : m >= vl ? "good" : m >= 0 ? "warn" : "bad";
    return `<td><b>${fmt(w.wert, 2)}</b>${m == null ? "" : `<br><span class="badge ${c}">${m >= 0 ? "Marge " + fmt(m, 0) + " %" : "Kurs " + fmt(-m, 0) + " % darüber"}</span>`}${w.g2gekappt ? '<br><span class="note">g2 gekappt</span>' : ""}</td>`; };
  document.getElementById("iw-tabelle").innerHTML = !res.length ? `<tbody><tr><td class="note">Keine Bewertung.</td></tr></tbody>` :
    `<thead><tr><th>Abzinsung</th>${SZN.map(([k, n]) => `<th>${n}<br><span class="note">g1 ${pct(sz[k].g1, 1, false)} → g2 ${pct(sz[k].g2, 1, false)}</span></th>`).join("")}</tr></thead><tbody>` +
    res.map((z, i) => `${z.art === "Aktienmarkt" && (i === 0 || res[i - 1].art !== "Aktienmarkt") ? `<tr><td colspan="4" class="note" style="padding-top:12px"><b>Vergleich mit dem Aktienmarkt</b> – lohnt sich die Aktie auch gegenüber einem Indexfonds?</td></tr>` : ""}
      <tr${z.art === "Buffett" ? ' class="diese"' : ""}><td><b>${z.art === "Buffett" ? "Buffett" : "Mindestrendite"} ${pct(z.r, 1, false)}</b><br><span class="note">${z.info} · Marge ab ${fmt(z.marge, 0)} %</span></td>${z.w.map(w => zelle(w, z.marge)).join("")}</tr>`).join("") + "</tbody>";
  document.getElementById("iw-kurs").innerHTML = K && K.fehlt ? `⚠ ${K.grund}` : kurs == null ? "Kein Kurs hinterlegt." :
    `Kurs heute: <b>${fmt(kurs, 2)} ${esc(D.waehrung)}</b>${K.umgerechnet ? ` (${K.text})` : ""} (${esc(MARKT.datum || "Datum unbekannt")}) · Marge = 1 − Kurs / innerer Wert${cashPS ? ` · Werte inkl. Nettocash ${fmt(cashPS, 2)} je Aktie` : ""}`;
  if (res.length) {
    const cb = basis(v => fmt(v, 0));
    cb.indexAxis = "y";
    cb.scales = { x: { ...cb.scales.y, ticks: { ...cb.scales.y.ticks } }, y: { ...cb.scales.x } };
    cb.plugins.tooltip.callbacks.label = c => Array.isArray(c.raw) ? ` ${fmt(c.raw[0], 2)} – ${fmt(c.raw[1], 2)} (Basis ${fmt(res[c.dataIndex].w[1].wert, 2)})` : ` Kurs ${fmt(kurs, 2)}`;
    zeichne("c-iw-band", { type: "bar", data: { labels: res.map(z => `${z.art === "Buffett" ? "Buffett" : "Markt"} ${pct(z.r, 1, false)}`), datasets: [
      { label: "Bandbreite innerer Wert (pessimistisch – optimistisch)", data: res.map(z => z.w[0].wert != null && z.w[2].wert != null ? [z.w[0].wert, z.w[2].wert] : null), backgroundColor: res.map(z => z.art === "Buffett" ? css("--s1") : css("--s-grau")), borderRadius: 4, maxBarThickness: 26 },
      ...(kurs ? [{ type: "line", label: "Kurs heute", data: res.map(() => null), borderColor: css("--s8") }] : [])
    ] }, options: cb, plugins: kurs ? [{ id: "kurslinie", afterDraw: ch => { const x = ch.scales.x.getPixelForValue(kurs), a = ch.chartArea, c = ch.ctx;
      c.save(); c.strokeStyle = css("--s8"); c.lineWidth = 2; c.setLineDash([5, 4]); c.beginPath(); c.moveTo(x, a.top); c.lineTo(x, a.bottom); c.stroke(); c.restore(); } }] : [] });
  }

  // --- Reverse DCF (mit dem Buffett-Satz)
  const rH = haupt ? haupt.r : null, g2B = haupt ? Math.min(sz.basis.g2, rH - 1) : null;
  let gImpl = null;
  if (kurs && oe0 > 0 && rH != null) {
    let lo = -30, hi = 60; const f = g => dcf(oe0, g, g2B, rH, A.jahre1, A.verlauf).wert + cashPS - kurs;
    if (f(lo) < 0 && f(hi) > 0) { for (let k = 0; k < 60; k++) { const m = (lo + hi) / 2; if (f(m) > 0) hi = m; else lo = m; } gImpl = (lo + hi) / 2; }
  }
  const vgl = [["bisher (" + basisName + ")", gHist], ["möglich aus ROIC × Reinvestition", gMoegl], ["Annahme Basis (Start)", sz.basis.g1]].filter(x => x[1] != null);
  let rTxt = "";
  if (gImpl != null) {
    const ref = Math.max(gHist ?? -99, gMoegl ?? -99);
    rTxt = gImpl <= Math.min(gHist ?? 99, gMoegl ?? 99) ? "✓ Der Markt erwartet weniger Wachstum, als das Unternehmen bisher geschafft hat und rechnerisch schaffen kann – günstige Ausgangslage."
      : ref > -99 && gImpl <= ref + 1 ? "! Der Kurs setzt ungefähr das bisherige bzw. mögliche Wachstum voraus – fair, aber ohne Puffer."
      : "▼ Der Kurs setzt mehr Wachstum voraus, als das Unternehmen bisher erreicht hat und mit seiner Kapitalrendite erreichen kann – der Markt ist sehr optimistisch.";
  }
  IW_RES.gImpl = gImpl; IW_RES.reverseTxt = rTxt;
  document.getElementById("iw-reverse").innerHTML = `<div class="chead"><div><h3>Was ist im Kurs schon eingepreist?</h3><div class="note">Umgekehrte Rechnung (Reverse DCF): Mit welchem Startwachstum (g1, ${A.verlauf === "abnehmend" ? "danach abnehmend" : "konstant"}) ist der heutige Kurs gerechtfertigt?</div></div></div>
    ${gImpl == null ? `<p class="note">${K && K.fehlt ? "Nicht berechnet: Kurs und Werte sind in verschiedenen Währungen und es fehlt ein Wechselkurs." : !rechnen ? "Keine Bewertung (kaum bewertbar)." : kurs ? "Nicht lösbar mit diesen Annahmen (z. B. negative " + basisName + ")." : "Braucht den heutigen Kurs."}</p>` :
    `<div class="calc" style="margin-bottom:10px"><div class="zeile">Eingepreistes Startwachstum<b>${pct(gImpl, 1)} p.a.</b><span style="font-size:12px;color:var(--text-3)">${A.jahre1} Jahre${A.verlauf === "abnehmend" ? ` abnehmend auf ${pct(g2B, 1, false)}` : `, danach ${pct(g2B, 1, false)}`}, abgezinst mit ${pct(rH, 1, false)}</span></div>
      ${vgl.map(([n, v]) => `<div class="zeile">${n}<b>${pct(v, 1)} p.a.</b></div>`).join("")}</div><p>${rTxt}</p>`}`;

  // --- Gegenproben
  const oeY = kurs && oe0 ? oe0 / kurs * 100 : null;
  const bvps = typeof bvpsReihe === "function" ? bvpsReihe() : null;
  const bvKl = typeof bvpsEinstufung === "function" ? bvpsEinstufung() : null;
  let bvL = null; if (bvps) for (let i = N - 1; i >= 0; i--) if (bvps.werte[i] != null) { bvL = bvps.werte[i]; break; }
  const ekw = R.eigenkapital ? R.eigenkapital.werte : [], niw = R.nettogewinn ? R.nettogewinn.werte : [];
  const roeW = [...Array(N).keys()].filter(i => i >= start && ekw[i] > 0 && niw[i] != null).map(i => niw[i] / ekw[i] * 100);
  const roe = roeW.length ? roeW.reduce((a, b) => a + b, 0) / roeW.length : null;
  const wBV = bvL != null && roe != null && rH ? bvL * roe / rH : null;
  document.getElementById("iw-gegen").innerHTML = `<div class="chead"><div><h3>Gegenproben</h3><div class="note">Andere Blickwinkel – stimmen sie grob mit dem Modell überein?</div></div></div>
    <div class="pruef-zeile"><b>${basisName}-Rendite vs. Anleihe</b><span>${oeY == null ? "braucht den Kurs (in Berichtswährung)" : `${pct(oeY, 1, false)} Rendite auf den Kurs (plus Wachstum) vs. ${A.anleihe != null ? pct(A.anleihe, 2, false) : "–"} Rendite der US-Staatsanleihe (ohne Wachstum). ${A.anleihe != null ? (oeY > A.anleihe ? "Die Aktie verzinst sich schon heute besser als die Anleihe – Buffetts «Aktie als Anleihe» mit wachsendem Kupon." : "Die Aktie verzinst sich heute schlechter als die Anleihe – das muss das Wachstum erst aufholen.") : ""}`}</span></div>
    <div class="pruef-zeile"><b>Buchwert × ROE / Abzinsung</b><span>${bvKl && bvKl.stufe === "wenig" ? `Hier nicht sinnvoll: Der Buchwert ist bei diesem Geschäft wenig aussagekräftig (${esc(bvKl.grund)}).` : wBV == null ? "braucht Buchwert, ROE und Abzinsung" : `${fmt(bvL, 2)} × ${pct(roe, 1, false)} / ${pct(rH, 1, false)} = <b>${fmt(wBV, 2)}</b> je Aktie (ohne Wachstum). ${haupt && haupt.w[0].wert != null ? (wBV < haupt.w[0].wert ? "Liegt unter der Bandbreite – das Modell rechnet mit Wachstum." : wBV > haupt.w[2].wert ? "Liegt über der Bandbreite – die Annahmen sind eher vorsichtig." : "Liegt in der Bandbreite des Modells.") : ""}`}</span></div>
    <div class="pruef-zeile"><b>Anteil der Endphase</b><span>${haupt && haupt.w[1].tvAnteil != null ? `${fmt(haupt.w[1].tvAnteil, 0)} % des Basiswerts stammen aus der Zeit nach Jahr ${A.jahre1}. Je höher, desto mehr hängt alles an der Annahme, dass das Geschäft sehr lange besteht.` : "–"}</span></div>`;

  // --- Sensitivität (Basis-Szenario)
  if (haupt && oe0 > 0) {
    const gs = [-4, -2, 0, 2, 4].map(d => +(sz.basis.g1 + d).toFixed(1)), rs = [-2, -1, 0, 1, 2].map(d => +(rH + d).toFixed(2)).filter(r => r > 0.5);
    document.getElementById("iw-sens").innerHTML = `<thead><tr><th>g1 \\ Abzinsung</th>${rs.map(r => `<th>${pct(r, 1, false)}</th>`).join("")}</tr></thead><tbody>` +
      gs.map(g => `<tr><td><b>${pct(g, 1, false)}</b></td>${rs.map(r => { const v = dcf(oe0, g, Math.min(sz.basis.g2, r - 1), r, A.jahre1, A.verlauf); if (!v) return "<td>–</td>";
        const w = v.wert + cashPS, m = margeV(w); const c = m == null ? "" : m >= mB ? "iw-gut" : m >= 0 ? "iw-mittel" : "iw-schlecht";
        return `<td class="${c}${g === sz.basis.g1 && r === rH ? " iw-mitte" : ""}">${fmt(w, 0)}</td>`; }).join("")}</tr>`).join("") + "</tbody>";
  } else document.getElementById("iw-sens").innerHTML = "";

  // --- Begründung des Agenten
  const sb = BW && BW.szenarien ? BW.szenarien : null;
  document.getElementById("iw-agent-karte").hidden = !BW;
  if (BW) document.getElementById("iw-agent").innerHTML =
    (BW.begruendung_allgemein ? `<p>${esc(BW.begruendung_allgemein)}</p>` : "") +
    (BW.normalisierung && BW.normalisierung.begruendung ? `<div class="pruef-zeile"><b>Startwert: ${esc(BW.normalisierung.startwert || "")}${BW.normalisierung.jahre ? ` (${BW.normalisierung.jahre} Jahre)` : ""}</b><span>${esc(BW.normalisierung.begruendung)}</span></div>` : "") +
    (sb ? SZN.map(([k, n]) => { const x = sb[{ pess: "pessimistisch", basis: "basis", opt: "optimistisch" }[k]]; return x ? `<div class="pruef-zeile"><b>${n}: g1 ${pct(x.g1, 1, false)}, g2 ${pct(x.g2, 1, false)}</b><span>${esc(x.begruendung || "")}</span></div>` : ""; }).join("") : "") +
    (BW.risiken && BW.risiken.length ? `<h4 style="margin:12px 0 6px;font-size:14px">Was die Annahmen zunichtemachen könnte</h4><ul>${BW.risiken.map(x => `<li>${esc(typeof x === "string" ? x : x.beschreibung)}</li>`).join("")}</ul>` : "") +
    `<p class="note">Stand ${esc(BW.stand || "–")} · Vorschläge des bewertungs-analyst – du kannst jede Annahme oben ändern.</p>`;
  document.getElementById("iw-hinweis").innerHTML = D.bewertung && D.bewertung.fehler
    ? `<div class="banner" style="margin-bottom:16px">Die Datei <code>daten/${esc(D.ticker)}_bewertung.json</code> ist fehlerhaft: ${esc(D.bewertung.fehler)}</div>`
    : !BW ? `<div class="banner" style="margin-bottom:16px">Die Annahmen sind automatische Vorschläge aus deinen Daten. Begründete Vorschläge, aktuellen Kurs, Wechselkurs und Anleihenrendite liefert in Claude Code: <code>Nutze den bewertungs-analyst für ${esc(D.ticker)}</code>.</div>` : "";
}

// ---------- Quartals- / Halbjahresansicht ----------
const QD = D.quartale;
const QKEY = "periodik-" + D.ticker;
const Q_TABS = ["uebersicht", "qualitaet", "preis", "vs", "liq"];   // Tabs mit Quartalsansicht
let PM = (() => { try { const v = localStorage.getItem(QKEY); return QD && (v === "Q" || v === "T") ? v : "J"; } catch (e) { return "J"; } })();

function qVorbereiten() {
  // Schalter im Kopf, Quartals-Bereiche und Hinweise in den Tabs
  const st = document.getElementById("periodik");
  if (!QD) { st.hidden = true; return; }
  st.hidden = false;
  st.querySelector('[data-pm="Q"]').textContent = QD.art === "H" ? "Halbjahre" : "Quartale";
  st.querySelectorAll("button").forEach(b => b.addEventListener("click", () => {
    PM = b.dataset.pm; try { localStorage.setItem(QKEY, PM); } catch (e) {}
    alles();
  }));
  for (const [id] of TABS) {
    const panel = document.getElementById("tab-" + id);
    if (Q_TABS.includes(id)) {
      panel.classList.add("q-faehig");
      const sek = document.createElement("section"); sek.className = "q-sek"; sek.id = "q-" + id;
      panel.prepend(sek);
    } else {
      const h = document.createElement("div"); h.className = "banner q-hinweis";
      h.innerHTML = `Dieser Bereich zeigt nur <b>Jahreszahlen</b> – Bilanzbereinigungen und Sondereffekte stehen nur im Jahresbericht vollständig zur Verfügung, ${QD.art === "H" ? "Halbjahres" : "Quartals"}werte wären unruhig und unvollständig.`;
      panel.prepend(h);
    }
  }
}

function quartale() {
  const an = QD && PM !== "J";
  document.body.classList.toggle("q-an", !!an);
  if (QD) document.querySelectorAll("#periodik button").forEach(b => b.setAttribute("aria-pressed", b.dataset.pm === PM));
  if (!an) return;
  const L = QD.L, N = QD.labels.length, T = PM === "T", H = QD.art === "H";
  const PER = H ? "Halbjahr" : "Quartal", VJ = H ? "Vorjahreshalbjahr" : "Vorjahresquartal";
  const start = n === 0 ? 0 : Math.max(0, N - n * L);
  const lab = QD.labels.slice(start);
  const roh = k => QD.reihen[k] || Array(N).fill(null);
  const ttm = a => a.map((_, i) => { if (i < L - 1) return null; const w = a.slice(i - L + 1, i + 1); return w.every(v => v != null) ? w.reduce((x, y) => x + y, 0) : null; });
  const fl = k => T ? ttm(roh(k)) : roh(k);              // Fluss: Quartal oder rollierend 12 Monate
  const be = k => roh(k);                                 // Bestand am Periodenende
  const vj = a => a.map((v, i) => i >= L ? a[i - L] : null);   // Wert ein Jahr vorher
  const wachs = a => a.map((v, i) => i >= L && v != null && a[i - L] != null && a[i - L] > 0 ? (v / a[i - L] - 1) * 100 : null);
  const q = (a, b) => a.map((v, i) => v != null && b[i] ? v / b[i] : null);
  const qp = (a, b) => q(a, b).map(v => v == null ? null : v * 100);
  const sl = a => a.slice(start).map(v => v == null || !isFinite(v) ? null : v);
  const absA = a => a.map(v => v == null ? null : Math.abs(v));
  const sum = (...xs) => xs[0].map((_, i) => xs.every(x => x[i] != null) ? xs.reduce((s, x) => s + x[i], 0) : null);
  const letzter = a => { for (let i = N - 1; i >= start; i--) if (a[i] != null && isFinite(a[i])) return i; return null; };
  const ab = QD.abgeleitet;
  const hinweisAbg = ab.some((x, i) => x && i >= start) ? ` · <b>*</b> = abgeleitet (Jahreszahl minus übrige ${H ? "Halbjahre" : "Quartale"})` : "";
  const modusTxt = T ? "rollierend 12 Monate (Summe der letzten " + L + " " + (H ? "Halbjahre" : "Quartale") + ")" : `je ${PER}, Wachstum gegenüber dem ${VJ}`;
  const kopfQ = (titel, txt) => `<div class="seg-head"><div><h2>${titel}</h2><p>${txt}</p></div></div>`;
  const karte = (id, titel, note, wide = false, h = null) => `<div class="card${wide ? " wide" : ""}"><div class="chead"><div><h3>${titel}</h3>${note ? `<div class="note">${note}</div>` : ""}</div></div>
    <div class="canvas"${h ? ` style="height:${h}px"` : ""}><canvas id="${id}"></canvas></div></div>`;
  const kpi = (titel, wert, sub, cls) => `<div class="card kpi"><div class="label">${titel}</div><div class="value">${wert}</div>${sub ? `<div class="hint ${cls || ""}">${sub}</div>` : ""}</div>`;
  const vergleich = (a, i) => { if (i == null || i < L || a[i - L] == null || !(a[i - L] > 0)) return ["", ""]; const g = (a[i] / a[i - L] - 1) * 100;
    return [`${pct(g)} vs. ${QD.labels[i - L]}`, g >= 0 ? "pos" : "neg"]; };
  const UM = fl("umsatz"), EB = fl("operatives_ergebnis"), NI = fl("nettogewinn"), OCF = fl("operativer_cashflow"), FCF = fl("free_cashflow");
  const GP = fl("bruttogewinn"), EPS = fl("eps_verwaessert"), DA = fl("d_und_a");
  const iL = letzter(UM) ?? letzter(NI);
  const perTxt = iL == null ? "" : `${T ? "12 Monate bis " : ""}${QD.labels[iL]}${ab[iL] ? " *" : ""}`;

  // ===== Übersicht =====
  {
    const ks = [["umsatz", "Umsatz", UM], ["operatives_ergebnis", "EBIT", EB], ["nettogewinn", "Nettogewinn", NI], ["free_cashflow", "Free Cashflow", FCF], ["eps_verwaessert", "Gewinn je Aktie", EPS]]
      .filter(([k]) => QD.reihen[k]);
    const kacheln = ks.map(([k, t, a]) => { const i = letzter(a); const [txt, c] = vergleich(a, i);
      return kpi(`${t} · ${i == null ? "" : QD.labels[i]}${T ? " (12 M)" : ""}`, i == null ? "–" : fmt(a[i], k === "eps_verwaessert" ? 2 : 0), txt, c); }).join("");
    const ebm = qp(EB, UM);
    document.getElementById("q-uebersicht").innerHTML = kopfQ(`${H ? "Halbjahres" : "Quartals"}zahlen`, `${modusTxt} · ${EINHEIT}${hinweisAbg}`) +
      `<section class="kpis">${kacheln}${kpi("EBIT-Marge · " + perTxt, iL == null ? "–" : pct(ebm[iL], 1, false), iL != null && iL >= L && ebm[iL - L] != null ? `${ebm[iL] - ebm[iL - L] >= 0 ? "+" : "−"}${fmt(Math.abs(ebm[iL] - ebm[iL - L]), 1)} Pp. vs. ${QD.labels[iL - L]}` : "", iL != null && iL >= L && ebm[iL] >= ebm[iL - L] ? "pos" : "neg")}</section>
      <div class="card callout" style="margin-bottom:16px"><span class="badge na">${T ? "12 MONATE" : "SAISONALITÄT"}</span><div><p>${T
        ? "Jeder Punkt ist die Summe der letzten 12 Monate. Das glättet saisonale Schwankungen und zeigt trotzdem bei jedem neuen Bericht den aktuellen Stand – ideal, um Trends zu erkennen."
        : `Viele Firmen haben starke und schwache ${H ? "Halbjahre" : "Quartale"}. Deshalb wird jedes ${PER} mit dem gleichen ${PER} des Vorjahres verglichen (helle Balken), nicht mit dem vorherigen ${PER}.`}</p></div></div>
      <div class="grid">${karte("c-q-umsatz", "Umsatz", T ? "rollierend 12 Monate" : `dunkel = ${PER}, hell = ${VJ}`)}${karte("c-q-ebit", "EBIT", T ? "rollierend 12 Monate" : `dunkel = ${PER}, hell = ${VJ}`)}
      ${karte("c-q-ni", "Nettogewinn", T ? "rollierend 12 Monate" : `dunkel = ${PER}, hell = ${VJ}`)}${karte("c-q-fcf", "Free Cashflow", T ? "rollierend 12 Monate" : `dunkel = ${PER}, hell = ${VJ}`)}
      ${karte("c-q-wachs", "Wachstum gegenüber dem Vorjahr", T ? "12 Monate gegenüber den 12 Monaten ein Jahr zuvor" : `jedes ${PER} gegenüber dem ${VJ}`)}${karte("c-q-margen", "Margen", T ? "auf Basis 12 Monate" : `je ${PER}`)}</div>
      <div class="card" style="margin-top:16px"><div class="chead"><div><h3>Alle ${H ? "Halbjahres" : "Quartals"}zahlen</h3><div class="note">${modusTxt} · ${EINHEIT}${hinweisAbg}</div></div></div>
      <div class="table-wrap"><table id="q-tab"></table></div></div>`;
    const bv = (id, a, f1, f2) => zeichne(id, { type: "bar", data: { labels: lab, datasets: T
      ? [{ ...linie("12 Monate", sl(a), f1), type: "line" }]
      : [balken(PER, sl(a), f1), { ...balken(VJ, sl(vj(a)), f2) }] }, options: basis(v => fmt(v)) });
    bv("c-q-umsatz", UM, css("--s1"), css("--s-grau")); bv("c-q-ebit", EB, css("--s2"), css("--s-grau"));
    bv("c-q-ni", NI, css("--s3"), css("--s-grau")); bv("c-q-fcf", FCF, css("--s4"), css("--s-grau"));
    zeichne("c-q-wachs", { type: "line", data: { labels: lab, datasets: [linie("Umsatz", sl(wachs(UM)), css("--s1")), linie("EBIT", sl(wachs(EB)), css("--s2")), linie("Nettogewinn", sl(wachs(NI)), css("--s3"))] }, options: basis(v => pct(v, 0)) });
    zeichne("c-q-margen", { type: "line", data: { labels: lab, datasets: [
      ...(QD.reihen.bruttogewinn ? [linie("Bruttomarge", sl(qp(GP, UM)), css("--s1"))] : []), linie("EBIT-Marge", sl(ebm), css("--s2")),
      linie("Nettomarge", sl(qp(NI, UM)), css("--s3")), linie("FCF-Marge", sl(qp(FCF, UM)), css("--s4"))] }, options: basis(v => pct(v, 0, false)) });
    const zeilen = [["umsatz", "Umsatz"], ["bruttogewinn", "Bruttogewinn"], ["operatives_ergebnis", "EBIT"], ["nettogewinn", "Nettogewinn"], ["eps_verwaessert", "Gewinn je Aktie"],
      ["operativer_cashflow", "Operativer Cashflow"], ["capex", "Capex"], ["free_cashflow", "Free Cashflow"], ["d_und_a", "Abschreibungen (D&A)"],
      ["fluessige_mittel", "Flüssige Mittel*B"], ["finanzschulden_kurz", "Finanzschulden kurzfristig*B"], ["finanzschulden_lang", "Finanzschulden langfristig*B"], ["eigenkapital", "Eigenkapital*B"]]
      .filter(([k]) => QD.reihen[k]);
    document.getElementById("q-tab").innerHTML = `<thead><tr><th>Kennzahl</th>${lab.map((l, j) => `<th>${l}${ab[start + j] ? " *" : ""}</th>`).join("")}</tr></thead><tbody>` +
      zeilen.map(([k, t]) => { const best = t.endsWith("*B"); const a = best ? be(k) : fl(k);
        return `<tr><td>${t.replace("*B", "")}${best ? ' <span class="note">(Stand)</span>' : ""}</td>${sl(a).map(v => `<td>${fmt(v, k === "eps_verwaessert" ? 2 : 0)}</td>`).join("")}</tr>`; }).join("") +
      `</tbody>` + `<tfoot><tr><td class="note">Quelle</td>${lab.map((_, j) => `<td class="note">${esc(ab[start + j] || QD.quellen[start + j] || "")}</td>`).join("")}</tr></tfoot>`;
  }

  // ===== Gewinnqualität =====
  {
    const ok = QD.reihen.free_cashflow && QD.reihen.nettogewinn;
    const ratio = q(FCF, NI).map(v => v == null ? null : v * 100);
    const i = letzter(ratio);
    document.getElementById("q-qualitaet").innerHTML = kopfQ(`Gewinnqualität – ${H ? "Halbjahre" : "Quartale"}`, `Free Cashflow vs. Nettogewinn · ${modusTxt}`) + (!ok ? '<p class="note">Free Cashflow oder Nettogewinn fehlen in den Quartalsdaten.</p>' :
      `<div class="card callout" style="margin-bottom:16px"><span class="badge ${i == null ? "na" : ratio[i] >= 80 && ratio[i] <= 120 ? "good" : ratio[i] < 50 ? "bad" : "warn"}">FCF / NETTOGEWINN ${i == null ? "–" : fmt(ratio[i], 0) + " %"}</span><div>
        <h3>${i == null ? "" : QD.labels[i] + (T ? " (12 Monate)" : "")}</h3><p>${T ? "Über 12 Monate sollte der Free Cashflow nahe am Nettogewinn liegen (80–120 %)." :
        `Einzelne ${H ? "Halbjahre" : "Quartale"} schwanken stark, weil Lager, Forderungen und Steuerzahlungen saisonal sind. Für ein Urteil die Ansicht <b>12 Monate</b> wählen.`}</p></div></div>
      <div class="grid">${karte("c-q-fcfni", "Free Cashflow und Nettogewinn", T ? "rollierend 12 Monate" : `je ${PER}`, true)}</div>`);
    if (ok) zeichne("c-q-fcfni", { type: "bar", data: { labels: lab, datasets: [balken("Nettogewinn", sl(NI), css("--s1")), balken("Free Cashflow", sl(FCF), css("--s3")),
      { ...linie("Operativer Cashflow", sl(OCF), css("--s2")), type: "line" }] }, options: basis(v => fmt(v)) });
  }

  // ===== Preissetzungsmacht =====
  {
    const gm = qp(GP, UM), em = qp(EB, UM);
    const dgm = gm.map((v, i) => i >= L && v != null && gm[i - L] != null ? v - gm[i - L] : null);
    const dem = em.map((v, i) => i >= L && v != null && em[i - L] != null ? v - em[i - L] : null);
    const i = letzter(dgm.some(v => v != null) ? dgm : dem);
    document.getElementById("q-preis").innerHTML = kopfQ(`Preissetzungsmacht – ${H ? "Halbjahre" : "Quartale"}`, `Margen und ihre Veränderung zum Vorjahr · ${modusTxt}`) +
      `<div class="card callout" style="margin-bottom:16px"><span class="badge na">FRÜHWARNUNG</span><div><p>Sinkt die Bruttomarge mehrere ${H ? "Halbjahre" : "Quartale"} hintereinander gegenüber dem Vorjahr, kann das Unternehmen gestiegene Kosten nicht mehr weitergeben – ein frühes Zeichen schwindender Preissetzungsmacht.
        ${i == null ? "" : `Zuletzt (${QD.labels[i]}): ${dgm[i] != null ? `Bruttomarge ${dgm[i] >= 0 ? "+" : "−"}${fmt(Math.abs(dgm[i]), 1)} Pp.` : ""}${dem[i] != null ? `, EBIT-Marge ${dem[i] >= 0 ? "+" : "−"}${fmt(Math.abs(dem[i]), 1)} Pp.` : ""} gegenüber dem Vorjahr.`}</p></div></div>
      <div class="grid">${karte("c-q-pm", "Brutto- und EBIT-Marge", T ? "12 Monate" : `je ${PER}`)}${karte("c-q-pmd", "Veränderung zum Vorjahr", "in Prozentpunkten")}</div>`;
    zeichne("c-q-pm", { type: "line", data: { labels: lab, datasets: [...(QD.reihen.bruttogewinn ? [linie("Bruttomarge", sl(gm), css("--s1"))] : []), linie("EBIT-Marge", sl(em), css("--s2"))] }, options: basis(v => pct(v, 0, false)) });
    zeichne("c-q-pmd", { type: "bar", data: { labels: lab, datasets: [...(QD.reihen.bruttogewinn ? [balken("Bruttomarge", sl(dgm), sl(dgm).map(v => v != null && v < 0 ? css("--s8") : css("--s1")))] : []),
      balken("EBIT-Marge", sl(dem), sl(dem).map(v => v != null && v < 0 ? css("--s8") : css("--s2")))] }, options: basis(v => fmt(v, 1) + " Pp.") });
  }

  // ===== Verschuldung (Bestände am Periodenende, Ertragsgrössen immer 12 Monate) =====
  {
    const B = sum(absA(be("finanzschulden_kurz")), absA(be("finanzschulden_lang")));
    const C = be("fluessige_mittel").map((v, i) => v == null ? null : Math.abs(v) + Math.abs(be("kurzfristige_finanzanlagen")[i] || 0));
    const ND = sum(B, C.map(v => v == null ? null : -v));
    const EB12 = ttm(roh("operatives_ergebnis")), DA12 = ttm(roh("d_und_a")), Z12 = ttm(absA(roh("zinsaufwand")));
    const EBITDA = sum(EB12, DA12);
    const NDE = ND.map((v, i) => v == null || EBITDA[i] == null ? null : v < 0 ? (EBITDA[i] > 0 ? v / EBITDA[i] : null) : EBITDA[i] > 0 ? v / EBITDA[i] : null);
    const ICR = q(EB12, Z12), DE = q(B, be("eigenkapital"));
    const ok = B.some(v => v != null) || ICR.some(v => v != null);
    const i1 = letzter(ND), i2 = letzter(NDE), i3 = letzter(ICR), i4 = letzter(DE);
    document.getElementById("q-vs").innerHTML = kopfQ(`Verschuldung – ${H ? "Halbjahre" : "Quartale"}`, `Schulden und Cash am Ende jedes ${H ? "Halbjahres" : "Quartals"}; EBIT, EBITDA und Zinsen immer über 12 Monate (sonst wären die Verhältnisse saisonal verzerrt). Ohne Leasing und Hybridkapital – Details im Jahresmodus.`) +
      (!ok ? '<p class="note">Schulden, Cash oder Zinsen fehlen in den Quartalsdaten.</p>' :
      `<section class="kpis">${kpi("Nettoschulden · " + (i1 == null ? "" : QD.labels[i1]), i1 == null ? "–" : ND[i1] < 0 ? "Nettocash " + fmt(-ND[i1]) : fmt(ND[i1]), i1 != null && i1 >= L && ND[i1 - L] != null ? `${ND[i1] - ND[i1 - L] >= 0 ? "+" : "−"}${fmt(Math.abs(ND[i1] - ND[i1 - L]))} vs. ${QD.labels[i1 - L]}` : "", i1 != null && i1 >= L && ND[i1] <= ND[i1 - L] ? "pos" : "neg")}
        ${kpi("Nettoschulden / EBITDA (12 M)", i2 == null ? "–" : NDE[i2] < 0 ? "Nettocash" : fmt(NDE[i2], 2) + "×", i2 == null ? "" : ndStufe(NDE[i2], brancheTyp())[1])}
        ${kpi("Zinsdeckung EBIT (12 M)", i3 == null ? "–" : fmt(ICR[i3], 1) + "×", i3 == null ? "" : icrStufe(ICR[i3])[1])}
        ${kpi("Debt to Equity", i4 == null ? "–" : fmt(DE[i4], 2), i4 == null ? "" : deStufe(DE[i4])[1])}</section>
      <div class="grid">${karte("c-q-nd", "Schulden, Cash und Nettoschulden", "am Periodenende")}${karte("c-q-grade", "Verschuldungsgrade", "Nettoschulden/EBITDA (12 M) und Debt to Equity")}
      ${karte("c-q-icr", "Zinsdeckung (12 Monate)", "EBIT / Zinsaufwand der letzten 12 Monate · ≥ 8 sehr gut · 3–5 prüfen · < 1 gefährlich", true)}</div>`);
    if (ok) {
      zeichne("c-q-nd", { type: "bar", data: { labels: lab, datasets: [balken("Verzinsliche Schulden", sl(B), css("--s8")), balken("Flüssige Mittel", sl(C), css("--s3")), { ...linie("Nettoschulden", sl(ND), css("--s1")), type: "line" }] }, options: basis(v => fmt(v)) });
      zeichne("c-q-grade", { type: "line", data: { labels: lab, datasets: [linie("Nettoschulden / EBITDA", sl(NDE), css("--s1")), linie("Debt to Equity", sl(DE), css("--s4"))] }, options: basis(v => fmt(v, 1) + "×") });
      zeichne("c-q-icr", { type: "line", data: { labels: lab, datasets: [linie("EBIT / Zinsaufwand (12 M)", sl(ICR), css("--s1"))] }, options: basis(v => fmt(v, 0) + "×") });
    }
  }

  // ===== Liquidität =====
  {
    const C = be("fluessige_mittel").map((v, i) => v == null ? null : Math.abs(v) + Math.abs(be("kurzfristige_finanzanlagen")[i] || 0));
    const KV = be("kurzfristige_verbindlichkeiten"), UV = be("umlaufvermoegen"), VR = be("vorraete");
    const CR = q(C, KV), CUR = q(UV, KV), QR = q(sum(UV, absA(VR).map(v => v == null ? 0 : -v)), KV), CFSK = q(C, absA(be("finanzschulden_kurz")));
    const OCFNI = q(ttm(roh("operativer_cashflow")), ttm(roh("nettogewinn")));
    const ok = KV.some(v => v != null) || OCFNI.some(v => v != null);
    const z = (t, a, d, st) => { const i = letzter(a); return kpi(`${t}${i == null ? "" : " · " + QD.labels[i]}`, i == null ? "–" : fmt(a[i], d) + (d === 2 ? "" : "×"), i == null ? "" : st(a[i])); };
    document.getElementById("q-liq").innerHTML = kopfQ(`Liquidität – ${H ? "Halbjahre" : "Quartale"}`, `Bilanzwerte am Ende jedes ${H ? "Halbjahres" : "Quartals"}; OCF / Nettogewinn immer über 12 Monate.`) +
      (!ok ? '<p class="note">Umlaufvermögen, kurzfristige Verbindlichkeiten oder Cashflows fehlen in den Quartalsdaten.</p>' :
      `<section class="kpis">${z("Cash Ratio", CR, 2, v => v >= 0.5 ? "gut" : v >= 0.2 ? "normal" : "knapp")}${z("Current Ratio", CUR, 2, v => v >= 1.5 ? "gut" : v >= 1 ? "ausreichend" : "unter 1")}
        ${z("Quick Ratio", QR, 2, v => v >= 1 ? "gut" : v >= 0.7 ? "ausreichend" : "lagerabhängig")}${z("Cash / kurzfr. Finanzschulden", CFSK, 2, v => v >= 1 ? "gedeckt" : "teilweise gedeckt")}
        ${z("OCF / Nettogewinn (12 M)", OCFNI, 2, v => v < 0.8 ? "Warnung" : v < 1 ? "schwach" : v <= 1.2 ? "gut" : "sehr gut")}</section>
      <div class="grid">${karte("c-q-liq", "Liquiditätsgrade", "am Periodenende")}${karte("c-q-ocfni", "OCF / Nettogewinn (12 Monate)", "< 0.8 Warnung · 1–1.2 gut · > 1.2 sehr gut")}</div>`);
    if (ok) {
      zeichne("c-q-liq", { type: "line", data: { labels: lab, datasets: [linie("Current Ratio", sl(CUR), css("--s1")), linie("Quick Ratio", sl(QR), css("--s2")), linie("Cash Ratio", sl(CR), css("--s3")), linie("Cash / kurzfr. Finanzschulden", sl(CFSK), css("--s4"))] }, options: basis(v => fmt(v, 1) + "×") });
      zeichne("c-q-ocfni", { type: "bar", data: { labels: lab, datasets: [balken("OCF / Nettogewinn", sl(OCFNI), sl(OCFNI).map(v => v != null && v < 0.8 ? css("--s8") : v != null && v < 1 ? css("--warn") : css("--s1")))] }, options: basis(v => fmt(v, 1) + "×") });
    }
  }
}

// ---------- Buffett-Check: die vier Fragen + Circle of Competence ----------
const COC_FRAGEN = [
  ["Wie verdient die Firma Geld?", "In zwei Sätzen, so dass es ein Kind versteht: Was wird verkauft, an wen, und womit wird verdient?"],
  ["Wer kauft – und warum gerade bei dieser Firma?", "Was hätte der Kunde, wenn er zur Konkurrenz ginge? Was macht diese Firma besser oder unersetzlich?"],
  ["Was passiert bei 10 % höheren Preisen?", "Bleiben die Kunden? Warum (Wechselkosten, Marke, fehlende Alternativen) – oder warum nicht?"],
  ["Verkauft die Firma in 10 Jahren noch im Wesentlichen dasselbe?", "Warum bist du dir sicher? Was müsste dafür gleich bleiben?"],
  ["Was könnte das Geschäft zerstören?", "Technologie, neue Konkurrenz, Regulierung, Ersatzprodukte – was ist die grösste Gefahr?"],
  ["Woran würdest du merken, dass du dich geirrt hast?", "Welche Zahl oder Entwicklung wäre ein Warnsignal (z. B. sinkende Bruttomarge, Kundenverluste)?"],
  ["Würdest du die Aktie behalten, wenn die Börse 10 Jahre geschlossen wäre?", "Buffett: «Kaufe nur, was du gerne hältst, wenn die Börse 10 Jahre schliesst.» Warum ja oder nein?"],
  ["Welches sind die drei wichtigsten Zahlen dieses Geschäfts – und warum?", "Z. B. Bruttomarge, wiederkehrende Umsätze, Auslastung, Kundenzahl – was treibt den Gewinn?"],
];
const KD = D.kompetenz && !D.kompetenz.fehler ? D.kompetenz : null;
const COCKEY = "coc-" + D.ticker;
let COC = (() => {
  try { const x = JSON.parse(localStorage.getItem(COCKEY) || "null"); if (x) return x; } catch (e) {}
  const a = KD && Array.isArray(KD.antworten) ? KD.antworten : [];
  return { antworten: COC_FRAGEN.map((_, i) => a[i] || ""), versteht: false };
})();
const speichereCoc = () => { try { localStorage.setItem(COCKEY, JSON.stringify(COC)); } catch (e) {} };

function buffettCheck() {
  const sek = document.getElementById("buffett");
  sek.hidden = false;
  const { start } = bereich();
  const t = brancheTyp();
  const st = { ja: ["good", "✓ JA"], teilweise: ["warn", "½ TEILWEISE"], nein: ["bad", "✗ NEIN"], offen: ["na", "– OFFEN"] };
  const zeile = (ok, titel, text) => `<div class="pruef-zeile ${ok === 1 ? "ja" : ""}"><b>${ok == null ? "–" : ok === 1 ? "✓" : ok === 0.5 ? "½" : "✗"} ${titel}</b><span>${text}</span></div>`;
  const link = (id, n) => `<button class="btn bc-link" onclick="zeigeTab('${id}', true)">→ ${n}</button>`;

  // 1. Verstehe ich das Geschäft?
  const beantwortet = COC.antworten.filter(a => String(a || "").trim().length >= 20).length;
  const fbG = KD ? String(KD.gesamt || "").toLowerCase() : null;
  let s1 = "offen";
  if (COC.versteht) s1 = fbG === "nicht_verstanden" || beantwortet < 6 ? "teilweise" : "ja";
  else if (beantwortet === COC_FRAGEN.length && fbG === "verstanden") s1 = "teilweise";
  const ev1 = [
    zeile(beantwortet === COC_FRAGEN.length ? 1 : beantwortet >= 4 ? 0.5 : 0, `${beantwortet} von ${COC_FRAGEN.length} Fragen beantwortet`, "Antworten unten im Abschnitt «Circle of Competence»."),
    zeile(fbG == null ? null : fbG === "verstanden" ? 1 : fbG === "teilweise" ? 0.5 : 0, "Prüfung durch den Agenten",
      fbG == null ? "Noch nicht geprüft – Antworten kopieren und in Claude Code prüfen lassen." : `${esc(KD.fazit || fbG)} (${esc(KD.stand || "")})`),
    zeile(COC.versteht ? 1 : null, "Deine Entscheidung", COC.versteht ? "Du hast bestätigt: Ich verstehe dieses Geschäft." : "Noch nicht bestätigt."),
  ];

  // 2. Gute langfristige Aussichten?
  const moat = typeof GM !== "undefined" && GM && GM.moat ? String(GM.moat.gesamt || "").toLowerCase() : null;
  const roW = typeof ROR !== "undefined" && ROR ? ROR.roic.slice(start).filter(v => v != null) : [];
  const roic = roW.length ? roW.reduce((a, b) => a + b, 0) / roW.length : null;
  const hoch = typeof GM !== "undefined" && GM && GM.risiken ? GM.risiken.filter(r => String(r.stufe).toLowerCase() === "hoch").length : null;
  const U = R.umsatz ? R.umsatz.werte.slice(start) : [];
  const yU = U.map((v, i) => i && v != null && U[i - 1] ? v / U[i - 1] - 1 : null).filter(v => v != null);
  const rueck = yU.length ? yU.filter(v => v < 0).length : null;
  const k2 = [
    ["Wettbewerbsvorteil (Moat)", moat == null ? null : moat === "breit" ? 1 : moat === "schmal" ? 0.5 : 0, moat == null ? "geschaeftsmodell-analyst fehlt" : "Moat " + moat, "gmod"],
    ["Hohe Kapitalrendite (Ø ROIC)", roic == null ? null : roic >= 15 ? 1 : roic >= 10 ? 0.5 : 0, roic == null ? "roic-analyst fehlt" : `${pct(roic, 1, false)} – Buffett sucht dauerhaft hohe Renditen ohne Schuldenhebel`, "roic"],
    ["Preissetzungsmacht", typeof PREIS_RES === "undefined" || !PREIS_RES ? null : PREIS_RES.cls === "good" ? 1 : PREIS_RES.cls === "bad" ? 0 : 0.5, typeof PREIS_RES === "undefined" || !PREIS_RES ? "keine Daten" : PREIS_RES.kurz, "preis"],
    ["Geringes Disruptionsrisiko", hoch == null ? null : hoch === 0 ? 1 : hoch === 1 ? 0.5 : 0, hoch == null ? "geschaeftsmodell-analyst fehlt" : `${hoch} Risiko/Risiken als «hoch» eingestuft`, "gmod"],
    ["Beständige Geschichte", rueck == null ? null : rueck <= 1 ? 1 : rueck <= 3 ? 0.5 : 0, rueck == null ? "–" : `${rueck} von ${yU.length} Jahren mit Umsatzrückgang`, "uebersicht"],
  ];
  const b2 = k2.filter(k => k[1] != null), gut2 = b2.filter(k => k[1] === 1).length, schl2 = b2.filter(k => k[1] === 0).length;
  const s2 = b2.length < 2 ? "offen" : schl2 >= 2 ? "nein" : gut2 >= 3 && schl2 === 0 ? "ja" : "teilweise";

  // 3. Ehrliches, fähiges Management?
  const mR = typeof MGMT_RES !== "undefined" && MGMT_RES && MGMT_RES.score != null ? MGMT_RES : null;
  const dl = typeof ER_RES !== "undefined" && ER_RES && ER_RES.dollar != null ? ER_RES.dollar : null;
  let s3 = !mR ? (dl == null ? "offen" : dl >= 1 ? "teilweise" : "nein") : mR.cls === "good" ? "ja" : mR.cls === "warn" ? "teilweise" : "nein";
  if (mR && dl != null && dl < 0.5) s3 = s3 === "ja" ? "teilweise" : "nein";
  const k3 = [
    ["Management-Prüfliste", mR ? (mR.cls === "good" ? 1 : mR.cls === "warn" ? 0.5 : 0) : null, mR ? mR.lab.replace(/^[✓▼!]\s*/, "") : "management-analyst fehlt (/management " + esc(D.ticker) + ")", "mgmt"],
    ["Ein-Dollar-Test (Kapitalallokation)", dl == null ? null : dl >= 1 ? 1 : dl >= 0.5 ? 0.5 : 0, dl == null ? "braucht historische Kurse und Dividenden" : `${fmt(dl, 2)} Börsenwert je einbehaltenem ${D.waehrung === "USD" ? "Dollar" : D.waehrung === "EUR" ? "Euro" : "Franken"}`, "qualitaet"],
  ];

  // 4. Vernünftiger Preis?
  const iw = typeof IW_RES !== "undefined" && IW_RES ? IW_RES : null;
  const s4 = !iw || !iw.rechnen || iw.cls === "na" ? "offen" : iw.cls === "good" ? "ja" : iw.cls === "warn" ? "teilweise" : "nein";
  const k4 = [
    ["Sicherheitsmarge", !iw || iw.marge == null ? null : iw.marge >= iw.verlangt ? 1 : iw.marge >= 0 ? 0.5 : 0,
      !iw ? "Tab Innerer Wert" : !iw.rechnen ? "keine Bewertung (kaum bewertbar)" : iw.marge == null ? iw.lab : `${fmt(iw.marge, 0)} % (verlangt ${fmt(iw.verlangt, 0)} %)`, "iw"],
    ["Eingepreistes Wachstum (Reverse DCF)", !iw || iw.gImpl == null ? null : /^✓/.test(iw.reverseTxt) ? 1 : /^!/.test(iw.reverseTxt) ? 0.5 : 0,
      !iw || iw.gImpl == null ? "–" : `${pct(iw.gImpl, 1)} p.a. ${iw.reverseTxt.replace(/^[✓!▼]\s*/, "– ")}`, "iw"],
  ];

  // K.o.: Finanzkraft
  const vs = typeof VS_URTEIL !== "undefined" ? VS_URTEIL : null, lq = typeof LIQ_URTEIL !== "undefined" ? LIQ_URTEIL : null;
  const ko = (vs && vs.cls === "bad") || (lq && lq.cls === "bad");
  const finanzWarn = (vs && vs.cls === "warn") || (lq && lq.cls === "warn");

  // Gesamturteil
  const S = [s1, s2, s3, s4];
  const namen = ["Verständnis", "langfristige Aussichten", "Management", "Preis"];
  let cls, lab, satz;
  if (istFinanzTyp(t)) [cls, lab, satz] = ["na", "NICHT ANWENDBAR", "Banken und Versicherungen brauchen eigene Kennzahlen (siehe Übersicht)."];
  else if (ko) [cls, lab, satz] = ["bad", "▼ K.O.: FINANZIERUNG RISKANT", `Buffett meidet Firmen, die in einer Krise von Banken abhängig werden könnten: ${[vs && vs.cls === "bad" ? "Verschuldung" : "", lq && lq.cls === "bad" ? "Liquidität" : ""].filter(Boolean).join(" und ")} im kritischen Bereich.`];
  else if (S.includes("nein")) [cls, lab, satz] = ["bad", "▼ NICHT BUFFETT-TAUGLICH", `Bei Buffett genügt ein einziges Nein: ${S.map((x, i) => x === "nein" ? namen[i] : null).filter(Boolean).join(", ")}.`];
  else if (S.every(x => x === "ja")) [cls, lab, satz] = ["good", "✓ ALLE VIER FRAGEN MIT JA", "Ein verständliches Geschäft mit guten Aussichten, vertrauenswürdigem Management und einem vernünftigen Preis. Jetzt zählt nur noch deine eigene Überzeugung."];
  else [cls, lab, satz] = ["warn", "! NOCH NICHT ENTSCHIEDEN", `Offen oder nur teilweise erfüllt: ${S.map((x, i) => x !== "ja" ? namen[i] : null).filter(Boolean).join(", ")}.`];
  if (finanzWarn && !ko) satz += " Finanzkraft: einzelne Punkte genauer prüfen (Tabs Verschuldung/Liquidität).";
  BUFFETT_RES = { cls, lab, S };
  document.getElementById("bc-urteil").innerHTML = `<span class="badge ${cls}">${lab}</span><div><h3>Würde Buffett diese Aktie kaufen?</h3><p>${satz}</p></div>`;

  const karte = (nr, titel, frage, s, ev, links) => `<div class="card bc-frage"><div class="chead"><div><h3>${nr}. ${titel}</h3><div class="note">${frage}</div></div>
    <span class="badge ${st[s][0]}">${st[s][1]}</span></div>${ev}<div style="margin-top:8px">${links}</div></div>`;
  document.getElementById("bc-fragen").innerHTML =
    karte(1, "Verstehe ich das Geschäft?", "Nicht wie es hergestellt wird, sondern wie es Geld verdient und ob das in 10 Jahren noch so ist.", s1, ev1.join(""), `<button class="btn bc-link" onclick="document.getElementById('bc-coc').scrollIntoView({behavior:'smooth'})">→ Zu den Fragen</button>`) +
    karte(2, "Gute langfristige Aussichten?", "Dauerhafter Wettbewerbsvorteil, hohe Kapitalrendite, Preissetzungsmacht.", s2, k2.map(k => zeile(k[1], k[0], esc(k[2]))).join(""), link("gmod", "Geschäftsmodell") + link("roic", "ROIC") + link("preis", "Preissetzungsmacht")) +
    karte(3, "Ehrliches und fähiges Management?", "Hält es Versprechen, legt es das Geld der Aktionäre gut an?", s3, k3.map(k => zeile(k[1], k[0], esc(k[2]))).join(""), link("mgmt", "Management") + link("qualitaet", "Ein-Dollar-Test")) +
    karte(4, "Vernünftiger Preis?", "Genug Sicherheitsmarge zum inneren Wert?", s4, k4.map(k => zeile(k[1], k[0], esc(k[2]))).join(""), link("iw", "Innerer Wert"));
  document.getElementById("bc-finanz").innerHTML = `<span class="badge ${ko ? "bad" : finanzWarn ? "warn" : vs || lq ? "good" : "na"}">${ko ? "K.O." : finanzWarn ? "PRÜFEN" : vs || lq ? "SOLIDE" : "OFFEN"}</span>
    <div><h3>Finanzkraft (K.o.-Kriterium)</h3><p>Verschuldung: ${vs ? vs.lab : "keine Daten"} · Liquidität: ${lq ? lq.lab : "keine Daten"}. Buffett: «Wir wollen nie auf die Güte von Fremden angewiesen sein.» ${link("vs", "Verschuldung")} ${link("liq", "Liquidität")}</p></div>`;

  // Circle of Competence
  const fb = KD && Array.isArray(KD.fragen) ? KD.fragen : [];
  const fbB = b => ({ gut: ["good", "✓ gut"], luecke: ["warn", "! Lücke"], widerspruch: ["bad", "✗ Widerspruch"] })[String(b || "").toLowerCase()] || null;
  document.getElementById("bc-coc").innerHTML = `<div class="chead"><div><h3>Circle of Competence – verstehe ich dieses Geschäft?</h3>
      <div class="note">Beantworte die Fragen mit eigenen Worten. Es geht nicht um Technik oder Herstellung, sondern darum, wie die Firma Geld verdient und ob das so bleibt. Deine Antworten bleiben in diesem Browser gespeichert.</div></div></div>
    ${COC_FRAGEN.map(([f, h], i) => { const r = fb.find(x => +x.nr === i + 1); const b = r ? fbB(r.bewertung) : null;
      return `<div class="bc-coc-frage"><label for="coc-${i}"><b>${i + 1}. ${f}</b><span class="note">${h}</span></label>
        <textarea id="coc-${i}" rows="3">${esc(COC.antworten[i] || "")}</textarea>
        ${r ? `<div class="bc-fb">${b ? `<span class="badge ${b[0]}">${b[1]}</span>` : ""} ${esc(r.kommentar || "")}${r.quelle ? ` <span class="gm-quelle">${esc(r.quelle)}</span>` : ""}</div>` : ""}</div>`; }).join("")}
    ${KD && KD.fehlende_punkte && KD.fehlende_punkte.length ? `<div class="callout" style="margin:12px 0"><span class="badge warn">WAS NOCH FEHLT</span><div><ul>${KD.fehlende_punkte.map(x => `<li>${esc(x)}</li>`).join("")}</ul></div></div>` : ""}
    <div class="bc-aktionen">
      <button class="btn" id="coc-export">Für Claude Code kopieren</button>
      <label class="steuer-ctl"><input type="checkbox" id="coc-versteht" ${COC.versteht ? "checked" : ""}> <b>Ich verstehe dieses Geschäft</b> – ich kann erklären, wie es Geld verdient, und bin mir einigermassen sicher, wie es in 10 Jahren aussieht.</label>
    </div>
    <textarea class="export" id="coc-export-text" hidden readonly></textarea>
    <p class="note">Ablauf: Antworten schreiben → «Für Claude Code kopieren» → in Claude Code einfügen. Der Agent kompetenz-pruefer vergleicht deine Antworten mit den Berichten und schreibt eine Rückmeldung; danach das Dashboard neu erzeugen. Die Entscheidung mit dem Häkchen triffst du selbst.</p>`;
  COC_FRAGEN.forEach((_, i) => { document.getElementById("coc-" + i).oninput = e => { COC.antworten[i] = e.target.value; speichereCoc(); }; });
  document.getElementById("coc-versteht").onchange = e => { COC.versteht = e.target.checked; speichereCoc(); buffettCheck(); };
  document.getElementById("coc-export").onclick = () => {
    const txt = [`Nutze den kompetenz-pruefer für ${D.ticker} und prüfe meine Circle-of-Competence-Antworten.`, "",
      ...COC_FRAGEN.flatMap(([f], i) => [`Frage ${i + 1}: ${f}`, `Meine Antwort: ${String(COC.antworten[i] || "").trim() || "(keine Antwort)"}`, ""])].join("\n");
    const feld = document.getElementById("coc-export-text"); feld.value = txt; feld.hidden = false; feld.select();
    const knopf = document.getElementById("coc-export");
    const ok = () => { knopf.textContent = "✓ Kopiert"; setTimeout(() => knopf.textContent = "Für Claude Code kopieren", 2000); };
    try { navigator.clipboard.writeText(txt).then(ok, () => { document.execCommand("copy"); ok(); }); }
    catch (e) { try { document.execCommand("copy"); ok(); } catch (e2) {} }
  };
}
let BUFFETT_RES = null;

function alles() { kopf(); kpis(); urteil(); kennzahlChart(); gmChart(); fcfVsNi(); yoyChart(); margenChart(); indexChart(); qualitaetChart(); tabelle(); roic(); epsRoe(); verschuldung(); liquiditaet(); buchwert(); roiic(); kapitalbedarf(); preis(); management(); kapital(); konkurrenz(); owner(); roeBereinigt(); innererWert(); segmente(); geschaeftsmodell(); branchenHinweis(); buffettCheck(); quartale(); tabsSichtbarkeit(); }

// ---------- Bedienung ----------
const sel = document.getElementById("kennzahl");
sel.innerHTML = Object.entries(R).map(([k, r]) => `<option value="${k}">${r.name}</option>`).join("");
sel.addEventListener("change", kennzahlChart);

document.querySelectorAll("#zeitraum button").forEach(b => {
  const moeglich = +b.dataset.n === 0 || +b.dataset.n < D.jahre.length;
  b.disabled = !moeglich; if (!moeglich) b.style.opacity = .4;
  b.addEventListener("click", () => {
    n = +b.dataset.n;
    document.querySelectorAll("#zeitraum button").forEach(x => x.setAttribute("aria-pressed", x === b));
    alles();
  });
});

document.getElementById("thema").addEventListener("click", () => {
  const root = document.documentElement;
  const dunkel = root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  root.dataset.theme = dunkel ? "light" : "dark";
  alles();
});
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", alles);

tabsAufbauen();
qVorbereiten();
if (window.Chart) { Chart.defaults.font.family = getComputedStyle(document.body).fontFamily; alles(); }
else document.querySelector(".grid").insertAdjacentHTML("beforebegin",
  '<div class="card" style="margin-bottom:16px">Die Chart-Bibliothek konnte nicht geladen werden – bitte Internetverbindung prüfen.</div>');
</script>
</body>
</html>
"""


def erstelle(ticker: str, oeffnen: bool = True) -> Path:
    df = lade(ticker)
    html = (VORLAGE.replace("__DATEN__", daten_json(ticker, df))
                   .replace("__TITEL__", f"{ticker} - Dashboard"))
    CHARTS.mkdir(exist_ok=True)
    ziel = CHARTS / f"{ticker}_dashboard.html"
    ziel.write_text(html, encoding="utf-8")
    print(f"{ticker}: Dashboard -> {ziel.relative_to(ROOT)}")
    if oeffnen:
        webbrowser.open(ziel.as_uri())
    return ziel


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    oeffnen = "--nicht-oeffnen" not in sys.argv
    ticker = [a.upper() for a in args] or [p.stem for p in sorted(DATEN.glob("*.csv")) if "_" not in p.stem]
    if not ticker:
        print("Keine Daten in daten/. Zuerst den Agenten die Zahlen extrahieren lassen.")
    for t in ticker:
        erstelle(t, oeffnen)


if __name__ == "__main__":
    main()
