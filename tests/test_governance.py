import functools
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from axiomlint.governance import blocks_package, check, package_ancestors
from axiomlint.schema import load_json

ROOT = Path(__file__).resolve().parents[1]
_NAME_IGNORE = shutil.ignore_patterns(".git", "artifacts", "__pycache__", ".venv")
# The open D2 deviation the blocking tests mutate, located by ID, never by position (DEC-010).
D2_DEVIATION = "DEV-003"


def _in_runs_area(rel: str) -> bool:
    parts = rel.split("/")
    return parts[:2] == ["governance", "evidence"] and "runs" in parts[2:-1]


@functools.lru_cache(maxsize=1)
def _kept_run_paths() -> frozenset:
    """Run-log files named by any governance/config JSON record, plus their parent folders.

    Bulk raw logs under governance/evidence/**/runs/ are not copied for these
    tests (DEC-010), except files a record references, which the check may read.
    """
    found: set[str] = set()

    def walk(value):
        if isinstance(value, str):
            if value.startswith("governance/evidence/") and _in_runs_area(value):
                found.add(value)
        elif isinstance(value, list):
            for item in value:
                walk(item)
        elif isinstance(value, dict):
            for item in value.values():
                walk(item)

    for top in ("governance", "config"):
        for path in (ROOT / top).rglob("*.json"):
            rel = path.relative_to(ROOT).as_posix()
            if not _in_runs_area(rel):
                walk(json.loads(path.read_text(encoding="utf-8")))
    kept = set(found)
    for rel in found:
        parts = rel.split("/")
        kept.update("/".join(parts[:i]) for i in range(1, len(parts)))
    return frozenset(kept)


def copy_excludes(rel: str) -> bool:
    """True if the governance test copy leaves out this repository-relative path."""
    parts = rel.split("/")
    if any(_NAME_IGNORE("", [part]) for part in parts):
        return True
    return _in_runs_area(rel) and rel not in _kept_run_paths()


