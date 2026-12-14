import json
import re
import shutil
import sys
from pathlib import Path

from chartbook import claims

ROOT = Path(__file__).resolve().parent.parent
WS = ROOT.parent
OUT = ROOT / "_output"
NOTES = ROOT / "notes"
REPORTS = ROOT / "reports"
for d in (OUT, NOTES, REPORTS):
    d.mkdir(parents=True, exist_ok=True)

cget = lambda ref: claims.get(ref).value

v = {
    "gdp_spread_pp": round(float(cget("macro_market_synthesis:claim/synth_macro_inflation_regime#gdp_spread_pp")), 1),
    "gdp_trend": round(float(cget("macro_market_synthesis:claim/synth_macro_inflation_regime#gdp_trend")), 1),
    "gdp_latest": round(float(cget("real_economy:claim/gdp_trend#gdp_latest")), 1),
    "gdp_peak": round(float(cget("real_economy:claim/gdp_swings#peak_post")), 1),
    "gdp_trough": round(float(cget("real_economy:claim/gdp_swings#trough_post")), 1),
    "cpi_now": round(float(cget("real_economy:claim/cpi_headline#cpi_now")), 1),
    "cpi_peak": round(float(cget("real_economy:claim/cpi_headline#cpi_peak")), 1),
    "core_now": round(float(cget("real_economy:claim/cpi_core_energy#core_now")), 1),
    "energy_now": round(float(cget("real_economy:claim/cpi_core_energy#energy_now")), 1),
    "wedge_pp": round(float(cget("macro_market_synthesis:claim/synth_macro_inflation_regime#wedge_pp")), 1),
    "pce_now": round(float(cget("real_economy:claim/pce_growth#pce_yoy")), 1),
    "dpi_now": round(float(cget("real_economy:claim/dpi_growth#dpi_yoy")), 1),
    "gap_pp": round(float(cget("macro_market_synthesis:claim/synth_macro_inflation_regime#gap_pp")), 1),
    "unemp_now": round(float(cget("real_economy:claim/unemp_level#unemp_now")), 1),
    "unemp_low": round(float(cget("real_economy:claim/unemp_level#unemp_low")), 1),
    "hires_now": round(float(cget("real_economy:claim/jolts_flows#hires_now")), 1),
    "quits_now": round(float(cget("real_economy:claim/jolts_flows#quits_now")), 1),
    "layoffs_now": round(float(cget("real_economy:claim/jolts_flows#layoffs_now")), 1),
    "hq_ratio": round(float(cget("real_economy:claim/labor_cooling_balance#hq_ratio")), 2),
    "rw_now": round(float(cget("real_economy:claim/real_wages#real_wage_yoy")), 1),
    "nw_now": round(float(cget("real_economy:claim/real_wages#nom_wage_yoy")), 1),
    "dollar_now": round(float(cget("real_economy:claim/dollar_and_trade#dollar_now")), 1),
    "trade_bal": round(float(cget("real_economy:claim/dollar_and_trade#trade_bal")), 1),
    "houst_now": round(float(cget("real_economy:claim/housing_activity#houst_now")), 2),
    "permit_now": round(float(cget("real_economy:claim/housing_activity#permit_now")), 2),
    "int_gdp_now": round(float(cget("real_economy:claim/federal_interest#int_gdp_now")), 1),
    "int_rise_pp": round(float(cget("real_economy:claim/federal_interest#int_rise_pp")), 1),
    "mega_rev_now": round(float(cget("edgar_fundamentals:claim/megacap_revenue_now#mega_rev_now")), 1),
    "mega_rev_pct": round(float(cget("edgar_fundamentals:claim/megacap_revenue_now#mega_rev_pct")), 1),
    "bell_rev_pct": round(float(cget("edgar_fundamentals:claim/bellwether_revenue_growth#bell_rev_pct")), 1),
    "mega_margin": round(float(cget("edgar_fundamentals:claim/megacap_op_margin#mega_margin")), 1),
    "bell_margin": round(float(cget("edgar_fundamentals:claim/bellwether_op_margin#bell_margin")), 1),
    "margin_gap_pp": round(float(cget("macro_market_synthesis:claim/synth_growth_and_earnings#margin_gap_pp")), 1),
    "hc_capex_now": round(float(cget("macro_market_synthesis:claim/synth_capex_vs_real_rates#hc_capex_now")), 1),
    "hc_capex_base": round(float(cget("edgar_fundamentals:claim/hyperscaler_capex_now#hc_capex_base")), 1),
    "hc_mult": round(float(cget("macro_market_synthesis:claim/synth_capex_vs_real_rates#hc_mult")), 2),
    "mega_ni_now": round(float(cget("macro_market_synthesis:claim/synth_growth_and_earnings#mega_ni_now")), 1),
    "mega_ni_base": round(float(cget("edgar_fundamentals:claim/megacap_net_income#mega_ni_base")), 1),
    "nvda_ni": round(float(cget("edgar_fundamentals:claim/nvidia_net_income#nvda_ni")), 1),
    "target_mid": round(float(cget("rates_and_curve:claim/policy_target#target_mid")), 2),
    "target_lower": round(float(cget("rates_and_curve:claim/policy_target#target_lower")), 2),
    "target_upper": round(float(cget("rates_and_curve:claim/policy_target#target_upper")), 2),
    "sofr_now": round(float(cget("rates_and_curve:claim/sofr_effr_rates#sofr_now")), 2),
    "effr_now": round(float(cget("rates_and_curve:claim/sofr_effr_rates#effr_now")), 2),
    "sofr_spread_bps": round(float(cget("rates_and_curve:claim/sofr_effr_rates#sofr_spread_bps")), 1),
    "gsw_2y": round(float(cget("rates_and_curve:claim/gsw_curve_levels#gsw_2y")), 2),
    "gsw_10y": round(float(cget("rates_and_curve:claim/gsw_curve_levels#gsw_10y")), 2),
    "gsw_30y": round(float(cget("macro_market_synthesis:claim/synth_fiscal_and_term_rates#gsw_30y")), 2),
    "slope_now": round(float(cget("macro_market_synthesis:claim/synth_curve_and_funding#slope_now")), 1),
    "slope_min": round(float(cget("rates_and_curve:claim/slope_10y2y#slope_min")), 1),
    "tips_10y": round(float(cget("macro_market_synthesis:claim/synth_capex_vs_real_rates#tips_10y")), 2),
    "be_now": round(float(cget("macro_market_synthesis:claim/synth_fiscal_and_term_rates#be_now")), 2),
    "assets_now": round(float(cget("financial_system:claim/qt_runoff#assets_now")), 2),
    "assets_peak": round(float(cget("financial_system:claim/qt_runoff#assets_peak")), 2),
    "reserves_now": round(float(cget("macro_market_synthesis:claim/synth_curve_and_funding#reserves_now")), 2),
    "mmf_now": round(float(cget("macro_market_synthesis:claim/synth_curve_and_funding#mmf_now")), 2),
    "rrp_now": round(float(cget("financial_system:claim/mmf_record#rrp_now")), 2),
    "rrp_peak": round(float(cget("financial_system:claim/mmf_record#rrp_peak")), 2),
    "deposits_now": round(float(cget("macro_market_synthesis:claim/synth_banking_cre_stress#deposits_now")), 2),
    "credit_now": round(float(cget("financial_system:claim/bank_credit_scale#credit_now")), 2),
    "large_bank_cre": round(float(cget("macro_market_synthesis:claim/synth_banking_cre_stress#large_bank_cre")), 2),
    "small_bank_cre": round(float(cget("financial_system:claim/small_bank_cre_rate#small_bank_cre")), 2),
    "cre_gap": round(float(cget("macro_market_synthesis:claim/synth_banking_cre_stress#cre_gap")), 2),
}

