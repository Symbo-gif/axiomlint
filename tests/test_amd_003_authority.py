"""AMD-003 amendment binding checks; neither principal authentication nor S2."""

import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from axiomlint.authority import ACTIVE, AMENDMENT_SCHEMA, check_ratification
from axiomlint.schema import InvalidRecord, load_json, validate

ROOT = Path(__file__).resolve().parents[1]
AMD = "governance/charter/AMD-003-hp-verification-host.md"
APR = "governance/approvals/APR-005-amd003-hp-host-and-isolated-installs.json"


class AmendmentAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "repo"
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns(
            ".git", "artifacts", "__pycache__", ".venv",
        ))
        self.config = load_json(self.root / "config/project.json")

    def tearDown(self):
        self.tmp.cleanup()

    def active(self):
        return load_json(self.root / ACTIVE)

    def write_active(self, value):
        (self.root / ACTIVE).write_text(json.dumps(value), encoding="utf-8")

    def rewrite_record(self, change):
        record = load_json(self.root / APR)
        change(record)
        path = self.root / APR
        path.write_text(json.dumps(record), encoding="utf-8")
        active = self.active()
        active["amendments"][0]["approval_record_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.write_active(active)

    def problems(self):
        return check_ratification(self.root, self.config)

    def test_amd003_is_bound_to_actual_principal_record(self):
        self.assertEqual(self.problems(), [])
        row = self.active()["amendments"][0]
        self.assertEqual((row["id"], row["path"], row["approval_record"]), ("AMD-003", AMD, APR))
        record = load_json(self.root / APR)
        validate(record, load_json(self.root / AMENDMENT_SCHEMA))
        self.assertEqual(record["decision_mode"], "ACTUAL_PRINCIPAL_USER_RESPONSE")
        self.assertFalse(record["principal_reviewed_amendment_text"])
        self.assertEqual(record["response_time_precision"], "MINUTE")
        self.assertEqual([d["answer"] for d in record["decisions"]],
                         ["Use the HP PC", "Yes, isolated installs"])
        self.assertIn("WINDOWS_SUPPORTED_PLATFORM_CLAIM", record["not_approved"])
        self.assertIn("SYSTEM_WIDE_INSTALLATION", record["not_approved"])

    def test_apr001_targets_are_not_rewritten(self):
        targets = [t["path"] for t in self.active()["targets"]]
        self.assertNotIn(AMD, targets)
        apr001 = load_json(self.root / self.active()["approval_record"])
        self.assertEqual(self.active()["targets"], apr001["targets"])

    def test_tampered_amendment_text_fails(self):
        with (self.root / AMD).open("ab") as stream:
            stream.write(b"\nUnratified extra clause\n")
        self.assertIn(f"Ratified amendment digest mismatch: {AMD}", self.problems())

    def test_tampered_approval_record_fails(self):
        with (self.root / APR).open("ab") as stream:
            stream.write(b" ")
        self.assertTrue(any("approval record digest mismatch" in p for p in self.problems()))

    def test_approval_bound_to_other_amendment_fails(self):
        self.rewrite_record(lambda r: r["amendment"].update(sha256="0" * 64))
        self.assertTrue(any("does not bind this amendment identity" in p for p in self.problems()))

    def test_approval_naming_other_amendment_id_fails(self):
        self.rewrite_record(lambda r: r["amendment"].update(id="AMD-004"))
        self.assertTrue(any("does not bind this amendment identity" in p for p in self.problems()))

    def test_non_principal_approver_fails(self):
        self.rewrite_record(lambda r: r.update(principal="Computer assistant"))
        self.assertTrue(any("approver is not the principal" in p for p in self.problems()))

    def test_delegated_decision_mode_fails_schema(self):
        self.rewrite_record(lambda r: r.update(decision_mode="DELEGATED_AGENT_DECISION"))
        self.assertTrue(any("Ratification" in p for p in self.problems()))

    def test_signature_claim_cannot_be_asserted(self):
        record = load_json(self.root / APR)
        record["signature_claim"] = "SIGNED"
        with self.assertRaises(InvalidRecord):
            validate(record, load_json(self.root / AMENDMENT_SCHEMA))

    def test_duplicate_amendment_fails(self):
        active = self.active()
        active["amendments"].append(dict(active["amendments"][0]))
        self.write_active(active)
        self.assertTrue(any("Duplicate amendment AMD-003" in p for p in self.problems()))

    def test_amendment_reusing_a_baseline_target_fails(self):
        active = self.active()
        active["amendments"][0]["path"] = active["targets"][1]["path"]
        self.write_active(active)
        self.assertTrue(any("Duplicate amendment" in p for p in self.problems()))

    def test_missing_amendments_list_fails_schema(self):
        active = self.active()
        del active["amendments"]
        self.write_active(active)
        self.assertNotEqual(self.problems(), [])

    def test_missing_amendment_file_fails(self):
        (self.root / AMD).unlink()
        self.assertTrue(any("Ratification" in p for p in self.problems()))


if __name__ == "__main__":
    unittest.main()
