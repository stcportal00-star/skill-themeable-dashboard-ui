---
name: themeable-dashboard-ui
description: Goal-driven UX/UI skill for any screen on any platform (web, iOS, Android, desktop, tablet, kiosk, print/PDF): dashboards, forms, case lists, maps, charts, diagrams, tables, icons, illustrations and animation. The end user brings their own brand and theme; there is no built-in brand. You state the outcome (who, on what device, in what conditions, how sensitive the data); the skill derives an accessible light/dark theme, exports tokens for web, Android and iOS, chooses the right visual for each task, designs motion that serves people, checks accessibility and privacy, tests with real users, and measures the result. Built with humanitarian, crisis and emergency use in mind. Use for any new or reworked interface or visualization, or when asked to "match our brand", "make it accessible", "design this app" or "chart this".
---

# themeable-dashboard-ui (whole UX/UI, any platform)

The name is historical: the scope is the whole experience, not only dashboards. No organisation's brand is built in; the theme comes from the user. Work from the outcome and evidence. Heavy detail lives in `reference/` and is read only when needed.

## 1. Get the brief (one message, then build)
Ask only what is missing, write it as ~8 lines in `ui-brief.md`, cite it in every later decision:
- **Outcome**: what must a person do, how fast, how well? (e.g. "a field officer finds an overdue case in under 10 s on a tablet in sunlight")
- **People**: roles, languages (and scripts / right-to-left), literacy, assistive tech, stress level, training time.
- **Platforms**: web, iOS, Android, desktop, tablet, kiosk, print/PDF; online/offline; device class and screen sizes.
- **Content and visuals needed**: forms, lists, maps, charts, diagrams, tables, icons, illustration, motion.
- **Data sensitivity**: do people (names, places, cases) appear? If yes, step 8 is mandatory.
- **Theme input**: brand colour(s) as hex, optional critical/alert/resolved colours, fonts, logo, dark or light default. If none: neutral default, say so; never copy a real organisation's identity.
- **Success test**: how will we know? (task time, error rate, audit result, user feedback)

## 2. Derive the theme once, export everywhere
```
python scripts/theme.py --brand "#RRGGBB" [--critical ... --alert ... --resolved ...] [--strict] --out theme/ --check
```
Writes `tokens.css` (CSS variables, light/dark, reduced-motion, forced-colors, motion tokens), `tokens.tokens.json` (DTCG-style), `colors.xml` (Android), `ThemeColors.kt` (Compose), `ThemeColors.swift` (SwiftUI). Every text/UI colour is fitted to WCAG 2.2 (text 4.5:1, UI and chart marks 3:1; `--strict` = sunlight/high-contrast: 7:1 and 4.5:1). Exit 1 names any pair that cannot pass. If your exact brand colour had to be adjusted the script says so: use the exact colour for logos and large decoration only.
Rules: components use semantic tokens only, never raw hex. The Android/iOS files are generated and tested for text equality with the web engine, but NOT compiled or run on devices here: build them in the real project. Motion values are declared starting points, not an official scale.

## 3. Adapt to each platform (share intent, not pixels)
Share: semantic tokens, content, information architecture, accessibility rules, words. Adapt: navigation pattern, native controls, system type styles and text scaling, density, gestures, window-size behaviour, back behaviour. Use the platform's own components and conventions first; theme them, do not reskin them into another platform. Details, minimum targets, tokens tooling and what is NOT VERIFIED: `reference/platforms.md`.

## 4. Choose visuals by the task, not by taste
Ask "what must the reader decide?" then pick: comparison, trend, composition, relationship, distribution, location, flow/process, or an exact lookup (a table is often right). Honest axes, uncertainty, units, and "as of" date on every figure; MISSING shown as MISSING. Maps: normalise counts before shading areas. Every chart gets a text summary, direct labels or patterns (never colour alone), a data-table alternative, and a greyscale check. Categorical colours: the Okabe-Ito set in `theme.py`, at most 5-6 series. Detail and the full checklist: `reference/visuals.md`.