# Write 4 depth-3 executive claims
claims.write("exec_macro_and_earnings", {
    "gdp_spread_pp": claims.val(v["gdp_spread_pp"], unit="pp"),
    "gdp_trend": claims.val(v["gdp_trend"], unit="pct"),
    "wedge_pp": claims.val(v["wedge_pp"], unit="pp"),
    "margin_gap_pp": claims.val(v["margin_gap_pp"], unit="pp"),
    "mega_ni_now": claims.val(v["mega_ni_now"], unit="USD:B"),
})
claims.write("exec_ai_capex_and_rates", {
    "hc_mult": claims.val(v["hc_mult"], unit="ratio"),
    "hc_capex_now": claims.val(v["hc_capex_now"], unit="USD:B"),
    "tips_10y": claims.val(v["tips_10y"], unit="pct"),
    "gsw_30y": claims.val(v["gsw_30y"], unit="pct"),
    "int_gdp_now": claims.val(v["int_gdp_now"], unit="pct"),
})
claims.write("exec_curve_and_plumbing", {
    "slope_now": claims.val(v["slope_now"], unit="bps"),
    "reserves_now": claims.val(v["reserves_now"], unit="USD:T"),
    "mmf_now": claims.val(v["mmf_now"], unit="USD:T"),
    "deposits_now": claims.val(v["deposits_now"], unit="USD:T"),
    "large_bank_cre": claims.val(v["large_bank_cre"], unit="pct"),
})
claims.write("exec_2026_outlook_pillar", {
    "gdp_trend": claims.val(v["gdp_trend"], unit="pct"),
    "mega_ni_now": claims.val(v["mega_ni_now"], unit="USD:B"),
    "tips_10y": claims.val(v["tips_10y"], unit="pct"),
    "deposits_now": claims.val(v["deposits_now"], unit="USD:T"),
})

toml_path = ROOT / "chartbook.toml"
toml_txt = toml_path.read_text(encoding="utf-8")
bodies = {
    "exec_macro_and_earnings": f"Real GDP swung [{v['gdp_spread_pp']} pp](#gdp_spread_pp) around its [{v['gdp_trend']}%](#gdp_trend) trend with a [{v['wedge_pp']} pp](#wedge_pp) inflation wedge, while mega-cap margins beat bellwethers by [{v['margin_gap_pp']} pp](#margin_gap_pp) on [${v['mega_ni_now']}B](#mega_ni_now) net income.",
    "exec_ai_capex_and_rates": f"Hyperscaler CapEx scaled [{v['hc_mult']}](#hc_mult)x to [${v['hc_capex_now']}B](#hc_capex_now) even as 10Y TIPS held at [{v['tips_10y']}%](#tips_10y), 30Y yields reached [{v['gsw_30y']}%](#gsw_30y), and federal interest hit [{v['int_gdp_now']}%](#int_gdp_now) of GDP.",
    "exec_curve_and_plumbing": f"A [{v['slope_now']:+.1f} bps](#slope_now) 10Y-2Y curve pairs with [${v['reserves_now']}T](#reserves_now) reserves, [${v['mmf_now']}T](#mmf_now) MMFs, and [${v['deposits_now']}T](#deposits_now) deposits cushioning [{v['large_bank_cre']}%](#large_bank_cre) large-bank CRE delinquencies.",
    "exec_2026_outlook_pillar": f"Growth ([{v['gdp_trend']}%](#gdp_trend) trend) and [${v['mega_ni_now']}B](#mega_ni_now) mega-cap profits co-exist with [{v['tips_10y']}%](#tips_10y) real rates and [${v['deposits_now']}T](#deposits_now) bank deposits.",
}
for cid, b in bodies.items():
    toml_txt = re.sub(
        rf'(\[claims\.{cid}\][^\[]*?body\s*=\s*)"[^"]*"',
        rf'\1{json.dumps(b)}',
        toml_txt,
        flags=re.DOTALL,
    )
toml_path.write_text(toml_txt, encoding="utf-8")

# Copy all 22 Tier-1 PNGs + cross_domain_scorecard.png into midterm_report/_output/
for p in ("real_economy", "edgar_fundamentals", "rates_and_curve", "financial_system", "macro_market_synthesis"):
    for png in (WS / p / "_output").glob("*.png"):
        shutil.copy2(png, OUT / png.name)

