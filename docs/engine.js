/* Port of skills/themeable-dashboard-ui/scripts/theme.py and render.py. Keep them in step: tests/parity.test.mjs compares every format. */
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
  var MOTION = { 'motion-fast': '120ms', 'motion-base': '200ms', 'motion-slow': '320ms', 'ease-standard': 'cubic-bezier(0.2, 0, 0, 1)' };

  function build(brand, opt) {
    opt = opt || {}; var T = opt.strict ? 7 : 4.5, U = opt.strict ? 4.5 : 3;
    var bo = toOklch(brand), bc = bo[1], bh = bo[2], nh = bh, nc = bc < 0.02 ? 0 : 0.008;
    var defs = { critical: opt.critical || fromOklch(0.55, 0.19, 27), alert: opt.alert || fromOklch(0.75, 0.15, 75), resolved: opt.resolved || fromOklch(0.62, 0.15, 150), info: fromOklch(0.55, 0.15, 250) };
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
      t.focus = fit(brand, raised, U)[0];
      Object.keys(defs).forEach(function (n) {
        t[n + '-fill'] = fitFill(defs[n], raised, U, T);
        t['on-' + n] = bestOn(t[n + '-fill']);
        t[n + '-text'] = fit(defs[n], raised, T)[0];
      });
      modes[mode] = t;
      function chk(name, fg, bg, need) { var r = contrast(fg, bg); checks.push({ mode: mode, pair: name, ratio: Math.round(r * 100) / 100, need: need, pass: r >= need }); }
      chk('text on base', t.text, base, T); chk('text on raised', t.text, raised, T); chk('muted on raised', t['text-muted'], raised, T);
      chk('control border on raised (1.4.11)', t['border-control'], raised, U); chk('brand fill on raised (1.4.11)', t['brand-fill'], raised, U);
      chk('on-brand text on brand fill', t['on-brand'], t['brand-fill'], T); chk('brand text on raised', t['brand-text'], raised, T);
      chk('focus ring on raised (2.4.13 / 1.4.11)', t.focus, raised, U);
      Object.keys(defs).forEach(function (n) {
        chk(n + ' text on raised', t[n + '-text'], raised, T); chk(n + ' fill on raised (1.4.11)', t[n + '-fill'], raised, U);
        chk('on-' + n + ' text on ' + n + ' fill', t['on-' + n], t[n + '-fill'], T);
      });
    });
    return { modes: modes, checks: checks };
  }

  /* ---- non-colour tokens (declared starting values) ---- */
  var DENSITY = { compact: { unit: 3, target: 32 }, comfortable: { unit: 4, target: 44 }, touch: { unit: 4, target: 56 } };
  var RADIUS = { sharp: [0, 2, 4, 8], soft: [4, 8, 12, 20], round: [8, 16, 24, 32] };
  var SANS = 'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif';
  var MONO = 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
  var TYPE_STEPS = [[-2, 'xs'], [-1, 'sm'], [0, 'base'], [1, 'lg'], [2, 'xl'], [3, '2xl'], [4, '3xl'], [5, '4xl'], [6, '5xl']];
  var SPACE_PX = [4, 8, 12, 16, 24, 32, 48, 64, 96, 128];
  function r2(x) { return Math.floor(x * 100 + 0.5) / 100; }
  function numfmt(x, d) {
    d = d === undefined ? 4 : d; var s = Number(x).toFixed(d);
    if (s.indexOf('.') >= 0) s = s.replace(/0+$/, '').replace(/\.$/, '');
    return (s === '-0' || s === '') ? '0' : s;
  }
  function system(o) {
    o = o || {}; var base = o.base === undefined ? 16 : o.base, scale = o.scale === undefined ? 1.25 : o.scale, density = o.density || 'comfortable', radius = o.radius || 'soft';
    var d = DENSITY[density], ty = [], sp = [], rd = [];
    TYPE_STEPS.forEach(function (s) {
      var n = s[0], px = r2(base * Math.pow(scale, n)), lh = n <= 1 ? 1.5 : (n === 2 ? 1.4 : 1.25);
      ty.push({ k: 'text-' + s[1], v: numfmt(px) + 'px', px: px, rem: r2(px / 16), lh: lh, lhpx: r2(px * lh) });
    });
    SPACE_PX.forEach(function (p, i) { var px = r2(p * d.unit / 4); sp.push({ k: 'space-' + (i + 1), v: numfmt(px) + 'px', px: px }); });
    ['sm', 'md', 'lg', 'xl'].forEach(function (n, i) { var px = RADIUS[radius][i]; rd.push({ k: 'radius-' + n, v: px + 'px', px: px }); });
    rd.push({ k: 'radius-full', v: '9999px', px: 9999 });
    var shadows = {
      light: [{ k: 'shadow-sm', v: '0 1px 2px rgba(0, 0, 0, 0.08)' }, { k: 'shadow-md', v: '0 4px 12px rgba(0, 0, 0, 0.10)' }, { k: 'shadow-lg', v: '0 12px 32px rgba(0, 0, 0, 0.14)' }],
      dark: [{ k: 'shadow-sm', v: '0 1px 2px rgba(0, 0, 0, 0.50)' }, { k: 'shadow-md', v: '0 4px 12px rgba(0, 0, 0, 0.55)' }, { k: 'shadow-lg', v: '0 12px 32px rgba(0, 0, 0, 0.60)' }]
    };
    var z = [['dropdown', 1000], ['sticky', 1100], ['overlay', 1200], ['modal', 1300], ['toast', 1400]].map(function (a) { return { k: 'z-' + a[0], v: String(a[1]) }; });
    var bp = [['sm', 640], ['md', 768], ['lg', 1024], ['xl', 1280]].map(function (a) { return { k: 'bp-' + a[0], v: a[1] + 'px', px: a[1] }; });
    var fonts = [{ k: 'font-sans', v: o.fontSans ? o.fontSans + ', ' + SANS : SANS }, { k: 'font-mono', v: o.fontMono ? o.fontMono + ', ' + MONO : MONO }];
    var misc = [{ k: 'target-min', v: d.target + 'px', px: d.target }, { k: 'target-pointer-min', v: '24px', px: 24 }, { k: 'focus-ring-width', v: '3px', px: 3 },
      { k: 'focus-ring-offset', v: '2px', px: 2 }, { k: 'border-width', v: '1px', px: 1 }, { k: 'border-width-strong', v: '2px', px: 2 }];
    return { type: ty, space: sp, radius: rd, shadows: shadows, z: z, breakpoints: bp, fonts: fonts, misc: misc, params: { base: base, scale: scale, density: density, radius_style: radius } };
  }
  function kv(obj) { return Object.keys(obj).map(function (k) { return { k: k, v: obj[k] }; }); }
  function context(modes, sysd, meta) {
    sysd = sysd || system();
    var mlist = ['light', 'dark'].map(function (m) {
      return { name: m, Name: m.charAt(0).toUpperCase() + m.slice(1), colors: kv(modes[m]), c: modes[m], shadows: sysd.shadows[m] };
    });
    var m2 = { brand: '', strict: false, profile: 'standard' }; Object.keys(meta || {}).forEach(function (k) { m2[k] = meta[k]; });
    return {
      modes: mlist, light: mlist[0].colors, dark: mlist[1].colors, L: modes.light, D: modes.dark, shadowsL: sysd.shadows.light, shadowsD: sysd.shadows.dark,
      cat: CATEGORICAL.map(function (c, i) { return { k: 'cat-' + (i + 1), v: c, i: i + 1 }; }), motion: kv(MOTION),
      type: sysd.type, space: sysd.space, radius: sysd.radius, z: sysd.z, breakpoints: sysd.breakpoints, fonts: sysd.fonts, misc: sysd.misc, params: sysd.params, meta: m2
    };
  }

  /* ---- template engine: same syntax and filters as render.py ---- */
  function words(k) { return String(k).split(/[-_\s]+/).filter(function (p) { return p; }); }
  function capw(p) { return p.charAt(0).toUpperCase() + p.slice(1); }
  function hexrgb(h) { h = String(h).replace('#', ''); return [0, 2, 4].map(function (i) { return parseInt(h.slice(i, i + 2), 16); }); }
  var FILTERS = {
    snake: function (v) { return words(v).map(function (w) { return w.toLowerCase(); }).join('_'); },
    kebab: function (v) { return words(v).map(function (w) { return w.toLowerCase(); }).join('-'); },
    camel: function (v) { return words(v).map(function (w, i) { return i === 0 ? w.toLowerCase() : capw(w.toLowerCase()); }).join(''); },
    pascal: function (v) { return words(v).map(function (w) { return capw(w.toLowerCase()); }).join(''); },
    constant: function (v) { return words(v).map(function (w) { return w.toUpperCase(); }).join('_'); },
    upper: function (v) { return String(v).toUpperCase(); },
    lower: function (v) { return String(v).toLowerCase(); },
    cap: function (v) { return capw(String(v)); },
    hex: function (v) { return String(v).toUpperCase(); },
    lowhex: function (v) { return String(v).toLowerCase(); },
    nohash: function (v) { return String(v).replace(/^#+/, '').toUpperCase(); },
    rgb: function (v) { return hexrgb(v).join(', '); },
    rgbspace: function (v) { return hexrgb(v).join(' '); },
    argb: function (v) { return '0xFF' + String(v).replace(/^#+/, '').toUpperCase(); },
    swiftcolor: function (v) { var c = hexrgb(v); return 'Color(red: ' + c[0] + '.0/255, green: ' + c[1] + '.0/255, blue: ' + c[2] + '.0/255)'; },
    uicolor: function (v) { var c = hexrgb(v); return 'UIColor(red: ' + c[0] + '.0/255, green: ' + c[1] + '.0/255, blue: ' + c[2] + '.0/255, alpha: 1)'; },
    oklch: function (v) { var o = toOklch(v); return 'oklch(' + numfmt(o[0], 3) + ' ' + numfmt(o[1], 3) + ' ' + numfmt(o[2], 1) + ')'; },
    num: function (v) { return numfmt(String(v).replace(/[^0-9.\-]/g, '') || 0); },
    jstr: function (v) { return JSON.stringify(String(v)); }
  };
  function parseTpl(tpl) {
    var re = /\{\{([\s\S]*?)\}\}/g, root = [], cur = root, stack = [], pos = 0, m;
    while ((m = re.exec(tpl)) !== null) {
      if (m.index > pos) cur.push(['t', tpl.slice(pos, m.index)]);
      pos = re.lastIndex;
      var tag = m[1].trim(), node;
      if (tag.indexOf('#each') === 0) {
        var mm = /^#each\s+([\w.@-]+)(?:\s+as\s+(\w+))?(?:\s+sep="([^"]*)")?$/.exec(tag);
        if (!mm) throw new Error('bad each: ' + tag);
        node = ['each', mm[1], mm[2] || 'it', (mm[3] || '').split('\\n').join('\n'), []];
        cur.push(node); stack.push([cur, node]); cur = node[4];
      } else if (tag.indexOf('#if') === 0) {
        node = ['if', tag.slice(3).trim(), [], []];
        cur.push(node); stack.push([cur, node]); cur = node[2];
      } else if (tag === 'else') {
        cur = stack[stack.length - 1][1][3];
      } else if (tag === '/each' || tag === '/if') {
        cur = stack.pop()[0];
      } else {
        var parts = tag.split('|').map(function (p) { return p.trim(); });
        cur.push(['v', parts[0], parts.slice(1)]);
      }
    }
    if (pos < tpl.length) cur.push(['t', tpl.slice(pos)]);
    if (stack.length) throw new Error('unclosed block');
    return root;
  }
  function lookup(path, scopes) {
    var parts = path.split('.');
    for (var i = scopes.length - 1; i >= 0; i--) {
      var sc = scopes[i];
      if (Object.prototype.hasOwnProperty.call(sc, parts[0])) {
        var v = sc[parts[0]];
        for (var j = 1; j < parts.length; j++) {
          var p = parts[j];
          if (Array.isArray(v) && /^\d+$/.test(p) && +p < v.length) v = v[+p];
          else if (v && typeof v === 'object' && !Array.isArray(v) && Object.prototype.hasOwnProperty.call(v, p)) v = v[p];
          else return null;
        }
        return v;
      }
    }
    return null;
  }
  function truthy(v) { if (typeof v === 'string') return v !== ''; if (Array.isArray(v)) return v.length > 0; return !!v; }
  function emit(nodes, scopes, out) {
    nodes.forEach(function (n) {
      if (n[0] === 't') out.push(n[1]);
      else if (n[0] === 'v') {
        var v = lookup(n[1], scopes);
        if (v === null || v === undefined) throw new Error('template value not found: ' + n[1]);
        n[2].forEach(function (f) { if (!FILTERS[f]) throw new Error('unknown filter: ' + f); v = FILTERS[f](v); });
        out.push(typeof v === 'string' ? v : (typeof v === 'number' ? numfmt(v) : String(v)));
      } else if (n[0] === 'each') {
        var seq = lookup(n[1], scopes) || [], parts = [];
        seq.forEach(function (item, i) {
          var sc = {}; sc[n[2]] = item; sc['@i'] = i; sc['@n'] = i + 1;
          var buf = []; emit(n[4], scopes.concat([sc]), buf); parts.push(buf.join(''));
        });
        out.push(parts.join(n[3]));
      } else if (n[0] === 'if') {
        emit(truthy(lookup(n[1], scopes)) ? n[2] : n[3], scopes, out);
      }
    });
  }
  function render(tpl, ctx) {
    var sc = {}; Object.keys(ctx).forEach(function (k) { sc[k] = ctx[k]; }); sc.ob = '{'; sc.cb = '}';
    var out = []; emit(parseTpl(tpl), [sc], out); return out.join('');
  }
  function parseFormat(text) {
    text = text.split('\r\n').join('\n'); var i = text.indexOf('\n---\n'), head = text.slice(0, i), body = text.slice(i + 5), meta = {};
    head.split('\n').forEach(function (line) { if (line.indexOf('---') !== 0 && line.indexOf(':') > 0) { var j = line.indexOf(':'); meta[line.slice(0, j).trim()] = line.slice(j + 1).trim(); } });
    meta.body = body; return meta;
  }
  var FORMATS = {};
  function setFormats(obj) { FORMATS = obj; }
  function loadFormatsNode(dir) {
    var fs = require('fs'), path = require('path'), o = {};
    fs.readdirSync(dir).filter(function (n) { return /\.tpl$/.test(n); }).sort().forEach(function (n) { var f = parseFormat(fs.readFileSync(path.join(dir, n), 'utf8')); o[f.id] = f; });
    FORMATS = o; return o;
  }
  function exportFormat(id, modes, sysd, meta) { if (!FORMATS[id]) throw new Error('unknown format ' + id); return render(FORMATS[id].body, context(modes, sysd, meta)); }
  function formats() { return FORMATS; }
  var api = {
    build: build, system: system, context: context, render: render, exportFormat: exportFormat, setFormats: setFormats, formats: formats, parseFormat: parseFormat,
    loadFormatsNode: loadFormatsNode, contrast: contrast, CATEGORICAL: CATEGORICAL, MOTION: MOTION, DENSITY: DENSITY, RADIUS: RADIUS, numfmt: numfmt
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.ThemeEngine = api;
})(typeof window !== 'undefined' ? window : globalThis);
