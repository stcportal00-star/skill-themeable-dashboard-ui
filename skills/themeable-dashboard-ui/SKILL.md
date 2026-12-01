---
name: themeable-dashboard-ui
description: Goal-driven UX/UI skill for any screen on any platform and any stack. Brings the user's own brand (no built-in brand): derives an accessible light, dark and sunlight theme from one colour, exports it to 23 formats (CSS, Tailwind v3/v4, shadcn/ui, SCSS, TypeScript tokens, MUI, React Native, Flutter, SwiftUI, Jetpack Compose, Android XML and Material 3, WPF/WinUI/MAUI, Power BI, Vega-Lite, Plotly, ECharts, Chart.js, Matplotlib, DTCG for Figma/Tokens Studio), scaffolds six accessible components (button, status chip, KPI card, form field, alert, chart frame) in HTML, React, Vue, Svelte, SwiftUI, Compose, Flutter and React Native, writes a persistent design system, audits code with file:line findings across web, Android, iOS, Flutter and React Native, and challenges the brief and the design decisions (guided plain-language mode for non-designers; decision log; evidence-bound critique with Nielsen severity), and chooses visuals, motion, privacy and crisis/humanitarian design from the brief. Use for any new or reworked interface, dashboard, form, chart or design system, or when asked to "match our brand", "challenge my design", "am I building the right thing", "I am not a designer", "theme this", "add dark mode", "make it accessible", "review my UI", "design this app", "chart this", "Tailwind/shadcn/MUI/SwiftUI/Compose/Flutter theme", "Power BI theme".
---

# themeable-dashboard-ui (whole UX/UI, any platform, any stack)

The name is historical: the scope is the whole experience. No organisation's brand is built in; the theme comes from the user. Work from the outcome and evidence. Heavy detail lives in `reference/` and is read only when needed (`decisions.md`, `stacks.md`, `components.md`, `responsive.md`, `platforms.md`, `visuals.md`, `motion.md`, `accessibility-i18n.md`, `ux-process.md`). Scripts need only Python 3; they write only where you tell them (see `SECURITY.md`).

## 0. Decide first: challenge before you design (`reference/decisions.md`)
Gates and audits catch a screen built wrongly; nothing in them catches a screen built *correctly from the wrong brief*. Before designing:
- **Pick a mode from the user's words and say which:** **guided** (plain words, no tool names or hex codes, at most 5 questions per round, each with your recommended answer, why, and what being wrong would cost; "I don't know" is a valid answer: take the safest default and log it as an assumption) or **expert** (terse). Challenge once, record it, then respect the decision.
- **Read before you ask** (files, brief, existing screens); **ask, don't tell** (turn claims into questions); **challenge the premise** (is a screen the right answer? who is not in the room? could paper, SMS or a call do it?); **offer 2-3 options and recommend one** with what would change your mind; **put every unasked decision on the record as an assumption**; run a **pre-mortem**; for tools that touch people at risk run the **harm review**; check the **deceptive-design list**.
- **Log decisions:** `python scripts/decisions.py add ...` then `decisions.py check` (flags one-option decisions, costly choices on weak evidence, untested assumptions, unnamed affected people) and `decisions.py render` for a plain-language summary a non-technical decision maker can read.
- **Before building, give a five-line summary** (what, for whom, what you assumed, what you did not decide, what could go wrong) and ask "what is wrong or missing?".
- Say which evidence rung every claim stands on: measured, user, sourced, observed, heuristic-only, assumed. A passing audit is never evidence of taste or fit.

## 1. Get the brief (one message, then build)
Ask only what step 0 left open; write ~8 lines (they become the top of `design-system/MASTER.md`) and cite them in every later decision:
- **Outcome**: what must a person do, how fast, how well? (e.g. "a field officer finds an overdue case in under 10 s on a tablet in sunlight")
- **People**: roles, languages (scripts, right-to-left), literacy, assistive tech, stress, training time.
- **Platforms and stack**: web, iOS, Android, desktop, tablet, kiosk, print; the framework in use (React, Vue, Svelte, Tailwind, shadcn, MUI, SwiftUI, Compose, Flutter, React Native, .NET, Power BI, a chart library); online/offline; device class.
- **Content and visuals needed**: forms, lists, maps, charts, diagrams, tables, icons, illustration, motion.
- **Data sensitivity**: do people (names, places, cases) appear? If yes, step 9 is mandatory.
- **Theme input**: brand colour(s) as hex, optional critical/alert/resolved, font, dark or light default, density. If none: neutral default, say so; never copy a real organisation's identity.
- **Success test**: how will we know? (task time, error rate, audit result, user feedback)

