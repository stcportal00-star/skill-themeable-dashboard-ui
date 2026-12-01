import copy
import json
import os
import sys
import tempfile
import unittest

S = os.path.join(os.path.dirname(__file__), "..", "skills", "themeable-dashboard-ui", "scripts")
sys.path.insert(0, S)
import critique  # noqa: E402
import decisions  # noqa: E402


def good_finding(**kw):
    f = {"id": "F1", "title": "Save button looks disabled", "where": "case form, save button", "heuristic": "visibility of system status",
         "observation": "The save button is grey at 2.1:1 contrast and has no pressed state.", "interpretation": "People cannot tell whether saving worked.",
         "who_is_affected": "Field staff in sunlight", "evidence": {"type": "measured", "ref": "audit contrast 2.1:1"}, "frequency": 3, "impact": 2,
         "persistence": 1, "severity": 3, "severity_reason": "seen on every save", "fix_options": ["Use the primary colour", "Add a Saved message"], "confidence": "medium"}
    f.update(kw)
    return f


def doc(findings, evaluator="A"):
    return {"scope": "case form", "objectives": ["save a case in under a minute"], "evaluator": evaluator, "findings": findings}


class CritiqueTests(unittest.TestCase):
    def test_good_file_passes(self):
        self.assertEqual(critique.validate(doc([good_finding()])), [])

    def test_template_is_a_valid_shape_but_incomplete(self):
        probs = critique.validate(critique.template())
        self.assertTrue(probs)  # empty template must not pass as a critique

    def test_severity_three_needs_seen_or_measured_evidence(self):
        probs = critique.validate(doc([good_finding(evidence={"type": "heuristic-only", "ref": ""}, confidence="low")]))
        self.assertTrue(any("severity 3 needs evidence" in p for _, p in probs))
        ok = critique.validate(doc([good_finding(severity=2, evidence={"type": "heuristic-only", "ref": ""}, confidence="low")]))
        self.assertEqual(ok, [])

    def test_weak_evidence_cannot_claim_confidence(self):
        probs = critique.validate(doc([good_finding(severity=1, evidence={"type": "assumed", "ref": ""}, confidence="high")]))
        self.assertTrue(any("confidence must be low" in p for _, p in probs))

    def test_observation_and_interpretation_must_differ_and_fix_required(self):
        f = good_finding(interpretation="The save button is grey at 2.1:1 contrast and has no pressed state.", fix_options=[])
        probs = [p for _, p in critique.validate(doc([f]))]
        self.assertTrue(any("identical" in p for p in probs))
        self.assertTrue(any("missing fix_options" in p for p in probs))

    def test_evidence_needs_a_reference(self):
        probs = critique.validate(doc([good_finding(evidence={"type": "observed", "ref": ""}, severity=2)]))
        self.assertTrue(any("evidence.ref" in p for _, p in probs))

    def test_merge_averages_and_flags_disagreement_and_status(self):
        a = doc([good_finding(severity=4)], "A")
        b = doc([good_finding(severity=1, evidence={"type": "observed", "ref": "screenshot 2"})], "B")
        c = doc([good_finding(severity=3)], "C")
        res = critique.merge([a, b, c])
        self.assertEqual(len(res), 1)
        self.assertAlmostEqual(res[0]["mean_severity"], 2.67, places=2)
        self.assertTrue(res[0]["disagreement"])
        self.assertEqual(res[0]["seen_by"], 3)
        self.assertEqual(res[0]["status"], "supported")  # a measured number backs the strongest pass
        only_seen = critique.merge([doc([good_finding(evidence={"type": "observed", "ref": "screenshot 2"})])])
        self.assertEqual(only_seen[0]["status"], "hypothesis until a user sees it")
        self.assertIn("three", critique.reliability_note(3))
        self.assertIn("too unreliable", critique.reliability_note(1))

    def test_user_evidence_makes_it_supported(self):
        res = critique.merge([doc([good_finding(evidence={"type": "user", "ref": "P2 said 'did it save?'"})])])
        self.assertEqual(res[0]["status"], "supported")

    def test_plain_summary_avoids_jargon_and_names_people(self):
        res = critique.merge([doc([good_finding()])])
        text = critique.plain(res, 1)
        self.assertIn("Who is affected: Field staff in sunlight", text)
        self.assertIn("Easiest fix: Use the primary colour", text)
        self.assertNotIn("heuristic", text.lower().replace("heuristic-only", ""))

    def test_cli_check_and_merge(self):
        d = tempfile.mkdtemp()
        p1, p2 = os.path.join(d, "a.json"), os.path.join(d, "b.json")
        json.dump(doc([good_finding()], "A"), open(p1, "w"))
        json.dump(doc([good_finding(severity=2)], "B"), open(p2, "w"))
        self.assertEqual(critique.main(["check", p1]), 0)
        self.assertEqual(critique.main(["merge", p1, p2, "--out", os.path.join(d, "m.json")]), 0)
        self.assertTrue(os.path.exists(os.path.join(d, "m.json")))


