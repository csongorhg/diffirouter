# Authoring handoff to #10

Prepared 2026-12-01. These are content outlines, not the final slides or PDF.
Use [narrative.md](narrative.md) for prose and [evidence.md](evidence.md) for
claim status and primary citations. Every feature remains proposed unless a
linked experiment establishes a narrower working result.

## Ten-slide outline

| Slide | Purpose | Key points | Evidence / visual needed |
| --- | --- | --- | --- |
| 1. Diffirouter | State the idea and intended developer | Allocate model capability to repository coding work; seek quality/resource trade-offs; proposal status | C01–C02; one-sentence value hypothesis, no savings number |
| 2. A ticket is not a complete specification | Explain the problem | Missing requirements versus difficult implementation; strongest-everywhere and smaller-everywhere are baselines; no project-time estimation | C01–C02; illustrative missing-configuration example, clearly labelled |
| 3. What we own | Explain the contribution | Inspectable model allocation, eligibility/reasons, recovery evidence, independent verification and complete accounting | C02, C06; responsibility map; distinguish proposed behavior from working code |
| 4. Local feasibility path | Make the first step credible | Ticket/repository → whole-task selection → common harness → LiteLLM → Ollama; fixed choice throughout; independent results | C03, C05, C12; initial panel of architecture; unknown pilot outcome caption |
| 5. Final developer workflow | Explain the future experience | Assess clarity/difficulty; bypass planning for clear/simple work; otherwise Planner and sequential Subtasks; bounded escalation preserves state; default risk-guided mode; patch/report default | C04; final panel and concise mode/delivery note; mark proposed |
| 6. Existing solutions | Establish honest differentiation | RouteLLM learned routing; existing coding router; LiteLLM reuse; OpenRouter Auto Code as later comparator; owned evaluation/policy contribution | C08–C11; compact comparison; no copied performance headlines or first-ever claim |
| 7. How we will test the idea | Explain quality-first evaluation | Synthetic pilot then real-repository validation; withheld Acceptance checks; fixed-smaller/fixed-stronger/routed; shared plans/tools/limits; later manual choices at matched boundaries | C06, C13; verifier boundary and baseline matrix; separate planning and human decision time |
| 8. Resources and present evidence | Prevent misleading results | Include all attempts, planning, retries, failures; correctness before tokens/time; API spend distinct from compute; $0 ceiling; outcome unknown until #9 artifacts exist | C03, C06, C12; metric checklist or actual linked run table, never invented bars; label sample UI from #8 |
| 9. OTP value and integration | Connect to theme and developer value | Potential less wasted work, explainability, traceable trade-offs; LiteLLM integration; portable workspace with separately configured inference; scaling remains a direction | C05, C07, C14; value-to-metric mapping and hardware/compatibility limits |
| 10. Delivery plan and limits | Close with a feasible roadmap | December 6 documents/frontend/rehearsal; 2–3-hour pilot supports but does not gate them; final build if selected; optional presets/hosted comparison; unresolved format | C03–C04, C12, C15; three-stage timeline with optional lane; concise next evidence needed |

Use short source footnotes on slides and full URLs in notes. Put architecture
panels on separate slides rather than shrinking the complete PNG. No slide
requires the pilot or live frontend to succeed. If actual #9 results arrive,
replace only slide 8's unknown state with supported observations and limitations.

## Matching PDF outline: at most three pages

The PDF must make sense without slides, live services, or the frontend. Reflow
during #10 authoring to fit the limit; this outline does not establish final page
count or layout quality.

| Page | Sections and space priority | Slide mapping | Evidence / visual |
| --- | --- | --- | --- |
| 1 | Title/status; developer problem and clarity/difficulty example; owned contribution; concise OTP value hypothesis | 1–3, 9 | C01–C02, C07; compact problem-to-outcome sketch; say proposed |
| 2 | Initial local path and final workflow; component responsibilities; existing-solution comparison; mode/delivery distinction | 4–6 | C03–C05, C08–C11; legible architecture panels or simplified excerpts with source reference |
| 3 | Independent evaluation and baseline controls; complete metrics; present unknowns; staged roadmap and limitations; compact primary-source list | 7–8, 10 | C06, C12–C15; no fabricated result chart; cite #6, provider docs, comparator sources and organizer verification limit |

Keep the same terminology, status labels and claim limits in both documents.
Sources can be compact hyperlinks, but do not delete limitations to make room.
Render and inspect every page/slide in #10 before delivery.

## Unresolved authoring inputs

| Input | Current state / next action | Owner stage |
| --- | --- | --- |
| Document language and style | Not confirmed. This source pack uses English working prose; it does not choose the final submission language or visual identity. Confirm with the team. | #10 |
| Organizer format and submission channel | Public timetable extraction required JavaScript; regulations returned no readable text on 2026-12-01. Ten slides and a PDF of at most three pages remain team targets. Check participant instructions for allowed files, mandatory template, size, language, and whether both documents are accepted. | #10, recheck #11 |
| Exact submission timing | #6 reports December 6, 2026 at 23:59; original #1 milestone metadata used December 4. Follow the approved December 6 plan while reconfirming the organizer deadline/timezone and any earlier team cutoff. | #10 / #11 |
| Pilot material | #9 has no completion evidence at preparation time. Use unknown state until exact run/verification links exist; do not block document production. | #9 supplies, #10 consumes |
| Frontend visuals | #8 is separate work. Use labelled illustrative visuals or saved actual artifacts when supplied; preserve offline fallback. | #8 supplies, #10 consumes |

Confirmed product decisions are not questions to reopen: LiteLLM gateway,
local Ollama and $0 API ceiling initially, Docker workspace with separate
inference configuration, whole-task prototype selection, sequential final
Subtasks, risk-guided default, and patch/report default are established in #6.
