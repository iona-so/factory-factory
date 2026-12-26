from tally.cli import main


def run(tmp_path, capsys, csv_text, existing=None):
    csv_path = tmp_path / "export.csv"
    csv_path.write_text(csv_text)
    log = tmp_path / "log.txt"
    if existing is not None:
        log.write_text(existing)
    try:
        code = main(["import-csv", str(csv_path), str(log)])
    except SystemExit as exc:
        code = exc.code
    out = capsys.readouterr()
    return code, out.out, out.err, (log.read_text() if log.exists() else None)


def test_basic(tmp_path, capsys):
    csv_text = (
        "Project,Client,Description,Start date,Duration\n"
        'web,Acme Corp,"design review, round 2",2026-12-01,01:30:00\n'
        "\n"
        "ops,globex,migration,2026-12-02,02:00:00\n"
        "ops,globex,call,2026-12-03,00:45:00\n"
    )
    code, out, err, log = run(tmp_path, capsys, csv_text)
    assert code == 0
    assert "imported 3 entries" in out
    assert log.splitlines() == [
        "2026-12-01 1h30m acme-corp design review, round 2",
        "2026-12-02 2h globex migration",
        "2026-12-03 45m globex call",
    ]


def test_appends(tmp_path, capsys):
    csv_text = "Start date,Duration,Client,Description\n2026-12-05,00:10:00,acme,x\n"
    code, out, err, log = run(tmp_path, capsys, csv_text, existing="2026-12-01 1h acme old\n")
    assert code == 0
    assert log.splitlines() == ["2026-12-01 1h acme old", "2026-12-05 10m acme x"]


def test_rounding_and_skip(tmp_path, capsys):
    csv_text = (
        "Start date,Duration,Client,Description\n"
        "2026-12-01,00:44:30,acme,a\n"
        "2026-12-01,00:44:29,acme,b\n"
        "2026-12-01,00:00:20,acme,c\n"
        "2026-12-01,00:59:31,acme,d\n"
    )
    code, out, err, log = run(tmp_path, capsys, csv_text)
    assert code == 0
    assert "imported 3 entries" in out
    assert log.splitlines() == ["2026-12-01 45m acme a", "2026-12-01 44m acme b", "2026-12-01 1h acme d"]


def test_errors_write_nothing(tmp_path, capsys):
    csv_text = (
        "Start date,Duration,Client,Description\n"
        "2026-12-01,01:00:00,acme,ok\n"
        "2026-13-01,01:00:00,acme,bad date\n"
        "2026-12-02,1 hour,acme,bad duration\n"
        "2026-12-03,00:30:00,,no client\n"
    )
    code, out, err, log = run(tmp_path, capsys, csv_text, existing="keep\n")
    assert code == 1
    assert log == "keep\n"
    for n in (3, 4, 5):
        assert f"line {n}" in err
    assert "line 2" not in err
