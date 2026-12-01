"""WP-002 S3 regression tests for the WP-001 S1 supersession chain (DEC-013).

FIND-WP002-S2-002 (authority records sealed at first use), -003 (governance.py
compared with the DEC-008 bytes), -004 (schema-invalid approved authority
records fail closed) and -006 (approved rollback links). Synthetic fixtures are
tiny temporary trees; the C03-style case uses a copy of the repository.
Author tests, not an independent review.
"""

import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from axiomlint.schema import InvalidRecord, load_json, validate  # noqa: E402
from check_wp001_delivery import (  # noqa: E402
    MANIFEST, SEAL, SUPERSESSIONS, check, compare_snapshot,
)

S1 = "a" * 64
MID = "b" * 64
NEW = "c" * 64
HEADER = {"schema_version": "0.1", "kind": "WP001_S1_ARTIFACTS", "omits": "fixture"}
DEC008 = "governance/decisions/DEC-008-amd003-control-changes.json"
GOVERNANCE_PY = "src/axiomlint/governance.py"
DEC008_GOVERNANCE_SHA256 = "1fe471e04ebb01b34caf0547f42f0a59b9222e9984a266de9cefaf254bf2e776"
DEC008_MAP_LINE = 'LOCAL_RUN_SCHEMAS = {"0.2": "local-run-0.2", "0.3": "local-run-0.3", "0.4": "local-run"}'
DEC011_MAP_LINE = ('LOCAL_RUN_SCHEMAS = {"0.2": "local-run-0.2", "0.3": "local-run-0.3", '
                   '"0.4": "local-run-0.4", "0.5": "local-run"}')


def auth(dec_id: str) -> str:
    return f"governance/decisions/{dec_id}.json"


