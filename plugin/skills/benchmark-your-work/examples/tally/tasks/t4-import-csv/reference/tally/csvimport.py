import csv
import re
from datetime import date
from pathlib import Path

from tally.parse import format_duration

REQUIRED = ("Start date", "Duration", "Client", "Description")

_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_HMS = re.compile(r"^(\d+):([0-5]?\d):([0-5]?\d)$")


def _parse_date(text: str) -> date:
    if not _DATE.match(text):
        raise ValueError(f"invalid date {text!r}")
    return date.fromisoformat(text)


def _parse_duration(text: str) -> int:
    """Turn 'HH:MM:SS' into whole minutes, rounding half up (30s rounds up)."""
    match = _HMS.match(text)
    if not match:
        raise ValueError(f"invalid duration {text!r}")
    hours, minutes, seconds = int(match.group(1)), int(match.group(2)), int(match.group(3))
    return (hours * 3600 + minutes * 60 + seconds + 30) // 60


def parse_csv(path: str | Path) -> tuple[list[str], list[tuple[int, str]]]:
    """Read the CSV export, return (log lines to append, errors).

    Each error is ``(line_number, reason)`` where the header is line 1. The
    caller must not write anything when errors is non-empty.
    """
    lines: list[str] = []
    errors: list[tuple[int, str]] = []
    header: dict[str, int] | None = None
    previous_line = 0
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        for row in reader:
            line_number = previous_line + 1
            previous_line = reader.line_num
            if header is None:
                header = {name.strip(): index for index, name in enumerate(row)}
                missing = [col for col in REQUIRED if col not in header]
                for col in missing:
                    errors.append((1, f"missing column {col!r}"))
                if errors:
                    return lines, errors
                continue
            if all(cell.strip() == "" for cell in row):
                continue

            def field(column: str) -> str:
                index = header[column]
                return row[index].strip() if index < len(row) else ""

            try:
                day = _parse_date(field("Start date"))
            except ValueError as exc:
                errors.append((line_number, str(exc)))
                continue
            try:
                minutes = _parse_duration(field("Duration"))
            except ValueError as exc:
                errors.append((line_number, str(exc)))
                continue
            client = field("Client").lower().replace(" ", "-")
            if not client:
                errors.append((line_number, "empty client"))
                continue
            if minutes == 0:
                continue
            note = field("Description").replace("\r", " ").replace("\n", " ")
            if note:
                lines.append(f"{day.isoformat()} {format_duration(minutes)} {client} {note}")
            else:
                lines.append(f"{day.isoformat()} {format_duration(minutes)} {client}")
    return lines, errors


def append_entries(log_path: str | Path, lines: list[str]) -> None:
    """Append the given log lines, creating the file if needed."""
    if not lines:
        return
    path = Path(log_path)
    if path.exists() and path.stat().st_size > 0 and not path.read_text(encoding="utf-8").endswith("\n"):
        lines = [""] + lines
    with path.open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
