# Responsive, density and adaptive layout

Evidence tags: **practice** (stated as practice), **declared** (a starting value in the generated tokens), NOT VERIFIED (not checked against a primary page).

## Tokens you get
`bp-sm 640`, `bp-md 768`, `bp-lg 1024`, `bp-xl 1280` px (declared, the common web convention); `space-1..10` on a 4 px grid scaled by density; type scale as `rem` (so user font size applies); `target-min` by density. CSS custom properties cannot be used inside media queries: write the numbers in `@media (min-width: 768px)` or use the `ts-tokens` breakpoints in JS.

## Layout rules (practice)
1. **Content first, then the grid.** Design the smallest screen and the largest text size first; add columns only when content has room (`min-width` queries).
2. **Reflow, do not scroll sideways** at 320 CSS px wide and at 400% zoom (WCAG 1.4.10 asks for this); tables may scroll inside their own region with a visible cue.
3. **Container queries** are the better tool for components that live in different widths (cards in a sidebar and in the main area). Browser support: NOT VERIFIED here, check before relying on it and keep a media-query fallback.
4. **Fluid type** only for display headings (`clamp()`); body text stays on the scale so users' settings win.
5. **Spacing uses the tokens**; density changes the unit, not the layout.

## Density modes
`compact` (32 px targets, for desks with a mouse and trained users), `comfortable` (44 px, default), `touch` (56 px, for gloves, tablets in the field, stress). Offer the choice to the user when roles differ; never ship compact to people on touch screens. The values are declared, tune by testing with the real users.

## Input modes
Treat pointer, touch and keyboard as equals. `@media (pointer: coarse)` can raise targets; do not hide controls behind hover; keep focus order equal to reading order.

## Adaptive by platform
Navigation pattern follows the platform (tab bar and navigation stack on iOS, navigation bar or rail on Android, sidebar on desktop and large tablets). Use window-size classes where the platform has them (Android window size classes; SwiftUI size classes; NOT VERIFIED here). Safe areas and notches are respected by default components; custom layouts must do it themselves. Foldables and split-screen: test the resizing, do not assume an orientation.

## Right-to-left and long text
Use logical properties (`margin-inline-start`, `padding-block`) so layouts mirror; set `dir` on the document. Leave room for translated text to grow; no source for a percentage was found (NOT VERIFIED): test with pseudo-localised and the longest real strings.

## Print and low-bandwidth
Print stylesheet from the tokens (`@media print` is generated: black on white); put state in words so a photocopy still reads. First view should work without web fonts, external tiles or CDNs in the critical path.
