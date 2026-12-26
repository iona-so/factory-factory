import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

from tally.parse import ParseError
from tally.report import format_report, summarize
from tally.store import load_entries

_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def valid_date(text: str) -> date:
    if not _DATE.match(text):
        raise argparse.ArgumentTypeError(f"invalid date {text!r}, expected YYYY-MM-DD")
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid date {text!r}, expected YYYY-MM-DD")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tally")
    sub = parser.add_subparsers(dest="command", required=True)
    report = sub.add_parser("report", help="hours and amount per client")
    report.add_argument("log")
    report.add_argument("--rates", default="rates.json")
    report.add_argument("--client")
    report.add_argument("--since", type=valid_date, help="inclusive start date YYYY-MM-DD")
    report.add_argument("--until", type=valid_date, help="inclusive end date YYYY-MM-DD")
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
        if args.since:
            entries = [e for e in entries if e.day >= args.since]
        if args.until:
            entries = [e for e in entries if e.day <= args.until]
        print(format_report(summarize(entries, rates)))
    return 0
