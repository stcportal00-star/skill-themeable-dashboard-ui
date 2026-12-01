#!/usr/bin/env python3
"""Tiny template engine + format loader shared (by spec) with docs/engine.js. Stdlib only.

A FORMAT is a text file in ../formats/*.tpl: a header (id, label, stack, file, verified, note) between two '---' lines, then a body.
The body is a template. To support a new language or framework, add a .tpl file: no code needed.

Template syntax (identical in Python and JavaScript, checked by tests/parity.test.mjs):
  {{path}}                      value from the context; dotted paths; inner loop variables win
  {{path|filter|filter}}        filters, see FILTERS
  {{#each path as x sep=", "}}  ...  {{/each}}      loop; {{@n}} is 1-based, {{@i}} 0-based; sep may contain \\n
  {{#if path}} ... {{else}} ... {{/if}}             truthy test (non-empty list, non-empty string, true)
  {{ob}} {{cb}}                 a literal { and }  (for code that needs two braces in a row)
Everything else is copied verbatim, so single braces in CSS, Kotlin, Swift, Dart and JSON need no escaping.
"""
import json
import os
import re

TOKEN = re.compile(r"\{\{(.*?)\}\}", re.S)


def _hexrgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def _numfmt(x, d=4):
    s = ("%." + str(d) + "f") % float(x)
    s = s.rstrip("0").rstrip(".") if "." in s else s
    return "0" if s in ("-0", "") else s


def _words(k):
    return [p for p in re.split(r"[-_\s]+", str(k)) if p]


def _cap(p):
    return p[:1].upper() + p[1:]


def _oklch(h, to_oklch):
    L, C, H = to_oklch(h)
    return "oklch(%s %s %s)" % (_numfmt(L, 3), _numfmt(C, 3), _numfmt(H, 1))


def make_filters(to_oklch):
    return {
        "snake": lambda v: "_".join(w.lower() for w in _words(v)),
        "kebab": lambda v: "-".join(w.lower() for w in _words(v)),
        "camel": lambda v: "".join(w.lower() if i == 0 else _cap(w.lower()) for i, w in enumerate(_words(v))),
        "pascal": lambda v: "".join(_cap(w.lower()) for w in _words(v)),
        "constant": lambda v: "_".join(w.upper() for w in _words(v)),
        "upper": lambda v: str(v).upper(),
        "lower": lambda v: str(v).lower(),
        "cap": lambda v: _cap(str(v)),
        "hex": lambda v: str(v).upper(),
        "lowhex": lambda v: str(v).lower(),
        "nohash": lambda v: str(v).lstrip("#").upper(),
        "rgb": lambda v: ", ".join(str(c) for c in _hexrgb(v)),
        "rgbspace": lambda v: " ".join(str(c) for c in _hexrgb(v)),
        "argb": lambda v: "0xFF" + str(v).lstrip("#").upper(),
        "swiftcolor": lambda v: "Color(red: %d.0/255, green: %d.0/255, blue: %d.0/255)" % tuple(_hexrgb(v)),
        "uicolor": lambda v: "UIColor(red: %d.0/255, green: %d.0/255, blue: %d.0/255, alpha: 1)" % tuple(_hexrgb(v)),
        "oklch": lambda v: _oklch(v, to_oklch),
        "num": lambda v: _numfmt(re.sub(r"[^0-9.\-]", "", str(v)) or 0),
        "jstr": lambda v: json.dumps(str(v), ensure_ascii=False),
    }


def parse(tpl):
    """Template text -> nested node list."""
    root, stack, pos = [], [], 0
    cur = root
    for m in TOKEN.finditer(tpl):
        if m.start() > pos:
            cur.append(("t", tpl[pos:m.start()]))
        pos = m.end()
        tag = m.group(1).strip()
        if tag.startswith("#each"):
            mm = re.match(r'#each\s+([\w.@-]+)(?:\s+as\s+(\w+))?(?:\s+sep="([^"]*)")?$', tag)
            if not mm:
                raise ValueError("bad each: " + tag)
            sep = (mm.group(3) or "").replace(chr(92) + "n", chr(10))  # a backslash-n in sep means newline
            node = ("each", mm.group(1), mm.group(2) or "it", sep, [])
            cur.append(node)
            stack.append((cur, node))
            cur = node[4]
        elif tag.startswith("#if"):
            node = ("if", tag[3:].strip(), [], [])
            cur.append(node)
            stack.append((cur, node))
            cur = node[2]
        elif tag == "else":
            cur = stack[-1][1][3]
        elif tag in ("/each", "/if"):
            cur = stack.pop()[0]
        else:
            parts = [p.strip() for p in tag.split("|")]
            cur.append(("v", parts[0], parts[1:]))
    if pos < len(tpl):
        cur.append(("t", tpl[pos:]))
    if stack:
        raise ValueError("unclosed block")
    return root


def _lookup(path, scopes):
    parts = path.split(".")
    for sc in reversed(scopes):
        if parts[0] in sc:
            v = sc[parts[0]]
            for p in parts[1:]:
                if isinstance(v, dict) and p in v:
                    v = v[p]
                elif isinstance(v, list) and p.isdigit() and int(p) < len(v):
                    v = v[int(p)]
                else:
                    v = None
                    break
            return v
    return None


def _truthy(v):
    return bool(v) if not isinstance(v, str) else v != ""


def _emit(nodes, scopes, filters, out):
    for n in nodes:
        if n[0] == "t":
            out.append(n[1])
        elif n[0] == "v":
            v = _lookup(n[1], scopes)
            if v is None:
                raise KeyError("template value not found: " + n[1])
            for f in n[2]:
                if f not in filters:
                    raise KeyError("unknown filter: " + f)
                v = filters[f](v)
            out.append(v if isinstance(v, str) else _numfmt(v) if isinstance(v, float) else str(v))
        elif n[0] == "each":
            seq = _lookup(n[1], scopes) or []
            parts = []
            for i, item in enumerate(seq):
                buf = []
                _emit(n[4], scopes + [{n[2]: item, "@i": i, "@n": i + 1}], filters, buf)
                parts.append("".join(buf))
            out.append(n[3].join(parts))
        elif n[0] == "if":
            _emit(n[2] if _truthy(_lookup(n[1], scopes)) else n[3], scopes, filters, out)


def render(tpl, ctx, to_oklch):
    scopes = [dict(ctx, ob="{", cb="}")]
    # '@i' / '@n' are written {{@n}}: the lookup key keeps the '@'
    out = []
    _emit(parse(tpl), scopes, make_filters(to_oklch), out)
    return "".join(out)


def load_formats(folder):
    """{id: {id,label,stack,file,verified,note,body}} from *.tpl files."""
    fmts = {}
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".tpl"):
            continue
        text = open(os.path.join(folder, name), encoding="utf8").read().replace("\r\n", "\n")
        head, _, body = text.partition("\n---\n")
        meta = {}
        for line in head.splitlines():
            if ":" in line and not line.startswith("---"):
                k, _, v = line.partition(":")
                meta[k.strip()] = v.strip()
        meta["body"] = body
        fmts[meta["id"]] = meta
    return fmts
