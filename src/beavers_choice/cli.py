from __future__ import annotations

import argparse
from pathlib import Path

from .db import generate_financial_report, init_database


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="beavers-choice")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init-db", help="Initialize the SQLite database")
    init_parser.add_argument("--db-path", default=None, help="Path to SQLite DB")

    run_parser = subparsers.add_parser("run-requests", help="Run quote requests from CSV")
    run_parser.add_argument(
        "--requests",
        default="data/quote_requests_sample.csv",
        help="Path to quote requests CSV",
    )
    run_parser.add_argument(
        "--output",
        default="data/test_results.csv",
        help="Path to write test results CSV",
    )
    run_parser.add_argument("--db-path", default=None, help="Path to SQLite DB")

    report_parser = subparsers.add_parser("financial-report", help="Print financial report")
    report_parser.add_argument("--as-of", required=True, help="Date YYYY-MM-DD")
    report_parser.add_argument("--db-path", default=None, help="Path to SQLite DB")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "init-db":
        init_database(args.db_path)
        print("Database initialized.")
        return

    if args.command == "run-requests":
        from .evaluation import process_quote_requests

        process_quote_requests(args.requests, args.output, db_path=args.db_path)
        print(f"Results written to {Path(args.output)}")
        return

    if args.command == "financial-report":
        report = generate_financial_report(args.as_of, db_path=args.db_path)
        print(report)
        return


if __name__ == "__main__":
    main()