# Build 5 rich inline-linked Markdown notes
(NOTES / "executive_summary.md").write_text(f"""# Executive Summary: 2026 Economic & Market Outlook

This briefing synthesizes a **3-tier, 6-pipeline ChartBook network** built entirely on live public-domain data (**FRED**, **SEC EDGAR XBRL**, **Federal Reserve Board GSW & H.15**, **NY Fed Markets API**, and **OFR Short-Term Funding Monitor**).

- **Real Economy (FRED):** Real GDP averaged [{v['gdp_trend']}%](cb:real_economy:claim/gdp_trend#trend_10y) over the past decade ([{v['gdp_latest']}%](cb:real_economy:claim/gdp_trend#gdp_latest) latest), while headline CPI stands at [{v['cpi_now']}%](cb:real_economy:claim/cpi_headline#cpi_now) vs. [{v['core_now']}%](cb:real_economy:claim/cpi_core_energy#core_now) core, unemployment is [{v['unemp_now']}%](cb:real_economy:claim/unemp_level#unemp_now), and federal interest outlays reached [{v['int_gdp_now']}%](cb:real_economy:claim/federal_interest#int_gdp_now) of GDP.
- **Corporate Fundamentals (SEC EDGAR):** Across 10-K filings, six mega-cap tech leaders generated [${v['mega_rev_now']}B](cb:edgar_fundamentals:claim/megacap_revenue_now#mega_rev_now) in revenue and [${v['mega_ni_now']}B](cb:edgar_fundamentals:claim/megacap_net_income#mega_ni_now) in net income with a [{v['margin_gap_pp']} pp](cb:edgar_fundamentals:claim/margin_concentration_gap#margin_gap_pp) operating margin lead over broad bellwethers, while hyperscaler CapEx scaled [{v['hc_mult']}](cb:edgar_fundamentals:claim/hyperscaler_capex_surge#hc_mult)x to [${v['hc_capex_now']}B](cb:edgar_fundamentals:claim/hyperscaler_capex_now#hc_capex_now).
- **Rates & Yield Curve (Fed & NY Fed):** With the FOMC target midpoint at [{v['target_mid']}%](cb:rates_and_curve:claim/policy_target#target_mid), SOFR prints at [{v['sofr_now']}%](cb:rates_and_curve:claim/sofr_effr_rates#sofr_now), the 10Y–2Y GSW slope sits at [{v['slope_now']:+.1f} bps](cb:rates_and_curve:claim/slope_10y2y#slope_now), and 10Y TIPS real yields hold at [{v['tips_10y']}%](cb:rates_and_curve:claim/tips_real_yield#tips_10y).
- **Financial System (OFR & Fed):** Fed assets sit at [${v['assets_now']}T](cb:financial_system:claim/qt_runoff#assets_now) and bank reserves at [${v['reserves_now']}T](cb:financial_system:claim/reserves_floor#reserves_now), OFR reports [${v['mmf_now']}T](cb:financial_system:claim/mmf_record#mmf_now) in money market funds as ON RRP drained to [${v['rrp_now']}T](cb:financial_system:claim/mmf_record#rrp_now), commercial bank deposits stand at [${v['deposits_now']}T](cb:financial_system:claim/deposit_recovery#deposits_now), and top-100 bank CRE delinquencies are [{v['large_bank_cre']}%](cb:financial_system:claim/large_bank_cre_rate#large_bank_cre).

![Cross-Domain Public-Data Dashboard](cb:macro_market_synthesis:table/cross_domain_dashboard)

![Cross-Domain 2026 Scorecard](cb:macro_market_synthesis:chart/cross_domain_scorecard)

![2026 Outlook: Resilient growth, AI CapEx concentration, and ample bank liquidity](cb:claim/exec_2026_outlook_pillar)

## Full Report Sections
- [Part 01: The Real Economy (FRED)](cb:note/part1_real_economy)
- [Part 02: Corporate Fundamentals (SEC EDGAR)](cb:note/part2_edgar_fundamentals)
- [Part 03: Rates & Yield Curve (Fed & NY Fed)](cb:note/part3_rates_and_curve)
- [Part 04: The Financial System (OFR & Fed)](cb:note/part4_financial_system)
""", encoding="utf-8")

