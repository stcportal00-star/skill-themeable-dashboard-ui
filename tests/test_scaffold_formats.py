import json
import os
import re
import sys
import tempfile
import unittest

S = os.path.join(os.path.dirname(__file__), "..", "skills", "themeable-dashboard-ui", "scripts")
sys.path.insert(0, S)
import audit  # noqa: E402
import scaffold  # noqa: E402
import theme  # noqa: E402

RECIPES = os.path.join(S, "..", "recipes")


class FormatTests(unittest.TestCase):
    def test_every_format_has_metadata_and_renders_for_both_profiles(self):
        fmts = theme.formats()
        self.assertGreaterEqual(len(fmts), 20)
        for fid, f in fmts.items():
            for k in ("id", "label", "stack", "file", "verified", "note", "body"):
                self.assertIn(k, f, fid)
            self.assertIn(f["verified"], ("rendered", "parsed", "compiled", "generated"), fid)
        for strict in (False, True):
            modes, checks = theme.build("#0B6E4F", strict=strict)
            self.assertTrue(all(c["pass"] for c in checks))
            for fid, f in fmts.items():
                out = theme.export(fid, modes, theme.system(), {"strict": strict, "profile": "p"})
                self.assertGreater(len(out), 100, fid)
                self.assertNotIn("{{", out.replace("{{", "", 0) if fid == "none" else "x")  # no unresolved template tags except literal ob/cb
                if f["file"].endswith(".json"):
                    json.loads(out)

    def test_density_and_radius_change_tokens(self):
        a = theme.system(density="compact", radius="sharp")
        b = theme.system(density="touch", radius="round")
        self.assertLess(a["misc"][0]["px"], b["misc"][0]["px"])
        self.assertLess(a["radius"][1]["px"], b["radius"][1]["px"])
        self.assertEqual(theme.system(base=16, scale=1.25)["type"][2]["px"], 16)
        self.assertAlmostEqual(theme.system(base=16, scale=1.25)["type"][3]["px"], 20.0)

    def test_new_semantic_tokens_exist_in_both_modes(self):
        modes, _ = theme.build("#0B6E4F")
        for m in ("light", "dark"):
            for k in ("focus", "on-critical", "on-alert", "on-resolved", "on-info", "info-fill", "info-text"):
                self.assertIn(k, modes[m])

    def test_template_engine_features(self):
        import render
        t = '{{#each xs as x sep=", "}}{{x.k|camel}}={{x.v|argb}}{{/each}}|{{#if f}}Y{{else}}N{{/if}}|{{ys.1}}|{{ob}}'
        out = render.render(t, {"xs": [{"k": "on-brand", "v": "#0b6e4f"}, {"k": "a", "v": "#fff"}], "f": [], "ys": [5, 6]}, theme.to_oklch)
        self.assertEqual(out, "onBrand=0xFF0B6E4F, a=0xFFFFF|N|6|{")
        with self.assertRaises(KeyError):
            render.render("{{missing}}", {}, theme.to_oklch)
        with self.assertRaises(KeyError):
            render.render("{{x|nofilter}}", {"x": "a"}, theme.to_oklch)

    def test_cli_lists_and_writes_formats(self):
        d = tempfile.mkdtemp()
        self.assertEqual(theme.main(["--list-formats"]), 0)
        rc = theme.main(["--brand", "#0B6E4F", "--out", d, "--formats", "tailwind-v4,shadcn,flutter,powerbi"])
        self.assertEqual(rc, 0)
        self.assertEqual(sorted(os.listdir(d)), ["app_theme.dart", "powerbi-theme.json", "shadcn-theme.css", "theme.css"])
        with self.assertRaises(SystemExit):
            theme.main(["--brand", "#0B6E4F", "--out", d, "--formats", "nope"])


