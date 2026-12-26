from datetime import date

from tally.models import Entry
from tally.report import format_report, summarize


def test_summarize():
    entries = [
        Entry(date(2026, 12, 1), 90, "acme", ""),
        Entry(date(2026, 12, 2), 30, "acme", ""),
        Entry(date(2026, 12, 2), 60, "globex", ""),
    ]
    summary = summarize(entries, {"acme": 120, "globex": 95.5})
    assert summary == {"acme": (120, 240.0), "globex": (60, 95.5)}


def test_format_report_total():
    text = format_report({"acme": (120, 240.0), "globex": (60, 95.5)})
    assert text.splitlines()[-1].split() == ["TOTAL", "3h00m", "335.50"]
