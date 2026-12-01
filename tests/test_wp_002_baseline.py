"""WP-002 baseline change-control tests over an in-memory repository view."""

import copy
import hashlib
import json
import unittest
from pathlib import Path

from axiomlint.schema import load_json, validate
from axiomlint.traceability import CONFIG, HISTORY, REQUIREMENTS, TRACE, check_model, row_digest

ROOT = Path(__file__).resolve().parents[1]
PINNED = json.loads((ROOT / CONFIG).read_text(encoding="utf-8"))["source_plan_sha256"]
PRIOR = "governance/requirements/baselines/requirements-0.1.json"


class View:
    def __init__(self):
        self.overrides = {}
        self.deleted = set()

    def read_file(self, path):
        if path in self.deleted:
            return None
        if path in self.overrides:
            return self.overrides[path]
        target = ROOT / path
        return target.read_bytes() if target.is_file() else None

    def file_exists(self, path):
        return self.read_file(path) is not None

    def load(self, path):
        return json.loads(self.read_file(path).decode("utf-8"))

    def put(self, path, value):
        self.overrides[path] = (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

    def check(self):
        return check_model(self.read_file, self.file_exists, PINNED)


def errors(result, prefix):
    return [e for e in result.errors if e.startswith(prefix)]


class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.view = View()
        self.rows = self.view.load(REQUIREMENTS)
        self.history = self.view.load(HISTORY)
        self.changes = self.history["transitions"][-1]["changes"]

    def row(self, rid):
        return next(r for r in self.rows if r["id"] == rid)

    def change(self, rid):
        return next(c for c in self.changes if c["id"] == rid)

    def commit(self, rebind=True):
        """Store rows and history; the current baseline digest always matches the rows."""
        self.view.put(REQUIREMENTS, self.rows)
        data = self.view.overrides[REQUIREMENTS]
        current = [b for b in self.history["baselines"] if b["status"] != "SUPERSEDED"]
        if current:
            current[0]["sha256"], current[0]["bytes"] = hashlib.sha256(data).hexdigest(), len(data)
        if rebind:
            by_id = {r["id"]: r for r in self.rows}
            for c in self.changes:
                if c["id"] in by_id and c["change"] in ("ADDED", "MODIFIED"):
                    c["current_sha256"] = row_digest(by_id[c["id"]])
        self.view.put(HISTORY, self.history)
        return self.view.check()

    # Positive.
    def test_prior_baseline_is_retained_and_valid_under_its_own_schema(self):
        data = self.view.read_file(PRIOR)
        entry = self.history["baselines"][0]
        self.assertEqual((hashlib.sha256(data).hexdigest(), len(data)), (entry["sha256"], entry["bytes"]))
        schema = load_json(ROOT / "schemas/requirement-0.1.schema.json")
        prior = json.loads(data)
        for row in prior:
            validate(row, schema)
        self.assertEqual(len(prior), 16)

    def test_seed_rows_keep_every_prior_value(self):
        prior = {r["id"]: r for r in json.loads(self.view.read_file(PRIOR))}
        for rid, old in prior.items():
            new = self.row(rid)
            self.assertEqual({k: new[k] for k in old}, old, rid)

    def test_recorded_history_passes_change_control(self):
        result = self.view.check()
        self.assertEqual(errors(result, "change-control:"), [])

    def test_declared_retirement_passes_change_control(self):
        old = self.row("REQ-PRIV-001")
        prior = {r["id"]: r for r in json.loads(self.view.read_file(PRIOR))}
        self.rows.remove(old)
        c = self.change("REQ-PRIV-001")
        c.update(change="RETIRED", current_sha256="", prior_sha256=row_digest(prior["REQ-PRIV-001"]),
                 reason="Test retirement")
        result = self.commit()
        self.assertEqual(errors(result, "change-control:"), [])

    def test_declared_evidence_removal_passes(self):
        self.row("REQ-GOV-001")["evidence"].remove("tests/test_governance.py")
        self.change("REQ-GOV-001")["evidence_removed"] = [{"path": "tests/test_governance.py", "reason": "Test"}]
        result = self.commit()
        self.assertEqual(errors(result, "change-control:"), [])
        self.assertFalse([e for e in result.errors if "dropped evidence" in e])

    # Negative.
    def test_unrecorded_edit_changes_current_digest(self):
        self.row("REQ-FUNC-002")["rationale"] += " edited"
        self.view.put(REQUIREMENTS, self.rows)
        result = self.view.check()
        self.assertTrue(any("differs from the current baseline digest" in e for e in errors(result, "change-control:")))

    def test_tampered_prior_baseline(self):
        self.view.overrides[PRIOR] = self.view.read_file(PRIOR).replace(b"REQ-GOV-001", b"REQ-GOV-901", 1)
        result = self.view.check()
        self.assertTrue(any("bytes differ" in e for e in errors(result, "change-control:")))

    def test_missing_prior_baseline(self):
        self.view.deleted.add(PRIOR)
        result = self.view.check()
        self.assertTrue(any("is missing" in e for e in errors(result, "change-control:")))

    def test_silent_drop(self):
        self.rows.remove(self.row("REQ-PRIV-001"))
        self.changes.remove(self.change("REQ-PRIV-001"))
        result = self.commit()
        self.assertTrue(any("REQ-PRIV-001 dropped" in e for e in errors(result, "change-control:")))

    def test_silent_title_change(self):
        self.row("REQ-PRIV-001")["title"] = "Different meaning"
        self.changes.remove(self.change("REQ-PRIV-001"))
        result = self.commit()
        self.assertTrue(any("REQ-PRIV-001 title changed" in e for e in errors(result, "change-control:")))

    def test_modified_entry_must_bind_digests(self):
        self.row("REQ-PRIV-001")["title"] = "Different meaning"
        result = self.commit(rebind=False)
        self.assertTrue(any("MODIFIED REQ-PRIV-001 does not bind" in e for e in errors(result, "change-control:")))

    def test_added_row_without_entry(self):
        new = copy.deepcopy(self.row("REQ-FUNC-002"))
        new["id"] = "REQ-FUNC-900"
        self.rows.append(new)
        self.trace_add_owned("WP-035", "REQ-FUNC-900", new["source_sections"])
        result = self.commit()
        self.assertTrue(any("REQ-FUNC-900 added without an ADDED entry" in e for e in errors(result, "change-control:")))

    def trace_add_owned(self, package, rid, sections):
        trace = self.view.load(TRACE)
        next(p for p in trace["packages"] if p["package"] == package)["owned"].append(rid)
        for s in trace["plan_sections"]:
            if s["heading"] in sections:
                s["requirements"].append(rid)
        self.view.put(TRACE, trace)

    def test_id_reuse_after_retirement(self):
        self.history["transitions"].insert(0, {
            "from_version": "0.0", "to_version": "0.1", "decision_refs": [],
            "changes": [{"id": "REQ-FUNC-002", "change": "RETIRED", "prior_sha256": "0" * 64,
                         "current_sha256": "", "reason": "old", "evidence_removed": []}]})
        result = self.commit()
        self.assertTrue(any("retired ID REQ-FUNC-002 is reused" in e for e in errors(result, "change-control:")))

    def test_undeclared_evidence_removal(self):
        self.row("REQ-GOV-001")["evidence"].remove("tests/test_governance.py")
        result = self.commit()
        self.assertTrue(any("REQ-GOV-001 dropped evidence tests/test_governance.py" in e
                            for e in errors(result, "deleted-evidence:")))

    def test_declared_removal_that_did_not_happen(self):
        self.change("REQ-GOV-001")["evidence_removed"] = [{"path": "tests/test_governance.py", "reason": "x"}]
        result = self.commit()
        self.assertTrue(any("declares removal" in e for e in errors(result, "change-control:")))

    def test_missing_decision_record(self):
        self.history["baselines"][0]["decision_refs"].append("governance/approvals/APR-999-missing.md")
        result = self.commit()
        self.assertTrue(any("APR-999-missing.md does not exist" in e for e in errors(result, "change-control:")))

    def test_superseded_baseline_needs_decision_history(self):
        self.history["baselines"][0]["decision_refs"] = []
        result = self.commit()
        self.assertTrue(any("no decision history" in e for e in errors(result, "change-control:")))

    def test_exactly_one_current_baseline(self):
        self.history["baselines"][0]["status"] = "DRAFT"
        self.history["baselines"][0]["superseded_by"] = ""
        result = self.commit()
        self.assertTrue(any("exactly one current baseline" in e for e in errors(result, "change-control:")))

    def test_change_without_reason(self):
        self.change("REQ-FUNC-002")["reason"] = ""
        result = self.commit()
        self.assertTrue(any("ADDED REQ-FUNC-002 has no reason" in e for e in errors(result, "change-control:")))


if __name__ == "__main__":
    unittest.main()
