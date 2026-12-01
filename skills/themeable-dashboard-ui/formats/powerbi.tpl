---
id: powerbi
label: Power BI report theme (JSON)
stack: bi
file: powerbi-theme.json
verified: parsed
note: Light theme with a colour-blind-safe data palette. Key names (name, dataColors, background, foreground, tableAccent, good, neutral, bad, minimum, center, maximum) are from the author's knowledge of the Power BI theme file; NOT VERIFIED against the current schema. Import via View > Themes > Browse for themes, then check the visuals. For a dark report, regenerate with the dark colours swapped in by hand.
---
{
  "name": "Themeable ({{meta.profile}})",
  "dataColors": [{{#each cat as c sep=", "}}"{{c.v|hex}}"{{/each}}, "{{L.brand-fill|hex}}"],
  "background": "{{L.base|hex}}",
  "foreground": "{{L.text|hex}}",
  "tableAccent": "{{L.brand-fill|hex}}",
  "good": "{{L.resolved-fill|hex}}",
  "neutral": "{{L.alert-fill|hex}}",
  "bad": "{{L.critical-fill|hex}}",
  "minimum": "{{L.critical-fill|hex}}",
  "center": "{{L.raised|hex}}",
  "maximum": "{{L.brand-fill|hex}}"
}
