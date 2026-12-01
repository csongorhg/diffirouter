"""Install the repository's commit-msg hook using the active Python interpreter."""

import subprocess
import sys


def main() -> int:
    return subprocess.call(
        [sys.executable, "-m", "pre_commit", "install",
         "--hook-type", "commit-msg", "--install-hooks"]
    )


if __name__ == "__main__":
    raise SystemExit(main())
