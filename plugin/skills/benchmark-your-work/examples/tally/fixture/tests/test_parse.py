from datetime import date

import pytest

from tally.parse import ParseError, parse_duration, parse_line


def test_hours():
    assert parse_duration("2h") == 120


def test_minutes():
    assert parse_duration("45m") == 45


def test_bad_duration():
    with pytest.raises(ParseError):
        parse_duration("soon")


def test_parse_line():
    entry = parse_line("2026-12-02 45m acme emails to the team")
    assert entry.day == date(2026, 12, 2)
    assert entry.minutes == 45
    assert entry.client == "acme"
    assert entry.note == "emails to the team"


def test_comment_and_blank():
    assert parse_line("# hello") is None
    assert parse_line("   ") is None