(NOTES / "part1_real_economy.md").write_text(f"""# Part 01: The Real Economy (FRED)

Macroeconomic growth, headline vs. core inflation, consumer spending, labor market cooling, real wages, trade & the dollar, housing, and federal interest outlays — all pulled live from BEA, BLS, Census, and Federal Reserve Board releases on FRED.

![Real Economy Summary Indicators](cb:real_economy:table/real_economy_indicators)

## Section 1: Growth Keeps Returning to Trend

Over the past decade, quarterly U.S. real GDP growth averaged [{v['gdp_trend']}%](cb:real_economy:claim/gdp_trend#trend_10y) annualized, with the latest reading at [{v['gdp_latest']}%](cb:real_economy:claim/gdp_trend#gdp_latest). After 2021, quarterly growth swung from [{v['gdp_peak']}%](cb:real_economy:claim/gdp_swings#peak_post) to [{v['gdp_trough']}%](cb:real_economy:claim/gdp_swings#trough_post)—a [{v['gdp_span'] if 'gdp_span' in v else v['gdp_spread_pp']} pp](cb:real_economy:claim/gdp_dispersion#spread_pp) span—yet repeatedly reverted toward its long-run trend.

![Real GDP Growth (SAAR)](cb:real_economy:chart/outlook_gdp_growth)

## Section 2: Headline vs. Core Inflation

Headline CPI inflation stands at [{v['cpi_now']}%](cb:real_economy:claim/cpi_headline#cpi_now) year over year, well below its [{v['cpi_peak']}%](cb:real_economy:claim/cpi_headline#cpi_peak) 2022 cycle peak. Core CPI (excluding food and energy) remains at [{v['core_now']}%](cb:real_economy:claim/cpi_core_energy#core_now), leaving a [{v['wedge_pp']} pp](cb:real_economy:claim/inflation_wedge#wedge_pp) headline-minus-core inflation wedge.

![Headline vs. Core CPI Inflation](cb:real_economy:chart/outlook_cpi_inflation)

## Section 3: CPI Composition — Energy vs. Core

Volatile energy prices—running at [{v['energy_now']}%](cb:real_economy:claim/cpi_core_energy#energy_now) YoY—drive most of the divergence between headline and core inflation, while underlying services disinflation determines whether inflation expectations stay anchored.

![CPI Composition: Energy vs. Core](cb:real_economy:chart/outlook_cpi_composition)

## Section 4: Consumer Spending vs. Disposable Income

Real personal consumption expenditures rose [{v['pce_now']}%](cb:real_economy:claim/pce_growth#pce_yoy) YoY while real disposable personal income grew [{v['dpi_now']}%](cb:real_economy:claim/dpi_growth#dpi_yoy), a [{v['gap_pp']} pp](cb:real_economy:claim/consumer_income_gap#gap_pp) spending-over-income gap that leaves households leaning on accumulated wealth or lower saving rates.

![Real PCE vs. Disposable Income](cb:real_economy:chart/outlook_consumer_spending)

## Section 5: The Unemployment Rate

The civilian unemployment rate sits at [{v['unemp_now']}%](cb:real_economy:claim/unemp_level#unemp_now), modestly above its [{v['unemp_low']}%](cb:real_economy:claim/unemp_level#unemp_low) post-2022 trough, signaling gradual labor market normalization rather than acute distress.

![U.S. Unemployment Rate](cb:real_economy:chart/outlook_unemployment)

## Section 6: Labor Market Flows (JOLTS)

Monthly JOLTS flows show [{v['hires_now']}](cb:real_economy:claim/jolts_flows#hires_now)M hires, [{v['quits_now']}](cb:real_economy:claim/jolts_flows#quits_now)M quits, and [{v['layoffs_now']}](cb:real_economy:claim/jolts_flows#layoffs_now)M layoffs, yielding a [{v['hq_ratio']}](cb:real_economy:claim/labor_cooling_balance#hq_ratio)x hires-to-quits ratio consistent with a low-hire, low-fire equilibrium.

![JOLTS Labor Market Flows](cb:real_economy:chart/outlook_labor_market_flows)

## Section 7: Nominal vs. Real Wage Growth

Nominal average hourly earnings grew [{v['nw_now']}%](cb:real_economy:claim/real_wages#nom_wage_yoy) YoY, translating into [{v['rw_now']}%](cb:real_economy:claim/real_wages#real_wage_yoy) real wage growth after accounting for headline CPI inflation.

![Nominal vs. Real Hourly Wage Growth](cb:real_economy:chart/outlook_real_wage_growth)

## Section 8: Trade Balance & Broad Dollar

The Federal Reserve's nominal broad dollar index stands at [{v['dollar_now']}](cb:real_economy:claim/dollar_and_trade#dollar_now) alongside a [${v['trade_bal']}B](cb:real_economy:claim/dollar_and_trade#trade_bal) monthly goods and services trade deficit.

![Nominal Broad Dollar & Trade Balance](cb:real_economy:chart/outlook_dollar_trade)

## Section 9: Census Housing Starts & Permits

Residential construction remains constrained by elevated borrowing costs, with Census housing starts at [{v['houst_now']}](cb:real_economy:claim/housing_activity#houst_now)M SAAR and building permits at [{v['permit_now']}](cb:real_economy:claim/housing_activity#permit_now)M SAAR.

![Housing Starts & Building Permits](cb:real_economy:chart/outlook_housing_starts)

## Section 10: Federal Interest Burden

Federal interest payments climbed to [{v['int_gdp_now']}%](cb:real_economy:claim/federal_interest#int_gdp_now) of nominal GDP, up [{v['int_rise_pp']} pp](cb:real_economy:claim/federal_interest#int_rise_pp) from 2020 as higher Treasury yields rolled through the public debt stock.

![Federal Interest Payments as % of GDP](cb:real_economy:chart/outlook_federal_interest)
""", encoding="utf-8")

(NOTES / "part2_edgar_fundamentals.md").write_text(f"""# Part 02: Corporate Fundamentals (SEC EDGAR)

Audited 10-K financial filings pulled directly from the **SEC EDGAR XBRL CompanyFacts API** across six mega-cap technology leaders (Apple, Microsoft, Alphabet, Amazon, Meta, NVIDIA) and two broad-economy bellwethers (Walmart, Procter & Gamble).

![SEC EDGAR Company Scorecard](cb:edgar_fundamentals:table/edgar_company_scorecard)

## Section 11: Mega-Cap Revenue Scale

Combined 10-K revenue across the six mega-cap tech leaders reached [${v['mega_rev_now']}B](cb:edgar_fundamentals:claim/megacap_revenue_now#mega_rev_now), expanding [{v['mega_rev_pct']}%](cb:edgar_fundamentals:claim/megacap_revenue_now#mega_rev_pct) since FY2019 compared with [{v['bell_rev_pct']}%](cb:edgar_fundamentals:claim/bellwether_revenue_growth#bell_rev_pct) for the broad-economy bellwethers.

![SEC 10-K Revenue Growth (Indexed)](cb:edgar_fundamentals:chart/edgar_megacap_revenue)

## Section 12: Operating Margin Divergence

Mega-cap tech posted a [{v['mega_margin']}%](cb:edgar_fundamentals:claim/megacap_op_margin#mega_margin) aggregate operating margin vs. [{v['bell_margin']}%](cb:edgar_fundamentals:claim/bellwether_op_margin#bell_margin) for bellwethers—a [{v['margin_gap_pp']} pp](cb:edgar_fundamentals:claim/margin_concentration_gap#margin_gap_pp) profitability gap driven by software, cloud, and semiconductor scale.

![Operating Margin Divergence (SEC 10-K)](cb:edgar_fundamentals:chart/edgar_operating_margins)

## Section 13: Hyperscaler AI Capital Expenditures

Annual 10-K capital expenditures across Microsoft, Alphabet, Amazon, and Meta surged [{v['hc_mult']}](cb:edgar_fundamentals:claim/hyperscaler_capex_surge#hc_mult)x from [${v['hc_capex_base']}B](cb:edgar_fundamentals:claim/hyperscaler_capex_now#hc_capex_base) in FY2019 to [${v['hc_capex_now']}B](cb:edgar_fundamentals:claim/hyperscaler_capex_now#hc_capex_now), making AI data-center buildouts a primary driver of private fixed investment.

![Hyperscaler Annual Capital Expenditures](cb:edgar_fundamentals:chart/edgar_ai_capex_surge)

## Section 14: Mega-Cap Net Income Concentration

Combined mega-cap net income reached [${v['mega_ni_now']}B](cb:edgar_fundamentals:claim/megacap_net_income#mega_ni_now) (up from [${v['mega_ni_base']}B](cb:edgar_fundamentals:claim/megacap_net_income#mega_ni_base) in FY2019), including [${v['nvda_ni']}B](cb:edgar_fundamentals:claim/nvidia_net_income#nvda_ni) from NVIDIA alone—funding the hyperscaler CapEx wave largely out of internal cash flow.

![Mega-Cap Tech Combined Net Income](cb:edgar_fundamentals:chart/edgar_net_income_concentration)
""", encoding="utf-8")