class Fixture(unittest.TestCase):
    """DEC-901 grants S1 -> MID, DEC-902 grants S1 -> NEW; both sealed."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "schemas").mkdir()
        for name in ("wp001-supersessions", "wp001-supersessions-0.1", "wp001-supersessions-0.2",
                     "supersession-authority", "wp001-authority-seal"):
            shutil.copy(ROOT / "schemas" / f"{name}.schema.json", self.root / "schemas")
        (self.root / "governance/registers").mkdir(parents=True)
        (self.root / "governance/decisions").mkdir(parents=True)
        (self.root / Path(SUPERSESSIONS).parent).mkdir(parents=True)
        self.decisions: list[dict] = []
        self.write_authority("DEC-901", [{"path": "f.py", "s1_sha256": S1, "current_sha256": MID}])
        self.write_authority("DEC-902", [{"path": "f.py", "s1_sha256": S1, "current_sha256": NEW}])
        self.seal()
        self.entry = {
            "path": "f.py", "s1_sha256": S1, "s1_bytes": 1, "current_sha256": NEW, "current_bytes": 3,
            "authority": auth("DEC-902"), "reason": "fixture",
            "chain": [
                {"authority": auth("DEC-901"), "previous_authority": MANIFEST,
                 "previous_sha256": S1, "new_sha256": MID},
                {"authority": auth("DEC-902"), "previous_authority": auth("DEC-901"),
                 "previous_sha256": MID, "new_sha256": NEW},
            ],
        }
        self.frozen = dict(HEADER, files=[{"path": "f.py", "sha256": S1, "bytes": 1}])
        self.current = dict(HEADER, files=[{"path": "f.py", "sha256": NEW, "bytes": 3}])

    def tearDown(self):
        self.tmp.cleanup()

    def write_authority(self, dec_id: str, rows: list[dict], raw: bytes | None = None) -> None:
        record = {
            "schema_version": "0.1", "id": dec_id, "decision": "APPROVED",
            "decision_mode": "DELEGATED_DECISION_UNDER_AMD-002", "decided_by": "fixture",
            "recorded_by": "fixture", "delegation_basis": "governance/decisions/delegated-authority.json",
            "conversation": "fixture", "decision_text": "fixture",
            "basis_review": {"path": "fixture.md", "commit": "0" * 40},
            "superseded_files": rows, "not_approved": ["everything else"],
            "signature_claim": "NO_ELECTRONIC_SIGNATURE_ASSERTED",
        }
        data = raw if raw is not None else json.dumps(record).encode("utf-8")
        (self.root / auth(dec_id)).write_bytes(data)
        self.decisions = [d for d in self.decisions if d["id"] != dec_id]
        self.decisions.append({"id": dec_id, "status": "APPROVED", "evidence": [auth(dec_id)]})
        (self.root / "governance/registers/decisions.json").write_text(json.dumps(self.decisions), encoding="utf-8")

    def seal(self, ids: tuple[str, ...] = ("DEC-901", "DEC-902")) -> None:
        records = []
        for dec_id in ids:
            data = (self.root / auth(dec_id)).read_bytes()
            records.append({"path": auth(dec_id), "sha256": hashlib.sha256(data).hexdigest(),
                            "bytes": len(data), "first_used": "fixture"})
        seal = {"schema_version": "0.1", "kind": "WP001_S1_AUTHORITY_SEAL",
                "decision": "governance/decisions/DEC-013-authority-seal-and-rollback.json", "records": records}
        (self.root / SEAL).write_text(json.dumps(seal), encoding="utf-8")

    def run_check(self, entries=None, version="0.3") -> list[str]:
        record = {"schema_version": version, "kind": "WP001_S1_POST_CLOSURE_SUPERSESSIONS",
                  "snapshot": MANIFEST, "entries": entries if entries is not None else [self.entry]}
        (self.root / SUPERSESSIONS).write_text(json.dumps(record), encoding="utf-8")
        return compare_snapshot(self.root, self.frozen, self.current)


class SealTests(Fixture):
    """FIND-WP002-S2-002 / DEC-013 (a) and condition (1)."""

    def test_sealed_fixture_passes(self):
        self.assertEqual(self.run_check(), [])

    def test_in_place_widening_of_an_authority_fails_on_the_seal(self):
        # The S2 C03 pattern: widen an approved record in place and add a
        # matching entry. Every structural check is satisfied; only the seal
        # catches it.
        self.write_authority("DEC-902", [{"path": "f.py", "s1_sha256": S1, "current_sha256": NEW},
                                         {"path": "g.py", "s1_sha256": S1, "current_sha256": NEW}])
        self.frozen["files"].append({"path": "g.py", "sha256": S1, "bytes": 1})
        self.current["files"].append({"path": "g.py", "sha256": NEW, "bytes": 3})
        g_entry = {"path": "g.py", "s1_sha256": S1, "s1_bytes": 1, "current_sha256": NEW, "current_bytes": 3,
                   "authority": auth("DEC-902"), "reason": "widened in place"}
        errors = self.run_check([self.entry, g_entry])
        self.assertEqual(errors, [
            f"S1 authority record bytes differ from the seal (rewritten in place): {auth('DEC-902')}",
        ])

    def test_seal_mismatch_is_reported_alongside_other_errors(self):
        # Same JSON content, different bytes: a rewrite the schema cannot see.
        path = self.root / auth("DEC-902")
        path.write_bytes(path.read_bytes() + b"\n")
        self.entry["chain"][1]["previous_sha256"] = "d" * 64
        errors = self.run_check()
        self.assertIn("S1 supersession chain is broken or skips a link: f.py", errors)
        self.assertIn(f"S1 authority record bytes differ from the seal (rewritten in place): {auth('DEC-902')}",
                      errors)

    def test_unsealed_authority_fails(self):
        self.seal(("DEC-901",))
        self.assertIn(f"S1 authority record is not sealed: {auth('DEC-902')}", self.run_check())

    def test_seal_naming_a_non_authority_fails(self):
        self.seal()
        seal = load_json(self.root / SEAL)
        seal["records"].append(dict(seal["records"][0], path="governance/decisions/DEC-999.json"))
        (self.root / SEAL).write_text(json.dumps(seal), encoding="utf-8")
        self.assertIn("S1 authority seal names a record that is not a loaded authority: "
                      "governance/decisions/DEC-999.json", self.run_check())

    def test_duplicate_seal_row_fails(self):
        seal = load_json(self.root / SEAL)
        seal["records"].append(seal["records"][0])
        (self.root / SEAL).write_text(json.dumps(seal), encoding="utf-8")
        self.assertIn(f"S1 authority seal lists a record twice: {auth('DEC-901')}", self.run_check())

    def test_missing_seal_fails_closed(self):
        (self.root / SEAL).unlink()
        self.assertTrue(any(e.startswith("S1 authority seal invalid or missing") for e in self.run_check()))

    def test_malformed_seal_fails_closed(self):
        (self.root / SEAL).write_text('{"schema_version": "0.1"}', encoding="utf-8")
        self.assertTrue(any(e.startswith("S1 authority seal invalid or missing") for e in self.run_check()))


class FailClosedAuthorityTests(Fixture):
    """FIND-WP002-S2-004 / DEC-013 (b)."""

    def add_evidence(self, name: str, data: bytes) -> str:
        path = f"governance/decisions/{name}"
        (self.root / path).write_bytes(data)
        self.decisions.append({"id": "DEC-950", "status": "APPROVED", "evidence": [path]})
        (self.root / "governance/registers/decisions.json").write_text(json.dumps(self.decisions), encoding="utf-8")
        return path

    def test_schema_invalid_record_with_superseded_files_fails(self):
        path = self.add_evidence("DEC-950.json", json.dumps({
            "id": "DEC-950", "superseded_files": [{"path": "f.py", "s1_sha256": S1, "current_sha256": "e" * 64}],
        }).encode("utf-8"))
        self.assertTrue(any(e.startswith(f"S1 supersession authority invalid: {path}") for e in self.run_check()))

    def test_unparseable_approved_json_evidence_fails(self):
        path = self.add_evidence("DEC-950.json", b'{"id": "DEC-950", "superseded_files": [')
        self.assertTrue(any(e.startswith(f"S1 supersession authority invalid: {path}: unreadable")
                            for e in self.run_check()))

    def test_duplicate_key_approved_json_evidence_fails(self):
        path = self.add_evidence("DEC-950.json", b'{"id": "DEC-950", "id": "DEC-951"}')
        self.assertTrue(any(e.startswith(f"S1 supersession authority invalid: {path}") for e in self.run_check()))

    def test_other_approved_json_evidence_is_not_an_authority(self):
        self.add_evidence("DEC-950.json", json.dumps({"id": "DEC-950", "kind": "OTHER_RECORD"}).encode("utf-8"))
        self.assertEqual(self.run_check(), [])


class RollbackTests(Fixture):
    """FIND-WP002-S2-006 / DEC-013 (c)."""

    def rollback_to(self, digest: str, size: int, flag: bool = True) -> None:
        self.write_authority("DEC-903", [{"path": "f.py", "s1_sha256": S1, "current_sha256": digest}])
        self.seal(("DEC-901", "DEC-902", "DEC-903"))
        link = {"authority": auth("DEC-903"), "previous_authority": auth("DEC-902"),
                "previous_sha256": NEW, "new_sha256": digest}
        if flag:
            link["rollback"] = True
        self.entry["chain"].append(link)
        self.entry.update(authority=auth("DEC-903"), current_sha256=digest, current_bytes=size)
        self.current["files"][0].update(sha256=digest, bytes=size)

    def test_rollback_to_an_intermediate_digest_passes(self):
        self.rollback_to(MID, 2)
        self.assertEqual(self.run_check(), [])

    def test_rollback_to_the_s1_bytes_keeps_the_entry_for_an_unchanged_file(self):
        self.rollback_to(S1, 1)
        self.assertEqual(self.run_check(), [])

    def test_restore_without_the_flag_is_still_a_cycle(self):
        self.rollback_to(MID, 2, flag=False)
        self.assertIn("S1 supersession chain is cyclic or has a no-op link: f.py", self.run_check())

    def test_restore_of_s1_without_the_flag_is_a_stale_entry(self):
        self.rollback_to(S1, 1, flag=False)
        self.assertIn("Stale S1 supersession entry for unchanged file: f.py", self.run_check())

    def test_rollback_flag_on_a_new_digest_fails(self):
        self.rollback_to("e" * 64, 4)
        self.assertIn("S1 supersession chain has a rollback link that does not restore an earlier digest: f.py",
                      self.run_check())

    def test_rollback_flag_as_a_no_op_fails(self):
        self.rollback_to(NEW, 3)
        self.assertIn("S1 supersession chain has a rollback link that does not restore an earlier digest: f.py",
                      self.run_check())

    def test_rollback_needs_its_own_authority(self):
        self.rollback_to(MID, 2)
        self.entry["chain"][2]["authority"] = auth("DEC-901")
        self.entry["authority"] = auth("DEC-901")
        self.assertIn("S1 supersession chain repeats an authority: f.py", self.run_check())

    def test_rollback_link_is_rejected_by_the_0_2_schema(self):
        self.rollback_to(MID, 2)
        with self.assertRaises(InvalidRecord):
            self.run_check(version="0.2")

    def test_0_3_schema_keeps_0_2_bytes_as_history(self):
        old = (ROOT / "schemas/wp001-supersessions-0.2.schema.json").read_bytes()
        self.assertEqual(hashlib.sha256(old).hexdigest(),
                         "3ccfb158fceaa5a7a01711f8a49aed2e9f682e2a90062036a33742e21d55a45d")
        self.assertEqual(json.loads(old)["properties"]["schema_version"]["const"], "0.2")


class RepositoryC03Tests(unittest.TestCase):
    """S2 reproduction C03 on a copy of the real repository (FIND-WP002-S2-002)."""

    def test_widening_dec008_in_place_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "artifacts", "__pycache__", ".venv"))
            frozen = {r["path"]: r for r in load_json(root / MANIFEST)["files"]}
            target = "governance/standards/methodology.md"
            with (root / target).open("ab") as stream:
                stream.write(b"\nWidened without approval\n")
            data = (root / target).read_bytes()
            current = hashlib.sha256(data).hexdigest()
            dec = load_json(root / DEC008)
            dec["superseded_files"].append({"path": target, "s1_sha256": frozen[target]["sha256"],
                                            "current_sha256": current})
            (root / DEC008).write_text(json.dumps(dec, indent=1), encoding="utf-8")
            sup = load_json(root / SUPERSESSIONS)
            sup["entries"].append({"path": target, "s1_sha256": frozen[target]["sha256"],
                                   "s1_bytes": frozen[target]["bytes"], "current_sha256": current,
                                   "current_bytes": len(data), "authority": DEC008, "reason": "C03 fixture"})
            (root / SUPERSESSIONS).write_text(json.dumps(sup), encoding="utf-8")
            self.assertIn(f"S1 authority record bytes differ from the seal (rewritten in place): {DEC008}",
                          check(root))


class GovernancePyNarrownessTests(unittest.TestCase):
    """FIND-WP002-S2-003: compare governance.py with the DEC-008-authorized bytes."""

    def test_only_the_approved_map_line_differs_from_dec008_bytes(self):
        current = (ROOT / GOVERNANCE_PY).read_bytes()
        lines = current.split(b"\n")
        hits = [i for i, line in enumerate(lines) if line == DEC011_MAP_LINE.encode("utf-8")]
        self.assertEqual(len(hits), 1, "approved DEC-011 map line must appear exactly once")
        rebuilt = b"\n".join([*lines[:hits[0]], DEC008_MAP_LINE.encode("utf-8"), *lines[hits[0] + 1:]])
        # Replacing that one line with the DEC-008 line must give the exact
        # DEC-008-authorized bytes, so nothing else in the file has changed.
        self.assertEqual(hashlib.sha256(rebuilt).hexdigest(), DEC008_GOVERNANCE_SHA256)

    def test_dec008_digest_is_the_first_chain_link(self):
        entry = next(e for e in load_json(ROOT / SUPERSESSIONS)["entries"] if e["path"] == GOVERNANCE_PY)
        self.assertEqual((entry["chain"][0]["authority"], entry["chain"][0]["new_sha256"]),
                         (DEC008, DEC008_GOVERNANCE_SHA256))
        dec = {r["path"]: r for r in load_json(ROOT / DEC008)["superseded_files"]}
        self.assertEqual(dec[GOVERNANCE_PY]["current_sha256"], DEC008_GOVERNANCE_SHA256)

    def test_detects_a_second_change(self):
        # Negative control for the method itself: one extra edited byte elsewhere
        # no longer reproduces the DEC-008 digest.
        current = (ROOT / GOVERNANCE_PY).read_bytes().replace(b"def check(", b"def check (", 1)
        lines = current.split(b"\n")
        i = lines.index(DEC011_MAP_LINE.encode("utf-8"))
        rebuilt = b"\n".join([*lines[:i], DEC008_MAP_LINE.encode("utf-8"), *lines[i + 1:]])
        self.assertNotEqual(hashlib.sha256(rebuilt).hexdigest(), DEC008_GOVERNANCE_SHA256)


if __name__ == "__main__":
    unittest.main()
