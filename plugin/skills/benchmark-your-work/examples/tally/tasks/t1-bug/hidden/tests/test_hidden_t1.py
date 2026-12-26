import json

import pytest

from tally.cli import main
from tally.parse import parse_duration


@pytest.mark.parametrize("text,minutes", [
    ("1h30m", 90), ("2h15m", 135), ("0h45m", 45), ("10h", 600), ("5m", 5), ("2h", 120), ("12h05m", 725),
])
def test_durations(text, minutes):
    assert parse_duration(text) == minutes


def test_report_end_to_end(tmp_path, capsys):
    log = tmp_path / "log.txt"
    log.write_text("2026-12-01 1h30m acme design review\n2026-12-02 45m acme emails\n")
    rates = tmp_path / "rates.json"
    rates.write_text(json.dumps({"acme": 120}))
    assert main(["report", str(log), "--rates", str(rates)]) == 0
    assert capsys.readouterr().out.splitlines()[-1].split() == ["TOTAL", "2h15m", "270.00"]
