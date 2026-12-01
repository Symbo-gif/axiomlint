"""WP-002 traceability checker tests: positive, negative and inconclusive paths.

The checker runs over an in-memory view of the repository. Real files are only
read; every mutation lives in the view, so no repository copy is made.
"""

import contextlib
import copy
import hashlib
import io
import json
import unittest
from pathlib import Path

from axiomlint import cli
from axiomlint.traceability import (
    AMBIGUITY, CONFIG, HISTORY, PLAN, REQUIREMENTS, TRACE, check_model, plan_headings, row_digest,
    vague_terms,
)

ROOT = Path(__file__).resolve().parents[1]
PINNED = json.loads((ROOT / CONFIG).read_text(encoding="utf-8"))["source_plan_sha256"]


class View:
    """Read-only repository view with in-memory overrides and deletions."""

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

    def put_requirements(self, rows, rebind=True):
        """Write rows and record the new current-baseline digest (and row digests)."""
        self.put(REQUIREMENTS, rows)
        data = self.overrides[REQUIREMENTS]
        history = self.load(HISTORY)
        current = [b for b in history["baselines"] if b["status"] != "SUPERSEDED"][0]
        current["sha256"], current["bytes"] = hashlib.sha256(data).hexdigest(), len(data)
        if rebind:
            by_id = {r["id"]: r for r in rows}
            for change in history["transitions"][-1]["changes"]:
                if change["id"] in by_id and change["change"] in ("ADDED", "MODIFIED"):
                    change["current_sha256"] = row_digest(by_id[change["id"]])
        self.put(HISTORY, history)

    def check(self):
        return check_model(self.read_file, self.file_exists, PINNED)


def has(result, prefix, fragment=""):
    return any(e.startswith(prefix) and fragment in e for e in result.errors)


class RepositoryBaselineTests(unittest.TestCase):
    def test_repository_has_no_errors_and_open_decisions_make_it_inconclusive(self):
        result = View().check()
        self.assertEqual(result.errors, ())
        self.assertEqual(result.verdict, "INCONCLUSIVE")
        self.assertEqual(len(result.open_decisions), 23)

    def test_every_plan_heading_has_a_row(self):
        view = View()
        headings = plan_headings(view.read_file(PLAN).decode("utf-8"))
        rows = view.load(TRACE)["plan_sections"]
        self.assertEqual([r["heading"] for r in rows], headings)
        self.assertTrue(all(r["requirements"] or r["reason"] for r in rows))

    def test_every_package_owns_a_requirement(self):
        view = View()
        index = view.load("governance/work-packages/index.json")
        rows = view.load(REQUIREMENTS)
        self.assertEqual({w["id"] for w in index} - {r["package"] for r in rows}, set())

    def test_vague_matching_is_whole_word(self):
        self.assertEqual(vague_terms("misleading output"), [])
        self.assertEqual(vague_terms("compare with Leading systems"), ["leading"])


