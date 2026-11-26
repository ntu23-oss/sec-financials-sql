-- Problem 6: Sector leaders
-- Idea: Top-N per group: ROW_NUMBER partitioned by sector, filter rank <= 3.

WITH m AS (
  SELECT cs.sector, cs.ticker, 100*f.value/r.revenue AS om
  FROM revenue_clean r JOIN company_sectors cs USING (cik)
  JOIN facts f ON f.cik=r.cik AND f.fy=r.fy AND f.concept='OperatingIncomeLoss'
  WHERE r.fy=2025),
k AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY sector ORDER BY om DESC, ticker) AS rank_in_sector FROM m)
SELECT sector, ticker, ROUND(om,1) AS operating_margin_pct, rank_in_sector
FROM k WHERE rank_in_sector <= 3 ORDER BY sector, rank_in_sector
