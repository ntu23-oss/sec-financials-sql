"""Run every passing solution on the real data and save the results.

    python3 run.py                         # financials.duckdb -> results/
    python3 run.py --db fixture/fixture.duckdb --out /tmp/try   # dry run on the fixture

A query runs on real data only after it passes check.py, so nothing unverified
lands in results/. Writes results/qNN.csv and results/SUMMARY.md (first 15 rows
of each, as markdown tables, for the README).
"""
import argparse
import json
import pathlib
import re

import duckdb

from check import HERE, N_PROBLEMS, check, connect, read_solution


def title(q):
    m = re.search(rf"\*\*{q}\. ([^*]+)\*\*", (HERE / "PROBLEMS.md").read_text())
    return m.group(1).rstrip(".") if m else f"Problem {q}"


def _fmt(v):
    """Money and ratios get thousands separators; IDs, years and counts stay plain."""
    if v is None or (isinstance(v, float) and v != v):
        return ""
    if isinstance(v, float):
        return f"{v:,.2f}".rstrip("0").rstrip(".") if abs(v) >= 1000 else f"{v:g}"
    return str(v)


def md_table(df, n=15):
    head = df.head(n)
    lines = ["| " + " | ".join(head.columns) + " |", "|" + "---|" * len(head.columns)]
    for row in head.itertuples(index=False):
        lines.append("| " + " | ".join(_fmt(v) for v in row) + " |")
    if len(df) > n:
        lines.append(f"\n*{len(df) - n} more rows in the CSV.*")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(HERE / "financials.duckdb"))
    ap.add_argument("--out", default=str(HERE / "results"))
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    answers = json.loads((HERE / "fixture" / "answers.json").read_text())
    fx = connect()
    real = duckdb.connect(a.db, read_only=True)
    n_co, n_facts = real.execute("SELECT (SELECT COUNT(*) FROM companies), (SELECT COUNT(*) FROM facts)").fetchone()
    parts = [f"# Results\n\nRun on {n_co:,} companies and {n_facts:,} facts from SEC XBRL filings.\n"]
    for q in range(1, N_PROBLEMS + 1):
        if check(q, fx, answers) is not True:
            continue
        df = real.execute(read_solution(q)).df()
        df.to_csv(out / f"q{q:02d}.csv", index=False)
        parts.append(f"## {q}. {title(q)}\n\n{md_table(df)}\n")
    (out / "SUMMARY.md").write_text("\n".join(parts))
    print(f"wrote {out / 'SUMMARY.md'}")


if __name__ == "__main__":
    main()