(NOTES / "part3_rates_and_curve.md").write_text(f"""# Part 03: Rates & Yield Curve (Fed & NY Fed)

Overnight funding benchmarks from the **NY Fed Markets API**, the FOMC target range and TIPS real yields from **FRED H.15**, and the **Federal Reserve Board Gürkaynak–Sack–Wright (GSW)** zero-coupon Treasury yield curve.

![Rates & Yield Curve Summary Indicators](cb:rates_and_curve:table/rates_curve_indicators)

## Section 15: Policy Target, SOFR, and EFFR

With the FOMC target range at [{v['target_lower']}%](cb:rates_and_curve:claim/policy_target#target_lower)–[{v['target_upper']}%](cb:rates_and_curve:claim/policy_target#target_upper) (midpoint [{v['target_mid']}%](cb:rates_and_curve:claim/policy_target#target_mid)), NY Fed SOFR prints at [{v['sofr_now']}%](cb:rates_and_curve:claim/sofr_effr_rates#sofr_now) ([{v['sofr_spread_bps']:+.1f} bps](cb:rates_and_curve:claim/sofr_effr_rates#sofr_spread_bps) vs. midpoint) and EFFR at [{v['effr_now']}%](cb:rates_and_curve:claim/sofr_effr_rates#effr_now).

![SOFR & EFFR vs. FOMC Target Range](cb:rates_and_curve:chart/rates_policy_and_sofr)

## Section 16: GSW Zero-Coupon Yield Curve

Across the GSW zero-coupon Treasury curve, yields span [{v['gsw_2y']}%](cb:rates_and_curve:claim/gsw_curve_levels#gsw_2y) at 2 years, [{v['gsw_10y']}%](cb:rates_and_curve:claim/gsw_curve_levels#gsw_10y) at 10 years, and [{v['gsw_30y']}%](cb:rates_and_curve:claim/gsw_curve_levels#gsw_30y) at 30 years.

![GSW Zero-Coupon Treasury Yield Curve](cb:rates_and_curve:chart/rates_yield_curve_shape)

## Section 17: 10Y–2Y Curve Normalization

The 10Y–2Y zero-coupon slope stands at [{v['slope_now']:+.1f} bps](cb:rates_and_curve:claim/slope_10y2y#slope_now), having exited its [{v['slope_min']:.1f} bps](cb:rates_and_curve:claim/slope_10y2y#slope_min) inversion trough.

![10Y–2Y Zero-Coupon Treasury Slope](cb:rates_and_curve:chart/rates_slope_10y2y)

## Section 18: 10Y Real Yields vs. Implied Breakevens

Decomposing the [{v['gsw_10y']}%](cb:rates_and_curve:claim/gsw_curve_levels#gsw_10y) 10-year nominal yield shows a [{v['tips_10y']}%](cb:rates_and_curve:claim/tips_real_yield#tips_10y) 10Y TIPS real yield alongside a [{v['be_now']}%](cb:rates_and_curve:claim/breakeven_inflation#breakeven_10y) implied inflation breakeven.

![10Y Nominal, Real (TIPS), and Breakeven Yields](cb:rates_and_curve:chart/rates_real_vs_breakeven)
""", encoding="utf-8")

(NOTES / "part4_financial_system.md").write_text(f"""# Part 04: The Financial System (OFR & Fed)

Systemic liquidity, money market plumbing, commercial banking balance sheets, and commercial real estate credit quality from the **OFR Short-Term Funding Monitor** and **Federal Reserve H.4.1, H.8, and Charge-Off releases**.

![Financial System Summary Indicators](cb:financial_system:table/financial_system_indicators)

## Section 19: Federal Reserve Balance Sheet & Reserves

Federal Reserve total assets sit at [${v['assets_now']}T](cb:financial_system:claim/qt_runoff#assets_now), down from their [${v['assets_peak']}T](cb:financial_system:claim/qt_runoff#assets_peak) peak, while depository institution reserves hold near [${v['reserves_now']}T](cb:financial_system:claim/reserves_floor#reserves_now).

![Federal Reserve Total Assets & Bank Reserves](cb:financial_system:chart/finsys_fed_balance_sheet)

## Section 20: Money Market Funds & ON RRP Drain

The OFR Short-Term Funding Monitor reports [${v['mmf_now']}T](cb:financial_system:claim/mmf_record#mmf_now) in total money market fund assets even as ON RRP usage drained from [${v['rrp_peak']}T](cb:financial_system:claim/mmf_record#rrp_peak) down to [${v['rrp_now']}T](cb:financial_system:claim/mmf_record#rrp_now).

![Money Market Funds (OFR) vs. ON RRP Usage](cb:financial_system:chart/finsys_mmf_on_rrp)

## Section 21: Commercial Bank Deposits & Credit

Commercial bank deposits stand at [${v['deposits_now']}T](cb:financial_system:claim/deposit_recovery#deposits_now) on the H.8 release, supporting [${v['credit_now']}T](cb:financial_system:claim/bank_credit_scale#credit_now) in total bank credit.

![Commercial Bank Deposits & Bank Credit (H.8)](cb:financial_system:chart/finsys_bank_deposits_credit)

## Section 22: CRE Delinquency Divergence by Bank Size

Commercial real estate delinquency rates stand at [{v['large_bank_cre']}%](cb:financial_system:claim/large_bank_cre_rate#large_bank_cre) at top-100 banks vs. [{v['small_bank_cre']}%](cb:financial_system:claim/small_bank_cre_rate#small_bank_cre) at smaller banks—a [{v['cre_gap']:+.2f} pp](cb:financial_system:claim/cre_size_divergence#cre_gap) spread reflecting large-bank office exposure.

![CRE Loan Delinquencies: Large vs. Small Banks](cb:financial_system:chart/finsys_cre_delinquencies)
""", encoding="utf-8")

