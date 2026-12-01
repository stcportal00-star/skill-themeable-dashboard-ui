#!/usr/bin/env python3
"""Make design critique checkable: validate findings, merge independent passes, explain them in plain words. Stdlib only, read-only.

  python critique.py template                       # print an empty findings file to fill in
  python critique.py check   pass1.json             # validate: evidence, severity rules, observation vs interpretation
  python critique.py merge   p1.json p2.json p3.json [--plain] [--out merged.json]
  python critique.py summary pass1.json [--plain]   # ranked list, optionally in plain language for non-designers

A findings file is {"scope": "...", "objectives": ["..."], "evaluator": "name", "findings": [ {finding}, ... ]} where a finding has:
  id, title, where (screen, file:line or screenshot), heuristic (one of the 10 below or "other:<name>"),
  observation (what is there: facts), interpretation (why it matters), who_is_affected (plain words),
  evidence {type: measured|user|observed|sourced|heuristic-only|assumed, ref}, frequency 1-3, impact 1-3, persistence 1-2,
  severity 0-4 (Nielsen scale), severity_reason, fix_options [..], confidence low|medium|high.
Rules (declared, see reference/decisions.md): severity 3 or 4 needs evidence of type measured, user or observed; heuristic-only or assumed
evidence caps severity at 2 and confidence at low; observation and interpretation must both be present and different; at least one fix option.
Nielsen: one evaluator's severity ratings are unreliable; the mean of about three is acceptable. Passes by the same model are correlated:
treat merged results as hypotheses until a user sees the problem.
"""
import argparse
import json
import statistics
import sys

HEURISTICS = [
    "visibility of system status", "match between system and real world", "user control and freedom", "consistency and standards",
    "error prevention", "recognition rather than recall", "flexibility and efficiency of use", "aesthetic and minimalist design",
    "help users recognise, diagnose and recover from errors", "help and documentation",
]
EVIDENCE = ("measured", "user", "observed", "sourced", "heuristic-only", "assumed")
STRONG = ("measured", "user", "observed")
SEVERITY = {0: "not a usability problem", 1: "cosmetic", 2: "minor", 3: "major", 4: "usability catastrophe"}
PLAIN_SEVERITY = {0: "not a problem", 1: "small polish", 2: "a minor annoyance", 3: "a serious problem for some people", 4: "a problem that will stop people: fix before use"}
REQUIRED = ("id", "title", "where", "heuristic", "observation", "interpretation", "who_is_affected", "evidence", "severity", "fix_options", "confidence")


def template():
    return {"scope": "", "objectives": [""], "evaluator": "", "findings": [{
        "id": "F1", "title": "", "where": "", "heuristic": HEURISTICS[0], "observation": "", "interpretation": "", "who_is_affected": "",
        "evidence": {"type": "observed", "ref": ""}, "frequency": 2, "impact": 2, "persistence": 1, "severity": 2, "severity_reason": "",
        "fix_options": [""], "confidence": "medium"}]}


def validate(doc):
    """Return a list of (finding_id, problem). Empty list means the file is acceptable."""
    problems = []
    if not doc.get("scope"):
        problems.append(("-", "scope is empty: a critique needs a clear scope"))
    if not [o for o in doc.get("objectives", []) if o]:
        problems.append(("-", "objectives are empty: critique judges whether the design meets its stated objectives"))
    seen = set()
    for f in doc.get("findings", []):
        fid = str(f.get("id", "?"))
        if fid in seen:
            problems.append((fid, "duplicate id"))
        seen.add(fid)
        for k in REQUIRED:
            if k not in f or f[k] in ("", None, []):
                problems.append((fid, "missing %s" % k))
        h = f.get("heuristic", "")
        if h and h not in HEURISTICS and not h.startswith("other:"):
            problems.append((fid, "heuristic must be one of Nielsen's ten or 'other:<name>'"))
        sev = f.get("severity")
        if sev not in SEVERITY:
            problems.append((fid, "severity must be an integer 0-4"))
        ev = (f.get("evidence") or {})
        et = ev.get("type")
        if et not in EVIDENCE:
            problems.append((fid, "evidence.type must be one of %s" % ", ".join(EVIDENCE)))
        elif et in ("measured", "user", "observed", "sourced") and not ev.get("ref"):
            problems.append((fid, "evidence.ref is empty: name the number, file:line, screenshot or quote"))
        if isinstance(sev, int) and sev >= 3 and et not in STRONG:
            problems.append((fid, "severity %d needs evidence measured, user or observed (got %s): lower it or go and look" % (sev, et)))
        if et in ("heuristic-only", "assumed") and f.get("confidence") not in (None, "low"):
            problems.append((fid, "confidence must be low when evidence is %s" % et))
        o, i = (f.get("observation") or "").strip().lower(), (f.get("interpretation") or "").strip().lower()
        if o and i and o == i:
            problems.append((fid, "observation and interpretation are identical: separate what is there from why it matters"))
        if f.get("confidence") not in (None, "low", "medium", "high"):
            problems.append((fid, "confidence must be low, medium or high"))
        for fac, lim in (("frequency", 3), ("impact", 3), ("persistence", 2)):
            if fac in f and f[fac] not in range(1, lim + 1):
                problems.append((fid, "%s must be 1-%d" % (fac, lim)))
    return problems


