# Claim and evidence inventory

Prepared/checked 2026-12-01. This inventory covers the proposed factual claims
in the [narrative](narrative.md), [architecture](architecture.md), and
[outlines](outlines.md). Live documentation can change; pin versions before
implementation. The research review embedded in [#6](https://github.com/csongorhg/diffirouter/issues/6#research-review)
is shared context. Existing [router](../research/plan.md) and
[benchmark](../research/benchmark-tasks.md) surveys are dated inventories,
not proof that an integration works. This pack does not re-audit those surveys.

Status vocabulary: **measured** requires linked project experiment artifacts;
**source-reported** attributes a statement to its source; **proposed** describes
approved intent or a hypothesis; **unknown** has no established outcome. There
are no measured performance claims in this pack. Team decisions are proposed
system behavior, even when their approval is established by #6.

| ID | Proposed claim / safe wording | Status | Primary evidence | Limit / promotion requirement |
| --- | --- | --- | --- | --- |
| C01 | Routing may reduce wasted model work while preserving useful coding behavior. | Proposed hypothesis | [#6 problem and evaluation decisions](https://github.com/csongorhg/diffirouter/issues/6) | No customer study, measured savings, quality equivalence, or ROI. Compare matched completed attempts before claiming benefit. |
| C02 | Diffirouter proposes separate clarity/difficulty assessment, an explainable policy, and execution-based evaluation. | Proposed | [#6 solution and responsibilities](https://github.com/csongorhg/diffirouter/issues/6) | Owned design intent, not implemented novelty or competitive superiority. Illustrative examples are not runs. |
| C03 | The initial plan is a $0 API-spend, 2–3-hour local pilot using Ollama through LiteLLM; one selection per whole task. | Proposed | [#9 scope](https://github.com/csongorhg/diffirouter/issues/9), [#6](https://github.com/csongorhg/diffirouter/issues/6) | Models, harness, context, hardware, isolation, and successful execution are unknown. Second model/routing only if feasible. |
| C04 | Final scope includes optional decomposition, sequential Subtasks, bounded escalation, execution modes and independent delivery options. | Proposed | [#6 implementation decisions](https://github.com/csongorhg/diffirouter/issues/6) | No working planner, switching, UI, commit or PR capability is claimed. Thresholds, retry budgets and overflow handling remain implementation work. |
| C05 | LiteLLM documents an Ollama provider and tool-calling interfaces. | Source-reported | [Official Ollama integration](https://docs.litellm.ai/docs/providers/ollama) | Documentation inspected; no installed-version or model-specific smoke test. Docker is the team workspace decision in #6, not proof of GPU availability or isolation. |
| C06 | The evaluation will withhold Acceptance checks/reference solutions, compare matched fixed/routed/manual policies, and account for complete attempts. | Proposed | [#6 evaluation and testing decisions](https://github.com/csongorhg/diffirouter/issues/6) | No frozen evaluation set or comparative result linked. Human time and planning benefit must remain separate; missing usage is unknown. |
| C07 | The supplied OTP theme asks for intelligent coding-model routing through LiteLLM, quality/resource metrics, and a strongest-model comparison. | Source-reported, team-transcribed | [Original theme in #1](https://github.com/csongorhg/diffirouter/issues/1) | #1 is the team's transcription, not an independently authenticated organizer rulebook. Potential OTP developer value is a hypothesis; no bank integration established. |
| C08 | RouteLLM offers learned strong/weak routing and a configurable trade-off. | Source-reported | [Maintainer repository](https://github.com/lm-sys/RouteLLM), [author paper](https://arxiv.org/abs/2406.18665) | General preference/task results do not establish local coding-agent performance. No numerical saving is reused. |
| C09 | Coding-agent routers already exist; UncommonRoute documents an OpenAI-compatible routing proxy. | Source-reported | [Maintainer repository](https://github.com/CommonstackAI/UncommonRoute) | Not installed or independently benchmarked. Maintainer savings/accuracy figures are deliberately omitted; no first-of-kind claim. |
| C10 | LiteLLM documents beta Auto Routing with classification and tier selection. | Source-reported | [Official Auto Routing documentation](https://docs.litellm.ai/docs/proxy/auto_routing) | Feature/configuration/entitlement depends on version. This is a reuse candidate, not the selected or tested coding policy. |
| C11 | OpenRouter describes Auto Code as a coding-agent session router; it is a possible later hosted comparator. | Source-reported behavior; proposed comparison | [Auto Code model page](https://openrouter.ai/openrouter/auto-code), [Auto Router guide](https://openrouter.ai/docs/guides/routing/routers/auto-router), [LiteLLM provider docs](https://docs.litellm.ai/docs/providers/openrouter) | Vendor description is not our measurement. No public licensed internal engine established by these sources. Gateway chaining, tool calls, session metadata, resolved model/cost logging and budget need validation. |
| C12 | Local pilot outcomes and routing savings are unknown. | Unknown | [#9](https://github.com/csongorhg/diffirouter/issues/9) has no completion evidence at preparation time | Require pinned task/configuration, patch or incomplete outcome, raw usage/errors and independent verifier results. $0 API spend would still exclude hardware/energy cost. Never replace unknown with zero. |
| C13 | SWE-bench provides repository issue-solving tasks and patch evaluation. | Source-reported | [Official repository](https://github.com/SWE-bench/SWE-bench) | Later real-task validation candidate; not the synthetic pilot. Task rights/setup/pins need inspection; no invented difficulty tiers or achieved score. |
| C14 | The task-run interface could extend to more repositories/models. | Proposed | [#6 task-run boundary](https://github.com/csongorhg/diffirouter/issues/6) | No throughput, reliability, generalization, or deployment evidence. Model eligibility and hardware limits still apply. |
| C15 | Ten slides and a PDF of at most three pages are team targets for December 6; exact organizer format remains unconfirmed. | Source-reported team agreement; unknown organizer confirmation | [#6 milestone and further notes](https://github.com/csongorhg/diffirouter/issues/6), [#1](https://github.com/csongorhg/diffirouter/issues/1), [official timetable](https://www.otpbankit.hu/idozites), [participation regulations](https://competitions.ecosim.hu/files/otp-it-hackathon-2026-reszveteli-szabalyzat) | On 2026-12-01 the timetable/site returned a JavaScript-only shell to web extraction; regulations yielded no readable text. Searches supplied no authoritative format confirmation. Do not convert team targets or parent-reported deadline details into newly verified organizer rules. |

## Authoring rules

Put “Proposed workflow” on architecture/feature visuals and “Illustrative” on
sample runs. Use “Unknown — no completed pilot evidence” instead of a fabricated
success rate, token total, timing or saving. If #9 later supplies evidence, link
its exact revision/configuration and verifier artifacts and narrow the claim to
what they establish. A working endpoint alone does not establish a solved task.

For a future comparison, correctness and regression preservation lead the
report. Retain failures and overhead; actual charges, tokens and hypothetical
paid-model repricing are distinct quantities. Compare paired runs and disclose
coverage and uncertainty. Broader claims need broader evidence, not just a
relabelled synthetic pilot.
