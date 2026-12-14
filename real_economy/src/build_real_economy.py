import csv
import io
import json
import sys
import time
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import polars as pl
from plotly.subplots import make_subplots

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chart_style as cs
from chartbook import claims, tables

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_data"
OUT = ROOT / "_output"
CLAIMS = ROOT / "claims"
TABLES = ROOT / "tables"
for d in (DATA, OUT, CLAIMS, TABLES):
    d.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "ChartBookExample/0.7 (research@chartbook.dev)"}


def fetch_text(url: str, cache_file: Path, retries: int = 4) -> str:
    if cache_file.exists() and cache_file.stat().st_size > 100:
        return cache_file.read_text(encoding="utf-8")
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                txt = resp.read().decode("utf-8")
            cache_file.write_text(txt, encoding="utf-8")
            return txt
        except Exception as err:
            last_err = err
            time.sleep(0.7 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def pull_fred(series_id: str, start: str = "2015-01-01") -> pd.Series:
    txt = fetch_text(
        f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}",
        DATA / f"fred_{series_id}.csv",
    )
    df = pd.read_csv(io.StringIO(txt))
    df.columns = ["date", series_id]
    df["date"] = pd.to_datetime(df["date"])
    df[series_id] = pd.to_numeric(df[series_id], errors="coerce")
    df = df[df["date"] >= start].dropna().set_index("date")[series_id]
    time.sleep(0.15)
    return df


FRED_IDS = [
    "A191RL1Q225SBEA",  # Real GDP SAAR (%)
    "CPIAUCSL",         # Headline CPI index
    "CPILFESL",         # Core CPI index
    "CPIENGNS",         # Energy CPI index
    "PCEC96",           # Real PCE
    "DSPIC96",          # Real Disposable Personal Income
    "UNRATE",           # Unemployment Rate (%)
    "JTSHIL",           # JOLTS Hires (thousands)
    "JTSQUL",           # JOLTS Quits (thousands)
    "JTSLDL",           # JOLTS Layoffs (thousands)
    "CES0500000003",    # Avg Hourly Earnings ($)
    "DTWEXBGS",         # Nominal Broad Dollar Index
    "BOPGSTB",          # Goods & Services Trade Balance ($M)
    "HOUST",            # Housing Starts (SAAR, thousands)
    "PERMIT",           # Building Permits (SAAR, thousands)
    "A091RC1Q027SBEA",  # Federal Interest Payments ($B SAAR)
    "GDP",              # Nominal GDP ($B SAAR)
]

raw = {fid: pull_fred(fid) for fid in FRED_IDS}

# Build monthly panel for most series and quarterly for GDP/Interest
cpi_yoy = raw["CPIAUCSL"].pct_change(12) * 100
core_yoy = raw["CPILFESL"].pct_change(12) * 100
energy_yoy = raw["CPIENGNS"].pct_change(12) * 100
pce_yoy = raw["PCEC96"].pct_change(12) * 100
dpi_yoy = raw["DSPIC96"].pct_change(12) * 100
pce_idx = raw["PCEC96"] / raw["PCEC96"].loc["2021-01-01"] * 100
dpi_idx = raw["DSPIC96"] / raw["DSPIC96"].loc["2021-01-01"] * 100
nom_wage_yoy = raw["CES0500000003"].pct_change(12) * 100
real_wage_yoy = nom_wage_yoy - cpi_yoy
dollar_m = raw["DTWEXBGS"].resample("MS").mean()
fed_int_pct_gdp = (raw["A091RC1Q027SBEA"] / raw["GDP"]) * 100

