#!/usr/bin/env python3
"""Measure how well a front-end follows the theme contract. Stdlib only, read-only.

  python audit.py src/ --json baseline.json
  python audit.py src/ --json after.json && python audit.py --compare baseline.json after.json

Counts (measured, by text pattern; a heuristic, not a browser test):
  hardcoded_colours   hex/rgb()/hsl()/Color(0x..) values outside generated token files (tokens*, ThemeColors.*, colors.xml are skipped)
  no_reduced_motion   1 if animations/transitions exist but no prefers-reduced-motion rule
  no_forced_colors    1 if no forced-colors rule
  outline_removed     'outline: none/0' occurrences (focus indicator risk)
  tiny_targets        width/height/min-* under 24px on button/a/input rules
  small_text          font-size under 12px
Lower is better. Run in a browser too (axe / Lighthouse): this script cannot see rendered contrast.
"""
import argparse
import json
import os
import re
import sys

EXT = (".css", ".html", ".htm", ".js", ".mjs", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".xml", ".kt", ".swift")
COLOUR = re.compile(r"#[0-9a-fA-F]{3,8}\b|\brgba?\([^)]*\)|\bhsla?\([^)]*\)|Color\(0x[0-9A-Fa-f]{6,8}\)")
SKIP_DIRS = {"node_modules", ".git", "dist", "build", "vendor", "__pycache__"}


def scan(root):
    m = dict(files=0, hardcoded_colours=0, no_reduced_motion=0, no_forced_colors=0, outline_removed=0,
             tiny_targets=0, small_text=0)
    css_all = ""
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in fs:
            if not f.endswith(EXT):
                continue
            try:
                s = open(os.path.join(d, f), encoding="utf8", errors="replace").read()
            except OSError:
                continue
            m["files"] += 1
            if f.startswith(("tokens", "ThemeColors", "colors.xml")):
                continue
            css_all += s
            m["hardcoded_colours"] += len(COLOUR.findall(s))
            m["outline_removed"] += len(re.findall(r"outline\s*:\s*(none|0)\b", s))
            m["small_text"] += sum(1 for v in re.findall(r"font-size\s*:\s*(\d+(?:\.\d+)?)px", s) if float(v) < 12)
            for rule in re.findall(r"(?:button|\ba\b|input|\.btn)[^{]*\{([^}]*)\}", s):
                for v in re.findall(r"(?:min-)?(?:width|height)\s*:\s*(\d+(?:\.\d+)?)px", rule):
                    if float(v) < 24:
                        m["tiny_targets"] += 1
    uses_motion = re.search(r"\banimation\s*:|\btransition\s*:|@keyframes", css_all)
    m["no_reduced_motion"] = int(bool(uses_motion) and "prefers-reduced-motion" not in css_all)
    m["no_forced_colors"] = int("forced-colors" not in css_all)
    return m


def compare(b, a):
    worse = 0
    for k in ("hardcoded_colours", "no_reduced_motion", "no_forced_colors", "outline_removed", "tiny_targets", "small_text"):
        d = a[k] - b[k]
        worse += d > 0
        print("%-20s before %-5s after %-5s %s" % (k, b[k], a[k], "better" if d < 0 else "worse" if d > 0 else "same"))
    return 1 if worse else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", nargs="?")
    ap.add_argument("--json")
    ap.add_argument("--compare", nargs=2, metavar=("BEFORE", "AFTER"))
    a = ap.parse_args(argv)
    if a.compare:
        return compare(*(json.load(open(p, encoding="utf8")) for p in a.compare))
    if not a.path:
        ap.error("path required")
    m = scan(a.path)
    print(json.dumps(m))
    if a.json:
        json.dump(m, open(a.json, "w", encoding="utf8"), indent=1)
    if m["files"] == 0:
        print("MISSING: no front-end files found under", a.path)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
