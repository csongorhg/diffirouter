# Architecture reading guide

Both panels in [architecture.png](../architecture.png) are **proposed**.
Edit [architecture.drawio](../architecture.drawio) in diagrams.net. There is no
implemented deployment or successful run implied by a box or arrow. Sources:
[approved #6](https://github.com/csongorhg/diffirouter/issues/6),
[pilot #9](https://github.com/csongorhg/diffirouter/issues/9), and C02–C06 in
[the evidence inventory](evidence.md).

## Initial local experiment

Ticket text and repository identity reach intake/inspection. An inspectable
deterministic policy selects one eligible model for the entire Coding task.
The shared coding harness sends model requests through LiteLLM to local Ollama
and uses responses to drive bounded file/test tools in a disposable Docker
workspace. The model stays fixed throughout this run; there is no Planner or
escalation in this initial condition. Second-model/routing trials occur only if
the pilot timebox permits, after a fixed-model attempt.

The final patch or explicit incomplete outcome goes to an independent verifier.
Withheld Acceptance checks and the reference solution remain outside the solving
workspace. Development tests are available inside it. The verifier's outcome
joins patch/report, assumptions, decisions, errors, usage, and runtime in saved
results. The result is not successful merely because inference returned HTTP 200.

## Proposed final workflow

Intake includes execution mode, Delivery option, model pool and finite limits.
Inspection assesses clarity separately from difficulty. Consultation follows
the execution mode. Clear/simple work can bypass decomposition; otherwise the
Planner provides named Subtasks, dependencies and completion criteria. The
Routing policy chooses an eligible model for each sequential Subtask. The
harness still owns tool-driven changes and still uses LiteLLM for model calls.

Repeated lack of progress can return control to the policy for a bounded
escalation. This is Development-test/progress feedback, not hidden Acceptance
check feedback. Preserve the working repository and relevant conversation/tool
state within model context limits. Retry/switch budgets and overflow handling
must be defined during implementation. A final patch or incomplete outcome
passes to the independent verifier and results accounting as in the initial
path. Human wait, failure, and exhausted limits must remain distinguishable
from successful completion.

## Boundary and arrow semantics

Solid arrows show control/data movement. The harness–LiteLLM–model path is
bidirectional request/response transport, not transfer of a repository to a
model server. Dashed arrows show progress feedback or event/usage collection.
Accounting receives all attempted calls, including assessment/planning calls,
retries, failures and escalation, when those calls exist. Missing usage remains
unknown. Verifier data flows to results, never back as hidden-test hints to the
solver. Model responses drive harness tools; the model server and gateway do
not independently apply or verify a repository patch.

Boxes are logical responsibilities, not mandatory separate deployments. Intake,
Planner, policy and orchestration may share one process. The Docker execution
workspace and model serving have separate resource/configuration concerns;
verify mounts, limits, hardware and model compatibility. The diagram does not
promise Docker alone isolates arbitrary generated code.

The optional frontend and initial CLI consume the same observable run report;
the submission frontend may use clearly labelled saved/sample artifacts. Delivery
is patch/report by default, with local commit/PR only as later explicit options.

## Relationship to architecture issue #3

[#3](https://github.com/csongorhg/diffirouter/issues/3) requests draw.io and PNG
and originally sketches Diffirouter on port 8080 and LiteLLM on port 4000.
No artifact or completion comment existed when checked on 2026-12-01. These
files supply compatible editable/viewable material for review. Those ports can
be retained as proposed endpoint conventions if services are deployed; they are
not mandatory deployments under #6. In particular, #3's shorthand about LiteLLM
returning a completed task must not be read as implementing the coding harness
or verifier. #3 remains open for its own owner/review; #7 does not close it.
