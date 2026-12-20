import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from legacy_migration_agent import render, scan
LEGACY = Path(__file__).resolve().parents[1] / "examples" / "CustomerServlet.java"
class TestAgent(unittest.TestCase):
    def test_detects_legacy_patterns(self):
        r = scan(LEGACY.read_text(), "CustomerServlet.java")
        self.assertTrue({"servlet-api","raw-jdbc","sql-concatenation","hardcoded-config"} <= {f.rule for f in r.findings})
        self.assertEqual(r.risk, "HIGH")
    def test_clean_code(self):
        r = scan("public record Customer(long id, String name) {}")
        self.assertEqual(r.risk, "NONE"); self.assertIn("No legacy patterns", render(r))
    def test_report_sections(self):
        t = render(scan(LEGACY.read_text()))
        self.assertIn("Strangler-fig plan", t); self.assertIn("Characterization tests", t)
if __name__ == "__main__": unittest.main()