class NegativeTests(unittest.TestCase):
    def setUp(self):
        self.view = View()
        self.rows = self.view.load(REQUIREMENTS)
        self.trace = self.view.load(TRACE)

    def row(self, rid):
        return next(r for r in self.rows if r["id"] == rid)

    def test_duplicate_requirement_id(self):
        self.rows.append(copy.deepcopy(self.row("REQ-FUNC-002")))
        self.view.put_requirements(self.rows)
        self.assertTrue(has(self.view.check(), "duplicate:", "REQ-FUNC-002"))

    def test_duplicate_ambiguity_id(self):
        self.trace["ambiguities"].append(copy.deepcopy(self.trace["ambiguities"][0]))
        self.view.put(TRACE, self.trace)
        self.assertTrue(has(self.view.check(), "duplicate:", "AMB-001"))

    def test_mandatory_requirement_without_source_is_orphan(self):
        self.row("REQ-FUNC-002")["source_sections"] = []
        self.view.put_requirements(self.rows)
        self.assertTrue(has(self.view.check(), "orphan:", "REQ-FUNC-002"))

    def test_implemented_requirement_without_evidence_is_orphan(self):
        self.row("REQ-TRACE-006")["evidence"] = []
        self.view.put_requirements(self.rows)
        self.assertTrue(has(self.view.check(), "orphan:", "IMPLEMENTED REQ-TRACE-006"))

    def test_placeholder_owner(self):
        self.row("REQ-FUNC-002")["owner"] = "TBD"
        self.view.put_requirements(self.rows)
        self.assertTrue(has(self.view.check(), "missing-owner:", "REQ-FUNC-002"))

    def test_untestable_wording_without_ambiguity_entry(self):
        self.row("REQ-FUNC-002")["statement"] += " The output is robust."
        self.view.put_requirements(self.rows)
        result = self.view.check()
        self.assertTrue(has(result, "untestable:", "REQ-FUNC-002"))
        self.assertEqual(result.verdict, "FAIL")

    def test_deleted_evidence_file(self):
        self.view.deleted.add("tests/test_schema.py")
        self.assertTrue(has(self.view.check(), "deleted-evidence:", "tests/test_schema.py"))

    def test_unsafe_evidence_path(self):
        self.row("REQ-FUNC-002")["evidence"] = ["../outside.txt"]
        self.view.put_requirements(self.rows)
        self.assertTrue(has(self.view.check(), "deleted-evidence:", "invalid evidence path"))

    def test_indexed_evidence_nobody_cites(self):
        self.trace["evidence"].append({"path": "README.md", "requirements": ["REQ-FUNC-002"]})
        self.view.put(TRACE, self.trace)
        self.assertTrue(has(self.view.check(), "orphan-evidence:", "README.md"))

    def test_nonexistent_package(self):
        self.row("REQ-FUNC-002")["package"] = "WP-099"
        self.view.put_requirements(self.rows)
        self.assertTrue(has(self.view.check(), "nonexistent-package:", "WP-099"))

    def test_section_missing_reverse_link(self):
        section = next(s for s in self.trace["plan_sections"] if "REQ-FUNC-002" in s["requirements"])
        section["requirements"].remove("REQ-FUNC-002")
        self.view.put(TRACE, self.trace)
        self.assertTrue(has(self.view.check(), "missing-reverse-link:", "REQ-FUNC-002 cites"))

    def test_package_row_missing_owned_requirement(self):
        prow = next(p for p in self.trace["packages"] if p["package"] == "WP-035")
        prow["owned"].remove("REQ-FUNC-002")
        self.view.put(TRACE, self.trace)
        self.assertTrue(has(self.view.check(), "missing-reverse-link:", "WP-035 row omits owned REQ-FUNC-002"))

    def test_governing_list_must_match_index(self):
        prow = next(p for p in self.trace["packages"] if p["package"] == "WP-002")
        prow["governing"] = ["REQ-GOV-001", "REQ-TRACE-001"]
        self.view.put(TRACE, self.trace)
        self.assertTrue(has(self.view.check(), "missing-reverse-link:", "WP-002 governing"))

    def test_evidence_index_mismatch(self):
        self.trace["evidence"][0]["requirements"].append("REQ-FUNC-002")
        self.view.put(TRACE, self.trace)
        self.assertTrue(has(self.view.check(), "missing-reverse-link:", "evidence"))

    def test_missing_plan_section_row(self):
        del self.trace["plan_sections"][3]
        self.view.put(TRACE, self.trace)
        self.assertTrue(has(self.view.check(), "plan-coverage:", "missing"))

    def test_changed_plan_bytes(self):
        self.view.overrides[PLAN] = self.view.read_file(PLAN) + b"\nextra\n"
        self.assertTrue(has(self.view.check(), "plan-coverage:", "pinned plan digest"))

    def test_unknown_cited_heading(self):
        self.row("REQ-FUNC-002")["source_sections"] = ["No such heading"]
        self.view.put_requirements(self.rows)
        self.assertTrue(has(self.view.check(), "plan-coverage:", "unknown plan section"))

    def test_non_normative_row_needs_reason(self):
        section = next(s for s in self.trace["plan_sections"] if s["disposition"] == "NON_NORMATIVE")
        section["reason"] = ""
        self.view.put(TRACE, self.trace)
        self.assertTrue(has(self.view.check(), "plan-coverage:", "non-normative"))

    def test_ambiguity_not_described_in_review(self):
        text = self.view.read_file(AMBIGUITY).decode("utf-8").replace("AMB-007", "AMB-0O7")
        self.view.overrides[AMBIGUITY] = text.encode("utf-8")
        self.assertTrue(has(self.view.check(), "ambiguity:", "AMB-007 is not described"))

    def test_review_mentions_unknown_ambiguity(self):
        self.view.overrides[AMBIGUITY] = self.view.read_file(AMBIGUITY) + b"\nAMB-999\n"
        self.assertTrue(has(self.view.check(), "ambiguity:", "unknown AMB-999"))

    def test_open_ambiguity_with_resolution(self):
        self.trace["ambiguities"][0]["resolution"] = "decided"
        self.view.put(TRACE, self.trace)
        self.assertTrue(has(self.view.check(), "ambiguity:", "already carries a resolution"))

    def test_resolved_ambiguity_needs_existing_decision_record(self):
        amb = self.trace["ambiguities"][0]
        amb.update(status="RESOLVED", resolution="Option 1", decision_ref="governance/approvals/APR-999.md")
        self.view.put(TRACE, self.trace)
        self.assertTrue(has(self.view.check(), "ambiguity:", "does not exist"))

    def test_duplicate_json_key_is_malformed(self):
        data = self.view.read_file(TRACE).replace(b'"kind":', b'"kind": "X", "kind":', 1)
        self.view.overrides[TRACE] = data
        self.assertTrue(has(self.view.check(), "malformed:", "duplicate JSON key"))

    def test_missing_traceability_file_is_malformed(self):
        self.view.deleted.add(TRACE)
        result = self.view.check()
        self.assertTrue(has(result, "malformed:", TRACE))
        self.assertEqual(result.verdict, "FAIL")

    def test_row_missing_schema_field_is_malformed(self):
        del self.row("REQ-FUNC-002")["statement"]
        self.view.put_requirements(self.rows)
        self.assertTrue(has(self.view.check(), "malformed:"))


