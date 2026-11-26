-- Problem 7: Five-year CAGR
-- Idea: CAGR = (end/start)^(1/years) - 1; write the exponent as 1.0/5, since in Postgres or SQL Server 1/5 is integer division and gives 0.

WITH a AS (SELECT cik, MAX(revenue) FILTER (WHERE fy=2020) r20, MAX(revenue) FILTER (WHERE fy=2025) r25 FROM revenue_clean GROUP BY cik)
SELECT c.ticker, ROUND(100*(POWER(r25/r20, 1.0/5)-1),1) AS cagr_pct
FROM a JOIN companies c USING (cik) WHERE r20 > 0 AND r25 > 0
ORDER BY cagr_pct DESC, c.ticker LIMIT 10
