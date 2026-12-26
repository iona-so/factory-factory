import json

import pytest

from tally.cli import main

LOG = """2026-11-30 1h acme a
2026-12-01 2h acme b
2026-12-02 3h globex c
2026-12-03 4h acme d
"""


def run(tmp_path, capsys, *extra):
    log = tmp_path / "log.txt"
    log.write_text(LOG)
    rates = tmp_path / "rates.json"
    rates.write_text(json.dumps({"acme": 10, "globex": 10}))
    code = main(["report", str(log), "--rates", str(rates), *extra])
    return code, capsys.readouterr().out


def total(out):
    return out.splitlines()[-1].split()[1]


def test_since(tmp_path, capsys):
    code, out = run(tmp_path, capsys, "--since", "2026-12-01")
    assert code == 0 and total(out) == "9h00m"


def test_until(tmp_path, capsys):
    code, out = run(tmp_path, capsys, "--until", "2026-12-01")
    assert code == 0 and total(out) == "3h00m"


def test_both_and_client(tmp_path, capsys):
    code, out = run(tmp_path, capsys, "--since", "2026-12-01", "--until", "2026-12-03", "--client", "acme")
    assert code == 0 and total(out) == "6h00m"


def test_no_filter_unchanged(tmp_path, capsys):
    code, out = run(tmp_path, capsys)
    assert code == 0 and total(out) == "10h00m"


@pytest.mark.parametrize("bad", ["2026-13-01", "yesterday", "2026/12/01"])
def test_bad_date_exits_2(tmp_path, capsys, bad):
    try:
        code, _ = run(tmp_path, capsys, "--since", bad)
    except SystemExit as exc:
        code = exc.code
    assert code == 2
