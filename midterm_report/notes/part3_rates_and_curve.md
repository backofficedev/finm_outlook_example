# Part 03: Rates & Yield Curve (Fed & NY Fed)

Overnight funding benchmarks from the **NY Fed Markets API**, the FOMC target range and TIPS real yields from **FRED H.15**, and the **Federal Reserve Board Gürkaynak–Sack–Wright (GSW)** zero-coupon Treasury yield curve.

![Rates & Yield Curve Summary Indicators](cb:rates_and_curve:table/rates_curve_indicators)

## Section 15: Policy Target, SOFR, and EFFR

With the FOMC target range at [4.0%](cb:rates_and_curve:claim/policy_target#target_lower)–[4.25%](cb:rates_and_curve:claim/policy_target#target_upper) (midpoint [4.12%](cb:rates_and_curve:claim/policy_target#target_mid)), NY Fed SOFR prints at [4.13%](cb:rates_and_curve:claim/sofr_effr_rates#sofr_now) ([+1.0 bps](cb:rates_and_curve:claim/sofr_effr_rates#sofr_spread_bps) vs. midpoint) and EFFR at [4.14%](cb:rates_and_curve:claim/sofr_effr_rates#effr_now).

![SOFR & EFFR vs. FOMC Target Range](cb:rates_and_curve:chart/rates_policy_and_sofr)

## Section 16: GSW Zero-Coupon Yield Curve

Across the GSW zero-coupon Treasury curve, yields span [4.75%](cb:rates_and_curve:claim/gsw_curve_levels#gsw_2y) at 2 years, [5.0%](cb:rates_and_curve:claim/gsw_curve_levels#gsw_10y) at 10 years, and [5.43%](cb:rates_and_curve:claim/gsw_curve_levels#gsw_30y) at 30 years.

![GSW Zero-Coupon Treasury Yield Curve](cb:rates_and_curve:chart/rates_yield_curve_shape)

## Section 17: 10Y–2Y Curve Normalization

The 10Y–2Y zero-coupon slope stands at [+25.2 bps](cb:rates_and_curve:claim/slope_10y2y#slope_now), having exited its [-104.3 bps](cb:rates_and_curve:claim/slope_10y2y#slope_min) inversion trough.

![10Y–2Y Zero-Coupon Treasury Slope](cb:rates_and_curve:chart/rates_slope_10y2y)

## Section 18: 10Y Real Yields vs. Implied Breakevens

Decomposing the [5.0%](cb:rates_and_curve:claim/gsw_curve_levels#gsw_10y) 10-year nominal yield shows a [2.79%](cb:rates_and_curve:claim/tips_real_yield#tips_10y) 10Y TIPS real yield alongside a [2.1%](cb:rates_and_curve:claim/breakeven_inflation#breakeven_10y) implied inflation breakeven.

![10Y Nominal, Real (TIPS), and Breakeven Yields](cb:rates_and_curve:chart/rates_real_vs_breakeven)
