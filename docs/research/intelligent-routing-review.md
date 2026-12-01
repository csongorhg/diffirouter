# Intelligent routing for AI coding tasks

Collected 2026-11-30. Research for OTP Hackathon theme 1, using the supplied
requirements: route coding tasks of different difficulty through LiteLLM;
compare against always using the strongest model; measure quality, total
cost/tokens, latency, and repeatability.

## Findings and scope

**Recommendation (research synthesis): build a small, measurable routing policy
over LiteLLM and make execution-based evaluation the main deliverable.** Compare
a fixed strong model, a fixed cheap model, a simple difficulty policy, and a
cheap-first policy with test-triggered escalation. Existing work supplies useful
components and baselines; it does not establish that any off-the-shelf router
will preserve quality on this competition's developer tasks.

The most useful starting points are RouteLLM for a transparent learned baseline,
UncommonRoute and HiRoute for coding-session design, and SWE-bench plus a small
agent harness for evaluation. LiteLLM now documents its own beta complexity
router, so implementing a second full gateway is unnecessary. The final section
separately examines the proposed OpenRouter integration after this broader
comparison.

This is a source review, **not a local benchmark or installation validation**.
No paid model calls were made. Sources are official repositories, documentation,
and author papers. A repository's README is evidence of what its maintainers
claim, not independent confirmation of savings. Code inspection below establishes
specific implementation surfaces, not production readiness. Live URLs and branch
heads can change; pin commits before implementation.

Unlike [the previous survey](plan.md), this review does not require a code commit
within twelve months. Foundational methods remain relevant as baselines even
when their model pools and dependencies need updating. It also distinguishes a
software license from separate model-weight, dataset, and API-service terms.

## 1. What decision should the router make?

Four different operations are often called routing:

| Operation | Decision | Relevance here |
| --- | --- | --- |
| Deployment/provider routing | Which endpoint serves a selected model? | Reliability, rate limits, geography, price and latency. It does not by itself estimate coding difficulty. |
| Task-level model routing | Which model runs this whole task? | Easiest controlled first implementation; model selection occurs once. |
| Turn/step-level routing | Which model handles the next agent call? | Can exploit cheap exploration or editing steps, but must preserve tool state and conversation compatibility. |
| Cascading/compute allocation | Should the system retry, escalate, or sample more candidates? | Can use test feedback; its extra calls must be charged to the routed system. |

