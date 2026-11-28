# Benchmark developer tasks (issue #4)

Collected 2026-11-28. Included only public VCS repositories with an
open-source license, README/docs, and tasks that benchmark models or coding
agents on developer work. Task complexity must either be published as tiers
or be inherently varied (for example, real issue reports). "Last activity"
is the latest default-branch push date reported by GitHub.

## Benchmarks with explicit difficulty tiers

| Solution | What it benchmarks | Task complexity | License | Last activity | Reference |
| --- | --- | --- | --- | --- | --- |
| LiveCodeBench | Contest problems from LeetCode, AtCoder and CodeForces, evaluated on code generation, self-repair, execution and test-output prediction; release windows limit contamination. | Platform labels: easy, medium and hard. | MIT | 2025-07-16 | [repo](https://github.com/LiveCodeBench/LiveCodeBench) |
| data-eng-bench | dbt data-engineering work on a retail warehouse, run in containers against DuckDB or Snowflake and graded by a hidden pytest verifier. | 103 tasks: 3 easy, 47 medium, 45 hard, 8 very hard. | Apache-2.0 | 2026-11-12 | [repo](https://github.com/Snowflake-Labs/data-eng-bench) |
| AgentBench (agentbench) | Claude Code plugin running 40 agent tasks across seven domains with rule-only scoring. | Hard and expert tasks; no easy tier. | MIT | 2026-02-27 | [repo](https://github.com/agentbench/agentbench) |
| BigCodeBench | Practical function-level code generation requiring complex instructions and diverse library calls; Docker-based evaluation. | Full and hard subsets; has not been updated since 2024. | Apache-2.0 | 2024-08-15 | [repo](https://github.com/bigcodebench/bigcodebench) |

## Real-world task suites with varied complexity

These benchmark developer tasks on actual repositories or workflows. They do
not publish numeric difficulty tiers, but task complexity varies by issue,
language or phase of work.

| Solution | What it benchmarks | Task complexity | License | Last activity | Reference |
| --- | --- | --- | --- | --- | --- |
| SWE-bench | Real GitHub issues; agents produce patches that must pass fail-to-pass tests. Verified, Lite, Multilingual and Multimodal variants share the harness. | Varies with the issue; no official difficulty labels. | MIT | 2026-09-18 | [repo](https://github.com/SWE-bench/SWE-bench) |
| SWE-Atlas | Professional work split into Codebase QnA (124), Refactoring (70) and Test Writing (90) tasks, graded by rubrics and execution checks. | Varies by lane and task; no numeric tiers. | Apache-2.0 | 2026-11-25 | [repo](https://github.com/scaleapi/SWE-Atlas) |
| Multi-SWE-bench | Issue resolution across multiple programming languages, with per-language datasets and a unified harness. | Varies by repository and issue; no difficulty labels. | Apache-2.0 | 2025-12-18 | [repo](https://github.com/multi-swe-bench/multi-swe-bench) |
| Kotlin SWE-bench | Kotlin Android, server-side and Multiplatform issue resolution; 2.0 adds multi-step, multi-file tasks over a 1.0 snapshot. | 100 tasks (70 published); 2.0 is explicitly harder than 1.0. | Apache-2.0 | 2026-11-26 | [repo](https://github.com/Kotlin/kotlin-swe-bench) |
| Terminal-Bench | Continuously released terminal-agent tasks with oracle solutions and Harbor-based runners. | Diverse, difficult tasks; difficulty is not labelled per task. | Apache-2.0 | 2026-11-27 | [repo](https://github.com/harbor-framework/terminal-bench) |
| SWE-smith | 52k synthetic bug-injection tasks with generated issue text for scaling SWE-agent training and evaluation. | Varies by repository and injected bug; no difficulty labels. | MIT | 2026-11-23 | [repo](https://github.com/SWE-bench/SWE-smith) |

## Excluded after verification

- [geocine/geobench](https://github.com/geocine/geobench) and
  [open-thoughts/OpenThoughts-TBLite](https://github.com/open-thoughts/OpenThoughts-TBLite)
  — publish easy through extreme difficulty tiers, but have no LICENSE file.
- [PicadoLabs/agent-bench](https://github.com/PicadoLabs/agent-bench) — has
  difficulty labels, but its LICENSE combines MIT and Apache-2.0 text, so
  GitHub reports `NOASSERTION`.
- [THUDM/AgentBench](https://github.com/THUDM/AgentBench) — open source with
  documentation, but benchmarks general agents (OS, web, games) rather than
  developer tasks.
