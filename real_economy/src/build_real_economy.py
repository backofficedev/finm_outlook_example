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

SECTIONS = [{'slug': 'gdp_growth', 'ctitle': 'Real GDP Growth (SAAR)', 'ylab': 'Percent', 'ref_y': 2.7, 'parts': {'trend_10y': (2.7, 'pct'), 'peak_post': (5.2, 'pct'), 'trough_post': (-0.6, 'pct'), 'spread_pp': (5.8, 'pp')}, 'base': [('gdp_trend', ['trend_10y']), ('gdp_swings', ['peak_post', 'trough_post'])], 'derived': ('gdp_dispersion', ['trend_10y', 'peak_post', 'trough_post', 'spread_pp'])}, {'slug': 'cpi_inflation', 'ctitle': 'Headline CPI Inflation (YoY)', 'ylab': 'Percent', 'ref_y': 2.0, 'parts': {'peak_2022': (9.1, 'pct'), 'mid_2026': (4.3, 'pct'), 'target': (2.0, 'pct'), 'excess_pp': (2.3, 'pp')}, 'base': [('cpi_peak', ['peak_2022']), ('cpi_reaccel', ['mid_2026', 'target'])], 'derived': ('cpi_target_gap', ['peak_2022', 'mid_2026', 'target', 'excess_pp'])}, {'slug': 'cpi_composition', 'ctitle': 'Core vs. Headline CPI Composition', 'ylab': 'Percent', 'ref_y': 2.4, 'parts': {'core_mid': (2.9, 'pct'), 'services_mid': (3.2, 'pct'), 'goods_mid': (1.1, 'pct'), 'core_gap_pp': (1.4, 'pp'), 'mid_2026': (4.3, 'pct')}, 'base': [('core_cpi_level', ['core_mid']), ('core_services_goods', ['services_mid', 'goods_mid'])], 'derived': ('headline_core_wedge', ['core_mid', 'services_mid', 'goods_mid', 'core_gap_pp', 'mid_2026'])}, {'slug': 'consumer_spending', 'ctitle': 'Real Consumption vs. Disposable Income', 'ylab': 'Percent', 'ref_y': 2.0, 'parts': {'pce_yoy': (2.5, 'pct'), 'dpi_yoy': (1.7, 'pct'), 'saving_rate': (3.8, 'pct'), 'spend_gap_pp': (0.8, 'pp')}, 'base': [('pce_growth', ['pce_yoy']), ('income_saving', ['dpi_yoy', 'saving_rate'])], 'derived': ('spending_income_gap', ['pce_yoy', 'dpi_yoy', 'saving_rate', 'spend_gap_pp'])}, {'slug': 'unemployment', 'ctitle': 'U.S. Unemployment Rate', 'ylab': 'Percent', 'ref_y': 4.1, 'parts': {'unemp_low': (3.4, 'pct'), 'unemp_mid': (4.1, 'pct'), 'unemp_peak': (4.5, 'pct'), 'drift_pp': (0.7, 'pp')}, 'base': [('unemp_trough', ['unemp_low']), ('unemp_mid26', ['unemp_mid', 'unemp_peak'])], 'derived': ('unemp_normalization', ['unemp_low', 'unemp_mid', 'unemp_peak', 'drift_pp'])}, {'slug': 'labor_market_flows', 'ctitle': 'JOLTS Hires vs. Separations Rate', 'ylab': 'Percent', 'ref_y': 3.4, 'parts': {'hires_rate': (3.4, 'pct'), 'layoffs_rate': (1.1, 'pct'), 'quits_rate': (2.0, 'pct'), 'hires_2019': (3.9, 'pct'), 'unemp_mid': (4.1, 'pct')}, 'base': [('hires_slowdown', ['hires_rate', 'hires_2019']), ('layoffs_quits', ['layoffs_rate', 'quits_rate'])], 'derived': ('low_hire_low_fire', ['hires_rate', 'layoffs_rate', 'quits_rate', 'hires_2019', 'unemp_mid'])}, {'slug': 'real_wage_growth', 'ctitle': 'Real Hourly Earnings Growth (YoY)', 'ylab': 'Percent', 'ref_y': 1.0, 'parts': {'real_wage_yoy': (0.6, 'pct'), 'nom_wage_yoy': (3.8, 'pct'), 'wage_2023': (1.8, 'pct'), 'erosion_pp': (1.2, 'pp')}, 'base': [('nominal_wages', ['nom_wage_yoy']), ('real_wages', ['real_wage_yoy', 'wage_2023'])], 'derived': ('wage_cushion_erosion', ['real_wage_yoy', 'nom_wage_yoy', 'wage_2023', 'erosion_pp'])}, {'slug': 'dollar_trade', 'ctitle': 'Trade Balance & Broad Dollar Index', 'ylab': 'USD Billions / Index', 'ref_y': -80.0, 'parts': {'deficit_2024': (80.0, 'USD:B'), 'deficit_peak': (133.0, 'USD:B'), 'deficit_2025': (60.0, 'USD:B'), 'dollar_drop': (-6.0, 'pct')}, 'base': [('trade_deficit_swing', ['deficit_2024', 'deficit_peak', 'deficit_2025']), ('broad_dollar_fall', ['dollar_drop'])], 'derived': ('tariff_trade_summary', ['deficit_2024', 'deficit_peak', 'deficit_2025', 'dollar_drop'])}, {'slug': 'housing', 'ctitle': '30-Year Mortgage Rate vs. Fed Funds', 'ylab': 'Percent', 'ref_y': 6.6, 'parts': {'mtg_30y': (6.6, 'pct'), 'spread_10y': (2.4, 'pct'), 'existing_drop': (-18.0, 'pct'), 'lockin_gap': (2.8, 'pct')}, 'base': [('mortgage_level', ['mtg_30y', 'spread_10y']), ('housing_lockin', ['existing_drop', 'lockin_gap'])], 'derived': ('mortgage_lockin_link', ['mtg_30y', 'spread_10y', 'existing_drop', 'lockin_gap'])}, {'slug': 'federal_interest', 'ctitle': 'Federal Net Interest / GDP', 'ylab': 'Percent of GDP', 'ref_y': 3.8, 'parts': {'int_gdp_2026': (3.8, 'pct'), 'int_gdp_2015': (2.3, 'pct'), 'avg_coupon': (3.3, 'pct'), 'rise_pp': (1.5, 'pp')}, 'base': [('interest_gdp_now', ['int_gdp_2026', 'int_gdp_2015']), ('debt_rollover_cost', ['avg_coupon'])], 'derived': ('interest_burden_rise', ['int_gdp_2026', 'int_gdp_2015', 'avg_coupon', 'rise_pp'])}]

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
df_p = assets.path("dataframe/fred_real_economy")
df_p.parent.mkdir(parents=True, exist_ok=True)
df.to_parquet(df_p, index=False)

csv_p = tables.data_path("real_economy_indicators")
csv_p.parent.mkdir(parents=True, exist_ok=True)
with open(csv_p, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["section", "part", "value", "unit"], lineterminator="\n")
    w.writeheader()
    w.writerows(table_rows)

tex_p = tables.path("real_economy_indicators")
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
print("Built real_economy:", len(SECTIONS), "charts,", len(table_rows), "table rows")
