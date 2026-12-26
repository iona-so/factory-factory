from pathlib import Path

from tally.models import Entry
from tally.parse import ParseError, parse_line


def load_entries(path: str | Path) -> list[Entry]:
    entries = []
    for number, line in enumerate(Path(path).read_text().splitlines(), start=1):
        try:
            entry = parse_line(line)
        except (ParseError, ValueError) as exc:
            raise ParseError(f"line {number}: {exc}") from exc
        if entry is not None:
            entries.append(entry)
    return entries