## 2. Plan the design before any code (plan, build, critique)
```
python scripts/design_system.py --brand "#RRGGBB" --name "<product>" --out design-system/ [--density compact|comfortable|touch] [--radius sharp|soft|round] [--scale 1.125|1.25|1.333] [--font "Name"] [--strict]
```
Writes `MASTER.md` (brief, colour roles with measured contrast, type scale, spacing, component rules, accessibility floor, crisis profile, decisions log) and a per-page override template. Re-running keeps your brief and decisions. Choose the **personality** on purpose (density, radius, type ratio, font) from the people and conditions in the brief, so two products do not look the same. Before shipping, answer the self-critique in `MASTER.md`: could this screen belong to any product, did a template default survive, is everything traceable to a token and a reason.

## 3. Derive the theme once, export to the user's stack
```
python scripts/theme.py --list-formats
python scripts/theme.py --brand "#RRGGBB" [--critical .. --alert .. --resolved ..] [--strict] --out theme/ --formats tailwind-v4,shadcn,flutter,powerbi   # or: all
python scripts/scaffold.py --list
python scripts/scaffold.py --stack react --brand "#RRGGBB" --out src/ui                # components + the tokens they need
```
Every text and UI colour is fitted to WCAG 2.2 (text 4.5:1, UI parts and chart marks 3:1; `--strict` = sunlight: 7:1 and 4.5:1), in light and dark, including the focus ring and the on-colours of every status; 40 pairs are checked and exit 1 names any that fail. Non-colour tokens (type scale, spacing, radius, shadow, z-index, breakpoints, targets, motion) are declared starting values. Which format and recipe for which stack, and how to wire them: `reference/stacks.md`. To support a stack that is missing, add a `.tpl` file in `formats/`: no code needed. Honesty: each format and recipe carries a status. **compiled** = built or type-checked in GitHub Actions on hosted runners (SwiftUI type-check, Flutter analyze and widget tests, Android Compose and resources build, TypeScript, React, MUI, React Native, Vue and Svelte type-checks), never run on a device; **rendered** = loaded in a browser and measured (CSS and the HTML recipe, also axe-core); **parsed** = valid JSON; **generated** = text not yet compiled (Tailwind, shadcn, SCSS, WPF/WinUI, Matplotlib, Chart.js). Build in the real project and fix names; framework API names marked NOT VERIFIED must be checked once.
Rules: components use semantic tokens only, never raw colour literals. If your exact brand colour had to be adjusted the script says so: use the exact colour for logos and large decoration only.

## 4. Adapt to each platform (share intent, not pixels)
Share: semantic tokens, content, information architecture, accessibility rules, words. Adapt: navigation, native controls, system type styles and text scaling, density, gestures, window-size behaviour. Use the platform's components first; theme them, do not reskin them into another platform. Details: `reference/platforms.md`, `reference/responsive.md`.

## 5. Choose visuals by the task, not by taste
Ask "what must the reader decide?" then pick comparison, trend, composition, relationship, distribution, location, flow, or an exact lookup (a table is often right). Honest axes, units, uncertainty, "as of" date; MISSING shown as MISSING. Maps: normalise counts. Every chart sits in a `ChartFrame` (takeaway sentence, data table, provenance), uses direct labels or patterns (never colour alone), at most 5-6 series, and is themed with the chart format for the user's library (`vega-lite`, `plotly`, `echarts`, `chartjs`, `matplotlib`, `powerbi`). Detail: `reference/visuals.md`.

