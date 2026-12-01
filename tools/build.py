#!/usr/bin/env python3
"""Build the download zip and the data bundles the web page reads.

  python tools/build.py [--owner GITHUB_USER]

Writes docs/downloads/themeable-dashboard-ui.zip, docs/formats.json (every format template), docs/recipes.json (every component recipe
by stack) and docs/rules.json (the audit rules). With --owner, OWNER placeholders in docs/, README, SKILL.md and REFERENCES.md are replaced in place.
"""
import argparse
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "themeable-dashboard-ui")
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import audit_rules  # noqa: E402
import render  # noqa: E402
import scaffold  # noqa: E402

TEXT = [os.path.join(ROOT, "docs", "index.html"), os.path.join(ROOT, "README.md"), os.path.join(ROOT, "SECURITY.md"),
        os.path.join(SKILL, "SKILL.md"), os.path.join(SKILL, "REFERENCES.md")]


def write_json(path, obj):
    with open(path, "w", encoding="utf8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        f.write("\n")


def bundles():
    docs = os.path.join(ROOT, "docs")
    write_json(os.path.join(docs, "formats.json"), render.load_formats(os.path.join(SKILL, "formats")))
    rec = {}
    for stack, (folder, shared, _) in scaffold.STACKS.items():
        files = {}
        for name in sorted(os.listdir(os.path.join(scaffold.RECIPES, folder))):
            files[name] = open(os.path.join(scaffold.RECIPES, folder, name), encoding="utf8").read()
        for rel in shared:
            files[os.path.basename(rel)] = open(os.path.join(scaffold.RECIPES, rel), encoding="utf8").read()
        rec[stack] = files
    write_json(os.path.join(docs, "recipes.json"), rec)
    write_json(os.path.join(docs, "rules.json"), [{k: v for k, v in r.items() if k in ("id", "impact", "title", "wcag", "fix", "exts")} for r in audit_rules.RULES])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--owner")
    a = ap.parse_args()
    if a.owner:
        for p in TEXT:
            if os.path.exists(p):
                s = open(p, encoding="utf8").read()
                open(p, "w", encoding="utf8", newline="\n").write(s.replace("OWNER", a.owner))
    bundles()
    out = os.path.join(ROOT, "docs", "downloads")
    os.makedirs(out, exist_ok=True)
    zp = os.path.join(out, "themeable-dashboard-ui.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for d, _, fs in os.walk(SKILL):
            if "__pycache__" in d:
                continue
            for f in fs:
                full = os.path.join(d, f)
                z.write(full, os.path.join("themeable-dashboard-ui", os.path.relpath(full, SKILL)))
    print("wrote", zp, "and docs/formats.json, recipes.json, rules.json")


if __name__ == "__main__":
    main()
