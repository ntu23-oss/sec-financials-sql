-- Problem 11: Peer benchmark
-- Idea: Find the peer group with a subquery on MSI's SIC; PERCENT_RANK over the unrounded margin.

WITH peers AS (SELECT cik, ticker FROM companies WHERE sic = (SELECT sic FROM companies WHERE ticker='MSI')),
w AS (
  SELECT p.ticker,
    MAX(r.revenue) FILTER (WHERE r.fy=2025) r25, MAX(r.revenue) FILTER (WHERE r.fy=2024) r24
  FROM peers p JOIN revenue_clean r USING (cik) GROUP BY p.ticker, p.cik),
o AS (SELECT p.ticker, f.value oi FROM peers p JOIN facts f USING (cik) WHERE f.concept='OperatingIncomeLoss' AND f.fy=2025),
x AS (SELECT w.ticker, r25, r24, 100*oi/r25 om FROM w JOIN o USING (ticker) WHERE r25 IS NOT NULL)
SELECT ticker, ROUND(r25/1e6,1) AS revenue_musd, ROUND(100*(r25/r24-1),1) AS growth_pct, ROUND(om,1) AS operating_margin_pct,
       ROUND(100*PERCENT_RANK() OVER (ORDER BY om),0) AS margin_percentile
FROM x ORDER BY operating_margin_pct DESC, ticker
