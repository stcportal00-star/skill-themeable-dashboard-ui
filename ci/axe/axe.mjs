// Runs axe-core (WCAG 2.0/2.1/2.2 A and AA tags plus best practices) on the generated HTML gallery in light and dark.
// Usage: node axe.mjs <base-url> <label>   writes report-<label>.json, exits 1 on any serious or critical violation.
import { chromium } from 'playwright';
import AxeBuilder from '@axe-core/playwright';
import { writeFileSync } from 'node:fs';

const [base, label] = process.argv.slice(2);
const browser = await chromium.launch();
const report = { label, runs: [] };
let blocking = 0;
for (const scheme of ['light', 'dark']) {
  const ctx = await browser.newContext({ colorScheme: scheme, viewport: { width: 900, height: 1200 } });
  const page = await ctx.newPage();
  await page.goto(base + '/components.html');
  await page.waitForTimeout(400);
  const res = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice']).analyze();
  const v = res.violations.map((x) => ({ id: x.id, impact: x.impact, help: x.help, nodes: x.nodes.length }));
  blocking += v.filter((x) => x.impact === 'serious' || x.impact === 'critical').length;
  report.runs.push({ scheme, passes: res.passes.length, violations: v, incomplete: res.incomplete.map((x) => ({ id: x.id, nodes: x.nodes.length })) });
  console.log(label, scheme, 'passes', res.passes.length, 'violations', JSON.stringify(v));
  await ctx.close();
}
await browser.close();
writeFileSync(`report-${label}.json`, JSON.stringify(report, null, 1));
process.exit(blocking ? 1 : 0);
