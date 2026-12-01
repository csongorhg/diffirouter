#!/usr/bin/env python3
"""Validate commit message length and referenced GitHub issues.

Rules:
- Subject line: <= 72 chars.
- Body/footer lines: <= 80 chars.
- Every message must reference at least one real issue; ``Refs: none`` is invalid.
- If a GitHub issue is referenced, verify it exists in this project.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path


SUBJECT_MAX = 72
LINE_MAX = 80

# Every common way of marking a GitHub issue reference in a commit message.
ISSUE_REF_PATTERNS = (
    re.compile(r"(?<![\w/])#(?P<number>\d+)\b"),  # #123
    re.compile(r"\bGH-(?P<number>\d+)\b", re.IGNORECASE),  # GH-123
    re.compile(r"\b[\w.-]+/[\w.-]+#(?P<number>\d+)\b"),  # owner/repo#123
    re.compile(  # https://github.com/owner/repo/issues/123
        r"https?://github\.com/[\w.-]+/[\w.-]+/(?:issues|pull)/(?P<number>\d+)\b",
        re.IGNORECASE,
    ),
    re.compile(  # Refs: 123, Fixes: 123, Issue: 123, ...
        r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?|refs?|issues?)"
        r"\s*:\s*#?(?P<number>\d+)\b",
        re.IGNORECASE,
    ),
)
NO_REF_RE = re.compile(
    r"^\s*refs?\s*:\s*(?:none|n/?a|-)\s*\.?\s*$", re.IGNORECASE
)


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
                issue = json.load(resp)
                if "pull_request" in issue:
                    return False, "is a pull request, not an issue"
                return True, None
            return False, f"unexpected status {resp.status}"
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False, "not found"
        return False, f"HTTP {e.code}"
    except Exception as e:
        return False, str(e)


def collect_refs(content: list[str]) -> set[str]:
    """Return issue numbers marked in any of the supported forms."""
    refs: set[str] = set()
    for line in content:
        for pattern in ISSUE_REF_PATTERNS:
            refs.update(match.group("number") for match in pattern.finditer(line))
    return refs


def has_no_ref_marker(content: list[str]) -> bool:
    """Return True when the message explicitly states that no issue applies."""
    return any(NO_REF_RE.fullmatch(line) for line in content)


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

    refs = collect_refs(content)
    no_ref_stated = has_no_ref_marker(content)

    if not refs:
        errors.append(
            "Every commit must reference a real issue (e.g. 'Refs: #123')."
        )
    if no_ref_stated:
        errors.append(
            "Explicit no-issue markers such as 'Refs: none' are not allowed."
        )

    if refs:
        slug = git_repo_slug()
        if not slug:
            errors.append(
                "Cannot determine GitHub repository for issue reference check."
            )
        else:
            for number in sorted(refs):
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
