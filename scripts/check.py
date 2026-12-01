"""Run the repository's existing tooling checks on Windows or Linux."""

import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    env = os.environ.copy()
    env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    try:
        if env.get("PRE_COMMIT_HOME"):
            cache = Path(env["PRE_COMMIT_HOME"])
            if not cache.is_absolute():
                cache = ROOT / cache
        else:
            git_directory = subprocess.check_output(
                ["git", "rev-parse", "--absolute-git-dir"],
                cwd=ROOT, env=env, text=True, encoding="utf-8",
            ).strip()
            cache = Path(git_directory) / "pre-commit-cache"
        env["PRE_COMMIT_HOME"] = str(cache)
        cache.mkdir(parents=True, exist_ok=True)
        checks = (
            ("Pre-commit configuration", [sys.executable, "-m", "pre_commit", "validate-config"]),
            ("Tooling tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]),
            ("Working-tree whitespace", ["git", "diff", "--check"]),
            ("Staged whitespace", ["git", "diff", "--cached", "--check"]),
        )
        for label, command in checks:
            print(f"Checking {label}...", flush=True)
            result = subprocess.run(command, cwd=ROOT, env=env)
            if result.returncode:
                return result.returncode
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Cannot run checks: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
