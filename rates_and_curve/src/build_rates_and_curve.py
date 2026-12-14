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
            with urllib.request.urlopen(req, timeout=30) as resp:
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


def pull_nyfed(rate_type: str) -> pd.Series:
    txt = fetch_text(
        f"https://markets.newyorkfed.org/api/rates/secured/{rate_type}/last/500.json" if rate_type == "sofr"
        else f"https://markets.newyorkfed.org/api/rates/unsecured/{rate_type}/last/500.json",
        DATA / f"nyfed_{rate_type}.json",
    )
    rows = json.loads(txt).get("refRates", [])
    s = pd.Series(
        {pd.to_datetime(r["effectiveDate"]): float(r["percentRate"]) for r in rows if r.get("percentRate") is not None},
        name=rate_type,
    ).sort_index()
    return s


# 1. Fed Board GSW Zero-Coupon Yield Curve CSV
gsw_txt = fetch_text("https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv", DATA / "feds200628.csv")
lines = gsw_txt.splitlines()
hdr_idx = next(i for i, ln in enumerate(lines) if ln.startswith("Date,"))
gsw = pd.read_csv(io.StringIO("\n".join(lines[hdr_idx:])))
gsw["Date"] = pd.to_datetime(gsw["Date"])
gsw = gsw.set_index("Date").sort_index().loc["2018-01-01":]
tenors = [1, 2, 3, 5, 7, 10, 15, 20, 30]
cols = [f"SVENY{t:02d}" for t in tenors]
for c in cols:
    gsw[c] = pd.to_numeric(gsw[c], errors="coerce")
gsw = gsw[cols].dropna()

# 2. NY Fed SOFR & EFFR + FRED Target Range & 10Y TIPS
sofr = pull_nyfed("sofr")
effr = pull_nyfed("effr")
tar_u = pull_fred("DFEDTARU")
tar_l = pull_fred("DFEDTARL")
tips_10 = pull_fred("DFII10")

slope_10y2y_bps = (gsw["SVENY10"] - gsw["SVENY02"]) * 100.0
breakeven_10y = (gsw["SVENY10"] - tips_10).dropna()

panel = pd.DataFrame({
    "gsw_2y": gsw["SVENY02"],
    "gsw_10y": gsw["SVENY10"],
    "gsw_30y": gsw["SVENY30"],
    "slope_10y2y_bps": slope_10y2y_bps,
    "tips_10y": tips_10,
    "breakeven_10y": breakeven_10y,
    "target_upper": tar_u,
    "target_lower": tar_l,
    "sofr": sofr,
    "effr": effr,
}).loc["2018-01-01":].reset_index().rename(columns={"index": "date"})
pl.from_pandas(panel).write_parquet(DATA / "rates_yield_curve.parquet")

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


# Chart 1: Policy & SOFR/EFFR
fig_mp, ax = plt.subplots(figsize=(6.8, 3.8))
fig_pl = go.Figure()
start_p = max(sofr.index.min(), effr.index.min())
tu_s = tar_u.loc[start_p:].dropna()
tl_s = tar_l.loc[start_p:].dropna()
ax.fill_between(tu_s.index, tl_s.reindex(tu_s.index, method="ffill").values, tu_s.values, color=cs.TAN_LIGHT, alpha=0.8, label="FOMC Target Range")
ax.plot(sofr.index, sofr.values, color=cs.NAVY, linewidth=1.8, label="SOFR")
ax.plot(effr.index, effr.values, color=cs.TEAL, linewidth=1.6, linestyle="--", label="EFFR")
ax.set_ylabel("Percent")
ax.legend(loc="upper right", frameon=False)
fig_pl.add_trace(go.Scatter(x=tu_s.index, y=tu_s.values, name="Target Upper", line=dict(color=cs.TAN, width=1)))
fig_pl.add_trace(go.Scatter(x=tl_s.index, y=tl_s.reindex(tu_s.index, method="ffill").values, name="Target Lower", fill="tonexty", fillcolor="rgba(235,205,182,0.45)", line=dict(color=cs.TAN, width=1)))
fig_pl.add_trace(go.Scatter(x=sofr.index, y=sofr.values, name="SOFR", line=dict(color=cs.NAVY, width=2.2)))
fig_pl.add_trace(go.Scatter(x=effr.index, y=effr.values, name="EFFR", line=dict(color=cs.TEAL, width=2.0, dash="dash")))
fig_pl.update_layout(title="SOFR & EFFR vs. FOMC Target Range", yaxis_title="Percent")
save_dual("rates_policy_and_sofr", fig_pl, fig_mp)

