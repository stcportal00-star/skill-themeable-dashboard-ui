# Components: patterns that survive real use

Evidence tags: **practice** (stated as practice, not a sourced fact); WCAG 2.2 success criteria are normative (https://www.w3.org/TR/WCAG22/). The six recipes in `recipes/` implement these.

## API design (any framework)
- **One union, not many booleans.** `variant: 'default' | 'primary' | 'critical'` beats `primary`, `danger`, `outline`, `ghost` flags that can contradict each other. Same for `status`.
- **Native element first.** A `<button>` gives focus, Enter and Space, disabled state and a role for free. A `<div onClick>` needs all of it rebuilt (the audit flags it as `click-on-non-control`).
- **Compound parts over prop sprawl** when a component has regions (card header, body, footer): expose parts, keep each part small.
- **Controlled by default** for form fields (value and change come from the parent) so validation and persistence stay in one place.
- **Accessible name is part of the API.** A component that can render without a name (icon button) must require one (`aria-label`, `contentDescription`, `accessibilityLabel`).

## States every data component needs (design them, do not leave them to chance)
Loading (what is on screen while waiting, and a time budget before saying it is slow), empty (why it is empty and what to do), error (what failed, whether data is safe, how to retry), stale (data older than its freshness limit is labelled stale), offline (queued changes are visible), MISSING (the source did not report: say so, never show 0 or blank).

## Status
Glyph + word + colour. Four severities: critical (act now), alert (needs attention), resolved (done), info. Only critical interrupts assistive tech (`role="alert"` / assertive live region); the rest are polite status. Colour tokens for text and for fills differ on purpose: text colours meet 4.5:1 on the surface, fills meet 3:1 and carry readable on-colours.

## Forms
Visible label tied to the control; hint text linked with `aria-describedby`; error text linked the same way, in words, with a glyph, and the field marked invalid; required stated as "(required)". No placeholder as a label. Do not make people re-enter what they gave (WCAG 3.3.7). Allow paste and password managers (3.3.8). Group related fields; one column; confirm destructive actions by naming the consequence.

## Tables and lists
Real `<table>` with header cells and a caption for tabular data; right-align numbers and use tabular figures; sort and filter state is announced; row actions are buttons with names that include the row ("Open case C-0001"), not "Open" repeated.

## Charts
Wrap every chart in `ChartFrame`: one takeaway sentence (what the reader should conclude), the chart, an equivalent data table, "as of" date and source. Never colour alone: direct labels, patterns or shapes. Zero baseline for bars. Series 5 or fewer. Missing values are gaps labelled MISSING. See `visuals.md` for choosing the type.

## Touch and pointer
Minimum target from the token (`target-min`, 44 px default, 56 for `--density touch`; the WCAG 2.2 AA floor is 24 CSS px). Space between targets counts. Do not rely on hover or on gestures alone (offer a button).

## Testing a component
Keyboard only (Tab, Enter, Space, Esc, arrows where relevant); a screen reader on the real platform; 200% zoom and the largest system text; forced colors / high contrast; reduced motion; dark and sunlight profiles. The static audit (`scripts/audit.py`) catches only the textual causes.
