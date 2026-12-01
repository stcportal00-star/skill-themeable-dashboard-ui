---
id: vega-lite
label: Vega-Lite / Altair config (light and dark)
stack: charts
file: vega-theme.json
verified: parsed
note: Two config objects, light and dark. Pass one as the config of a spec or as embed options. Property names follow the Vega-Lite config reference as known to the author; NOT VERIFIED against your version.
---
{
{{#each modes as m sep=",\n"}}  "{{m.name}}": {
    "background": "{{m.c.base|hex}}",
    "font": {{fonts.0.v|jstr}},
    "view": { "stroke": "transparent" },
    "title": { "color": "{{m.c.text|hex}}", "fontSize": {{type.3.px}} },
    "axis": { "labelColor": "{{m.c.text-muted|hex}}", "titleColor": "{{m.c.text|hex}}", "gridColor": "{{m.c.line|hex}}", "domainColor": "{{m.c.border-control|hex}}", "tickColor": "{{m.c.border-control|hex}}", "labelFontSize": {{type.1.px}} },
    "legend": { "labelColor": "{{m.c.text|hex}}", "titleColor": "{{m.c.text|hex}}" },
    "range": { "category": [{{#each cat as c sep=", "}}"{{c.v|hex}}"{{/each}}] },
    "mark": { "color": "{{m.c.brand-fill|hex}}" }
  }{{/each}}
}
