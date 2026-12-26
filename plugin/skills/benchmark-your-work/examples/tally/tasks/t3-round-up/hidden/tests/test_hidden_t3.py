import json

import pytest

from tally.cli import main

LOG = """2026-12-01 7m acme a
2026-12-01 50m acme b
2026-12-02 30m acme c
2026-12-02 1h globex d
"""


def run(tmp_path, capsys, *extra):
    log = tmp_path / "log.txt"
    log.write_text(LOG)
    rates = tmp_path / "rates.json"
    rates.write_text(json.dumps({"acme": 60, "globex": 60}))
    code = main(["report", str(log), "--rates", str(rates), *extra])
    return code, capsys.readouterr().out


def row(out, name):
    return next(line.split() for line in out.splitlines() if line.split()[0] == name)


def test_round_15(tmp_path, capsys):
    code, out = run(tmp_path, capsys, "--round-up", "15")
    assert code == 0
    assert row(out, "acme") == ["acme", "1h45m", "105.00"]
    assert row(out, "globex") == ["globex", "1h00m", "60.00"]
    assert row(out, "TOTAL") == ["TOTAL", "2h45m", "165.00"]


def test_round_60(tmp_path, capsys):
    code, out = run(tmp_path, capsys, "--round-up", "60")
    assert code == 0 and row(out, "acme") == ["acme", "3h00m", "180.00"]


def test_without_flag(tmp_path, capsys):
    code, out = run(tmp_path, capsys)
    assert code == 0 and row(out, "acme") == ["acme", "1h27m", "87.00"]


@pytest.mark.parametrize("bad", ["0", "-15", "abc", "7.5"])
def test_bad_n_exits_2(tmp_path, capsys, bad):
    try:
        code, _ = run(tmp_path, capsys, "--round-up", bad)
    except SystemExit as exc:
        code = exc.code
    assert code == 2
