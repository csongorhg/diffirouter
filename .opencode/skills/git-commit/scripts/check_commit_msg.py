#!/usr/bin/env python3
"""Validate commit message length and referenced GitHub issues.

Rules:
- Subject line: <= 72 chars.
- Body/footer lines: <= 80 chars.
- If a GitHub issue is referenced (#123), verify it exists in this project.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path


SUBJECT_MAX = 72
LINE_MAX = 80
ISSUE_REF_RE = re.compile(r"(?<![\w/])#(\d+)\b")


def git_repo_slug() -> str | None:
    try:
        url = subprocess.check_output(
            ["git", "config", "--get", "remote.origin.url"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        return None

    m = re.search(r"github\.com[:/](?P<slug>[^/]+/[^/.]+)(?:\.git)?$", url)
    if not m:
        return None
    return m.group("slug")


def issue_exists(slug: str, number: str) -> tuple[bool, str | None]:
    url = f"https://api.github.com/repos/{slug}/issues/{number}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "diffirouter-commit-msg-check",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 200:
                return True, None
            return False, f"unexpected status {resp.status}"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False, "not found"
        return False, f"HTTP {e.code}"
    except Exception as e:
        return False, str(e)


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: check_commit_msg.py <commit-msg-file>", file=sys.stderr)
        return 2

    path = Path(sys.argv[1])
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    # Ignore git comment lines and scissors cut line.
    content: list[str] = []
    for line in lines:
        if line.strip() == "# ------------------------ >8 ------------------------":
            break
        if line.startswith("#"):
            continue
        content.append(line.rstrip("\n"))

    while content and content[-1] == "":
        content.pop()

    if not content:
        print("Commit message is empty.", file=sys.stderr)
        return 1

    errors: list[str] = []
    subject = content[0]

    if len(subject) > SUBJECT_MAX:
        errors.append(
            f"Subject exceeds {SUBJECT_MAX} characters: {len(subject)}."
        )

    for i, line in enumerate(content, start=1):
        if len(line) > LINE_MAX:
            errors.append(
                f"Line {i} exceeds {LINE_MAX} characters: {len(line)}."
            )

    refs = sorted({m.group(1) for line in content for m in ISSUE_REF_RE.finditer(line)})
    if refs:
        slug = git_repo_slug()
        if not slug:
            errors.append(
                "Cannot determine GitHub repository for issue reference check."
            )
        else:
            for number in refs:
                ok, reason = issue_exists(slug, number)
                if not ok:
                    errors.append(
                        f"Referenced issue #{number} does not exist in {slug}"
                        + (f" ({reason})." if reason else ".")
                    )

    if errors:
        print("Invalid commit message:", file=sys.stderr)
        for err in errors:
            print(f"- {err}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
