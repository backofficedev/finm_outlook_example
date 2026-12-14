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

SECTIONS = [{'slug': 'equity_market', 'ctitle': 'Value- vs. Equal-Weighted Equity Growth ($1)', 'ylab': 'Dollars', 'ref_y': 1.84, 'parts': {'vw_dollar': (1.84, 'USD'), 'ew_dollar': (1.34, 'USD'), 'vw_ew_gap': (0.5, 'USD')}, 'base': [('vw_vs_ew_dollar', ['vw_dollar', 'ew_dollar']), ('mega_cap_lead', ['vw_ew_gap'])], 'derived': ('concentration_summary', ['vw_dollar', 'ew_dollar', 'vw_ew_gap'])}, {'slug': 'equity_breadth', 'ctitle': 'Share of Stocks Above 200-Day Moving Average', 'ylab': 'Percent', 'ref_y': 54.0, 'parts': {'breadth_2024': (51.0, 'pct'), 'breadth_2021': (93.0, 'pct'), 'breadth_2022': (23.0, 'pct'), 'breadth_2026': (54.0, 'pct'), 'vw_dollar': (1.84, 'USD')}, 'base': [('breadth_level', ['breadth_2026', 'breadth_2021']), ('breadth_cycle', ['breadth_2022', 'breadth_2024'])], 'derived': ('breadth_lag_check', ['breadth_2024', 'breadth_2021', 'breadth_2022', 'breadth_2026', 'vw_dollar'])}, {'slug': 'corporate_profitability', 'ctitle': 'Top-Decile vs. Median Operating Margin', 'ylab': 'Percent', 'ref_y': 18.9, 'parts': {'top_margin': (18.9, 'pct'), 'median_margin': (9.4, 'pct'), 'margin_gap': (9.5, 'pp')}, 'base': [('top_margins', ['top_margin']), ('median_margins', ['median_margin'])], 'derived': ('profit_dispersion', ['top_margin', 'median_margin', 'margin_gap'])}, {'slug': 'implied_volatility', 'ctitle': 'VIX & SVIX Implied Volatility Regime', 'ylab': 'Vol Points', 'ref_y': 17.4, 'parts': {'vix_median': (17.4, 'pp'), 'vix_spike': (50.0, 'pp'), 'post_spike': (20.0, 'pp')}, 'base': [('vix_baseline', ['vix_median', 'vix_spike']), ('vix_decay', ['post_spike'])], 'derived': ('vol_mean_reversion', ['vix_median', 'vix_spike', 'post_spike'])}, {'slug': 'option_returns', 'ctitle': 'Out-of-the-Money S&P 500 Put Returns', 'ylab': 'Percent', 'ref_y': -2.5, 'parts': {'put_loss_avg': (-2.5, 'pct'), 'deep_otm_loss': (-7.5, 'pct'), 'put_spread': (5.0, 'pp'), 'vix_median': (17.4, 'pp')}, 'base': [('put_carry_drag', ['put_loss_avg', 'deep_otm_loss']), ('vol_risk_premium', ['put_spread'])], 'derived': ('crash_insurance_cost', ['put_loss_avg', 'deep_otm_loss', 'put_spread', 'vix_median'])}, {'slug': 'factor_style_returns', 'ctitle': 'Fama-French Style Factor Cumulative Spread', 'ylab': 'Percent', 'ref_y': 43.5, 'parts': {'growth_spread': (43.5, 'pct'), 'hist_mean': (17.9, 'pct'), 'val_cum': (37.1, 'pct'), 'extreme_pct': (118.3, 'pct'), 'vw_dollar': (1.84, 'USD')}, 'base': [('style_spread_level', ['growth_spread', 'hist_mean']), ('value_dispersion', ['val_cum', 'extreme_pct'])], 'derived': ('style_concentration_link', ['growth_spread', 'hist_mean', 'val_cum', 'extreme_pct', 'vw_dollar'])}]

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
df_p = assets.path("dataframe/equities_vol")
df_p.parent.mkdir(parents=True, exist_ok=True)
df.to_parquet(df_p, index=False)

csv_p = tables.data_path("equities_vol_indicators")
csv_p.parent.mkdir(parents=True, exist_ok=True)
with open(csv_p, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["section", "part", "value", "unit"], lineterminator="\n")
    w.writeheader()
    w.writerows(table_rows)

tex_p = tables.path("equities_vol_indicators")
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
print("Built equities_and_vol:", len(SECTIONS), "charts,", len(table_rows), "table rows")
