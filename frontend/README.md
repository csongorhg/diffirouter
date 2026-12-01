# Presentation walkthrough

For [#8](https://github.com/csongorhg/diffirouter/issues/8), using the approved
[#6](https://github.com/csongorhg/diffirouter/issues/6) and
[#7 source pack](../docs/submission/README.md). English is working copy, not a
decision on the final submission language.

Open `index.html` directly in a modern browser. No installation, model server,
network, build, or backend is needed. For a checked HTTP preview, run from the
repository root with Python 3.11+:

```text
python scripts/preview.py
```

Wait for `Ready:` before opening the printed URL in a browser on the same
computer. The helper fetches the actual HTML, JavaScript and CSS over loopback
and compares their bytes before announcing readiness. It ignores proxy settings
for those checks. It serves only the presentation files, screenshots and linked
evidence inventory, with caching disabled. Repository internals, development
dependencies, working files and directory listings are unavailable.

Press Enter or Ctrl+C in the terminal to stop. If port 8765 is occupied, use
`python scripts/preview.py --port 0` to choose a free port; use the resulting URL
rather than assuming 8765. Startup/readiness failures return a nonzero exit code
and print the direct-file fallback. The helper does not open a browser.

HTTP readiness confirms service from the command's environment, not connectivity
from another computer, remote browser, or sandbox. If that browser times out,
record the limitation and open `frontend/index.html` directly in a local browser.
No firewall or proxy change is required for the fallback. The static viewer is
not an execution workspace; Docker/model configuration remains the pilot's concern.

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

### Repeatable browser procedure

Start the checked preview above, or explicitly record direct-file fallback.
Reset the illustrative sample before each inspection. Use the same artifact
for all views so screenshots can be compared.

| View | Procedure | Pass criteria |
| --- | --- | --- |
| Desktop | At 1280 × 800 CSS pixels or larger, follow Ticket, Proposed plan, Results, Back and Reset. Scroll through each view. | Text and controls are readable; sections and provenance labels are intact; no horizontal clipping; unavailable controls stay disabled. |
| Narrow | In browser responsive mode, set 390 × 844 CSS pixels at 100% zoom. Visit and scroll all three sections. Tab through available controls. | Toolbar wraps, assessment cards stack, metrics fit, inputs stay within the page; focus is visible and controls remain reachable without horizontal scrolling. |
| Print | Select Print presentation; choose A4 portrait and default scale in preview. Inspect every page without sending it to a printer. | Ticket, proposed plan and results all appear regardless of the selected screen tab; no clipped text or blank-only pages; illustrative/proposed labels and unknown metrics remain legible. Exact page count is not a deliverable constraint for this walkthrough. |

Also exercise the real file picker and downloaded JSON round-trip, input-edit
warning, reset and one malformed import (the preceding artifact must remain).
DOM tests below cover additional validation cases; they cannot establish layout
or real-browser file interactions.

Record the commit SHA, date, OS/browser version, HTTP URL or file fallback,
viewport dimensions, print settings, artifact provenance, and pass/fail for each
view in the issue/rehearsal record. Attach illustrative screenshots for desktop
and narrow views, and print-preview evidence when possible. Mark any uninspected
view **not verified** with the reason. Stop the helper when finished. Do not
promote HTTP readiness or a passing DOM suite to a browser-verification claim.

### Automated checks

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

The preview helper's CLI/HTTP tests are included in `python scripts/check.py`
and the existing Linux/Windows CI jobs. For only those tests, run
`python -m unittest discover -s tests -p test_preview.py -v` from the repository
root. They start disposable loopback servers, verify ready page/assets and clean
shutdown, deny unrelated files, and check occupied-port/missing-page fallback.
The environment must permit loopback sockets.

### Historical inspection

Verified 2026-12-01: direct-file Edge walkthrough and local JSON picker import;
desktop screenshot inspection; JavaScript syntax check; scripted DOM-boundary
checks for navigation, saved import, literal markup, zero/unknown metrics,
invalid import retention, edits and reset. All 15 repository tooling tests passed.
The original scripted checks used a lightweight DOM substitute. The durable
suite added in #29 uses jsdom with the real page instead.
Narrow-layout and print-preview inspection remain rehearsal checks. Loopback
HTTP preview timed out in this environment; direct-file operation was verified.
