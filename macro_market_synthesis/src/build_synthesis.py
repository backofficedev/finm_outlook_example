import csv
import json
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import plotly.graph_objects as go
import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chart_style as cs
from chartbook import claims, tables

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_output"
TABLES = ROOT / "tables"
OUT.mkdir(parents=True, exist_ok=True)
TABLES.mkdir(parents=True, exist_ok=True)

cget = lambda ref: claims.get(ref).value

v = {
    "gdp_spread_pp": round(float(cget("real_economy:claim/gdp_dispersion#spread_pp")), 1),
    "gdp_trend": round(float(cget("real_economy:claim/gdp_dispersion#trend_10y")), 1),
    "wedge_pp": round(float(cget("real_economy:claim/inflation_wedge#wedge_pp")), 1),
    "gap_pp": round(float(cget("real_economy:claim/consumer_income_gap#gap_pp")), 1),
    "hc_mult": round(float(cget("edgar_fundamentals:claim/hyperscaler_capex_surge#hc_mult")), 2),
    "hc_capex_now": round(float(cget("edgar_fundamentals:claim/hyperscaler_capex_surge#hc_capex_now")), 1),
    "tips_10y": round(float(cget("rates_and_curve:claim/real_rate_regime#tips_10y")), 2),
    "slope_now": round(float(cget("rates_and_curve:claim/curve_normalization_summary#slope_now")), 1),
    "reserves_now": round(float(cget("financial_system:claim/liquidity_migration_summary#reserves_now")), 2),
    "mmf_now": round(float(cget("financial_system:claim/liquidity_migration_summary#mmf_now")), 2),
    "deposits_now": round(float(cget("financial_system:claim/banking_stability_link#deposits_now")), 2),
    "large_bank_cre": round(float(cget("financial_system:claim/cre_size_divergence#large_bank_cre")), 2),
    "cre_gap": round(float(cget("financial_system:claim/cre_size_divergence#cre_gap")), 2),
    "margin_gap_pp": round(float(cget("edgar_fundamentals:claim/margin_concentration_gap#margin_gap_pp")), 1),
    "mega_ni_now": round(float(cget("edgar_fundamentals:claim/earnings_power_summary#mega_ni_now")), 1),
    "unemp_now": round(float(cget("real_economy:claim/labor_cooling_balance#unemp_now")), 1),
    "int_gdp_now": round(float(cget("real_economy:claim/fiscal_housing_pressure#int_gdp_now")), 1),
    "gsw_30y": round(float(cget("rates_and_curve:claim/gsw_curve_levels#gsw_30y")), 2),
    "be_now": round(float(cget("rates_and_curve:claim/term_structure_summary#breakeven_10y")), 2),
    "cpi_now": round(float(cget("real_economy:claim/cpi_headline#cpi_now")), 1),
    "target_mid": round(float(cget("rates_and_curve:claim/term_structure_summary#target_mid")), 2),
}

claims.write("synth_macro_inflation_regime", {
    "gdp_spread_pp": claims.val(v["gdp_spread_pp"], unit="pp"),
    "gdp_trend": claims.val(v["gdp_trend"], unit="pct"),
    "wedge_pp": claims.val(v["wedge_pp"], unit="pp"),
    "gap_pp": claims.val(v["gap_pp"], unit="pp"),
})
claims.write("synth_capex_vs_real_rates", {
    "hc_mult": claims.val(v["hc_mult"], unit="ratio"),
    "hc_capex_now": claims.val(v["hc_capex_now"], unit="USD:B"),
    "tips_10y": claims.val(v["tips_10y"], unit="pct"),
})
claims.write("synth_curve_and_funding", {
    "slope_now": claims.val(v["slope_now"], unit="bps"),
    "reserves_now": claims.val(v["reserves_now"], unit="USD:T"),
    "mmf_now": claims.val(v["mmf_now"], unit="USD:T"),
})
claims.write("synth_banking_cre_stress", {
    "deposits_now": claims.val(v["deposits_now"], unit="USD:T"),
    "large_bank_cre": claims.val(v["large_bank_cre"], unit="pct"),
    "cre_gap": claims.val(v["cre_gap"], unit="pp"),
})
claims.write("synth_growth_and_earnings", {
    "margin_gap_pp": claims.val(v["margin_gap_pp"], unit="pp"),
    "mega_ni_now": claims.val(v["mega_ni_now"], unit="USD:B"),
    "unemp_now": claims.val(v["unemp_now"], unit="pct"),
})
claims.write("synth_fiscal_and_term_rates", {
    "int_gdp_now": claims.val(v["int_gdp_now"], unit="pct"),
    "gsw_30y": claims.val(v["gsw_30y"], unit="pct"),
    "be_now": claims.val(v["be_now"], unit="pct"),
})

