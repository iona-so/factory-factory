#!/usr/bin/env python3
"""Describe how you work, from git history, so it can be matched to benchmarks. Stdlib only.

Read-only and local: nothing is sent anywhere. Prints a short markdown profile.

    python3 profile.py                       # the repo you're in, last 180 days
    python3 profile.py --repos ~/code/a ~/code/b --since 365
    python3 profile.py --author "Ada"        # only your commits in a shared repo

For what you ask coding agents to do (session histories), use the factory-factory skill's harvest.py.
"""
import argparse
import collections
import re
import statistics
import subprocess
from pathlib import Path

KINDS = [  # first match wins
    ("fix", r"\b(fix|bug|broken|crash|regress|hotfix|patch)"),
    ("test", r"\b(test|spec|coverage)"),
    ("refactor", r"\b(refactor|clean ?up|rename|simplif|tidy|move)"),
    ("docs", r"\b(doc|readme|comment|changelog)"),
    ("ops", r"\b(ci|deploy|docker|build|deps?|bump|upgrade|config|infra|release|chore)"),
    ("feature", r"\b(add|feat|implement|support|new|introduce|allow|enable)"),
]
LANG = {".py": "python", ".js": "javascript", ".jsx": "javascript", ".ts": "typescript", ".tsx": "typescript",
        ".go": "go", ".rs": "rust", ".java": "java", ".kt": "kotlin", ".rb": "ruby", ".php": "php", ".c": "c",
        ".h": "c", ".cc": "cpp", ".cpp": "cpp", ".hpp": "cpp", ".cs": "csharp", ".swift": "swift",
        ".sh": "shell", ".sql": "sql", ".ipynb": "notebook", ".html": "html", ".css": "css", ".scss": "css",
        ".vue": "javascript", ".svelte": "javascript", ".tf": "terraform", ".yml": "config", ".yaml": "config",
        ".toml": "config", ".json": "config", ".md": "docs", ".txt": "docs", ".csv": "data", ".parquet": "data",
        ".png": "media", ".jpg": "media", ".svg": "media", ".gif": "media", ".mp4": "media"}
TEST_MARKERS = {"pytest.ini": "pytest", "conftest.py": "pytest", "go.mod": "go test", "Cargo.toml": "cargo test",
                "jest.config.js": "jest", "vitest.config.ts": "vitest", "Gemfile": "ruby", "pom.xml": "maven",
                "build.gradle": "gradle", "package.json": "npm test"}


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True).stdout


def profile(repo: Path, since: int, author: str | None) -> dict:
    cmd = ["log", f"--since={since}.days", "--no-merges", "--numstat", "--format=@@%H%x09%s"]
    if author:
        cmd.append(f"--author={author}")
    commits, cur = [], None
    for line in git(repo, *cmd).splitlines():
        if line.startswith("@@"):
            cur = {"msg": line.split("\t", 1)[1] if "\t" in line else "", "files": [], "lines": 0}
            commits.append(cur)
        elif line.strip() and cur is not None:
            parts = line.split("\t")
            if len(parts) == 3:
                a, d, f = parts
                cur["files"].append(f)
                cur["lines"] += (int(a) if a.isdigit() else 0) + (int(d) if d.isdigit() else 0)
    kinds, langs, test_touch = collections.Counter(), collections.Counter(), 0
    for c in commits:
        msg = c["msg"].lower()
        kind = next((k for k, rx in KINDS if re.search(rx, msg)), None)
        if kind is None:  # no keyword: fall back to what the files were
            ls = {LANG.get(Path(f).suffix.lower(), "other") for f in c["files"]}
            kind = ("docs" if ls <= {"docs"} else "ops" if ls <= {"config", "shell"} else
                    "data" if ls <= {"data", "media", "notebook", "docs"} else "code change")
        kinds[kind] += 1
        for f in c["files"]:
            langs[LANG.get(Path(f).suffix.lower(), "other")] += 1
        test_touch += any(re.search(r"(^|/)(tests?|spec|__tests__)/|_test\.|\.test\.|\.spec\.|test_", f)
                          for f in c["files"])
    top = {p.name for p in repo.iterdir()} if repo.is_dir() else set()
    runners = sorted({v for k, v in TEST_MARKERS.items() if k in top})
    if "pyproject.toml" in top and "pytest" in (repo / "pyproject.toml").read_text(errors="ignore"):
        runners.append("pytest")
    return {
        "repo": repo.name, "commits": len(commits),
        "files_per_commit": statistics.median([len(c["files"]) for c in commits]) if commits else 0,
        "lines_per_commit": statistics.median([c["lines"] for c in commits]) if commits else 0,
        "big_commits": sum(1 for c in commits if len(c["files"]) > 10),
        "kinds": kinds, "langs": langs, "tests_with_change": test_touch,
        "runners": sorted(set(runners)), "ci": (repo / ".github/workflows").is_dir() or (repo / ".gitlab-ci.yml").exists(),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repos", nargs="*", default=["."])
    ap.add_argument("--since", type=int, default=180)
    ap.add_argument("--author")
    a = ap.parse_args()
    rows = [profile(Path(r).expanduser().resolve(), a.since, a.author) for r in a.repos]
    rows = [r for r in rows if r["commits"]]
    if not rows:
        print("No commits found. Check --repos, --since and --author.")
        return
    kinds, langs = collections.Counter(), collections.Counter()
    for r in rows:
        kinds.update(r["kinds"]); langs.update(r["langs"])
    n = sum(r["commits"] for r in rows)
    pct = lambda c, t: ", ".join(f"{k} {100 * v // t}%" for k, v in c.most_common(6))
    print(f"# Work profile ({n} commits, last {a.since} days)\n")
    print(f"- **Kinds of change:** {pct(kinds, n)}")
    print(f"- **Languages (files touched):** {pct(langs, sum(langs.values()))}")
    print(f"- **Change size:** median {statistics.median([r['files_per_commit'] for r in rows]):g} files and "
          f"{statistics.median([r['lines_per_commit'] for r in rows]):g} lines a commit; "
          f"{sum(r['big_commits'] for r in rows)} commits touched more than 10 files")
    print(f"- **Tests:** {100 * sum(r['tests_with_change'] for r in rows) // n}% of commits touch a test file; "
          f"runners: {', '.join(sorted({x for r in rows for x in r['runners']})) or 'none found'}; "
          f"CI in {sum(r['ci'] for r in rows)} of {len(rows)} repos")
    print("\n| Repo | Commits | Files/commit | Lines/commit | Top kind | Top language |\n|---|---|---|---|---|---|")
    for r in sorted(rows, key=lambda r: -r["commits"]):
        print(f"| {r['repo']} | {r['commits']} | {r['files_per_commit']:g} | {r['lines_per_commit']:g} | "
              f"{r['kinds'].most_common(1)[0][0]} | {r['langs'].most_common(1)[0][0] if r['langs'] else '-'} |")
    print("\nKinds come from commit messages, then from file types; 'code change' means the message didn't say. Ask the user.")


if __name__ == "__main__":
    main()
