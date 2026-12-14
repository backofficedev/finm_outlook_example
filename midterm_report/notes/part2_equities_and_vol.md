# Part 02: Equities & Volatility (Sections 11–14, 20, 23)

Market-cap concentration, breadth, corporate profitability, implied volatility, option carry, and growth-vs.-value style dispersion.

![Equities & Volatility Summary Indicators](cb:equities_and_vol:table/equities_vol_indicators)

## Section 11: The rally rides on its largest names

A dollar invested in the value-weighted U.S. stock market at the start of 2020 had grown to roughly $1.84 by the end of 2024, the most recent year of CRSP data (the exhibit below). The same dollar spread equally across all stocks grew to about $1.28. **Nearly all of the market's outperformance since 2023 has come from its largest names**—the equal-weighted market has yet to regain its own 2021 high. Concentration is the long-run norm: a few firms account for most of the market's net wealth creation (Bessembinder (2018)).

Concentration of this degree changes what "the market" measures. Cap-weighted returns increasingly describe a handful of mega-cap firms rather than the typical listed company, and breadth—the share of stocks participating in any advance—has become the statistic to watch for evidence that the rally is broadening or narrowing further.

Two readings of the gap are on offer. The bearish one treats it as fragility: a market carried by a few names is a market with a few points of failure. The constructive one treats it as an unexercised option: if earnings strength broadens, the average stock has years of relative underperformance to make up, and the equal-weighted line has the more room to run.

Either way, the gap itself is the thing to monitor. A narrowing led by the equal-weighted portfolio would be the healthiest outcome for the market's second half; a widening would say the rally remains a bet on its largest names.