def _copy_ignore(directory, names):
    ignored = set(_NAME_IGNORE(directory, names))
    rel = Path(directory).relative_to(ROOT).as_posix()
    if rel.startswith("governance/evidence/"):
        ignored.update(n for n in names if copy_excludes(f"{rel}/{n}"))
    return ignored


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "repo"
        shutil.copytree(ROOT, self.root, ignore=_copy_ignore)

    def tearDown(self):
        self.tmp.cleanup()

    def d2(self, rows):
        row = next(r for r in rows if r["id"] == D2_DEVIATION)
        self.assertEqual(row["severity"], "D2")
        return row

    def test_copy_exclusion_hides_no_governance_input(self):
        """Every file the check opens in the real repository is also in the copy (DEC-010)."""
        opened = []
        active = [True]

        def hook(event, args):
            if active[0] and event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
                opened.append(os.path.abspath(os.fsdecode(args[0])))

        sys.addaudithook(hook)
        try:
            check(ROOT)
        finally:
            active[0] = False
        inside = [Path(p) for p in opened if Path(p).is_relative_to(ROOT)]
        self.assertTrue(inside)
        hidden = [p.relative_to(ROOT).as_posix() for p in inside if copy_excludes(p.relative_to(ROOT).as_posix())]
        self.assertEqual(hidden, [])
        for rel in _kept_run_paths():
            self.assertTrue((self.root / rel).exists(), rel)

    def test_copy_exclusion_drops_unreferenced_run_logs(self):
        runs = [p for p in (ROOT / "governance/evidence").rglob("*")
                if p.is_file() and _in_runs_area(p.relative_to(ROOT).as_posix())]
        dropped = [p for p in runs if copy_excludes(p.relative_to(ROOT).as_posix())]
        self.assertTrue(dropped)
        for path in dropped:
            self.assertFalse((self.root / path.relative_to(ROOT)).exists(), path)
        self.assertFalse(copy_excludes("governance/registers/deviations.json"))

    def mutate(self, path, fn):
        target = self.root / path
        value = load_json(target)
        fn(value)
        target.write_text(json.dumps(value), encoding="utf-8")

    def assert_problem(self, phrase):
        problems = check(self.root)
        self.assertTrue(any(phrase in p for p in problems), problems)

    def test_current_constitution_is_ratified_and_wp001_closed(self):
        self.assertEqual(check(self.root), [])
        config = load_json(self.root / "config/project.json")
        self.assertEqual(config["approval"], "APPROVED")
        packages = load_json(self.root / "governance/work-packages/index.json")
        # WP-002 closed under APR-012.
        self.assertEqual([row["id"] for row in packages if row["status"] == "CLOSED"], ["WP-001", "WP-002"])

    def test_all_36_packages_present_and_none_active_after_wp002_closure(self):
        packages = load_json(self.root / "governance/work-packages/index.json")
        self.assertEqual(len(packages), 36)
        # WP-002 closed under APR-012; WP-003 is next but not activated.
        self.assertEqual([x["id"] for x in packages if x["status"] == "ACTIVE"], [])
        self.assertEqual([x["id"] for x in packages if x["status"] == "CLOSED"], ["WP-001", "WP-002"])
        self.assertEqual(next(x for x in packages if x["id"] == "WP-003")["status"], "PLANNED")

    def test_multiple_active_packages_fail(self):
        # No package is active after WP-002 closure, so the fixture activates two.
        def change(x):
            for i in (2, 3):
                x[i].update(status="ACTIVE", approval="USER_AUTHORIZED_DRAFTS",
                            approval_ref="governance/decisions/authorization.md")
        self.mutate("governance/work-packages/index.json", change)
        self.assert_problem("More than one active")

    def test_dependency_cycle_fails(self):
        self.mutate("governance/work-packages/index.json",
                    lambda x: x[0].update(dependencies=["WP-036"]))
        self.assert_problem("Dependency cycle")

    def test_unknown_dependency_fails(self):
        self.mutate("governance/work-packages/index.json",
                    lambda x: x[5].update(dependencies=["WP-999"]))
        self.assert_problem("missing dependency")

    def test_duplicate_global_id_fails(self):
        self.mutate("governance/requirements/requirements.json", lambda x: x.append(x[0].copy()))
        self.assert_problem("Duplicate global ID")

    def test_orphan_requirement_package_fails(self):
        self.mutate("governance/requirements/requirements.json", lambda x: x[0].update(package="WP-999"))
        self.assert_problem("unknown work package")

    def test_missing_evidence_reference_fails(self):
        self.mutate("governance/requirements/requirements.json",
                    lambda x: x[0].update(evidence=["missing-file.py"]))
        self.assert_problem("missing reference")

    def test_path_traversal_evidence_fails(self):
        self.mutate("governance/requirements/requirements.json",
                    lambda x: x[0].update(evidence=["../outside"]))
        self.assert_problem("invalid repository reference")

    def test_empty_mandatory_register_fails(self):
        self.mutate("governance/requirements/requirements.json", lambda x: x.clear())
        self.assert_problem("Mandatory requirement")

    def test_malformed_register_is_not_silently_accepted(self):
        (self.root / "governance/registers/risks.json").write_text('{"not":"an array"}')
        self.assert_problem("Expected top-level array")

    def test_s2_cannot_start_before_s1_closes(self):
        # Explicitly establish the forbidden predecessor state, even when the
        # actual project has legitimately progressed past S1.
        def change(rows):
            rows[0].update(status="IN_PROGRESS")
            rows[1].update(status="IN_PROGRESS")
        self.mutate("governance/sessions/index.json", change)
        self.assert_problem("started before predecessors closed")

    def closed_s1_with_synthetic_readiness(self):
        """Isolated stage-order fixture, not real approval authentication."""
        sessions = load_json(self.root / "governance/sessions/index.json")
        fixture = {
            "fixture_only": True,
            "decision": "APPROVE_S1_EXIT",
            "reviewed_commit": "1" * 40,
            "source_tree_sha256": "2" * 64,
            "reviewer_context": "unit-fixture-independent-readiness-context",
            "implementation_context": sessions[0]["context_id"],
            "authority": "governance/charter/AMD-002-delegated-decisions.md",
            "scope": "Synthetic S1 stage-order fixture; not S2 or package closure",
        }
        self.assertNotEqual(fixture["reviewer_context"], fixture["implementation_context"])
        relative = "governance/readiness/unit-fixture-s1.json"
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(fixture))
        def reset_to_s1_exit(rows):
            rows[0].update(status="CLOSED", commit=fixture["reviewed_commit"], report=relative)
            rows[1].update(status="PLANNED", commit="", report="", actor="", context_id="", independent=False, reviewed_commit="")
            rows[2].update(status="BLOCKED", commit="", report="", actor="", context_id="", independent=False, reviewed_commit="")
            rows[3].update(status="BLOCKED", commit="", report="", actor="", context_id="", independent=False, reviewed_commit="")
            rows[:] = rows[:4]
        self.mutate("governance/sessions/index.json", reset_to_s1_exit)
        def reset_wps(rows):
            rows[0].update(status="ACTIVE", acceptance_evidence=[], closure_approval_ref="")
            rows[1].update(status="PLANNED", approval="PENDING", approval_ref="")
        self.mutate("governance/work-packages/index.json", reset_wps)
        return fixture

    def test_source_bound_s1_exit_allows_s2_to_remain_blocked(self):
        fixture = self.closed_s1_with_synthetic_readiness()
        self.mutate("governance/sessions/index.json", lambda rows: rows[1].update(status="BLOCKED"))
        self.assertEqual(check(self.root), [])
        sessions = load_json(self.root / "governance/sessions/index.json")
        self.assertEqual(sessions[0]["commit"], fixture["reviewed_commit"])
        self.assertEqual(sessions[1]["status"], "BLOCKED")

    def test_s2_can_start_after_s1_closes_without_merging_sessions(self):
        self.closed_s1_with_synthetic_readiness()
        self.mutate("governance/sessions/index.json", lambda rows: rows[1].update(
            status="IN_PROGRESS", actor="unit-fixture-independent-auditor",
            context_id="unit-fixture-s2-context", independent=True,
        ))
        self.assertEqual(check(self.root), [])
        sessions = load_json(self.root / "governance/sessions/index.json")
        self.assertNotEqual(sessions[0]["context_id"], sessions[1]["context_id"])
        self.assertEqual(sessions[2]["status"], "BLOCKED")
        self.assertEqual(sessions[3]["status"], "BLOCKED")

    def test_s1_exit_does_not_waive_open_d2_package_closure_block(self):
        self.closed_s1_with_synthetic_readiness()
        self.mutate("governance/registers/deviations.json", lambda rows: rows[0].update(status="OPEN"))
        self.mutate("governance/work-packages/index.json", lambda rows: rows[0].update(status="CLOSED"))
        self.assert_problem("blocking finding/deviation unresolved")
        self.assert_problem("CLOSED before S1-S4 complete")

    def test_self_audit_closed_fails(self):
        def change(x):
            for i in (0, 1):
                x[i].update(status="CLOSED", commit=str(i + 1) * 40,
                            report="governance/sessions/WP-001-S1.md")
            x[1].update(actor=x[0]["actor"], context_id=x[0]["context_id"],
                        independent=False, reviewed_commit=x[0]["commit"])
        self.mutate("governance/sessions/index.json", change)
        self.assert_problem("S2 not independent")
        self.assert_problem("S2 actor not distinct")
        self.assert_problem("S2 context not distinct")

    def test_reused_session_commit_fails(self):
        def change(x):
            for i in (0, 1):
                x[i].update(status="CLOSED", commit="1" * 40,
                            report="governance/sessions/WP-001-S1.md")
            x[1].update(actor="independent human", context_id="other",
                        independent=True, reviewed_commit=x[0]["commit"])
        self.mutate("governance/sessions/index.json", change)
        self.assert_problem("distinct commits")

    def test_wrong_audit_revision_fails(self):
        def change(x):
            for i in (0, 1):
                x[i].update(status="CLOSED", commit=str(i + 1) * 40,
                            report="governance/sessions/WP-001-S1.md")
            x[1].update(actor="reviewer", context_id="other",
                        independent=True, reviewed_commit="9" * 40)
        self.mutate("governance/sessions/index.json", change)
        self.assert_problem("audit reviewed wrong S1 commit")

    def test_premature_package_closure_fails(self):
        # Negative fixture establishing premature closure conditions.
        self.mutate("governance/work-packages/index.json",
                    lambda x: x[0].update(status="CLOSED", approval="PENDING", approval_ref="", acceptance_evidence=[]))
        self.mutate("governance/sessions/index.json",
                    lambda rows: rows[3].update(status="IN_PROGRESS", commit=""))
        self.mutate("governance/registers/deviations.json",
                    lambda rows: rows[0].update(status="OPEN"))
        self.assert_problem("CLOSED before S1-S4 complete")
        self.assert_problem("CLOSED without charter/scope approval")
        self.assert_problem("CLOSED without acceptance evidence")
        self.assert_problem("blocking finding/deviation unresolved")

    def test_open_d2_for_a_later_package_does_not_reopen_closed_wp001(self):
        rows = load_json(self.root / "governance/registers/deviations.json")
        dev003 = next(r for r in rows if r["id"] == "DEV-003")
        self.assertEqual((dev003["severity"], dev003["status"], dev003["blocking_gate"]),
                         ("D2", "APPROVED", "WP-004"))  # DEV-003 rebinding (APR-011)
        self.assertEqual(check(self.root), [])

    def test_open_d2_naming_the_closed_package_still_blocks_it(self):
        self.mutate("governance/registers/deviations.json",
                    lambda rows: self.d2(rows).update(blocking_gate="WP-001"))
        self.assert_problem("blocking finding/deviation unresolved")

    def test_open_d2_on_a_stage_gate_blocks_every_closed_package(self):
        for gate in ("G0", "G1", "S1_EXIT", "wp-002", "WP-002 "):
            with self.subTest(gate=gate):
                self.mutate("governance/registers/deviations.json",
                            lambda rows: self.d2(rows).update(blocking_gate=gate))
                self.assert_problem("blocking finding/deviation unresolved")

    def test_open_d2_on_a_dependency_blocks_the_dependent_closed_package(self):
        def depend(rows):
            rows[0]["dependencies"] = ["WP-036"]
        self.mutate("governance/work-packages/index.json", depend)
        self.mutate("governance/registers/deviations.json",
                    lambda rows: self.d2(rows).update(blocking_gate="WP-036"))
        self.assert_problem("WP-001: blocking finding/deviation unresolved")

    def test_dependency_scoping_is_transitive_and_one_directional(self):
        packages = {
            "WP-001": {"dependencies": []},
            "WP-002": {"dependencies": ["WP-001"]},
            "WP-003": {"dependencies": ["WP-002"]},
            "WP-004": {"dependencies": ["WP-003", "WP-009"]},
        }
        record = {"blocking_gate": "WP-002"}
        self.assertEqual(package_ancestors(packages, "WP-004"), {"WP-001", "WP-002", "WP-003", "WP-009"})
        self.assertTrue(blocks_package(record, "WP-002", package_ancestors(packages, "WP-002")))
        self.assertTrue(blocks_package(record, "WP-003", package_ancestors(packages, "WP-003")))
        self.assertTrue(blocks_package(record, "WP-004", package_ancestors(packages, "WP-004")))
        self.assertFalse(blocks_package(record, "WP-001", package_ancestors(packages, "WP-001")))
        for gate in ("G0", "S1_EXIT", "", "wp-002"):
            self.assertTrue(blocks_package({"blocking_gate": gate}, "WP-001", set()))

    def test_dependency_walk_survives_cycles(self):
        packages = {"WP-001": {"dependencies": ["WP-002"]}, "WP-002": {"dependencies": ["WP-001"]}}
        self.assertEqual(package_ancestors(packages, "WP-001"), {"WP-001", "WP-002"})

    def test_schema_keyword_escape_fails(self):
        self.mutate("schemas/project.schema.json", lambda x: x.update(**{"anyOf": [{}]}))
        self.assert_problem("Unsupported schema keywords")

    def test_plan_baseline_tampering_fails(self):
        with (self.root / "docs/reference/axiomlint-plan.md").open("a") as stream:
            stream.write("\nUnapproved change\n")
        self.assert_problem("differs from pinned baseline")

    def test_closed_session_requires_report_and_sha(self):
        # Negative fixtures must explicitly remove fields, not assume live records are empty.
        self.mutate("governance/sessions/index.json",
                    lambda x: x[0].update(status="CLOSED", commit="", report=""))
        self.assert_problem("closed session needs commit SHA")
        self.assert_problem("invalid repository reference")

    def test_d1_d2_waiver_prohibited(self):
        risks = load_json(self.root / "governance/registers/risks.json")
        value = {**risks[0], "id": "WAIVE-001", "category": "WAIVER"}
        (self.root / "governance/registers/waivers.json").write_text(json.dumps([value]))
        self.assert_problem("D1/D2 waiver prohibited")
