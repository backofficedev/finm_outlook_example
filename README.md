# FINM Summer 2026 Economic & Market Outlook — Multi-Pipeline ChartBook Example

A full-scale, 5-pipeline [ChartBook](https://github.com/backofficedev/chartbook) `0.7.0` example adapting the 27-section **Summer 2026 Economic & Market Outlook** (`finm-32900/finm_midterm_report`, `summer-2026`) into a verifiable, cross-linked research workspace.

## Architecture

| Pipeline | Scope | Charts | Tables | Claims | Notes |
| --- | --- | ---: | ---: | ---: | ---: |
| [`real_economy/`](./real_economy) | Part 01: Growth, inflation, consumer spending, labor, trade, housing, federal interest | 10 | 1 | 30 | — |
| [`equities_and_vol/`](./equities_and_vol) | Part 02: S&P 500 VW vs. EW, breadth, margins, VIX, put carry, style dispersion | 6 | 1 | 18 | — |
| [`rates_and_credit/`](./rates_and_credit) | Part 03: Fed funds & SOFR, 10y–2y curve, TIPS, T-bill vs. long-bond, credit spreads | 7 | 1 | 21 | — |
| [`financial_system/`](./financial_system) | Part 04: Fed balance sheet, bank deposits, repo spreads, hedge-fund basis trade | 4 | 1 | 12 | — |
| [`midterm_report/`](./midterm_report) | Synthesis (`mode = "results"`), executive claims, Markdown notes, 44-page XeLaTeX report, Excel IV&V | 1 | 1 | 8 | 4 |
| **Total** | **27 report sections** | **28** | **5** | **89** | **4** |

### Key ChartBook 0.7 Features Demonstrated
- **Cross-pipeline `mode = "results"` dependencies**: `midterm_report` pins all four upstream domain pipelines via `chartbook.toml` `[dependencies]` and links directly to upstream claims, tables, and charts.
- **89 claims with human `definition` reviews**: Every pipeline passes `chartbook audit --check` with 0 open holes.
- **Cross-linked Markdown notes**: `midterm_report/notes/` contains 4 executive & domain outlook notes (`executive_summary.md`, `macro_and_rates.md`, `equities_and_credit.md`, `financial_plumbing.md`) with clickable `cb:` claim and chart links.
- **44-page XeLaTeX PDF (`midterm_report/reports/finm_midterm_report.pdf`)**: Uses `finm_outlook.sty` and `\cbcheck` (`chartbook-values.tex` + `fact-check.tex`) to ground 151 inline citations across all 27 sections.
- **Automated Excel IV&V (`midterm_report/reports/fact-check.xlsx`)**: Generated via `chartbook check-tex --xlsx`, with `Document Citations` (152 rows, hyperlinked `Open in Catalog` URLs) and `Assets & Lineage` (99 rows).

> **Note:** All four domain pipelines generate deterministic synthetic series calibrated to the Summer 2026 stylized facts so the entire workspace builds offline without external API keys.

## Quickstart

Use an isolated store and cache (or your own configured ChartBook store):

```bash
export HOME=/tmp/finm-outlook/home
export CHARTBOOK_STORE=/tmp/finm-outlook/store
export CHARTBOOK_GIT_CACHE=/tmp/finm-outlook/gitcache
export CHARTBOOK_TRUST=all

# 1. Run and snapshot the 4 upstream domain pipelines
for p in real_economy equities_and_vol rates_and_credit financial_system; do
  (cd "$p" && chartbook run --no-site && chartbook audit --check && chartbook snapshot)
done

# 2. Build the synthesis pipeline (runs chartbook check-tex, xelatex, and fact-check.xlsx)
(cd midterm_report && chartbook run --no-site && chartbook audit --check && chartbook snapshot)

# 3. Build the unified multi-pipeline catalog site and standalone report site
chartbook catalog build -o /tmp/finm-outlook/catalog-site
(cd midterm_report && CHARTBOOK_SITE_CATALOG_URL=http://127.0.0.1:8000/catalog-site chartbook build --no-run -o /tmp/finm-outlook/midterm-report-site)
```
