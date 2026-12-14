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

COMPANIES = [
    ("AAPL", "Apple", "0000320193", "Mega-Cap Tech"),
    ("MSFT", "Microsoft", "0000789019", "Mega-Cap Tech"),
    ("GOOGL", "Alphabet", "0001652044", "Mega-Cap Tech"),
    ("AMZN", "Amazon", "0001018724", "Mega-Cap Tech"),
    ("META", "Meta", "0001326801", "Mega-Cap Tech"),
    ("NVDA", "NVIDIA", "0001045810", "Mega-Cap Tech"),
    ("WMT", "Walmart", "0000104169", "Bellwether"),
    ("PG", "Procter & Gamble", "0000080424", "Bellwether"),
]

REV_TAGS = [
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "Revenues",
    "SalesRevenueNet",
]
OPINC_TAGS = ["OperatingIncomeLoss"]
NETINC_TAGS = ["NetIncomeLoss"]
CAPEX_TAGS = ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"]


def fetch_json(url: str, cache_file: Path, retries: int = 4) -> dict:
    if cache_file.exists() and cache_file.stat().st_size > 200:
        return json.loads(cache_file.read_text(encoding="utf-8"))
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as resp:
                txt = resp.read().decode("utf-8")
            cache_file.write_text(txt, encoding="utf-8")
            return json.loads(txt)
        except Exception as err:
            last_err = err
            time.sleep(0.7 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def extract_annual(facts: dict, tags: list[str]) -> dict[int, float]:
    us_gaap = facts.get("facts", {}).get("us-gaap", {})
    by_year: dict[int, tuple[str, float]] = {}
    for tag in tags:
        units = us_gaap.get(tag, {}).get("units", {}).get("USD", [])
        for row in units:
            if row.get("form") != "10-K" or row.get("fp") != "FY":
                continue
            start, end = row.get("start"), row.get("end")
            if not start or not end:
                continue
            try:
                end_dt = pd.Timestamp(end)
                days = (end_dt - pd.Timestamp(start)).days
            except Exception:
                continue
            if not (330 <= days <= 385):
                continue
            yr = end_dt.year - 1 if end_dt.month <= 2 else end_dt.year
            if yr < 2018 or yr > 2025:
                continue
            val = float(row["val"]) / 1e9  # $ Billions
            filed = row.get("filed", "")
            if yr not in by_year or filed > by_year[yr][0]:
                by_year[yr] = (filed, val)
    return {yr: v for yr, (_, v) in by_year.items()}


rows = []
for ticker, name, cik, cohort in COMPANIES:
    data = fetch_json(
        f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json",
        DATA / f"edgar_{ticker}.json",
    )
    time.sleep(0.2)
    rev = extract_annual(data, REV_TAGS)
    op = extract_annual(data, OPINC_TAGS)
    ni = extract_annual(data, NETINC_TAGS)
    cx = extract_annual(data, CAPEX_TAGS)
    for yr in sorted(set(rev) & set(op) & set(ni)):
        rows.append({
            "date": pd.Timestamp(f"{yr}-12-31"),
            "year": yr,
            "ticker": ticker,
            "company": name,
            "cohort": cohort,
            "revenue_b": round(rev[yr], 2),
            "op_income_b": round(op[yr], 2),
            "net_income_b": round(ni[yr], 2),
            "capex_b": round(cx.get(yr, 0.0), 2),
            "op_margin_pct": round((op[yr] / rev[yr]) * 100.0, 2) if rev[yr] else 0.0,
        })

df = pd.DataFrame(rows).sort_values(["year", "ticker"]).reset_index(drop=True)
pl.from_pandas(df).write_parquet(DATA / "sec_edgar_fundamentals.parquet")

full_years = [int(y) for y, cnt in df.groupby("year")["ticker"].nunique().items() if cnt == len(COMPANIES)]
latest_yr = max(full_years) if full_years else int(df["year"].max())
df = df[df["year"] <= latest_yr].copy()
base_yr = 2019 if 2019 in df["year"].values else int(df["year"].min())

# Aggregate cohorts
grp = df.groupby(["year", "cohort"], as_index=False)[["revenue_b", "op_income_b", "net_income_b", "capex_b"]].sum()
grp["op_margin_pct"] = (grp["op_income_b"] / grp["revenue_b"]) * 100.0

mega = grp[grp["cohort"] == "Mega-Cap Tech"].set_index("year")
bell = grp[grp["cohort"] == "Bellwether"].set_index("year")

mega_rev_idx = (mega["revenue_b"] / mega.loc[base_yr, "revenue_b"]) * 100.0
bell_rev_idx = (bell["revenue_b"] / bell.loc[base_yr, "revenue_b"]) * 100.0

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


# Chart 1: Revenue Indexed
fig_mp, ax = plt.subplots(figsize=(6.8, 3.8))
fig_pl = go.Figure()
yrs = sorted(mega_rev_idx.index.tolist())
ax.plot(yrs, [mega_rev_idx[y] for y in yrs], marker="o", color=cs.NAVY, linewidth=2.2, label="Mega-Cap Tech (6)")
ax.plot(yrs, [bell_rev_idx[y] for y in yrs], marker="o", color=cs.TEAL, linewidth=2.2, label="Broad Bellwethers (WMT, PG)")
ax.set_ylabel(f"Index ({base_yr} = 100)")
ax.legend(loc="upper left", frameon=False)
fig_pl.add_trace(go.Scatter(x=yrs, y=[round(mega_rev_idx[y], 1) for y in yrs], name="Mega-Cap Tech (6)", mode="lines+markers", line=dict(color=cs.NAVY, width=2.4)))
fig_pl.add_trace(go.Scatter(x=yrs, y=[round(bell_rev_idx[y], 1) for y in yrs], name="Bellwethers (WMT, PG)", mode="lines+markers", line=dict(color=cs.TEAL, width=2.4)))
fig_pl.update_layout(title=f"SEC 10-K Revenue Growth ({base_yr} = 100)", yaxis_title=f"Index ({base_yr}=100)")
save_dual("edgar_megacap_revenue", fig_pl, fig_mp)

# Chart 2: Operating Margin Divergence
fig_mp, ax = plt.subplots(figsize=(6.8, 3.8))
fig_pl = go.Figure()
ax.plot(yrs, [mega.loc[y, "op_margin_pct"] for y in yrs], marker="o", color=cs.NAVY, linewidth=2.2, label="Mega-Cap Tech Op. Margin")
ax.plot(yrs, [bell.loc[y, "op_margin_pct"] for y in yrs], marker="o", color=cs.ORANGE, linewidth=2.2, label="Bellwethers Op. Margin")
ax.set_ylabel("Percent of Revenue")
ax.legend(loc="upper left", frameon=False)
fig_pl.add_trace(go.Scatter(x=yrs, y=[round(mega.loc[y, "op_margin_pct"], 1) for y in yrs], name="Mega-Cap Tech", mode="lines+markers", line=dict(color=cs.NAVY, width=2.4)))
fig_pl.add_trace(go.Scatter(x=yrs, y=[round(bell.loc[y, "op_margin_pct"], 1) for y in yrs], name="Bellwethers", mode="lines+markers", line=dict(color=cs.ORANGE, width=2.4)))
fig_pl.update_layout(title="Operating Margin Divergence (SEC 10-K)", yaxis_title="Operating Margin (%)")
save_dual("edgar_operating_margins", fig_pl, fig_mp)

# Chart 3: Hyperscaler CapEx Surge (MSFT, GOOGL, AMZN, META)
hyperscalers = ["MSFT", "GOOGL", "AMZN", "META"]
hc = df[df["ticker"].isin(hyperscalers)].pivot(index="year", columns="ticker", values="capex_b").fillna(0.0).loc[base_yr:latest_yr]
hc_tot = hc.sum(axis=1)
fig_mp, ax = plt.subplots(figsize=(6.8, 3.8))
fig_pl = go.Figure()
bottom = pd.Series(0.0, index=hc.index)
colors = {"AMZN": cs.NAVY, "GOOGL": cs.TEAL, "MSFT": cs.ORANGE, "META": cs.TAN}
for t in ["AMZN", "GOOGL", "MSFT", "META"]:
    if t in hc.columns:
        ax.bar(hc.index, hc[t], bottom=bottom, color=colors[t], label=t, width=0.58)
        fig_pl.add_trace(go.Bar(x=hc.index.tolist(), y=hc[t].round(1).tolist(), name=t, marker_color=colors[t]))
        bottom = bottom + hc[t]
ax.set_ylabel("$ Billions (Annual 10-K CapEx)")
ax.legend(loc="upper left", frameon=False, ncol=4)
fig_pl.update_layout(title="Hyperscaler Annual Capital Expenditures ($B)", barmode="stack", yaxis_title="$ Billions")
save_dual("edgar_ai_capex_surge", fig_pl, fig_mp)

# Chart 4: Mega-Cap Combined Net Income
fig_mp, ax = plt.subplots(figsize=(6.8, 3.8))
fig_pl = go.Figure()
ni_s = mega.loc[base_yr:latest_yr, "net_income_b"]
ax.bar(ni_s.index, ni_s.values, color=cs.NAVY, width=0.58, label="Mega-Cap Tech Combined Net Income")
ax.set_ylabel("$ Billions")
ax.legend(loc="upper left", frameon=False)
fig_pl.add_trace(go.Bar(x=ni_s.index.tolist(), y=ni_s.round(1).tolist(), name="Combined Net Income ($B)", marker_color=cs.NAVY))
fig_pl.update_layout(title="Mega-Cap Tech Combined Net Income ($B)", yaxis_title="$ Billions")
save_dual("edgar_net_income_concentration", fig_pl, fig_mp)

# Scorecard Table
latest_df = df[df["year"] == latest_yr].sort_values("revenue_b", ascending=False)
latest_df[["ticker", "company", "cohort", "year", "revenue_b", "op_income_b", "net_income_b", "capex_b", "op_margin_pct"]].to_csv(TABLES / "edgar_company_scorecard.csv", index=False)
tex_lines = [r"\begin{tabular}{llrrrr}", r"\toprule", r"Ticker & Company & Rev (\$B) & OpInc (\$B) & CapEx (\$B) & OpMargin (\%) \\", r"\midrule"]
for _, r in latest_df.iterrows():
    tex_lines.append(f"{r['ticker']} & {r['company']} & {r['revenue_b']:.1f} & {r['op_income_b']:.1f} & {r['capex_b']:.1f} & {r['op_margin_pct']:.1f} \\\\")
tex_lines += [r"\bottomrule", r"\end{tabular}"]
(OUT / "edgar_company_scorecard.tex").write_text("\n".join(tex_lines) + "\n", encoding="utf-8")

# Exact claim metrics
mega_rev_now = round(float(mega.loc[latest_yr, "revenue_b"]), 1)
mega_rev_base = round(float(mega.loc[base_yr, "revenue_b"]), 1)
mega_rev_growth_pct = round(((mega_rev_now / mega_rev_base) - 1.0) * 100.0, 1)
bell_rev_growth_pct = round(((float(bell.loc[latest_yr, "revenue_b"]) / float(bell.loc[base_yr, "revenue_b"])) - 1.0) * 100.0, 1)

mega_margin_now = round(float(mega.loc[latest_yr, "op_margin_pct"]), 1)
bell_margin_now = round(float(bell.loc[latest_yr, "op_margin_pct"]), 1)
margin_gap_pp = round(mega_margin_now - bell_margin_now, 1)

hc_now = round(float(hc_tot.loc[latest_yr]), 1)
hc_base = round(float(hc_tot.loc[base_yr]), 1)
hc_mult = round(hc_now / max(hc_base, 0.1), 2)

mega_ni_now = round(float(mega.loc[latest_yr, "net_income_b"]), 1)
mega_ni_base = round(float(mega.loc[base_yr, "net_income_b"]), 1)
nvda_ni_now = round(float(latest_df[latest_df["ticker"] == "NVDA"]["net_income_b"].iloc[0]), 1)

claim_defs = [
    ("megacap_revenue_now", f"Mega-cap tech revenue reached ${mega_rev_now}B in FY{latest_yr}", f"Combined 10-K revenue across the 6 mega-cap tech leaders reached [${mega_rev_now}B](#mega_rev_now) in FY{latest_yr}, up [{mega_rev_growth_pct}%](#mega_rev_pct) since FY{base_yr}.", ["dataframe/sec_edgar_fundamentals"], {"mega_rev_now": (mega_rev_now, "USD:B"), "mega_rev_pct": (mega_rev_growth_pct, "pct")}),
    ("bellwether_revenue_growth", f"Broad bellwethers grew {bell_rev_growth_pct}% since FY{base_yr}", f"Bellwether revenue (Walmart and Procter & Gamble) grew [{bell_rev_growth_pct}%](#bell_rev_pct) from FY{base_yr} to FY{latest_yr}.", ["dataframe/sec_edgar_fundamentals"], {"bell_rev_pct": (bell_rev_growth_pct, "pct")}),
    ("megacap_revenue_scale", f"Mega-cap tech grew {mega_rev_growth_pct}% vs. {bell_rev_growth_pct}% for bellwethers", f"Mega-cap tech expanded [{mega_rev_growth_pct}%](#mega_rev_pct) vs. [{bell_rev_growth_pct}%](#bell_rev_pct) for bellwethers since FY{base_yr}.", ["claim/megacap_revenue_now", "claim/bellwether_revenue_growth"], {"mega_rev_pct": (mega_rev_growth_pct, "pct"), "bell_rev_pct": (bell_rev_growth_pct, "pct")}),
    ("megacap_op_margin", f"Mega-cap tech operating margin reached {mega_margin_now}% in FY{latest_yr}", f"Mega-cap tech posted a [{mega_margin_now}%](#mega_margin) aggregate operating margin in FY{latest_yr}.", ["dataframe/sec_edgar_fundamentals"], {"mega_margin": (mega_margin_now, "pct")}),
    ("bellwether_op_margin", f"Bellwether operating margin held at {bell_margin_now}% in FY{latest_yr}", f"Walmart and Procter & Gamble averaged a [{bell_margin_now}%](#bell_margin) operating margin in FY{latest_yr}.", ["dataframe/sec_edgar_fundamentals"], {"bell_margin": (bell_margin_now, "pct")}),
    ("margin_concentration_gap", f"Mega-cap margins beat bellwethers by {margin_gap_pp} pp", f"Mega-cap operating margins ([{mega_margin_now}%](#mega_margin)) outpaced bellwethers ([{bell_margin_now}%](#bell_margin)) by [{margin_gap_pp} pp](#margin_gap_pp).", ["claim/megacap_op_margin", "claim/bellwether_op_margin"], {"mega_margin": (mega_margin_now, "pct"), "bell_margin": (bell_margin_now, "pct"), "margin_gap_pp": (margin_gap_pp, "pp")}),
    ("hyperscaler_capex_now", f"Hyperscaler CapEx surged to ${hc_now}B in FY{latest_yr}", f"Annual 10-K CapEx across MSFT, GOOGL, AMZN, and META reached [${hc_now}B](#hc_capex_now) in FY{latest_yr}, up from [${hc_base}B](#hc_capex_base) in FY{base_yr}.", ["dataframe/sec_edgar_fundamentals"], {"hc_capex_now": (hc_now, "USD:B"), "hc_capex_base": (hc_base, "USD:B")}),
    ("hyperscaler_capex_surge", f"Hyperscaler CapEx scaled {hc_mult}x since FY{base_yr}", f"AI and cloud infrastructure spending scaled [{hc_mult}](#hc_mult)x to [${hc_now}B](#hc_capex_now) by FY{latest_yr}.", ["claim/hyperscaler_capex_now"], {"hc_mult": (hc_mult, "ratio"), "hc_capex_now": (hc_now, "USD:B")}),
    ("megacap_net_income", f"Mega-cap combined net income hit ${mega_ni_now}B in FY{latest_yr}", f"Combined net income across the 6 mega-cap leaders reached [${mega_ni_now}B](#mega_ni_now) in FY{latest_yr}, up from [${mega_ni_base}B](#mega_ni_base) in FY{base_yr}.", ["dataframe/sec_edgar_fundamentals"], {"mega_ni_now": (mega_ni_now, "USD:B"), "mega_ni_base": (mega_ni_base, "USD:B")}),
    ("nvidia_net_income", f"NVIDIA FY{latest_yr} net income reached ${nvda_ni_now}B", f"NVIDIA generated [${nvda_ni_now}B](#nvda_ni) in 10-K net income in FY{latest_yr}.", ["dataframe/sec_edgar_fundamentals"], {"nvda_ni": (nvda_ni_now, "USD:B")}),
    ("earnings_power_summary", f"${mega_ni_now}B mega-cap profits fund ${hc_now}B in hyperscaler CapEx", f"Mega-cap net income ([${mega_ni_now}B](#mega_ni_now)) comfortably funded [${hc_now}B](#hc_capex_now) in hyperscaler CapEx.", ["claim/megacap_net_income", "claim/hyperscaler_capex_now"], {"mega_ni_now": (mega_ni_now, "USD:B"), "hc_capex_now": (hc_now, "USD:B")}),
    ("ai_profit_capture", f"NVIDIA captured ${nvda_ni_now}B of the ${mega_ni_now}B mega-cap profit pool", f"NVIDIA ([${nvda_ni_now}B](#nvda_ni)) accounted for a major share of [${mega_ni_now}B](#mega_ni_now) mega-cap net income.", ["claim/nvidia_net_income", "claim/megacap_net_income"], {"nvda_ni": (nvda_ni_now, "USD:B"), "mega_ni_now": (mega_ni_now, "USD:B")}),
]

# Write chartbook.toml before claims.write()

toml_parts = [
"""[project]
requires_chartbook = ">=0.7.0.dev0"
name = "EDGAR Fundamentals"
description = "Tier 1 (SEC EDGAR XBRL CompanyFacts) — 10-K revenue, operating margins, hyperscaler CapEx, and net income."
contributors = ["Jeremiah Bejarano", "FINM 32900"]
copyright = "2026"
os_compatibility = ["Windows", "Linux", "MacOS"]

[scripts]
build = "python src/build_edgar_fundamentals.py"

[dataframes.sec_edgar_fundamentals]
name = "SEC EDGAR 10-K Fundamentals"
description = "Annual 10-K revenue, operating income, net income, and CapEx pulled from SEC EDGAR CompanyFacts."
path = "./_data/sec_edgar_fundamentals.parquet"
date_col = "date"
sources = ["SEC EDGAR XBRL API"]
tags = ["Equities", "EDGAR"]

[tables.edgar_company_scorecard]
name = "SEC EDGAR Company Scorecard"
description = "Latest fiscal year 10-K revenue, operating income, CapEx, and operating margin across 8 companies."
path = "./_output/edgar_company_scorecard.tex"
data_path = "./tables/edgar_company_scorecard.csv"
key_cols = ["ticker"]
depends_on = ["dataframe/sec_edgar_fundamentals"]
tags = ["Equities", "EDGAR"]
"""
]

chart_meta = [
    ("edgar_megacap_revenue", "SEC 10-K Revenue Growth (Indexed)", f"Annual 10-K revenue indexed to FY{base_yr} = 100: Mega-Cap Tech vs. Bellwethers.", f"Index ({base_yr}=100)"),
    ("edgar_operating_margins", "Operating Margin Divergence (SEC 10-K)", "Aggregate operating income as a share of revenue (%).", "Percent"),
    ("edgar_ai_capex_surge", "Hyperscaler Annual Capital Expenditures", "Annual 10-K capital expenditures across AMZN, GOOGL, MSFT, and META ($B).", "$ Billions"),
    ("edgar_net_income_concentration", "Mega-Cap Tech Combined Net Income", "Aggregate 10-K net income across AAPL, MSFT, GOOGL, AMZN, META, and NVDA ($B).", "$ Billions"),
]
for cid, cname, cdesc, cunit in chart_meta:
    toml_parts.append(f"""[charts.{cid}]
name = "{cname}"
description = "{cdesc}"
path = "./_output/{cid}.html"
preview_path = "./_output/{cid}.png"
depends_on = ["dataframe/sec_edgar_fundamentals"]
units = "{cunit}"
frequency = "Annual (10-K)"
tags = ["Equities", "EDGAR"]
""")

for cid, cname, cbody, cdeps, _ in claim_defs:
    toml_parts.append(f"""[claims.{cid}]
name = {json.dumps(cname)}
body = {json.dumps(cbody)}
depends_on = {json.dumps(cdeps)}
data_path = "./claims/{cid}.toml"
tags = ["Equities", "EDGAR"]
""")

toml_parts.append("""[[policy.reviews]]
kinds = ["claim"]
scope = "definition"
min_count = 1
match = { reviewer_type = "human" }
label = "A person approved how the claim is defined"
""")

(ROOT / "chartbook.toml").write_text("\n".join(toml_parts), encoding="utf-8")
(ROOT / "README.md").write_text("# EDGAR Fundamentals\n\nLive SEC EDGAR XBRL CompanyFacts pipeline covering 6 mega-cap tech firms and 2 broad-economy bellwethers.\n", encoding="utf-8")
for cid, _, _, _, vals in claim_defs:
    claims.write(cid, {k: claims.val(v, unit=u) for k, (v, u) in vals.items()})
print(f"Built edgar_fundamentals (FY{base_yr}-FY{latest_yr}): {len(chart_meta)} charts, {len(claim_defs)} claims.")
