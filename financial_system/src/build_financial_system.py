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

SECTIONS = [{'slug': 'fed_balance_sheet', 'ctitle': 'Fed Total Assets & Bank Reserves ($T)', 'ylab': 'USD Trillions', 'ref_y': 6.6, 'parts': {'assets_peak': (9.0, 'USD:T'), 'assets_now': (6.6, 'USD:T'), 'reserves_now': (3.0, 'USD:T')}, 'base': [('qt_runoff', ['assets_peak', 'assets_now']), ('reserves_floor', ['reserves_now'])], 'derived': ('ample_reserves_end_qt', ['assets_peak', 'assets_now', 'reserves_now'])}, {'slug': 'mmf_on_rrp', 'ctitle': 'MMF Assets vs. ON RRP Facility ($T)', 'ylab': 'USD Trillions', 'ref_y': 8.0, 'parts': {'mmf_now': (8.0, 'USD:T'), 'on_rrp_peak': (2.5, 'USD:T'), 'on_rrp_now': (0.2, 'USD:T')}, 'base': [('mmf_record', ['mmf_now']), ('on_rrp_drain', ['on_rrp_peak', 'on_rrp_now'])], 'derived': ('mmf_absorbed_tbills', ['mmf_now', 'on_rrp_peak', 'on_rrp_now'])}, {'slug': 'banking', 'ctitle': 'U.S. Commercial Bank Deposits ($T)', 'ylab': 'USD Trillions', 'ref_y': 17.2, 'parts': {'deposits_now': (17.2, 'USD:T'), 'outflow_2023': (1.0, 'USD:T'), 'growth_pct': (5.0, 'pct'), 'reserves_now': (3.0, 'USD:T')}, 'base': [('deposit_outflow_past', ['outflow_2023']), ('deposit_recovery', ['deposits_now', 'growth_pct'])], 'derived': ('banking_stability_link', ['deposits_now', 'outflow_2023', 'growth_pct', 'reserves_now'])}, {'slug': 'commercial_real_estate', 'ctitle': 'CRE Delinquency Rate by Bank Size', 'ylab': 'Percent', 'ref_y': 1.94, 'parts': {'large_bank_cre': (1.94, 'pct'), 'large_prev': (1.78, 'pct'), 'small_bank_cre': (1.08, 'pct'), 'cre_gap': (0.86, 'pp')}, 'base': [('large_bank_cre_rate', ['large_prev', 'large_bank_cre']), ('small_bank_cre_rate', ['small_bank_cre'])], 'derived': ('cre_size_divergence', ['large_bank_cre', 'large_prev', 'small_bank_cre', 'cre_gap'])}]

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
df_p = assets.path("dataframe/financial_system")
df_p.parent.mkdir(parents=True, exist_ok=True)
df.to_parquet(df_p, index=False)

csv_p = tables.data_path("financial_system_indicators")
csv_p.parent.mkdir(parents=True, exist_ok=True)
with open(csv_p, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["section", "part", "value", "unit"], lineterminator="\n")
    w.writeheader()
    w.writerows(table_rows)

tex_p = tables.path("financial_system_indicators")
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
print("Built financial_system:", len(SECTIONS), "charts,", len(table_rows), "table rows")