## 6. Motion that serves people
Animate to explain a change, confirm an action, or direct attention; never to decorate. Short, interruptible, consistent. Honour `prefers-reduced-motion` and the platform setting; nothing flashes more than 3 times per second; moving content over 5 s gets pause/stop; critical pulses run 3 cycles then hold. Detail: `reference/motion.md`.

## 7. Accessibility and language
WCAG 2.2 AA as the floor (legal baseline per market: `reference/accessibility-i18n.md`); text alternatives; keyboard and screen-reader paths; system text scaling; target sizes from the density token; plain words, one main column, no redundant re-entry, accessible sign-in. Right-to-left via `dir` and logical properties; locale-aware numbers and dates; room for text expansion. Component patterns that hold up in use: `reference/components.md`.

## 8. Humanitarian, crisis and emergency profile (default)
Assume the reader is tired, stressed, interrupted, outdoors, on a weak device and weak signal. Glanceable top (worst item, data age, one primary action); freshness and provenance on every figure; sunlight / high contrast (`--strict`); alert discipline (red means act now); stress-proof input (big targets, undo, consequence-naming confirmations, autosave); offline and low bandwidth (no external fonts, tiles or CDNs in the critical path; queued writes visible); survives screenshot, photocopy and radio read-out (text, not colour alone).

## 9. Privacy (when people appear)
Source: OCHA Data Responsibility Guidelines (rev. 2025) and Centre for Humanitarian Data disclosure-control guidance. Aggregates by admin unit; case-level data off the client unless the role needs it; the server enforces rights, UI blur is a courtesy. Small-number suppression: **no universal threshold is sourced**; make it a declared parameter with sensitivity shown. Person-level points need geomasking agreed with the data owner. Sensitive text hidden until a deliberate, logged reveal. Demos, tests and screenshots use synthetic data only.

## 10. Audit, critique, then test with people
```
python scripts/audit.py src/ [--min-impact MEDIUM --fail-on HIGH] --json baseline.json     # ... apply changes ...
python scripts/audit.py src/ --json after.json && python scripts/audit.py --compare baseline.json after.json
python scripts/audit.py --rules        # 33 rules, impact levels, WCAG refs, pinned by SHA-256
```
Findings come as `file:line [IMPACT] rule-id` with the fix, for web (HTML, CSS, JS/TS, JSX/TSX, Vue, Svelte), Android (XML, Compose), iOS (SwiftUI), Flutter and React Native. It is a text-pattern heuristic: it cannot see rendered contrast, focus order or screen-reader output, and it has false positives and negatives. Always also run axe or Lighthouse (web), Accessibility Inspector / Scanner (iOS / Android), a keyboard-only pass and a screen-reader pass, and say what ran and what did not. **Critique is a separate step, after the audit is green, in a fresh context that has not seen your reasoning** (a critic that read the argument reviews the argument and agrees too easily). Every finding needs evidence (a measured number, file:line, a named screenshot, a user quote), keeps observation apart from interpretation, names who is affected, offers a fix, and carries Nielsen severity 0-4; severity 3-4 needs seen or measured evidence. `python scripts/critique.py template|check|merge|summary` validates findings, merges at least three independent passes (Nielsen: one evaluator's ratings are unreliable, the mean of about three is acceptable), flags disagreement, and `--plain` writes a summary for non-designers. Passes by the same model are correlated: confirm the top items with real users. Then test the task from the brief with the real user group: about 5 users per round for finding problems, about 20+ for numeric comparisons (`reference/ux-process.md`).

## 11. Ask for feedback (once, at the end)
"Did the result meet your outcome, and were the questions I asked useful or tiring? Tell us on GitHub: https://github.com/stcportal00-star/skill-themeable-dashboard-ui/issues/new?template=feedback.yml (your brief, audit before/after, what was missing; synthetic data only)."

## Honesty rules
Tag numbers measured / sourced / declared / placeholder. Items marked NOT VERIFIED in `REFERENCES.md`, `reference/` and format notes must not be stated as fact. Passing contrast ratios is necessary, not sufficient. How this skill is benchmarked, and what is not yet measured: `BENCHMARKS.md`.
