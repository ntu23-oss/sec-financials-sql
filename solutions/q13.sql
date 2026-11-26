-- Problem 13: Never had a down year
-- Idea: LAG gives the prior year; check both that revenue rose and that the prior row is exactly one year back.

WITH g AS (
  SELECT cik, fy, revenue, revenue > LAG(revenue) OVER (PARTITION BY cik ORDER BY fy) AS up,
         fy - LAG(fy) OVER (PARTITION BY cik ORDER BY fy) AS gap
  FROM revenue_clean WHERE fy BETWEEN 2019 AND 2025)
SELECT c.ticker, ROUND(MAX(revenue) FILTER (WHERE fy=2019)/1e6,1) AS rev_2019_musd, ROUND(MAX(revenue) FILTER (WHERE fy=2025)/1e6,1) AS rev_2025_musd
FROM g JOIN companies c USING (cik)
GROUP BY c.cik, c.ticker
HAVING COUNT(*)=7 AND COUNT(*) FILTER (WHERE fy>2019 AND up AND gap=1)=6
ORDER BY c.ticker
