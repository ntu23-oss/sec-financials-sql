-- Problem 3: Largest companies
-- Idea: Plain join of the two cleaned views; ORDER BY the unrounded value so ties can't reorder.

SELECT cs.ticker, cs.name, cs.sector, ROUND(r.revenue/1e6,1) AS revenue_musd
FROM revenue_clean r JOIN company_sectors cs USING (cik)
WHERE r.fy = 2025
ORDER BY r.revenue DESC LIMIT 10