# Chart 2: Yield Curve Shape (Latest vs 6m ago vs 12m ago)
dt_now = gsw.index[-1]
dt_6m = gsw.index[gsw.index <= dt_now - pd.DateOffset(months=6)][-1]
dt_12m = gsw.index[gsw.index <= dt_now - pd.DateOffset(months=12)][-1]
fig_mp, ax = plt.subplots(figsize=(6.8, 3.8))
fig_pl = go.Figure()
for lbl, dt_pt, col in [(f"Latest ({dt_now:%Y-%m-%d})", dt_now, cs.NAVY), (f"6M Ago ({dt_6m:%Y-%m-%d})", dt_6m, cs.TEAL), (f"12M Ago ({dt_12m:%Y-%m-%d})", dt_12m, cs.ORANGE)]:
    vals = [float(gsw.loc[dt_pt, f"SVENY{t:02d}"]) for t in tenors]
    ax.plot(tenors, vals, marker="o", color=col, linewidth=2.0, label=lbl)
    fig_pl.add_trace(go.Scatter(x=tenors, y=[round(v, 2) for v in vals], name=lbl, mode="lines+markers", line=dict(color=col, width=2.2)))
ax.set_xlabel("Maturity (Years)")
ax.set_ylabel("Zero-Coupon Yield (%)")
ax.legend(loc="lower right", frameon=False)
fig_pl.update_layout(title="GSW Zero-Coupon Treasury Yield Curve", xaxis_title="Years to Maturity", yaxis_title="Percent")
save_dual("rates_yield_curve_shape", fig_pl, fig_mp)

# Chart 3: 10Y-2Y Slope
fig_mp, ax = plt.subplots(figsize=(6.8, 3.8))
fig_pl = go.Figure()
ax.plot(slope_10y2y_bps.index, slope_10y2y_bps.values, color=cs.NAVY, linewidth=1.8, label="10Y - 2Y GSW Slope")
ax.axhline(0, color=cs.BASELINE, linewidth=1.0, linestyle="--")
ax.set_ylabel("Basis Points")
ax.legend(loc="upper left", frameon=False)
fig_pl.add_trace(go.Scatter(x=slope_10y2y_bps.index, y=slope_10y2y_bps.round(1).values, name="10Y-2Y Slope (bps)", line=dict(color=cs.NAVY, width=2.2)))
fig_pl.add_hline(y=0, line_dash="dash", line_color=cs.BASELINE)
fig_pl.update_layout(title="10Y–2Y Zero-Coupon Treasury Slope (bps)", yaxis_title="Basis Points")
save_dual("rates_slope_10y2y", fig_pl, fig_mp)

# Chart 4: Nominal vs TIPS Real Yield & Breakeven
fig_mp, ax = plt.subplots(figsize=(6.8, 3.8))
fig_pl = go.Figure()
nom10 = gsw["SVENY10"].loc["2019-01-01":]
real10 = tips_10.loc["2019-01-01":]
be10 = breakeven_10y.loc["2019-01-01":]
ax.plot(nom10.index, nom10.values, color=cs.NAVY, linewidth=1.8, label="10Y Nominal (GSW)")
ax.plot(real10.index, real10.values, color=cs.TEAL, linewidth=1.8, label="10Y TIPS Real")
ax.plot(be10.index, be10.values, color=cs.ORANGE, linewidth=1.8, label="10Y Implied Breakeven")
ax.axhline(0, color=cs.BASELINE, linewidth=1.0, linestyle="--")
ax.set_ylabel("Percent")
ax.legend(loc="upper left", frameon=False, ncol=3)
fig_pl.add_trace(go.Scatter(x=nom10.index, y=nom10.round(2).values, name="10Y Nominal", line=dict(color=cs.NAVY, width=2.0)))
fig_pl.add_trace(go.Scatter(x=real10.index, y=real10.round(2).values, name="10Y TIPS Real", line=dict(color=cs.TEAL, width=2.0)))
fig_pl.add_trace(go.Scatter(x=be10.index, y=be10.round(2).values, name="10Y Breakeven", line=dict(color=cs.ORANGE, width=2.0)))
fig_pl.update_layout(title="10Y Nominal, Real (TIPS), and Breakeven Yields", yaxis_title="Percent")
save_dual("rates_real_vs_breakeven", fig_pl, fig_mp)

