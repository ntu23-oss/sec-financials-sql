"""Load raw/ (or fixture/raw/) into a DuckDB database.

    python3 build.py                                  # raw/ -> financials.duckdb
    python3 build.py --raw fixture/raw --db fixture/fixture.duckdb

Tables
  companies(cik, ticker, name, exchange, sic, sic_description, fiscal_year_end)
      Only companies with an SIC lookup (the fetch universe). A company with no listed
      ticker gets its name in the ticker column, so every row has a label.
  facts(cik, concept, fy, period, value, start_date, end_date, accn)
      Long format: one row per company, concept and year. Values in USD.
      fy is the calendar year of SEC's frame (CY2024 -> 2024).
  sectors(sic_from, sic_to, sector)
      Some ranges sit inside wider ones: use the narrowest range that fits.

Views (for problems 3 onward; problems 1 and 2 ask you to build these yourself)
  company_sectors(cik, ticker, name, sector)
  revenue_clean(cik, fy, revenue)
"""
import argparse
import json
import pathlib

import duckdb
import pandas as pd

from concepts import DURATION, INSTANT, REVENUE_PRECEDENCE, YEARS, frame_name

HERE = pathlib.Path(__file__).resolve().parent


def build(raw: pathlib.Path, db: pathlib.Path):
    if db.exists():
        db.unlink()
    con = duckdb.connect(str(db))

    t = json.loads((raw / "tickers.json").read_text())
    tick = {}
    for row in t["data"]:
        rec = dict(zip(t["fields"], row))
        tick.setdefault(rec["cik"], rec)  # first listed ticker per company

    subs = [json.loads(p.read_text()) for p in sorted((raw / "submissions").glob("*.json"))]
    companies = pd.DataFrame([
        (int(s["cik"]), (tick.get(int(s["cik"]), {}).get("ticker") or (s.get("tickers") or [None])[0] or s["name"]), s["name"],
         tick.get(int(s["cik"]), {}).get("exchange"),
         int(s["sic"]) if s.get("sic") else None, s.get("sicDescription"), s.get("fiscalYearEnd"))
        for s in subs], columns=["cik", "ticker", "name", "exchange", "sic", "sic_description", "fiscal_year_end"])
    con.execute("""CREATE TABLE companies AS SELECT cik::INTEGER AS cik, ticker::VARCHAR AS ticker, name::VARCHAR AS name,
                   exchange::VARCHAR AS exchange, sic::INTEGER AS sic, sic_description::VARCHAR AS sic_description,
                   fiscal_year_end::VARCHAR AS fiscal_year_end FROM companies""")

    rows = []
    for concept in DURATION + INSTANT:
        for y in YEARS:
            p = raw / "frames" / f"{concept}_{frame_name(concept, y)}.json"
            if not p.exists():
                continue
            for d in json.loads(p.read_text())["data"]:
                rows.append((d["cik"], concept, y, frame_name(concept, y), float(d["val"]),
                             d.get("start"), d["end"], d.get("accn")))
    facts = pd.DataFrame(rows, columns=["cik", "concept", "fy", "period", "value", "start_date", "end_date", "accn"])
    con.execute("""CREATE TABLE facts AS SELECT cik::INTEGER AS cik, concept::VARCHAR AS concept, fy::INTEGER AS fy,
                   period::VARCHAR AS period, value::DOUBLE AS value, start_date::DATE AS start_date,
                   end_date::DATE AS end_date, accn::VARCHAR AS accn FROM facts""")
    con.execute("DELETE FROM facts WHERE cik NOT IN (SELECT cik FROM companies)")

    con.execute(f"CREATE TABLE sectors AS SELECT * FROM read_csv_auto('{HERE / 'sectors.csv'}')")

    con.execute("""
        CREATE VIEW company_sectors AS
        SELECT c.cik, c.ticker, c.name, s.sector
        FROM companies c
        JOIN sectors s ON c.sic BETWEEN s.sic_from AND s.sic_to
        QUALIFY ROW_NUMBER() OVER (PARTITION BY c.cik ORDER BY s.sic_to - s.sic_from) = 1""")
    whens = " ".join(f"WHEN '{c}' THEN {i}" for i, c in enumerate(REVENUE_PRECEDENCE))
    con.execute(f"""
        CREATE VIEW revenue_clean AS
        SELECT cik, fy, value AS revenue
        FROM facts
        WHERE concept IN ({", ".join(f"'{c}'" for c in REVENUE_PRECEDENCE)})
        QUALIFY ROW_NUMBER() OVER (PARTITION BY cik, fy ORDER BY CASE concept {whens} END) = 1""")
    n = con.execute("SELECT COUNT(*) FROM companies").fetchone()[0]
    m = con.execute("SELECT COUNT(*) FROM facts").fetchone()[0]
    con.close()
    print(f"{db.name}: {n:,} companies, {m:,} facts")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(HERE / "raw"))
    ap.add_argument("--db", default=str(HERE / "financials.duckdb"))
    a = ap.parse_args()
    build(pathlib.Path(a.raw), pathlib.Path(a.db))
