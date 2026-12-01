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
| 4 | Real accessibility tools | axe or Lighthouse score, keyboard-only pass, screen-reader pass on a delivered screen | **Missing: not run** |
| 5 | Native and framework builds | the generated Android XML, Compose, SwiftUI, Flutter, React Native, TypeScript, Vue and Svelte output compiles and renders (no Swift, Kotlin, Dart or TypeScript toolchain on the author's machine) | **Missing: text-tested only** |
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