# Table
sofr_now = round(float(sofr.iloc[-1]), 2)
effr_now = round(float(effr.iloc[-1]), 2)
tu_now = round(float(tar_u.iloc[-1]), 2)
tl_now = round(float(tar_l.iloc[-1]), 2)
mid_now = round((tu_now + tl_now) / 2.0, 2)
sofr_spread_bps = round((sofr_now - mid_now) * 100.0, 1)
y2_now = round(float(gsw.loc[dt_now, "SVENY02"]), 2)
y10_now = round(float(gsw.loc[dt_now, "SVENY10"]), 2)
y30_now = round(float(gsw.loc[dt_now, "SVENY30"]), 2)
slope_now = round(float(slope_10y2y_bps.iloc[-1]), 1)
slope_min = round(float(slope_10y2y_bps.loc["2022-01-01":].min()), 1)
tips_now = round(float(tips_10.iloc[-1]), 2)
be_now = round(float(breakeven_10y.iloc[-1]), 2)

table_rows = [
    {"metric": "target_mid", "description": "FOMC Target Midpoint", "value": mid_now, "unit": "pct"},
    {"metric": "sofr_now", "description": "SOFR (NY Fed)", "value": sofr_now, "unit": "pct"},
    {"metric": "effr_now", "description": "EFFR (NY Fed)", "value": effr_now, "unit": "pct"},
    {"metric": "gsw_2y", "description": "2Y Zero-Coupon Yield", "value": y2_now, "unit": "pct"},
    {"metric": "gsw_10y", "description": "10Y Zero-Coupon Yield", "value": y10_now, "unit": "pct"},
    {"metric": "gsw_30y", "description": "30Y Zero-Coupon Yield", "value": y30_now, "unit": "pct"},
    {"metric": "slope_10y2y", "description": "10Y-2Y Yield Slope", "value": slope_now, "unit": "bps"},
    {"metric": "tips_10y", "description": "10Y TIPS Real Yield", "value": tips_now, "unit": "pct"},
    {"metric": "breakeven_10y", "description": "10Y Implied Breakeven", "value": be_now, "unit": "pct"},
]
pd.DataFrame(table_rows).to_csv(TABLES / "rates_curve_indicators.csv", index=False)
tex_lines = [r"\begin{tabular}{lrl}", r"\toprule", r"Indicator & Value & Unit \\", r"\midrule"]
for r in table_rows:
    tex_lines.append(f"{r['description']} & {r['value']} & {r['unit']} \\\\")
tex_lines += [r"\bottomrule", r"\end{tabular}"]
(OUT / "rates_curve_indicators.tex").write_text("\n".join(tex_lines) + "\n", encoding="utf-8")

