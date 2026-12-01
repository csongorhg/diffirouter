# Diffirouter: allocate model capability to coding work

Proposal source text, 2026-12-01. Claim IDs refer to [evidence.md](evidence.md).

## The developer and the problem

Diffirouter is intended for a developer who starts with a ticket and an existing
repository and wants a reviewable change. The ticket may omit behavior or constraints.
Choosing a powerful model for everything may spend unnecessary resources;
choosing a smaller model for everything may cause failed attempts and rework.
These are the problem hypotheses we intend to test, not measured findings (C01).

A short request is not necessarily easy, and an ambiguous request is not ready
merely because its implementation looks small. We assess requirement clarity
separately from implementation difficulty, using repository context. For example,
“handle missing configuration” leaves behavior unresolved until the repository
or developer establishes whether to default, warn, or fail. This is an
illustrative intake example, not a completed run (C02).

The product routes Coding tasks to models and evaluates repository changes. It
does not estimate project duration, developer productivity, or delivery dates.
Elapsed execution time is an evaluation metric, not a project-time forecast.

## The contribution we own

The proposed contribution is an inspectable Routing policy over a common bounded
coding harness: explain why a model was eligible and selected, preserve the
resulting change, independently verify it, and account for the entire attempt.
The first policy is deterministic and selects once per whole task. Exact local
models and scoring rules remain feasibility decisions; model size alone does not
establish which model is stronger (C02, C03).

The final-version proposal adds a Planner that produces named Subtasks,
dependencies, and completion criteria when decomposition is useful. Clear,
simple work can bypass it. Subtasks initially execute sequentially. The policy
selects at Subtask boundaries and can escalate on repeated lack of progress,
within finite retry and switch limits. A single failed Development test does not
automatically trigger escalation. Switching keeps the same disposable working
repository and transfers relevant conversation/tool state within context limits;
overflow handling and thresholds are later implementation decisions (C04).

LiteLLM carries model calls; the harness inspects files, edits code, and runs
Development tests. LiteLLM does not itself turn a ticket into a verified patch.
The initial model server is local Ollama. Docker standardizes the application
and execution workspace; inference is separately configurable. Actual interface,
context, memory, mounts, and execution isolation must be checked (C03, C05).

The independent verifier applies withheld Acceptance checks and regression
checks after solving. The agent can use Development tests but cannot see the
withheld checks or reference solution. Results include assumptions, decisions,
patch or incomplete outcome, verification, usage, errors, and elapsed time (C06).
See [architecture notes](architecture.md) and the [diagram](../architecture.png).

## Developer control and business relevance

Risk-guided mode is the proposed default: routine work proceeds, while
consequential uncertainty is referred to the developer. User-guided mode asks
for clarification and plan approval; full-autonomous mode resolves questions
internally and records assumptions. Delivery option is independent: patch/report
by default, optional local commit or pull request later. No mode implies direct
merge or deployment (C04).

For OTP's intelligent-routing theme, this translates a model-selection idea into
a developer workflow with inspectable evidence. Potential value is less wasted
model work while preserving delivered behavior, clearer recovery decisions, and
traceable resource use. This is a value hypothesis, not a bank deployment,
security certification, procurement claim, or demonstrated return on investment
(C01, C07). The supplied theme asks for quality, tokens/cost, response time,
repeatability, and comparison against always using the strongest model. Our
evaluation puts correctness first and measures the full attempted work (C07).

The same task-run boundary could support other repositories and eligible model
pools. That is a scalability direction; throughput, multi-tenant operations,
hardware portability, and generalization have not been demonstrated (C14).

## Existing solutions and differentiation

Model routing already exists. RouteLLM provides learned strong/weak selection;
its general preference results do not prove repository-change correctness here
(C08). UncommonRoute documents routing for coding agents; we have not reproduced
its performance claims (C09). LiteLLM documents beta Auto Routing, so a separate
full gateway is unnecessary; inspect the pinned release and feature availability
before choosing an extension or a small external selector (C10).

OpenRouter Auto Code is a particularly relevant hosted comparator: its vendor
describes session-aware coding routing. A later LiteLLM-to-OpenRouter comparison
needs compatibility validation and separately authorized access/budget. Public
API documentation does not establish a licensed, reusable implementation of its
internal routing engine (C11). We do not claim to invent model routing or to
outperform these systems. Our intended distinction is the combination of
explicit clarity assessment, explainable allocation/recovery, and independently
verified, completely accounted coding runs under controlled comparisons (C02).

## Evaluation story

The supporting pilot (#9) is one 2–3-hour session at a $0 API-spend ceiling. Start
with one frozen synthetic Python/pytest Task fixture: existing tests pass at the
starting revision, reviewed Acceptance checks fail there and pass with a reviewed
reference solution. Attempt a fixed-model run through LiteLLM/Ollama first; try a
second model and whole-task selection only if the timebox allows. Record setup
or capacity blockers and stop at the timebox. No pilot result is currently known
(C03, C12). Synthetic pilot success would establish a narrow feasibility fact,
not real-world benchmark superiority.

Later compare fixed-smaller, fixed-stronger, and routed policies using matched
tasks, candidate pool, harness, tools, limits, and frozen plans where applicable.
Establish the stronger reference from observed capability within the pool rather
than price alone. Compare planning separately from allocation. Add the
Manual-routing baseline at the same decision points with the same information
and limits; report human decision time separately. Any random-policy, learned,
or hosted comparator is an optional expansion, not a December 6 gate (C06).

Report Acceptance-check success and preserved regressions before resource
comparisons. Record all attempts, including failed runs, classifier/planning
calls, retries, and escalation. Keep available token categories, actual API
spend, elapsed time, decision reasons, and errors together. Missing usage is
unknown. Local $0 API spend is not zero compute cost or evidence of paid-model
savings. Do not promise numerical quality equivalence or savings (C06, C12).
Real repository evaluation such as SWE-bench is a later external-validity step;
its issue-solving harness is relevant, but it does not validate our configuration
or provide our pilot results (C13).

## Delivery boundaries

| Stage | Planned outcome | Evidence boundary |
| --- | --- | --- |
| December 6 submission | #7 source pack; #10 ten slides and PDF of at most three pages; #8 narrow frontend; #11 rehearsal | Documents can finish without code or a successful pilot. Label sample frontend runs and proposed controls. Organizer format remains to confirm (C15). |
| Supporting local feasibility | #9 one timeboxed local session, frozen fixture, verification/usage or precise blocker | No paid fallback; selection once per whole task; no switching claim. |
| Final version, if selected | #12–#23 bounded execution, matched routing evaluation, sequential Subtasks, modes, escalation, manual baseline, live UI and delivery options; #25 pitch | Each feature needs its own implementation/evidence; this ticket implements none of them. |
| Optional extension | #24 economy/quality presets; #26 hosted comparison; learned routing or broader benchmark coverage if feasible | Budget/access and measured evidence gates remain; no calibrated continuous slider promise. |

The approved proposal targets December 6. The public organizer timetable and
regulations were attempted on 2026-12-01, but readable format instructions were
not obtained. Treat ten slides plus the PDF as the team's agreed targets, not a
freshly verified organizer mandate. Preserve the format and deadline confirmation
task for authoring/rehearsal (C15).
