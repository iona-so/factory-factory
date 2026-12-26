import argparse
import json
import sys
from pathlib import Path

from tally.csvimport import append_entries, parse_csv
from tally.parse import ParseError
from tally.report import format_report, summarize
from tally.store import load_entries


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tally")
    sub = parser.add_subparsers(dest="command", required=True)
    report = sub.add_parser("report", help="hours and amount per client")
    report.add_argument("log")
    report.add_argument("--rates", default="rates.json")
    report.add_argument("--client")
    import_csv = sub.add_parser("import-csv", help="append entries from a CSV export")
    import_csv.add_argument("csv")
    import_csv.add_argument("log")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "report":
        try:
            entries = load_entries(args.log)
        except ParseError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        rates_path = Path(args.rates)
        rates = json.loads(rates_path.read_text()) if rates_path.exists() else {}
        if args.client:
            entries = [e for e in entries if e.client == args.client]
        print(format_report(summarize(entries, rates)))
    elif args.command == "import-csv":
        lines, errors = parse_csv(args.csv)
        if errors:
            for number, reason in errors:
                print(f"line {number}: {reason}", file=sys.stderr)
            return 1
        append_entries(args.log, lines)
        print(f"imported {len(lines)} entries")
    return 0
