"""DEC-011 author tests: recorded gate timeouts, local-run schema 0.5 and its
governance map, and append-only WP-001 S1 supersession chains.

Positive, negative and inconclusive-style (unsupported/fail-closed) cases. All
fixtures are in-memory or tiny temporary trees, so the suite stays cheap. Not an
independent S2 review.
"""

import contextlib
import copy
import hashlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from axiomlint import governance  # noqa: E402
from axiomlint.evidence.store import canonical_json, sha256  # noqa: E402
from axiomlint.schema import InvalidRecord, load_json, validate  # noqa: E402
from check_wp001_delivery import (  # noqa: E402
    MANIFEST, SEAL, SUPERSESSIONS, chain_links, chain_problem, compare_snapshot,
)
from local_check import (  # noqa: E402
    COMMAND_TIMEOUTS, DEFAULT_TIMEOUT_SECONDS, LOCAL_RUN_SCHEMA_VERSION, SOURCE_IDENTITY_ALGORITHM,
    command_inventory, invoke,
)
from verify_local_run import SCHEMAS, verify  # noqa: E402

LOCAL_RUN_0_4_SHA256 = "26aeb552e02df6c2b9a7ff9dbf839c3aff234fac6ee4074b8d4d7b6fb1e86eb0"
SUPERSESSIONS_0_1_SHA256 = "46a7548ed7370c654a6fdd4590e150a390834a92f13dc148adaadcfbe6dcd257"
DEC008 = "governance/decisions/DEC-008-amd003-control-changes.json"
DEC011 = "governance/decisions/DEC-011-timeout-and-supersession-chain.json"
GOVERNANCE_PY = "src/axiomlint/governance.py"
RETAINED_0_4_PASS = (
    "governance/evidence/hp-host-verification/runs/amd003-bd62901-1/gates/20261201T035028Z-903f132e8f5c",
    "governance/evidence/hp-host-verification/runs/amd003-dde1686-1/gates/20261201T040504Z-eb91ceb8d0f3",
    "governance/evidence/hp-host-verification/independent-review/hp-9b6f0a9/gates/20261201T035735Z-6384c25230ca",
)
RETAINED_BY_VERSION = {
    "0.2": "governance/closures/WP-001-manifest.json",
    "0.3": "governance/evidence/hp-host-verification/runs/amd003-a561db0-1/gates/20261201T032904Z-6633b9e64cc2/manifest.json",
    "0.4": RETAINED_0_4_PASS[0] + "/manifest.json",
}


def schema_file(stem: str) -> dict:
    return load_json(ROOT / "schemas" / f"{stem}.schema.json")


def fixture_manifest() -> dict:
    commands = []
    for name, argv in command_inventory(sys.executable):
        stdout = b"COUNTS discovered=1 executed=1 skipped=0\n" if name == "tests" else b"OK\n"
        commands.append({
            "name": name, "argv": argv, "exit_code": 0, "status": "PASS", "wall_seconds": 0.1,
            "timeout_seconds": COMMAND_TIMEOUTS[name], "stdout_sha256": sha256(stdout),
            "stderr_sha256": sha256(b""), "stdout_bytes": len(stdout), "stderr_bytes": 0,
        })
    return {
        "schema_version": LOCAL_RUN_SCHEMA_VERSION, "run_id": "fixture-only", "kind": "DEVELOPMENT",
        "source_identity_algorithm": SOURCE_IDENTITY_ALGORITHM,
        "manifest_schema_sha256": sha256((ROOT / "schemas/local-run.schema.json").read_bytes()),
        "status": "PASS", "commit": "1" * 40, "dirty": False,
        "source_tree_sha256": "2" * 64, "source_tree_after_sha256": "2" * 64,
        "python": "fixture", "platform": "fixture", "machine": "fixture",
        "environment_policy": "ALLOWLIST_NO_CREDENTIALS", "started_utc": "2026-12-01T00:00:00Z",
        "commands": commands, "limitations": ["Synthetic unit-test fixture, not evidence"],
    }


