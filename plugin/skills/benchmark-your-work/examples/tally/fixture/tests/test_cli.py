import json

from tally.cli import main


def test_report(tmp_path, capsys):
    log = tmp_path / "log.txt"
    log.write_text("2026-12-01 2h acme design\n2026-12-02 1h globex call\n")
    rates = tmp_path / "rates.json"
    rates.write_text(json.dumps({"acme": 100, "globex": 50}))
    assert main(["report", str(log), "--rates", str(rates)]) == 0
    out = capsys.readouterr().out
    assert "acme" in out and "200.00" in out
    assert out.splitlines()[-1].split() == ["TOTAL", "3h00m", "250.00"]