class InconclusiveTests(unittest.TestCase):
    def setUp(self):
        self.view = View()
        self.rows = self.view.load(REQUIREMENTS)
        self.trace = self.view.load(TRACE)

    def resolve(self, amb):
        rid = amb["requirements"][0]
        row = next(r for r in self.rows if r["id"] == rid)
        row["statement"] = f"Resolved by the recorded decision for {amb['id']}; see its decision record."
        # Acceptance and verification text are scanned too (FIND-WP002-S2-007).
        row["acceptance"] = f"Meets the criterion fixed by the decision record for {amb['id']}."
        if vague_terms(row["verification"]):
            row["verification"] = "Per the decision record"
        row["human_decision"] = "NONE"
        amb.update(status="RESOLVED", resolution=amb["options"][0],
                   decision_ref="governance/approvals/APR-006-wp002-s1-scope.md")

    def test_vague_requirement_with_open_entry_is_inconclusive_not_pass(self):
        result = self.view.check()
        self.assertEqual(result.errors, ())
        self.assertIn("AMB-001", result.open_decisions)
        self.assertNotEqual(result.verdict, "PASS")

    def test_awaiting_decision_cannot_be_implemented(self):
        rid = self.trace["ambiguities"][0]["requirements"][0]
        row = next(r for r in self.rows if r["id"] == rid)
        row["status"], row["evidence"] = "IMPLEMENTED", ["README.md"]
        self.trace["evidence"].append({"path": "README.md", "requirements": [rid]})
        self.view.put(TRACE, self.trace)
        self.view.put_requirements(self.rows)
        result = self.view.check()
        self.assertTrue(has(result, "ambiguity:", f"{rid} awaits a human decision"))
        self.assertEqual(result.verdict, "FAIL")

    def test_required_decision_without_entry_fails(self):
        self.trace["ambiguities"] = self.trace["ambiguities"][1:]
        self.view.put(TRACE, self.trace)
        self.view.overrides[AMBIGUITY] = self.view.read_file(AMBIGUITY).replace(b"AMB-001", b"(removed)")
        result = self.view.check()
        self.assertTrue(has(result, "ambiguity:", "has no open ambiguity entry"))

    def test_one_resolution_leaves_the_rest_open(self):
        self.resolve(self.trace["ambiguities"][0])
        self.view.put(TRACE, self.trace)
        self.view.put_requirements(self.rows)
        result = self.view.check()
        self.assertEqual(result.errors, ())
        self.assertEqual(len(result.open_decisions), 22)
        self.assertEqual(result.verdict, "INCONCLUSIVE")

    def test_all_resolutions_give_pass(self):
        for amb in self.trace["ambiguities"]:
            self.resolve(amb)
        self.view.put(TRACE, self.trace)
        self.view.put_requirements(self.rows)
        result = self.view.check()
        self.assertEqual(result.errors, ())
        self.assertEqual(result.verdict, "PASS")


class CliTests(unittest.TestCase):
    def test_governance_check_reports_traceability_without_approval(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main(["governance", "check", "--root", str(ROOT)])
        report = json.loads(out.getvalue())
        self.assertEqual(report["traceability"], "INCONCLUSIVE")
        self.assertEqual(report["traceability_errors"], [])
        self.assertEqual(len(report["open_human_decisions"]), 23)
        self.assertIs(report["approval_or_closure"], False)
        self.assertEqual(code, 1 if report["errors"] else 0)


if __name__ == "__main__":
    unittest.main()
