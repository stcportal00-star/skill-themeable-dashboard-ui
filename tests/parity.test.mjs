// Python and JS engines must produce the same tokens. Run: node --test tests/
import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const engine = require('../docs/engine.js');
const py = join(import.meta.dirname, '..', 'skills', 'themeable-dashboard-ui', 'scripts', 'theme.py');

for (const brand of ['#0B6E4F', '#C0392B', '#FFD400', '#222222', '#6A1B9A']) {
  test('parity ' + brand, () => {
    const out = mkdtempSync(join(tmpdir(), 'th-'));
    const strict = process.env.STRICT === '1';
    try { execFileSync('python', [py, '--brand', brand, '--out', out].concat(strict ? ['--strict'] : []), { stdio: 'pipe' }); } catch (e) { /* exit 1 on FAIL is allowed */ }
    const pyTokens = JSON.parse(readFileSync(join(out, 'tokens.tokens.json'), 'utf8'));
    const js = engine.build(brand, { strict }).modes;
    const norm = (x) => x.split('\r\n').join('\n');
    assert.equal(norm(readFileSync(join(out, 'colors.xml'), 'utf8')), engine.toAndroid(js), 'android');
    assert.equal(norm(readFileSync(join(out, 'ThemeColors.kt'), 'utf8')), engine.toCompose(js), 'compose');
    assert.equal(norm(readFileSync(join(out, 'ThemeColors.swift'), 'utf8')), engine.toSwift(js), 'swift');
    assert.equal(norm(readFileSync(join(out, 'tokens.css'), 'utf8')), engine.toCss(js), 'css');
    for (const mode of ['light', 'dark']) {
      for (const [k, v] of Object.entries(js[mode])) {
        assert.equal(pyTokens[mode][k].$value.toUpperCase(), v.toUpperCase(), `${mode}.${k}`);
      }
    }
  });
}

test('all pairs pass for varied brands, normal and strict', () => {
  for (const strict of [false, true]) for (const b of ['#0B6E4F', '#FFD400', '#222222', '#6A1B9A', '#00FFFF']) {
    const bad = engine.build(b, { strict }).checks.filter((c) => !c.pass);
    assert.deepEqual(bad, [], b + ' strict=' + strict);
  }
});
