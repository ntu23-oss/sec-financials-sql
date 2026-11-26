-- Problem 10: Returns and leverage
-- Idea: Average equity needs two balance-sheet dates; guard against missing inputs and non-positive denominators.

WITH w AS (
  SELECT cik,
    MAX(value) FILTER (WHERE concept='NetIncomeLoss' AND fy=2025) ni,
    MAX(value) FILTER (WHERE concept='StockholdersEquity' AND fy=2024) e24,
    MAX(value) FILTER (WHERE concept='StockholdersEquity' AND fy=2025) e25,
    MAX(value) FILTER (WHERE concept='Liabilities' AND fy=2025) l25,
    MAX(value) FILTER (WHERE concept='Assets' AND fy=2025) a25
  FROM facts GROUP BY cik)
SELECT c.ticker, ROUND(100*ni/((e24+e25)/2),1) AS roe_pct, ROUND(100*l25/a25,1) AS liabilities_to_assets_pct
FROM w JOIN companies c USING (cik)
WHERE ni IS NOT NULL AND e24 IS NOT NULL AND e25 IS NOT NULL AND l25 IS NOT NULL AND a25 IS NOT NULL AND (e24+e25)/2 > 0
ORDER BY roe_pct DESC, c.ticker LIMIT 10
