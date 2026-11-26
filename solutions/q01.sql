-- Problem 1: Sectors
-- Idea: Join on a range (BETWEEN), then keep the narrowest match per company with QUALIFY + ROW_NUMBER.

SELECT c.ticker, s.sector
FROM companies c JOIN sectors s ON c.sic BETWEEN s.sic_from AND s.sic_to
QUALIFY ROW_NUMBER() OVER (PARTITION BY c.cik ORDER BY s.sic_to - s.sic_from) = 1
