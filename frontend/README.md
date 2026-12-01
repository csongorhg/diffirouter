# Presentation walkthrough

For [#8](https://github.com/csongorhg/diffirouter/issues/8), using the approved
[#6](https://github.com/csongorhg/diffirouter/issues/6) and
[#7 source pack](../docs/submission/README.md). English is working copy, not a
decision on the final submission language.

Open `index.html` directly in a modern browser. No installation, model server,
network, build, or backend is needed. Alternatively, from the repository root:

```text
python -m http.server 8765 --bind 127.0.0.1
```

Open `http://127.0.0.1:8765/frontend/`. Stop with Ctrl+C. The static viewer is not
an execution workspace; Docker/model configuration remains the pilot's concern.

## Presenter route

1. Reset the illustrative sample. Explain that nothing was executed.
2. Show the rough ticket, separate clarity/difficulty, and disclosed assumptions.
   Input edits only change a presentation draft; the plan/result is not recomputed.
3. Continue to the proposed final plan: sequential Subtasks, dependencies,
   completion criteria and placeholder assignments. Point out the separate
   whole-task initial selection and unavailable approval control.
4. Continue to results: incomplete outcome, no independent verification or patch,
   unknown tokens/runtime/spend. Local $0 API spend would not imply free compute
   or measured savings. Success, error and awaiting-input are also supported
   reported states when evidence exists.
5. Use Print presentation for an offline print view of all three sections.
   [Ticket](visuals/ticket.png), [plan](visuals/plan.png), and
   [results](visuals/results.png) screenshots are illustrative slide inputs.

## Saved artifacts

Download displayed artifact produces the version-1 JSON template. Open saved
JSON reads a local file only; it is not uploaded or persisted. Reload resets the
sample. The viewer validates shape, never executes imported HTML or scripts, and
does not authenticate a reporter's claims. An invalid import leaves the previous
artifact intact. Maximum file size is 200 KB.

This is a presentation adapter, not a frozen CLI contract. When #9 supplies a
real report, map it to these fields without inventing missing observations:

| Field | Contract |
| --- | --- |
| `version`, `kind` | `1`; `illustrative` or `saved` (reporter-supplied) |
| `title`, `ticket`, `repository` | Nonempty strings identifying the scenario/request |
| `clarity`, `difficulty` | Separate textual assessments, including unknowns |
| `assumptions` | Array of disclosed assumption strings; empty is allowed |
| `subtasks` | Proposed final-plan array; empty for bypass/no available plan |
| Subtask fields | Strings: `name`, `dependsOn`, `completion`, `model`, `reason` |
| `selection` | Actual whole-task choice/reason or explicit unknown; do not imply switching |
| `outcome` | `success`, `incomplete`, `awaiting-input`, or `error` |
| `summary`, `verification`, `change` | Outcome context, independent verifier evidence, patch/report location or blocker |
| `tokens`, `runtimeSeconds`, `apiSpendUsd` | Nonnegative numbers or `null` for unknown; tokens are whole numbers |
| `source` | Report provenance, pinned revision/configuration and scope limitations |
| `evidence` | Nonempty array of report, verifier, patch and usage references as text |

Use `kind: saved` only with actual saved report provenance. Keep any final-plan
illustration explicitly proposed, even alongside real whole-task results. A
reported success needs independent Acceptance-check and regression evidence;
the viewer cannot establish correctness. Include all attempted usage and errors,
and explain missing categories in `source`/`evidence`. Actual zero spend is `0`,
missing spend is `null`. Savings remain unknown because no matched comparison is
implemented. Editing inputs marks the export illustrative and records the
original source; it does not turn the old result into evidence for the new task.

## Verification

With Node.js 22+ and npm, run `npm ci --ignore-scripts` then `npm run check` in
this directory. The lockfile fixes test dependencies. The check runs JavaScript
syntax validation and Node tests against the shipped HTML/script in jsdom;
CI runs the same command with Node 24 on Linux and Windows. It covers navigation,
saved import/export, invalid-import retention, literal markup, zero/unknown
metrics, reset, and edited-export provenance independent of warning copy.
Only unsupported download navigation and File.text are adapted in the tests;
these checks do not replace browser file-picker or visual inspection.

Manually exercise reset, all navigation, input-edit warning, export/reimport,
malformed JSON, invalid/negative metrics, and a saved report with zero spend and
unknown tokens. Verify imported markup displays as text. Inspect desktop and
narrow layouts and print preview. Repository tooling: `python scripts/check.py`.
There is no TypeScript build/typecheck. This viewer verifies no model capability.

Verified 2026-12-01: direct-file Edge walkthrough and local JSON picker import;
desktop screenshot inspection; JavaScript syntax check; scripted DOM-boundary
checks for navigation, saved import, literal markup, zero/unknown metrics,
invalid import retention, edits and reset. All 15 repository tooling tests passed.
The original scripted checks used a lightweight DOM substitute. The durable
suite added in #29 uses jsdom with the real page instead.
Narrow-layout and print-preview inspection remain rehearsal checks. Loopback
HTTP preview timed out in this environment; direct-file operation was verified.
