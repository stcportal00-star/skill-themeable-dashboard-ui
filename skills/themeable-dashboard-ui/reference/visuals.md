# Visuals: charts, maps, diagrams, tables, icons, illustration

Evidence tags: A primary page read; B search summary; C secondary; NOT VERIFIED. Chart-type selection and uncertainty guidance were NOT RESEARCHED online: the rules below are standard practice stated as practice, not as sourced facts. If the `dataviz` skill is available, use it for chart construction.

## Pick the visual from the reader's task
| Task | Usually | Avoid |
|---|---|---|
| Exact values / lookup | table with aligned numbers | chart of a few numbers |
| Compare categories | sorted bars from a zero baseline | pie with many slices, 3D |
| Change over time | line (few series) or small multiples | truncated axes that exaggerate |
| Part of a whole | stacked bar or labelled single bar | many-slice pie |
| Relationship | scatter with labelled outliers | dual axes that imply false links |
| Distribution | histogram / dot plot / box plot | average alone |
| Location | map, only if place matters | map as decoration |
| Process / flow | simple diagram with labelled steps | dense hairball diagram |
| Status now | big number + state word + icon + age | colour-only dots |

## Honest charts
- Bar charts start at zero. State units, period, source and "as of" date. Show uncertainty or ranges when estimates are uncertain. Show MISSING as MISSING (a gap or a labelled blank), never zero.
- Do not interpolate silently; mark estimates and projections visibly.
- Limit series to 5-6 (UK ONS recommends 5 or fewer: B); direct-label instead of a legend where possible.

## Accessible charts (WCAG 1.1.1, 1.4.1, 1.4.11)
- Give a text summary of the main message (not only a description of chart type) and an equivalent data table; a table does not replace the summary. Sources: https://accessibility.blog.gov.uk/2023/04/13/text-descriptions-for-data-visualisations/ and https://www.washington.edu/accesstech/dataviz (B).
- Never colour alone: add patterns, shapes or direct labels. Marks and UI parts need 3:1 against their background (4.5:1 in `--strict`).
- Okabe-Ito categorical set (in `theme.py`): yellow and sky blue are weak on white, so label them; not tested in dark mode here (B/C): https://siegal.bio.nyu.edu/color-palette/
- Canvas/WebGL charts need an accessible fallback (table or text). Check in greyscale and under forced-colors (series must stay distinguishable by pattern/label).

## Maps
- Normalise counts to rates, densities or proportions before shading areas (choropleth); use proportional symbols if you cannot normalise. Small-area rates are unstable: say so or aggregate. Source: https://data.europa.eu/apps/data-visualisation-guide/normalising-data-for-mapping (B).
- No exact addresses or person-level points unless the role may read them; see Privacy in SKILL.md. Bundle the basemap for offline use; no external tile host in the critical path.
- Humanitarian references: UNHCR https://dataviz.unhcr.org/ , OCHA Graphics Stylebook https://reliefweb.int/report/world/ocha-graphics-stylebook , FEWS NET https://help.fews.net/brand/data-visualization-colors (B; OCHA's own accessibility rules NOT VERIFIED).

## Icons and illustration
- Icon + word for every state; icons never carry meaning alone. Consistent stroke and size set. Decorative images get empty alt; informative ones get a real description.
- Illustration and photos: no real people from a case; synthetic or licensed images only; check cultural fit and dignity of depiction.
