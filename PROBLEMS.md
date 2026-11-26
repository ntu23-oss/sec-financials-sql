# Problems

Write each answer in `solutions/qNN.sql`, then `python3 check.py N`. The checker runs your query on the synthetic fixture, where the right answer is known. `python3 run.py` then runs every passing query on the real SEC data and saves the results.

**Conventions.** Money in USD millions, `ROUND(value / 1e6, 1)`. Percentages as percent, `ROUND(100 * x, 1)`, unless a problem says otherwise. Columns in the order listed. "Order by" is part of the answer; "any order" means it isn't. Write each query for any year range the data might hold, not for the fixture.

Tables and views are described at the top of `build.py`. Problems 1 and 2 ask you to build the two views yourself, so don't use `company_sectors` or `revenue_clean` there. From problem 3 on, use them.

---

## Part 1: Shaping the data

**1. Sectors.** Each company's sector. A SIC code can sit inside two ranges in `sectors` (3663 is inside both 2000-3999 and 3600-3699): use the narrowest. Leave out companies whose SIC fits no range.
Columns: `ticker, sector`. Any order.

**2. One revenue number per company-year.** Companies tag revenue with different XBRL concepts, some with two at once, and some switch concepts over time. Keep one value per `(cik, fy)`, preferring `Revenues`, then `RevenueFromContractWithCustomerExcludingAssessedTax`, then `SalesRevenueNet`.
Columns: `cik, fy, revenue_musd, source_concept`. Any order.

## Part 2: Ranking and growth

**3. Largest companies.** Top 10 by fiscal 2025 revenue.
Columns: `ticker, name, sector, revenue_musd`. Order by revenue, largest first.

**4. Fastest growers.** Year-over-year revenue growth from 2024 to 2025, for companies with 2024 revenue of at least $1,000M. Top 10.
Columns: `ticker, rev_2024_musd, rev_2025_musd, growth_pct`. Order by `growth_pct` descending, then `ticker`.

**5. Sector margins.** For 2025, each company's gross margin (`GrossProfit` / revenue) and operating margin (`OperatingIncomeLoss` / revenue), then the median of each by sector. Only companies with all three numbers; only sectors with at least 5 such companies. Round the medians, not the company margins.
Columns: `sector, n_companies, median_gross_margin_pct, median_operating_margin_pct`. Order by `median_operating_margin_pct` descending, then `sector`.

**6. Sector leaders.** The 3 highest 2025 operating margins in each sector. Break ties by `ticker`.
Columns: `sector, ticker, operating_margin_pct, rank_in_sector`. Order by `sector`, then `rank_in_sector`.

**7. Five-year CAGR.** Compound annual revenue growth from 2020 to 2025, for companies with positive revenue in both years. Top 10.
Columns: `ticker, cagr_pct`. Order by `cagr_pct` descending, then `ticker`.

## Part 3: Checking the numbers

**8. Gross profit tie-out.** Reported `GrossProfit` should equal revenue minus `CostOfRevenue`. List every company-year where all three exist and the gap is more than 1% of revenue. Gap as a percent of revenue, rounded to 2 decimals, signed (reported minus computed).
Columns: `ticker, fy, gap_pct`. Order by `ticker`, then `fy`.

**9. Cash burn.** Free cash flow is `NetCashProvidedByUsedInOperatingActivities` minus `PaymentsToAcquirePropertyPlantAndEquipment`. Over fiscal 2021-2025, list companies with negative free cash flow in at least 2 years, with their total free cash flow over those years.
Columns: `ticker, negative_years, total_fcf_musd`. Order by `negative_years` descending, then `ticker`.

**10. Returns and leverage.** 2025 return on equity using average equity, `NetIncomeLoss` / ((equity 2024 + equity 2025) / 2), and 2025 `Liabilities` / `Assets`. Only companies with every input and positive average equity. Top 10 by ROE.
Columns: `ticker, roe_pct, liabilities_to_assets_pct`. Order by `roe_pct` descending, then `ticker`.

## Part 4: Analysis

**11. Peer benchmark.** Motorola Solutions (ticker `MSI`) against every company with the same 4-digit SIC, itself included, for 2025: revenue, growth from 2024, operating margin, and where each company's margin falls among the group, `ROUND(100 * PERCENT_RANK() OVER (ORDER BY margin), 0)` on the unrounded margin. Don't hard-code the SIC.
Columns: `ticker, revenue_musd, growth_pct, operating_margin_pct, margin_percentile`. Order by `operating_margin_pct` descending, then `ticker`.

**12. Market concentration.** For each sector in 2025: number of companies, the top 4 companies' share of sector revenue (CR4), and the Herfindahl-Hirschman index, the sum of squared percentage shares, rounded to a whole number.
Columns: `sector, n_companies, cr4_pct, hhi`. Order by `hhi` descending, then `sector`.

**13. Never had a down year.** Companies with revenue in every year from 2019 to 2025 that grew in each year from 2020 to 2025.
Columns: `ticker, rev_2019_musd, rev_2025_musd`. Order by `ticker`.
