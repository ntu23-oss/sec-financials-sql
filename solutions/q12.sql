-- Problem 12: Market concentration
-- Idea: Shares with a window SUM, top-4 with ROW_NUMBER, HHI as the sum of squared percentage shares.

WITH s AS (
  SELECT cs.sector, r.revenue, 100*r.revenue/SUM(r.revenue) OVER (PARTITION BY cs.sector) AS share,
         ROW_NUMBER() OVER (PARTITION BY cs.sector ORDER BY r.revenue DESC) AS rk
  FROM revenue_clean r JOIN company_sectors cs USING (cik) WHERE r.fy=2025)
SELECT sector, COUNT(*) AS n_companies, ROUND(SUM(share) FILTER (WHERE rk<=4),1) AS cr4_pct, ROUND(SUM(share*share),0) AS hhi
FROM s GROUP BY sector ORDER BY hhi DESC, sector