def good_decision(**kw):
    d = {"id": "D1", "decision": "SMS reminders", "options": ["SMS", "App", "Paper"], "chosen": "SMS", "why": "shared phones",
         "evidence": {"type": "user", "ref": "3 of 5 staff"}, "reversible": "yes", "affected": "field staff",
         "assumptions": [{"text": "clients read SMS", "test": "ask 5 clients"}], "revisit_when": "week 1", "status": "open"}
    d.update(kw)
    return d


class DecisionTests(unittest.TestCase):
    def test_good_decision_passes(self):
        self.assertEqual(decisions.check({"decisions": [good_decision()]}), [])

    def test_single_option_and_missing_reasons_are_flagged(self):
        probs = [p for _, p in decisions.check({"decisions": [good_decision(options=["SMS"], why="")]})]
        self.assertTrue(any("only one option" in p for p in probs))
        self.assertTrue(any("no reason" in p for p in probs))

    def test_costly_decision_on_weak_evidence_is_flagged(self):
        probs = [p for _, p in decisions.check({"decisions": [good_decision(reversible="no", evidence={"type": "assumed", "ref": ""})]})]
        self.assertTrue(any("to-reverse decision rests on assumed" in p for p in probs))
        ok = decisions.check({"decisions": [good_decision(reversible="yes", evidence={"type": "assumed", "ref": ""})]})
        self.assertEqual(ok, [])  # cheap to undo: a bet is allowed

    def test_untested_assumption_and_unnamed_people_are_flagged(self):
        d = good_decision(assumptions=[{"text": "everyone has data", "test": ""}], affected="")
        probs = [p for _, p in decisions.check({"decisions": [d]})]
        self.assertTrue(any("assumption without a way to test" in p for p in probs))
        self.assertTrue(any("who is affected" in p for p in probs))
        self.assertFalse(any("who is affected" in p for _, p in decisions.check({"decisions": [d]}, sensitive=False)))

    def test_chosen_must_be_an_option_and_evidence_needs_reference(self):
        probs = [p for _, p in decisions.check({"decisions": [good_decision(chosen="Fax", evidence={"type": "measured", "ref": ""})]})]
        self.assertTrue(any("not one of the options" in p for p in probs))
        self.assertTrue(any("no reference" in p for p in probs))

    def test_cli_add_check_render_roundtrip(self):
        f = os.path.join(tempfile.mkdtemp(), "decisions.json")
        rc = decisions.main(["--file", f, "add", "--id", "D1", "--decision", "SMS reminders", "--options", "SMS|App|Paper", "--chosen", "SMS",
                             "--why", "shared phones", "--evidence-type", "user", "--evidence-ref", "3 of 5 staff", "--reversible", "yes",
                             "--affected", "field staff", "--assumption", "clients read SMS", "--test", "ask 5 clients", "--revisit-when", "week 1"])
        self.assertEqual(rc, 0)
        self.assertEqual(decisions.main(["--file", f, "check"]), 0)
        text = decisions.plain(decisions.load(f))
        self.assertIn("We chose: SMS", text)
        self.assertIn("seen with real users", text)
        self.assertIn("How we will find out: ask 5 clients", text)
        self.assertEqual(decisions.main(["--file", f, "add", "--id", "D2", "--decision", "x", "--options", "a|b", "--chosen", "a", "--why", "y",
                                         "--evidence-type", "assumed", "--reversible", "no"]), 0)
        self.assertEqual(decisions.main(["--file", f, "check"]), 1)


if __name__ == "__main__":
    unittest.main()
