"""
Berechnet den ROIC aus den Dateien des Agenten roic-analyst.

    ROIC             = NOPAT / durchschnittliches Invested Capital
    NOPAT            = EBIT x (1 - Steuerquote)
    Invested Capital = operative Aktiva - operative Passiva

Steuerquote (Standard "bereinigt"):
    effektive Quote = Ertragsteuern / Ergebnis vor Steuern
    Ausreisser      = Abweichung vom Median aller Jahre > max(5 Pp., 3 x MAD),
                      oder Verlust vor Steuern, oder Quote < 0 % / > 60 %
    Ausreisser werden durch die normalisierte Quote ersetzt:
                      Median der effektiven Quoten (ab 3 Jahren), sonst der
                      erwartete Konzernsteuersatz aus der Steuerueberleitung.

Eingaben:  daten/<TICKER>.csv            (EBIT = Spalte operatives_ergebnis)
           daten/<TICKER>_bilanz.csv     (klassifizierte Bilanzpositionen)
           daten/<TICKER>_steuern.csv    (Ergebnis vor Steuern, Ertragsteuern,
                                          optional erwartete_steuerquote in %)

Aufruf:    python scripts/roic.py BASF
           python scripts/roic.py BASF --steuer=normal|effektiv|bereinigt --schwelle=5
Ergebnis:  Tabelle im Terminal + charts/<TICKER>_roic.csv
           (inkl. Reinvestitionsrate = dIC / NOPAT, Wachstum = Reinvestitionsrate x ROIC,
            ROIIC = dNOPAT / dIC)

Hinweis: Diese Datei und das Dashboard rechnen nach denselben Regeln. Anpassungen,
die du im Dashboard vornimmst, gelten nur dort, bis du sie mit Claude Code in die
CSV uebernimmst.
"""
import statistics
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATEN = ROOT / "daten"
CHARTS = ROOT / "charts"

SCHWELLE_PP = 5.0          # Ausreisser ab dieser Abweichung vom Median (Prozentpunkte)
MAD_FAKTOR = 3.0           # ... oder ab 3 x robuster Standardabweichung, falls groesser
PLAUSIBEL = (0.0, 60.0)    # ausserhalb immer Ausreisser
STANDARD_QUOTE = 25.0      # letzte Rueckfallebene
TOLERANZ_BILANZ = 0.005    # 0,5 % Abweichung Aktiva/Passiva

OPERATIV = {"operativ", "operativ_goodwill"}
GUELTIG = OPERATIV | {"nicht_operativ", "eigenkapital"}


def _zahl(x):
    try:
        return None if x is None or pd.isna(x) else float(x)
    except (TypeError, ValueError):
        return None


def _median(werte):
    w = [v for v in werte if v is not None]
    return statistics.median(w) if w else None


def lade_steuern(ticker: str) -> dict:
    """{jahr: {"ebt":..., "tax":..., "erwartet":...}}"""
    pfad = DATEN / f"{ticker}_steuern.csv"
    if not pfad.exists():
        return {}
    st = pd.read_csv(pfad, comment="#")
    return {int(r["jahr"]): {"ebt": _zahl(r.get("ergebnis_vor_steuern")),
                             "tax": _zahl(r.get("ertragsteuern")),
                             "erwartet": _zahl(r.get("erwartete_steuerquote"))}
            for _, r in st.iterrows()}


def steuerquoten(steuern: dict, jahre: list, modus="bereinigt", schwelle=SCHWELLE_PP, fester_satz=25.0):
    """Gibt je Jahr {eff, satz, grund, ausreisser} sowie Infos zur Normalisierung zurueck (alles in %)."""
    eff = {}
    for j in jahre:
        s = steuern.get(j, {})
        ebt, tax = s.get("ebt"), s.get("tax")
        eff[j] = tax / ebt * 100 if ebt and ebt > 0 and tax is not None else None
    plaus = [q for q in eff.values() if q is not None and PLAUSIBEL[0] <= q <= PLAUSIBEL[1]]
    med = _median(plaus)
    mad = _median([abs(q - med) for q in plaus]) if med is not None else None
    erwartet = _median([s.get("erwartet") for s in steuern.values()])
    if len(plaus) >= 3:
        normal, normal_art = med, "Median der effektiven Quoten"
    elif erwartet is not None:
        normal, normal_art = erwartet, "erwarteter Konzernsteuersatz"
    elif med is not None:
        normal, normal_art = med, "Median (wenige Jahre)"
    else:
        normal, normal_art = STANDARD_QUOTE, "Standardwert"
    grenze = max(schwelle, MAD_FAKTOR * 1.4826 * (mad or 0))

    out = {}
    for j in jahre:
        q = eff[j]
        ebt = steuern.get(j, {}).get("ebt")
        if modus == "fest":
            satz, grund = fester_satz, "fester Satz"
        elif modus == "normal":
            satz, grund = normal, "normalisiert"
        elif q is None:
            satz = normal
            grund = ("Verlust vor Steuern -> normalisiert" if ebt is not None and ebt <= 0
                     else "keine Steuerdaten -> normalisiert")
        elif modus == "effektiv":
            satz, grund = q, "effektiv"
        elif not (PLAUSIBEL[0] <= q <= PLAUSIBEL[1]) or (med is not None and abs(q - med) > grenze):
            satz, grund = normal, f"Ausreisser ({q:.1f} % vs. Median {med:.1f} %) -> normalisiert"
        else:
            satz, grund = q, "effektiv"
        out[j] = {"eff": q, "satz": satz, "grund": grund, "ausreisser": grund.startswith("Ausreisser")}
    return out, {"normal": normal, "normal_art": normal_art, "median": med, "grenze": grenze}


