---
name: github-issues
description: 'Use this skill when the user wants to fetch or list GitHub issues for this repository that are in the Backlog, Todo, Ready, In Progress, or Review Status of a GitHub Projects v2 board. Requires a GitHub classic personal access token in GITHUB_TOKEN or GH_TOKEN. Read-only: never modifies issues or boards.'
license: MIT
compatibility: 'Requires Python 3.11+ and a GitHub classic PAT with read:project scope (repo for private repositories). See README.md for token setup.'
allowed-tools: shell(python3:*), shell(git:*)
---

# Fetch GitHub Issues by Project Status

Fetch issues from a GitHub Projects v2 board and keep only those whose
**Status** field is `Backlog`, `Ready`, `In Progress`, or `Review`. Issues
outside those statuses, draft issues, pull requests, and issues from other
repositories are excluded.

## Workflow

### 1. Check for a token

Check without printing the value:

```bash
if [ -n "$GITHUB_TOKEN" ] || [ -n "$GH_TOKEN" ]; then echo "token available"; else echo "token missing"; fi
```

If it is missing, stop and ask the user to set it as described in `README.md`.
Never ask the user to paste a token into chat, and never print or write it to a file.

### 2. Run the fetcher

From the repository root:

```bash
python3 .opencode/skills/github-issues/scripts/fetch_issues.py
```

The script derives the repository from `git remote` and searches Projects v2
boards linked to that repository and owned by its owner. If no board is found,
or to target a specific board, pass its URL or number:

```bash
python3 .opencode/skills/github-issues/scripts/fetch_issues.py --project 1
python3 .opencode/skills/github-issues/scripts/fetch_issues.py --project https://github.com/users/csongorhg/projects/1
```

Optional flags:

- `--status "Ready"` — restrict to chosen status values; repeatable.
- `--status-field "Status"` — use a differently named single-select field.
- `--owner LOGIN` — board owner when `--project` is a number.
- `--json` — emit JSON instead of a grouped text list.

### 3. Report the result

Summarize only the issues the script returned, grouped by status, including
issue number, title, state, and URL. If nothing matches, say so plainly. Do
not add issues that were filtered out.

## Safety Rules

- The operation is read-only: do not modify issues, labels, or project fields.
- Do not print, log, or commit the token. If an API error occurs, report the
  error message only.
- Do not guess issue metadata that the API did not return.
