# sec-financials-sql

SQL analysis of public-company financial statements, built from SEC XBRL filings for every U.S. filer with at least $500M in revenue. Thirteen questions, from cleaning messy reporting data to peer benchmarks and market concentration, each answered in DuckDB SQL and checked against a test dataset with known answers.

## Why this data is interesting to query

XBRL financials look clean and aren't. The same line item comes under different tags (revenue alone has three common ones, and companies switch between them), fiscal years don't line up with calendar years, some years are missing, and reported subtotals don't always tie out. Problems 1, 2 and 8 deal with that directly; everything after builds on the cleaned views.

## Questions

| Part | Problems |
|---|---|
| Shaping the data | Sector mapping from nested SIC ranges; one revenue figure per company-year from competing tags |
| Ranking and growth | Largest companies, fastest growers, sector margin medians, sector leaders, five-year CAGR |
| Checking the numbers | Gross profit tie-out failures, negative free cash flow, ROE on average equity and leverage |
| Analysis | Motorola Solutions against its SIC peers, CR4 and HHI concentration by sector, companies that never had a down year |

Full specs in [PROBLEMS.md](PROBLEMS.md), queries in [solutions/](solutions/), output in [results/SUMMARY.md](results/SUMMARY.md).

## Findings
Across 2,023 U.S. filers with at least $500M in revenue, the tie-out check proved to be most useful. Reported gross profit failed to reconcile with revenue minus cost of revenue for a few dozen company-years, Autohome was off by more than 5,000%, consistent with mixed RMB and USD tags, and eHealth was off about 60%, from a nonstandard cost tag. Tag inconsistency also drives false signals elsewhere: BlackRock's apparent 89% revenue growth in 2025 comes from a change in which revenue tag it reported, not from the business. Return on equity of 1,603% at Colgate-Palmolive and 289% at Boeing is real arithmetic on equity shrunk by years of buybacks and losses, a reminder that ROE needs a balance-sheet check. Among companies sharing its SIC code, namely Qualcomm, Ubiquiti, and Vislink, Motorola Solutions sits in the middle on operating margin at 25.6%, with 8% revenue growth. The comparison also shows where public data falls short. SIC codes are coarse, so Motorola's closest competitors in public safety technology file under other codes and don't appear in its peer group. A better benchmark would use a hand-picked peer set, which is the next thing I'd add.


## Procedure Notes

```
fetch.py     download SEC frames, tickers and SIC codes into raw/   (needs SEC_USER_AGENT)
build.py     load raw/ into financials.duckdb: companies, facts, sectors + two cleaned views
check.py     run a solution on the synthetic fixture and compare to a hashed answer
run.py       run every passing solution on the real data -> results/
fixture/     invented companies that plant the real data's traps; answers stored as hashes only
```

A query only runs on real data after it passes on the fixture, so every published result comes from a tested query.

```bash
pip install -r requirements.txt
export SEC_USER_AGENT="Your Name your-contact-address"
python3 fetch.py && python3 build.py
python3 check.py all
python3 run.py
```

## Caveats

- SEC frames align each filing to the nearest calendar year, so "fy 2024" for a company with a June year end is its fiscal year ending mid-2024.
- Sectors come from SIC codes, which are coarse and sometimes stale.
- Financial companies report revenue differently; margins for banks and insurers aren't comparable to the rest.