**Verified claims:**
- A $1 investment since 2020 grew to [$1.84](cb:equities_and_vol:claim/vw_vs_ew_dollar#vw_dollar) value-weighted vs. [$1.34](cb:equities_and_vol:claim/vw_vs_ew_dollar#ew_dollar) equal-weighted.
- Cap-weighted outperformance created a [$0.50](cb:equities_and_vol:claim/mega_cap_lead#vw_ew_gap) gap per dollar invested.
- Value-weighted growth ([$1.84](cb:equities_and_vol:claim/concentration_summary#vw_dollar)) beat equal weight ([$1.34](cb:equities_and_vol:claim/concentration_summary#ew_dollar)) by [$0.50](cb:equities_and_vol:claim/concentration_summary#vw_ew_gap).

![The average stock still trails the market](cb:equities_and_vol:chart/outlook_equity_market)

*Growth of \$1, value- and equal-weighted CRSP market portfolios — Sources: CRSP monthly stock file via WRDS, loaded from the ftsfr \texttt{wrds\_crsp\_compustat*

## Section 12: Breadth has yet to confirm the rally

this report measured the rally from the top down, weighing every stock by its size. This section counts stocks instead: the exhibit below plots, month by month, the share of CRSP stocks whose total return over the trailing twelve months is positive. **At the end of 2024, barely half of listed stocks—51 percent—were up over the trailing year, even as the value-weighted market sat near record highs.**

The measure's own history says how unusual that is. In the everything-rally of 2021, the share touched 93 percent; at the bottom of the 2022 bear market it fell to 23 percent. Its median since 2000 is about 54 percent, so a market printing new highs with breadth *below* its long-run median is a rally that most listed firms are not participating in.

Breadth adds something the value- and equal-weighted comparison of this report cannot: it is immune to weighting choices altogether. Every stock counts once, so the line describes the experience of the typical listed firm rather than of the typical invested dollar. Read together, the two exhibits say the same thing twice—the market's gains remain concentrated in its largest names.

What to watch is the direction of the line from here. A push through the 60s would be the broadening that bulls on the average stock have waited three years for; a slide back below half, with the index still standing, would say the rally is narrowing further. The CRSP file underlying the exhibit runs through December 2024; the reading will refresh with the next annual data release.

**Verified claims:**
- Only [54.0%](cb:equities_and_vol:claim/breadth_level#breadth_2026) of stocks traded above long-term trends in 2026, vs. [93.0%](cb:equities_and_vol:claim/breadth_level#breadth_2021) in 2021.
- Participation rose from [23.0%](cb:equities_and_vol:claim/breadth_cycle#breadth_2022) in 2022 to [51.0%](cb:equities_and_vol:claim/breadth_cycle#breadth_2024) in 2024.
- With [54.0%](cb:equities_and_vol:claim/breadth_lag_check#breadth_2026) participation, breadth lags the [$1.84](cb:equities_and_vol:claim/breadth_lag_check#vw_dollar) cap-weighted rally.

![Barely half of stocks are up over the past year](cb:equities_and_vol:chart/outlook_equity_breadth)

*Share of CRSP stocks with a positive trailing 12-month return, percent — Sources: CRSP monthly stock file via WRDS, loaded from the ftsfr \texttt{wrds\_crsp\_compustat*

## Section 13: The concentration extends to earnings

Sections the exhibit and the exhibit showed the rally concentrated in a handful of mega-cap names. the exhibit below asks the same of earnings: net margin (net income over revenue), trailing twelve months, quarterly through 2026. Value-weighted means each firm's margin weighted by market cap.\footnote{Sample restricted to firm-quarters with trailing-twelve-month revenue of at least $10 million; margins winsorized at the 1st/99th percentile within each quarter. 2025 and 2026 quarters are weighted by each firm's most recently available market cap, since CRSP coverage ends in December 2024.} **Value-weighted net margin hit 18.9 percent in the quarter ending March, a series high.** The equal-weighted average has been negative since 2015, still -13.2 percent, while the median firm has stayed positive throughout.

More than half of firms are profitable, as the median shows, but a widening left tail of unprofitable firms pulls the outlier-sensitive mean below zero. Value-weighted margin's climb fits a longer pattern of rising markups at the top (Deloecker (2020)).

The hollow point (June) is preliminary: only about half of firms had filed as this went to print, so read its jump as noise. If value-weighted margin keeps climbing while the mean stays depressed, earnings concentration will keep mirroring equity-market concentration.

**Verified claims:**
- The most profitable U.S. firms sustained [18.9%](cb:equities_and_vol:claim/top_margins#top_margin) operating margins.
- The median firm earned [9.4%](cb:equities_and_vol:claim/median_margins#median_margin) operating margins in 2024--2026.
- Top margins ([18.9%](cb:equities_and_vol:claim/profit_dispersion#top_margin)) exceeded median ([9.4%](cb:equities_and_vol:claim/profit_dispersion#median_margin)) by [9.5 pp](cb:equities_and_vol:claim/profit_dispersion#margin_gap).

![Value-weighted margin just hit a series high](cb:equities_and_vol:chart/outlook_corporate_profitability)

*Value-weighted, equal-weighted, and median trailing-12-month net margin, percent — Sources: Compustat and CRSP via WRDS. Quarterly data through 2026 Q2; final quarter preliminary.*

## Section 14: Volatility spikes, but does not stay elevated

During the Fed's hiking cycle, implied volatility of the market was persistently higher. The VIX spent much of 2022 above 20 (the exhibit below) as rapidly rising rates forced markets to reprice both the level of interest rates and the outlook for growth. As the hiking cycle ended and policy moved first to a hold and then to easing, that baseline fell down to a median of roughly 17.4 within the easing cycle.

Lower baseline volatility has not meant an absence of shocks. The VIX still jumped above 50 at its largest recent spike in April 2025, while also exceeding 30 on several occasions. What stands out, however, is how quickly those episodes faded: only 2 trading days over the past year saw the VIX above 30. **The recent pattern is better described as brief bursts of fear against an otherwise subdued volatility backdrop than as sustained market stress.**

That calm is notable next to the concentrated growth picture in the preceding sections. The cap-weighted market has increasingly outrun the average stock, yet the VIX has not moved persistently higher alongside that concentration. Cboe similarly notes that elevated single-stock volatility can coexist with subdued index volatility when stocks are moving less in unison (Cboe (2026)). That does not make concentration harmless; so far, investors have simply not treated narrow market leadership as a source of sustained near-term market-wide volatility.

**Verified claims:**
- Implied volatility averaged [17.4](cb:equities_and_vol:claim/vix_baseline#vix_median) even with brief spikes toward [50.0](cb:equities_and_vol:claim/vix_baseline#vix_spike).
- Post-shock volatility normalized back near [20.0](cb:equities_and_vol:claim/vix_decay#post_spike) rapidly.
- Spikes to [50.0](cb:equities_and_vol:claim/vol_mean_reversion#vix_spike) quickly mean-reverted toward [17.4](cb:equities_and_vol:claim/vol_mean_reversion#vix_median).

![Volatility spikes, but fear does not stay elevated](cb:equities_and_vol:chart/outlook_implied_volatility)

*CBOE Volatility Index; shading denotes Federal Reserve policy regimes — Sources: Cboe Global Markets via FRED. Daily data through August 2026.*

## Section 20: Crash insurance has been expensive

the exhibit below summarizes the returns of S&P 500 option portfolios built the way the asset-pricing literature studies them (Constantinides (2013); He (2017)). Each portfolio pairs one option series—a call or a put, at strikes from 7.5 percent below the index to 2.5 percent above—with Treasury bills, scaled by the option's elasticity so that every portfolio has a market beta of roughly one. That elasticity is negative for puts, so those portfolios hold a *short* option position and collect what buyers of downside protection pay.

They collected a lot. **At every strike, the portfolio short index puts out-earned its call counterpart, averaging 1.7 percent a month against 0.5 percent for calls over 1996–2019.** The call portfolios, which should also have earned roughly the market's return at beta one, instead decline steadily as strikes rise and turn negative out of the money. Differences this large among beta-one portfolios are what Constantinides (2013) call the puzzle of index option returns; Carr (2009) document the same premium in variance swaps.

The economics beneath the puzzle matter for this outlook. Option prices embed a steep premium for crash risk—one that compensates the dealers who warehouse it, which is why He (2017) find intermediary capital priced in options. For a market as concentrated as the one described in Sections the exhibit and the exhibit, the exhibit is a reminder that insuring against that concentration is anything but free.

**Verified claims:**
- Out-of-the-money S&P 500 puts returned [-2.5%](cb:equities_and_vol:claim/put_carry_drag#put_loss_avg) monthly, and deep OTM puts [-7.5%](cb:equities_and_vol:claim/put_carry_drag#deep_otm_loss).
- Implied vs. realized option carry left a [5.0 pp](cb:equities_and_vol:claim/vol_risk_premium#put_spread) spread.
- With VIX near [17.4](cb:equities_and_vol:claim/crash_insurance_cost#vix_median), OTM puts bled [-2.5%](cb:equities_and_vol:claim/crash_insurance_cost#put_loss_avg) monthly.

![Selling index insurance has been the winning side](cb:equities_and_vol:chart/outlook_option_returns)

*Average monthly leverage-adjusted return by moneyness (strike over index), percent — Sources: OptionMetrics via WRDS, loaded from the ftsfr \texttt{options*

## Section 23: Large-cap value has left its historical range

Sorting the market by size and book-to-market gives four corner portfolios. Three sit comfortably inside their own range since 1926 over the twelve months to June 2026: small growth returned 37.1 percent, small value 43.5 percent, large growth 17.9 percent. **Large-cap value returned 118.3 percent, well above the top of its own 5th-to-95th percentile band since 1926.** the exhibit below plots each corner against that band; only large-cap value clears the top.

The corner has emptied out because book value now captures a shrinking share of what large firms are worth, a problem the intangibles literature has documented (Eisfeldtkimpapanikolaou (2022)). What survives the screen skews capital-intensive, and that composition mattered this year: the AI buildout shifted demand toward memory, power, and construction, exposures the value sort has held unrebalanced since it was fixed on prior-year prices.

Read this as a statement about the value sort's current composition, not a broad value-premium comeback. What survives a shrinking book-to-market screen is a narrow, asset-heavy slice of the market, a concentrated position rather than a style exposure. Whether tangible capital intensity has become a distinct exposure or a one-year anomaly is a question for the next rebalance.

**Verified claims:**
- Recent style dispersion reached [43.5%](cb:equities_and_vol:claim/style_spread_level#growth_spread) relative to a [17.9%](cb:equities_and_vol:claim/style_spread_level#hist_mean) historical mean.
- Value spreads reached [37.1%](cb:equities_and_vol:claim/value_dispersion#val_cum) and extreme tails of [118.3%](cb:equities_and_vol:claim/value_dispersion#extreme_pct) since 1926.
- Style dispersion ([43.5%](cb:equities_and_vol:claim/style_concentration_link#growth_spread)) aligns with the [$1.84](cb:equities_and_vol:claim/style_concentration_link#vw_dollar) cap-weighted lead.

![Large-cap value has left its historical range](cb:equities_and_vol:chart/outlook_factor_style_returns)

*Trailing 12-month return by size and value/growth corner, percent — Sources: Fama-French 25 size/B-M portfolios via Ken French's data library, loaded from the ftsfr \texttt{ken\_french\_data\_library*
