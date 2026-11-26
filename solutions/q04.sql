-- Problem 4: Fastest growers
-- Idea: Pivot two years into columns with FILTER, filter on size, compute growth, sort with a tie-break.

WITH a AS (SELECT r.cik, MAX(revenue) FILTER (WHERE fy=2024) r24, MAX(revenue) FILTER (WHERE fy=2025) r25
           FROM revenue_clean r GROUP BY r.cik)
SELECT c.ticker, ROUND(r24/1e6,1) AS rev_2024_musd, ROUND(r25/1e6,1) AS rev_2025_musd, ROUND(100*(r25/r24-1),1) AS growth_pct
FROM a JOIN companies c USING (cik)
WHERE r24 >= 1e9 AND r25 IS NOT NULL
ORDER BY growth_pct DESC, c.ticker LIMIT 10