class TimeoutPositiveTests(unittest.TestCase):
    def test_tests_command_has_600_s_and_others_keep_120_s(self):
        self.assertEqual(COMMAND_TIMEOUTS, {"governance": 120, "hygiene": 120, "syntax": 120, "tests": 600})
        self.assertEqual(list(COMMAND_TIMEOUTS), [name for name, _ in command_inventory(sys.executable)])
        self.assertEqual(DEFAULT_TIMEOUT_SECONDS, 120)

    # The former test_stop_threshold_is_half_the_tests_timeout only restated the
    # constant (FIND-WP002-S2-009). Stop-rule enforcement is now tested by
    # behaviour in tests/test_wp_002_s3_gate.py.

    def test_invoke_records_the_timeout_it_used(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            report = invoke("probe", [sys.executable, "-c", "pass"], Path(tmp), None, 37)
        self.assertEqual((report["status"], report["timeout_seconds"]), ("PASS", 37))

    def test_current_schema_is_0_5_and_requires_timeout(self):
        current = schema_file("local-run")
        self.assertEqual((LOCAL_RUN_SCHEMA_VERSION, current["properties"]["schema_version"]["const"]), ("0.5", "0.5"))
        self.assertIn("timeout_seconds", current["properties"]["commands"]["items"]["required"])
        validate(fixture_manifest(), current)

    def test_0_4_schema_bytes_are_kept_exactly(self):
        data = (ROOT / "schemas/local-run-0.4.schema.json").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), LOCAL_RUN_0_4_SHA256)
        self.assertEqual(SCHEMAS["0.4"], "schemas/local-run-0.4.schema.json")

    def test_retained_0_4_pass_runs_still_verify(self):
        for run in RETAINED_0_4_PASS:
            self.assertEqual(verify(ROOT / run), [], run)


class TimeoutNegativeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.directory = Path(self.tmp.name)
        self.manifest = fixture_manifest()
        for row in self.manifest["commands"]:
            out = b"COUNTS discovered=1 executed=1 skipped=0\n" if row["name"] == "tests" else b"OK\n"
            (self.directory / f"{row['name']}.stdout.log").write_bytes(out)
            (self.directory / f"{row['name']}.stderr.log").write_bytes(b"")
        (self.directory / "manifest.schema.json").write_bytes((ROOT / "schemas/local-run.schema.json").read_bytes())

    def tearDown(self):
        self.tmp.cleanup()

    def save_and_verify(self) -> list[str]:
        content = canonical_json(self.manifest)
        (self.directory / "manifest.json").write_bytes(content)
        (self.directory / "manifest.sha256").write_text(sha256(content) + "\n")
        return verify(self.directory)

    def tests_row(self) -> dict:
        return next(row for row in self.manifest["commands"] if row["name"] == "tests")

    def test_fixture_passes(self):
        self.assertEqual(self.save_and_verify(), [])

    def test_lower_recorded_timeout_still_verifies(self):
        # FIND-WP002-S2-008: a run is judged by the timeout it recorded, bounded
        # by the schema version's maximum, not by the verifier's current constant.
        self.tests_row()["timeout_seconds"] = 120
        self.assertEqual(self.save_and_verify(), [])

    def test_inflated_timeout_rejected(self):
        self.tests_row()["timeout_seconds"] = 6000
        self.assertIn("tests: recorded timeout 6000 s exceeds the 600 s maximum for schema 0.5",
                      self.save_and_verify())

    def test_wall_time_beyond_timeout_rejected(self):
        self.tests_row()["wall_seconds"] = 600.5
        self.assertIn("tests: wall time exceeds the recorded timeout", self.save_and_verify())

    def test_missing_timeout_fails_schema(self):
        del self.tests_row()["timeout_seconds"]
        self.assertTrue(self.save_and_verify())

    def test_0_4_shaped_rows_do_not_pass_as_0_5(self):
        with self.assertRaises(InvalidRecord):
            validate(load_json(ROOT / RETAINED_BY_VERSION["0.4"]), schema_file("local-run"))