claim_defs = [
    ("policy_target", f"FOMC target midpoint sits at {mid_now}% ({tl_now}%–{tu_now}%)", f"The FOMC target range stands at [{tl_now}%](#target_lower)–[{tu_now}%](#target_upper) (midpoint [{mid_now}%](#target_mid)).", ["dataframe/rates_yield_curve"], {"target_lower": (tl_now, "pct"), "target_upper": (tu_now, "pct"), "target_mid": (mid_now, "pct")}),
    ("sofr_effr_rates", f"SOFR ({sofr_now}%) and EFFR ({effr_now}%) track inside the band", f"NY Fed SOFR prints at [{sofr_now}%](#sofr_now) ({sofr_spread_bps:+.1f} bps vs. midpoint) and EFFR at [{effr_now}%](#effr_now).", ["dataframe/rates_yield_curve"], {"sofr_now": (sofr_now, "pct"), "effr_now": (effr_now, "pct"), "sofr_spread_bps": (sofr_spread_bps, "bps")}),
    ("policy_transmission_check", f"SOFR ({sofr_now}%) sits {sofr_spread_bps:+.1f} bps from the {mid_now}% target midpoint", f"Overnight secured funding ([{sofr_now}%](#sofr_now)) sits [{sofr_spread_bps:+.1f} bps](#sofr_spread_bps) from the [{mid_now}%](#target_mid) FOMC midpoint.", ["claim/policy_target", "claim/sofr_effr_rates"], {"sofr_now": (sofr_now, "pct"), "sofr_spread_bps": (sofr_spread_bps, "bps"), "target_mid": (mid_now, "pct")}),
    ("gsw_curve_levels", f"GSW curve runs from {y2_now}% (2Y) to {y10_now}% (10Y) and {y30_now}% (30Y)", f"Zero-coupon Treasury yields stand at [{y2_now}%](#gsw_2y) (2Y), [{y10_now}%](#gsw_10y) (10Y), and [{y30_now}%](#gsw_30y) (30Y).", ["dataframe/rates_yield_curve"], {"gsw_2y": (y2_now, "pct"), "gsw_10y": (y10_now, "pct"), "gsw_30y": (y30_now, "pct")}),
    ("slope_10y2y", f"10Y–2Y slope stands at {slope_now:+.1f} bps after a {slope_min:.1f} bps trough", f"The 10Y–2Y GSW slope sits at [{slope_now:+.1f} bps](#slope_now), recovering from a [{slope_min:.1f} bps](#slope_min) cycle trough.", ["dataframe/rates_yield_curve"], {"slope_now": (slope_now, "bps"), "slope_min": (slope_min, "bps")}),
    ("curve_normalization_summary", f"Un-inverted {slope_now:+.1f} bps curve spans {y2_now}% to {y30_now}%", f"A [{slope_now:+.1f} bps](#slope_now) 10Y–2Y slope anchors yields from [{y2_now}%](#gsw_2y) (2Y) out to [{y30_now}%](#gsw_30y) (30Y).", ["claim/gsw_curve_levels", "claim/slope_10y2y"], {"slope_now": (slope_now, "bps"), "gsw_2y": (y2_now, "pct"), "gsw_30y": (y30_now, "pct")}),
    ("tips_real_yield", f"10Y TIPS real yield stands at {tips_now}%", f"The 10-year TIPS real yield sits at [{tips_now}%](#tips_10y).", ["dataframe/rates_yield_curve"], {"tips_10y": (tips_now, "pct")}),
    ("breakeven_inflation", f"10Y implied inflation breakeven sits at {be_now}%", f"Market-implied 10-year inflation breakeven stands at [{be_now}%](#breakeven_10y).", ["dataframe/rates_yield_curve"], {"breakeven_10y": (be_now, "pct")}),
    ("real_rate_regime", f"10Y nominal ({y10_now}%) splits into {tips_now}% real + {be_now}% breakeven", f"The [{y10_now}%](#gsw_10y) 10Y nominal yield reflects [{tips_now}%](#tips_10y) real return plus [{be_now}%](#breakeven_10y) breakeven inflation.", ["claim/tips_real_yield", "claim/breakeven_inflation"], {"gsw_10y": (y10_now, "pct"), "tips_10y": (tips_now, "pct"), "breakeven_10y": (be_now, "pct")}),
    ("long_end_anchors", f"30Y yield ({y30_now}%) reflects {tips_now}% real rates", f"Long-end Treasury pricing ([{y30_now}%](#gsw_30y) 30Y) embeds a [{tips_now}%](#tips_10y) real rate.", ["claim/gsw_curve_levels", "claim/tips_real_yield"], {"gsw_30y": (y30_now, "pct"), "tips_10y": (tips_now, "pct")}),
    ("short_vs_long_rates", f"SOFR ({sofr_now}%) vs. 10Y ({y10_now}%) sets front-to-long carry", f"Overnight SOFR at [{sofr_now}%](#sofr_now) compares against [{y10_now}%](#gsw_10y) at the 10-year point.", ["claim/sofr_effr_rates", "claim/gsw_curve_levels"], {"sofr_now": (sofr_now, "pct"), "gsw_10y": (y10_now, "pct")}),
    ("term_structure_summary", f"Policy at {mid_now}% leaves a {slope_now:+.1f} bps curve and {be_now}% breakeven", f"With policy at [{mid_now}%](#target_mid), the curve slopes [{slope_now:+.1f} bps](#slope_now) with [{be_now}%](#breakeven_10y) 10Y breakevens.", ["claim/policy_target", "claim/curve_normalization_summary", "claim/real_rate_regime"], {"target_mid": (mid_now, "pct"), "slope_now": (slope_now, "bps"), "breakeven_10y": (be_now, "pct")}),
]

