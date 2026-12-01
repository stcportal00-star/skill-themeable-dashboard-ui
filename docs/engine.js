/* Port of skills/themeable-dashboard-ui/scripts/theme.py. Keep the two in step: tests/parity.test.mjs compares them. */
(function (root) {
  function hexToRgb(h) { h = h.replace('#', ''); if (h.length === 3) h = h.split('').map(function (c) { return c + c; }).join(''); return [0, 2, 4].map(function (i) { return parseInt(h.slice(i, i + 2), 16) / 255; }); }
  function rgbToHex(rgb) { return '#' + rgb.map(function (v) { return ('0' + Math.round(Math.max(0, Math.min(1, v)) * 255).toString(16)).slice(-2).toUpperCase(); }).join(''); }
  function lin(v) { return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }
  function delin(v) { return v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055; }
  function luminance(h) { var c = hexToRgb(h).map(lin); return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; }
  function contrast(a, b) { var x = luminance(a), y = luminance(b); if (x < y) { var t = x; x = y; y = t; } return (x + 0.05) / (y + 0.05); }
  function toOklch(h) {
    var c = hexToRgb(h).map(lin), r = c[0], g = c[1], b = c[2];
    var l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
    var m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
    var s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    var L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s;
    var A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s;
    var B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s;
    return [L, Math.hypot(A, B), ((Math.atan2(B, A) * 180 / Math.PI) % 360 + 360) % 360];
  }
  function rgbOf(L, C, H) {
    var A = C * Math.cos(H * Math.PI / 180), B = C * Math.sin(H * Math.PI / 180);
    var l = Math.pow(L + 0.3963377774 * A + 0.2158037573 * B, 3), m = Math.pow(L - 0.1055613458 * A - 0.0638541728 * B, 3), s = Math.pow(L - 0.0894841775 * A - 1.2914855480 * B, 3);
    return [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s];
  }
  function fromOklch(L, C, H) {
    var rgb;
    for (var i = 0; i < 60; i++) {
      rgb = rgbOf(L, C, H);
      if (rgb.every(function (v) { return v >= -0.0005 && v <= 1.0005; })) break;
      C *= 0.95;
    }
    return rgbToHex(rgb.map(function (v) { return delin(Math.max(0, Math.min(1, v))); }));
  }
  function fit(color, bg, ratio) {
    if (contrast(color, bg) >= ratio) return [color.toUpperCase(), true];
    var o = toOklch(color), L = o[0], C = o[1], H = o[2], step = luminance(bg) > 0.18 ? -0.005 : 0.005;
    for (var i = 0; i < 200; i++) {
      L += step; if (L < 0 || L > 1) break;
      var cand = fromOklch(L, C, H);
      if (contrast(cand, bg) >= ratio) return [cand, true];
    }
    return [color.toUpperCase(), false];
  }
  function fitFill(color, surface, u, t) {
    var c = fit(color, surface, u)[0], o = toOklch(c), L = o[0], step = luminance(surface) > 0.18 ? -0.005 : 0.005;
    for (var i = 0; i < 200; i++) {
      if (Math.max(contrast('#FFFFFF', c), contrast('#000000', c)) >= t) break;
      L += step; if (L < 0 || L > 1) break; c = fromOklch(L, o[1], o[2]);
    }
    return c;
  }
  function bestOn(fill) { var w = contrast('#FFFFFF', fill), k = contrast('#000000', fill); return w >= k ? '#FFFFFF' : '#000000'; }
  var CATEGORICAL = ['#E69F00', '#56B4E9', '#009E73', '#F0E442', '#0072B2', '#D55E00', '#CC79A7'];
  function build(brand, opt) {
    opt = opt || {}; var T = opt.strict ? 7 : 4.5, U = opt.strict ? 4.5 : 3;
    var bo = toOklch(brand), bc = bo[1], bh = bo[2], nh = bh, nc = bc < 0.02 ? 0 : 0.008;
    var defs = { critical: opt.critical || fromOklch(0.55, 0.19, 27), alert: opt.alert || fromOklch(0.75, 0.15, 75), resolved: opt.resolved || fromOklch(0.62, 0.15, 150) };
    var modes = {}, checks = [];
    ['light', 'dark'].forEach(function (mode) {
      var light = mode === 'light', base = light ? '#FFFFFF' : fromOklch(0.19, nc, nh), raised = light ? fromOklch(0.965, nc, nh) : fromOklch(0.24, nc, nh);
      var t = { base: base, raised: raised, text: fit(light ? fromOklch(0.30, nc, nh) : '#FFFFFF', base, 7)[0] };
      t['text-muted'] = fit(fromOklch(light ? 0.50 : 0.75, nc, nh), raised, T)[0];
      t['border-control'] = fit(fromOklch(0.55, nc, nh), raised, U)[0];
      t.line = fromOklch(light ? 0.90 : 0.32, nc, nh);
      t['brand-fill'] = fitFill(brand, raised, U, T);
      t['on-brand'] = bestOn(t['brand-fill']);
      t['brand-text'] = fit(brand, raised, T)[0];
      Object.keys(defs).forEach(function (n) { t[n + '-fill'] = fit(defs[n], raised, U)[0]; t[n + '-text'] = fit(defs[n], raised, T)[0]; });
      modes[mode] = t;
      function chk(name, fg, bg, need) { var r = contrast(fg, bg); checks.push({ mode: mode, pair: name, ratio: Math.round(r * 100) / 100, need: need, pass: r >= need }); }
      chk('text on base', t.text, base, T); chk('text on raised', t.text, raised, T); chk('muted on raised', t['text-muted'], raised, T);
      chk('control border on raised (1.4.11)', t['border-control'], raised, U); chk('brand fill on raised (1.4.11)', t['brand-fill'], raised, U);
      chk('on-brand text on brand fill', t['on-brand'], t['brand-fill'], T); chk('brand text on raised', t['brand-text'], raised, T);
      Object.keys(defs).forEach(function (n) { chk(n + ' text on raised', t[n + '-text'], raised, T); chk(n + ' fill on raised (1.4.11)', t[n + '-fill'], raised, U); });
    });
    return { modes: modes, checks: checks };
  }
  function toCss(modes) {
    function block(sel, t) { return sel + ' {\n' + Object.keys(t).map(function (k) { return '  --' + k + ': ' + t[k] + ';'; }).join('\n') + '\n}\n'; }
    var dark = block('  :root:not([data-theme=light])', modes.dark).split('\n').join('\n  ').replace(/ +$/, '');
    return '/* generated by theme.py; do not hand-edit, change the brand input and regenerate */\n' + block(':root', modes.light) +
      '@media (prefers-color-scheme: dark) {\n' + dark + '}\n' + block(':root[data-theme="dark"]', modes.dark) +
      '\n:root { ' + CATEGORICAL.map(function (c, i) { return '--cat-' + (i + 1) + ': ' + c + ';'; }).join(' ') + ' }\n' +
      ':root { ' + Object.keys(MOTION).map(function (k) { return '--' + k + ': ' + MOTION[k] + ';'; }).join(' ') + ' }\n' +
      '@media (prefers-reduced-motion: reduce) { * { animation-duration: .01ms !important; transition-duration: .01ms !important; } }\n' +
      '@media (forced-colors: active) { * { border-color: CanvasText; } }\n';
  }
  var MOTION = { 'motion-fast': '120ms', 'motion-base': '200ms', 'motion-slow': '320ms', 'ease-standard': 'cubic-bezier(0.2, 0, 0, 1)' };
  function snake(k) { return k.replace(/-/g, '_'); }
  function camel(k, up) { var o = k.split('-').map(function (p) { return p.charAt(0).toUpperCase() + p.slice(1); }).join(''); return up ? o : o.charAt(0).toLowerCase() + o.slice(1); }
  function cap(m) { return m.charAt(0).toUpperCase() + m.slice(1); }
  function rows(modes, f) { var r = []; ['light', 'dark'].forEach(function (m) { Object.keys(modes[m]).forEach(function (k) { r.push(f(k, m, modes[m][k])); }); }); return r; }
  function rgb255(h) { return hexToRgb(h).map(function (v) { return Math.round(v * 255); }); }
  function toAndroid(modes) {
    var r = rows(modes, function (k, m, v) { return '  <color name="' + snake(k) + '_' + m + '">' + v.toUpperCase() + '</color>'; });
    CATEGORICAL.forEach(function (c, i) { r.push('  <color name="cat_' + (i + 1) + '">' + c + '</color>'); });
    return '<?xml version="1.0" encoding="utf-8"?>\n<!-- generated by theme.py -->\n<resources>\n' + r.join('\n') + '\n</resources>\n';
  }
  function toCompose(modes) {
    var r = rows(modes, function (k, m, v) { return '    val ' + camel(k, true) + cap(m) + ' = Color(0xFF' + v.replace('#', '').toUpperCase() + ')'; });
    CATEGORICAL.forEach(function (c, i) { r.push('    val Cat' + (i + 1) + ' = Color(0xFF' + c.replace('#', '') + ')'); });
    return '// generated by theme.py\nimport androidx.compose.ui.graphics.Color\n\nobject ThemeColors {\n' + r.join('\n') + '\n}\n';
  }
  function sw(h) { var c = rgb255(h); return 'Color(red: ' + c[0] + '.0/255, green: ' + c[1] + '.0/255, blue: ' + c[2] + '.0/255)'; }
  function toSwift(modes) {
    var r = rows(modes, function (k, m, v) { return '    static let ' + camel(k) + cap(m) + ' = ' + sw(v); });
    CATEGORICAL.forEach(function (c, i) { r.push('    static let cat' + (i + 1) + ' = ' + sw(c)); });
    return '// generated by theme.py\nimport SwiftUI\n\nextension Color {\n' + r.join('\n') + '\n}\n';
  }
var api = { toAndroid: toAndroid, toCompose: toCompose, toSwift: toSwift, MOTION: MOTION, build: build, toCss: toCss, contrast: contrast, CATEGORICAL: CATEGORICAL };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.ThemeEngine = api;
})(typeof window !== 'undefined' ? window : globalThis);
