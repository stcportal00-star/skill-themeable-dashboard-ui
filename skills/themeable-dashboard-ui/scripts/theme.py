#!/usr/bin/env python3
"""Derive an accessible light + dark theme from the user's own brand colours. Stdlib only.

  python theme.py --brand "#0b6e4f" --out theme/                       # css, dtcg, android-xml, compose-colors, swiftui-colors
  python theme.py --brand "#0b6e4f" --out theme/ --formats tailwind-v4,shadcn,flutter,powerbi
  python theme.py --brand "#0b6e4f" --out theme/ --formats all --density touch --radius sharp --font "Inter"
  python theme.py --list-formats                                       # 23 formats: web, mobile, desktop, charts, BI, design tools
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render  # noqa: E402
from render import _numfmt  # noqa: E402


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
                "resolved": ok or from_oklch(0.62, 0.15, 150), "info": from_oklch(0.55, 0.15, 250)}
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
        t["focus"] = fit(brand, raised, U)[0]
        for name, col in defaults.items():
            t[name + "-fill"] = fit_fill(col, raised, U, T)
            t["on-" + name] = best_on(t[name + "-fill"], T)[0]
            t[name + "-text"] = fit(col, raised, T)[0]
        modes[mode] = t
        chk(mode, "text on base", t["text"], base, T)
        chk(mode, "text on raised", t["text"], raised, T)
        chk(mode, "muted on raised", t["text-muted"], raised, T)
        chk(mode, "control border on raised (1.4.11)", t["border-control"], raised, U)
        chk(mode, "brand fill on raised (1.4.11)", t["brand-fill"], raised, U)
        chk(mode, "on-brand text on brand fill", t["on-brand"], t["brand-fill"], T)
        chk(mode, "brand text on raised", t["brand-text"], raised, T)
        chk(mode, "focus ring on raised (2.4.13 / 1.4.11)", t["focus"], raised, U)
        for name in defaults:
            chk(mode, name + " text on raised", t[name + "-text"], raised, T)
            chk(mode, name + " fill on raised (1.4.11)", t[name + "-fill"], raised, U)
            chk(mode, "on-" + name + " text on " + name + " fill", t["on-" + name], t[name + "-fill"], T)
    return modes, checks


# Okabe-Ito colour-blind-safe categorical set (Wong 2011); sourced via NYU Siegal lab page.
CATEGORICAL = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7"]


MOTION = {"motion-fast": "120ms", "motion-base": "200ms", "motion-slow": "320ms",
          "ease-standard": "cubic-bezier(0.2, 0, 0, 1)"}  # declared starting values, not an official scale; tune by testing

# ---- non-colour tokens: every number is a DECLARED starting value (derived by formula where there is one), tune by testing ----
DENSITY = {"compact": {"unit": 3, "target": 32}, "comfortable": {"unit": 4, "target": 44}, "touch": {"unit": 4, "target": 56}}
RADIUS = {"sharp": [0, 2, 4, 8], "soft": [4, 8, 12, 20], "round": [8, 16, 24, 32]}
SANS = 'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'
MONO = 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace'
TYPE_STEPS = [(-2, "xs"), (-1, "sm"), (0, "base"), (1, "lg"), (2, "xl"), (3, "2xl"), (4, "3xl"), (5, "4xl"), (6, "5xl")]
SPACE_PX = [4, 8, 12, 16, 24, 32, 48, 64, 96, 128]  # multiples of a 4 px grid; scaled by density unit/4


def _r2(x):
    return int(x * 100 + 0.5) / 100


def system(base=16, scale=1.25, density="comfortable", radius="soft", font_sans=None, font_mono=None):
    """Type scale (modular: base x scale^n), spacing, radius, shadow, z-index, breakpoints, targets, focus, fonts."""
    d = DENSITY[density]
    ty = []
    for n, name in TYPE_STEPS:
        px = _r2(base * scale ** n)
        lh = 1.5 if n <= 1 else (1.4 if n == 2 else 1.25)
        ty.append({"k": "text-" + name, "v": "%spx" % _numfmt(px), "px": px, "rem": _r2(px / 16), "lh": lh, "lhpx": _r2(px * lh)})
    sp = [{"k": "space-%d" % (i + 1), "v": "%spx" % _numfmt(_r2(p * d["unit"] / 4)), "px": _r2(p * d["unit"] / 4)} for i, p in enumerate(SPACE_PX)]
    rd = [{"k": "radius-" + n, "v": "%dpx" % px, "px": px} for n, px in zip(("sm", "md", "lg", "xl"), RADIUS[radius])]
    rd.append({"k": "radius-full", "v": "9999px", "px": 9999})
    shadows = {"light": [{"k": "shadow-sm", "v": "0 1px 2px rgba(0, 0, 0, 0.08)"}, {"k": "shadow-md", "v": "0 4px 12px rgba(0, 0, 0, 0.10)"},
                         {"k": "shadow-lg", "v": "0 12px 32px rgba(0, 0, 0, 0.14)"}],
               "dark": [{"k": "shadow-sm", "v": "0 1px 2px rgba(0, 0, 0, 0.50)"}, {"k": "shadow-md", "v": "0 4px 12px rgba(0, 0, 0, 0.55)"},
                        {"k": "shadow-lg", "v": "0 12px 32px rgba(0, 0, 0, 0.60)"}]}
    z = [{"k": "z-" + n, "v": str(v)} for n, v in (("dropdown", 1000), ("sticky", 1100), ("overlay", 1200), ("modal", 1300), ("toast", 1400))]
    bp = [{"k": "bp-" + n, "v": "%dpx" % v, "px": v} for n, v in (("sm", 640), ("md", 768), ("lg", 1024), ("xl", 1280))]
    fonts = [{"k": "font-sans", "v": (font_sans + ", " + SANS) if font_sans else SANS}, {"k": "font-mono", "v": (font_mono + ", " + MONO) if font_mono else MONO}]
    misc = [{"k": "target-min", "v": "%dpx" % d["target"], "px": d["target"]}, {"k": "target-pointer-min", "v": "24px", "px": 24},
            {"k": "focus-ring-width", "v": "3px", "px": 3}, {"k": "focus-ring-offset", "v": "2px", "px": 2},
            {"k": "border-width", "v": "1px", "px": 1}, {"k": "border-width-strong", "v": "2px", "px": 2}]
    return {"type": ty, "space": sp, "radius": rd, "shadows": shadows, "z": z, "breakpoints": bp, "fonts": fonts, "misc": misc,
            "params": {"base": base, "scale": scale, "density": density, "radius_style": radius}}


def context(modes, sysd=None, meta=None):
    """Everything a format template can read."""
    sysd = sysd or system()
    mlist = [{"name": m, "Name": m.capitalize(), "colors": [{"k": k, "v": v} for k, v in modes[m].items()], "c": dict(modes[m]),
              "shadows": sysd["shadows"][m]} for m in ("light", "dark")]
    return {"modes": mlist, "light": mlist[0]["colors"], "dark": mlist[1]["colors"], "L": dict(modes["light"]), "D": dict(modes["dark"]),
            "shadowsL": sysd["shadows"]["light"], "shadowsD": sysd["shadows"]["dark"],
            "cat": [{"k": "cat-%d" % (i + 1), "v": c, "i": i + 1} for i, c in enumerate(CATEGORICAL)],
            "motion": [{"k": k, "v": v} for k, v in MOTION.items()],
            "type": sysd["type"], "space": sysd["space"], "radius": sysd["radius"], "z": sysd["z"], "breakpoints": sysd["breakpoints"],
            "fonts": sysd["fonts"], "misc": sysd["misc"], "params": sysd["params"],
            "meta": dict({"brand": "", "strict": False, "profile": "standard"}, **(meta or {}))}


FORMATS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "formats")
_FORMATS = {}


def formats():
    if not _FORMATS:
        _FORMATS.update(render.load_formats(FORMATS_DIR))
    return _FORMATS


def export(fmt_id, modes, sysd=None, meta=None):
    f = formats()[fmt_id]
    return render.render(f["body"], context(modes, sysd, meta), to_oklch)


# backward-compatible names used by earlier versions of this skill (colours only, default system tokens)
def to_css(modes):
    return export("css", modes)


def to_android(modes):
    return export("android-xml", modes)


def to_compose(modes):
    return export("compose-colors", modes)


def to_swift(modes):
    return export("swiftui-colors", modes)


def to_dtcg(modes):
    return json.loads(export("dtcg", modes))


DEFAULT_FORMATS = ("css", "dtcg", "android-xml", "compose-colors", "swiftui-colors")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brand", help="the user's primary brand colour, hex")
    ap.add_argument("--critical")
    ap.add_argument("--alert")
    ap.add_argument("--resolved")
    ap.add_argument("--out", help="folder to write the generated files to")
    ap.add_argument("--formats", help="comma list of format ids, or 'all' (see --list-formats). Default: css, dtcg, android-xml, compose-colors, swiftui-colors")
    ap.add_argument("--list-formats", action="store_true", help="print every format: id, stack, file, verification status")
    ap.add_argument("--strict", action="store_true", help="sunlight / high-contrast profile: text 7:1, UI 4.5:1")
    ap.add_argument("--check", action="store_true", help="print the contrast table")
    ap.add_argument("--base", type=float, default=16, help="base font size in px (default 16)")
    ap.add_argument("--scale", type=float, default=1.25, help="type scale ratio (1.125 tight, 1.25 default, 1.333 expressive)")
    ap.add_argument("--density", choices=sorted(DENSITY), default="comfortable", help="compact | comfortable | touch (field tablets)")
    ap.add_argument("--radius", choices=sorted(RADIUS), default="soft", help="corner personality: sharp | soft | round")
    ap.add_argument("--font", help="your brand font family name, placed before the system stack")
    a = ap.parse_args(argv)
    if a.list_formats:
        for fid, f in formats().items():
            print("%-16s %-8s %-22s %-10s %s" % (fid, f.get("stack", ""), f.get("file", ""), f.get("verified", ""), f.get("label", "")))
        return 0
    if not a.brand:
        ap.error("--brand is required")
    modes, checks = build(a.brand, a.critical, a.alert, a.resolved, strict=a.strict)
    sysd = system(a.base, a.scale, a.density, a.radius, a.font)
    meta = {"brand": a.brand.upper(), "strict": a.strict, "profile": "sunlight, 7:1" if a.strict else "standard, 4.5:1"}
    bad = [c for c in checks if not c["pass"]]
    if a.check or bad:
        for c in checks:
            print("%-5s %-44s %5.2f need %-3s %s" % (c["mode"], c["pair"], c["ratio"], c["need"], "PASS" if c["pass"] else "FAIL"))
    if a.out:
        ids = list(formats()) if (a.formats or "").strip() == "all" else (
            [x.strip() for x in a.formats.split(",") if x.strip()] if a.formats else list(DEFAULT_FORMATS))
        os.makedirs(a.out, exist_ok=True)
        wrote = []
        for fid in ids:
            if fid not in formats():
                ap.error("unknown format %r; run --list-formats" % fid)
            with open(os.path.join(a.out, formats()[fid]["file"]), "w", encoding="utf8", newline="\n") as fh:
                fh.write(export(fid, modes, sysd, meta))
            wrote.append(formats()[fid]["file"])
        print("wrote %d files to %s: %s" % (len(wrote), a.out, ", ".join(wrote)))
    for mode in ("light", "dark"):
        if modes[mode]["brand-fill"].upper() != a.brand.upper():
            print("NOTE %s: brand colour %s adjusted to %s to reach the contrast target (hue kept). "
                  "Keep your exact colour for logos and large decorative use only." % (mode, a.brand.upper(), modes[mode]["brand-fill"]))
    print("%d/%d pairs pass" % (len(checks) - len(bad), len(checks)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
