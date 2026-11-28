# Plan

## Existing intelligent router solutions (issue #2)

Collected 2026-11-28. Included only public VCS repositories with an
open-source license, README/docs, and a code commit within the last 12 months.
"Last activity" is the latest default-branch commit date.

### Coding-agent and developer-task routers

| Solution | What it does | License | Last activity | Reference |
| --- | --- | --- | --- | --- |
| UncommonRoute | Local OpenAI-compatible proxy for Claude Code, Cursor and Codex; classifies each request as simple/medium/complex and sends it to the cheapest adequate model. | MIT | 2026-05-12 | [repo](https://github.com/CommonstackAI/UncommonRoute) |
| HiRoute | Local router for Codex/Claude Code; gives routine turns to economical models and escalates complex or low-score turns to the primary model at turn boundaries. | Apache-2.0 | 2026-11-28 | [repo](https://github.com/higress-group/HiRoute) |
| ClawRouter | Scores each agent request on 15 dimensions, labels it `SIMPLE`/`MEDIUM`/`COMPLEX`/`REASONING`, filters incapable models and picks the cheapest capable one. | MIT | 2026-11-28 | [repo](https://github.com/BlockRunAI/ClawRouter) |
| AutoMode | Self-tuning Claude Code model/effort router; runs cheaper-start experiments per task kind and keeps them only when cost drops without more failures. | MIT | 2026-11-21 | [repo](https://github.com/mralexivy/AutoMode) |
| jevia | Local-first, outcome-aware router for coding harnesses; assigns a capability tier under a safety policy and improves later routes from recorded executions/outcomes. | MIT | 2026-11-24 | [repo](https://github.com/assistant-ui/jevia) |
| ClaudeRouter (0dust) | Pre-Haiku heuristics plus classification rate prompt complexity, then delegate simple/feature/architecture work to Haiku/Sonnet/Opus. | MIT | 2026-10-29 | [repo](https://github.com/0dust/ClaudeRouter) |
| claude-model-router-hook | Heuristics-first Claude Code hook with optional Haiku classifier; scores prompt complexity and recommends or auto-switches Haiku/Sonnet/Opus. | MIT | 2026-08-29 | [repo](https://github.com/tzachbon/claude-model-router-hook) |
| Claude Router (alexei-led) | Configurable classifier rates each turn's tier and activity; local rules weigh cache, context and policy to choose model and effort. | MIT | 2026-11-27 | [repo](https://github.com/alexei-led/claude-router) |
| opencode-model-router | OpenCode plugin that classifies coding tasks into fast/medium/heavy tiers and delegates them with a cost-aware routing engine. | GPL-3.0 | 2026-11-27 | [repo](https://github.com/marco-jardim/opencode-model-router) |
| pi-model-router | Pi coding-agent extension choosing high/medium/low models per turn from intent heuristics or a decision model, plus budget, context size and keyword rules. | MIT | 2026-11-27 | [repo](https://github.com/yeliu84/pi-model-router) |
| Downshift | CLI for coding agents that compacts command output and assigns model tiers/reasoning effort to subagents using a local deterministic complexity/risk policy. | Apache-2.0 | 2026-11-26 | [repo](https://github.com/tiagovilasboas/downshift-ai) |
| LLM Router (public-trace fork) | Fork of NVIDIA LLM Router v3; predicts `P(success | task, model)` from public-trace data including SWE-bench Verified, then picks the cheapest model within a quality tolerance. | Apache-2.0 | 2026-06-26 | [repo](https://github.com/michaelneale/llm-router) |
| Weave Router | Per-request proxy/CLI for Claude Code, Codex, Cursor, OpenCode and others; uses an HMM classifier policy over enabled models and runs self-hosted. | Apache-2.0 | 2026-11-28 | [repo](https://github.com/weave-os/router) |
| OrcaRouter-Lite | Self-hosted coding-agent proxy; with `model="auto"` picks the cheapest configured model meeting capability requirements and offers balanced/cheapest/fastest/quality strategies. | MIT | 2026-11-24 | [repo](https://github.com/Continuum-AI-Corp/OrcaRouter-Lite) |
| Agentic coding benchmarks / `swe-router` | Benchmarks real coding tasks to publish a cost/quality frontier, then recommends the cheapest model clearing the required quality bar for a task. | MIT-0 | 2026-10-27 | [repo](https://github.com/aws-samples/sample-agentic-coding-harness-benchmarks) |

### General-purpose routing frameworks and libraries

These do not all target developer tasks exclusively, but score requests by
predicted quality, difficulty, capability or cost and select a model accordingly.

| Solution | What it does | License | Last activity | Reference |
| --- | --- | --- | --- | --- |
| LLMRouter | Library/CLI/serving stack for 16+ routers (KNN, SVM, MLP, matrix factorization, Elo, graph/BERT, hybrid, latent control) that predict the best or cost-optimal LLM per query. | MIT | 2026-11-28 | [repo](https://github.com/ulab-uiuc/LLMRouter) |
| NVIDIA AI Blueprint: LLM Router | OpenAI-compatible blueprint whose classifier maps a prompt's task/complexity to an appropriate downstream LLM under a configurable policy. | Apache-2.0 | 2026-07-08 | [repo](https://github.com/NVIDIA-AI-Blueprints/llm-router) |
| Plano | AI-native proxy/data plane that infers a prompt's domain and action, applies `routing_preferences` and re-ranks candidates by live price or latency. | Apache-2.0 | 2026-10-24 | [repo](https://github.com/katanemo/plano) |
| jev-model-router | Lightweight Go service with OpenAI/Anthropic-compatible endpoints; `auto` mode selects a model per request from a routing prompt plus editable model cards describing strengths, cost and speed. | Apache-2.0 | 2026-11-26 | [repo](https://github.com/zerone-agents/jev-model-router) |
| RouteAlign | Predicts capability weights and a difficulty level per request, then selects an LLM service by aligning them with measured model profiles and a generation-cost preference. | Apache-2.0 | 2026-10-08 | [repo](https://github.com/MemTensor/RouteAlign) |
| SaveRouter | Sparse-supervision economical router that acquires a small set of query-model feedback, shares capability information between related models and picks cheaper models expected to meet the quality requirement. | MIT | 2026-10-14 | [repo](https://github.com/LAMDA-Model-Reuse/SaveRouter) |
| pareto-router | Small TF-IDF + ridge router that predicts per-model answer quality and selects a model on the cost/quality frontier with a `λ` cost knob. | MIT | 2026-06-03 | [repo](https://github.com/Keyan-sm/pareto-router) |

### Benchmarks and evaluation frameworks

| Solution | What it does | License | Last activity | Reference |
| --- | --- | --- | --- | --- |
| TwinRouterBench | Evaluates the cheapest sufficient model tier at each agent step using execution-verified labels, plus a live SWE-bench routing leaderboard. | Apache-2.0 | 2026-11-19 | [repo](https://github.com/CommonstackAI/TwinRouterBench) |
| LLMRouterBench | Unified routing benchmark over 33 models and 21+ datasets (including SWE-bench and LiveCodeBench) with 10 baselines and performance/cost analysis. | MIT | 2026-11-02 | [repo](https://github.com/ynulihao/LLMRouterBench) |
| RouterEval | EMNLP 2025 benchmark with 200M+ performance records for 8,500+ LLMs, organized by difficulty level and candidate-pool size for training and testing routers. | MIT | 2026-06-03 | [repo](https://github.com/MilkThink-Lab/RouterEval) |
| RouterArena | Open platform/leaderboard evaluating routers on accuracy, cost, optimality, robustness and latency over 9 domains and 44 categories with easy/medium/hard levels. | Apache-2.0 | 2026-11-16 | [repo](https://github.com/RouteWorks/RouterArena) |

### Excluded after verification

- `lm-sys/RouteLLM`, `withmartian/routerbench` and `anyscale/llm-router` — no
  code activity since 2024 (RouteLLM/RouterBench are also listed by RouterArena,
  but fail the 12-month rule).
- `xorbitsai/xrouter-llm` and `autohandai/routes` — custom licenses that are not
  OSI-approved open source.
- `Red-Hat-AI-Innovation-Team/swe-routing-eval` — no LICENSE file.
- `BerriAI/litellm` — Auto Router is documented as an add-on; its implementation
  could not be independently confirmed in the public tree from the docs alone.
- `musistudio/claude-code-router` and `mihneaptu/opencode-fusion` — active and
  licensed, but route by configurable conditions or fixed agent roles rather
  than evaluating task complexity.
- `SIRGPrice/Hardware-Aware-Speculative-Task-to-Model-Routing` — non-commercial
  license and no runnable code.
