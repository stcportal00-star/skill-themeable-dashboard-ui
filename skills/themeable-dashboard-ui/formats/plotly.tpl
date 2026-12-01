---
id: plotly
label: Plotly template (Python and JavaScript, light and dark)
stack: charts
file: plotly-template.json
verified: parsed
note: A layout template per mode. In Python use pio.templates["themeable"] = go.layout.Template(layout=...), in JS pass layout. Property names follow Plotly layout as known to the author; NOT VERIFIED against your version.
---
{
{{#each modes as m sep=",\n"}}  "{{m.name}}": {
    "layout": {
      "paper_bgcolor": "{{m.c.base|hex}}",
      "plot_bgcolor": "{{m.c.base|hex}}",
      "font": { "family": {{fonts.0.v|jstr}}, "color": "{{m.c.text|hex}}", "size": {{type.1.px}} },
      "colorway": [{{#each cat as c sep=", "}}"{{c.v|hex}}"{{/each}}],
      "xaxis": { "gridcolor": "{{m.c.line|hex}}", "linecolor": "{{m.c.border-control|hex}}", "zerolinecolor": "{{m.c.border-control|hex}}" },
      "yaxis": { "gridcolor": "{{m.c.line|hex}}", "linecolor": "{{m.c.border-control|hex}}", "zerolinecolor": "{{m.c.border-control|hex}}" }
    }
  }{{/each}}
}