class GovernanceSchemaMapTests(unittest.TestCase):
    """DEC-011 addendum: only the LOCAL_RUN_SCHEMAS entries change in governance.py."""

    def test_map_entries(self):
        self.assertEqual(governance.LOCAL_RUN_SCHEMAS, {
            "0.2": "local-run-0.2", "0.3": "local-run-0.3", "0.4": "local-run-0.4", "0.5": "local-run",
        })

    def test_retained_0_2_0_3_0_4_manifests_validate_under_their_mapped_schema(self):
        for version, path in RETAINED_BY_VERSION.items():
            manifest = load_json(ROOT / path)
            self.assertEqual(manifest["schema_version"], version)
            validate(manifest, schema_file(governance.LOCAL_RUN_SCHEMAS[version]))

    def test_0_5_manifest_validates_under_its_mapped_schema(self):
        validate(fixture_manifest(), schema_file(governance.LOCAL_RUN_SCHEMAS["0.5"]))

    def test_unknown_version_is_not_mapped(self):
        self.assertNotIn("0.6", governance.LOCAL_RUN_SCHEMAS)

    def test_governance_py_differs_from_dec008_bytes_only_in_the_map(self):
        current = (ROOT / GOVERNANCE_PY).read_text(encoding="utf-8").splitlines()
        changed = [line for line in current if "LOCAL_RUN_SCHEMAS = {" in line]
        self.assertEqual(len(changed), 1)
        dec = load_json(ROOT / DEC011)
        row = next(r for r in dec["superseded_files"] if r["path"] == GOVERNANCE_PY)
        self.assertEqual(row["current_sha256"], hashlib.sha256((ROOT / GOVERNANCE_PY).read_bytes()).hexdigest())


S1 = "a" * 64
MID = "b" * 64
NEW = "c" * 64
SNAPSHOT_HEADER = {"schema_version": "0.1", "kind": "WP001_S1_ARTIFACTS", "omits": "fixture"}


