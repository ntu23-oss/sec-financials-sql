-- Problem 8: Gross profit tie-out
-- Idea: Tie-out check: reported subtotal vs. computed subtotal, flag gaps over a tolerance.

WITH w AS (
  SELECT r.cik, r.fy, r.revenue,
    MAX(f.value) FILTER (WHERE f.concept='GrossProfit') gp,
    MAX(f.value) FILTER (WHERE f.concept='CostOfRevenue') cogs
  FROM revenue_clean r JOIN facts f ON f.cik=r.cik AND f.fy=r.fy GROUP BY r.cik, r.fy, r.revenue)
SELECT c.ticker, w.fy, ROUND(100*(gp-(revenue-cogs))/revenue,2) AS gap_pct
FROM w JOIN companies c USING (cik)
WHERE gp IS NOT NULL AND cogs IS NOT NULL AND ABS(gp-(revenue-cogs)) > 0.01*revenue
ORDER BY c.ticker, w.fy
