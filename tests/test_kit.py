import csv
import importlib.util
import io
import pathlib
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from generate import parse_simple_yaml, render  # noqa: E402


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


audit_mod = load_module("alert_audit", ROOT / "20-alerting" / "alert_audit.py")


def run(*args, cwd=ROOT, check=True):
    p = subprocess.run([sys.executable, *args], cwd=cwd, text=True, capture_output=True)
    if check and p.returncode != 0:
        raise AssertionError(f"cmd failed: {args}\nstdout:\n{p.stdout}\nstderr:\n{p.stderr}")
    return p


class TestGenerate(unittest.TestCase):
    def test_parse_simple_yaml(self):
        cfg = parse_simple_yaml("company: Acme\nstack:\n  metrics: Grafana\nservices:\n  - a\n  - b\n")
        self.assertEqual(cfg["company"], "Acme")
        self.assertEqual(cfg["stack"]["metrics"], "Grafana")
        self.assertEqual(cfg["services"], ["a", "b"])

    def test_render_missing(self):
        missing = set()
        out = render("hi {{name}} {{nope}}", {"name": "x"}, missing)
        self.assertEqual(out, "hi x {{nope}}")
        self.assertEqual(missing, {"nope"})

    def test_generate_check(self):
        p = run("generate.py", "--check")
        self.assertIn("check OK", p.stdout)


class TestSloCalc(unittest.TestCase):
    def test_basic(self):
        p = run("10-slos/slo_calc.py", "--slo", "99.9", "--total", "1000000", "--failed", "42")
        self.assertIn("99.9958%", p.stdout)
        self.assertIn("verdict", p.stdout)


class TestAlertAudit(unittest.TestCase):
    def test_score(self):
        score = audit_mod.score
        self.assertEqual(score({"actionable_pct": "10", "has_runbook": "no"})[0], "kill")
        self.assertEqual(score({"actionable_pct": "60", "has_runbook": "yes"})[0], "downgrade")
        self.assertEqual(score({"actionable_pct": "90", "has_runbook": "yes", "owner": "sre"})[0], "keep")

    def test_cli(self):
        p = run("20-alerting/alert_audit.py")
        self.assertIn("alerts:", p.stdout)


class TestIncident(unittest.TestCase):
    def test_selftest(self):
        p = run("incident.py", "--severity", "sev-2", "--service", "checkout", "--summary", "5xx spike", "--selftest")
        self.assertIn("selftest: OK", p.stdout)


class TestReport(unittest.TestCase):
    def test_bad_due_date_does_not_crash(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "30-incidents").mkdir(parents=True)
            (root / "20-alerting").mkdir(parents=True)
            (root / "kit.yaml").write_text("team_size: 5\n", encoding="utf-8")
            with (root / "30-incidents" / "action-tracker.csv").open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["action", "owner", "due_date", "status"])
                w.writeheader()
                w.writerow({"action": "fix", "owner": "a", "due_date": "not-a-date", "status": "open"})
                w.writerow({"action": "fix2", "owner": "b", "due_date": "2000-01-01", "status": "open"})
            with (root / "20-alerting" / "alert-audit.csv").open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["name", "pages_per_week", "actionable_pct", "has_runbook", "owner"])
                w.writeheader()
                w.writerow({"name": "a", "pages_per_week": "1", "actionable_pct": "90", "has_runbook": "yes", "owner": "sre"})

            mod = load_module("report", ROOT / "50-metrics" / "report.py")
            mod.ROOT = root
            buf, err = io.StringIO(), io.StringIO()
            old_argv = sys.argv
            try:
                sys.argv = ["report.py", "--team-size", "5"]
                with redirect_stdout(buf), redirect_stderr(err):
                    rc = mod.main()
            finally:
                sys.argv = old_argv
            self.assertEqual(rc, 0)
            self.assertIn("at 5 people", buf.getvalue())
            self.assertIn("invalid due_date", err.getvalue())


class TestFireline(unittest.TestCase):
    def test_init_and_run(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "35-fireline").mkdir(parents=True)
            (root / "kit.yaml").write_text("teams:\n  - SRE\n  - QA\n", encoding="utf-8")
            # copy script + common deps into temp layout
            for name in ["common.py", "generate.py"]:
                (root / name).write_text((ROOT / name).read_text(encoding="utf-8"), encoding="utf-8")
            (root / "35-fireline" / "fireline.py").write_text((ROOT / "35-fireline" / "fireline.py").read_text(encoding="utf-8"), encoding="utf-8")
            p = subprocess.run([sys.executable, "35-fireline/fireline.py", "--init"], cwd=root, text=True, capture_output=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            roster = root / "35-fireline" / "roster.csv"
            self.assertTrue(roster.exists())
            roster.write_text("team,person\nSRE,Alice\nQA,Bob\n", encoding="utf-8")
            p = subprocess.run([sys.executable, "35-fireline/fireline.py", "--week", "1"], cwd=root, text=True, capture_output=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("FIRELINE — week 1", p.stdout)
            self.assertIn("Alice", p.stdout)


class TestAlertAuditWrite(unittest.TestCase):
    def test_write_decisions(self):
        with tempfile.TemporaryDirectory() as td:
            csv_path = pathlib.Path(td) / "audit.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["name", "pages_per_week", "actionable_pct", "has_runbook", "owner", "decision"])
                w.writeheader()
                w.writerow({"name": "noisy", "pages_per_week": "5", "actionable_pct": "10", "has_runbook": "no", "owner": "sre", "decision": ""})
            p = run("20-alerting/alert_audit.py", "--csv", str(csv_path), "--write")
            self.assertIn("kill", p.stdout)
            with csv_path.open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(rows[0]["decision"], "kill")


if __name__ == "__main__":
    unittest.main()
