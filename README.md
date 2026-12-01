# themeable-dashboard-ui

A Claude Code skill for dashboards, case-management and field-operations screens, driven by **your outcome** and **your brand**. No organisation's identity is built in: give it a brand colour and it derives an accessible light and dark theme, then checks the result.

- **Try it**: open `docs/index.html` (pick colours, see contrast results, download `tokens.css`).
- **Download**: `docs/downloads/themeable-dashboard-ui.zip`; unzip into `~/.claude/skills/`.
- **Theme from the command line**: `python skills/themeable-dashboard-ui/scripts/theme.py --brand "#RRGGBB" --out theme/ --check`.
- **Measure your front end** (before/after): `scripts/audit.py`.
- **Feedback**: open an issue with the "Feedback" template. Synthetic data only.

## Honest limits
- Contrast is gated on WCAG 2.2 ratios; WCAG 3 / APCA are not normative yet. Passing ratios is necessary, not sufficient: run axe/Lighthouse and test with a keyboard and a screen reader.
- `audit.py` is a text-pattern heuristic and cannot see rendered contrast or focus order.
- Token JSON uses plain hex values; the DTCG colour value shape is NOT VERIFIED (see `REFERENCES.md`).
- No numeric small-number-suppression threshold is sourced; it is a declared parameter.

## Develop
```
python -m unittest discover tests
node --test tests/parity.test.mjs     # Python and JS theme engines must agree
python tools/build.py                 # builds the zip; --owner NAME fills links
```
Licence: MIT.
