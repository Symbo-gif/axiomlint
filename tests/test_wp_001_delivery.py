"""Author delivery guards, not an independent S2 review."""

import copy
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from axiomlint.schema import InvalidRecord, load_json, validate
from check_wp001_delivery import (
    MANIFEST, RECORD, SUPERSESSIONS, check, compare_snapshot, expected_paths, snapshot,
)
from seal_wp001_handoff import validate_run_pair, write_new, write_snapshot

DEC008 = "governance/decisions/DEC-008-amd003-control-changes.json"
APR005 = "governance/approvals/APR-005-amd003-hp-host-and-isolated-installs.json"


class DeliveryArtifactTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "repo"
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns(
            ".git", "artifacts", "__pycache__", ".venv",
        ))
        self.record = load_json(self.root / RECORD)
        self.schema = load_json(self.root / "schemas/wp001-s1-delivery.schema.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_complete_author_delivery_is_consistent_not_approved(self):
        self.assertEqual(check(self.root), [])
        self.assertEqual(self.record["readiness_approval"], "PENDING_SEPARATE_CONTEXT")
        self.assertEqual(self.record["independent_audit"], "NOT_PERFORMED")

    def test_exact_original_eight_acceptance_clauses(self):
        self.assertEqual([x["id"] for x in self.record["criteria"]],
                         [f"WP-001-C{n:02d}" for n in range(1, 9)])
        self.assertTrue(all(x["independent_assessment"] == "PENDING" for x in self.record["criteria"]))

    def test_all_new_constitutional_deliverables_have_snapshot_bytes(self):
        paths = expected_paths(self.root)
        for path in (
            "governance/standards/claim-glossary.md",
            "governance/standards/license-policy.md",
            "governance/standards/amendments-and-exceptions.md",
            "governance/decisions/authority-map.md",
        ):
            self.assertIn(path, paths)

    def test_mutable_live_status_is_not_frozen_forever(self):
        paths = expected_paths(self.root)
        self.assertNotIn("governance/sessions/index.json", paths)
        self.assertNotIn("governance/registers/findings.json", paths)
        self.assertIn("governance/execution/WP-001/S1/record.json", paths)

    def test_changed_glossary_invalidates_author_snapshot(self):
        with (self.root / "governance/standards/claim-glossary.md").open("a") as stream:
            stream.write("\nUnreviewed change\n")
        self.assertTrue(any("snapshot" in item for item in check(self.root)))

    def test_missing_license_policy_fails(self):
        (self.root / "governance/standards/license-policy.md").unlink()
        self.assertTrue(check(self.root))

    def test_missing_acceptance_clause_fails(self):
        value = copy.deepcopy(self.record)
        value["criteria"].pop()
        (self.root / RECORD).write_text(json.dumps(value))
        self.assertTrue(check(self.root))

    def test_duplicate_criterion_fails(self):
        value = copy.deepcopy(self.record)
        value["criteria"][1]["id"] = value["criteria"][0]["id"]
        (self.root / RECORD).write_text(json.dumps(value))
        self.assertTrue(check(self.root))

    def test_author_cannot_claim_independent_readiness(self):
        value = {**self.record, "readiness_approval": "APPROVED"}
        with self.assertRaises(InvalidRecord):
            validate(value, self.schema)

    def test_author_cannot_claim_s2_completed(self):
        with self.assertRaises(InvalidRecord):
            validate({**self.record, "independent_audit": "PASS"}, self.schema)

    def test_author_cannot_close_package_in_delivery_record(self):
        with self.assertRaises(InvalidRecord):
            validate({**self.record, "package_closure": "CLOSED"}, self.schema)

    def test_changed_project_license_fails(self):
        with (self.root / "LICENSE").open("a") as stream:
            stream.write("\nChanged notice\n")
        self.assertTrue(any("license" in item.lower() for item in check(self.root)))

    def test_material_inventory_is_not_full_clearance(self):
        materials = load_json(self.root / "governance/licenses/foundation-materials.json")
        schema = load_json(self.root / "schemas/wp001-materials.schema.json")
        validate(materials, schema)
        with self.assertRaises(InvalidRecord):
            validate({**materials, "release_clearance": "GRANTED"}, schema)

    def test_manifest_cannot_omit_a_required_artifact(self):
        value = load_json(self.root / MANIFEST)
        value["files"].pop()
        (self.root / MANIFEST).write_text(json.dumps(value))
        self.assertTrue(any("artifact set" in item for item in check(self.root)))

    def test_existing_snapshot_is_not_overwritten(self):
        before = (self.root / MANIFEST).read_bytes()
        with self.assertRaises(FileExistsError):
            write_snapshot(self.root)
        self.assertEqual((self.root / MANIFEST).read_bytes(), before)

    def test_missing_scope_authorization_fails(self):
        (self.root / self.record["scope_authorization"]).unlink()
        self.assertTrue(check(self.root))

    def test_frozen_brief_is_not_silently_rewritten(self):
        with (self.root / self.record["frozen_brief"]).open("a") as stream:
            stream.write("\nChanged source brief\n")
        self.assertTrue(any("Frozen S1 brief" in item for item in check(self.root)))

    def test_author_manifest_itself_is_excluded_from_its_byte_list(self):
        self.assertNotIn(MANIFEST, expected_paths(self.root))
        self.assertNotIn(SUPERSESSIONS, expected_paths(self.root))
        frozen = load_json(self.root / MANIFEST)
        current = snapshot(self.root)
        self.assertEqual([r["path"] for r in current["files"]], [r["path"] for r in frozen["files"]])
        self.assertEqual(compare_snapshot(self.root, frozen, current), [])

    def supersessions(self):
        return load_json(self.root / SUPERSESSIONS)

    def write_supersessions(self, value):
        (self.root / SUPERSESSIONS).write_text(json.dumps(value), encoding="utf-8")

    def test_every_supersession_binds_s1_bytes_and_dec008_scope(self):
        frozen = {r["path"]: r for r in load_json(self.root / MANIFEST)["files"]}
        dec = load_json(self.root / DEC008)
        scope = {item["path"]: item for item in dec["superseded_files"]}
        entries = self.supersessions()["entries"]
        self.assertEqual(len(entries), 8)
        self.assertEqual(sorted(scope), sorted(e["path"] for e in entries))
        for entry in entries:
            # A file superseded again later (DEC-011) keeps DEC-008 as its first chain link.
            first = entry["chain"][0] if "chain" in entry else {
                "authority": entry["authority"], "new_sha256": entry["current_sha256"]}
            self.assertEqual(first["authority"], DEC008)
            self.assertEqual(entry["s1_sha256"], frozen[entry["path"]]["sha256"])
            self.assertNotEqual(entry["s1_sha256"], entry["current_sha256"])
            self.assertEqual((scope[entry["path"]]["s1_sha256"], scope[entry["path"]]["current_sha256"]),
                             (entry["s1_sha256"], first["new_sha256"]))
        self.assertEqual(dec["decision_mode"], "DELEGATED_DECISION_UNDER_AMD-002")

    def test_dec011_chain_links_must_stay_unbroken(self):
        value = self.supersessions()
        entry = next(e for e in value["entries"] if e["path"] == "src/axiomlint/governance.py")
        entry["chain"][1]["previous_sha256"] = "0" * 64
        self.write_supersessions(value)
        self.assertIn("S1 supersession chain is broken or skips a link: src/axiomlint/governance.py",
                      check(self.root))

    def test_dropping_the_dec008_link_is_rejected(self):
        value = self.supersessions()
        entry = next(e for e in value["entries"] if e["path"] == "src/axiomlint/governance.py")
        del entry["chain"]
        self.write_supersessions(value)
        self.assertIn("Authorizing record scope has no matching supersession: src/axiomlint/governance.py",
                      check(self.root))

    def test_amendment_approval_is_not_supersession_authority(self):
        value = self.supersessions()
        value["entries"][0]["authority"] = APR005
        self.write_supersessions(value)
        self.assertTrue(any("supersession authority invalid" in e for e in check(self.root)))

    def write_ninth_entry(self, authority):
        frozen = {r["path"]: r for r in load_json(self.root / MANIFEST)["files"]}
        path = "governance/standards/claim-glossary.md"
        with (self.root / path).open("ab") as stream:
            stream.write(b"\nUnreviewed change\n")
        data = (self.root / path).read_bytes()
        value = self.supersessions()
        value["entries"].append({
            "path": path, "s1_sha256": frozen[path]["sha256"], "s1_bytes": frozen[path]["bytes"],
            "current_sha256": hashlib.sha256(data).hexdigest(), "current_bytes": len(data),
            "authority": authority, "reason": "fixture: not in any decision's scope",
        })
        self.write_supersessions(value)
        return path

    def test_ninth_file_outside_dec008_scope_is_rejected(self):
        path = self.write_ninth_entry(DEC008)
        self.assertIn(f"S1 supersession not in the authorizing record's scope: {path}", check(self.root))

    def test_ninth_file_citing_apr005_is_rejected(self):
        self.write_ninth_entry(APR005)
        self.assertTrue(any("supersession authority invalid" in e for e in check(self.root)))

    def test_authority_record_must_be_cited_by_approved_register_decision(self):
        rows = load_json(self.root / "governance/registers/decisions.json")
        for row in rows:
            if row["id"] == "DEC-008":
                row["evidence"] = [e for e in row["evidence"] if e != DEC008]
        (self.root / "governance/registers/decisions.json").write_text(json.dumps(rows), encoding="utf-8")
        self.assertTrue(any("no APPROVED register decision cites this record" in e
                            for e in check(self.root)))

    def test_authority_record_digest_mismatch_is_rejected(self):
        dec = load_json(self.root / DEC008)
        dec["superseded_files"][0]["current_sha256"] = "0" * 64
        (self.root / DEC008).write_text(json.dumps(dec), encoding="utf-8")
        self.assertTrue(any("digests differ from the authorizing record" in e for e in check(self.root)))

    def test_unused_scope_row_is_reported(self):
        dec = load_json(self.root / DEC008)
        dec["superseded_files"].append({"path": "LICENSE", "s1_sha256": "1" * 64, "current_sha256": "2" * 64})
        (self.root / DEC008).write_text(json.dumps(dec), encoding="utf-8")
        self.assertIn("Authorizing record scope has no matching supersession: LICENSE", check(self.root))

    def test_s1_snapshot_bytes_are_never_rewritten(self):
        frozen = load_json(self.root / MANIFEST)
        superseded = {e["path"] for e in self.supersessions()["entries"]}
        self.assertIn("governance/charter/ACTIVE-BASELINE.json", superseded)
        self.assertNotEqual(snapshot(self.root), frozen)

    def test_unlisted_change_to_snapshot_file_fails(self):
        value = self.supersessions()
        value["entries"] = [e for e in value["entries"]
                            if e["path"] != "governance/charter/ACTIVE-BASELINE.json"]
        self.write_supersessions(value)
        self.assertIn("S1 snapshot file changed without a ratified supersession: "
                      "governance/charter/ACTIVE-BASELINE.json", check(self.root))

    def test_missing_supersession_record_fails_closed(self):
        (self.root / SUPERSESSIONS).unlink()
        self.assertTrue(any("without a ratified supersession" in e for e in check(self.root)))

    def test_further_change_after_supersession_is_stale(self):
        entry = self.supersessions()["entries"][0]
        with (self.root / entry["path"]).open("ab") as stream:
            stream.write(b"\n")
        self.assertIn(f"Stale S1 supersession entry, current bytes differ: {entry['path']}",
                      check(self.root))

    def test_entry_for_unchanged_file_is_stale(self):
        value = self.supersessions()
        row = next(r for r in load_json(self.root / MANIFEST)["files"] if r["path"] == "LICENSE")
        value["entries"].append({
            "path": "LICENSE", "s1_sha256": row["sha256"], "s1_bytes": row["bytes"],
            "current_sha256": row["sha256"], "current_bytes": row["bytes"],
            "authority": value["entries"][0]["authority"], "reason": "fixture",
        })
        self.write_supersessions(value)
        self.assertIn("Stale S1 supersession entry for unchanged file: LICENSE", check(self.root))

    def test_entry_outside_snapshot_fails(self):
        value = self.supersessions()
        value["entries"].append(dict(value["entries"][0], path="tools/not-in-snapshot.py"))
        self.write_supersessions(value)
        self.assertIn("S1 supersession entry names a file outside the snapshot: "
                      "tools/not-in-snapshot.py", check(self.root))

    def test_duplicate_entry_fails(self):
        value = self.supersessions()
        value["entries"].append(dict(value["entries"][0]))
        self.write_supersessions(value)
        self.assertTrue(any("Duplicate S1 supersession" in e for e in check(self.root)))

    def test_wrong_s1_binding_fails(self):
        value = self.supersessions()
        value["entries"][0]["s1_sha256"] = "0" * 64
        self.write_supersessions(value)
        self.assertTrue(any("does not bind the S1 bytes" in e for e in check(self.root)))

    def test_unratified_authority_fails(self):
        value = self.supersessions()
        value["entries"][0]["authority"] = "governance/approvals/APR-004-wp002-activation.md"
        self.write_supersessions(value)
        self.assertTrue(any("supersession authority invalid" in e for e in check(self.root)))

    def test_snapshot_file_set_change_still_fails(self):
        (self.root / "governance/standards/new-standard.md").write_text("x\n", encoding="utf-8")
        self.assertIn("S1 artifact set/bytes/digests differ from the author snapshot", check(self.root))


class HandoffPinGuardTests(unittest.TestCase):
    def setUp(self):
        self.identity = ("1" * 40, False, "2" * 64)
        self.main = {
            "run_id": "synthetic-unit-main", "status": "PASS", "kind": "ACCEPTANCE_CANDIDATE",
            "dirty": False, "commit": "1" * 40,
            "source_tree_sha256": "2" * 64, "source_tree_after_sha256": "2" * 64,
        }
        self.clone = {**self.main, "run_id": "synthetic-unit-clone"}

    def test_pair_guard_accepts_matching_synthetic_identities(self):
        validate_run_pair(self.main, self.clone, self.identity)

    def test_pair_guard_rejects_dirty_current_source(self):
        with self.assertRaises(ValueError):
            validate_run_pair(self.main, self.clone, ("1" * 40, True, "2" * 64))

    def test_pair_guard_rejects_failed_run(self):
        with self.assertRaises(ValueError):
            validate_run_pair(self.main, {**self.clone, "status": "FAIL"}, self.identity)

    def test_pair_guard_rejects_development_run(self):
        with self.assertRaises(ValueError):
            validate_run_pair({**self.main, "kind": "DEVELOPMENT"}, self.clone, self.identity)

    def test_pair_guard_rejects_different_source(self):
        with self.assertRaises(ValueError):
            validate_run_pair(self.main, {**self.clone, "commit": "3" * 40}, self.identity)

    def test_pair_guard_rejects_different_tree(self):
        with self.assertRaises(ValueError):
            validate_run_pair(self.main, {**self.clone, "source_tree_sha256": "3" * 64}, self.identity)

    def test_pair_guard_rejects_reusing_same_run(self):
        with self.assertRaises(ValueError):
            validate_run_pair(self.main, self.main, self.identity)

    def test_pin_writer_refuses_existing_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "pin.json"
            write_new(path, b"first")
            with self.assertRaises(FileExistsError):
                write_new(path, b"replacement")
            self.assertEqual(path.read_bytes(), b"first")
