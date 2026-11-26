"""The XBRL concepts and years this project pulls. Shared by fetch.py, build.py and the fixture."""
YEARS = list(range(2019, 2026))

# Flow concepts: one value per fiscal year (SEC frame CY2024, etc.)
DURATION = [
    "Revenues",
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "SalesRevenueNet",
    "CostOfRevenue",
    "GrossProfit",
    "OperatingIncomeLoss",
    "NetIncomeLoss",
    "ResearchAndDevelopmentExpense",
    "NetCashProvidedByUsedInOperatingActivities",
    "PaymentsToAcquirePropertyPlantAndEquipment",
]

# Stock concepts: balance at year end (SEC frame CY2024Q4I)
INSTANT = [
    "Assets",
    "Liabilities",
    "StockholdersEquity",
    "CashAndCashEquivalentsAtCarryingValue",
]

# Order matters: the first revenue concept a company reports for a year wins.
REVENUE_PRECEDENCE = DURATION[:3]


def frame_name(concept, year):
    return f"CY{year}Q4I" if concept in INSTANT else f"CY{year}"
