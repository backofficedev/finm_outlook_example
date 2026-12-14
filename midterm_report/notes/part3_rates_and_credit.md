# Part 03: Rates & Credit (Sections 15–19, 21–22)

Policy rates and SOFR, T-bills vs. long-duration Treasuries, yield-curve normalization, Treasury liquidity, and cash/synthetic credit spreads.

![Rates & Credit Summary Indicators](cb:rates_and_credit:table/rates_credit_indicators)

## Section 15: Money market rates sit on target

2024 answered when policy rates would start to fall; 2026 is answering where they will settle. The federal funds target range has stepped down from its peak of 5.25–5.50 percent to 3.50–3.75 percent at mid-year, and the market's two benchmark overnight rates—the effective federal funds rate (EFFR) and the Secured Overnight Financing Rate (SOFR)—have followed it down in lockstep (the exhibit below). (Volume-weighted median overnight rates published daily by the New York Fed: EFFR is unsecured; SOFR is secured by Treasury repo.)

**Money market rates sitting quietly inside the target range are the visible product of an operating regime that keeps the banking system flush with reserves.** The exception proves the rule: in September 2019, SOFR briefly spiked far above the range when reserves grew scarce (Anbil (2020))—a reminder of why the reserves in the exhibit below matter for the rates here.

For the second half, the question is whether the descent continues. Futures-implied expectations of further cuts now sit in open tension with the inflation picture in this report, and every remaining step down will be argued over. The target range, not the overnight rates, is where that argument will show up.

The rates themselves earn attention only if they misbehave. SOFR printing persistently near the top of the range would be the early signature of reserve scarcity—the 2019 lesson—and would say more about the balance sheet in Part 03 than about the stance of policy.

![Overnight rates have followed the target range down](cb:rates_and_credit:chart/outlook_rates_vs_target)

*SOFR and EFFR vs. the federal funds target range, percent — Sources: Federal Reserve Bank of New York; Federal Reserve Board via FRED. Daily data through July 2026.*

## Section 16: Bills have beaten bonds for six years

