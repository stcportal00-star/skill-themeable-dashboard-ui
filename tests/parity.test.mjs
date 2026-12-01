// Python and JS engines must produce byte-identical output for every format. Run: node --test tests/
import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const engine = require('../docs/engine.js');
const root = join(import.meta.dirname, '..');
const py = join(root, 'skills', 'themeable-dashboard-ui', 'scripts', 'theme.py');
const formats = engine.loadFormatsNode(join(root, 'skills', 'themeable-dashboard-ui', 'formats'));
const norm = (x) => x.split('\r\n').join('\n');

const cases = [
  { brand: '#0B6E4F', args: [], opt: {} },
  { brand: '#C0392B', args: ['--strict'], opt: { strict: true } },
  { brand: '#FFD400', args: ['--density', 'touch', '--radius', 'sharp'], opt: { density: 'touch', radius: 'sharp' } },
  { brand: '#222222', args: ['--density', 'compact', '--scale', '1.125', '--base', '14'], opt: { density: 'compact', scale: 1.125, base: 14 } },
  { brand: '#6A1B9A', args: ['--font', 'Atkinson Hyperlegible', '--radius', 'round', '--strict'], opt: { fontSans: 'Atkinson Hyperlegible', radius: 'round', strict: true } },
];

for (const c of cases) {
  test('every format matches: ' + c.brand + ' ' + c.args.join(' '), () => {
    const out = mkdtempSync(join(tmpdir(), 'th-'));
    try { execFileSync('python', [py, '--brand', c.brand, '--out', out, '--formats', 'all'].concat(c.args), { stdio: 'pipe' }); } catch (e) { /* exit 1 on FAIL is allowed */ }
    const modes = engine.build(c.brand, { strict: !!c.opt.strict }).modes;
    const sysd = engine.system(c.opt);
    const meta = { brand: c.brand.toUpperCase(), strict: !!c.opt.strict, profile: c.opt.strict ? 'sunlight, 7:1' : 'standard, 4.5:1' };
    let n = 0;
    for (const [id, f] of Object.entries(formats)) {
      const file = join(out, f.file);
      assert.ok(existsSync(file), 'python wrote ' + f.file);
      assert.equal(norm(readFileSync(file, 'utf8')), engine.exportFormat(id, modes, sysd, meta), id);
      n++;
    }
    assert.ok(n >= 20, 'at least 20 formats, got ' + n);
  });
}

test('python and JS agree on the list of formats', () => {
  const out = execFileSync('python', [py, '--list-formats'], { encoding: 'utf8' });
  const ids = out.split('\n').filter(Boolean).map((l) => l.split(/\s+/)[0]).sort();
  assert.deepEqual(ids, Object.keys(formats).sort());
});

test('all pairs pass for varied brands, normal and strict', () => {
  for (const strict of [false, true]) for (const b of ['#0B6E4F', '#FFD400', '#222222', '#6A1B9A', '#00FFFF', '#FF0000', '#0000FF']) {
    const bad = engine.build(b, { strict }).checks.filter((c) => !c.pass);
    assert.deepEqual(bad, [], b + ' strict=' + strict);
  }
});

test('JSON formats are valid JSON for every case', () => {
  const modes = engine.build('#0B6E4F').modes;
  for (const [id, f] of Object.entries(formats)) {
    if (!/\.json$/.test(f.file)) continue;
    JSON.parse(engine.exportFormat(id, modes, engine.system(), {}));
  }
});

test('no hard-coded brand or organisation in any format', () => {
  for (const [id, f] of Object.entries(formats)) {
    assert.ok(!/msf|medecins|d7211e/i.test(f.body), id);
  }
});