panel = pd.DataFrame({
    "gdp_saar": raw["A191RL1Q225SBEA"],
    "cpi_yoy": cpi_yoy,
    "core_cpi_yoy": core_yoy,
    "energy_cpi_yoy": energy_yoy,
    "pce_idx": pce_idx,
    "dpi_idx": dpi_idx,
    "pce_yoy": pce_yoy,
    "dpi_yoy": dpi_yoy,
    "unrate": raw["UNRATE"],
    "jolts_hires": raw["JTSHIL"] / 1000.0,
    "jolts_quits": raw["JTSQUL"] / 1000.0,
    "jolts_layoffs": raw["JTSLDL"] / 1000.0,
    "nom_wage_yoy": nom_wage_yoy,
    "real_wage_yoy": real_wage_yoy,
    "broad_dollar": dollar_m,
    "trade_balance_b": raw["BOPGSTB"] / 1000.0,
    "housing_starts_m": raw["HOUST"] / 1000.0,
    "building_permits_m": raw["PERMIT"] / 1000.0,
    "fed_interest_pct_gdp": fed_int_pct_gdp,
}).loc["2018-01-01":].reset_index().rename(columns={"index": "date"})

pl.from_pandas(panel).write_parquet(DATA / "fred_real_economy.parquet")


def save_dual(name: str, fig_pl: go.Figure, fig_mp: plt.Figure) -> None:
    fig_pl.update_layout(
        template="plotly_white",
        margin=dict(l=48, r=24, t=48, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        font=dict(family="Inter, Source Sans 3, sans-serif", size=12, color=cs.INK),
    )
    fig_pl.write_html(OUT / f"{name}.html", include_plotlyjs="cdn")
    fig_mp.savefig(OUT / f"{name}.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig_mp)


cs.use_outlook_style()


def line_chart(name: str, title: str, series_list: list[tuple[str, pd.Series, str]], ylabel: str, zero_line: bool = False, hline: tuple[float, str] | None = None):
    fig_mp, ax = plt.subplots(figsize=(6.8, 3.8))
    fig_pl = go.Figure()
    for label, s, color in series_list:
        s = s.dropna().loc["2019-01-01":]
        ax.plot(s.index, s.values, label=label, color=color, linewidth=2.0)
        fig_pl.add_trace(go.Scatter(x=s.index, y=s.values, name=label, mode="lines", line=dict(color=color, width=2.2)))
    if zero_line:
        ax.axhline(0, color=cs.BASELINE, linewidth=1.0, linestyle="--")
        fig_pl.add_hline(y=0, line_dash="dash", line_color=cs.BASELINE, line_width=1)
    if hline is not None:
        ax.axhline(hline[0], color=cs.INK_MUTED, linewidth=1.1, linestyle=":")
        fig_pl.add_hline(y=hline[0], line_dash="dot", line_color=cs.INK_MUTED, annotation_text=hline[1])
    ax.set_ylabel(ylabel)
    ax.legend(loc="upper left", frameon=False, ncol=min(len(series_list), 3))
    fig_pl.update_layout(title=title, yaxis_title=ylabel)
    save_dual(name, fig_pl, fig_mp)


# Compute exact values for claims
gdp_10y = raw["A191RL1Q225SBEA"].loc["2016-01-01":].dropna()
gdp_mean = round(float(gdp_10y.mean()), 1)
gdp_latest = round(float(gdp_10y.iloc[-1]), 1)
gdp_post = raw["A191RL1Q225SBEA"].loc["2021-01-01":].dropna()
gdp_peak = round(float(gdp_post.max()), 1)
gdp_trough = round(float(gdp_post.min()), 1)
gdp_span = round(gdp_peak - gdp_trough, 1)

cpi_d = cpi_yoy.dropna()
core_d = core_yoy.dropna()
energy_d = energy_yoy.dropna()
cpi_now = round(float(cpi_d.iloc[-1]), 1)
core_now = round(float(core_d.iloc[-1]), 1)
cpi_peak22 = round(float(cpi_d.loc["2021-01-01":"2023-12-31"].max()), 1)
energy_now = round(float(energy_d.iloc[-1]), 1)
wedge_now = round(cpi_now - core_now, 1)

pce_d = pce_yoy.dropna()
dpi_d = dpi_yoy.dropna()
pce_now = round(float(pce_d.iloc[-1]), 1)
dpi_now = round(float(dpi_d.iloc[-1]), 1)
gap_pp = round(pce_now - dpi_now, 1)

unemp_d = raw["UNRATE"].dropna()
unemp_now = round(float(unemp_d.iloc[-1]), 1)
unemp_low = round(float(unemp_d.loc["2022-01-01":].min()), 1)
hires_now = round(float((raw["JTSHIL"] / 1000.0).dropna().iloc[-1]), 1)
quits_now = round(float((raw["JTSQUL"] / 1000.0).dropna().iloc[-1]), 1)
layoffs_now = round(float((raw["JTSLDL"] / 1000.0).dropna().iloc[-1]), 1)
hq_ratio = round(hires_now / max(quits_now, 0.1), 2)

rw_d = real_wage_yoy.dropna()
nw_d = nom_wage_yoy.dropna()
rw_now = round(float(rw_d.iloc[-1]), 1)
nw_now = round(float(nw_d.iloc[-1]), 1)

dlr_d = dollar_m.dropna()
dlr_now = round(float(dlr_d.iloc[-1]), 1)
tb_d = (raw["BOPGSTB"] / 1000.0).dropna()
tb_now = round(float(tb_d.iloc[-1]), 1)

houst_d = (raw["HOUST"] / 1000.0).dropna()
permit_d = (raw["PERMIT"] / 1000.0).dropna()
houst_now = round(float(houst_d.iloc[-1]), 2)
permit_now = round(float(permit_d.iloc[-1]), 2)

int_d = fed_int_pct_gdp.dropna()
int_now = round(float(int_d.iloc[-1]), 1)
int_2020 = round(float(int_d.loc["2020-01-01":"2020-12-31"].mean()), 1)
int_rise = round(int_now - int_2020, 1)

# 10 Charts
line_chart("outlook_gdp_growth", "Real GDP Growth (SAAR)", [("Real GDP Growth", raw["A191RL1Q225SBEA"], cs.NAVY)], "Percent (SAAR)", zero_line=True, hline=(gdp_mean, f"10Y avg ({gdp_mean}%)"))
line_chart("outlook_cpi_inflation", "Headline vs. Core CPI Inflation", [("Headline CPI YoY", cpi_yoy, cs.NAVY), ("Core CPI YoY", core_yoy, cs.TEAL)], "Percent YoY", hline=(2.0, "2% target"))
line_chart("outlook_cpi_composition", "CPI Composition: Energy vs. Core", [("Core CPI YoY", core_yoy, cs.TEAL), ("Energy CPI YoY", energy_yoy, cs.ORANGE)], "Percent YoY", zero_line=True)
line_chart("outlook_consumer_spending", "Real PCE vs. Disposable Income (2021=100)", [("Real PCE", pce_idx, cs.NAVY), ("Real Disposable Income", dpi_idx, cs.TEAL)], "Index (Jan 2021 = 100)")
line_chart("outlook_unemployment", "U.S. Unemployment Rate", [("Unemployment Rate", raw["UNRATE"], cs.NAVY)], "Percent")
line_chart("outlook_labor_market_flows", "JOLTS Labor Market Flows", [("Hires", raw["JTSHIL"] / 1000.0, cs.NAVY), ("Quits", raw["JTSQUL"] / 1000.0, cs.TEAL), ("Layoffs & Discharges", raw["JTSLDL"] / 1000.0, cs.ORANGE)], "Millions (SA)")
line_chart("outlook_real_wage_growth", "Nominal vs. Real Hourly Wage Growth", [("Nominal Wage YoY", nom_wage_yoy, cs.NAVY), ("Real Wage YoY", real_wage_yoy, cs.TEAL)], "Percent YoY", zero_line=True)

# Dual-axis / stacked subplot for Dollar & Trade
fig_mp, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.8, 4.4), sharex=True)
d_s = dollar_m.loc["2019-01-01":].dropna()
t_s = (raw["BOPGSTB"] / 1000.0).loc["2019-01-01":].dropna()
ax1.plot(d_s.index, d_s.values, color=cs.NAVY, linewidth=2.0, label="Nominal Broad Dollar")
ax1.set_ylabel("Index")
ax1.legend(loc="upper left", frameon=False)
ax2.bar(t_s.index, t_s.values, width=22, color=cs.ORANGE, alpha=0.85, label="Trade Balance ($B)")
ax2.axhline(0, color=cs.BASELINE, linewidth=1.0)
ax2.set_ylabel("$ Billions")
ax2.legend(loc="lower left", frameon=False)
fig_pl = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1, subplot_titles=("Nominal Broad Dollar Index", "Goods & Services Trade Balance ($B)"))
fig_pl.add_trace(go.Scatter(x=d_s.index, y=d_s.values, name="Broad Dollar", line=dict(color=cs.NAVY, width=2.2)), row=1, col=1)
fig_pl.add_trace(go.Bar(x=t_s.index, y=t_s.values, name="Trade Balance ($B)", marker_color=cs.ORANGE), row=2, col=1)
save_dual("outlook_dollar_trade", fig_pl, fig_mp)

