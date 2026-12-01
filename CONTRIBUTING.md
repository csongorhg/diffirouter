# Contributing

## Install commit enforcement

Use Python 3.11 or newer and Git. From the repository root, run:

```text
python -m pip install -r requirements-dev.txt
python scripts/install_commit_hooks.py
```

The installer registers the existing pre-commit `commit-msg` hook and prepares
its Python environment. Run it in every new clone, and again after moving the
clone or replacing its Python interpreter. It is safe to repeat and preserves
existing hooks through pre-commit's migration mechanism. It does not change Git
configuration. On systems where Python is named `python3`, use that command in
place of `python` above.

The hook uses pre-commit's managed Python environment, so committing does not
require a system command named `python3`. Installing dependencies/environments
requires package-index access. Set `PRE_COMMIT_HOME` to a writable cache location
if the default cache is unavailable.

## Commit messages

Use Conventional Commits, with a subject of at most 72 characters and body/footer
lines of at most 80 characters. Every commit must reference a real GitHub issue
in this repository, for example:

```text
chore(hooks): enable commit validation

Refs: #27
```

`Refs: none`, missing issue references, and nonexistent issues are rejected.
Issue existence is checked against GitHub at commit time, so network access is
required. Public issues can be checked without authentication, subject to API
rate limits. For private repositories or higher limits, provide `GH_TOKEN` or
`GITHUB_TOKEN` with read access to repository issues. Keep tokens out of files,
commit messages and logs. A failed lookup blocks the commit with a diagnostic.

Agents also include a final `Signed-off-by:` trailer identifying their model,
as described in [.opencode/skills/git-commit/SKILL.md](.opencode/skills/git-commit/SKILL.md).

## Bounded GitHub issue reads

Use the read-only snapshot helper for a ticket, parent specification, or
prerequisite completion record. Run it once per issue with an explicit ignored
directory inside the checkout. The helper uses the GitHub CLI's authentication.
This example uses PowerShell 7 with its default UTF-8 output encoding.

```powershell
$snapshot = python scripts/fetch_issue.py 9 --output .scratch/issue-reads
if ($LASTEXITCODE -ne 0) { throw 'Issue snapshot fetch failed' }
Get-Content -LiteralPath (Join-Path $snapshot 'metadata.json') -Encoding utf8
Get-Content -LiteralPath (Join-Path $snapshot 'body.md') -Encoding utf8 | Select-Object -First 80
```

The helper fetches metadata first, then the body and every comment page. The
three files and the path printed on success use UTF-8. A failed fetch reports
the failing stage on stderr and exits nonzero. Use the path returned by a
successful invocation for the current read.

Read bodies in contiguous batches of about 80 lines, using `-Skip 80`,
`-Skip 160`, and so on. Split long lines or use smaller batches if the tool
truncates the output. Read each comment's `body`, `user.login`, `created_at`,
and `html_url` from the nested page arrays in `comments.json`. Read long
comments in batches too. A successful response with zero comments across
all pages establishes that the issue has no comments.

Read each required source through its final line and follow completion
artifacts at their recorded revision. Re-fetch metadata and changed sources
before claiming work or recording completion. GitHub is authoritative.

## Verification

For a checked local presentation preview, run `python scripts/preview.py` from
the repository root. Open its URL only after `Ready:` appears; stop with Enter
or Ctrl+C. See the [frontend verification procedure](frontend/README.md#repeatable-browser-procedure)
for desktop, narrow and print-preview criteria, evidence recording, and the
direct-file fallback. Preview CLI/HTTP tests run in the Python suite below and
require loopback socket access.

The offline frontend has a separate development-only check command. With Node.js
22 or newer and npm installed, run from `frontend/`:

```text
npm ci --ignore-scripts
npm run check
```

This syntax-checks `app.js` and tests the real HTML/script in jsdom using Node's
test runner. CI runs it with Node 24 on Linux and Windows, alongside the Python
tooling checks below. Tests cover navigation, saved-artifact import/export,
validation failures, metrics and evidence provenance; they do not establish
browser layout or model quality. For one test file, run
`node --test tests/walkthrough.test.cjs` from `frontend/`. The page itself still
opens directly without Node or dependencies.

After installing `requirements-dev.txt`, run all existing tooling checks with:

```text
python scripts/check.py
```

This command validates the pre-commit configuration, runs the tooling tests,
and checks working-tree and staged Git diffs for whitespace errors. It stops at
the first failure and returns that check's exit code. It uses the active Python
interpreter, sets UTF-8 for Python child processes, and runs from the repository
root even when invoked by an absolute path from another directory. Paths with
spaces work; quote the script path when necessary. Use `python3` instead of
`python` on systems with that interpreter name.

The command automatically creates a cache in this checkout's Git metadata
directory, outside the tracked working tree. No environment setup is needed.
Git resolves the location for normal clones and linked worktrees. An explicit nonempty
`PRE_COMMIT_HOME` is respected; relative cache paths are resolved from the
repository root. An unusable cache fails with a diagnostic. The command does
not install dependencies, install hooks, or change Git configuration. The first
hook test may download pre-commit environment build dependencies, so package
access can still be required. The same command runs in Windows and Linux CI.

An ordinary `python -m pre_commit run` does not run a `commit-msg` hook. To check
a prepared message explicitly:

```text
python -m pre_commit run --hook-stage commit-msg --commit-msg-filename message.txt
```

CI checks commit messages on pull requests and pushes to `main`, as well as
running the tooling tests. It checks the introduced range rather than old
commits. A successful CI job reports validation; making that check mandatory
for merging requires repository branch protection/ruleset configuration.

Live commit-range validation remains a separate command requiring explicit
revisions and GitHub access:

```text
python scripts/check_commit_range.py BASE_SHA HEAD_SHA
```

Replace the range arguments with the excluded base and included head revisions.
All commits reachable from the head but not the base are checked, including
merged commits. A missing base fails explicitly; fetch the required history
before retrying. An all-zero 40-character base denotes a repository's initial
push and checks all reachable commits. An empty range checks no messages.
The tests use disposable Git repositories and controlled GitHub HTTP responses;
they do not require API credentials. The first hook test may download build
dependencies for pre-commit's Python environment. CI runs tests on Linux and
Windows; GitHub issue validation uses a token with contents/issue read access.
