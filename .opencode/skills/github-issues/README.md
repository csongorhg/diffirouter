# GitHub token

The fetch script reads `GITHUB_TOKEN` (or `GH_TOKEN`). Create a **classic**
personal access token with:

- `read:project` — required to read Projects v2 boards and Status fields.
- `repo` — only if the board contains issues from a private repository.
- `read:org` — only for a board owned by an organization.

Set it without echoing it to the screen or shell history, and without a
prompt:

```bash
read -r -s GITHUB_TOKEN && export GITHUB_TOKEN
```

Clear it when finished:

```bash
unset GITHUB_TOKEN
```
