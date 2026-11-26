"""Build the synthetic test data in fixture/raw/, in the same layout fetch.py writes.

Every company and number is invented (one company borrows the ticker MSI so problem
11 has a target). The data plants the traps real SEC data has: three revenue
concepts, a concept switch mid-series, missing years, a gross-profit tie-out
failure, losses, nested SIC ranges and a company with no usable SIC.
"""
import json
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from concepts import DURATION, INSTANT, YEARS, frame_name  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent / "raw"
rng = random.Random(2027)

SICS = [3663, 3663, 3663, 3663, 3663, 7372, 7372, 7372, 7372, 7372, 7372,
        5331, 5331, 5331, 5331, 5331, 2834, 2834, 2834, 2834, 2834,
        4911, 4911, 4911, 4911, 4911, 3571, 3571, 3571, 3571, 3571]
GM = {3663: 0.48, 7372: 0.72, 5331: 0.27, 2834: 0.65, 4911: 0.40, 3571: 0.38}
OM = {3663: 0.22, 7372: 0.18, 5331: 0.05, 2834: 0.20, 4911: 0.15, 3571: 0.12}

companies = []
for i, sic in enumerate(SICS):
    cik = 1000 + i
    ticker = "MSI" if i == 0 else f"T{i:02d}"
    companies.append(dict(cik=cik, ticker=ticker, name=f"Example Co {i:02d}" if i else "Example Communications Inc",
                          sic=sic, base=rng.uniform(0.6e9, 12e9),
                          g=0.10 if ticker in ("T03", "T11") else rng.uniform(-0.05, 0.18)))
companies.append(dict(cik=1990, ticker="NOSIC", name="Shell Holdings", sic=9999, base=2e9, g=0.03))

frames = {(c, y): [] for c in DURATION + INSTANT for y in YEARS}


def put(concept, y, cik, val):
    rec = {"accn": f"0000{cik}-{y}", "cik": cik, "entityName": "x", "loc": "US-XX", "end": f"{y}-12-31",
           "val": round(val)}
    if concept in DURATION:
        rec["start"] = f"{y}-01-01"
    frames[(concept, y)].append(rec)


for k, c in enumerate(companies):
    sic = c["sic"]
    rev = c["base"]
    equity = rev * rng.uniform(0.4, 1.2)
    for y in YEARS:
        shock = rng.uniform(-0.12, 0.12)
        if c["ticker"] in ("T03", "T11"):
            shock = 0.0  # steady growers for problem 13
        rev = rev * (1 + c["g"] + shock)
        if c["ticker"] == "T07" and y == 2022:
            continue  # missing year
        # revenue concept choice
        if k % 4 == 0:
            put("Revenues", y, c["cik"], rev)
        elif k % 4 == 1:
            put("RevenueFromContractWithCustomerExcludingAssessedTax", y, c["cik"], rev)
        elif k % 4 == 2:
            put("Revenues", y, c["cik"], rev)  # both reported: Revenues wins
            put("RevenueFromContractWithCustomerExcludingAssessedTax", y, c["cik"], rev * 0.97)
        else:
            put("SalesRevenueNet" if y <= 2020 else "RevenueFromContractWithCustomerExcludingAssessedTax",
                y, c["cik"], rev)
        gm = GM.get(sic, 0.3) + rng.uniform(-0.06, 0.06)
        cogs = rev * (1 - gm)
        gp = rev - cogs
        if (c["ticker"], y) in {("T05", 2024), ("T13", 2023)}:
            gp *= 1.08  # tie-out failure
        put("CostOfRevenue", y, c["cik"], cogs)
        put("GrossProfit", y, c["cik"], gp)
        om = OM.get(sic, 0.1) + rng.uniform(-0.10, 0.06)
        if c["ticker"] in {"T09", "T20"} and y >= 2023:
            om = -abs(om) - 0.05
        oi = rev * om
        put("OperatingIncomeLoss", y, c["cik"], oi)
        ni = oi * rng.uniform(0.6, 0.85)
        put("NetIncomeLoss", y, c["cik"], ni)
        if sic in (7372, 2834, 3663):
            put("ResearchAndDevelopmentExpense", y, c["cik"], rev * rng.uniform(0.08, 0.2))
        cfo = ni + rev * rng.uniform(0.0, 0.08)
        capex = rev * rng.uniform(0.02, 0.12) * (2.2 if sic == 4911 else 1)
        put("NetCashProvidedByUsedInOperatingActivities", y, c["cik"], cfo)
        put("PaymentsToAcquirePropertyPlantAndEquipment", y, c["cik"], capex)
        equity = equity + ni * 0.6
        assets = equity * rng.uniform(1.8, 3.5)
        put("Assets", y, c["cik"], assets)
        put("Liabilities", y, c["cik"], assets - equity)
        put("StockholdersEquity", y, c["cik"], equity)
        put("CashAndCashEquivalentsAtCarryingValue", y, c["cik"], assets * rng.uniform(0.03, 0.15))

# A company in the frames with no submission record (outside the fetch universe)
for y in YEARS:
    put("Revenues", y, 4242, 3e8)

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "frames").mkdir(exist_ok=True)
(OUT / "submissions").mkdir(exist_ok=True)
for (concept, y), data in frames.items():
    (OUT / "frames" / f"{concept}_{frame_name(concept, y)}.json").write_text(json.dumps({"data": data}))
tick = {"fields": ["cik", "name", "ticker", "exchange"],
        "data": [[c["cik"], c["name"], c["ticker"], "NYSE"] for c in companies] + [[4242, "Tiny Corp", "TINY", "OTC"]]}
(OUT / "tickers.json").write_text(json.dumps(tick))
for c in companies:
    (OUT / "submissions" / f"CIK{c['cik']:010d}.json").write_text(json.dumps(
        {"cik": str(c["cik"]), "name": c["name"], "sic": str(c["sic"]), "sicDescription": "x", "fiscalYearEnd": "1231"}))
print(f"fixture: {len(companies)} companies")