line_chart("outlook_housing_starts", "Census Housing Starts & Building Permits", [("Housing Starts", raw["HOUST"] / 1000.0, cs.NAVY), ("Building Permits", raw["PERMIT"] / 1000.0, cs.TEAL)], "Millions (SAAR)")
line_chart("outlook_federal_interest", "Federal Interest Payments as % of GDP", [("Federal Interest / GDP", fed_int_pct_gdp, cs.ORANGE)], "Percent of GDP")

# Write summary table
table_rows = [
    {"section": "01_gdp", "part": "trend_10y", "metric": "10Y Avg Real GDP Growth", "value": gdp_mean, "unit": "pct"},
    {"section": "01_gdp", "part": "gdp_latest", "metric": "Latest Real GDP Growth", "value": gdp_latest, "unit": "pct"},
    {"section": "02_cpi", "part": "cpi_now", "metric": "Headline CPI YoY", "value": cpi_now, "unit": "pct"},
    {"section": "03_core", "part": "core_now", "metric": "Core CPI YoY", "value": core_now, "unit": "pct"},
    {"section": "04_pce", "part": "pce_yoy", "metric": "Real PCE YoY", "value": pce_now, "unit": "pct"},
    {"section": "05_labor", "part": "unemp_now", "metric": "Unemployment Rate", "value": unemp_now, "unit": "pct"},
    {"section": "07_wages", "part": "real_wage_yoy", "metric": "Real Wage Growth YoY", "value": rw_now, "unit": "pct"},
    {"section": "09_housing", "part": "houst_now", "metric": "Housing Starts (SAAR)", "value": houst_now, "unit": "M"},
    {"section": "10_fiscal", "part": "int_gdp_now", "metric": "Federal Interest / GDP", "value": int_now, "unit": "pct"},
]
pd.DataFrame(table_rows).to_csv(TABLES / "real_economy_indicators.csv", index=False)
tex_lines = [r"\begin{tabular}{llrl}", r"\toprule", r"Section & Indicator & Value & Unit \\", r"\midrule"]
for r in table_rows:
    tex_lines.append(f"{r['section'].replace('_', r'\\_')} & {r['metric']} & {r['value']} & {r['unit']} \\\\")
