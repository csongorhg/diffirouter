"""Save a read-only GitHub issue snapshot for bounded local reading."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
REPO = "csongorhg/diffirouter"
METADATA_FIELDS = "number,title,state,assignees,milestone,labels,url,updatedAt"


def ignored_output(path: Path) -> Path:
    directory = (ROOT / path).resolve()
    if directory == ROOT or not directory.is_relative_to(ROOT):
        raise ValueError("--output must be an ignored directory inside this checkout")

    relative = directory.relative_to(ROOT).as_posix() + "/"
    result = subprocess.run(
        ["git", "check-ignore", "--quiet", "--", relative],
        cwd=ROOT, capture_output=True, encoding="utf-8",
    )
    if result.returncode == 1:
        raise ValueError("--output must be ignored by Git in this checkout")
    if result.returncode != 0:
        raise RuntimeError(f"Git ignore check failed: {result.stderr.strip()}")
    return directory


def fetch_json(label: str, *args: str) -> object:
    try:
        result = subprocess.run(
            ["gh", *args], cwd=ROOT, capture_output=True, encoding="utf-8",
        )
    except (OSError, UnicodeError) as error:
        raise RuntimeError(f"{label} fetch failed: {error}") from error
    if result.returncode != 0:
        detail = result.stderr.strip() or f"gh exited with status {result.returncode}"
        raise RuntimeError(f"{label} fetch failed: {detail}")
    try:
        return json.loads(result.stdout)
    except ValueError as error:
        raise RuntimeError(f"{label} fetch returned invalid JSON: {error}") from error


def save_issue(number: int, output: Path) -> Path:
    issue = ("issue", "view", str(number), "--repo", REPO, "--json")
    metadata = fetch_json("Metadata", *issue, METADATA_FIELDS)
    if not isinstance(metadata, dict) or metadata.get("number") != number:
        raise RuntimeError("Metadata fetch returned an unexpected issue")

    content = fetch_json("Body", *issue, "body")
    if not isinstance(content, dict) or "body" not in content:
        raise RuntimeError("Body fetch returned no body field")
    body = content["body"]
    if body is not None and not isinstance(body, str):
        raise RuntimeError("Body fetch returned an unexpected body field")

    comments = fetch_json(
        "Comments", "api", "--method", "GET", "--paginate", "--slurp",
        f"repos/{REPO}/issues/{number}/comments?per_page=100",
    )
    if not isinstance(comments, list) or not all(isinstance(page, list) for page in comments):
        raise RuntimeError("Comments fetch returned an unexpected page format")

    output.mkdir(parents=True, exist_ok=True)
    snapshot = Path(tempfile.mkdtemp(prefix=f"issue-{number}-", dir=output))
    for name, value in (("metadata.json", metadata), ("comments.json", comments)):
        text = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
        (snapshot / name).write_text(text, encoding="utf-8", newline="\n")
    (snapshot / "body.md").write_text(body or "", encoding="utf-8", newline="\n")
    return snapshot


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int, help="Issue number in csongorhg/diffirouter")
    parser.add_argument("--output", required=True, type=Path, help="Ignored directory inside the checkout")
    args = parser.parse_args(argv)
    if args.number < 1:
        parser.error("issue number must be positive")
    try:
        snapshot = save_issue(args.number, ignored_output(args.output))
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Issue #{args.number}: {error}", file=sys.stderr)
        return 1
    print(snapshot)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
