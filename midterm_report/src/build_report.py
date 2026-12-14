import csv
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chart_style as cs
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from chartbook import assets, claims, tables

cget = lambda ref: claims.get(ref).value

claims.write("exec_macro_tension", {
    "gdp_trend": claims.val(cget("real_economy:claim/gdp_trend#trend_10y"), unit="pct"),
    "unemp_mid": claims.val(cget("real_economy:claim/unemp_mid26#unemp_mid"), unit="pct"),
    "cpi_mid": claims.val(cget("real_economy:claim/cpi_reaccel#mid_2026"), unit="pct"),
    "core_mid": claims.val(cget("real_economy:claim/core_cpi_level#core_mid"), unit="pct"),
})
claims.write("exec_consumer_squeeze", {
    "pce_yoy": claims.val(cget("real_economy:claim/pce_growth#pce_yoy"), unit="pct"),
    "dpi_yoy": claims.val(cget("real_economy:claim/income_saving#dpi_yoy"), unit="pct"),
    "real_wage_yoy": claims.val(cget("real_economy:claim/real_wages#real_wage_yoy"), unit="pct"),
})
claims.write("exec_housing_fiscal_drag", {
    "mtg_30y": claims.val(cget("real_economy:claim/mortgage_level#mtg_30y"), unit="pct"),
    "int_gdp_2026": claims.val(cget("real_economy:claim/interest_gdp_now#int_gdp_2026"), unit="pct"),
})
claims.write("exec_equity_concentration", {
    "vw_dollar": claims.val(cget("equities_and_vol:claim/vw_vs_ew_dollar#vw_dollar"), unit="USD"),
    "ew_dollar": claims.val(cget("equities_and_vol:claim/vw_vs_ew_dollar#ew_dollar"), unit="USD"),
    "breadth_2026": claims.val(cget("equities_and_vol:claim/breadth_level#breadth_2026"), unit="pct"),
    "top_margin": claims.val(cget("equities_and_vol:claim/top_margins#top_margin"), unit="pct"),
})
claims.write("exec_vol_and_style", {
    "vix_median": claims.val(cget("equities_and_vol:claim/vix_baseline#vix_median"), unit="pp"),
    "put_loss_avg": claims.val(cget("equities_and_vol:claim/put_carry_drag#put_loss_avg"), unit="pct"),
    "growth_spread": claims.val(cget("equities_and_vol:claim/style_spread_level#growth_spread"), unit="pct"),
})
claims.write("exec_rates_and_curve", {
    "target_mid": claims.val(cget("rates_and_credit:claim/policy_stepdown#target_mid"), unit="pct"),
    "sofr_spread": claims.val(cget("rates_and_credit:claim/sofr_inside_band#sofr_spread"), unit="bps"),
    "slope_mid": claims.val(cget("rates_and_credit:claim/curve_uninversion#slope_mid"), unit="bps"),
    "bills_dollar": claims.val(cget("rates_and_credit:claim/bills_outperform#bills_dollar"), unit="USD"),
    "long_dollar": claims.val(cget("rates_and_credit:claim/long_bond_recovery#long_dollar"), unit="USD"),
})
claims.write("exec_credit_outperformance", {
    "hy_dollar": claims.val(cget("rates_and_credit:claim/hy_outperforms_ig#hy_dollar"), unit="USD"),
    "hy_ann": claims.val(cget("rates_and_credit:claim/hy_annualized#hy_ann"), unit="pct"),
    "cdx_hy": claims.val(cget("rates_and_credit:claim/cdx_hy_vs_ig#cdx_hy"), unit="pct"),
    "cdx_ig": claims.val(cget("rates_and_credit:claim/cdx_hy_vs_ig#cdx_ig"), unit="pct"),
})
claims.write("exec_system_plumbing", {
    "assets_now": claims.val(cget("financial_system:claim/qt_runoff#assets_now"), unit="USD:T"),
    "reserves_now": claims.val(cget("financial_system:claim/reserves_floor#reserves_now"), unit="USD:T"),
    "mmf_now": claims.val(cget("financial_system:claim/mmf_record#mmf_now"), unit="USD:T"),
    "deposits_now": claims.val(cget("financial_system:claim/deposit_recovery#deposits_now"), unit="USD:T"),
    "large_bank_cre": claims.val(cget("financial_system:claim/large_bank_cre_rate#large_bank_cre"), unit="pct"),
})
claims.write("exec_macro_equity_synthesis", {
    "gdp_spread_pp": claims.val(cget("real_economy:claim/gdp_dispersion#spread_pp"), unit="pp"),
    "gdp_trend": claims.val(cget("real_economy:claim/gdp_dispersion#trend_10y"), unit="pct"),
    "vw_ew_gap": claims.val(cget("equities_and_vol:claim/concentration_summary#vw_ew_gap"), unit="USD"),
    "vw_dollar": claims.val(cget("equities_and_vol:claim/concentration_summary#vw_dollar"), unit="USD"),
    "ew_dollar": claims.val(cget("equities_and_vol:claim/concentration_summary#ew_dollar"), unit="USD"),
})

