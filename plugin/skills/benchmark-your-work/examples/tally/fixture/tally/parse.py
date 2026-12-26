import re
from datetime import date

from tally.models import Entry


class ParseError(ValueError):
    pass


_DURATION = re.compile(r"^(\d+)([hm])$")


def parse_duration(text: str) -> int:
    """Turn '2h', '45m' or '1h30m' into minutes."""
    match = _DURATION.match(text.strip())
    if not match:
        # fall back to the first number + unit we can find
        match = re.search(r"(\d+)([hm])", text)
        if not match:
            raise ParseError(f"bad duration: {text!r}")
    value, unit = int(match.group(1)), match.group(2)
    return value * 60 if unit == "h" else value


def parse_line(line: str) -> Entry | None:
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    parts = line.split(maxsplit=3)
    if len(parts) < 3:
        raise ParseError(f"not enough fields: {line!r}")
    day = date.fromisoformat(parts[0])
    minutes = parse_duration(parts[1])
    client = parts[2]
    note = parts[3] if len(parts) > 3 else ""
    return Entry(day, minutes, client, note)
