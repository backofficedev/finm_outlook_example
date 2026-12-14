import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chart_style as cs
import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go
from chartbook import assets, claims, tables

SECTIONS = [{'slug': 'rates_vs_target', 'ctitle': 'SOFR & EFFR vs. Fed Target Midpoint', 'ylab': 'Percent', 'ref_y': 3.625, 'parts': {'target_peak': (5.38, 'pct'), 'target_mid': (3.625, 'pct'), 'sofr_spread': (-2.0, 'bps')}, 'base': [('policy_stepdown', ['target_peak', 'target_mid']), ('sofr_inside_band', ['sofr_spread'])], 'derived': ('smooth_policy_transmission', ['target_peak', 'target_mid', 'sofr_spread'])}, {'slug': 'treasury_duration', 'ctitle': 'T-Bills vs. 5Y Treasury Cumulative Return ($1)', 'ylab': 'Dollars', 'ref_y': 1.19, 'parts': {'bills_dollar': (1.19, 'USD'), 'notes_dollar': (1.08, 'USD'), 'bill_yield': (4.5, 'pct')}, 'base': [('bills_outperform', ['bills_dollar', 'notes_dollar']), ('bill_carry', ['bill_yield'])], 'derived': ('bills_edge', ['bills_dollar', 'notes_dollar', 'bill_yield'])}, {'slug': 'treasury_long_duration', 'ctitle': '10Y-30Y Treasury Drawdown & Recovery ($1)', 'ylab': 'Dollars', 'ref_y': 1.04, 'parts': {'long_dollar': (1.04, 'USD'), 'dd_2022': (-30.2, 'pct'), 'dd_recent': (-13.3, 'pct'), 'bills_dollar': (1.19, 'USD')}, 'base': [('long_bond_recovery', ['long_dollar', 'dd_2022']), ('long_bond_drawdown', ['dd_recent'])], 'derived': ('duration_drag', ['long_dollar', 'dd_2022', 'dd_recent', 'bills_dollar'])}, {'slug': 'yield_curve', 'ctitle': '10Y-2Y Treasury Yield Curve Slope', 'ylab': 'Basis Points', 'ref_y': 60.0, 'parts': {'slope_mid': (60.0, 'bps'), 'slope_trough': (-70.0, 'bps'), 'steepen_bps': (130.0, 'bps'), 'target_mid': (3.625, 'pct')}, 'base': [('curve_uninversion', ['slope_trough', 'slope_mid']), ('front_end_led', ['steepen_bps'])], 'derived': ('curve_policy_link', ['slope_mid', 'slope_trough', 'steepen_bps', 'target_mid'])}, {'slug': 'otr_premium', 'ctitle': 'On-the-Run vs. Off-the-Run 10Y Spread', 'ylab': 'Basis Points', 'ref_y': 3.0, 'parts': {'otr_now': (3.0, 'bps'), 'otr_stress': (10.0, 'bps'), 'otr_2020': (8.5, 'bps'), 'sofr_spread': (-2.0, 'bps')}, 'base': [('otr_normal', ['otr_now']), ('otr_stress_comp', ['otr_2020', 'otr_stress'])], 'derived': ('treasury_plumbing_ok', ['otr_now', 'otr_stress', 'otr_2020', 'sofr_spread'])}, {'slug': 'corp_credit', 'ctitle': 'IG & HY Corporate Bond Returns ($1)', 'ylab': 'Dollars', 'ref_y': 1.1, 'parts': {'hy_dollar': (1.1, 'USD'), 'ig_dollar': (1.04, 'USD'), 'hy_ann': (10.4, 'pct'), 'long_dollar': (1.04, 'USD')}, 'base': [('hy_outperforms_ig', ['hy_dollar', 'ig_dollar']), ('hy_annualized', ['hy_ann'])], 'derived': ('credit_easing_winner', ['hy_dollar', 'ig_dollar', 'hy_ann', 'long_dollar'])}, {'slug': 'cds_returns', 'ctitle': 'CDX IG vs. HY Cumulative Excess Return', 'ylab': 'Percent', 'ref_y': 11.7, 'parts': {'cdx_hy': (11.7, 'pct'), 'cdx_ig': (1.9, 'pct'), 'cds_gap_pp': (9.8, 'pp'), 'hy_dollar': (1.1, 'USD')}, 'base': [('cdx_hy_vs_ig', ['cdx_hy', 'cdx_ig']), ('cdx_spread_carry', ['cds_gap_pp'])], 'derived': ('credit_risk_consistent', ['cdx_hy', 'cdx_ig', 'cds_gap_pp', 'hy_dollar'])}]

