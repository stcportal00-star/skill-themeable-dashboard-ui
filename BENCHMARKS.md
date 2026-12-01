# How this skill is benchmarked

Evidence tags: **A** primary page read in full by a research subagent on 2026-11-30 (not re-read by hand); **B** search-result summary; **C** my own reasoning; NOT VERIFIED = not checked. Method sources are shared with the sibling skill `skill-token-budget` (see its BENCHMARKS.md for the full table).

## Method (from the sources)
- Build evaluations first and measure the baseline **without** the skill; at least three scenarios; test with Haiku, Sonnet and Opus (Anthropic skill best practices, A: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).
- Run each case with and without the skill; record tokens and time; report pass rate as mean ± stddev and the delta; trigger test = 20 queries, 60/40 train/held-out split, 3 runs each (skill-creator, A: https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md).
- Code graders where possible, model graders where needed, human graders to calibrate; pass@k vs pass^k; capability vs regression evals; start with 20–50 real tasks (Anthropic, *Demystifying evals*, A: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents).
- Report standard errors and 95% intervals; cluster correlated items; prefer paired comparisons (Miller, A: https://arxiv.org/abs/2411.00640).
- Usability: rounds of about 5 users find problems; numeric comparisons need more (NN/g, B: https://nngroup.com/articles/how-many-test-users).

## Benchmarks for this skill

| # | Benchmark | Definition | Status |
|---|---|---|---|
| 1 | Contrast gate | every text/UI pair meets WCAG 2.2 ratios in light, dark and sunlight profiles, for the user's own brand colour | **Built, measured** (test across 5 brands, both profiles; 20 pairs per mode, 40 in total) |
| 2 | Python / JS parity | the two theme engines give identical CSS, Android, Compose, SwiftUI and JSON output | **Built, measured** (node parity test) |
| 2b | Format parity | all 23 formats render byte-identically in Python and JavaScript for 5 brands and option sets (density, radius, scale, font, sunlight) | **Built, measured** (node parity test) |
| 2c | Scaffold audit | the 8 component recipes pass the 33-rule audit with zero findings; no colour literals; status never colour alone; missing renders MISSING | **Built, measured by the heuristic audit only** |
| 2d | Rendered check | the HTML recipe, in light and dark, has no text under 4.5:1, no target under 24 px, no unnamed control, border parts at 3:1 or more (in-app browser, 2026-12-01) | **Built, measured once, not automated** |
| 2e | Doc claims | counts quoted in SKILL.md (formats, rules, contrast pairs) match the code; scripts contain no network or shell calls | **Built, measured** |
| 3 | Audit counts | `audit.py` before vs after: hard-coded colours, missing reduced-motion/forced-colors, removed focus outlines, tiny targets, small text | **Built; text-pattern heuristic only** (cannot see rendered contrast) |
| 4 | Real accessibility tools | axe or Lighthouse score, keyboard-only pass, screen-reader pass on a delivered screen | **Partly built:** axe-core (WCAG A, AA, 2.1, 2.2 AA and best-practice tags) on the generated HTML gallery in light and dark for three profiles reported no serious or critical violations in CI run 46647494750 (2026-12-01). Scripted keyboard checks (real key events in Chromium, `ci/axe/keyboard.mjs`: Tab reach, focus indicator, no trap, Enter/Space, 320 px reflow, reduced motion, forced colors) pass on the gallery (default and touch) and on the skill's own page in CI run 46726129360 (2026-12-01); they first found a real 320 px reflow failure on the skill page, since fixed. Screen-reader output, real devices and user tests: **missing** |
| 5 | Native and framework builds | the generated Android XML and Compose build (Gradle assembleDebug), SwiftUI type-checks, Flutter passes analyze and widget tests (labels, minimum size, no overflow at 200% text), TypeScript, React, MUI, React Native, Vue and Svelte type-check | **Built, measured in CI** on GitHub-hosted runners in 3 (2 for Android) option sets: all 14 jobs green on run 46647494750, 2026-12-01 (Swift 6.3.3, Flutter 3.50.1, AGP 8.7.3, Kotlin 2.0.21). Not run on a device; Tailwind, shadcn, SCSS, WPF/WinUI, Matplotlib and Chart.js outputs are not compiled |
| 6b | Decision layer: critique reliability | spread between independent critique passes (`critique.py merge`), share of findings with seen or measured evidence | **Tool built and unit-tested; not yet measured on real work** |
| 6c | Decision layer: decision quality | predicted severity or risk in the decision log versus what real users then found (hit rate); share of assumptions that were tested and what they showed | **Missing: needs real projects and users** |
| 6d | Decision layer: usefulness of the challenge | questions asked per round, share of answers that changed the plan, user rating of useful versus tiring (asked at the end) | **Missing** |
| 6e | Non-technical comprehension | teach-back: can a non-designer restate what will be built, what was assumed and what could go wrong after reading the five-line summary | **Missing: needs non-technical participants** |
| 6 | Owner acceptance by degree | the owner rates each delivered UI 1 / .75 / .5 / .25 / 0 (or NA); mean with a bootstrap interval over sessions; same rubric as the sibling skill | **Missing: no ratings yet** |
| 7 | With vs without the skill | the same three briefs (dashboard, form, chart page) built with and without the skill; compare audit counts, contrast failures, acceptance | **Missing** |
| 8 | Trigger accuracy | 20 queries (should/should not trigger), 60/40 split, 3 runs | **Missing** |
| 9 | Task success with real users | 3–5 tasks, about 5 users per round, success, time, errors, verbatim quotes (`reference/ux-process.md`) | **Missing: needs real users** |
| 10 | Cross-model | run 7 on Haiku, Sonnet, Opus | **Missing** |

Honest note: the skill was written before items 4–10 existed, which reverses the order the sources recommend. Items 7, 8 and 10 need repeated model runs and therefore spend tokens; they are not run without the owner's explicit yes. Items 1–3 prove the engine is correct, not that the resulting interfaces are better for people: only 4, 6 and 9 speak to that.

## Decision rules (declared)
- Claim an improvement only when the 95% interval of the difference excludes zero, with n and the number of independent briefs stated.
- A passing audit never replaces an accessibility tool and a keyboard pass.
- Synthetic data only in every benchmark.