def merge(docs):
    """Group findings across passes by (where, heuristic); report mean severity, spread and how many evaluators saw each."""
    groups = {}
    for d in docs:
        for f in d.get("findings", []):
            key = (f.get("where", "").strip().lower(), f.get("heuristic", ""))
            g = groups.setdefault(key, {"title": f.get("title"), "where": f.get("where"), "heuristic": f.get("heuristic"), "items": []})
            g["items"].append(dict(f, evaluator=d.get("evaluator", "?")))
    out = []
    for g in groups.values():
        sevs = [i["severity"] for i in g["items"] if isinstance(i.get("severity"), int)]
        best = max(g["items"], key=lambda i: (i.get("evidence", {}).get("type") in STRONG, i.get("severity", 0)))
        out.append({"title": g["title"], "where": g["where"], "heuristic": g["heuristic"], "seen_by": len({i["evaluator"] for i in g["items"]}),
                    "of_evaluators": len(docs), "mean_severity": round(statistics.mean(sevs), 2) if sevs else None,
                    "spread": (max(sevs) - min(sevs)) if sevs else None, "disagreement": bool(sevs) and (max(sevs) - min(sevs)) >= 2,
                    "observation": best.get("observation"), "interpretation": best.get("interpretation"), "who_is_affected": best.get("who_is_affected"),
                    "fix_options": best.get("fix_options"), "strongest_evidence": best.get("evidence"),
                    "status": "hypothesis until a user sees it" if best.get("evidence", {}).get("type") not in ("measured", "user") else "supported"})
    out.sort(key=lambda x: -(x["mean_severity"] or 0))
    return out


def reliability_note(n):
    if n >= 3:
        return "%d independent passes. Nielsen: the mean of about three is acceptable for many practical purposes. Passes by the same model are correlated, so confirm the top items with real users." % n
    return "Only %d evaluator(s). Nielsen: a single evaluator's severity ratings are too unreliable to trust. Treat every item as a hypothesis, or run more independent passes (fresh context each)." % n


def plain(findings, n):
    lines = [reliability_note(n), ""]
    for i, f in enumerate(findings, 1):
        sev = f.get("mean_severity")
        label = PLAIN_SEVERITY[min(4, max(0, round(sev)))] if sev is not None else "unrated"
        lines.append("%d. %s  [%s]" % (i, f["title"], label))
        lines.append("   Where: %s" % f["where"])
        lines.append("   What we saw: %s" % f["observation"])
        lines.append("   Why it matters: %s" % f["interpretation"])
        lines.append("   Who is affected: %s" % f["who_is_affected"])
        fx = f.get("fix_options") or []
        lines.append("   Easiest fix: %s%s" % (fx[0] if fx else "?", ("  (other option: %s)" % fx[1]) if len(fx) > 1 else ""))
        lines.append("   How sure: %s%s" % (f["status"], "; evaluators disagree, look at this one first" if f.get("disagreement") else ""))
        lines.append("")
    return "\n".join(lines)


def load(p):
    with open(p, encoding="utf8") as fh:
        return json.load(fh)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("template")
    c = sub.add_parser("check"); c.add_argument("file")
    m = sub.add_parser("merge"); m.add_argument("files", nargs="+"); m.add_argument("--plain", action="store_true"); m.add_argument("--out")
    s = sub.add_parser("summary"); s.add_argument("file"); s.add_argument("--plain", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "template":
        print(json.dumps(template(), indent=2))
        return 0
    if a.cmd == "check":
        probs = validate(load(a.file))
        for fid, p in probs:
            print("%s: %s" % (fid, p))
        print("OK: findings are checkable" if not probs else "%d problem(s): fix them before anyone relies on this critique" % len(probs))
        return 1 if probs else 0
    if a.cmd in ("merge", "summary"):
        files = a.files if a.cmd == "merge" else [a.file]
        docs = [load(p) for p in files]
        bad = [(p, fid, t) for p, d in zip(files, docs) for fid, t in validate(d)]
        for p, fid, t in bad:
            print("WARNING %s %s: %s" % (p, fid, t), file=sys.stderr)
        res = merge(docs)
        if a.cmd == "merge" and a.out:
            json.dump({"passes": len(docs), "note": reliability_note(len(docs)), "findings": res}, open(a.out, "w", encoding="utf8"), indent=1)
        if a.plain:
            print(plain(res, len(docs)))
        else:
            print(reliability_note(len(docs)))
            for i, f in enumerate(res, 1):
                print("%2d. sev %s (spread %s, seen by %d/%d) %s [%s] %s" % (i, f["mean_severity"], f["spread"], f["seen_by"], f["of_evaluators"], f["title"], f["heuristic"], f["status"]))
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
