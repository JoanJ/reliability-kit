import csv
import importlib.util
import io
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from reliability_kit.generate import parse_simple_yaml, render, render_each  # noqa: E402


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


audit_mod = load_module("alert_audit", ROOT / "reliability_kit" / "alert_audit.py")


# Every command runs inside a kit directory made by `rk init`, like a user's.
_KIT = tempfile.TemporaryDirectory()
KIT = pathlib.Path(_KIT.name)
ENV = {**os.environ, "PYTHONPATH": str(ROOT)}
ENV.pop("RK_KIT_DIR", None)
subprocess.run([sys.executable, "-m", "reliability_kit.init", str(KIT)], env=ENV, check=True,
               capture_output=True)


def run(*args, cwd=KIT, check=True):
    p = subprocess.run([sys.executable, *args], cwd=cwd, env=ENV, text=True, capture_output=True)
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
        p = run("-m", "reliability_kit.generate", "--check")
        self.assertIn("check OK", p.stdout)


class TestSloCalc(unittest.TestCase):
    def test_basic(self):
        p = run("-m", "reliability_kit.slo_calc", "--slo", "99.9", "--total", "1000000", "--failed", "42")
        self.assertIn("99.9958%", p.stdout)
        self.assertIn("verdict", p.stdout)


class TestAlertAudit(unittest.TestCase):
    def test_score(self):
        score = audit_mod.score
        self.assertEqual(score({"actionable_pct": "10", "has_runbook": "no"})[0], "kill")
        self.assertEqual(score({"actionable_pct": "60", "has_runbook": "yes"})[0], "downgrade")
        self.assertEqual(score({"actionable_pct": "90", "has_runbook": "yes", "owner": "sre"})[0], "keep")

    def test_cli(self):
        p = run("-m", "reliability_kit.alert_audit")
        self.assertIn("alerts:", p.stdout)


class TestIncident(unittest.TestCase):
    def test_selftest(self):
        p = run("-m", "reliability_kit.incident", "--severity", "sev-2", "--service", "checkout", "--summary", "5xx spike", "--selftest")
        self.assertIn("selftest: OK", p.stdout)


class TestReport(unittest.TestCase):
    def test_bad_due_date_does_not_crash(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "incidents").mkdir(parents=True)
            (root / "alerting").mkdir(parents=True)
            (root / "kit.yaml").write_text("team_size: 5\n", encoding="utf-8")
            with (root / "incidents" / "action-tracker.csv").open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["action", "owner", "due_date", "status"])
                w.writeheader()
                w.writerow({"action": "fix", "owner": "a", "due_date": "not-a-date", "status": "open"})
                w.writerow({"action": "fix2", "owner": "b", "due_date": "2000-01-01", "status": "open"})
            with (root / "alerting" / "alert-audit.csv").open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["name", "pages_per_week", "actionable_pct", "has_runbook", "owner"])
                w.writeheader()
                w.writerow({"name": "a", "pages_per_week": "1", "actionable_pct": "90", "has_runbook": "yes", "owner": "sre"})

            mod = load_module("report", ROOT / "reliability_kit" / "report.py")
            buf, err = io.StringIO(), io.StringIO()
            old_argv = sys.argv
            os.environ["RK_KIT_DIR"] = str(root)
            try:
                sys.argv = ["report.py", "--team-size", "5"]
                with redirect_stdout(buf), redirect_stderr(err):
                    rc = mod.main()
            finally:
                sys.argv = old_argv
                del os.environ["RK_KIT_DIR"]
            self.assertEqual(rc, 0)
            self.assertIn("at 5 people", buf.getvalue())
            self.assertIn("invalid due_date", err.getvalue())


