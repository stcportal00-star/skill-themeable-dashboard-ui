#!/usr/bin/env python3
"""Derive an accessible light + dark theme from the user's own brand colours. Stdlib only.

  python theme.py --brand "#0b6e4f" --out theme/            # tokens.css, tokens.tokens.json, colors.xml, ThemeColors.kt, ThemeColors.swift
  python theme.py --brand "#0b6e4f" --critical "#c1121f" --check

Every text/UI colour is fitted (in OKLCH lightness, hue and chroma kept) until it meets WCAG 2.2:
text 4.5:1, UI components and chart marks 3:1. Pairs that cannot be met are reported FAIL and
the exit code is 1. Contrast uses the WCAG 2.2 ratio (normative today); APCA is not used.
Neutral default: no organisation's brand is built in.
"""
import argparse
import json
import math
import os
import sys


def hex_to_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#" + "".join("%02X" % round(max(0, min(1, v)) * 255) for v in rgb)


def lin(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def delin(v):
    return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def luminance(h):
    r, g, b = (lin(v) for v in hex_to_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    x, y = sorted((luminance(a), luminance(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def to_oklch(h):
    r, g, b = (lin(v) for v in hex_to_rgb(h))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360


def from_oklch(L, C, H):
    """Return hex; reduce chroma until inside sRGB."""
    for _ in range(60):
        A, B = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
        l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
        m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
        s = (L - 0.0894841775 * A - 1.2914855480 * B) ** 3
        rgb = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
               -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
               -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
        if all(-0.0005 <= v <= 1.0005 for v in rgb):
            return rgb_to_hex(tuple(delin(max(0, min(1, v))) for v in rgb))
        C *= 0.95
    return rgb_to_hex(tuple(delin(max(0, min(1, v))) for v in rgb))


def fit(color, bg, ratio):
    """Move OKLCH lightness of `color` away from `bg` until contrast >= ratio. Returns (hex, ok)."""
    if contrast(color, bg) >= ratio:
        return color.upper(), True
    L, C, H = to_oklch(color)
    step = -0.005 if luminance(bg) > 0.18 else 0.005
    for _ in range(200):
        L += step
        if L < 0 or L > 1:
            break
        cand = from_oklch(L, C, H)
        if contrast(cand, bg) >= ratio:
            return cand, True
    return color.upper(), False


def best_on(fill, ratio=4.5):
    """Pick black or white text for a filled surface; (hex, ok)."""
    w, k = contrast("#FFFFFF", fill), contrast("#000000", fill)
    return ("#FFFFFF", w >= ratio) if w >= k else ("#000000", k >= ratio)


def fit_fill(color, surface, u, t):
    """Brand fill: >= u against the surface AND readable text (>= t) on top of it. Returns hex."""
    c = fit(color, surface, u)[0]
    L, C, H = to_oklch(c)
    step = -0.005 if luminance(surface) > 0.18 else 0.005
    for _ in range(200):
        if best_on(c, t)[1]:
            break
        L += step
        if L < 0 or L > 1:
            break
        c = from_oklch(L, C, H)
    return c


def build(brand, critical=None, alert=None, ok=None, neutral_hue=None, strict=False):
    """strict=True is the sunlight / high-contrast profile: text 7:1, UI parts and chart marks 4.5:1."""
    T, U = (7, 4.5) if strict else (4.5, 3)
    bl, bc, bh = to_oklch(brand)
    nh = bh if neutral_hue is None else neutral_hue
    nc = 0.0 if neutral_hue is None and bc < 0.02 else 0.008
    defaults = {"critical": critical or from_oklch(0.55, 0.19, 27), "alert": alert or from_oklch(0.75, 0.15, 75),
                "resolved": ok or from_oklch(0.62, 0.15, 150)}
    modes, checks = {}, []

    def chk(mode, name, fg, bg, need):
        r = contrast(fg, bg)
        checks.append({"mode": mode, "pair": name, "ratio": round(r, 2), "need": need, "pass": r >= need})

    for mode in ("light", "dark"):
        base = "#FFFFFF" if mode == "light" else from_oklch(0.19, nc, nh)
        raised = from_oklch(0.965, nc, nh) if mode == "light" else from_oklch(0.24, nc, nh)
        text = from_oklch(0.30, nc, nh) if mode == "light" else "#FFFFFF"
        t = {"base": base, "raised": raised, "text": fit(text, base, 7)[0]}
        t["text-muted"] = fit(from_oklch(0.50 if mode == "light" else 0.75, nc, nh), raised, T)[0]
        t["border-control"] = fit(from_oklch(0.55, nc, nh), raised, U)[0]
        t["line"] = from_oklch(0.90 if mode == "light" else 0.32, nc, nh)  # decorative only
        t["brand-fill"] = fit_fill(brand, raised, U, T)
        t["on-brand"] = best_on(t["brand-fill"], T)[0]
        t["brand-text"] = fit(brand, raised, T)[0]
        for name, col in defaults.items():
            t[name + "-fill"] = fit(col, raised, U)[0]
            t[name + "-text"] = fit(col, raised, T)[0]
        modes[mode] = t
        chk(mode, "text on base", t["text"], base, T)
        chk(mode, "text on raised", t["text"], raised, T)
        chk(mode, "muted on raised", t["text-muted"], raised, T)
        chk(mode, "control border on raised (1.4.11)", t["border-control"], raised, U)
        chk(mode, "brand fill on raised (1.4.11)", t["brand-fill"], raised, U)
        chk(mode, "on-brand text on brand fill", t["on-brand"], t["brand-fill"], T)
        chk(mode, "brand text on raised", t["brand-text"], raised, T)
        for name in defaults:
            chk(mode, name + " text on raised", t[name + "-text"], raised, T)
            chk(mode, name + " fill on raised (1.4.11)", t[name + "-fill"], raised, U)
    return modes, checks


# Okabe-Ito colour-blind-safe categorical set (Wong 2011); sourced via NYU Siegal lab page.
CATEGORICAL = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7"]


def to_css(modes):
    def block(sel, t):
        return "%s {\n%s\n}\n" % (sel, "\n".join("  --%s: %s;" % (k, v) for k, v in t.items()))
    css = ("/* generated by theme.py; do not hand-edit, change the brand input and regenerate */\n"
           + block(":root", modes["light"]) + "@media (prefers-color-scheme: dark) {\n"
           + block("  :root:not([data-theme=light])", modes["dark"]).replace("\n", "\n  ").rstrip(" ")
           + "}\n" + block(':root[data-theme="dark"]', modes["dark"])
           + "\n:root { " + " ".join("--cat-%d: %s;" % (i + 1, c) for i, c in enumerate(CATEGORICAL)) + " }\n"
           + ":root { " + " ".join("--%s: %s;" % kv for kv in MOTION.items()) + " }\n"
           + "@media (prefers-reduced-motion: reduce) { * { animation-duration: .01ms !important; transition-duration: .01ms !important; } }\n"
           + "@media (forced-colors: active) { * { border-color: CanvasText; } }\n")
    return css


MOTION = {"motion-fast": "120ms", "motion-base": "200ms", "motion-slow": "320ms",
          "ease-standard": "cubic-bezier(0.2, 0, 0, 1)"}  # declared starting values, not an official scale; tune by testing


def _snake(k):
    return k.replace("-", "_")


def _camel(k, first_upper=False):
    parts = k.split("-")
    out = "".join(p.capitalize() for p in parts)
    return out if first_upper else out[0].lower() + out[1:]


def _rgb255(h):
    return tuple(round(v * 255) for v in hex_to_rgb(h))


def to_android(modes):
    rows = ['  <color name="%s_%s">%s</color>' % (_snake(k), m, v.upper())
            for m in ("light", "dark") for k, v in modes[m].items()]
    rows += ['  <color name="cat_%d">%s</color>' % (i + 1, c) for i, c in enumerate(CATEGORICAL)]
    return ('<?xml version="1.0" encoding="utf-8"?>\n<!-- generated by theme.py -->\n<resources>\n'
            + "\n".join(rows) + "\n</resources>\n")


def to_compose(modes):
    rows = ["    val %s%s = Color(0xFF%s)" % (_camel(k, True), m.capitalize(), v.lstrip("#").upper())
            for m in ("light", "dark") for k, v in modes[m].items()]
    rows += ["    val Cat%d = Color(0xFF%s)" % (i + 1, c.lstrip("#")) for i, c in enumerate(CATEGORICAL)]
    return ("// generated by theme.py\nimport androidx.compose.ui.graphics.Color\n\nobject ThemeColors {\n"
            + "\n".join(rows) + "\n}\n")


def to_swift(modes):
    def c(h):
        r, g, b = _rgb255(h)
        return "Color(red: %d.0/255, green: %d.0/255, blue: %d.0/255)" % (r, g, b)
    rows = ["    static let %s%s = %s" % (_camel(k), m.capitalize(), c(v))
            for m in ("light", "dark") for k, v in modes[m].items()]
    rows += ["    static let cat%d = %s" % (i + 1, c(x)) for i, x in enumerate(CATEGORICAL)]
    return "// generated by theme.py\nimport SwiftUI\n\nextension Color {\n" + "\n".join(rows) + "\n}\n"


def to_dtcg(modes):
    return {"$description": "Design tokens, DTCG-style (Format Module 2025.10 is a Community Group Report, not a W3C Standard; "
                            "colour value shape NOT VERIFIED against the Color module, check before importing).",
            **{mode: {k: {"$type": "color", "$value": v} for k, v in t.items()} for mode, t in modes.items()}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brand", required=True, help="the user's primary brand colour, hex")
    ap.add_argument("--critical")
    ap.add_argument("--alert")
    ap.add_argument("--resolved")
    ap.add_argument("--out", help="folder for tokens.css and tokens.tokens.json")
    ap.add_argument("--strict", action="store_true", help="sunlight / high-contrast profile: text 7:1, UI 4.5:1")
    ap.add_argument("--check", action="store_true", help="print the contrast table")
    a = ap.parse_args(argv)
    modes, checks = build(a.brand, a.critical, a.alert, a.resolved, strict=a.strict)
    bad = [c for c in checks if not c["pass"]]
    if a.check or bad:
        for c in checks:
            print("%-5s %-36s %5.2f need %-3s %s" % (c["mode"], c["pair"], c["ratio"], c["need"], "PASS" if c["pass"] else "FAIL"))
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        open(os.path.join(a.out, "tokens.css"), "w", encoding="utf8", newline="\n").write(to_css(modes))
        for name, fn in (("colors.xml", to_android), ("ThemeColors.kt", to_compose), ("ThemeColors.swift", to_swift)):
            open(os.path.join(a.out, name), "w", encoding="utf8", newline="\n").write(fn(modes))
        json.dump(to_dtcg(modes), open(os.path.join(a.out, "tokens.tokens.json"), "w", encoding="utf8"), indent=1)
        print("wrote tokens.css, tokens.tokens.json, colors.xml (Android), ThemeColors.kt (Compose), ThemeColors.swift (SwiftUI) to", a.out)
    for mode in ("light", "dark"):
        if modes[mode]["brand-fill"].upper() != a.brand.upper():
            print("NOTE %s: brand colour %s adjusted to %s to reach 3:1 on the surface (hue kept). "
                  "Keep your exact colour for logos and large decorative use only." % (mode, a.brand.upper(), modes[mode]["brand-fill"]))
    print("%d/%d pairs pass" % (len(checks) - len(bad), len(checks)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
