from __future__ import annotations

import csv
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python scripts/validate_results.py data/test_results.csv")
        return 2

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"File not found: {path}")
        return 2

    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    sales_changes = sum(1 for r in rows if int(r.get("sales_recorded", "0") or 0) > 0)
    fulfilled_quotes = sum(1 for r in rows if "SALES_DATA" in (r.get("response") or ""))
    unfulfilled = len(rows) - fulfilled_quotes

    print(f"Total requests: {len(rows)}")
    print(f"Sales-recorded requests: {sales_changes}")
    print(f"Quotes with SALES_DATA: {fulfilled_quotes}")
    print(f"Unfulfilled requests: {unfulfilled}")

    ok = sales_changes >= 3 and fulfilled_quotes >= 3 and unfulfilled >= 1
    print("Rubric check:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
