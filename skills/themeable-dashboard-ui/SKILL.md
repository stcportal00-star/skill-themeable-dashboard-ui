---
name: themeable-dashboard-ui
description: Goal-driven front-end skill for dashboards, case-management and field-operations screens where the end user brings their own brand and theme. You state the outcome (who uses it, on what device, in what conditions, how sensitive the data is); the skill derives an accessible light/dark theme from your colours, builds the screens, checks contrast, motion and privacy, and measures the result. Use for any new or reworked dashboard, case list, map or chart view, or when asked to "make it match our brand" or "make it accessible".
---

# themeable-dashboard-ui

No organisation's brand is built in. The theme comes from the user. Work from the outcome, check against evidence.

## 1. Get the brief (one message, then build)
Ask only what is missing:
- **Outcome**: what must a person be able to do, in how many seconds? (e.g. "a field officer finds an overdue case in under 10 s on a tablet in sunlight")
- **Users and conditions**: device, light, connectivity (offline?), language(s), assistive tech.
- **Data sensitivity**: does a screen show people (names, places)? If yes, privacy rules in step 4 are mandatory.
- **Theme input**: brand colour(s) as hex, optional critical/alert/resolved colours, font if any, dark default or light default. If none are given, use the neutral default and say so; never copy a real organisation's identity.
Write the brief as 5 lines in `ui-brief.md`. Every later decision cites it.

## 2. Derive the theme (do not hand-pick colours)
```
python scripts/theme.py --brand "#RRGGBB" [--critical ... --alert ... --resolved ...] --out theme/ --check
```
Produces `tokens.css` (CSS custom properties, light + dark + `prefers-reduced-motion` + `forced-colors`) and `tokens.tokens.json` (DTCG-style). Every text/UI colour is fitted until it passes WCAG 2.2 (text 4.5:1, UI and chart marks 3:1); the script exits 1 and names the pair if a goal cannot be met. If your exact brand colour had to be adjusted, the script says so: use the exact colour only for logos and large decoration.
Rules: components use only `var(--token)`; no hex in component CSS. Contrast ratio (WCAG 2.2) is the gate; APCA, if used, is advisory only.

## 3. Build to the outcome
- **State is never colour alone**: every status has an icon and a word (red/green colour blindness).
- **Meaning of colour is configurable**: default `critical` = needs action now, `alert` = open, `resolved` = done. Brand colour is identity and primary actions, not a status.
- **Charts**: categorical colours from the Okabe-Ito set (in `theme.py`), at most 5-6 series, direct labels or patterns, never the status colours for categories; check in greyscale. Under `forced-colors` series must stay distinguishable by pattern or label.
- **Type**: the user's font if given, else the system font stack. No external font CDN for offline/field use.
- **Targets**: at least 24x24 CSS px (WCAG 2.5.8 minimum); aim ~44 px on tablets (practice suggestion, not a WCAG requirement).
- **Motion**: animate to answer an action (expand, open, fly-to), not to decorate. Anything auto-moving or auto-updating for over 5 s needs pause/stop (WCAG 2.2.2). Honour `prefers-reduced-motion` (the generated CSS already does) and offer a low-power/field mode if the device is weak.
- **Offline**: app-shell cache plus a local outbound queue; show sync state in words. Safari/iOS has no reliable Background Sync: add a manual and on-reconnect retry. Offline stores hold case data: say how the device is protected if lost (not decided by this skill; ask).

## 3b. Humanitarian, crisis and emergency profile (default for this skill)
Assume the reader is tired, stressed, interrupted, possibly outdoors on a weak tablet with poor signal. Design for the worst minute, not the demo.
- **Glanceable first**: the top of the screen answers "what needs action now?" in one look: count, worst item, and how old the data is. One primary action per view; no hidden critical state.
- **Data freshness and provenance on every figure**: "as of <time>", source, and sync state (words + icon). Stale data is labelled stale, never shown as current. Show uncertainty or MISSING explicitly; never fill a gap with a plausible number.
- **Sunlight / high-contrast profile**: `theme.py --strict` (text 7:1, UI parts 4.5:1) for outdoor tablets; offer it as a toggle, and honour `prefers-contrast`. Test at low brightness and in glare.
- **Alert discipline**: reserve the critical colour and any pulse for items that need action now; pulse at most 3 cycles then steady (WCAG 2.2.2). Alert fatigue is a safety risk: if everything is red, nothing is.
- **Stress-proof input**: targets ~44 px or larger, few steps, forgiving undo, no destructive action without a confirm that names what will happen, drafts saved automatically.
- **Low bandwidth and offline**: usable first view in seconds on a mid-range device; no external fonts, tiles or CDNs in the critical path; heavy map/chart code loads only on the screens that need it; queued writes are visible.
- **Language and reading**: plain words, the user's languages, right-to-left support if needed, dates unambiguous (e.g. 04 Mar 2026), units and place names consistent with the operation's own gazetteer.
- **Protection first**: in crisis settings a leaked location or name can cause harm. Default to aggregate views, role-scoped data, and see step 4. Never show real people's data in demos or screenshots; use synthetic cases.
- **Share and print**: a view that matters should survive a screenshot, a photocopy and a radio read-out: state, number and date in text, not colour or position alone.

## 4. Privacy (only if people appear)
Source: OCHA Data Responsibility Guidelines (rev. 2025), Centre for Humanitarian Data guidance on statistical disclosure control.
- Prefer aggregates by admin unit over points. Keep case-level data off the client unless the user's role needs it; the server enforces rights, the UI blur is a courtesy only.
- Small-number suppression: **no universal threshold is sourced**. Expose it as a declared parameter (e.g. `MIN_CELL=5`), state it is a declared value, and show sensitivity if results hinge on it.
- If person-level points must be shown, geomask them (donut masking with a minimum displacement) and note the limits: it under-protects in heterogeneous areas and can land in impossible places. Decide the distance with the data owner; do not invent one.
- Sensitive text hidden until a deliberate tap, with the reveal logged.

## 5. Measure and judge
```
python scripts/audit.py src/ --json baseline.json     # before
python scripts/audit.py src/ --json after.json        # after
python scripts/audit.py --compare baseline.json after.json
```
Counts hard-coded colours, missing reduced-motion/forced-colors rules, removed focus outlines, small targets, small text (text-pattern heuristic). Also run a browser check (axe or Lighthouse) and a keyboard-only pass: the audit cannot see rendered contrast or focus order. Report what ran and what did not.

## 6. Ask for feedback (once, at the end)
"Did the result meet your outcome? Please tell us on GitHub: https://github.com/stcportal00-star/skill-themeable-dashboard-ui/issues/new?template=feedback.yml (your brief, audit before/after, what was missing; no real people's data)." Replace stcportal00-star when published.

## Sources
`REFERENCES.md`. Anything marked NOT VERIFIED there must not be stated as fact.
