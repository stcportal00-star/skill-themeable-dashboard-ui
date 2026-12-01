# themeable-dashboard-ui

A Claude Code skill for the **whole UX/UI experience on any platform and any stack**: screens, forms, charts, maps, tables, icons and motion. It is driven by **your outcome** and **your brand**, and built for humanitarian, crisis and emergency use. (The repo name is historical.) No organisation's identity is built in: give it a brand colour and it derives accessible light, dark and sunlight themes, exports them to the stack you use, scaffolds accessible components, writes a design system, and audits your code.

- **Try it**: https://stcportal00-star.github.io/skill-themeable-dashboard-ui/ (pick colours and personality, see contrast results, export any of 23 formats, read the component recipes and the audit rules).
- **Download**: `docs/downloads/themeable-dashboard-ui.zip`; unzip into `~/.claude/skills/`.

## What you get
| | |
|---|---|
| **23 export formats** | CSS, SCSS, Tailwind v3 and v4, shadcn/ui, TypeScript tokens, MUI, React Native, Flutter, SwiftUI (colours and adaptive theme), Jetpack Compose (colours and Material 3), Android XML and Material 3 themes, WPF/WinUI/MAUI, Power BI, Vega-Lite, Plotly, ECharts, Chart.js, Matplotlib, DTCG JSON (Figma, Tokens Studio, Style Dictionary v4) |
| **Tokens beyond colour** | modular type scale, spacing, radius, shadows, z-index, breakpoints, minimum targets, motion, fonts; personality by `--density`, `--radius`, `--scale`, `--font` |
| **6 components x 8 stacks** | Button, StatusChip, KpiCard, FormField, Alert, ChartFrame in HTML, React, Vue, Svelte, SwiftUI, Compose, Flutter, React Native |
| **A design system that persists** | `design_system.py` writes `MASTER.md` (brief, tokens, rules, decisions log) that later sessions follow |
| **An audit with file:line** | 33 pinned rules with impact and WCAG references across web, Android, iOS, Flutter, React Native |
| **A decision layer** | challenge protocol, guided plain-language mode for non-designers, evidence ladder, decision log (`decisions.py`), evidence-bound critique with Nielsen severity and independent passes (`critique.py`), harm review and deceptive-design check |
| **Contrast you can trust** | 40 pairs checked per profile (text 4.5:1, UI 3:1; sunlight 7:1 and 4.5:1), including focus ring and the on-colour of every status |

## Commands
```
python skills/themeable-dashboard-ui/scripts/theme.py --list-formats
python skills/themeable-dashboard-ui/scripts/theme.py --brand "#0b6e4f" --out theme/ --formats tailwind-v4,shadcn,flutter,powerbi   # or: all
python skills/themeable-dashboard-ui/scripts/scaffold.py --stack react --brand "#0b6e4f" --out src/ui
python skills/themeable-dashboard-ui/scripts/design_system.py --brand "#0b6e4f" --name "My product" --out design-system/
python skills/themeable-dashboard-ui/scripts/audit.py src/ --json baseline.json     # then --compare baseline.json after.json
python skills/themeable-dashboard-ui/scripts/decisions.py add --id D1 --decision "..." --options "A|B|C" --chosen A --why "..." --evidence-type user --reversible yes   # then check, render
python skills/themeable-dashboard-ui/scripts/critique.py template   # fill, then check, merge (3 passes), summary --plain
```
Add a stack without writing code: copy a file in `skills/themeable-dashboard-ui/formats/` and edit the template (syntax in `scripts/render.py`).

## Honest limits
- Contrast is gated on WCAG 2.2 ratios; WCAG 3 / APCA are not normative yet. Passing ratios is necessary, not sufficient: run axe or Lighthouse and test with a keyboard and a screen reader.
- **Compiled in CI, not run on devices.** A GitHub Actions workflow compiles or type-checks the generated output on every change: SwiftUI (type-check, macOS runner), Flutter (analyze and widget tests, including text size 200% and screen-reader labels), Android (Gradle build of Compose and XML resources), and TypeScript, React, MUI, React Native, Vue and Svelte (type-checks), each in three option sets; axe-core runs on the HTML gallery in light and dark. Tailwind, shadcn, SCSS, WPF/WinUI, Matplotlib and Chart.js outputs are still only generated text. Framework API names marked NOT VERIFIED must be checked once.
- `audit.py` is a text-pattern heuristic and cannot see rendered contrast, focus order or screen-reader output.
- Non-colour token values (scale, spacing, radius, targets) are declared starting values, not an official scale.
- DTCG colour value shape, Power BI theme keys and several framework option names are NOT VERIFIED (see `REFERENCES.md`, format notes).
- No numeric small-number-suppression threshold is sourced; it is a declared parameter.

## Benchmarks and security
[BENCHMARKS.md](BENCHMARKS.md): the sourced method, what is measured today, and what is still missing. [SECURITY.md](SECURITY.md): what the scripts do and do not do (no network, no shell, no writes outside the folder you pass).

## Develop
```
python -m unittest discover tests      # engine, formats, scaffolds, audit rules, doc-claim and security checks
node --test tests/parity.test.mjs      # Python and JS engines must agree byte for byte on every format
python tools/build.py --owner NAME     # builds the zip and docs/*.json bundles; fills links
```
Feedback: open an issue with the "Feedback" template. Synthetic data only. Licence: MIT.
