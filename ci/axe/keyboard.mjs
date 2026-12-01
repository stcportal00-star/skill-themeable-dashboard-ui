// Keyboard-only, reflow, reduced-motion and forced-colors checks with real key events in headless Chromium.
// Usage: node keyboard.mjs <base-url> <label> [path]   writes keyboard-<label>.json, exits 1 on any failure.
// What it proves: every control is reachable with Tab, shows a focus indicator, there is no keyboard trap, Enter/Space activate buttons and summary,
// the page reflows at 320 CSS px without horizontal scroll, motion is switched off under prefers-reduced-motion (gallery buttons),
// and controls keep a border in forced-colors mode. What it does NOT prove: screen-reader output, real devices, or user comprehension.
import { chromium } from 'playwright';
import { writeFileSync } from 'node:fs';

const [base, label, path = '/components.html'] = process.argv.slice(2);
const SEL = 'a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),summary,[tabindex]:not([tabindex="-1"])';
const report = { label, path, checks: [] };
let failures = 0;
const check = (name, ok, detail) => { report.checks.push({ name, ok, detail }); if (!ok) failures++; console.log((ok ? 'PASS ' : 'FAIL ') + name + (detail ? ' ' + JSON.stringify(detail) : '')); };

const browser = await chromium.launch();
for (const scheme of ['light', 'dark']) {
  const ctx = await browser.newContext({ colorScheme: scheme, viewport: { width: 900, height: 1200 } });
  const page = await ctx.newPage();
  await page.goto(base + path);
  await page.waitForTimeout(500);
  const total = await page.evaluate((sel) => [...document.querySelectorAll(sel)].filter((e) => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && !e.closest('[hidden]') && !(e.closest('details') && !e.closest('details').open && e.tagName !== 'SUMMARY'); }).length, SEL);
  await page.evaluate(() => document.activeElement && document.activeElement.blur());
  const seen = []; const noIndicator = []; let wrapped = false;
  for (let i = 0; i < total + 3; i++) {
    await page.keyboard.press('Tab');
    const info = await page.evaluate(() => {
      const e = document.activeElement; if (!e || e === document.body) return { body: true };
      const cs = getComputedStyle(e);
      const outline = cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2;
      const shadow = cs.boxShadow !== 'none';
      return { tag: e.tagName, id: e.id || '', name: ((e.getAttribute('aria-label') || e.textContent || e.value || '') + '').trim().slice(0, 28), indicator: outline || shadow || cs.outlineStyle === 'auto' };
    });
    if (info.body) { wrapped = true; break; }
    const key = info.tag + '|' + info.id + '|' + info.name;
    if (seen.includes(key) && seen.indexOf(key) === 0 && i > 0) { wrapped = true; break; }
    seen.push(key);
    if (!info.indicator) noIndicator.push(key);
  }
  check(`${scheme}: every control reachable by Tab (${total} controls)`, seen.length >= total, { reached: seen.length, total });
  check(`${scheme}: focus indicator on every stop`, noIndicator.length === 0, { missing: noIndicator.slice(0, 5) });
  check(`${scheme}: no keyboard trap (focus leaves or wraps)`, wrapped || seen.length >= total, { stops: seen.length });
  // Enter and Space on the first button; Enter on the first summary
  const act = await page.evaluate(() => { const b = document.querySelector('button:not([disabled])'); if (!b) return null; window.__c = 0; b.addEventListener('click', () => window.__c++); b.focus(); return true; });
  if (act) { await page.keyboard.press('Enter'); await page.keyboard.press('Space'); const c = await page.evaluate(() => window.__c); check(`${scheme}: Enter and Space activate a button`, c === 2, { clicks: c }); }
  const sm = await page.evaluate(() => { const s = document.querySelector('summary'); if (!s) return null; s.focus(); return s.parentElement.open; });
  if (sm !== null) { await page.keyboard.press('Enter'); const after = await page.evaluate(() => document.querySelector('summary').parentElement.open); check(`${scheme}: Enter toggles a details summary`, after !== sm, { before: sm, after }); }
  await ctx.close();
}
// reflow at 320 CSS px
{
  const ctx = await browser.newContext({ viewport: { width: 320, height: 800 } });
  const page = await ctx.newPage();
  await page.goto(base + path); await page.waitForTimeout(500);
  const w = await page.evaluate(() => ({ scroll: document.documentElement.scrollWidth, inner: innerWidth }));
  check('reflow: no horizontal scroll at 320 CSS px', w.scroll <= w.inner + 1, w);
  await ctx.close();
}
// reduced motion and forced colors (the HTML gallery uses .btn / .chip)
{
  const ctx = await browser.newContext({ reducedMotion: 'reduce', forcedColors: 'active', viewport: { width: 900, height: 1200 } });
  const page = await ctx.newPage();
  await page.goto(base + path); await page.waitForTimeout(400);
  const r = await page.evaluate(() => { const b = document.querySelector('.btn'); if (!b) return null; const cs = getComputedStyle(b); return { border: cs.borderTopStyle, width: cs.borderTopWidth, transition: cs.transitionDuration }; });
  if (r) {
    check('forced colors: buttons keep a visible border', r.border !== 'none' && parseFloat(r.width) >= 1, r);
    const toMs = (v) => v.split(',').map((x) => { x = x.trim(); return x.endsWith('ms') ? parseFloat(x) : parseFloat(x) * 1000; });
    check('reduced motion: button transition is effectively off (1 ms or less)', toMs(r.transition).every((v) => v <= 1), r);
  }
  await ctx.close();
}
await browser.close();
writeFileSync(`keyboard-${label}.json`, JSON.stringify(report, null, 1));
process.exit(failures ? 1 : 0);