# Build full 22-section finm_midterm_report.tex using finm_outlook.sty + \cbcheck
sec_specs = [
    ("Real Economy (FRED)", [
        ("Growth keeps returning to trend", "Real GDP growth averaged \\cbcheck{" + f"{v['gdp_trend']}\\%" + "}{real_economy:claim/gdp_trend#trend_10y} over the past decade, with the latest quarter at \\cbcheck{" + f"{v['gdp_latest']}\\%" + "}{real_economy:claim/gdp_trend#gdp_latest}. Post-2021 quarterly growth swung between \\cbcheck{" + f"{v['gdp_peak']}\\%" + "}{real_economy:claim/gdp_swings#peak_post} and \\cbcheck{" + f"{v['gdp_trough']}\\%" + "}{real_economy:claim/gdp_swings#trough_post}.", "Real GDP Growth (SAAR)", "Quarterly annualized real GDP growth, percent (A191RL1Q225SBEA)", "Sources: U.S. Bureau of Economic Analysis via FRED.", "outlook_gdp_growth"),
        ("Headline inflation vs. cycle peak", "Headline CPI inflation stands at \\cbcheck{" + f"{v['cpi_now']}\\%" + "}{real_economy:claim/cpi_headline#cpi_now} year over year, down from its \\cbcheck{" + f"{v['cpi_peak']}\\%" + "}{real_economy:claim/cpi_headline#cpi_peak} cycle peak.", "Headline vs. Core CPI Inflation", "12-month percent change in CPIAUCSL and CPILFESL", "Sources: U.S. Bureau of Labor Statistics via FRED.", "outlook_cpi_inflation"),
        ("CPI composition: energy vs. core", "Core CPI sits at \\cbcheck{" + f"{v['core_now']}\\%" + "}{real_economy:claim/cpi_core_energy#core_now} YoY while energy CPI runs at \\cbcheck{" + f"{v['energy_now']}\\%" + "}{real_economy:claim/cpi_core_energy#energy_now}, leaving a \\cbcheck{" + f"{v['wedge_pp']} pp" + "}{real_economy:claim/inflation_wedge#wedge_pp} wedge.", "CPI Composition: Energy vs. Core", "12-month percent change in Core CPI and Energy CPI", "Sources: U.S. Bureau of Labor Statistics via FRED.", "outlook_cpi_composition"),
        ("Consumer spending vs. disposable income", "Real personal consumption rose \\cbcheck{" + f"{v['pce_now']}\\%" + "}{real_economy:claim/pce_growth#pce_yoy} YoY against \\cbcheck{" + f"{v['dpi_now']}\\%" + "}{real_economy:claim/dpi_growth#dpi_yoy} real disposable income, a \\cbcheck{" + f"{v['gap_pp']} pp" + "}{real_economy:claim/consumer_income_gap#gap_pp} gap.", "Real PCE vs. Disposable Income", "Indexed to Jan 2021 = 100", "Sources: U.S. Bureau of Economic Analysis via FRED.", "outlook_consumer_spending"),
        ("Unemployment holds near cycle normalization", "The unemployment rate sits at \\cbcheck{" + f"{v['unemp_now']}\\%" + "}{real_economy:claim/unemp_level#unemp_now} above its \\cbcheck{" + f"{v['unemp_low']}\\%" + "}{real_economy:claim/unemp_level#unemp_low} post-2022 low.", "U.S. Unemployment Rate", "Civilian unemployment rate, percent (UNRATE)", "Sources: U.S. Bureau of Labor Statistics via FRED.", "outlook_unemployment"),
        ("JOLTS hiring, quits, and layoffs", "Monthly hires (\\cbcheck{" + f"{v['hires_now']}" + "}{real_economy:claim/jolts_flows#hires_now}M) outpace quits (\\cbcheck{" + f"{v['quits_now']}" + "}{real_economy:claim/jolts_flows#quits_now}M) and layoffs (\\cbcheck{" + f"{v['layoffs_now']}" + "}{real_economy:claim/jolts_flows#layoffs_now}M), a \\cbcheck{" + f"{v['hq_ratio']}" + "}{real_economy:claim/labor_cooling_balance#hq_ratio}x hires-to-quits ratio.", "JOLTS Labor Market Flows", "Monthly hires, quits, and layoffs, millions (SA)", "Sources: U.S. Bureau of Labor Statistics via FRED.", "outlook_labor_market_flows"),
        ("Nominal and real hourly wages", "Nominal wages grew \\cbcheck{" + f"{v['nw_now']}\\%" + "}{real_economy:claim/real_wages#nom_wage_yoy} YoY, yielding \\cbcheck{" + f"{v['rw_now']}\\%" + "}{real_economy:claim/real_wages#real_wage_yoy} real wage growth.", "Nominal vs. Real Hourly Wage Growth", "12-month percent change in average hourly earnings", "Sources: U.S. Bureau of Labor Statistics via FRED.", "outlook_real_wage_growth"),
        ("Broad dollar and monthly trade deficit", "The broad dollar stands at \\cbcheck{" + f"{v['dollar_now']}" + "}{real_economy:claim/dollar_and_trade#dollar_now} alongside a \\cbcheck{\\$" + f"{v['trade_bal']}B" + "}{real_economy:claim/dollar_and_trade#trade_bal} monthly trade deficit.", "Nominal Broad Dollar & Trade Balance", "Broad dollar index (top); monthly trade balance in \\$B (bottom)", "Sources: Federal Reserve Board, Census, BEA via FRED.", "outlook_dollar_trade"),
        ("Census housing starts and permits", "Housing starts run at \\cbcheck{" + f"{v['houst_now']}" + "}{real_economy:claim/housing_activity#houst_now}M SAAR against \\cbcheck{" + f"{v['permit_now']}" + "}{real_economy:claim/housing_activity#permit_now}M building permits.", "Housing Starts & Building Permits", "Millions of units, seasonally adjusted annual rate", "Sources: U.S. Census Bureau via FRED.", "outlook_housing_starts"),
        ("Federal interest payments as share of GDP", "Federal interest outlays rose to \\cbcheck{" + f"{v['int_gdp_now']}\\%" + "}{real_economy:claim/federal_interest#int_gdp_now} of GDP, up \\cbcheck{" + f"{v['int_rise_pp']} pp" + "}{real_economy:claim/federal_interest#int_rise_pp} from 2020.", "Federal Interest Payments as % of GDP", "Quarterly federal interest outlays divided by nominal GDP", "Sources: U.S. Bureau of Economic Analysis via FRED.", "outlook_federal_interest"),
    ]),
    ("Corporate Fundamentals (SEC EDGAR)", [
        ("Mega-cap 10-K revenue scale", "Combined 10-K revenue across the six mega-cap tech leaders reached \\cbcheck{\\$" + f"{v['mega_rev_now']}B" + "}{edgar_fundamentals:claim/megacap_revenue_now#mega_rev_now}, up \\cbcheck{" + f"{v['mega_rev_pct']}\\%" + "}{edgar_fundamentals:claim/megacap_revenue_now#mega_rev_pct} since FY2019 vs. \\cbcheck{" + f"{v['bell_rev_pct']}\\%" + "}{edgar_fundamentals:claim/bellwether_revenue_growth#bell_rev_pct} for bellwethers.", "SEC 10-K Revenue Growth (Indexed)", "Annual 10-K revenue indexed to FY2019 = 100", "Sources: SEC EDGAR XBRL CompanyFacts API.", "edgar_megacap_revenue"),
        ("Operating margin divergence", "Mega-cap tech posted a \\cbcheck{" + f"{v['mega_margin']}\\%" + "}{edgar_fundamentals:claim/megacap_op_margin#mega_margin} operating margin vs. \\cbcheck{" + f"{v['bell_margin']}\\%" + "}{edgar_fundamentals:claim/bellwether_op_margin#bell_margin} for bellwethers, a \\cbcheck{" + f"{v['margin_gap_pp']} pp" + "}{edgar_fundamentals:claim/margin_concentration_gap#margin_gap_pp} gap.", "Operating Margin Divergence (SEC 10-K)", "Aggregate operating income / revenue, percent", "Sources: SEC EDGAR XBRL CompanyFacts API.", "edgar_operating_margins"),
        ("Hyperscaler AI CapEx surge", "Annual CapEx across MSFT, GOOGL, AMZN, and META scaled \\cbcheck{" + f"{v['hc_mult']}" + "}{edgar_fundamentals:claim/hyperscaler_capex_surge#hc_mult}x from \\cbcheck{\\$" + f"{v['hc_capex_base']}B" + "}{edgar_fundamentals:claim/hyperscaler_capex_now#hc_capex_base} to \\cbcheck{\\$" + f"{v['hc_capex_now']}B" + "}{edgar_fundamentals:claim/hyperscaler_capex_now#hc_capex_now}.", "Hyperscaler Annual Capital Expenditures", "Annual 10-K capital expenditures, \\$ billions", "Sources: SEC EDGAR XBRL CompanyFacts API.", "edgar_ai_capex_surge"),
        ("Mega-cap net income concentration", "Combined mega-cap net income reached \\cbcheck{\\$" + f"{v['mega_ni_now']}B" + "}{edgar_fundamentals:claim/megacap_net_income#mega_ni_now} (up from \\cbcheck{\\$" + f"{v['mega_ni_base']}B" + "}{edgar_fundamentals:claim/megacap_net_income#mega_ni_base}), including \\cbcheck{\\$" + f"{v['nvda_ni']}B" + "}{edgar_fundamentals:claim/nvidia_net_income#nvda_ni} from NVIDIA.", "Mega-Cap Tech Combined Net Income", "Aggregate 10-K net income, \\$ billions", "Sources: SEC EDGAR XBRL CompanyFacts API.", "edgar_net_income_concentration"),
    ]),
    ("Rates & Yield Curve (Fed & NY Fed)", [
        ("FOMC target range, SOFR, and EFFR", "With the target range at \\cbcheck{" + f"{v['target_lower']}\\%" + "}{rates_and_curve:claim/policy_target#target_lower}--\\cbcheck{" + f"{v['target_upper']}\\%" + "}{rates_and_curve:claim/policy_target#target_upper} (midpoint \\cbcheck{" + f"{v['target_mid']}\\%" + "}{rates_and_curve:claim/policy_target#target_mid}), SOFR prints at \\cbcheck{" + f"{v['sofr_now']}\\%" + "}{rates_and_curve:claim/sofr_effr_rates#sofr_now} and EFFR at \\cbcheck{" + f"{v['effr_now']}\\%" + "}{rates_and_curve:claim/sofr_effr_rates#effr_now}.", "SOFR & EFFR vs. FOMC Target Range", "Daily overnight rates vs. FOMC target band, percent", "Sources: NY Fed Markets API; Federal Reserve Board via FRED.", "rates_policy_and_sofr"),
        ("GSW zero-coupon Treasury curve", "Zero-coupon yields stand at \\cbcheck{" + f"{v['gsw_2y']}\\%" + "}{rates_and_curve:claim/gsw_curve_levels#gsw_2y} (2Y), \\cbcheck{" + f"{v['gsw_10y']}\\%" + "}{rates_and_curve:claim/gsw_curve_levels#gsw_10y} (10Y), and \\cbcheck{" + f"{v['gsw_30y']}\\%" + "}{rates_and_curve:claim/gsw_curve_levels#gsw_30y} (30Y).", "GSW Zero-Coupon Treasury Yield Curve", "Latest vs. 6m and 12m ago across 1Y--30Y maturities", "Sources: Federal Reserve Board (feds200628).", "rates_yield_curve_shape"),
        ("10Y--2Y curve normalization", "The 10Y--2Y slope sits at \\cbcheck{" + f"{v['slope_now']:+.1f} bps" + "}{rates_and_curve:claim/slope_10y2y#slope_now} after exiting its \\cbcheck{" + f"{v['slope_min']:.1f} bps" + "}{rates_and_curve:claim/slope_10y2y#slope_min} trough.", "10Y--2Y Zero-Coupon Treasury Slope", "10-year minus 2-year GSW yield spread, basis points", "Sources: Federal Reserve Board (feds200628).", "rates_slope_10y2y"),
        ("10Y TIPS real yields and breakevens", "The 10Y TIPS real yield stands at \\cbcheck{" + f"{v['tips_10y']}\\%" + "}{rates_and_curve:claim/tips_real_yield#tips_10y} alongside a \\cbcheck{" + f"{v['be_now']}\\%" + "}{rates_and_curve:claim/breakeven_inflation#breakeven_10y} 10Y breakeven.", "10Y Nominal, Real (TIPS), and Breakeven Yields", "Percent", "Sources: Federal Reserve Board GSW & H.15 via FRED.", "rates_real_vs_breakeven"),
    ]),
    ("Financial System (OFR & Fed)", [
        ("Fed balance sheet and bank reserves", "Fed total assets sit at \\cbcheck{\\$" + f"{v['assets_now']}T" + "}{financial_system:claim/qt_runoff#assets_now} (down from \\cbcheck{\\$" + f"{v['assets_peak']}T" + "}{financial_system:claim/qt_runoff#assets_peak}) with bank reserves at \\cbcheck{\\$" + f"{v['reserves_now']}T" + "}{financial_system:claim/reserves_floor#reserves_now}.", "Federal Reserve Total Assets & Bank Reserves", "H.4.1 balances, \\$ trillions", "Sources: Federal Reserve Board H.4.1 via FRED.", "finsys_fed_balance_sheet"),
        ("Money market funds and ON RRP", "OFR reports \\cbcheck{\\$" + f"{v['mmf_now']}T" + "}{financial_system:claim/mmf_record#mmf_now} in MMFs while ON RRP drained from \\cbcheck{\\$" + f"{v['rrp_peak']}T" + "}{financial_system:claim/mmf_record#rrp_peak} to \\cbcheck{\\$" + f"{v['rrp_now']}T" + "}{financial_system:claim/mmf_record#rrp_now}.", "Money Market Funds (OFR) vs. ON RRP Usage", "\\$ trillions", "Sources: OFR Short-Term Funding Monitor; NY Fed via FRED.", "finsys_mmf_on_rrp"),
        ("Commercial bank deposits and credit", "H.8 commercial bank deposits stand at \\cbcheck{\\$" + f"{v['deposits_now']}T" + "}{financial_system:claim/deposit_recovery#deposits_now} supporting \\cbcheck{\\$" + f"{v['credit_now']}T" + "}{financial_system:claim/bank_credit_scale#credit_now} in bank credit.", "Commercial Bank Deposits & Credit (H.8)", "\\$ trillions", "Sources: Federal Reserve Board H.8 via FRED.", "finsys_bank_deposits_credit"),
        ("CRE delinquencies by bank size", "Top-100 CRE delinquencies sit at \\cbcheck{" + f"{v['large_bank_cre']}\\%" + "}{financial_system:claim/large_bank_cre_rate#large_bank_cre} vs. \\cbcheck{" + f"{v['small_bank_cre']}\\%" + "}{financial_system:claim/small_bank_cre_rate#small_bank_cre} at smaller banks.", "CRE Loan Delinquencies: Large vs. Small Banks", "Delinquency rate on commercial real estate loans, percent", "Sources: Federal Reserve Board via FRED.", "finsys_cre_delinquencies"),
    ]),
]

