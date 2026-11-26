"""Check a solution against the synthetic fixture, where the right answer is known.

    python3 check.py 7          # check solutions/q07.sql
    python3 check.py 7 --show   # also print what your query returned
    python3 check.py all        # progress on every problem

Only hashes of the right answers are stored, so the check can't leak them. The
fixture database is rebuilt from fixture/raw/ on first run.
"""
import hashlib
import json
import pathlib
import sys

import duckdb

HERE = pathlib.Path(__file__).resolve().parent
FIXTURE_DB = HERE / "fixture" / "fixture.duckdb"
N_PROBLEMS = 13


def _complete(db):
    try:
        with duckdb.connect(str(db), read_only=True) as con:
            return con.execute("SELECT COUNT(*) FROM revenue_clean").fetchone()[0] > 0
    except Exception:
        return False


def connect():
    if not (FIXTURE_DB.exists() and _complete(FIXTURE_DB)):  # missing, or left half-built by a crash
        sys.path.insert(0, str(HERE))
        from build import build
        build(HERE / "fixture" / "raw", FIXTURE_DB)
    return duckdb.connect(str(FIXTURE_DB), read_only=True)


def norm(v):
    if v is None:
        return "NULL"
    if isinstance(v, float) or hasattr(v, "as_tuple"):
        return f"{float(v):.2f}"
    return str(v)


def fingerprint(rows, ordered):
    lines = ["|".join(norm(v) for v in r) for r in rows]
    if not ordered:
        lines.sort()
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def read_solution(q):
    path = HERE / "solutions" / f"q{q:02d}.sql"
    sql = path.read_text() if path.exists() else ""
    return "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--")).strip().rstrip(";")


def check(q, con, answers, show=False):
    body = read_solution(q)
    if not body:
        print(f"q{q:02d}: no query yet")
        return None
    try:
        rows = con.execute(body).fetchall()
    except Exception as e:
        print(f"q{q:02d}: SQL error -> {e}")
        return False
    a = answers[str(q)]
    ok = fingerprint(rows, a["ordered"]) == a["hash"]
    if ok:
        print(f"q{q:02d}: PASS")
    else:
        hints = []
        if len(rows) != a["rows"]:
            hints.append(f"expected {a['rows']} rows, got {len(rows)}")
        if rows and len(rows[0]) != a["cols"]:
            hints.append(f"expected {a['cols']} columns, got {len(rows[0])}")
        if not hints:
            hints.append("row and column counts match, so check values, rounding or sort order")
        print(f"q{q:02d}: not yet ({'; '.join(hints)})")
    if show:
        for r in rows[:25]:
            print("   ", r)
        if len(rows) > 25:
            print(f"    ... {len(rows) - 25} more rows")
    return ok


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    answers = json.loads((HERE / "fixture" / "answers.json").read_text())
    con = connect()
    if sys.argv[1] == "all":
        results = [check(q, con, answers) for q in range(1, N_PROBLEMS + 1)]
        print(f"\n{sum(r is True for r in results)} of {N_PROBLEMS} passing")
    else:
        check(int(sys.argv[1]), con, answers, "--show" in sys.argv)
