"""Offline regression tests. Real delegation is checked separately in handoff.md."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from uuid import uuid4

SCRIPT = Path(__file__).resolve().parents[1] / "skills/expert-acceptance/scripts/review_gate.py"
gate = SimpleNamespace(**runpy.run_path(str(SCRIPT)))


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.reviewer = str(uuid4())
        self.case = dict(version="test-v1", weights=[30, 25, 20, 15, 10])
        self.report = dict(version="test-v1", reviewer=self.reviewer, status=gate.PASS,
                           test="sample recalculation", counterexample="wrong sign",
                           limits="one sample", veto=[], open=[],
                           items=[[n, "unit test fixture"] for n in self.case["weights"]])

    def assess(self):
        return gate.assess(self.case, self.reviewer, self.report)

    def test_threshold_uses_exact_decimal_sum(self):
        self.report["items"][-1][0] = 5
        self.assertEqual(self.assess(), (gate.PASS, "95"))
        raw = json.dumps(self.report).replace('[5, "', '[4.999999999999999999999999999999, "')
        self.report = gate.parse_report(raw)
        status, score = self.assess()
        self.assertEqual(status, gate.FAIL)
        self.assertEqual(score, "94.999999999999999999999999999999")

    def test_excess_weight_cannot_round_down(self):
        raw = json.dumps(self.report).replace('[30, "', '[30.000000000000000001, "')
        self.report = gate.parse_report(raw)
        with self.assertRaises(ValueError):
            self.assess()

    def test_veto_and_open_issues_override_full_marks(self):
        for key in ("veto", "open"):
            with self.subTest(key=key):
                self.report[key] = ["incorrect metric"]
                self.assertEqual(self.assess()[0], gate.FAIL)
                self.report[key] = []

    def test_unverified_does_not_pass(self):
        self.report["status"] = gate.UNKNOWN
        self.assertEqual(self.assess(), (gate.UNKNOWN, None))

    def test_rejects_missing_evidence_and_mismatched_identity(self):
        for field in ("test", "counterexample", "limits", "reviewer", "version"):
            with self.subTest(field=field):
                original = self.report[field]
                self.report[field] = "" if field in ("test", "counterexample", "limits") else "another"
                with self.assertRaises(ValueError):
                    self.assess()
                self.report[field] = original
        self.report["items"][0][1] = ""
        with self.assertRaises(ValueError):
            self.assess()

    def test_ambiguous_reports_are_rejected(self):
        for raw in ('{"veto":["bad input"],"veto":[]}', '{"score":NaN}', '{"score":Infinity}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                gate.parse_report(raw)


class LocalEvidenceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.owner, self.other = str(uuid4()), str(uuid4())
        self.env = dict(os.environ, CODEX_HOME=str(root / "empty"), CODEX_THREAD_ID=self.owner)
        self.qa, self.spec, self.work = root / "qa", root / "spec.txt", root / "work.txt"
        self.spec.write_text("check total", encoding="utf-8")
        self.work.write_text("3", encoding="utf-8")
        self.invoke(0, "freeze", self.qa, "--spec", self.spec, "--weights", 30, 25, 20, 15, 10,
                    "--files", self.work)

    def invoke(self, expected, *args):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)],
                                capture_output=True, encoding="utf-8", env=self.env)
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def test_no_self_review_or_unknown_thread(self):
        for person, reason in ((self.owner, "不能自验"), (self.other, "未找到线程")):
            with self.subTest(person=person):
                result = self.invoke(2, "check", self.qa, person)
                self.assertEqual(result["status"], gate.UNKNOWN)
                self.assertIn(reason, result["reason"])

    def test_changed_standard_or_deliverable_blocks_review(self):
        for source in (self.spec, self.work):
            with self.subTest(source=source):
                old = source.read_bytes()
                source.write_bytes(old + b" changed")
                result = self.invoke(2, "check", self.qa, self.other)
                self.assertEqual(result["status"], gate.UNKNOWN)
                self.assertIn("已变化", result["reason"])
                source.write_bytes(old)


if __name__ == "__main__":
    unittest.main()