## 5. Motion that serves people
Animate to explain a change, confirm an action, or direct attention; never to decorate. Short, interruptible, consistent. Honour `prefers-reduced-motion` and the platform "reduce motion" setting; nothing flashes more than 3 times per second; auto-moving content over 5 s gets pause/stop; pulses on critical items run 3 cycles then hold. Detail: `reference/motion.md`.

## 6. Accessibility and language
WCAG 2.2 AA as the floor (check the legal baseline for the market: see `reference/accessibility-i18n.md`); text alternatives; keyboard and screen-reader paths; system text scaling; touch targets (24x24 CSS px minimum on the web; larger on touch: see platforms); cognitive load (plain words, one main column, no redundant re-entry, accessible sign-in). Right-to-left via `dir`, logical CSS properties, locale-aware numbers and dates, text expansion room.

## 7. Humanitarian, crisis and emergency profile (default)
Assume the reader is tired, stressed, interrupted, outdoors, on a weak device and weak signal. Design for the worst minute.
- **Glanceable first**: top of screen = what needs action now, the worst item, and data age. One primary action per view.
- **Freshness and provenance on every figure**: "as of <time>", source, sync state (words + icon). Stale is labelled stale. Show uncertainty or MISSING; never fill a gap with a plausible number.
- **Sunlight / high contrast**: `--strict`, honour `prefers-contrast`; test in glare and at low brightness.
- **Alert discipline**: the critical colour and any pulse only for "act now"; if everything is red, nothing is.
- **Stress-proof input**: big targets, few steps, undo, confirmations that name the consequence, autosave drafts.
- **Offline and low bandwidth**: fast first view on a mid-range device; no external fonts/tiles/CDNs in the critical path; queued writes visible; say how data on a lost device is protected (ask; this skill does not decide).
- **Share and print**: state, number and date survive a screenshot, photocopy and radio read-out (text, not colour alone).

## 8. Privacy (when people appear)
Source: OCHA Data Responsibility Guidelines (rev. 2025) and Centre for Humanitarian Data disclosure-control guidance. Prefer aggregates by admin unit; keep case-level data off the client unless the role needs it; the server enforces rights, UI blur is a courtesy only. Small-number suppression threshold: **no universal value is sourced**; make it a declared parameter (e.g. `MIN_CELL=5`) with sensitivity shown. Person-level points need geomasking with a minimum displacement agreed with the data owner (it under-protects in heterogeneous areas and can land in impossible places). Sensitive text hidden until a deliberate tap, with the reveal logged. Demos, tests and screenshots use synthetic data only.

## 9. Test with people, then measure
- Run the task-based test from the brief with the real user group: about 5 users per round, several rounds, for finding problems (qualitative); about 20+ for quantitative comparisons. Include users with assistive tech and low literacy. Detail: `reference/ux-process.md`.
- Static audit (before/after): `python scripts/audit.py src/ --json baseline.json` ... `--compare baseline.json after.json`. Counts hard-coded colours, missing reduced-motion/forced-colors rules, removed focus outlines, tiny targets, small text in web and Android/iOS source files. A text-pattern heuristic: it cannot see rendered contrast, focus order or screen-reader output, so also run axe or Lighthouse (web), Accessibility Inspector / Scanner (iOS / Android), and a keyboard-only pass. Report what ran and what did not.

## 10. Ask for feedback (once, at the end)
"Did the result meet your outcome? Tell us on GitHub: https://github.com/stcportal00-star/skill-themeable-dashboard-ui/issues/new?template=feedback.yml (your brief, audit before/after, what was missing; synthetic data only)."

## Honesty rules
Tag numbers measured / sourced / declared / placeholder. Items marked NOT VERIFIED in `REFERENCES.md` and `reference/` must not be stated as fact. Passing contrast ratios is necessary, not sufficient.