class TestFireline(unittest.TestCase):
    def test_init_and_run(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "kit.yaml").write_text("teams:\n  - SRE\n  - QA\n", encoding="utf-8")
            run("-m", "reliability_kit.fireline", "--init", cwd=root)
            roster = root / "fireline" / "roster.csv"
            self.assertTrue(roster.exists())
            roster.write_text("team,person\nSRE,Alice\nQA,Bob\n", encoding="utf-8")
            p = run("-m", "reliability_kit.fireline", "--week", "1", cwd=root)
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
            p = run("-m", "reliability_kit.alert_audit", "--csv", str(csv_path), "--write")
            self.assertIn("kill", p.stdout)
            with csv_path.open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(rows[0]["decision"], "kill")


class TestExport(unittest.TestCase):
    def test_export_all_formats(self):
        p = run("-m", "reliability_kit.export", "--check")
        self.assertIn("check OK", p.stdout)
        out = KIT / "output" / "exports"
        pr = (out / "prometheus" / "prometheusrule.yaml").read_text(encoding="utf-8")
        self.assertIn("http-5xx-rate", pr)
        self.assertIn('expr: sum(rate(http_requests_total{status=~"5.."}[5m]))', pr)
        self.assertNotIn("{{", pr)
        dd = (out / "datadog" / "monitors.yaml").read_text(encoding="utf-8")
        self.assertIn("[Acme Corp]", dd)          # kit.yaml keys resolve outside the row block
        self.assertTrue((out / "kibana" / "rules.yaml").is_file())

    def test_export_skips_kill_rows(self):
        with tempfile.TemporaryDirectory() as td:
            kit = pathlib.Path(td)
            (kit / "kit.yaml").write_text("company: Mine\nservices:\n  - checkout\n", encoding="utf-8")
            (kit / "alerting").mkdir()
            with (KIT / "alerting" / "alert-audit.csv").open(newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            fields = list(rows[0].keys())
            rows.append({**{k: "" for k in fields}, "alert_id": "ALRT-999", "name": "kill-me",
                         "query": "q9", "decision": "kill", "service": "svc", "owner": "o",
                         "notes": "n", "severity_if_silent": "low"})
            with (kit / "alerting" / "alert-audit.csv").open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
                w.writeheader()
                w.writerows(rows)

            p = run("-m", "reliability_kit.export", cwd=kit)
            self.assertIn("'kill' rows skipped", p.stdout)
            out = kit / "output" / "exports" / "prometheus" / "prometheusrule.yaml"
            self.assertNotIn("kill-me", out.read_text(encoding="utf-8"))
            self.assertIn("disk-85pct", out.read_text(encoding="utf-8"))
            run("-m", "reliability_kit.export", "--all", cwd=kit)
            self.assertIn("kill-me", out.read_text(encoding="utf-8"))

    def test_export_unknown_format(self):
        p = run("-m", "reliability_kit.export", "--format", "nope", check=False)
        self.assertEqual(p.returncode, 2)
        self.assertIn("available: datadog, kibana, prometheus", p.stderr)

    def test_export_empty_audit(self):
        with tempfile.TemporaryDirectory() as td:
            kit = pathlib.Path(td)
            (kit / "kit.yaml").write_text("company: Mine\n", encoding="utf-8")
            (kit / "alerting").mkdir()
            (kit / "alerting" / "alert-audit.csv").write_text("alert_id,name\n", encoding="utf-8")
            p = run("-m", "reliability_kit.export", cwd=kit)
            self.assertIn("nothing to export", p.stdout)
            self.assertFalse((kit / "output" / "exports").exists())

    def test_export_needs_a_kit(self):
        with tempfile.TemporaryDirectory() as td:
            p = run("-m", "reliability_kit.export", cwd=td, check=False)
            self.assertEqual(p.returncode, 2)
            self.assertIn("rk init", p.stderr)

    def test_init_copies_export_templates(self):
        with tempfile.TemporaryDirectory() as td:
            run("-m", "reliability_kit.init", td)
            self.assertTrue((pathlib.Path(td) / "exports" / "prometheus" / "prometheusrule.yaml").is_file())

    def test_render_each_missing_dataset(self):
        missing = set()
        out = render_each("{{#each nope}}x{{/each}}", {}, {}, missing)
        self.assertEqual(out, "{{#each nope}}x{{/each}}")
        self.assertEqual(missing, {"nope"})


class TestRegressions(unittest.TestCase):
    def test_generate_refuses_foreign_out_dir(self):
        with tempfile.TemporaryDirectory() as td:
            keep = pathlib.Path(td) / "notes.txt"
            keep.write_text("mine", encoding="utf-8")
            p = run("-m", "reliability_kit.generate", "--out", td, check=False)
            self.assertEqual(p.returncode, 2)
            self.assertIn("refusing", p.stderr)
            self.assertTrue(keep.exists())

    def test_generate_replaces_its_own_output(self):
        with tempfile.TemporaryDirectory() as td:
            out = pathlib.Path(td) / "out"
            run("-m", "reliability_kit.generate", "--out", str(out))
            run("-m", "reliability_kit.generate", "--out", str(out))

    def test_slo_rejects_failed_above_total(self):
        p = run("-m", "reliability_kit.slo_calc", "--slo", "99.9", "--total", "10", "--failed", "11", check=False)
        self.assertEqual(p.returncode, 2)

    def test_banner_names_ic(self):
        import datetime
        from reliability_kit.incident import build_banner
        now = datetime.datetime.now().astimezone()
        self.assertIn("IC: Ana", build_banner({}, "sev-2", "x", "y", "c", "", "p", now, "Ana"))
        self.assertIn("IC to be named", build_banner({}, "sev-2", "x", "y", "c", "", "p", now))

    def test_alert_audit_write_needs_decision_column(self):
        with tempfile.TemporaryDirectory() as td:
            csv_path = pathlib.Path(td) / "audit.csv"
            csv_path.write_text("name,pages_per_week,actionable_pct,has_runbook,owner\na,1,90,yes,sre\n", encoding="utf-8")
            p = run("-m", "reliability_kit.alert_audit", "--csv", str(csv_path), "--write", check=False)
            self.assertEqual(p.returncode, 2)
            self.assertIn("decision", p.stderr)

    def test_alert_audit_bad_number(self):
        with tempfile.TemporaryDirectory() as td:
            csv_path = pathlib.Path(td) / "audit.csv"
            csv_path.write_text("name,pages_per_week,actionable_pct\na,lots,90\n", encoding="utf-8")
            p = run("-m", "reliability_kit.alert_audit", "--csv", str(csv_path), check=False)
            self.assertEqual(p.returncode, 2)
            self.assertIn(":2: pages_per_week", p.stderr)


class TestKitDir(unittest.TestCase):
    def test_init_never_overwrites(self):
        with tempfile.TemporaryDirectory() as td:
            (pathlib.Path(td) / "kit.yaml").write_text("company: Mine\n", encoding="utf-8")
            p = run("-m", "reliability_kit.init", td)
            self.assertIn("1 already there", p.stdout)
            self.assertEqual((pathlib.Path(td) / "kit.yaml").read_text(encoding="utf-8"), "company: Mine\n")
            self.assertTrue((pathlib.Path(td) / "slos" / "error-budget-policy.md").is_file())

    def test_commands_need_a_kit(self):
        with tempfile.TemporaryDirectory() as td:
            p = run("-m", "reliability_kit.generate", cwd=td, check=False)
            self.assertEqual(p.returncode, 2)
            self.assertIn("rk init", p.stderr)
            p = run("-m", "reliability_kit.incident", "--severity", "sev-3", "--service", "x",
                    "--summary", "y", "--no-slack", cwd=td, check=False)
            self.assertEqual(p.returncode, 2)
            self.assertIn("rk init", p.stderr)

    def test_edited_template_overrides_packaged(self):
        with tempfile.TemporaryDirectory() as td:
            kit = pathlib.Path(td)
            (kit / "kit.yaml").write_text("company: Mine\n", encoding="utf-8")
            (kit / "program").mkdir()
            (kit / "program" / "90-day-plan.md").write_text("Plan for {{company}}\n", encoding="utf-8")
            run("-m", "reliability_kit.generate", cwd=kit, check=False)
            self.assertEqual((kit / "output" / "program" / "90-day-plan.md").read_text(encoding="utf-8"),
                             "Plan for Mine\n")

    def test_incident_writes_into_kit_dir(self):
        with tempfile.TemporaryDirectory() as td:
            run("-m", "reliability_kit.init", td)
            run("-m", "reliability_kit.incident", "--severity", "sev-3", "--service", "search",
                "--summary", "slow", "--no-slack", cwd=td)
            made = list((pathlib.Path(td) / "incidents").glob("INC-*-search/postmortem.md"))
            self.assertEqual(len(made), 1)
            self.assertNotIn("{{", made[0].read_text(encoding="utf-8"))

    def test_cli_version_and_init_listed(self):
        p = run("-m", "reliability_kit.cli", "--help")
        self.assertIn("init", p.stdout)
        p = run("-m", "reliability_kit.cli", "--version")
        self.assertTrue(p.stdout.startswith("rk "))


class TestDoctor(unittest.TestCase):
    def test_doctor_with_full_kit(self):
        # Test rk doctor on a kit that has all fields filled in
        with tempfile.TemporaryDirectory() as td:
            kit = pathlib.Path(td)
            kit.mkdir(parents=True, exist_ok=True)
            (kit / "kit.yaml").write_text("company: Acme Inc\ncontact: John Doe\n", encoding="utf-8")
            (kit / "fireline").mkdir(parents=True, exist_ok=True)
            (kit / "fireline" / "roster.csv").write_text("person,name\nAlice,Alice\n", encoding="utf-8")
            (kit / "alerting").mkdir(parents=True, exist_ok=True)
            (kit / "alerting" / "alert-audit.csv").write_text("alert,severity,decision\nDB-down,high,keep\n", encoding="utf-8")
            (kit / "incidents").mkdir(parents=True, exist_ok=True)
            (kit / "incidents" / "action-tracker.csv").write_text("action,owner\nfix DB,Alice\n", encoding="utf-8")
            p = run("-m", "reliability_kit.cli", "doctor", cwd=td, check=False)
            self.assertEqual(p.returncode, 0, f"doctor exited {p.returncode}\n{p.stdout}\n{p.stderr}")

    def test_doctor_with_example_data(self):
        # Test rk doctor on a kit that still has example data
        with tempfile.TemporaryDirectory() as td:
            kit = pathlib.Path(td)
            kit.mkdir(parents=True, exist_ok=True)
            (kit / "kit.yaml").write_text("company: Template Company\ncontact: template@template.com\n", encoding="utf-8")
            (kit / "fireline").mkdir(parents=True, exist_ok=True)
            (kit / "fireline" / "roster.csv").write_text("person,name\nexample name,Example Name\n", encoding="utf-8")
            (kit / "alerting").mkdir(parents=True, exist_ok=True)
            (kit / "alerting" / "alert-audit.csv").write_text("alert,severity,decision\nexample alert,high,keep\n", encoding="utf-8")
            (kit / "incidents").mkdir(parents=True, exist_ok=True)
            (kit / "incidents" / "action-tracker.csv").write_text("action,owner\nexample action,Bob\n", encoding="utf-8")
            p = run("-m", "reliability_kit.cli", "doctor", cwd=td, check=False)
            # Should exit 1 because example data remains
            self.assertEqual(p.returncode, 1, f"doctor exited {p.returncode} with example data\n{p.stdout}\n{p.stderr}")


if __name__ == "__main__":
    unittest.main()
