# FINM 2026 Economic & Market Outlook — 100% Public-Domain Multi-Tier ChartBook Example

A **6-pipeline, 3-tier** [ChartBook](https://github.com/backofficedev/chartbook) `0.7.0` example built **entirely on live public-domain data**—no API keys, no WRDS/vendor logins, and zero synthetic placeholders.

## Architecture (3 Tiers, 6 Pipelines)

| Tier | Pipeline | Public Sources | Charts | Tables | Claims | Notes |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| **Tier 1** | [`real_economy/`](./real_economy) | **FRED** (BEA, BLS, Census, Fed Board) | 10 | 1 | 20 | — |
| **Tier 1** | [`edgar_fundamentals/`](./edgar_fundamentals) | **SEC EDGAR** XBRL CompanyFacts API | 4 | 1 | 12 | — |
| **Tier 1** | [`rates_and_curve/`](./rates_and_curve) | **Fed Board** GSW/H.15 & **NY Fed** SOFR/EFFR | 4 | 1 | 12 | — |
| **Tier 1** | [`financial_system/`](./financial_system) | **OFR** Short-Term Funding & **Fed** H.4.1/H.8/CRE | 4 | 1 | 12 | — |
| **Tier 2** | [`macro_market_synthesis/`](./macro_market_synthesis) | Pins all 4 Tier-1 pipelines (`mode = "results"`) | 1 | 1 | 6 *(depth 2)* | — |
| **Tier 3** | [`midterm_report/`](./midterm_report) | Pins Tier 2 + Tier 1 (`mode = "results"`) | — | — | 4 *(depth 3)* | 5 |
| **Total** | **22 Report Sections** | **5 Public-Domain Sources** | **23** | **5** | **66** | **5** |

### What This Example Demonstrates
- **Multi-tier claim lineage (`depth 0 -> depth 1 -> depth 2 -> depth 3`)**: From raw FRED/EDGAR/GSW/OFR dataframes up to `exec_2026_outlook_pillar` (48-claim upstream cone), every claim is hash-verified with human `definition` reviews (`chartbook audit --check`).
- **Inline-linked Markdown notes**: `midterm_report/notes/` embeds all 5 domain summary tables, all 23 live-data charts, and inline `cb:` claim links inside analytical prose.
- **XeLaTeX PDF (`midterm_report/reports/finm_midterm_report.pdf`)**: 22-section report with 60 `\cbcheck` citations verified by `chartbook claims check-tex`.
- **Automated Excel IV&V (`midterm_report/reports/fact-check.xlsx`)**: Hyperlinked audit workbook linking every cited number and exhibit back to the ChartBook catalog.

## Quickstart

```bash
export HOME=/tmp/finm-outlook/home
export CHARTBOOK_STORE=/tmp/finm-outlook/store
export CHARTBOOK_GIT_CACHE=/tmp/finm-outlook/gitcache
export CHARTBOOK_TRUST=all

# 1. Run, audit, and snapshot the 4 Tier-1 public-data pipelines
for p in real_economy edgar_fundamentals rates_and_curve financial_system; do
  (cd "$p" && chartbook run && chartbook audit --check && chartbook snapshot)
done

# 2. Run, audit, and snapshot Tier-2 synthesis
(cd macro_market_synthesis && chartbook run && chartbook audit --check && chartbook snapshot)

# 3. Build Tier-3 report (PDF + fact-check.xlsx + docs), audit, and snapshot
(cd midterm_report && chartbook run && chartbook audit --check && chartbook snapshot)

# 4. Build the unified catalog site and standalone report site
chartbook catalog build
(cd midterm_report && CHARTBOOK_SITE_CATALOG_URL=http://127.0.0.1:8000/catalog-site chartbook docs build -f)
```
