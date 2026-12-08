"""Exercise the two independently portable email-review CLIs."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "application-email.json"
COMPLIANCE = ROOT / "skills" / "application-email-compliance" / "scripts" / "check_email.py"
READINESS = ROOT / "skills" / "application-email-readiness" / "scripts" / "review_email.py"


class ApplicationEmailTests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(DEMO.read_text(encoding="utf-8"))

    def run_payload(self, script, data=None, *, raw=None):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.json"
            path.write_bytes(raw if raw is not None else json.dumps(data).encode())
            return subprocess.run([sys.executable, "-B", str(script), str(path)], capture_output=True)

    def output(self, script):
        result = self.run_payload(script, self.record)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        return result.stdout.decode()

    def make_ready(self):
        self.record["draft"]["draft_id"] = "OPS-24-R3"
        self.record["draft"]["attachments"].append({"id": "work-sample", "filename": "Work-sample.pdf"})
        self.record["review"]["draft_id"] = "OPS-24-R3"
        self.record["review"]["claims_approved"] = True
        self.record["review"]["approved_attachments"] = copy.deepcopy(self.record["draft"]["attachments"])

    def test_examples_are_exact(self):
        for script, expected in ((COMPLIANCE, "compliance.md"), (READINESS, "readiness.md")):
            with self.subTest(script=script):
                result = self.run_payload(script, self.record)
                self.assertEqual(result.returncode, 0)
                self.assertEqual(result.stdout, (ROOT / "examples" / expected).read_bytes())

    def test_optional_absence_does_not_block_ready_draft(self):
        self.make_ready()
        report = self.output(READINESS)
        self.assertIn("Ready for manual send", report)
        self.assertIn("| Material `references` | Absent |", report)

    def test_recipient_case_rules(self):
        self.assertIn("| Recipient | Match |", self.output(COMPLIANCE))
        self.record["draft"]["recipient"] = "Apply@ASTER-STATION.example"
        self.assertIn("| Recipient | Mismatch |", self.output(COMPLIANCE))

    def test_subject_marker_boundaries(self):
        for subject in ("OPS-240", "OPS-24-new", "préOPS-24", "OPS-24_2"):
            with self.subTest(subject=subject):
                self.record["draft"]["subject"] = subject
                self.assertIn("| Subject | Mismatch |", self.output(COMPLIANCE))
        self.record["draft"]["subject"] = "Application (OPS-24)/review"
        self.assertIn("| Subject | Match |", self.output(COMPLIANCE))

    def test_exact_subject_preserves_case_and_spaces(self):
        self.record["instructions"]["subject"] = {"mode": "exact", "value": "OPS-24 "}
        self.record["draft"]["subject"] = "OPS-24"
        self.assertIn("| Subject | Mismatch |", self.output(COMPLIANCE))
        self.record["draft"]["subject"] = "OPS-24 "
        self.assertIn("| Subject | Match |", self.output(COMPLIANCE))

    def test_subject_any_still_needs_recorded_nonempty_value(self):
        self.record["instructions"]["subject"] = {"mode": "any"}
        for value, expected in ((None, "Unrecorded draft"), ("", "Missing"), ("Application", "Match")):
            with self.subTest(value=value):
                self.record["draft"]["subject"] = value
                self.assertIn(f"| Subject | {expected} |", self.output(COMPLIANCE))

    def test_unrecorded_instructions_and_manifest_remain_distinct(self):
        self.record["instructions"]["recipient"] = None
        self.record["draft"]["subject"] = ""
        self.record["draft"]["attachments"] = None
        report = self.output(COMPLIANCE)
        self.assertIn("| Recipient | Unrecorded instructions |", report)
        self.assertIn("| Subject | Missing |", report)
        self.assertIn("| Attachment manifest | Unrecorded draft |", report)
        self.assertNotIn("Missing required", report)

    def test_forbidden_unexpected_filename_mismatch_and_missing(self):
        self.record["draft"]["attachments"] = [
            {"id": "resume", "filename": "resume-OPS-24.pdf"},
            {"id": "identity-scan", "filename": "Mock.pdf"},
            {"id": "extra", "filename": "Mock-extra.pdf"},
        ]
        report = self.output(COMPLIANCE)
        for key, status in (("resume", "Filename mismatch"), ("identity-scan", "Forbidden"),
                            ("work-sample", "Missing required"), ("extra", "Unexpected")):
            self.assertIn(f"| Material `{key}` | {status} |", report)

    def test_mismatched_review_does_not_grant_approvals(self):
        self.make_ready()
        self.record["review"]["draft_id"] = "OPS-24-R2"
        report = self.output(READINESS)
        self.assertIn("| Review scope | Mismatch |", report)
        self.assertNotIn("| Approved |", report)
        self.assertNotIn("Ready for manual send", report)

    def test_changed_material_filename_and_stale_approval(self):
        self.make_ready()
        self.record["draft"]["attachments"][1]["filename"] = "Different.pdf"
        self.record["review"]["approved_attachments"].append({"id": "references", "filename": "References.pdf"})
        report = self.output(READINESS)
        self.assertIn("| Approval for `work-sample` | Filename mismatch |", report)
        self.assertIn("| Approval for `references` | Stale approval |", report)
        self.assertNotIn("Ready for manual send", report)

    def test_claim_approval_and_material_approval_are_independent(self):
        self.make_ready()
        self.record["review"]["claims_approved"] = False
        self.record["review"]["approved_attachments"].pop()
        report = self.output(READINESS)
        self.assertIn("| Claims in the email body | Not approved |", report)
        self.assertIn("| Approval for `work-sample` | Unrecorded |", report)
        self.assertIn("2 open checks", report)

    def test_invalid_markup_paths_or_addresses_are_not_echoed(self):
        for field in ("filename", "recipient"):
            with self.subTest(field=field):
                draft = copy.deepcopy(self.record)
                if field == "filename":
                    draft["draft"]["attachments"][0][field] = "../SENTINEL"
                else:
                    draft["draft"][field] = "SENTINEL <apply@aster-station.example>"
                for script in (COMPLIANCE, READINESS):
                    result = self.run_payload(script, draft)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, b"")
                    self.assertNotIn(b"SENTINEL", result.stderr)

    def test_duplicate_keys_and_invalid_utf8_fail_cleanly(self):
        for sample in (b'{"SENTINEL": 1,"SENTINEL": 2}', b'\xff'):
            for script in (COMPLIANCE, READINESS):
                result = self.run_payload(script, raw=sample)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertNotIn(b"SENTINEL", result.stderr)

    def test_portable_validation_modules_are_identical(self):
        self.assertEqual(COMPLIANCE.with_name("email_check.py").read_bytes(),
                         READINESS.with_name("email_check.py").read_bytes())


if __name__ == "__main__":
    unittest.main()
