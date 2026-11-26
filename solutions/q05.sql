-- Problem 5: Sector margins
-- Idea: Pivot concepts per company with FILTER, take MEDIAN by sector, HAVING for the minimum group size.

WITH m AS (
  SELECT cs.sector, cs.cik,
         100*MAX(f.value) FILTER (WHERE f.concept='GrossProfit')/r.revenue AS gm,
         100*MAX(f.value) FILTER (WHERE f.concept='OperatingIncomeLoss')/r.revenue AS om
  FROM revenue_clean r JOIN company_sectors cs USING (cik)
  JOIN facts f ON f.cik=r.cik AND f.fy=r.fy
  WHERE r.fy=2025 GROUP BY cs.sector, cs.cik, r.revenue)
SELECT sector, COUNT(*) AS n_companies, ROUND(MEDIAN(gm),1) AS median_gross_margin_pct, ROUND(MEDIAN(om),1) AS median_operating_margin_pct
FROM m WHERE gm IS NOT NULL AND om IS NOT NULL
GROUP BY sector HAVING COUNT(*) >= 5
ORDER BY median_operating_margin_pct DESC, sector
