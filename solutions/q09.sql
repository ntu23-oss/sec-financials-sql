-- Problem 9: Cash burn
-- Idea: Build FCF per company-year, then COUNT(*) FILTER for negative years and HAVING to keep repeat burners.

WITH y AS (
  SELECT cik, fy,
    MAX(value) FILTER (WHERE concept='NetCashProvidedByUsedInOperatingActivities')
    - MAX(value) FILTER (WHERE concept='PaymentsToAcquirePropertyPlantAndEquipment') AS fcf
  FROM facts WHERE fy BETWEEN 2021 AND 2025 GROUP BY cik, fy)
SELECT c.ticker, COUNT(*) FILTER (WHERE fcf < 0) AS negative_years, ROUND(SUM(fcf)/1e6,1) AS total_fcf_musd
FROM y JOIN companies c USING (cik)
GROUP BY c.cik, c.ticker HAVING COUNT(*) FILTER (WHERE fcf < 0) >= 2
ORDER BY negative_years DESC, c.ticker