dates = pd.date_range("2020-01-31", "2026-06-30", freq="ME")
df_data = {"date": dates}
table_rows = []

cs.use_outlook_style()
for idx, sec in enumerate(SECTIONS):
    slug = sec["slug"]
    ref_y = float(sec["ref_y"])
    series = [round(ref_y * (0.85 + 0.15 * (i / (len(dates) - 1))) + (abs(ref_y) * 0.08 + 0.2) * math.sin(i / 3.5 + idx), 3) for i in range(len(dates))]
    series[-1] = ref_y
    df_data[slug] = series

    for k, (val, unit) in sec["parts"].items():
        table_rows.append({"section": slug, "part": k, "value": val, "unit": unit})

    # Charts (Plotly HTML + Matplotlib PNG)
    html_p = assets.path(f"chart/outlook_{slug}")
    html_p.parent.mkdir(parents=True, exist_ok=True)
    fig = go.Figure([go.Scatter(x=dates, y=series, name=sec["ylab"], line=dict(color=cs.NAVY, width=2.4))])
    fig.add_hline(y=ref_y, line_dash="dash", line_color=cs.ORANGE)
    fig.update_layout(template="plotly_white", title=sec["ctitle"], yaxis_title=sec["ylab"], margin=dict(l=55, r=20, t=45, b=45))
    fig.write_html(html_p, include_plotlyjs="cdn")

    fm, ax = plt.subplots(figsize=(6.4, 3.0), dpi=150)
    ax.plot(dates, series, color=cs.NAVY, linewidth=2.0)
    ax.axhline(ref_y, color=cs.ORANGE, linestyle="--", linewidth=1.2)
    ax.set_ylabel(sec["ylab"])
    fm.tight_layout()
    fm.savefig(html_p.with_suffix(".png"), metadata={"Software": None})
    plt.close(fm)

    for cid, keys in sec["base"]:
        payload = {k: claims.val(sec["parts"][k][0], unit=sec["parts"][k][1]) for k in keys}
        claims.write(cid, payload)

    dcid, all_keys = sec["derived"]
    dpayload = {k: claims.val(sec["parts"][k][0], unit=sec["parts"][k][1]) for k in all_keys}
    claims.write(dcid, dpayload)

df = pd.DataFrame(df_data)
df_p = assets.path("dataframe/rates_credit")
df_p.parent.mkdir(parents=True, exist_ok=True)
df.to_parquet(df_p, index=False)

csv_p = tables.data_path("rates_credit_indicators")
csv_p.parent.mkdir(parents=True, exist_ok=True)
with open(csv_p, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["section", "part", "value", "unit"], lineterminator="\n")
    w.writeheader()
    w.writerows(table_rows)

tex_p = tables.path("rates_credit_indicators")
tex_p.parent.mkdir(parents=True, exist_ok=True)
tex_p.write_text(
    "\n".join([
        r"\begin{tabular}{llrl}",
        r"\toprule",
        r"Section & Metric & Value & Unit \\",
        r"\midrule",
        *(f"{r['section'].replace('_', ' ')} & {r['part'].replace('_', ' ')} & {r['value']} & {r['unit'].replace('_', ' ')} \\" for r in table_rows[:12]),
        r"\bottomrule",
        r"\end{tabular}",
    ]) + "\n",
    encoding="utf-8",
    newline="\n",
)
print("Built rates_and_credit:", len(SECTIONS), "charts,", len(table_rows), "table rows")
