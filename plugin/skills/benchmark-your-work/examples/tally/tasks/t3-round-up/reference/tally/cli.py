import argparse
import json
import sys
from pathlib import Path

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
    report.add_argument(
        "--round-up",
        type=int,
        default=None,
        metavar="N",
        help="round each entry's minutes up to the next multiple of N before summing",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "report":
        round_up = args.round_up
        if round_up is not None and round_up <= 0:
            print("error: --round-up N must be a positive whole number", file=sys.stderr)
            return 2
        try:
            entries = load_entries(args.log)
        except ParseError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        rates_path = Path(args.rates)
        rates = json.loads(rates_path.read_text()) if rates_path.exists() else {}
        if args.client:
            entries = [e for e in entries if e.client == args.client]
        print(format_report(summarize(entries, rates, round_up)))
    return 0
