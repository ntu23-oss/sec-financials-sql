-- Problem 2: One revenue number per company-year
-- Idea: Rank the competing revenue tags inside each (cik, fy) with a CASE-based precedence; keep rank 1.

SELECT cik, fy, ROUND(value/1e6,1) AS revenue_musd, concept AS source_concept
FROM facts
WHERE concept IN ('Revenues','RevenueFromContractWithCustomerExcludingAssessedTax','SalesRevenueNet')
QUALIFY ROW_NUMBER() OVER (PARTITION BY cik, fy ORDER BY CASE concept WHEN 'Revenues' THEN 0 WHEN 'RevenueFromContractWithCustomerExcludingAssessedTax' THEN 1 ELSE 2 END) = 1