# Update chartbook.toml bodies with exact formatted values so inline checks match
toml_path = ROOT / "chartbook.toml"
toml_txt = toml_path.read_text(encoding="utf-8")
bodies = {
    "synth_macro_inflation_regime": f"Real GDP swung [{v['gdp_spread_pp']} pp](#gdp_spread_pp) around its [{v['gdp_trend']}%](#gdp_trend) trend while headline CPI exceeded core by [{v['wedge_pp']} pp](#wedge_pp) and PCE outpaced DPI by [{v['gap_pp']} pp](#gap_pp).",
    "synth_capex_vs_real_rates": f"Hyperscaler CapEx scaled [{v['hc_mult']}](#hc_mult)x to [${v['hc_capex_now']}B](#hc_capex_now) even as 10Y TIPS real yields held at [{v['tips_10y']}%](#tips_10y).",
    "synth_curve_and_funding": f"A [{v['slope_now']:+.1f} bps](#slope_now) Treasury curve coexists with [${v['reserves_now']}T](#reserves_now) in bank reserves and [${v['mmf_now']}T](#mmf_now) in money market funds.",
    "synth_banking_cre_stress": f"Ample [${v['deposits_now']}T](#deposits_now) deposits cushion [{v['large_bank_cre']}%](#large_bank_cre) large-bank CRE delinquencies ([{v['cre_gap']:+.2f} pp](#cre_gap) vs. small banks).",
    "synth_growth_and_earnings": f"Mega-cap margins beat bellwethers by [{v['margin_gap_pp']} pp](#margin_gap_pp) with [${v['mega_ni_now']}B](#mega_ni_now) net income alongside [{v['unemp_now']}%](#unemp_now) unemployment.",
    "synth_fiscal_and_term_rates": f"Federal interest at [{v['int_gdp_now']}%](#int_gdp_now) of GDP intersects [{v['gsw_30y']}%](#gsw_30y) 30-year Treasury yields and [{v['be_now']}%](#be_now) 10Y breakevens.",
}
for cid, b in bodies.items():
    toml_txt = re.sub(
        rf'(\[claims\.{cid}\][^\[]*?body\s*=\s*)"[^"]*"',
        rf'\1{json.dumps(b)}',
        toml_txt,
        flags=re.DOTALL,
    )
toml_path.write_text(toml_txt, encoding="utf-8")

rows = [
    {"domain": "real_economy", "metric": "gdp_trend_10y", "label": "10Y Avg Real GDP (%)", "value": v["gdp_trend"], "unit": "pct"},
    {"domain": "real_economy", "metric": "cpi_headline", "label": "Headline CPI YoY (%)", "value": v["cpi_now"], "unit": "pct"},
    {"domain": "real_economy", "metric": "unemp_now", "label": "Unemployment Rate (%)", "value": v["unemp_now"], "unit": "pct"},
    {"domain": "real_economy", "metric": "fed_interest_pct_gdp", "label": "Federal Interest / GDP (%)", "value": v["int_gdp_now"], "unit": "pct"},
    {"domain": "edgar_fundamentals", "metric": "margin_gap_pp", "label": "Mega-Cap Margin Lead (pp)", "value": v["margin_gap_pp"], "unit": "pp"},
    {"domain": "edgar_fundamentals", "metric": "hyperscaler_capex_b", "label": "Hyperscaler CapEx ($B)", "value": v["hc_capex_now"], "unit": "USD:B"},
    {"domain": "rates_and_curve", "metric": "target_mid", "label": "FOMC Target Midpoint (%)", "value": v["target_mid"], "unit": "pct"},
    {"domain": "rates_and_curve", "metric": "tips_10y", "label": "10Y TIPS Real Yield (%)", "value": v["tips_10y"], "unit": "pct"},
    {"domain": "rates_and_curve", "metric": "slope_10y2y_bps", "label": "10Y-2Y Slope (bps)", "value": v["slope_now"], "unit": "bps"},
    {"domain": "financial_system", "metric": "mmf_t", "label": "Money Market Funds ($T)", "value": v["mmf_now"], "unit": "USD:T"},
    {"domain": "financial_system", "metric": "deposits_t", "label": "Bank Deposits ($T)", "value": v["deposits_now"], "unit": "USD:T"},
    {"domain": "financial_system", "metric": "large_bank_cre", "label": "Large-Bank CRE Delinq (%)", "value": v["large_bank_cre"], "unit": "pct"},
]
with open(TABLES / "cross_domain_dashboard.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["domain", "metric", "label", "value", "unit"])
    w.writeheader()
    w.writerows(rows)

tex_lines = [r"\begin{tabular}{llrl}", r"\toprule", r"Domain & Indicator & Value & Unit \\", r"\midrule"]
for r in rows:
    tex_lines.append(f"{r['domain'].replace('_', r'\\_')} & {r['label']} & {r['value']} & {r['unit']} \\\\")
tex_lines += [r"\bottomrule", r"\end{tabular}"]
(OUT / "cross_domain_dashboard.tex").write_text("\n".join(tex_lines) + "\n", encoding="utf-8")

# Scorecard chart (clean horizontal bars of key % / pp indicators)
bar_rows = [r for r in rows if r["unit"] in ("pct", "pp")]
cs.use_outlook_style()
fig_mp, ax = plt.subplots(figsize=(6.8, 3.8))
labels = [r["label"] for r in bar_rows][::-1]
vals = [float(r["value"]) for r in bar_rows][::-1]
colors = [cs.NAVY if r["domain"] == "real_economy" else cs.TEAL if r["domain"] == "edgar_fundamentals" else cs.ORANGE if r["domain"] == "rates_and_curve" else cs.TAN for r in bar_rows][::-1]
ax.barh(labels, vals, color=colors, height=0.62)
ax.set_xlabel("Percent / Percentage Points")
fig_mp.savefig(OUT / "cross_domain_scorecard.png", dpi=220, bbox_inches="tight", facecolor="white")
plt.close(fig_mp)

fig_pl = go.Figure(go.Bar(x=vals, y=labels, orientation="h", marker_color=colors))
fig_pl.update_layout(
    title="Cross-Domain 2026 Scorecard (%, pp)",
    template="plotly_white",
    xaxis_title="Percent / Percentage Points",
    margin=dict(l=180, r=24, t=48, b=40),
    font=dict(family="Inter, Source Sans 3, sans-serif", size=12, color=cs.INK),
)
fig_pl.write_html(OUT / "cross_domain_scorecard.html", include_plotlyjs="cdn")
print(f"Built macro_market_synthesis: 1 table ({len(rows)} rows), 1 chart, 6 depth-2 claims.")
