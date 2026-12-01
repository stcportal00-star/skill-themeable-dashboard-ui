#!/usr/bin/env python3
"""A decision log that makes weak decisions visible. Stdlib only. Stores design-system/decisions.json (or --file).

  python decisions.py add --id D1 --decision "Use SMS reminders instead of an app screen" \\
      --options "SMS reminder|App screen|Paper list" --chosen "SMS reminder" --why "most staff share one basic phone" \\
      --evidence-type user --evidence-ref "3 of 5 staff, field visit 2026-11-20" --reversible yes \\
      --affected "field staff on shared phones; clients who get the SMS" \\
      --assumption "clients read SMS in the local language" --test "ask 5 clients to read a sample" --revisit-when "after the first week"
  python decisions.py list
  python decisions.py check        # flags decisions that should not be trusted yet; exit 1 if any
  python decisions.py render       # plain-language summary, ready to show a non-technical decision maker

Evidence rungs (reference/decisions.md): measured, user, sourced, observed, heuristic-only, assumed. Declared policy: a costly or irreversible
decision needs measured, user or sourced evidence; every decision needs 2 or more options, a named affected group, and each assumption needs a test.
"""
import argparse
import json
import os
import sys
from datetime import date

EVIDENCE = ("measured", "user", "sourced", "observed", "heuristic-only", "assumed")
STRONG = ("measured", "user", "sourced")
REVERSIBLE = ("yes", "costly", "no")
DEFAULT = os.path.join("design-system", "decisions.json")


def load(path):
    if not os.path.exists(path):
        return {"decisions": []}
    with open(path, encoding="utf8") as f:
        return json.load(f)


def save(path, doc):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf8", newline="\n") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")


def check(doc, sensitive=True):
    """List of (decision id, problem)."""
    out = []
    for d in doc.get("decisions", []):
        i = d.get("id", "?")
        if len(d.get("options", [])) < 2:
            out.append((i, "only one option was considered: name at least one alternative (even 'do nothing' or 'paper')"))
        if d.get("chosen") not in d.get("options", []):
            out.append((i, "the chosen option is not one of the options"))
        if not d.get("why"):
            out.append((i, "no reason given"))
        ev = d.get("evidence", {})
        if ev.get("type") not in EVIDENCE:
            out.append((i, "evidence type must be one of %s" % ", ".join(EVIDENCE)))
        elif ev.get("type") in STRONG and not ev.get("ref"):
            out.append((i, "evidence is %s but no reference says where it came from" % ev["type"]))
        if d.get("reversible") in ("costly", "no") and ev.get("type") not in STRONG:
            out.append((i, "a %s-to-reverse decision rests on %s evidence: get measured, user or sourced evidence first, or mark it a bet" % (d["reversible"], ev.get("type"))))
        if sensitive and not d.get("affected"):
            out.append((i, "name who is affected, especially people who did not take part in the decision"))
        for a in d.get("assumptions", []):
            if not a.get("test"):
                out.append((i, "assumption without a way to test it: '%s'" % a.get("text", "")[:60]))
        if d.get("status") == "open" and not d.get("revisit_when"):
            out.append((i, "open decision without a revisit trigger"))
    return out


def plain(doc):
    lines = []
    for d in doc.get("decisions", []):
        lines.append("Decision %s: %s" % (d["id"], d["decision"]))
        others = [o for o in d.get("options", []) if o != d.get("chosen")]
        lines.append("  We chose: %s. Other options we looked at: %s." % (d.get("chosen"), "; ".join(others) or "none"))
        lines.append("  Why: %s" % d.get("why"))
        ev = d.get("evidence", {})
        rung = {"measured": "measured", "user": "seen with real users", "sourced": "from a published source", "observed": "seen by the reviewer",
                "heuristic-only": "a rule of thumb, nobody has seen it fail", "assumed": "an assumption we have not tested"}.get(ev.get("type"), "unknown")
        lines.append("  How sure we are: %s%s" % (rung, (" (" + ev["ref"] + ")") if ev.get("ref") else ""))
        lines.append("  Easy to undo? %s" % {"yes": "yes", "costly": "costly to undo", "no": "no"}.get(d.get("reversible"), "unknown"))
        lines.append("  Who it affects: %s" % (d.get("affected") or "not named yet"))
        for a in d.get("assumptions", []):
            lines.append("  We are assuming: %s. How we will find out: %s." % (a.get("text"), a.get("test") or "NOT YET DECIDED"))
        if d.get("revisit_when"):
            lines.append("  We will look at this again: %s" % d["revisit_when"])
        lines.append("")
    return "\n".join(lines) or "No decisions recorded yet."


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=DEFAULT)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a_ = sub.add_parser("add")
    a_.add_argument("--id", required=True)
    a_.add_argument("--decision", required=True)
    a_.add_argument("--options", required=True, help="options separated by |")
    a_.add_argument("--chosen", required=True)
    a_.add_argument("--why", required=True)
    a_.add_argument("--evidence-type", required=True, choices=EVIDENCE)
    a_.add_argument("--evidence-ref", default="")
    a_.add_argument("--reversible", required=True, choices=REVERSIBLE)
    a_.add_argument("--affected", default="")
    a_.add_argument("--assumption", action="append", default=[])
    a_.add_argument("--test", action="append", default=[], help="a way to test the assumption at the same position")
    a_.add_argument("--revisit-when", default="")
    a_.add_argument("--status", choices=("open", "settled"), default="open")
    sub.add_parser("list")
    c = sub.add_parser("check"); c.add_argument("--not-sensitive", action="store_true")
    sub.add_parser("render")
    a = ap.parse_args(argv)
    doc = load(a.file)
    if a.cmd == "add":
        if any(d["id"] == a.id for d in doc["decisions"]):
            ap.error("id %s already exists" % a.id)
        tests = a.test + [""] * (len(a.assumption) - len(a.test))
        doc["decisions"].append({
            "id": a.id, "decision": a.decision, "options": [o.strip() for o in a.options.split("|") if o.strip()], "chosen": a.chosen, "why": a.why,
            "evidence": {"type": a.evidence_type, "ref": a.evidence_ref}, "reversible": a.reversible, "affected": a.affected,
            "assumptions": [{"text": t, "test": s} for t, s in zip(a.assumption, tests)], "revisit_when": a.revisit_when, "status": a.status,
            "date": date.today().isoformat()})
        save(a.file, doc)
        probs = [p for i, p in check(doc) if i == a.id]
        print("saved %s" % a.id)
        for p in probs:
            print("  note: %s" % p)
        return 0
    if a.cmd == "list":
        for d in doc["decisions"]:
            print("%-6s %-9s %-14s %s" % (d["id"], d.get("status"), d.get("evidence", {}).get("type"), d["decision"]))
        return 0
    if a.cmd == "check":
        probs = check(doc, sensitive=not a.not_sensitive)
        for i, p in probs:
            print("%s: %s" % (i, p))
        tested = sum(1 for d in doc["decisions"] for x in d.get("assumptions", []) if x.get("test"))
        print("%d decision(s), %d problem(s), %d assumption(s) with a test" % (len(doc["decisions"]), len(probs), tested))
        return 1 if probs else 0
    if a.cmd == "render":
        print(plain(doc))
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