def lade_bilanz(ticker: str):
    pfad = DATEN / f"{ticker}_bilanz.csv"
    if not pfad.exists():
        return None, []
    b = pd.read_csv(pfad, comment="#")
    b["seite"] = b["seite"].astype(str).str.strip().str.lower()
    b["klassifikation"] = b["klassifikation"].fillna("").astype(str).str.strip().str.lower()
    b["sicherheit"] = b.get("sicherheit", pd.Series(dtype=str)).fillna("mittel").astype(str).str.strip().str.lower()
    for sp in ("begruendung", "quelle"):
        b[sp] = b.get(sp, pd.Series(dtype=str)).fillna("").astype(str)
    b["betrag"] = pd.to_numeric(b["betrag"], errors="coerce").fillna(0.0)
    hinweise = []
    unbekannt = b[~b["klassifikation"].isin(GUELTIG)]
    if len(unbekannt):
        hinweise.append(f"{len(unbekannt)} Position(en) ohne gueltige Klassifikation -> als nicht operativ gezaehlt")
        b.loc[unbekannt.index, "klassifikation"] = "nicht_operativ"
    return b, hinweise


def berechne_roic(ticker: str, modus="bereinigt", schwelle=SCHWELLE_PP):
    """Gibt ein Dict mit Rechentabelle, Positionen und Rohdaten zurueck, oder None ohne Bilanzdaten."""
    b, hinweise = lade_bilanz(ticker)
    if b is None:
        return None
    haupt = pd.read_csv(DATEN / f"{ticker}.csv", comment="#").set_index("jahr")
    ebit = haupt["operatives_ergebnis"] if "operatives_ergebnis" in haupt else pd.Series(dtype=float)
    steuern = lade_steuern(ticker)

    jahre = sorted(int(j) for j in b["jahr"].unique())
    sq, sq_info = steuerquoten(steuern, jahre, modus, schwelle)
    zeilen, ic_jahr = [], {}
    for j in jahre:
        t = b[b["jahr"] == j]
        akt, pas = t[t["seite"] == "aktiv"], t[t["seite"] == "passiv"]
        oa = akt[akt["klassifikation"].isin(OPERATIV)]["betrag"].sum()
        gw = akt[akt["klassifikation"] == "operativ_goodwill"]["betrag"].sum()
        ol = pas[pas["klassifikation"].isin(OPERATIV)]["betrag"].sum()
        ic = oa - ol
        summe_a, summe_p = akt["betrag"].sum(), pas["betrag"].sum()
        op = t[t["klassifikation"].isin(OPERATIV)]
        unsicher = op[op["sicherheit"] == "niedrig"]["betrag"].sum()

        flags = []
        diff = (summe_a - summe_p) / summe_a if summe_a else None
        if diff is not None and abs(diff) > TOLERANZ_BILANZ:
            flags.append(f"Bilanz geht nicht auf ({diff*100:+.1f} %)")
        if j - 1 in ic_jahr:
            basis, basis_gw = (ic + ic_jahr[j-1][0]) / 2, (ic - gw + ic_jahr[j-1][1]) / 2
        else:
            basis, basis_gw = ic, ic - gw
            flags.append("IC zum Stichtag (kein Vorjahr)")
        ic_jahr[j] = (ic, ic - gw)

        q = sq[j]
        if q["grund"] != "effektiv":
            flags.append(f"Steuerquote: {q['grund']}")
        e = _zahl(ebit.get(j)) if j in ebit.index else None
        nopat = e * (1 - q["satz"] / 100) if e is not None else None
        if e is None:
            flags.append("EBIT fehlt")
        if basis <= 0:
            flags.append("Invested Capital <= 0, ROIC nicht sinnvoll")

        def rendite(nenner):
            return None if nopat is None or nenner <= 0 else nopat / nenner * 100

        zeilen.append({
            "jahr": j, "ebit": e, "steuerquote_effektiv": q["eff"], "steuerquote": q["satz"],
            "nopat": nopat, "operative_aktiva": oa, "davon_goodwill": gw, "operative_passiva": ol,
            "invested_capital": ic, "ic_basis": basis,
            "roic": rendite(basis), "roic_ohne_goodwill": rendite(basis_gw),
            "summe_aktiva": summe_a, "summe_passiva": summe_p,
            "unsicher_anteil": unsicher / ic * 100 if ic > 0 else None,
            "hinweise": "; ".join(flags),
        })

    positionen = {
        str(j): [{"seite": r.seite, "position": str(r.position), "betrag": float(r.betrag),
                  "klasse": r.klassifikation, "sicherheit": r.sicherheit,
                  "begruendung": r.begruendung, "quelle": r.quelle}
                 for r in b[b["jahr"] == j].itertuples()]
        for j in jahre
    }
    notiz = DATEN / f"{ticker}_roic_notizen.md"
    return {
        "tabelle": pd.DataFrame(zeilen),
        "positionen": positionen,
        "steuern": steuern,
        "steuer_info": sq_info,
        "notizen": notiz.read_text(encoding="utf-8") if notiz.exists() else "",
        "hinweise": hinweise,
    }


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    if not args:
        print("Aufruf: python scripts/roic.py <TICKER> [--steuer=bereinigt|normal|effektiv] [--schwelle=5]")
        return
    ticker = args[0].upper()
    r = berechne_roic(ticker, opt.get("steuer", "bereinigt"), float(opt.get("schwelle", SCHWELLE_PP)))
    if r is None:
        print(f"Keine Datei daten/{ticker}_bilanz.csv - zuerst den Agenten roic-analyst laufen lassen.")
        return
    tab = r["tabelle"]
    # Reinvestitionsrate = Delta IC / NOPAT, Wachstum = Reinvestitionsrate x ROIC
    folge = tab["jahr"].diff() == 1
    tab["delta_ic"] = tab["invested_capital"].diff().where(folge)
    tab["reinvestitionsrate"] = (tab["delta_ic"] / tab["nopat"] * 100).where(tab["nopat"] > 0)
    tab["wachstum"] = tab["reinvestitionsrate"] / 100 * tab["roic"]
    # ROIIC = Delta NOPAT / Delta IC (einzelnes Jahr und rollierend 3 Jahre)
    tab["roiic"] = (tab["nopat"].diff() / tab["delta_ic"] * 100).where(tab["delta_ic"] > 0)
    di3 = tab["invested_capital"].diff(3).where(tab["jahr"].diff(3) == 3)
    tab["roiic_3j"] = (tab["nopat"].diff(3) / di3 * 100).where(di3 > 0)
    CHARTS.mkdir(exist_ok=True)
    tab.to_csv(CHARTS / f"{ticker}_roic.csv", index=False)
    zeig = tab[["jahr", "ebit", "steuerquote_effektiv", "steuerquote", "nopat", "operative_aktiva",
                "operative_passiva", "invested_capital", "roic", "roic_ohne_goodwill"]].copy()
    zeig.columns = ["Jahr", "EBIT", "Steuer eff. %", "Steuer verw. %", "NOPAT", "Op. Aktiva",
                    "Op. Passiva", "IC", "ROIC %", "ROIC o. GW %"]
    i = r["steuer_info"]
    print(f"\n=== {ticker}: ROIC = NOPAT / durchschn. Invested Capital ===")
    print(f"Normalisierte Steuerquote: {i['normal']:.1f} % ({i['normal_art']}); "
          f"Ausreisser ab +/- {i['grenze']:.1f} Pp. vom Median")
    print(zeig.round(1).to_string(index=False))
    v = tab.dropna(subset=["delta_ic", "nopat", "roic"])
    if len(v) and v["nopat"].sum() > 0:
        rr = v["delta_ic"].sum() / v["nopat"].sum() * 100
        ro = v["roic"].mean()
        print(f"Reinvestitionsrate {int(v['jahr'].min())}-{int(v['jahr'].max())}: {rr:.1f} % "
              f"(Summe dIC / Summe NOPAT) x Oe ROIC {ro:.1f} % = implizites Wachstum {rr * ro / 100:+.1f} %")
    erst, letzt = tab.dropna(subset=["nopat", "invested_capital"]).iloc[[0, -1]].to_dict("records")
    dic = letzt["invested_capital"] - erst["invested_capital"]
    if dic > 0:
        print(f"ROIIC {int(erst['jahr'])}-{int(letzt['jahr'])}: {(letzt['nopat'] - erst['nopat']) / dic * 100:.1f} % "
              f"(Delta NOPAT / Delta IC)")
    for _, z in tab.iterrows():
        if z["hinweise"]:
            print(f"  {int(z['jahr'])}: {z['hinweise']}")
    for h in r["hinweise"]:
        print("  Hinweis:", h)
    print(f"-> charts/{ticker}_roic.csv")


if __name__ == "__main__":
    main()
