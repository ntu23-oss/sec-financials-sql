"""Download the raw SEC data into raw/. Run this on your own machine.

SEC asks every client to identify itself with a name and contact address. Set it
once in your shell (it is read from the environment, never stored in this repo):

    export SEC_USER_AGENT="Your Name your-contact-address"
    python3 fetch.py                    # about 5-10 minutes
    python3 fetch.py --min-revenue 1e9  # universe for the SIC lookup (default $500M)

Sources (all public, no key needed):
  - company_tickers_exchange.json: CIK, name, ticker, exchange
  - XBRL frames API: one value per company per concept per year
  - submissions API: SIC industry code and fiscal year end, per company
SEC's fair-access limit is 10 requests a second; this script stays under it.
"""
import argparse
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

from concepts import DURATION, INSTANT, REVENUE_PRECEDENCE, YEARS, frame_name

RAW = pathlib.Path(__file__).resolve().parent / "raw"
PAUSE = 0.15


def get(url, ua):
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Encoding": "identity"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                time.sleep(PAUSE)
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 ** attempt)
    sys.exit(f"Gave up on {url}")


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-revenue", type=float, default=5e8,
                    help="fetch SIC codes for companies with latest-year revenue at least this")
    args = ap.parse_args()
    ua = os.environ.get("SEC_USER_AGENT")
    if not ua:
        sys.exit('Set SEC_USER_AGENT first, e.g. export SEC_USER_AGENT="Your Name your-contact-address"')

    print("tickers")
    save(RAW / "tickers.json", get("https://www.sec.gov/files/company_tickers_exchange.json", ua))

    for concept in DURATION + INSTANT:
        for y in YEARS:
            out = RAW / "frames" / f"{concept}_{frame_name(concept, y)}.json"
            if out.exists():
                continue
            print("frame", concept, frame_name(concept, y))
            data = get(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{concept}/USD/{frame_name(concept, y)}.json", ua)
            save(out, data or {"data": []})

    # Universe for the SIC lookup: anyone with enough revenue in the latest year.
    latest = max(YEARS)
    ciks = set()
    for concept in REVENUE_PRECEDENCE:
        f = json.loads((RAW / "frames" / f"{concept}_CY{latest}.json").read_text())
        ciks |= {d["cik"] for d in f["data"] if d["val"] >= args.min_revenue}
    print(f"submissions for {len(ciks)} companies")
    for i, cik in enumerate(sorted(ciks)):
        out = RAW / "submissions" / f"CIK{cik:010d}.json"
        if out.exists():
            continue
        s = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", ua)
        if s:
            save(out, {k: s.get(k) for k in ("cik", "name", "tickers", "sic", "sicDescription", "fiscalYearEnd")})
        if i % 100 == 0:
            print(f"  {i}/{len(ciks)}")
    print("done: now run python3 build.py")


if __name__ == "__main__":
    main()