LiteLLM's general Router documents load balancing and reliability strategies;
its Auto Routing page separately documents complexity classification. These
should not be conflated. [General routing](https://docs.litellm.ai/docs/routing),
[Auto Routing](https://docs.litellm.ai/docs/proxy/auto_routing).

**Design inference:** difficulty labels are useful explanations, but the useful
prediction is whether a particular model will solve a particular task at an
acceptable cost. Prompt length, number of mentioned files, or words such as
"architecture" are imperfect proxies. A short bug report can demand deep
repository investigation. Execution outcomes should calibrate any classifier.

## 2. Implemented systems worth investigating

### RouteLLM: strongest transparent learned baseline

[RouteLLM](https://github.com/lm-sys/RouteLLM) provides matrix-factorization,
similarity-weighted ranking, BERT, and causal-LLM routers, plus a random baseline.
Its pretrained routers were developed around GPT-4 versus Mixtral. Maintainers
report transfer to other strong/weak pairs, but that is not proof of transfer to
current coding agents. Its evaluation examples focus on general language and
reasoning datasets rather than complete repository repair sessions.

There is a concrete integration seam: inspected
[`controller.py`](https://github.com/lm-sys/RouteLLM/blob/main/routellm/controller.py)
imports LiteLLM `completion`/`acompletion` and selects a strong or weak model
using a router score and threshold. This is actual executable routing code,
rather than just an architectural diagram. The repository has an
[Apache-2.0 license](https://github.com/lm-sys/RouteLLM/blob/main/LICENSE).

**Fit:** a useful two-model comparator with a tunable quality/cost threshold.
**Limit:** pairwise preference prediction is different from repository test
success; retraining/calibration may cost more than a hackathon permits. Do not
copy its historical benchmark cost numbers into a current business case.

### UncommonRoute: direct coding-agent competitor

[UncommonRoute](https://github.com/CommonstackAI/UncommonRoute) exposes a local
OpenAI-compatible proxy and routes each agent step, using difficulty,
conversation/tool signals, capabilities, availability, and price. Its README
describes conservative escalation and feedback-driven adjustment. The repository
identifies an MIT license, and its
[`pyproject.toml`](https://github.com/CommonstackAI/UncommonRoute/blob/main/pyproject.toml)
defines an installable Python package and CLI with embedding/classification
dependencies. This confirms a shipped software surface; it has not been run here.

The authors report 75/100 held-out SWE-bench Verified cases solved for $25.66
against 74/100 and $54.73 for an Opus-only reference. Treat this as a
**maintainer-reported result on a particular split**, not a universal 53% saving
or evidence of statistically superior quality. Benchmark construction and
dynamic evaluation belong to the same organization as the router.

**Fit:** study its decision logs, capability filtering, uncertainty handling,
and per-step accounting. **Limit:** its gateway overlaps LiteLLM; adapting a
policy component may be simpler than stacking proxies.

### HiRoute: useful session and escalation design

[HiRoute](https://github.com/higress-group/HiRoute) describes a decision model
that assesses previous-step competence, current-step simplicity, and whether a
previous failure still matters. Policy thresholds decide whether economical or
primary models execute the next stage. Tool continuations normally reuse the
stage decision; new input and supported context-reconstruction boundaries can
trigger reassessment. It publishes an
[Apache-2.0 license](https://github.com/higress-group/HiRoute/blob/main/LICENSE).

**Fit:** unusually relevant treatment of recovery and boundaries in coding
sessions. **Limit:** a judge's competence score is not a test result, and
client-specific compatibility matters. Subscription-oriented setup should not
be assumed to satisfy a competition gateway/API requirement. No independent
controlled quality/cost evidence was established in this review.

### NVIDIA LLM Router: classifier service, with branch differences

The [NVIDIA blueprint](https://github.com/NVIDIA-AI-Blueprints/llm-router)
distinguishes v1 on main (Rust proxy, BERT/Triton, task/complexity classification)
from experimental v2 (NeMo Agent Toolkit/FastAPI, intent or neural auto-routing,
classification returning a model name). The
[main license](https://github.com/NVIDIA-AI-Blueprints/llm-router/blob/main/LICENSE)
is Apache-2.0.

**Fit:** a classifier returning a model name can sit before LiteLLM without
replacing it. **Limit:** the branches implement different responsibilities;
select a pinned branch rather than combining their features in a proposal.
Hosting inference infrastructure may be excessive for a short demonstration.
The public-trace fork in the older survey is a separate project; its claimed
coding success predictor was not independently audited here.

### LLMRouter: broad method library

[UIUC LLMRouter](https://github.com/ulab-uiuc/LLMRouter) supplies training and
inference workflows for KNN, SVM, MLP, matrix-factorization, Elo, graph/BERT and
other routing approaches. The tree includes `llmrouter`, `custom_routers`,
configuration, and benchmark-pipeline directories; the
[license file](https://github.com/ulab-uiuc/LLMRouter/blob/main/LICENSE) is MIT.

**Fit:** useful if comparing several learned methods is the project objective.
**Limit:** method count is not evidence that pretrained policies solve this
coding workload. Dataset generation, model profiles and training introduce
scope; prefer one baseline before adopting the whole framework.

### AWS swe-router and Claude Code Router: adjacent, different responsibilities

The [AWS coding-harness sample](https://github.com/aws-samples/sample-agentic-coding-harness-benchmarks)
contains benchmark tooling and a `swe-router` workflow. Its README explicitly
states that the router recommends a model and stops; the developer switches
models. That is useful decision support, but not automatic execution routing.
Its repository advertises MIT-0; verify component/dependency terms when copying.
**Fit:** study its cost/quality frontier and model recommendation workflow.

[Claude Code Router](https://github.com/musistudio/claude-code-router) is a local
gateway/control plane with configurable model/provider routing and an MIT
license. **Fit:** useful protocol and integration reference. **Limit:** gateway
features alone do not demonstrate learned coding-difficulty prediction or
quality-preserving savings. Its omission from a narrow intelligent-classifier
list does not make it irrelevant to implementation.

### LiteLLM itself: inspect before building another layer

The current [beta Auto Routing docs](https://docs.litellm.ai/docs/proxy/auto_routing)
describe heuristic/LLM/semantic classification, tier pools, optional adaptive
selection and session affinity. They distinguish built-in capabilities from
Enterprise custom-classifier functionality. A custom Python classifier-plugin
interface is documented for v1.99.x; the linked
[implementation PR](https://github.com/BerriAI/litellm/pull/37249) provides a code
change trail beyond the marketing page. The attempted guessed raw source path
did not resolve, so this review does not assert a separately audited source
module or universal availability in installed versions.

**Fit:** use LiteLLM for transport, access policy, deployment selection,
fallbacks and accounting. Put the coding policy in a small external selector or
a verified supported extension. **Limit:** pin the release and check actual
configuration and feature entitlements first. A successful HTTP request or
positive user rating is not automatically a coding-task success reward.

## 3. Papers: what transfers, and what does not

| Work | Main idea verified in author source | Practical lesson and evidence limit |
| --- | --- | --- |
| [FrugalGPT (2023)](https://arxiv.org/abs/2305.05176) | Learns model cascades under cost constraints; also discusses prompt adaptation and approximation. | Foundational cheap-first/escalate pattern. Original results do not establish savings on modern agentic repository work. Confidence estimation and unsuccessful early calls cost money. |
| [RouteLLM (2024; revised 2025)](https://arxiv.org/abs/2406.18665) | Learns strong/weak routing from preference data and investigates transfer. | Prefer a calibrated decision threshold to arbitrary complexity labels. Preference quality and executable correctness remain distinct targets. |
| [RouterDC (NeurIPS 2024)](https://proceedings.neurips.cc/paper_files/paper/2024/file/7a641b8ec86162fc875fb9f6456a542f-Paper-Conference.pdf) | Query encoder and model embeddings trained with sample-model and sample-sample contrastive losses. | Multiple models may be adequate for one query; a single winner label discards useful structure. Training requires query/model performance evidence. |
| [BEST-Route (2025)](https://arxiv.org/abs/2506.22716) | Jointly chooses model and number of samples; selects among candidates. Authors report up to 60% cost reduction with less than 1% performance loss in their experiments. | Model identity is only one compute knob. For coding, candidate verification may help, but repeated full agent trajectories and reward-model overhead must be charged. These headline figures are not a forecast. |
| [Route to Reason (2025)](https://arxiv.org/abs/2505.19435) | Allocates both models and reasoning strategies under budget constraints. | Compare effort settings as well as model tiers when supported. Reasoning-benchmark evidence should not be presented as repository-repair evidence. |

These are different optimization problems, not interchangeable implementations.
For hackathon scope, the strongest transferable insight is to optimize the
whole attempt and calibrate using observed outcomes. Training a novel router
from scratch is optional; demonstrating a defensible quality/cost tradeoff is
more directly aligned with the stated requirements.

## 4. Evaluation sources and recommended protocol

### Relevant public evaluation assets

| Asset | What it offers | Use and limitation |
| --- | --- | --- |
| [SWE-bench](https://github.com/SWE-bench/SWE-bench) | Real repository issue resolution and an executable patch-evaluation harness; Lite and Verified subsets. | Best main match for real developer tasks. Container setup and long trajectories cost time. Official difficulty tiers should not be invented. |
| [mini-SWE-agent](https://github.com/SWE-agent/mini-swe-agent) | A small agent scaffold for issue resolution with explicit model interfaces and recorded trajectories. | Keep one scaffold fixed across models and policies. Its published model score is not a guarantee for this configuration. |
| [TwinRouterBench](https://github.com/CommonstackAI/TwinRouterBench) | Static next-call routing labels and a dynamic track on 100 held-out SWE-bench Verified cases; publishes split and accounting artifacts. | Particularly close to per-step routing; inspect leakage, model-pool and price assumptions. Static labels are conditional on construction trajectories and cannot replace dynamic execution. |
| [RouterBench](https://github.com/withmartian/routerbench) | MIT-licensed routing evaluation pipeline and performance-versus-cost plots over precomputed model results. | Good offline policy comparison pattern; not a substitute for live multi-turn coding evaluation. Its original pipeline uses a different gateway. |
| [LiveCodeBench](https://github.com/LiveCodeBench/LiveCodeBench) | Time-windowed competitive programming problems and several code evaluation scenarios. | Useful cheap secondary check with varying difficulty; algorithmic exercises differ from repository maintenance. Pin release and problem dates. |
| [BigCodeBench](https://github.com/bigcode-project/bigcodebench) | Practical function generation involving library use and execution checks. | Broader than toy functions, still less representative of agentic repository work. Useful supplemental coverage. |

For reused tasks, inspect the pinned repository and dataset cards separately;
a harness license does not establish rights for every task's repository content.
The older survey's exact push dates and every dataset-license claim were not
reverified here.

### Proposed minimum experiment (recommendation, not a reported result)

1. **Freeze the environment.** Choose a reproducible subset of real repository
   tasks that the team can run end to end. Record task IDs, repository commits,
   container digests, agent prompt/tools, time/step limits and verifier version.
   Start with a small setup pilot; freeze a disjoint test set before tuning.
2. **Choose the comparison pool.** Run each candidate fixed model on calibration
   tasks. Define the strong reference by observed quality within the allowed
   pool, not by price or a provider's flagship label. Keep the final reference
   fixed during the test.
3. **Run meaningful baselines.** Always strong, always cheap, a random mixture
   with a matched strong-call share, deterministic difficulty routing, and
   cheap-first with a bounded escalation rule. Add a learned or hosted router
   only when time permits. An offline oracle can estimate headroom, but label
   it explicitly as unavailable at inference time.
4. **Hold everything else constant.** Same tasks, scaffold, tools, budgets and
   test harness. At first route whole tasks; add per-step routing as a separate
   experimental condition. Do not tune against hidden test outcomes.
5. **Repeat and pair.** Repeat task/policy runs where affordable, randomize run
   order and report per-task paired differences and uncertainty. At least three
   repetitions is a useful pilot target, not a statistical guarantee. Models
   and services can remain nondeterministic at temperature zero.
6. **Publish raw artifacts.** Save model decisions, reasons, timestamps, usage,
   errors, patches and verifier outcomes. Keep secrets out of traces. Report
   all attempted tasks and explicitly separate infrastructure errors from
   coding failures without silently removing expensive failed attempts.

Define the primary outcome as execution-verified resolved rate; report
regression-test results too. Predeclare an acceptable quality loss, then compare
cost at that quality level. A tiny sample that saves money with one fewer solved
task cannot establish quality equivalence.

Account for **all** model calls: classifier, embeddings, judge, retry, fallback,
failed cheap attempt, escalation and candidate selection. Store input, output,
reasoning and cached token categories when exposed; mark missing fields as
unknown rather than zero. Record both actual charged cost and a repricing table
with date/currency. Token counts are not interchangeable with money across
models. Report total cost, cost per attempted task, and cost per solved task
(`total spend / solved tasks`), with zero-solve cases represented explicitly.

Measure router overhead separately from complete task wall time, and report
median and tail latency, timeout frequency, total steps and model-switch count.
Switching can lose cache benefits; more retries can make a cheap token price
produce a slower, more expensive solution. An offline replay of fixed model
answers estimates selection quality but cannot reproduce changed agent paths.

## 5. Audit of the earlier surveys

The existing files remain untouched. This is a focused reassessment of their
most decision-relevant entries, rather than a complete revalidation of every
project, activity date, or license in those inventories.

| Prior treatment | Updated finding |
| --- | --- |
| RouteLLM and RouterBench excluded by recency | Reasonable under that survey's narrow inclusion rule, but inappropriate as a general relevance filter. Both provide inspectable implementations and valuable baselines. No new last-commit claim is made here. |
| LiteLLM Auto Router excluded because implementation was not confirmed | Current official docs and linked implementation PR justify reconsideration. They do not prove every feature is available under every license or release. |
| Coding-router descriptions read as established behavior | UncommonRoute/HiRoute have first-party implementation surfaces, but advertised quality/savings still require matched local evaluation. |
| AWS swe-router grouped with automatic routers | Its documented recommendation-and-stop behavior needs to remain explicit. |
| Large inventory of small projects | Not all were audited. ClawRouter, AutoMode, jevia, Weave Router, OrcaRouter-Lite and others remain leads from the previous survey, not independently endorsed here. |
| Benchmark difficulty and activity metadata | Do not treat varied issue complexity as published difficulty labels; do not interchange push dates with code-commit dates. Exact activity dates were outside this focused review. |

## 6. Finally: the proposed OpenRouter flagship-router integration

### What “flagship” means in the authoritative material

OpenRouter's [discovery page](https://openrouter.ai/discover) calls
`openrouter/auto` its flagship **general-purpose router**. This describes the
router product; it does not mean “always choose the flagship/strongest model.”
The official [November 2026 launch article](https://openrouter.ai/blog/announcements/auto-and-auto-code-routers/)
also introduces `openrouter/auto-code`, specialized for coding. Therefore,
`auto-code` is the closer workload match for this proposal, while `auto` is a
useful general-router comparison. The article's benchmark savings are vendor
claims, not evidence collected by this project.

The [Auto Code model page](https://openrouter.ai/openrouter/auto-code) says it
uses the same engine, treats requests as agent-session work, and considers
coding pass rate, completion time and cost per solved task. Its stated behavior
includes monitoring edits/test failures and favoring more reasoning before
switching models. These descriptions do not disclose the complete learned
policy, weights, training data or executable decision procedure.

### API integration is supported; reusable flagship logic was not established

The [Auto Router guide](https://openrouter.ai/docs/guides/routing/routers/auto-router)
documents calling a router model ID, inspecting the actual response `model`,
restricting the candidate pool with `allowed_models`/`excluded_models`, selecting
cost tiers, and tracking sessions. The default pool and live policy can evolve.
Its `cost_tier` is a routing-policy setting rather than a model reasoning-effort
setting. These are service controls, not source-code availability.

**Verification limit:** this review found public API documentation, including
its [documentation source](https://github.com/OpenRouterTeam/docs/blob/main/guides/routing/routers/auto-router.mdx),
but did not establish a public, licensed implementation of the hosted flagship
decision engine. A public docs repository or SDK does not license the service's
internal routing logic. Do not pitch copying or self-hosting that logic unless
OpenRouter supplies an explicit code release and applicable license.

LiteLLM has an official [OpenRouter provider integration](https://docs.litellm.ai/docs/providers/openrouter).
**Proposed architecture, requiring a compatibility smoke test:** coding agent →
LiteLLM gateway → OpenRouter Auto Code service → selected model/provider.
This preserves LiteLLM as the gateway while outsourcing model selection.
Verify model-name prefixing, supported endpoint, streaming/tool-call behavior,
session metadata, routing-plugin parameter forwarding, resolved model identity
and actual cost logging in the pinned versions. Do not assume a simple nested
model string is sufficient for every endpoint. No such smoke test was run here.

OpenRouter distinguishes model selection from subsequent provider selection in
its [launch FAQ](https://openrouter.ai/blog/auto-and-auto-code-routers/).
Consequently, a LiteLLM deployment fallback and an OpenRouter model switch are
different events and should be logged separately. The FAQ states there is no
extra router charge and that serving-model prices apply; normal service and
payment terms still need checking for the intended account.

### Comparison and competition fit

| Approach | Main advantage | Main limitation | Suggested role |
| --- | --- | --- | --- |
| Local deterministic policy + LiteLLM | Transparent, quick, reproducible code and clear ablations | Limited predictive power until calibrated | Main baseline and safe implementation starting point |
| Local learned policy + LiteLLM | Can learn model-specific coding success from execution data | Training labels and calibration take budget | Extension if calibration data exists |
| Bounded cheap-first cascade + LiteLLM | Tests offer concrete recovery signals | Retry cost/latency; tests can be incomplete | Main practical challenger |
| LiteLLM built-in Auto Routing | Fewer moving parts | Version/entitlement and task-fit validation required | Evaluate before duplicating features |
| LiteLLM → OpenRouter Auto Code | Fast access to an existing coding-focused managed policy | Opaque/evolving policy, extra service dependency, restricted control over internals | Hosted comparator or delivery shortcut |

**Conclusion (inference):** calling OpenRouter through LiteLLM is technically
plausible and useful as a benchmark arm. It is not evidence that its flagship
logic is reusable, nor does integration alone demonstrate an original intelligent
router. A strong competition submission would contribute a controlled coding
evaluation, explainable decisions or recovery policy, complete cost/latency
accounting, and reproducible artifacts. Competition-specific acceptance of a
hosted router remains unknown because only the supplied theme requirements,
not an authoritative judging/eligibility rulebook, were available for this review.