tex = [
    r"\documentclass[10pt,letterpaper]{article}",
    r"\usepackage{finm_outlook}",
    r"\input{chartbook-values.tex}",
    r"\begin{document}",
    r"\pagenumbering{gobble}",
    r"\thispagestyle{empty}",
    r"\vspace*{0.6cm}",
    r"{\fontsize{28}{32}\selectfont\sffamily\color{outlooknavy}\textbf{2026 Economic \& Market Outlook}}\par",
    r"\vspace{0.3cm}",
    r"{\large\color{outlookmuted}Public-Domain Multi-Pipeline ChartBook Reference Report (FRED, SEC EDGAR, Fed GSW, NY Fed, OFR)}\par",
    r"\vspace{0.6cm}",
    r"\tableofcontents",
    r"\clearpage",
    r"\pagenumbering{arabic}",
]

for part_title, secs in sec_specs:
    tex.append(rf"\part{{{part_title}}}")
    for sec_title, body, ftitle, fsub, fsrc, png in secs:
        tex.extend([
            rf"\section{{{sec_title}}}",
            r"\begin{outlookcolumns}",
            body,
            r"\end{outlookcolumns}",
            r"\vfill",
            r"\begin{outlookfigure}",
            f"  {{{ftitle}}}",
            f"  {{{fsub}}}",
            f"  {{{fsrc}}}",
            rf"  \includegraphics[width=0.78\linewidth]{{../_output/{png}.png}}",
            r"\end{outlookfigure}",
            r"\clearpage",
        ])

tex.extend([
    r"\section*{Verified Claim Audit Appendix}",
    r"\input{fact-check.tex}",
    r"\end{document}",
])
(REPORTS / "finm_midterm_report.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")
print("Built midterm_report: 4 depth-3 claims, 5 notes, 22-section finm_midterm_report.tex.")
