"""Validate every introduced commit using the same validator as the Git hook."""

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile


VALIDATOR = (
    Path(__file__).resolve().parents[1]
    / ".opencode/skills/git-commit/scripts/check_commit_msg.py"
)


def git(*args: str) -> str:
    return subprocess.check_output(
        ["git", *args], text=True, encoding="utf-8", errors="strict",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="Excluded base commit; all-zero SHA for initial push")
    parser.add_argument("head", help="Included head commit")
    args = parser.parse_args()
    try:
        head = git("rev-parse", "--verify", "--end-of-options", f"{args.head}^{{commit}}").strip()
        if args.base == "0" * 40:
            revision = head
        else:
            base = git("rev-parse", "--verify", "--end-of-options", f"{args.base}^{{commit}}").strip()
            revision = f"{base}..{head}"
        commits = git("rev-list", "--reverse", revision).splitlines()
        failed = False
        with tempfile.TemporaryDirectory() as directory:
            message = Path(directory) / "message.txt"
            for commit in commits:
                print(f"Checking commit {commit}", flush=True)
                message.write_text(git("show", "-s", "--format=%B", commit), encoding="utf-8")
                result = subprocess.run([sys.executable, str(VALIDATOR), str(message)])
                failed |= result.returncode != 0
        print(f"Checked {len(commits)} commit(s).")
        return int(failed)
    except subprocess.CalledProcessError as error:
        print(f"Cannot read commit range (git exited {error.returncode}).", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