tex_lines += [r"\bottomrule", r"\end{tabular}"]
(OUT / "real_economy_indicators.tex").write_text("\n".join(tex_lines) + "\n", encoding="utf-8")

# Define 20 claims (15 base + 5 depth-1)
claim_defs = [
    ("gdp_trend", f"Real GDP averaged {gdp_mean}% over the past decade", f"Real GDP growth averaged [{gdp_mean}%](#trend_10y) over the past 10 years, with the latest quarter at [{gdp_latest}%](#gdp_latest).", ["dataframe/fred_real_economy"], {"trend_10y": (gdp_mean, "pct"), "gdp_latest": (gdp_latest, "pct")}),
    ("gdp_swings", f"Post-2021 GDP swung from {gdp_peak}% to {gdp_trough}%", f"Quarterly real GDP swung between [{gdp_peak}%](#peak_post) and [{gdp_trough}%](#trough_post) after 2021.", ["dataframe/fred_real_economy"], {"peak_post": (gdp_peak, "pct"), "trough_post": (gdp_trough, "pct")}),
    ("gdp_dispersion", f"GDP swing span reached {gdp_span} pp around trend", f"The [{gdp_span} pp](#spread_pp) peak-to-trough GDP swing surrounded the [{gdp_mean}%](#trend_10y) trend.", ["claim/gdp_trend", "claim/gdp_swings"], {"spread_pp": (gdp_span, "pp"), "trend_10y": (gdp_mean, "pct")}),
    ("cpi_headline", f"Headline CPI stands at {cpi_now}% YoY after a {cpi_peak22}% cycle peak", f"Headline CPI inflation stands at [{cpi_now}%](#cpi_now) YoY, down from its [{cpi_peak22}%](#cpi_peak) 2022 cycle peak.", ["dataframe/fred_real_economy"], {"cpi_now": (cpi_now, "pct"), "cpi_peak": (cpi_peak22, "pct")}),
    ("cpi_core_energy", f"Core CPI sits at {core_now}% vs. {energy_now}% energy inflation", f"Core CPI is [{core_now}%](#core_now) YoY while energy CPI runs at [{energy_now}%](#energy_now) YoY.", ["dataframe/fred_real_economy"], {"core_now": (core_now, "pct"), "energy_now": (energy_now, "pct")}),
    ("inflation_wedge", f"Headline-minus-core CPI wedge is {wedge_now} pp", f"Headline ([{cpi_now}%](#cpi_now)) vs. core ([{core_now}%](#core_now)) leaves a [{wedge_now} pp](#wedge_pp) inflation wedge.", ["claim/cpi_headline", "claim/cpi_core_energy"], {"cpi_now": (cpi_now, "pct"), "core_now": (core_now, "pct"), "wedge_pp": (wedge_now, "pp")}),
    ("pce_growth", f"Real consumer spending rose {pce_now}% YoY", f"Real personal consumption expenditures increased [{pce_now}%](#pce_yoy) over the past year.", ["dataframe/fred_real_economy"], {"pce_yoy": (pce_now, "pct")}),
    ("dpi_growth", f"Real disposable income grew {dpi_now}% YoY", f"Real disposable personal income rose [{dpi_now}%](#dpi_yoy) YoY.", ["dataframe/fred_real_economy"], {"dpi_yoy": (dpi_now, "pct")}),
    ("consumer_income_gap", f"PCE-to-income growth spread is {gap_pp} pp", f"Spending ([{pce_now}%](#pce_yoy)) vs. income ([{dpi_now}%](#dpi_yoy)) created a [{gap_pp} pp](#gap_pp) growth spread.", ["claim/pce_growth", "claim/dpi_growth"], {"pce_yoy": (pce_now, "pct"), "dpi_yoy": (dpi_now, "pct"), "gap_pp": (gap_pp, "pp")}),
    ("unemp_level", f"Unemployment sits at {unemp_now}% above its {unemp_low}% cycle low", f"The unemployment rate is [{unemp_now}%](#unemp_now), compared with its [{unemp_low}%](#unemp_low) post-2022 low.", ["dataframe/fred_real_economy"], {"unemp_now": (unemp_now, "pct"), "unemp_low": (unemp_low, "pct")}),
    ("jolts_flows", f"Monthly hires ({hires_now}M) outpace quits ({quits_now}M) and layoffs ({layoffs_now}M)", f"JOLTS shows [{hires_now}](#hires_now)M hires, [{quits_now}](#quits_now)M quits, and [{layoffs_now}](#layoffs_now)M layoffs per month.", ["dataframe/fred_real_economy"], {"hires_now": (hires_now, "millions"), "quits_now": (quits_now, "millions"), "layoffs_now": (layoffs_now, "millions")}),
    ("labor_cooling_balance", f"Hires-to-quits ratio of {hq_ratio}x alongside {unemp_now}% joblessness", f"A [{hq_ratio}](#hq_ratio)x hires-to-quits ratio pairs with [{unemp_now}%](#unemp_now) unemployment.", ["claim/unemp_level", "claim/jolts_flows"], {"hq_ratio": (hq_ratio, "ratio"), "unemp_now": (unemp_now, "pct")}),
    ("real_wages", f"Real wage growth stands at {rw_now}% YoY ({nw_now}% nominal)", f"Real hourly earnings rose [{rw_now}%](#real_wage_yoy) YoY as nominal wages grew [{nw_now}%](#nom_wage_yoy).", ["dataframe/fred_real_economy"], {"real_wage_yoy": (rw_now, "pct"), "nom_wage_yoy": (nw_now, "pct")}),
    ("dollar_and_trade", f"Broad dollar at {dlr_now} with a ${abs(tb_now)}B monthly trade deficit", f"The nominal broad dollar stands at [{dlr_now}](#dollar_now) alongside a [${abs(tb_now)}B](#trade_bal) monthly trade deficit.", ["dataframe/fred_real_economy"], {"dollar_now": (dlr_now, "index"), "trade_bal": (round(abs(tb_now), 1), "USD:B")}),
    ("housing_activity", f"Housing starts at {houst_now}M SAAR vs. {permit_now}M permits", f"Census housing starts run at [{houst_now}](#houst_now)M SAAR against [{permit_now}](#permit_now)M building permits.", ["dataframe/fred_real_economy"], {"houst_now": (houst_now, "millions"), "permit_now": (permit_now, "millions")}),
    ("federal_interest", f"Federal interest payments reached {int_now}% of GDP", f"Federal interest outlays rose to [{int_now}%](#int_gdp_now) of GDP, up [{int_rise} pp](#int_rise_pp) from 2020 ({int_2020}%).", ["dataframe/fred_real_economy"], {"int_gdp_now": (int_now, "pct"), "int_rise_pp": (int_rise, "pp")}),
    ("fiscal_housing_pressure", f"{int_now}% federal interest/GDP coincides with {houst_now}M housing starts", f"Higher debt service ([{int_now}%](#int_gdp_now) of GDP) coincides with [{houst_now}](#houst_now)M housing starts.", ["claim/federal_interest", "claim/housing_activity"], {"int_gdp_now": (int_now, "pct"), "houst_now": (houst_now, "millions")}),
    ("wage_inflation_link", f"Real wage growth ({rw_now}%) reflects {nw_now}% pay vs. {cpi_now}% CPI", f"Real wages ([{rw_now}%](#real_wage_yoy)) reflect nominal wage growth minus [{cpi_now}%](#cpi_now) headline CPI.", ["claim/real_wages", "claim/cpi_headline"], {"real_wage_yoy": (rw_now, "pct"), "cpi_now": (cpi_now, "pct")}),
    ("growth_consumption_pillar", f"PCE ({pce_now}%) anchors real GDP ({gdp_latest}% latest)", f"Consumer spending ([{pce_now}%](#pce_yoy) YoY) underpins [{gdp_latest}%](#gdp_latest) latest GDP growth.", ["claim/pce_growth", "claim/gdp_trend"], {"pce_yoy": (pce_now, "pct"), "gdp_latest": (gdp_latest, "pct")}),
    ("macro_trade_sensitivity", f"Strong broad dollar ({dlr_now}) accompanies {gdp_mean}% trend GDP", f"A [{dlr_now}](#dollar_now) broad dollar index accompanies [{gdp_mean}%](#trend_10y) trend GDP growth.", ["claim/dollar_and_trade", "claim/gdp_trend"], {"dollar_now": (dlr_now, "index"), "trend_10y": (gdp_mean, "pct")}),
]

