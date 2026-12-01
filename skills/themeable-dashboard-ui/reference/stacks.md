# Stacks: which format, which recipe, how to wire it

Evidence tags: **compiled** = built or type-checked in GitHub Actions on hosted runners (workflow `compile-generated-code`, run 46647494750 on 2026-12-01: Swift 6.3.3, Flutter stable 3.50.1, Android Gradle Plugin 8.7.3 with Kotlin 2.0.21, Compose BOM 2024.10.01, Node 22), never run on a device; **generated** = produced by `theme.py` and read but not compiled; **parsed** = valid JSON checked in tests; **rendered** = loaded in a browser and measured. Every framework API name below is from the author's knowledge and is marked NOT VERIFIED unless a primary page was read; run the project's own build once and fix names.

List everything: `python scripts/theme.py --list-formats`. One command per stack: `python scripts/theme.py --brand "#RRGGBB" --out theme/ --formats <ids>`; components: `python scripts/scaffold.py --stack <stack> --brand "#RRGGBB" --out <dir>`.

| You build with | Formats (`--formats`) | Components (`scaffold --stack`) | Wire it |
|---|---|---|---|
| Plain HTML/CSS, any CMS, Electron | `css` (rendered) | `html` (rendered, audited) | link `tokens.css` then `components.css`; set `data-theme="dark"` on `<html>` to force dark |
| React / Next.js | `css`, `ts-tokens`, `mui`, `shadcn`, `tailwind-v4` | `react` | import the css once at the root; use `ts-tokens` for charts and CSS-in-JS; MUI: wrap in `ThemeProvider theme={buildTheme(mode)}` |
| Vue / Nuxt | `css`, `ts-tokens` | `vue` | `<script setup>` components read the css variables |
| Svelte / SvelteKit | `css`, `ts-tokens` | `svelte` | classic `export let` props (also valid in Svelte 5 legacy mode) |
| Tailwind v4 | `tailwind-v4` + `css` | any web stack | `@import "tailwindcss"; @import "./theme.css";` (CSS-first `@theme`; syntax NOT VERIFIED against the current release) |
| Tailwind v3 | `tailwind-v3` + `css` | any web stack | utilities map to the css variables, so dark mode needs no extra classes |
| shadcn/ui | `shadcn` | `react` | paste over the `:root` and `.dark` blocks of globals.css; variable names follow the shadcn convention, NOT VERIFIED against the CLI output |
| Sass | `scss` + `css` | any web stack | per-mode maps to loop over |
| SwiftUI (iOS, macOS) | `swiftui-theme`, `swiftui-colors` | `swiftui` | `.appTheme()` at the root; read `@Environment(\.palette)`; use system text styles |
| Jetpack Compose | `compose-m3`, `compose-colors` | `compose` | wrap the app in `AppTheme { }`; status colours via `ThemeColors` |
| Android views (XML) | `android-xml`, `android-m3` | none (use Material components) | values and values-night themes; attribute names NOT VERIFIED |
| Flutter | `flutter` | `flutter` | `MaterialApp(theme: AppTheme.light(), darkTheme: AppTheme.dark())` |
| React Native / Expo | `react-native` | `react-native` | `useTheme()`; test with VoiceOver and TalkBack |
| WPF / WinUI / .NET MAUI | `xaml` | none | merge Theme.Light.xaml or Theme.Dark.xaml; adjust the root namespace |
| Power BI | `powerbi` (parsed) | none | View > Themes > Browse; key names NOT VERIFIED against the current schema; light theme only, dark by hand |
| Vega-Lite / Altair | `vega-lite` (parsed) | `ChartFrame` wrapper | pass `light` or `dark` as the spec `config` |
| Plotly (Python or JS) | `plotly` (parsed) | `ChartFrame` wrapper | layout template per mode |
| Apache ECharts | `echarts` (parsed) | `ChartFrame` wrapper | `registerTheme` with the chosen mode |
| Chart.js | `chartjs` | `ChartFrame` wrapper | `applyChartTheme(Chart, mode)` |
| Matplotlib / Seaborn | `matplotlib` | n/a | two style blocks, save as separate `.mplstyle` files |
| Figma, Tokens Studio, Style Dictionary v4 | `dtcg` (parsed) | n/a | import the JSON; the colour value shape is NOT VERIFIED against the DTCG Color module, check the importer once |

## Adding a stack without writing code
Copy a file in `formats/`, change the header (`id`, `label`, `stack`, `file`, `verified`, `note`) and the body. The body is a template over the token lists (`light`, `dark`, `L`, `D`, `modes`, `cat`, `type`, `space`, `radius`, `shadowsL`, `shadowsD`, `fonts`, `misc`, `params`, `meta`) with filters (`snake`, `kebab`, `camel`, `pascal`, `constant`, `hex`, `nohash`, `argb`, `rgb`, `rgbspace`, `oklch`, `swiftcolor`, `num`, `jstr`). Syntax is in the header of `scripts/render.py`. The Python and JS engines render every format identically (`tests/parity.test.mjs` fails otherwise).

## Personality parameters (so two brands do not look the same)
`--density compact|comfortable|touch` (spacing unit and minimum target: 32, 44, 56 px, declared), `--radius sharp|soft|round`, `--scale 1.125|1.25|1.333` (type ratio), `--font "Name"` (placed before the system stack), `--strict` (sunlight). Record the choice and the reason in `design-system/MASTER.md`.

## What the formats do not do
They do not ship fonts, icons, logos or illustrations; they do not know your component library's every slot; dark values come from one formula, not from a designer's eye. Treat the output as a correct, accessible starting theme and review it in the real product.