class ChainTests(unittest.TestCase):
    """Synthetic two-authority tree: DEC-901 (first link), DEC-902 (second)."""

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
        self.decisions = []
        self.write_authority("DEC-901", [{"path": "f.py", "s1_sha256": S1, "current_sha256": MID}])
        self.write_authority("DEC-902", [{"path": "f.py", "s1_sha256": S1, "current_sha256": NEW}])
        self.entry = {
            "path": "f.py", "s1_sha256": S1, "s1_bytes": 1, "current_sha256": NEW, "current_bytes": 3,
            "authority": self.auth("DEC-902"), "reason": "fixture",
            "chain": [
                {"authority": self.auth("DEC-901"), "previous_authority": MANIFEST,
                 "previous_sha256": S1, "new_sha256": MID},
                {"authority": self.auth("DEC-902"), "previous_authority": self.auth("DEC-901"),
                 "previous_sha256": MID, "new_sha256": NEW},
            ],
        }
        self.frozen = dict(SNAPSHOT_HEADER, files=[{"path": "f.py", "sha256": S1, "bytes": 1}])
        self.current = dict(SNAPSHOT_HEADER, files=[{"path": "f.py", "sha256": NEW, "bytes": 3}])

    def tearDown(self):
        self.tmp.cleanup()

    @staticmethod
    def auth(dec_id: str) -> str:
        return f"governance/decisions/{dec_id}.json"

    def write_authority(self, dec_id: str, rows: list[dict]) -> None:
        record = {
            "schema_version": "0.1", "id": dec_id, "decision": "APPROVED",
            "decision_mode": "DELEGATED_DECISION_UNDER_AMD-002", "decided_by": "fixture",
            "recorded_by": "fixture", "delegation_basis": "governance/decisions/delegated-authority.json",
            "conversation": "fixture", "decision_text": "fixture",
            "basis_review": {"path": "fixture.md", "commit": "0" * 40},
            "superseded_files": rows, "not_approved": ["everything else"],
            "signature_claim": "NO_ELECTRONIC_SIGNATURE_ASSERTED",
        }
        (self.root / self.auth(dec_id)).write_text(json.dumps(record), encoding="utf-8")
        self.decisions = [d for d in self.decisions if d["id"] != dec_id]
        self.decisions.append({"id": dec_id, "status": "APPROVED", "evidence": [self.auth(dec_id)]})
        (self.root / "governance/registers/decisions.json").write_text(json.dumps(self.decisions), encoding="utf-8")
        self.write_seal()

    def write_seal(self) -> None:
        """Seal every fixture authority at its current bytes (DEC-013 (a))."""
        records = []
        for row in self.decisions:
            data = (self.root / self.auth(row["id"])).read_bytes()
            records.append({"path": self.auth(row["id"]), "sha256": hashlib.sha256(data).hexdigest(),
                            "bytes": len(data), "first_used": "fixture"})
        seal = {"schema_version": "0.1", "kind": "WP001_S1_AUTHORITY_SEAL",
                "decision": "governance/decisions/DEC-013-authority-seal-and-rollback.json", "records": records}
        (self.root / SEAL).write_text(json.dumps(seal), encoding="utf-8")

    def run_check(self, entries=None, version="0.2") -> list[str]:
        record = {"schema_version": version, "kind": "WP001_S1_POST_CLOSURE_SUPERSESSIONS",
                  "snapshot": MANIFEST, "entries": entries if entries is not None else [self.entry]}
        (self.root / SUPERSESSIONS).write_text(json.dumps(record), encoding="utf-8")
        return compare_snapshot(self.root, self.frozen, self.current)

    def test_valid_two_link_chain_passes(self):
        self.assertEqual(self.run_check(), [])

    def test_unchained_entry_is_one_link_from_the_snapshot(self):
        entry = {k: v for k, v in self.entry.items() if k != "chain"}
        links = chain_links(entry)
        self.assertEqual(len(links), 1)
        self.assertEqual((links[0]["previous_authority"], links[0]["previous_sha256"]), (MANIFEST, S1))
        self.assertIsNone(chain_problem(entry, links))

    def test_0_1_record_without_chain_still_validates(self):
        self.write_authority("DEC-901", [{"path": "f.py", "s1_sha256": S1, "current_sha256": NEW}])
        (self.root / self.auth("DEC-902")).unlink()
        self.decisions = [d for d in self.decisions if d["id"] != "DEC-902"]
        (self.root / "governance/registers/decisions.json").write_text(json.dumps(self.decisions), encoding="utf-8")
        self.write_seal()
        entry = {k: v for k, v in self.entry.items() if k != "chain"}
        entry["authority"] = self.auth("DEC-901")
        self.assertEqual(self.run_check([entry], version="0.1"), [])

    def test_chain_rejected_by_0_1_schema(self):
        with self.assertRaises(InvalidRecord):
            self.run_check(version="0.1")

    def test_unsupported_version_fails_closed(self):
        with self.assertRaises(InvalidRecord):
            self.run_check(version="0.9")

    def test_forged_link_digest_rejected(self):
        self.write_authority("DEC-902", [{"path": "f.py", "s1_sha256": S1, "current_sha256": "d" * 64}])
        self.assertIn("S1 supersession digests differ from the authorizing record: f.py", self.run_check())

    def test_forged_first_link_rejected(self):
        self.entry["chain"][0]["new_sha256"] = "d" * 64
        self.entry["chain"][1]["previous_sha256"] = "d" * 64
        self.assertIn("S1 supersession digests differ from the authorizing record: f.py", self.run_check())

    def test_broken_link_rejected(self):
        self.entry["chain"][1]["previous_sha256"] = "d" * 64
        self.assertIn("S1 supersession chain is broken or skips a link: f.py", self.run_check())

    def test_wrong_previous_authority_rejected(self):
        self.entry["chain"][1]["previous_authority"] = MANIFEST
        self.assertIn("S1 supersession chain is broken or skips a link: f.py", self.run_check())

    def test_skipped_link_leaves_earlier_scope_row_unused(self):
        entry = {k: v for k, v in self.entry.items() if k != "chain"}
        errors = self.run_check([entry])
        self.assertIn("Authorizing record scope has no matching supersession: f.py", errors)

    def test_chain_not_starting_at_snapshot_rejected(self):
        self.entry["chain"][0]["previous_sha256"] = "e" * 64
        self.assertIn("S1 supersession chain does not start at the S1 snapshot bytes: f.py", self.run_check())

    def test_duplicate_authority_link_rejected(self):
        self.entry["chain"].append(dict(self.entry["chain"][0], previous_authority=self.auth("DEC-902"),
                                        previous_sha256=NEW, new_sha256="f" * 64))
        self.entry.update(authority=self.auth("DEC-901"), current_sha256="f" * 64)
        self.current["files"][0]["sha256"] = "f" * 64
        self.assertIn("S1 supersession chain repeats an authority: f.py", self.run_check())

    def test_cyclic_chain_rejected(self):
        self.write_authority("DEC-903", [{"path": "f.py", "s1_sha256": S1, "current_sha256": S1}])
        self.write_authority("DEC-904", [{"path": "f.py", "s1_sha256": S1, "current_sha256": "f" * 64}])
        self.entry["chain"] += [
            {"authority": self.auth("DEC-903"), "previous_authority": self.auth("DEC-902"),
             "previous_sha256": NEW, "new_sha256": MID},
            {"authority": self.auth("DEC-904"), "previous_authority": self.auth("DEC-903"),
             "previous_sha256": MID, "new_sha256": "f" * 64},
        ]
        self.entry.update(authority=self.auth("DEC-904"), current_sha256="f" * 64)
        self.current["files"][0]["sha256"] = "f" * 64
        self.assertIn("S1 supersession chain is cyclic or has a no-op link: f.py", self.run_check())

    def test_chain_must_end_at_entry_authority_and_bytes(self):
        self.entry["authority"] = self.auth("DEC-901")
        self.assertIn("S1 supersession chain does not end at the entry's authority and current bytes: f.py",
                      self.run_check())

    def test_unenumerated_path_in_scope_rejected(self):
        self.write_authority("DEC-902", [{"path": "f.py", "s1_sha256": S1, "current_sha256": NEW},
                                         {"path": "g.py", "s1_sha256": S1, "current_sha256": NEW}])
        self.assertIn("Authorizing record scope has no matching supersession: g.py", self.run_check())

    def test_uncited_authority_is_still_enumerated(self):
        self.write_authority("DEC-905", [{"path": "h.py", "s1_sha256": S1, "current_sha256": NEW}])
        self.assertIn("Authorizing record scope has no matching supersession: h.py", self.run_check())

    def test_duplicate_entries_rejected(self):
        errors = self.run_check([self.entry, copy.deepcopy(self.entry)])
        self.assertIn("Duplicate S1 supersession entry: f.py", errors)