# Write chartbook.toml before claims.write()

toml_parts = [
"""[project]
requires_chartbook = ">=0.7.0.dev0"
name = "Rates & Yield Curve"
description = "Tier 1 (Federal Reserve Board GSW, NY Fed, FRED H.15) — Policy rates, SOFR/EFFR, zero-coupon curve, and TIPS breakevens."
contributors = ["Jeremiah Bejarano", "FINM 32900"]
copyright = "2026"
os_compatibility = ["Windows", "Linux", "MacOS"]

[scripts]
build = "python src/build_rates_and_curve.py"

[dataframes.rates_yield_curve]
name = "Rates & Treasury Yield Curve Dataset"
description = "Public-domain GSW zero-coupon curve, NY Fed SOFR/EFFR, and FRED target/TIPS yields."
path = "./_data/rates_yield_curve.parquet"
date_col = "date"
sources = ["Federal Reserve Board (GSW, H.15)", "NY Fed Markets API"]
tags = ["Rates", "Treasuries"]

[tables.rates_curve_indicators]
name = "Rates & Yield Curve Summary Indicators"
description = "Latest policy, money-market, zero-coupon, and TIPS indicators."
path = "./_output/rates_curve_indicators.tex"
data_path = "./tables/rates_curve_indicators.csv"
key_cols = ["metric"]
depends_on = ["dataframe/rates_yield_curve"]
tags = ["Rates"]
"""
]

chart_meta = [
    ("rates_policy_and_sofr", "SOFR & EFFR vs. FOMC Target Range", "NY Fed SOFR and EFFR plotted against the FOMC target range.", "Percent"),
    ("rates_yield_curve_shape", "GSW Zero-Coupon Treasury Yield Curve", "Federal Reserve Board GSW zero-coupon curve: latest vs. 6m and 12m ago.", "Percent"),
    ("rates_slope_10y2y", "10Y–2Y Zero-Coupon Treasury Slope", "10-year minus 2-year GSW zero-coupon yield spread (bps).", "Basis Points"),
    ("rates_real_vs_breakeven", "10Y Nominal, Real (TIPS), and Breakeven Yields", "10Y GSW nominal yield decomposed into 10Y TIPS real yield and implied breakeven.", "Percent"),
]
for cid, cname, cdesc, cunit in chart_meta:
    toml_parts.append(f"""[charts.{cid}]
name = "{cname}"
description = "{cdesc}"
path = "./_output/{cid}.html"
preview_path = "./_output/{cid}.png"
depends_on = ["dataframe/rates_yield_curve"]
units = "{cunit}"
frequency = "Daily"
tags = ["Rates"]
""")

for cid, cname, cbody, cdeps, _ in claim_defs:
    toml_parts.append(f"""[claims.{cid}]
name = {json.dumps(cname)}
body = {json.dumps(cbody)}
depends_on = {json.dumps(cdeps)}
data_path = "./claims/{cid}.toml"
tags = ["Rates"]
""")

toml_parts.append("""[[policy.reviews]]
kinds = ["claim"]
scope = "definition"
min_count = 1
match = { reviewer_type = "human" }
label = "A person approved how the claim is defined"
""")

(ROOT / "chartbook.toml").write_text("\n".join(toml_parts), encoding="utf-8")
(ROOT / "README.md").write_text("# Rates & Yield Curve\n\nLive Federal Reserve Board (GSW, H.15) and NY Fed (SOFR, EFFR) rates and Treasury yield-curve pipeline.\n", encoding="utf-8")
for cid, _, _, _, vals in claim_defs:
    claims.write(cid, {k: claims.val(v, unit=u) for k, (v, u) in vals.items()})
print(f"Built rates_and_curve: {len(chart_meta)} charts, {len(claim_defs)} claims.")
