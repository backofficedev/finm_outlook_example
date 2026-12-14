import io
import json
import sys
import time
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go
import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chart_style as cs
from chartbook import claims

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
            with urllib.request.urlopen(req, timeout=25) as resp:
                txt = resp.read().decode("utf-8")
            cache_file.write_text(txt, encoding="utf-8")
            return txt
        except Exception as err:
            last_err = err
            time.sleep(0.7 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def pull_fred(series_id: str, start: str = "2018-01-01") -> pd.Series:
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


def pull_ofr_mmf() -> pd.Series:
    txt = fetch_text(
        "https://data.financialresearch.gov/v1/series/timeseries?mnemonic=MMF-MMF_TOT-M",
        DATA / "ofr_mmf_tot.json",
    )
    rows = json.loads(txt)
    s = pd.Series({pd.to_datetime(d): float(v) / 1e12 for d, v in rows if v is not None}, name="mmf_t").sort_index()
    return s.loc["2018-01-01":]


# Pull live OFR + FRED H.4.1, H.8, CRE
mmf_t = pull_ofr_mmf()
walcl_t = pull_fred("WALCL") / 1e6        # $M -> $T
reserves_t = pull_fred("WRBWFRBL") / 1e6  # $M -> $T
on_rrp_t = pull_fred("RRPONTSYD") / 1e3   # $B -> $T
deposits_t = pull_fred("DPSACBW027SBOG") / 1e3  # $B -> $T
bank_credit_t = pull_fred("TOTBKCR") / 1e3      # $B -> $T
cre_large = pull_fred("DRCRELEXFT100S")         # %
cre_small = pull_fred("DRCRELEXFOBS")           # %

panel = pd.DataFrame({
    "fed_assets_t": walcl_t,
    "bank_reserves_t": reserves_t,
    "mmf_t": mmf_t,
    "on_rrp_t": on_rrp_t,
    "deposits_t": deposits_t,
    "bank_credit_t": bank_credit_t,
    "cre_large_pct": cre_large,
    "cre_small_pct": cre_small,
}).loc["2018-01-01":].reset_index().rename(columns={"index": "date"})
pl.from_pandas(panel).write_parquet(DATA / "financial_system.parquet")

cs.use_outlook_style()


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


def line_chart(name: str, title: str, series_list: list[tuple[str, pd.Series, str]], ylabel: str):
    fig_mp, ax = plt.subplots(figsize=(6.8, 3.8))
    fig_pl = go.Figure()
    for label, s, color in series_list:
        s = s.dropna().loc["2019-01-01":]
        ax.plot(s.index, s.values, label=label, color=color, linewidth=2.0)
        fig_pl.add_trace(go.Scatter(x=s.index, y=s.round(2).values, name=label, mode="lines", line=dict(color=color, width=2.2)))
    ax.set_ylabel(ylabel)
    ax.legend(loc="upper left", frameon=False, ncol=min(len(series_list), 3))
    fig_pl.update_layout(title=title, yaxis_title=ylabel)
    save_dual(name, fig_pl, fig_mp)


line_chart("finsys_fed_balance_sheet", "Federal Reserve Total Assets & Bank Reserves", [("Fed Total Assets", walcl_t, cs.NAVY), ("Bank Reserves", reserves_t, cs.TEAL)], "$ Trillions")
line_chart("finsys_mmf_on_rrp", "Money Market Funds (OFR) vs. ON RRP Usage", [("Money Market Funds (OFR)", mmf_t, cs.NAVY), ("ON RRP Facility", on_rrp_t, cs.ORANGE)], "$ Trillions")
line_chart("finsys_bank_deposits_credit", "Commercial Bank Deposits & Bank Credit (H.8)", [("Total Deposits", deposits_t, cs.NAVY), ("Total Bank Credit", bank_credit_t, cs.TEAL)], "$ Trillions")
line_chart("finsys_cre_delinquencies", "CRE Loan Delinquencies: Large vs. Small Banks", [("Top 100 Banks", cre_large, cs.NAVY), ("Small / Other Banks", cre_small, cs.ORANGE)], "Percent")

# Metrics
assets_now = round(float(walcl_t.iloc[-1]), 2)
assets_peak = round(float(walcl_t.max()), 2)
reserves_now = round(float(reserves_t.iloc[-1]), 2)
mmf_now = round(float(mmf_t.iloc[-1]), 2)
rrp_now = round(float(on_rrp_t.iloc[-1]), 2)
rrp_peak = round(float(on_rrp_t.max()), 2)
dep_now = round(float(deposits_t.iloc[-1]), 2)
cred_now = round(float(bank_credit_t.iloc[-1]), 2)
cre_l_now = round(float(cre_large.iloc[-1]), 2)
cre_s_now = round(float(cre_small.iloc[-1]), 2)
cre_gap = round(cre_l_now - cre_s_now, 2)

table_rows = [
    {"metric": "fed_assets_t", "description": "Fed Total Assets (H.4.1)", "value": assets_now, "unit": "USD:T"},
    {"metric": "bank_reserves_t", "description": "Bank Reserves (H.4.1)", "value": reserves_now, "unit": "USD:T"},
    {"metric": "mmf_t", "description": "Money Market Funds (OFR)", "value": mmf_now, "unit": "USD:T"},
    {"metric": "on_rrp_t", "description": "ON RRP Usage", "value": rrp_now, "unit": "USD:T"},
    {"metric": "deposits_t", "description": "Commercial Bank Deposits (H.8)", "value": dep_now, "unit": "USD:T"},
    {"metric": "bank_credit_t", "description": "Commercial Bank Credit (H.8)", "value": cred_now, "unit": "USD:T"},
    {"metric": "cre_large_pct", "description": "Large-Bank CRE Delinquency", "value": cre_l_now, "unit": "pct"},
    {"metric": "cre_small_pct", "description": "Small-Bank CRE Delinquency", "value": cre_s_now, "unit": "pct"},
]
pd.DataFrame(table_rows).to_csv(TABLES / "financial_system_indicators.csv", index=False)
tex_lines = [r"\begin{tabular}{lrl}", r"\toprule", r"Indicator & Value & Unit \\", r"\midrule"]
for r in table_rows:
    tex_lines.append(f"{r['description']} & {r['value']} & {r['unit']} \\\\")
tex_lines += [r"\bottomrule", r"\end{tabular}"]
(OUT / "financial_system_indicators.tex").write_text("\n".join(tex_lines) + "\n", encoding="utf-8")

claim_defs = [
    ("qt_runoff", f"Fed assets stand at ${assets_now}T after a ${assets_peak}T peak", f"Federal Reserve total assets sit at [${assets_now}T](#assets_now), down from a [${assets_peak}T](#assets_peak) peak.", ["dataframe/financial_system"], {"assets_now": (assets_now, "USD:T"), "assets_peak": (assets_peak, "USD:T")}),
    ("reserves_floor", f"Bank reserves hold near ${reserves_now}T", f"Bank reserve balances stand at [${reserves_now}T](#reserves_now).", ["dataframe/financial_system"], {"reserves_now": (reserves_now, "USD:T")}),
    ("mmf_record", f"Money market funds reached ${mmf_now}T while ON RRP sits at ${rrp_now}T", f"OFR reports [${mmf_now}T](#mmf_now) in money market funds as ON RRP stands at [${rrp_now}T](#rrp_now) (down from [${rrp_peak}T](#rrp_peak)).", ["dataframe/financial_system"], {"mmf_now": (mmf_now, "USD:T"), "rrp_now": (rrp_now, "USD:T"), "rrp_peak": (rrp_peak, "USD:T")}),
    ("liquidity_migration_summary", f"${mmf_now}T MMFs and ${reserves_now}T reserves absorb ${rrp_peak}T ON RRP drain", f"Reserves ([${reserves_now}T](#reserves_now)) and MMFs ([${mmf_now}T](#mmf_now)) anchor liquidity after ON RRP fell from [${rrp_peak}T](#rrp_peak) to [${rrp_now}T](#rrp_now).", ["claim/reserves_floor", "claim/mmf_record"], {"reserves_now": (reserves_now, "USD:T"), "mmf_now": (mmf_now, "USD:T"), "rrp_peak": (rrp_peak, "USD:T"), "rrp_now": (rrp_now, "USD:T")}),
    ("deposit_recovery", f"Commercial bank deposits stand at ${dep_now}T", f"H.8 total commercial bank deposits sit at [${dep_now}T](#deposits_now).", ["dataframe/financial_system"], {"deposits_now": (dep_now, "USD:T")}),
    ("bank_credit_scale", f"Commercial bank credit reached ${cred_now}T", f"H.8 total commercial bank credit stands at [${cred_now}T](#credit_now).", ["dataframe/financial_system"], {"credit_now": (cred_now, "USD:T")}),
    ("banking_stability_link", f"${dep_now}T deposits and ${reserves_now}T reserves anchor ${cred_now}T bank credit", f"Bank deposits ([${dep_now}T](#deposits_now)) and reserves ([${reserves_now}T](#reserves_now)) support [${cred_now}T](#credit_now) in bank credit.", ["claim/deposit_recovery", "claim/reserves_floor", "claim/bank_credit_scale"], {"deposits_now": (dep_now, "USD:T"), "reserves_now": (reserves_now, "USD:T"), "credit_now": (cred_now, "USD:T")}),
    ("large_bank_cre_rate", f"Large-bank CRE delinquency stands at {cre_l_now}%", f"Top-100 banks report a [{cre_l_now}%](#large_bank_cre) CRE loan delinquency rate.", ["dataframe/financial_system"], {"large_bank_cre": (cre_l_now, "pct")}),
    ("small_bank_cre_rate", f"Small-bank CRE delinquency sits at {cre_s_now}%", f"Smaller commercial banks report a [{cre_s_now}%](#small_bank_cre) CRE delinquency rate.", ["dataframe/financial_system"], {"small_bank_cre": (cre_s_now, "pct")}),
    ("cre_size_divergence", f"Large- vs. small-bank CRE delinquency gap is {cre_gap:+.2f} pp", f"Top-100 CRE delinquencies ([{cre_l_now}%](#large_bank_cre)) differ from smaller banks ([{cre_s_now}%](#small_bank_cre)) by [{cre_gap:+.2f} pp](#cre_gap).", ["claim/large_bank_cre_rate", "claim/small_bank_cre_rate"], {"large_bank_cre": (cre_l_now, "pct"), "small_bank_cre": (cre_s_now, "pct"), "cre_gap": (cre_gap, "pp")}),
    ("balance_sheet_footprint", f"Fed assets (${assets_now}T) and MMFs (${mmf_now}T) define system liquidity", f"A [${assets_now}T](#assets_now) Fed balance sheet pairs with [${mmf_now}T](#mmf_now) in MMFs.", ["claim/qt_runoff", "claim/mmf_record"], {"assets_now": (assets_now, "USD:T"), "mmf_now": (mmf_now, "USD:T")}),
    ("plumbing_resilience", f"${dep_now}T deposits cushion {cre_l_now}% large-bank CRE stress", f"Ample [${dep_now}T](#deposits_now) deposits cushion [{cre_l_now}%](#large_bank_cre) large-bank CRE delinquencies.", ["claim/banking_stability_link", "claim/cre_size_divergence"], {"deposits_now": (dep_now, "USD:T"), "large_bank_cre": (cre_l_now, "pct")}),
]

# Write chartbook.toml before claims.write()

toml_parts = [
"""[project]
requires_chartbook = ">=0.7.0.dev0"
name = "Financial System"
description = "Tier 1 (OFR Short-Term Funding Monitor + Federal Reserve H.4.1 / H.8 / CRE) — Fed balance sheet, MMFs & ON RRP, deposits, and CRE delinquencies."
contributors = ["Jeremiah Bejarano", "FINM 32900"]
copyright = "2026"
os_compatibility = ["Windows", "Linux", "MacOS"]

[scripts]
build = "python src/build_financial_system.py"

[dataframes.financial_system]
name = "Financial System Dataset (OFR & Fed)"
description = "Public-domain OFR MMF monitor and Federal Reserve H.4.1, H.8, and CRE delinquency series."
path = "./_data/financial_system.parquet"
date_col = "date"
sources = ["OFR Short-Term Funding Monitor", "Federal Reserve Board (H.4.1, H.8, Charge-Offs)"]
tags = ["Financial System", "OFR", "FRED"]

[tables.financial_system_indicators]
name = "Financial System Summary Indicators"
description = "Latest OFR and Federal Reserve system plumbing and banking indicators."
path = "./_output/financial_system_indicators.tex"
data_path = "./tables/financial_system_indicators.csv"
key_cols = ["metric"]
depends_on = ["dataframe/financial_system"]
tags = ["Financial System"]
"""
]

chart_meta = [
    ("finsys_fed_balance_sheet", "Federal Reserve Total Assets & Bank Reserves", "H.4.1 total assets and depository institution reserves ($ trillions).", "$ Trillions"),
    ("finsys_mmf_on_rrp", "Money Market Funds (OFR) vs. ON RRP Usage", "OFR total money market fund assets vs. NY Fed ON RRP take-up ($ trillions).", "$ Trillions"),
    ("finsys_bank_deposits_credit", "Commercial Bank Deposits & Credit (H.8)", "All commercial bank deposits and total bank credit ($ trillions).", "$ Trillions"),
    ("finsys_cre_delinquencies", "CRE Loan Delinquencies: Large vs. Small Banks", "Commercial real estate delinquency rates at top-100 vs. smaller banks (%).", "Percent"),
]
for cid, cname, cdesc, cunit in chart_meta:
    toml_parts.append(f"""[charts.{cid}]
name = "{cname}"
description = "{cdesc}"
path = "./_output/{cid}.html"
preview_path = "./_output/{cid}.png"
depends_on = ["dataframe/financial_system"]
units = "{cunit}"
frequency = "Weekly / Monthly / Quarterly"
tags = ["Financial System"]
""")

for cid, cname, cbody, cdeps, _ in claim_defs:
    toml_parts.append(f"""[claims.{cid}]
name = {json.dumps(cname)}
body = {json.dumps(cbody)}
depends_on = {json.dumps(cdeps)}
data_path = "./claims/{cid}.toml"
tags = ["Financial System"]
""")

toml_parts.append("""[[policy.reviews]]
kinds = ["claim"]
scope = "definition"
min_count = 1
match = { reviewer_type = "human" }
label = "A person approved how the claim is defined"
""")

(ROOT / "chartbook.toml").write_text("\n".join(toml_parts), encoding="utf-8")
(ROOT / "README.md").write_text("# Financial System\n\nLive OFR Short-Term Funding Monitor and Federal Reserve H.4.1 / H.8 / CRE delinquency pipeline.\n", encoding="utf-8")
for cid, _, _, _, vals in claim_defs:
    claims.write(cid, {k: claims.val(v, unit=u) for k, (v, u) in vals.items()})
print(f"Built financial_system: {len(chart_meta)} charts, {len(claim_defs)} claims.")