class RealChainTests(unittest.TestCase):
    """The repository's own DEC-008 -> DEC-011 (-> DEC-013) chains (read-only)."""

    def test_three_dec011_files_chain_from_dec008(self):
        record = load_json(ROOT / SUPERSESSIONS)
        self.assertEqual(record["schema_version"], "0.3")
        chained = {e["path"]: e for e in record["entries"] if "chain" in e}
        self.assertEqual(sorted(chained), [
            GOVERNANCE_PY, "tests/test_wp_001_delivery.py", "tools/check_wp001_delivery.py",
        ])
        dec008 = {r["path"]: r for r in load_json(ROOT / DEC008)["superseded_files"]}
        dec011 = {r["path"]: r for r in load_json(ROOT / DEC011)["superseded_files"]}
        self.assertEqual(sorted(dec011), sorted(chained))
        for path, entry in chained.items():
            # DEC-013 appends a third link to the checker's chain only.
            first, second = entry["chain"][:2]
            self.assertEqual(len(entry["chain"]), 3 if path == "tools/check_wp001_delivery.py" else 2)
            self.assertEqual((first["authority"], first["new_sha256"]), (DEC008, dec008[path]["current_sha256"]))
            self.assertEqual((second["authority"], second["previous_authority"], second["previous_sha256"]),
                             (DEC011, DEC008, dec008[path]["current_sha256"]))
            self.assertEqual(second["new_sha256"], dec011[path]["current_sha256"])
            self.assertEqual(entry["current_sha256"], hashlib.sha256((ROOT / path).read_bytes()).hexdigest())
            if len(entry["chain"]) == 3:
                third = entry["chain"][2]
                self.assertEqual((third["previous_authority"], third["previous_sha256"]),
                                 (DEC011, dec011[path]["current_sha256"]))

    def test_dec008_record_is_not_rewritten(self):
        data = (ROOT / DEC008).read_bytes()
        rows = {r["path"]: r for r in json.loads(data)["superseded_files"]}
        self.assertEqual(rows[GOVERNANCE_PY]["current_sha256"],
                         "1fe471e04ebb01b34caf0547f42f0a59b9222e9984a266de9cefaf254bf2e776")
        self.assertEqual(len(rows), 8)

    def test_0_1_supersessions_schema_bytes_kept(self):
        old = load_json(ROOT / "schemas/wp001-supersessions-0.1.schema.json")
        self.assertEqual(old["properties"]["schema_version"]["const"], "0.1")
        self.assertNotIn("chain", old["properties"]["entries"]["items"]["properties"])
        self.assertEqual(hashlib.sha256((ROOT / "schemas/wp001-supersessions-0.1.schema.json").read_bytes()).hexdigest(),
                         SUPERSESSIONS_0_1_SHA256)


if __name__ == "__main__":
    unittest.main()
