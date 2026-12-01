---
id: echarts
label: Apache ECharts theme (light and dark)
stack: charts
file: echarts-theme.json
verified: parsed
note: Register with echarts.registerTheme('themeable-light', theme.light). Property names follow the ECharts theme format as known to the author; NOT VERIFIED against your version.
---
{
{{#each modes as m sep=",\n"}}  "{{m.name}}": {
    "color": [{{#each cat as c sep=", "}}"{{c.v|hex}}"{{/each}}],
    "backgroundColor": "{{m.c.base|hex}}",
    "textStyle": { "color": "{{m.c.text|hex}}", "fontFamily": {{fonts.0.v|jstr}} },
    "title": { "textStyle": { "color": "{{m.c.text|hex}}" } },
    "legend": { "textStyle": { "color": "{{m.c.text|hex}}" } },
    "categoryAxis": { "axisLine": { "lineStyle": { "color": "{{m.c.border-control|hex}}" } }, "axisLabel": { "color": "{{m.c.text-muted|hex}}" }, "splitLine": { "lineStyle": { "color": "{{m.c.line|hex}}" } } },
    "valueAxis": { "axisLine": { "lineStyle": { "color": "{{m.c.border-control|hex}}" } }, "axisLabel": { "color": "{{m.c.text-muted|hex}}" }, "splitLine": { "lineStyle": { "color": "{{m.c.line|hex}}" } } }
  }{{/each}}
}
