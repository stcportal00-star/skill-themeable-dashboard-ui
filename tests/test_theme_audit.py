import os, sys, tempfile, unittest
S = os.path.join(os.path.dirname(__file__), "..", "skills", "themeable-dashboard-ui", "scripts")
sys.path.insert(0, S)
import theme, audit  # noqa: E402


class T(unittest.TestCase):
    def test_known_contrast(self):
        self.assertAlmostEqual(theme.contrast("#FFFFFF", "#000000"), 21.0, places=1)
        self.assertAlmostEqual(theme.contrast("#767676", "#FFFFFF"), 4.54, places=1)

    def test_all_pairs_pass_varied_brands(self):
        for b in ("#0B6E4F", "#FFD400", "#222222", "#6A1B9A", "#00FFFF", "#FF0000"):
            _, checks = theme.build(b)
            self.assertEqual([c for c in checks if not c["pass"]], [], b)

    def test_strict_profile(self):
        _, checks = theme.build("#0B6E4F", strict=True)
        self.assertTrue(all(c["pass"] for c in checks))
        self.assertTrue(all(c["need"] in (7, 4.5) for c in checks))

    def test_no_builtin_brand(self):
        src = open(os.path.join(S, "theme.py"), encoding="utf8").read().lower()
        for word in ("msf", "medecins", "médecins", "d7211e"):
            self.assertNotIn(word, src)

    def test_platform_exports(self):
        modes, _ = theme.build("#0B6E4F")
        self.assertIn('<color name="brand_fill_light">#', theme.to_android(modes))
        self.assertIn("val BrandFillDark = Color(0xFF", theme.to_compose(modes))
        self.assertIn("static let brandFillLight = Color(red:", theme.to_swift(modes))

    def test_audit_kotlin(self):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "Screen.kt"), "w").write("val c = Color(0xFF112233)")
        open(os.path.join(d, "ThemeColors.kt"), "w").write("val c = Color(0xFF445566)")
        self.assertEqual(audit.scan(d)["hardcoded_colours"], 1)

    def test_audit_counts(self):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "a.css"), "w").write("a{color:#fff;outline:none;transition:all 1s}button{height:10px}p{font-size:10px}")
        open(os.path.join(d, "tokens.css"), "w").write(":root{--x:#123456}")
        m = audit.scan(d)
        self.assertEqual(m["hardcoded_colours"], 1)
        self.assertEqual((m["outline_removed"], m["tiny_targets"], m["small_text"], m["no_reduced_motion"]), (1, 1, 1, 1))


if __name__ == "__main__":
    unittest.main()
