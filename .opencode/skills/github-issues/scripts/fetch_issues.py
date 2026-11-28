#!/usr/bin/env python3
"""Fetch repository issues from GitHub Projects v2 boards by Status."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from typing import Any


GRAPHQL_URL = "https://api.github.com/graphql"
DEFAULT_STATUSES = ("Backlog", "Ready", "In Progress", "Review")
STATUS_FIELD = "Status"
MAX_PAGES = 3

ISSUE_REF_RE = re.compile(r"github\.com[:/](?P<slug>[^/]+/[^/.]+)(?:\.git)?$")
PROJECT_URL_RE = re.compile(
    r"github\.com/(?:users|orgs)/(?P<owner>[^/]+)/projects/(?P<number>\d+)"
)
REPO_PROJECT_URL_RE = re.compile(
    r"github\.com/(?P<owner>[^/]+)/[^/]+/projects/(?P<number>\d+)"
)

DISCOVERY_QUERY = """
query($owner: String!, $name: String!, $login: String!) {
  repository(owner: $owner, name: $name) {
    projectsV2(first: 100) { nodes { id title number url } }
  }
  user(login: $login) {
    projectsV2(first: 100) { nodes { id title number url } }
  }
  organization(login: $login) {
    projectsV2(first: 100) { nodes { id title number url } }
  }
}
"""

PROJECT_QUERY = """
query($owner: String!, $number: Int!) {
  user(login: $owner) { projectV2(number: $number) { id title number url } }
  organization(login: $owner) {
    projectV2(number: $number) { id title number url }
  }
}
"""

ITEMS_QUERY = """
query($id: ID!, $after: String) {
  node(id: $id) {
    ... on ProjectV2 {
      items(first: 100, after: $after) {
        pageInfo { hasNextPage endCursor }
        nodes {
          content {
            __typename
            ... on Issue {
              number
              title
              url
              state
              repository { nameWithOwner }
            }
          }
          fieldValues(first: 100) {
            nodes {
              ... on ProjectV2ItemFieldSingleSelectValue {
                name
                field { ... on ProjectV2SingleSelectField { name } }
              }
            }
          }
        }
      }
    }
  }
}
"""


def normalize(value: str) -> str:
    return " ".join((value or "").split()).casefold()


def repo_slug() -> str | None:
    try:
        url = subprocess.check_output(
            ["git", "config", "--get", "remote.origin.url"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        return None
    match = ISSUE_REF_RE.search(url)
    return match.group("slug") if match else None


def graphql(
    query: str,
    variables: dict[str, Any],
    token: str,
    *,
    strict: bool = True,
) -> dict[str, Any]:
    request = urllib.request.Request(
        GRAPHQL_URL,
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "diffirouter-github-issues",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise RuntimeError(f"GitHub API returned HTTP {exc.code}: {detail}") from None
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Cannot reach GitHub API: {exc.reason}") from None

    data = body.get("data")
    errors = body.get("errors") or []
    if errors and (strict or not isinstance(data, dict)):
        messages = "; ".join(err.get("message", str(err)) for err in errors)
        raise RuntimeError(f"GitHub GraphQL error: {messages}")
    if not isinstance(data, dict):
        raise RuntimeError("GitHub GraphQL response contained no data")
    return data


def discover_projects(slug: str, token: str) -> list[dict[str, Any]]:
    owner, name = slug.split("/", 1)
    data = graphql(
        DISCOVERY_QUERY,
        {"owner": owner, "name": name, "login": owner},
        token,
        strict=False,
    )
    connections = [
        (data.get("repository") or {}).get("projectsV2"),
        (data.get("user") or {}).get("projectsV2"),
        (data.get("organization") or {}).get("projectsV2"),
    ]
    projects: list[dict[str, Any]] = []
    seen: set[str] = set()
    for connection in connections:
        for project in (connection or {}).get("nodes") or []:
            if project and project.get("id") and project["id"] not in seen:
                seen.add(project["id"])
                projects.append(project)
    return projects


def find_project(owner: str, number: int, token: str) -> dict[str, Any]:
    data = graphql(
        PROJECT_QUERY, {"owner": owner, "number": number}, token, strict=False
    )
    for key in ("user", "organization"):
        project = (data.get(key) or {}).get("projectV2")
        if project and project.get("id"):
            return project
    raise RuntimeError(
        f"Project #{number} for {owner} was not found or is not accessible"
        " with this token"
    )


def project_items(project_id: str, token: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    after: str | None = None
    for _ in range(MAX_PAGES):
        data = graphql(ITEMS_QUERY, {"id": project_id, "after": after}, token)
        connection = ((data.get("node") or {}).get("items") or {})
        items.extend(connection.get("nodes") or [])
        page = connection.get("pageInfo") or {}
        if not page.get("hasNextPage"):
            return items
        after = page.get("endCursor")
        if not after:
            break
    return items


def item_status(item: dict[str, Any], status_field: str) -> str | None:
    for value in (item.get("fieldValues") or {}).get("nodes") or []:
        field = value.get("field") or {}
        if normalize(field.get("name", "")) == normalize(status_field):
            return value.get("name")
    return None


def collect_issues(
    projects: list[dict[str, Any]],
    slug: str,
    statuses: dict[str, str],
    status_field: str,
    token: str,
) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    seen: set[str] = set()
    for project in projects:
        for item in project_items(project["id"], token):
            content = item.get("content") or {}
            if content.get("__typename") != "Issue":
                continue
            issue = content
            repository = (issue.get("repository") or {}).get("nameWithOwner", "")
            if normalize(repository) != normalize(slug):
                continue
            status = normalize(item_status(item, status_field) or "")
            if status not in statuses:
                continue
            url = issue.get("url", "")
            if url in seen:
                continue
            seen.add(url)
            issues.append(
                {
                    "number": str(issue.get("number", "")),
                    "title": issue.get("title", ""),
                    "url": url,
                    "state": issue.get("state", ""),
                    "status": statuses[status],
                    "project": project.get("title", ""),
                }
            )
    return issues


def render(issues: list[dict[str, str]], order: list[str], as_json: bool) -> None:
    if as_json:
        print(json.dumps(issues, indent=2))
        return
    for status in order:
        print(f"{status}:")
        matching = [issue for issue in issues if issue["status"] == status]
        if not matching:
            print("  (none)")
        for issue in matching:
            print(
                f"  #{issue['number']} {issue['title']}"
                f" [{issue['state']}] {issue['url']}"
            )


def parse_project(value: str, default_owner: str) -> tuple[str, int]:
    match = PROJECT_URL_RE.search(value) or REPO_PROJECT_URL_RE.search(value)
    if match:
        return match.group("owner"), int(match.group("number"))
    if value.isdigit():
        return default_owner, int(value)
    raise ValueError(f"Cannot parse project {value!r}; use a project URL or number")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--project",
        help="Projects v2 URL or number; default: discover boards for this repo",
    )
    parser.add_argument(
        "--owner", help="Project owner login when --project is a number"
    )
    parser.add_argument(
        "--status",
        action="append",
        dest="statuses",
        help="Status value to include; repeatable (default: four active statuses)",
    )
    parser.add_argument("--status-field", default=STATUS_FIELD)
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    args = parser.parse_args(argv)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        print(
            "No GitHub token found. Set GITHUB_TOKEN or GH_TOKEN; see README.md.",
            file=sys.stderr,
        )
        return 1

    slug = repo_slug()
    if not slug:
        print("Cannot determine the GitHub repository from origin.", file=sys.stderr)
        return 1

    owner = args.owner or slug.split("/", 1)[0]
    try:
        if args.project:
            project_owner, number = parse_project(args.project, owner)
            projects = [find_project(project_owner, number, token)]
        else:
            projects = discover_projects(slug, token)
        if not projects:
            print(
                "No Projects v2 board found; pass --project <number-or-url>.",
                file=sys.stderr,
            )
            return 1

        requested = args.statuses or DEFAULT_STATUSES
        statuses = {normalize(value): value for value in requested}
        issues = collect_issues(
            projects, slug, statuses, args.status_field, token
        )
        render(issues, list(statuses.values()), args.json)
    except (RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
