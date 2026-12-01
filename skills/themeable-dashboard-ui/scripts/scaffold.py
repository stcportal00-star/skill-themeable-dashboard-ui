#!/usr/bin/env python3
"""Copy accessible, token-driven component recipes into a project and generate the tokens they need. Stdlib only.

  python scaffold.py --list
  python scaffold.py --stack react --brand "#0b6e4f" --out src/ui
  python scaffold.py --stack swiftui --brand "#0b6e4f" --out App/Theme --density touch

Six components in every stack: Button, StatusChip, KpiCard, FormField, Alert, ChartFrame (wraps any chart: takeaway sentence, data table, provenance).
Web stacks share components.css (no colour literals: every value is a token). Status is never colour alone; missing data renders MISSING.
The html recipe is rendered and checked with axe-core; the other recipes are compiled or type-checked in CI (see BENCHMARKS.md), not run on devices.
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import theme  # noqa: E402

RECIPES = os.path.join(HERE, "..", "recipes")
STACKS = {  # stack -> (recipe folder, shared files, theme formats to generate)
    "html": ("html", ["web-shared/components.css"], ["css"]),
    "react": ("react", ["web-shared/components.css"], ["css"]),
    "vue": ("vue", ["web-shared/components.css"], ["css"]),
    "svelte": ("svelte", ["web-shared/components.css"], ["css"]),
    "swiftui": ("swiftui", [], ["swiftui-theme"]),
    "compose": ("compose", [], ["compose-m3", "compose-colors"]),
    "flutter": ("flutter", [], ["flutter"]),
    "react-native": ("react-native", [], ["react-native"]),
}


def scaffold(stack, out, brand=None, **opts):
    folder, shared, fmts = STACKS[stack]
    os.makedirs(out, exist_ok=True)
    written = []
    src = os.path.join(RECIPES, folder)
    for name in sorted(os.listdir(src)):
        shutil.copyfile(os.path.join(src, name), os.path.join(out, name))
        written.append(name)
    for rel in shared:
        shutil.copyfile(os.path.join(RECIPES, rel), os.path.join(out, os.path.basename(rel)))
        written.append(os.path.basename(rel))
    if brand:
        modes, checks = theme.build(brand, strict=opts.get("strict", False))
        sysd = theme.system(opts.get("base", 16), opts.get("scale", 1.25), opts.get("density", "comfortable"), opts.get("radius", "soft"), opts.get("font"))
        meta = {"brand": brand.upper(), "strict": opts.get("strict", False), "profile": "sunlight, 7:1" if opts.get("strict") else "standard, 4.5:1"}
        for fid in fmts:
            f = theme.formats()[fid]
            with open(os.path.join(out, f["file"]), "w", encoding="utf8", newline="\n") as fh:
                fh.write(theme.export(fid, modes, sysd, meta))
            written.append(f["file"])
        bad = [c for c in checks if not c["pass"]]
        if bad:
            print("WARNING: %d contrast pairs fail for this brand; run theme.py --check" % len(bad))
    return written


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--stack", choices=sorted(STACKS))
    ap.add_argument("--out")
    ap.add_argument("--brand", help="your brand colour; generates the tokens the recipes need next to them")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--density", choices=sorted(theme.DENSITY), default="comfortable")
    ap.add_argument("--radius", choices=sorted(theme.RADIUS), default="soft")
    ap.add_argument("--font")
    a = ap.parse_args(argv)
    if a.list:
        for s, (folder, shared, fmts) in STACKS.items():
            print("%-13s tokens: %-28s files: %s" % (s, ", ".join(fmts), ", ".join(sorted(os.listdir(os.path.join(RECIPES, folder))) + [os.path.basename(x) for x in shared])))
        return 0
    if not (a.stack and a.out):
        ap.error("--stack and --out are required")
    w = scaffold(a.stack, a.out, a.brand, strict=a.strict, density=a.density, radius=a.radius, font=a.font)
    print("wrote %d files to %s: %s" % (len(w), a.out, ", ".join(w)))
    if not a.brand:
        print("No --brand given: generate the tokens with theme.py before using the components.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
