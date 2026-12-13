"""
Erstellt aus daten/<TICKER>.csv ein Chart-Dashboard (PNG) und eine
Wachstumstabelle (CSV) fuer 7-10 Jahre Fundamentaldaten.

Aufruf:  python scripts/charts.py AAPL
         python scripts/charts.py            (alle CSVs in daten/)

Ergebnis: charts/<TICKER>_fundamentaldaten.png
          charts/<TICKER>_wachstum.csv
          charts/<TICKER>_umsatz_vs_ebit.png   (YoY-Wachstum + operative Marge)
          charts/<TICKER>_umsatz_vs_ebit.csv   (Jahr fuer Jahr)
          charts/<TICKER>_umsatz_vs_ebit.md    (Bewertung CAGR-Vergleich)
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATEN = ROOT / "daten"
CHARTS = ROOT / "charts"

# Farben (validierte Palette, heller Modus)
SURFACE = "#fcfcfb"
TEXT_1 = "#0b0b0b"
TEXT_2 = "#52514e"
GRID = "#e4e3df"
SERIE = ["#2a78d6", "#eb6834", "#1baf7a"]   # blau, orange, aqua

KENNZAHLEN = [  # (Spalte, Titel) - erscheinen in der Wachstumstabelle
    ("umsatz", "Umsatz"),
    ("operatives_ergebnis", "Operatives Ergebnis (EBIT)"),
    ("nettogewinn", "Nettogewinn"),
    ("free_cashflow", "Free Cashflow"),
    ("eps_verwaessert", "Gewinn je Aktie (verwässert)"),
]
BALKEN = ["umsatz", "nettogewinn", "free_cashflow", "eps_verwaessert"]   # Dashboard oben
INDEX = ["umsatz", "nettogewinn", "free_cashflow"]                       # Index-Chart
TITEL = dict(KENNZAHLEN)


# ---------- Berechnungen ----------------------------------------------------

def cagr(reihe: pd.Series):
    """Jaehrliche Wachstumsrate zwischen erstem und letztem gueltigen Jahr."""
    r = reihe.dropna()
    if len(r) < 2 or r.iloc[0] <= 0 or r.iloc[-1] <= 0:
        return None  # bei negativen Werten nicht sinnvoll
    jahre = r.index[-1] - r.index[0]
    return (r.iloc[-1] / r.iloc[0]) ** (1 / jahre) - 1


def lade(ticker: str) -> pd.DataFrame:
    df = pd.read_csv(DATEN / f"{ticker}.csv", comment="#")
    df = df.sort_values("jahr").set_index("jahr")
    # Free Cashflow selbst berechnen, falls er fehlt
    if "free_cashflow" not in df or df["free_cashflow"].isna().all():
        if {"operativer_cashflow", "capex"} <= set(df.columns):
            df["free_cashflow"] = df["operativer_cashflow"] - df["capex"].abs()
    return df


def wachstumstabelle(df: pd.DataFrame) -> pd.DataFrame:
    zeilen = []
    for spalte, titel in KENNZAHLEN:
        if spalte not in df:
            continue
        r = df[spalte]
        yoy = r.pct_change(fill_method=None) * 100
        zeilen.append({
            "Kennzahl": titel,
            f"{df.index[0]}": r.iloc[0],
            f"{df.index[-1]}": r.iloc[-1],
            "CAGR %": None if cagr(r) is None else round(cagr(r) * 100, 1),
            "Durchschn. Wachstum p.a. %": round(yoy.mean(), 1),
            "Jahre mit Rückgang": int((yoy < 0).sum()),
        })
    return pd.DataFrame(zeilen)


# ---------- Charts ----------------------------------------------------------

def stil(ax, titel, untertitel=""):
    ax.set_facecolor(SURFACE)
    for seite in ("top", "right", "left"):
        ax.spines[seite].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=TEXT_2, labelsize=9, length=0)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_title(titel, loc="left", fontsize=12, fontweight="bold", color=TEXT_1, pad=22)
    if untertitel:
        ax.text(0, 1.03, untertitel, transform=ax.transAxes, fontsize=9, color=TEXT_2)


def zahl(wert, einheit):
    if "pro Aktie" in einheit:
        return f"{wert:.2f}"
    return f"{wert:,.0f}".replace(",", "'")


def balken(ax, df, spalte, titel, einheit):
    r = df[spalte].dropna()
    ax.bar(r.index, r.values, width=0.6, color=SERIE[0], zorder=2)
    ax.axhline(0, color=TEXT_2, linewidth=0.8)
    g = cagr(r)
    untertitel = f"CAGR {g*100:+.1f} % p.a." if g is not None else "CAGR n/a (negative Werte)"
    stil(ax, titel, f"{untertitel}  |  {einheit}")
    # Nur ersten und letzten Wert beschriften
    for jahr in (r.index[0], r.index[-1]):
        ax.annotate(zahl(r[jahr], einheit), (jahr, r[jahr]),
                    xytext=(0, 4 if r[jahr] >= 0 else -12), textcoords="offset points",
                    ha="center", fontsize=8.5, color=TEXT_1)
    ax.set_xticks(r.index)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: zahl(v, einheit)))


def index_chart(ax, df):
    """Umsatz, Nettogewinn, FCF auf Startjahr = 100 indexiert (gemeinsame Basis)."""
    for farbe, spalte in zip(SERIE, INDEX):
        titel = TITEL[spalte]
        if spalte not in df:
            continue
        r = df[spalte].dropna()
        if r.empty or r.iloc[0] <= 0:
            continue  # Index nur bei positivem Startwert sinnvoll
        idx = r / r.iloc[0] * 100
        ax.plot(idx.index, idx.values, color=farbe, linewidth=2, marker="o",
                markersize=4, label=f"{titel}  ({idx.iloc[-1]:.0f})", zorder=3)
    ax.axhline(100, color=TEXT_2, linewidth=0.8, linestyle="--")
    stil(ax, "Wachstum im Vergleich", f"Index, {df.index[0]} = 100")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left", labelcolor=TEXT_1)
    ax.set_xticks(df.index)
    ax.margins(x=0.04)


def margen_chart(ax, df):
    if "umsatz" not in df:
        ax.axis("off")
        return
    paare = [("nettogewinn", "Nettomarge"), ("free_cashflow", "FCF-Marge")]
    for farbe, (spalte, titel) in zip(SERIE, paare):
        if spalte not in df:
            continue
        m = (df[spalte] / df["umsatz"] * 100).dropna()
        ax.plot(m.index, m.values, color=farbe, linewidth=2, marker="o",
                markersize=4, label=f"{titel}  ({m.index[-1]}: {m.iloc[-1]:.1f} %)", zorder=3)
    ax.axhline(0, color=TEXT_2, linewidth=0.8)
    stil(ax, "Margen", "in % vom Umsatz")
    ax.legend(frameon=False, fontsize=8.5, loc="lower right", labelcolor=TEXT_1)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:.0f} %"))
    ax.set_xticks(df.index)
    ax.margins(x=0.04)


def dashboard(ticker: str):
    df = lade(ticker)
    waehrung = df["waehrung"].iloc[0] if "waehrung" in df else ""
    einheit_txt = df["einheit"].iloc[0] if "einheit" in df else ""
    einheit = f"{waehrung} {einheit_txt}".strip() or "Betrag"

    fig, achsen = plt.subplots(3, 2, figsize=(13, 13), facecolor=SURFACE)
    achsen = achsen.flatten()
    for ax, spalte in zip(achsen[:4], BALKEN):
        titel = TITEL[spalte]
        if spalte in df and df[spalte].notna().any():
            balken(ax, df, spalte, titel,
                   f"{waehrung} pro Aktie" if spalte.startswith("eps") else einheit)
        else:
            ax.axis("off")
            ax.text(0.5, 0.5, f"{titel}: keine Daten", ha="center", color=TEXT_2)
    index_chart(achsen[4], df)
    margen_chart(achsen[5], df)

    name = df["firma"].iloc[0] if "firma" in df else ticker
    fig.suptitle(f"{name} ({ticker}) - Fundamentaldaten {df.index[0]}-{df.index[-1]}",
                 x=0.06, ha="left", fontsize=16, fontweight="bold", color=TEXT_1)
    fig.text(0.06, 0.005, "Quelle: eigene Auswertung der Geschäftsberichte | "
             "CAGR = durchschnittliche jährliche Wachstumsrate",
             fontsize=8, color=TEXT_2)
    fig.tight_layout(rect=(0.03, 0.02, 0.97, 0.96), h_pad=3, w_pad=4)

    CHARTS.mkdir(exist_ok=True)
    png = CHARTS / f"{ticker}_fundamentaldaten.png"
    fig.savefig(png, dpi=150)
    plt.close(fig)

    tabelle = wachstumstabelle(df)
    tabelle.to_csv(CHARTS / f"{ticker}_wachstum.csv", index=False)
    print(f"\n{ticker}: Chart -> {png.relative_to(ROOT)}")
    print(tabelle.to_string(index=False))

    umsatz_vs_ebit(ticker, df)


# ---------- Umsatz vs. operatives Ergebnis ------------------------------------

def umsatz_vs_ebit(ticker: str, df: pd.DataFrame):
    """Vergleicht Umsatz-CAGR mit EBIT-CAGR und bewertet die Margenentwicklung."""
    if not {"umsatz", "operatives_ergebnis"} <= set(df.columns) \
            or df["operatives_ergebnis"].isna().all():
        print("\nUmsatz vs. EBIT: Spalte 'operatives_ergebnis' fehlt - Vergleich uebersprungen.")
        return

    d = df[["umsatz", "operatives_ergebnis"]].dropna()
    jahre = d.index[-1] - d.index[0]

    # Jahr fuer Jahr (Year over Year)
    tab = pd.DataFrame({
        "Umsatz": d["umsatz"],
        "Umsatz YoY %": (d["umsatz"].pct_change(fill_method=None) * 100).round(1),
        "EBIT": d["operatives_ergebnis"],
        "EBIT YoY %": (d["operatives_ergebnis"].pct_change(fill_method=None) * 100).round(1),
        "EBIT-Marge %": (d["operatives_ergebnis"] / d["umsatz"] * 100).round(1),
    })
    tab.index.name = "Jahr"
    tab.to_csv(CHARTS / f"{ticker}_umsatz_vs_ebit.csv")

    g_umsatz = cagr(d["umsatz"])
    g_ebit = cagr(d["operatives_ergebnis"])

    if g_umsatz is None or g_ebit is None:
        urteil = "NICHT BERECHENBAR"
        text = ("Ein CAGR ist nicht sinnvoll, weil Start- oder Endwert negativ ist "
                "(z. B. operativer Verlust). Bitte die Jahrestabelle anschauen.")
    elif g_umsatz <= g_ebit:
        urteil = "GUTES ZEICHEN"
        text = ("Umsatz-CAGR <= EBIT-CAGR: Das operative Ergebnis waechst mindestens so schnell "
                "wie der Umsatz. Die Margen sind gestiegen bzw. die Kosten (z. B. Produktion) "
                "konnten im Verhaeltnis gesenkt werden - Hinweis auf Skaleneffekte "
                "und Preissetzungsmacht.")
    else:
        urteil = "WARNSIGNAL"
        text = ("Umsatz-CAGR > EBIT-CAGR: Der Umsatz waechst schneller als das operative "
                "Ergebnis. Die Kosten sind staerker gestiegen bzw. die Margen gesunken - "
                "moeglicher Hinweis auf fehlende Preissetzungsmacht.")

    m_start, m_ende = tab["EBIT-Marge %"].iloc[0], tab["EBIT-Marge %"].iloc[-1]
    # Kleine Basis: Startet das EBIT bei einer Marge unter 5 %, ist der CAGR aussagelos hoch
    # -> zusaetzlich mit 3-Jahres-Durchschnitten am Anfang und Ende rechnen.
    if m_start < 5 and len(d) >= 6:
        a, b = d.iloc[:3], d.iloc[-3:]
        n = d.index[-2] - d.index[1]
        gu3 = (b["umsatz"].mean() / a["umsatz"].mean()) ** (1 / n) - 1
        e0, e1 = a["operatives_ergebnis"].mean(), b["operatives_ergebnis"].mean()
        ge3 = (e1 / e0) ** (1 / n) - 1 if e0 > 0 and e1 > 0 else None
        text += (f" ACHTUNG: Das EBIT startet bei einer Marge von nur {m_start:.1f} % - der CAGR ist dadurch "
                 f"stark ueberzeichnet. Geglaettet (3-Jahres-Durchschnitte): Umsatz {gu3*100:+.1f} %, EBIT "
                 + (f"{ge3*100:+.1f} %" if ge3 is not None else "n/a") + ". Aussagekraeftiger ist der Margenverlauf.")
    zeile_cagr = (f"Umsatz-CAGR {g_umsatz*100:+.1f} %  |  EBIT-CAGR "
                  f"{g_ebit*100:+.1f} %" if g_umsatz is not None and g_ebit is not None
                  else "CAGR n/a")

    # --- Ausgabe im Terminal
    print(f"\n=== Umsatz vs. operatives Ergebnis {d.index[0]}-{d.index[-1]} "
          f"({jahre} Wachstumsjahre) ===")
    print(tab.to_string())
    print(f"\n{zeile_cagr}")
    print(f"EBIT-Marge: {m_start:.1f} % ({d.index[0]}) -> {m_ende:.1f} % ({d.index[-1]})")
    print(f"Ergebnis: {urteil}\n{text}")

    # --- Bericht als Markdown
    md = [f"# {ticker}: Umsatz vs. operatives Ergebnis {d.index[0]}-{d.index[-1]}", "",
          f"**Ergebnis: {urteil}**", "", text, "",
          f"- {zeile_cagr}",
          f"- EBIT-Marge: {m_start:.1f} % -> {m_ende:.1f} %",
          f"- Jahre mit Umsatzrueckgang: {int((tab['Umsatz YoY %'] < 0).sum())}",
          f"- Jahre mit EBIT-Rueckgang: {int((tab['EBIT YoY %'] < 0).sum())}", "",
          "## Jahr fuer Jahr", "", "```\n" + tab.to_string() + "\n```",
          "", "_Analysehilfe, keine Anlageberatung._"]
    (CHARTS / f"{ticker}_umsatz_vs_ebit.md").write_text("\n".join(md), encoding="utf-8")

    # --- Chart: YoY-Balken + Margenlinie
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.8), facecolor=SURFACE)
    yoy = tab.dropna(subset=["Umsatz YoY %"])
    x = yoy.index.to_numpy()
    b = 0.36
    ax1.bar(x - b/2 - 0.01, yoy["Umsatz YoY %"], width=b, color=SERIE[0],
            label=f"Umsatz (CAGR {g_umsatz*100:+.1f} %)" if g_umsatz is not None else "Umsatz", zorder=2)
    ax1.bar(x + b/2 + 0.01, yoy["EBIT YoY %"], width=b, color=SERIE[1],
            label=f"EBIT (CAGR {g_ebit*100:+.1f} %)" if g_ebit is not None else "EBIT", zorder=2)
    ax1.axhline(0, color=TEXT_2, linewidth=0.8)
    stil(ax1, "Wachstum Jahr für Jahr", "Veränderung zum Vorjahr in %")
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:.0f} %"))
    ax1.set_xticks(x)
    ax1.legend(frameon=False, fontsize=8.5, loc="upper left", labelcolor=TEXT_1)

    m = tab["EBIT-Marge %"]
    ax2.plot(m.index, m.values, color=SERIE[0], linewidth=2, marker="o", markersize=4, zorder=3)
    for jahr in (m.index[0], m.index[-1]):
        ax2.annotate(f"{m[jahr]:.1f} %", (jahr, m[jahr]), xytext=(0, 8),
                     textcoords="offset points", ha="center", fontsize=8.5, color=TEXT_1)
    stil(ax2, "Operative Marge (EBIT / Umsatz)", "in % vom Umsatz")
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:g} %"))
    ax2.set_xticks(m.index)
    ax2.set_ylim(min(0, m.min() * 1.2), m.max() * 1.25)
    ax2.margins(x=0.06)

    fig.suptitle(f"{ticker} - Umsatz vs. operatives Ergebnis:  {urteil}",
                 x=0.06, ha="left", fontsize=15, fontweight="bold", color=TEXT_1)
    fig.text(0.06, 0.885, zeile_cagr, fontsize=10, color=TEXT_2)
    fig.tight_layout(rect=(0.03, 0.0, 0.97, 0.87), w_pad=4)
    fig.savefig(CHARTS / f"{ticker}_umsatz_vs_ebit.png", dpi=150)
    plt.close(fig)
    print(f"Chart -> charts/{ticker}_umsatz_vs_ebit.png")



def main():
    ticker = [a.upper() for a in sys.argv[1:]] or [p.stem for p in sorted(DATEN.glob("*.csv")) if "_" not in p.stem]
    if not ticker:
        print("Keine Daten in daten/. Zuerst den Agenten die Zahlen extrahieren lassen.")
    for t in ticker:
        dashboard(t)


if __name__ == "__main__":
    main()
