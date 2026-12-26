#!/usr/bin/env python3
"""Make a benchmark folder. Stdlib only.

    python3 scaffold.py ~/bench/tally --example tally      # a ready-to-run example: six tickets, hidden tests, references
    python3 scaffold.py ~/bench/mine                       # empty: write your own tickets, or mine them from git
    python3 scaffold.py ~/bench/mine --test-cmd "npm test --silent"

Then, in that folder:  python3 bench.py detect  ->  agents.txt  ->  bench.py verify / run / grade / report
"""
import argparse
import json
import shutil
from pathlib import Path

S = Path(__file__).resolve().parent.parent
IGNORE = shutil.ignore_patterns("__pycache__", ".pytest_cache")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dest")
    ap.add_argument("--example", choices=sorted(p.name for p in (S / "examples").iterdir()))
    ap.add_argument("--test-cmd", help='how to run the tests, e.g. "npm test --silent" (default: python -m pytest -q)')
    a = ap.parse_args()
    d = Path(a.dest).expanduser().resolve()
    if d.exists() and any(d.iterdir()):
        raise SystemExit(f"{d} exists and isn't empty; pick a new folder")
    d.mkdir(parents=True, exist_ok=True)
    for f in ("bench.py", "report_template.html", "agents.txt", "bench.json"):
        shutil.copy2(S / "templates" / f, d / f)
    if a.example:
        shutil.copytree(S / "examples" / a.example, d, dirs_exist_ok=True, ignore=IGNORE)
    else:
        shutil.copytree(S / "templates" / "tasks", d / "tasks", ignore=IGNORE)
        (d / "fixture").mkdir()
        for t in ("t1-bug", "t2-small-flag", "t3-validation", "t4-feature"):
            for sub in ("hidden", "reference"):
                (d / "tasks" / t / sub).mkdir(parents=True, exist_ok=True)
    if a.test_cmd:
        cfg = json.loads((d / "bench.json").read_text())
        cfg["test_cmd"] = a.test_cmd
        (d / "bench.json").write_text(json.dumps(cfg, indent=2) + "\n")
    (d / "bench.py").chmod(0o755)
    print(f"made {d}")
    print("next: cd there; python3 bench.py detect; edit agents.txt; python3 bench.py verify")


if __name__ == "__main__":
    main()