# Write chartbook.toml before claims.write()
toml_parts = [
"""[project]
requires_chartbook = ">=0.7.0.dev0"
name = "Real Economy"
description = "Tier 1 (FRED: BEA, BLS, Census, Fed Board) — Growth, inflation, consumer spending, labor, wages, trade, housing, and federal interest."
contributors = ["Jeremiah Bejarano", "FINM 32900"]
copyright = "2026"
os_compatibility = ["Windows", "Linux", "MacOS"]

[scripts]
build = "python src/build_real_economy.py"

[dataframes.fred_real_economy]
name = "Real Economy Dataset (FRED)"
description = "Public-domain BEA, BLS, Census, and Federal Reserve Board macro series from FRED."
path = "./_data/fred_real_economy.parquet"
date_col = "date"
sources = ["FRED (BEA, BLS, Census, Fed Board)"]
tags = ["Real Economy", "FRED"]

[tables.real_economy_indicators]
name = "Real Economy Summary Indicators"
description = "Latest public-domain FRED indicators for Real Economy."
path = "./_output/real_economy_indicators.tex"
data_path = "./tables/real_economy_indicators.csv"
key_cols = ["section", "part"]
depends_on = ["dataframe/fred_real_economy"]
tags = ["Real Economy"]
"""
]

chart_meta = [
    ("outlook_gdp_growth", "Real GDP Growth (SAAR)", "Quarterly annualized real GDP growth (A191RL1Q225SBEA).", "Percent"),
    ("outlook_cpi_inflation", "Headline vs. Core CPI Inflation", "12-month percent change in Headline (CPIAUCSL) and Core CPI (CPILFESL).", "Percent"),
    ("outlook_cpi_composition", "CPI Composition: Energy vs. Core", "12-month percent change in Core CPI and Energy CPI.", "Percent"),
    ("outlook_consumer_spending", "Real PCE vs. Disposable Income", "Indexed real personal consumption vs. disposable personal income (Jan 2021 = 100).", "Index"),
    ("outlook_unemployment", "U.S. Unemployment Rate", "Monthly civilian unemployment rate (UNRATE).", "Percent"),
    ("outlook_labor_market_flows", "JOLTS Labor Market Flows", "Monthly hires, quits, and layoffs & discharges (millions).", "Millions"),
    ("outlook_real_wage_growth", "Nominal vs. Real Hourly Wage Growth", "12-month change in nominal vs. CPI-deflated average hourly earnings.", "Percent"),
    ("outlook_dollar_trade", "Nominal Broad Dollar & Trade Balance", "Federal Reserve broad dollar index and Census/BEA monthly trade balance.", "Index / $B"),
    ("outlook_housing_starts", "Housing Starts & Building Permits", "Monthly Census housing starts and building permits (millions SAAR).", "Millions"),
    ("outlook_federal_interest", "Federal Interest Payments as % of GDP", "Quarterly federal interest outlays divided by nominal GDP.", "Percent of GDP"),
]
for cid, cname, cdesc, cunit in chart_meta:
    toml_parts.append(f"""[charts.{cid}]
name = "{cname}"
description = "{cdesc}"
path = "./_output/{cid}.html"
preview_path = "./_output/{cid}.png"
depends_on = ["dataframe/fred_real_economy"]
units = "{cunit}"
frequency = "Monthly / Quarterly"
tags = ["Real Economy", "FRED"]
""")

for cid, cname, cbody, cdeps, _ in claim_defs:
    deps_toml = json.dumps(cdeps)
    toml_parts.append(f"""[claims.{cid}]
name = {json.dumps(cname)}
body = {json.dumps(cbody)}
depends_on = {deps_toml}
data_path = "./claims/{cid}.toml"
tags = ["Real Economy"]
""")

toml_parts.append("""[[policy.reviews]]
kinds = ["claim"]
scope = "definition"
min_count = 1
match = { reviewer_type = "human" }
label = "A person approved how the claim is defined"
""")

(ROOT / "chartbook.toml").write_text("\n".join(toml_parts), encoding="utf-8")
for cid, _, _, _, vals in claim_defs:
    claims.write(cid, {k: claims.val(v, unit=u) for k, (v, u) in vals.items()})
print(f"Built real_economy: {len(chart_meta)} charts, {len(claim_defs)} claims, {len(table_rows)} table rows.")