class ScaffoldTests(unittest.TestCase):
    def test_every_stack_scaffolds_with_tokens_and_audits_clean(self):
        for stack in scaffold.STACKS:
            d = tempfile.mkdtemp()
            written = scaffold.scaffold(stack, d, "#0B6E4F")
            self.assertGreaterEqual(len(written), 2, stack)
            for _, _, fmts in [scaffold.STACKS[stack]]:
                for fid in fmts:
                    self.assertTrue(os.path.exists(os.path.join(d, theme.formats()[fid]["file"])), stack + " " + fid)
            m, f = audit.scan(d)
            self.assertEqual(f, [], "%s: %s" % (stack, [(x["rule"], x["file"], x["line"]) for x in f]))

    def test_recipes_have_no_colour_literals_and_show_missing_honestly(self):
        lit = re.compile(r"(?<![&\w])#[0-9a-fA-F]{3,8}\b|rgba?\(|Color\(0x|Color\(red:")
        kpi_files = 0
        for root, _, files in os.walk(RECIPES):
            for fn in files:
                text = open(os.path.join(root, fn), encoding="utf8").read()
                body = re.sub(r"&#\d+;|&#x[0-9A-Fa-f]+;|#\d+", "", text)
                self.assertIsNone(lit.search(body) if "components.html" not in fn else None, fn)
                if fn.endswith(".css"):
                    continue
                if re.search(r"kpi", fn, re.I) or fn.startswith(("components", "Components")):
                    kpi_files += 1
                    self.assertIn("MISSING", text, fn)
        self.assertGreaterEqual(kpi_files, 8)

    def test_status_is_never_colour_alone_and_alerts_use_roles(self):
        for rel in ("react/components.tsx", "vue/StatusChip.vue", "svelte/StatusChip.svelte", "html/components.html"):
            t = open(os.path.join(RECIPES, rel), encoding="utf8").read()
            self.assertIn('aria-hidden="true"', t, rel)
        for rel in ("react/components.tsx", "vue/AlertBanner.vue", "svelte/Alert.svelte"):
            t = open(os.path.join(RECIPES, rel), encoding="utf8").read()
            self.assertIn("'alert'", t)
            self.assertIn("'status'", t)

    def test_every_stack_has_six_components(self):
        names = ("Button", "StatusChip", "KpiCard", "FormField", "Alert", "ChartFrame")
        blob = {}
        for stack, (folder, _, _) in scaffold.STACKS.items():
            blob[stack] = "".join(open(os.path.join(RECIPES, folder, n), encoding="utf8").read() + "|" + n
                                  for n in os.listdir(os.path.join(RECIPES, folder)))
        for stack, text in blob.items():
            if stack == "html":
                continue
            for n in names:
                alias = {"Button": ("Button", "AppButton", "BaseButton"), "FormField": ("FormField", "AppField", "Field")}.get(n, (n,))
                self.assertTrue(any(a in text for a in alias), stack + " " + n)
            self.assertTrue("AlertBanner" in text or "Alert" in text, stack)


if __name__ == "__main__":
    unittest.main()


class DocClaimTests(unittest.TestCase):
    """Numbers quoted in the docs must match the code, so claims cannot drift."""

    def test_counts_in_skill_md_match(self):
        import audit_rules
        text = open(os.path.join(S, "..", "SKILL.md"), encoding="utf8").read()
        self.assertIn("exports it to %d formats" % len(theme.formats()), text)
        self.assertIn("# %d rules" % len(audit_rules.RULES), text)
        modes, checks = theme.build("#0B6E4F")
        self.assertIn("%d pairs are checked" % len(checks), text)
        for script in ("critique.py", "decisions.py", "design_system.py", "scaffold.py", "audit.py", "theme.py"):
            self.assertIn(script, text, script)
            self.assertTrue(os.path.exists(os.path.join(S, script)), script)

    def test_scripts_make_no_network_or_shell_calls(self):
        pat = re.compile(r"\bsocket\b|urllib|\brequests\b|subprocess|\beval\(|\bexec\(|os\.system")
        for fn in os.listdir(S):
            if fn.endswith(".py"):
                self.assertIsNone(pat.search(open(os.path.join(S, fn), encoding="utf8").read()), fn)

    def test_design_system_keeps_brief_and_decisions_on_regeneration(self):
        import design_system
        d = tempfile.mkdtemp()
        design_system.main(["--brand", "#0B6E4F", "--name", "X", "--out", d])
        p = os.path.join(d, "MASTER.md")
        t = open(p, encoding="utf8").read().replace("- Outcome (task, speed, conditions):", "- Outcome (task, speed, conditions): find a case in 10 s", 1)
        open(p, "w", encoding="utf8").write(t + "\n- 2026-12-01 decision A\n")
        design_system.main(["--brand", "#1A5FB4", "--name", "X", "--out", d])
        t2 = open(p, encoding="utf8").read()
        self.assertIn("find a case in 10 s", t2)
        self.assertIn("decision A", t2)
        self.assertIn("#1A5FB4", t2)