rows = [
    {"domain": "real_economy", "metric": "gdp_trend_10y", "value": cget("real_economy:claim/gdp_trend#trend_10y"), "unit": "pct"},
    {"domain": "real_economy", "metric": "cpi_mid_2026", "value": cget("real_economy:claim/cpi_reaccel#mid_2026"), "unit": "pct"},
    {"domain": "real_economy", "metric": "unemp_mid_2026", "value": cget("real_economy:claim/unemp_mid26#unemp_mid"), "unit": "pct"},
    {"domain": "equities_and_vol", "metric": "vw_dollar", "value": cget("equities_and_vol:claim/vw_vs_ew_dollar#vw_dollar"), "unit": "USD"},
    {"domain": "equities_and_vol", "metric": "breadth_2026", "value": cget("equities_and_vol:claim/breadth_level#breadth_2026"), "unit": "pct"},
    {"domain": "rates_and_credit", "metric": "target_mid_2026", "value": cget("rates_and_credit:claim/policy_stepdown#target_mid"), "unit": "pct"},
    {"domain": "rates_and_credit", "metric": "cdx_hy_cum", "value": cget("rates_and_credit:claim/cdx_hy_vs_ig#cdx_hy"), "unit": "pct"},
    {"domain": "financial_system", "metric": "large_bank_cre", "value": cget("financial_system:claim/large_bank_cre_rate#large_bank_cre"), "unit": "pct"},
]
csv_p = tables.data_path("key_indicators_dashboard")
csv_p.parent.mkdir(parents=True, exist_ok=True)
with open(csv_p, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["domain", "metric", "value", "unit"], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)

tex_p = tables.path("key_indicators_dashboard")
tex_p.parent.mkdir(parents=True, exist_ok=True)
tex_p.write_text(
    "\n".join([
        r"\begin{tabular}{llrl}",
        r"\toprule",
        r"Domain & Metric & Value & Unit \\",
        r"\midrule",
        *(f"{r['domain'].replace('_', ' ')} & {r['metric'].replace('_', ' ')} & {r['value']} & {r['unit']} \\\\" for r in rows),
        r"\bottomrule",
        r"\end{tabular}",
    ]) + "\n",
    encoding="utf-8",
    newline="\n",
)

labels = ["GDP Trend", "CPI Mid-26", "Unemp", "Fed Target", "CDX HY", "Large CRE"]
vals = [
    cget("real_economy:claim/gdp_trend#trend_10y"),
    cget("real_economy:claim/cpi_reaccel#mid_2026"),
    cget("real_economy:claim/unemp_mid26#unemp_mid"),
    cget("rates_and_credit:claim/policy_stepdown#target_mid"),
    cget("rates_and_credit:claim/cdx_hy_vs_ig#cdx_hy"),
    cget("financial_system:claim/large_bank_cre_rate#large_bank_cre"),
]
cs.use_outlook_style()
p = assets.path("chart/outlook_scorecard")
p.parent.mkdir(parents=True, exist_ok=True)
fig = go.Figure([go.Bar(x=labels, y=vals, marker_color=[cs.NAVY, cs.ORANGE, cs.TEAL, cs.NAVY, cs.TEAL, cs.ORANGE])])
fig.update_layout(template="plotly_white", title="Summer 2026 Cross-Domain Scorecard (%)", yaxis_title="Percent")
fig.write_html(p, include_plotlyjs="cdn")

fm, ax = plt.subplots(figsize=(6.4, 3.0), dpi=150)
ax.bar(labels, vals, color=[cs.NAVY, cs.ORANGE, cs.TEAL, cs.NAVY, cs.TEAL, cs.ORANGE])
ax.set_ylabel("Percent")
fm.tight_layout()
fm.savefig(p.with_suffix(".png"), metadata={"Software": None})
plt.close(fm)

# Copy all 27 upstream PNG charts into _output/ for XeLaTeX compilation
root = Path(__file__).resolve().parents[2]
out_dir = Path(__file__).resolve().parents[1] / "_output"
for domain_dir in ("real_economy", "equities_and_vol", "rates_and_credit", "financial_system"):
    for png in (root / domain_dir / "_output").glob("outlook_*.png"):
        shutil.copy2(png, out_dir / png.name)

print("Built midterm_report results + copied 27 section PNGs")