the exhibit below follows a dollar invested at the start of 2020 in three equal-weighted portfolios of Treasuries, grouped by remaining maturity: bills of six months or less, notes of two to two and a half years, and notes of four and a half to five years. **The dollar rolled in short bills has grown to [$1.19](cb:rates_and_credit:claim/bills_outperform#bills_dollar); the same dollar in 4.5-to-5-year notes stands at $1.08.**

The gap is the 2022 repricing. When inflation forced the fastest hiking cycle in four decades, the longest portfolio here lost almost 9 percent in 2022 alone and did not regain its starting value until mid-2024. The bill portfolio never had a losing year; it simply compounded at the policy rates described in this report, earning roughly 5 percent in each of 2023 and 2024 as the funds rate peaked.

The ranking began to turn. 2025 was the first year since 2020 in which the longest portfolio outran bills—7 percent against 4—as the easing cycle pulled short rates down and longer yields followed. The turn has not carried into 2026: through June, bills are ahead again. Whether the reversal resumes is the duration question for the second half: further cuts would restart it, while the inflation re-acceleration of this report is the standing argument against them.

One honest limitation: the portfolios shown here stop at five years of maturity, so the exhibit understates both the 2022 damage and the subsequent recovery at the long end of the curve. this report extends the same construction to the tens and thirties where duration risk lives.

![Six years on, bills are still ahead of bonds](cb:rates_and_credit:chart/outlook_treasury_duration)

*Growth of $1 in equal-weighted Treasury portfolios by remaining maturity — Sources: CRSP Treasury files via WRDS, loaded from the ftsfr `crsp_treasury` pipeline. Monthly data through June 2026.*

## Section 17: Longer-duration bonds' recovery has stalled

this report stops at five years because the portfolios it uses replicate test assets defined only that far out. the exhibit below carries the same equal-weighted construction to the two securities the long curve is quoted on, ten-year notes and thirty-year bonds, built from the underlying CRSP Treasury file. Extending the horizon does not soften that section's conclusion. It sharpens it.

**A dollar invested in thirty-year bonds at the start of 2020 was worth 80 cents at the end of June 2026. The same dollar in ten-year notes has clawed its way back to $1.04.** Six and a half years on, the long bond has lost a fifth of its capital while the note has barely broken even.

Almost all of it arrived at once. Thirty-year bonds lost [30.2 percent](cb:rates_and_credit:claim/long_bond_recovery#dd_2022) in 2022, against [13.3 percent](cb:rates_and_credit:claim/long_bond_drawdown#dd_recent) for tens, and from their July 2020 peak to their October 2023 trough they fell 46.5 percent—nearly half the capital, in the security that anchors the market's definition of default-free.

2025 looked like the turn: the long bond returned 4.7 percent, its best year since 2020. It has not continued. 2026 has added 0.9 percent through June, and the trailing twelve months come to 2.6 percent—behind the 3.8 percent earned by the short bill portfolio of this report. What investors demand for bearing duration has been rising rather than falling (Christensen (2012)). Duration has still not beaten cash.

![Ten-year notes recovered; thirty-year bonds did not](cb:rates_and_credit:chart/outlook_treasury_long_duration)

*Growth of $1 in equal-weighted portfolios of 10-year notes and 30-year bonds — Sources: CRSP Treasury files via WRDS, loaded from the ftsfr `crsp_treasury` pipeline. Monthly data through June 2026.*

## Section 18: The curve has flattened from the front

the exhibit below plots the zero-coupon Treasury curve that the Federal Reserve Board estimates daily using the model of Gurkaynak (2007), at the latest close and six and twelve months earlier. Where the exhibit below reports realized returns, this exhibit reports current yields.

A year ago the curve still reflected expectations of continued easing: eighteen months of cuts had pulled the front end down to about four percent, and by January the two-to-ten-year slope had rebuilt to roughly 70 basis points, completing the normalization of the 2022–2024 inversion. **Since January the two-year yield has risen about [60 basis points](cb:rates_and_credit:claim/curve_uninversion#slope_mid), one and a half times the rise at ten years, flattening the curve from the front.**

The front-end repricing tracks the inflation re-acceleration in the exhibit below. As expected cuts were priced out, futures markets began pricing hikes: in mid-July markets briefly assigned roughly even odds to a quarter-point increase, and the two-year yield rose above the policy rate itself (Bloomberg (2026)).

The signal is the change in shape, not the level: the curve remains upward-sloping, so this is not a return of the inversion, but a bear flattening as the market reduces its easing expectations. Whether the next move comes from the front, if tightening expectations firm, or from the long end, where term premium and supply press upward, is the rate question for the second half.

![Easing expectations have been priced back out](cb:rates_and_credit:chart/outlook_yield_curve)

*Zero-coupon Treasury yields by years to maturity, percent: latest vs. six and twelve months earlier — Sources: Federal Reserve Board, Gürkaynak–Sack–Wright zero-coupon yields, loaded from the ftsfr `fed_yield_curve` pipeline. Daily data through July 2026.*

## Section 19: The price of Treasury liquidity is normal

Newly auctioned ("on-the-run") Treasuries yield less than seasoned issues with nearly identical cash flows, because trading concentrates in the newest security. For this reason, Gurkaynak (2007) exclude them when fitting the Federal Reserve's yield curve. the exhibit below reports the price of liquidity this implies: the average yield residual of seasoned 10-year notes minus that of the on-the-run issue. (Residuals are bond-equivalent yields less Svensson-implied yields; seasoned means second-off-the-run or older, at least seven years remaining.)

**At the end of June the premium stood at 3 basis points, the middle of its historical range since 2017—an unremarkable reading.** It matches the New York Fed's assessment that Treasury market liquidity entered 2026 at its best since 2021 (Dyer (2026)).

The premium widens sharply when dealer intermediation is impaired. In March 2020 it quadrupled in three weeks, reaching 10 basis points on March 19, and retraced within days of Federal Reserve intervention. Slower-building pressures in spring 2021 and late 2023, periods of heavy auction supply, pushed it near 7 basis points. The April 2025 tariff episode moved it by less than a basis point.

The level also reflects coupon and curve-fitting effects, so we place more weight on rapid changes. Only March 2020 produced a doubling within days; nothing similar is evident at mid-year.

![The price of liquidity sits at its decade norm](cb:rates_and_credit:chart/outlook_otr_premium)

*10-year on-the-run premium over the GSW fitted curve, basis points — Sources: CRSP Treasury files via WRDS; Federal Reserve Svensson yield-curve parameters; loaded from the ftsfr `crsp_treasury` pipeline. Daily data, January 2017–June 2026; 21-day smoothing.*

## Section 21: Credit risk paid off during the easing cycle

the exhibit below follows a dollar invested at the start of 2024 in value-weighted portfolios of US corporate bonds, sorted each month into deciles by credit spread. The exhibit shows the two ends of the credit distribution and its middle. **The dollar in the widest-spread decile grew to [$1.10](cb:rates_and_credit:claim/hy_outperforms_ig#hy_dollar) by December; the same dollar in the tightest-spread decile reached $1.04.**

The widest decile earned [10.4 percent](cb:rates_and_credit:claim/hy_annualized#hy_ann) on the year—roughly triple the tightest decile—with its steepest climb from July through September, a run that culminated in the Federal Reserve's first cut. The middle decile fell to $0.96 in April near the Treasury yield peak, climbed from July through September, then gave up ground in October and December as Treasury yields rose. It ultimately finished barely above $1.01. The portfolios are built from TRACE transaction data by Dickerson (2026).

Looking forward, credit spreads entered 2026 in the tightest few percent of the past twenty-five years (Kirsch (2026)), with the investment-grade premium roughly half its long-run average. This tightness suggests that corporate bonds may be overpriced—investors are collecting little for bearing credit risk. The second half of 2026 will test whether spreads widen if the Fed raises rates.

Caveat: the public corporate bond data end in December 2024, because the spread variable behind the sort is not yet populated for 2025. The exhibit speaks to the easing cycle's first months, not its aftermath.

![The widest spreads earned the most as easing began](cb:rates_and_credit:chart/outlook_corp_credit)

*Growth of $1 in value-weighted corporate bond portfolios sorted by credit spread — Sources: Open Source Bond Asset Pricing (TRACE), loaded from the ftsfr `corp_bond_returns` pipeline. Monthly data through December 2024.*

## Section 22: Riskier credit paid more through the rate shock

Credit protection was not priced evenly through the initial phase of the hiking cycle. the exhibit below tracks the growth of $1 in five-year CDS portfolios sorted each month into credit-spread quintiles. From January 2022 through November 2023, the highest-spread quintile gained [11.7 percent](cb:rates_and_credit:claim/cdx_hy_vs_ig#cdx_hy), compared with [1.9 percent](cb:rates_and_credit:claim/cdx_hy_vs_ig#cdx_ig) for the middle quintile and 0.7 percent for the lowest-spread quintile.

**Over the 2022–23 rate shock, CDS returns rose sharply with credit risk: the highest-spread portfolio earned more than ten times the lowest-spread portfolio.**

The gap reflects the compensation embedded in riskier credits rather than a uniform repricing of corporate default risk. Investors exposed to the highest-spread names received substantially more return over this period, but that premium came with the greater sensitivity to default and spread shocks that makes credit protection valuable precisely when markets deteriorate.

The exhibit's data end in November 2023, so it does not establish where protection trades today or how the subsequent easing cycle changed the price of credit risk. The ftsfr pipeline behind the exhibit pulls the Markit annual tables only through 2023, so extending that pull, not refreshing the local vintage, is what a current credit-market signal requires.

![High-spread CDS portfolios earned the most in 2022–23](cb:rates_and_credit:chart/outlook_cds_returns)

*Growth of $1 in five-year CDS portfolios by credit-spread quintile — Sources: Markit CDS via WRDS, loaded from the ftsfr `cds_returns` pipeline. Monthly data, January 2022 through November 2023.*
