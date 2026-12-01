"""WP-002 S3 regression tests for the local gate and run verifier.

FIND-WP002-S2-008: a 0.5 manifest is judged by the timeout it recorded,
bounded by a per-schema-version maximum fixed by DEC-011, not by the verifying
checkout's constants. FIND-WP002-S2-009: the DEC-011 300 s stop rule is
enforced by the gate (STOP_RULE_EXCEEDED, FAIL, exit 1) and by the verifier.
FIND-WP002-S3D-003: every supported schema version has explicit timeout and
stop-rule entries in the verifier (a missing entry fails closed), and the
verifier's stop rule is keyed by schema version, not read from the gate.
Fixtures are synthetic; nothing here runs the real gate. Author tests.
"""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import local_check  # noqa: E402
import verify_local_run  # noqa: E402
from axiomlint.evidence.store import canonical_json, sha256  # noqa: E402
from local_check import (  # noqa: E402
    COMMAND_TIMEOUTS, LOCAL_RUN_SCHEMA_VERSION, SOURCE_IDENTITY_ALGORITHM, STOP_RULE_SECONDS,
    command_inventory, stop_rule_breaches,
)
from verify_local_run import MAX_TIMEOUTS, SCHEMAS, STOP_RULES, verify  # noqa: E402

RETAINED_0_5_PASS = (
    "governance/evidence/wp002-s1-hp/runs/wp002-s1-dev5-1b971d0/gates/20261201T042616Z-259e5cd80a28",
    "governance/evidence/wp002-s1-hp/runs/wp002-s1-clean1-b68b2ac/gates/20261201T043228Z-618d13d8ef77",
)


def row(name: str, wall: float, timeout: int | None = None) -> dict:
    stdout = b"COUNTS discovered=1 executed=1 skipped=0\n" if name == "tests" else b"OK\n"
    argv = dict(command_inventory(sys.executable))[name]
    return {
        "name": name, "argv": argv, "exit_code": 0, "status": "PASS", "wall_seconds": wall,
        "timeout_seconds": COMMAND_TIMEOUTS[name] if timeout is None else timeout,
        "stdout_sha256": sha256(stdout), "stderr_sha256": sha256(b""),
        "stdout_bytes": len(stdout), "stderr_bytes": 0,
    }


class StopRuleFunctionTests(unittest.TestCase):
    def test_rule_is_300_s_for_tests_only(self):
        self.assertEqual(STOP_RULE_SECONDS, {"tests": 300})

    def test_301_s_breaches(self):
        self.assertEqual(stop_rule_breaches([row("tests", 301.0)]), ["tests"])

    def test_299_s_and_exactly_300_s_do_not_breach(self):
        self.assertEqual(stop_rule_breaches([row("tests", 299.0), row("governance", 119.0)]), [])
        self.assertEqual(stop_rule_breaches([row("tests", 300.0)]), [])

    def test_other_commands_have_no_stop_rule(self):
        self.assertEqual(stop_rule_breaches([row("governance", 119.9)]), [])


class GateEnforcementTests(unittest.TestCase):
    """main() with invoke() replaced, so only the stop-rule decision is real."""

    def run_gate(self, tests_wall: float) -> tuple[int, str, str]:
        def fake_invoke(name, argv, root, directory, timeout):
            return row(name, tests_wall if name == "tests" else 1.0, timeout)

        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(local_check, "invoke", fake_invoke), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = local_check.main(["--no-record"])
        return code, out.getvalue(), err.getvalue()

    def test_breach_fails_the_gate_with_a_marker(self):
        code, out, err = self.run_gate(301.0)
        self.assertEqual(code, 1)
        self.assertIn("STOP_RULE_EXCEEDED tests", err)
        self.assertIn("LOCAL_GATE=FAIL", out)

    def test_no_breach_passes_the_gate(self):
        code, out, err = self.run_gate(299.0)
        self.assertEqual(code, 0, err)
        self.assertNotIn("STOP_RULE_EXCEEDED", err)
        self.assertIn("LOCAL_GATE=PASS", out)


class VerifierFixture(unittest.TestCase):
    """Synthetic 0.5 run directory; holds no tests of its own."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.directory = Path(self.tmp.name)
        self.rows = [row(name, 0.1) for name, _ in command_inventory(sys.executable)]

    def tearDown(self):
        self.tmp.cleanup()

    def tests_row(self) -> dict:
        return next(r for r in self.rows if r["name"] == "tests")

    def verify(self) -> list[str]:
        for r in self.rows:
            out = b"COUNTS discovered=1 executed=1 skipped=0\n" if r["name"] == "tests" else b"OK\n"
            (self.directory / f"{r['name']}.stdout.log").write_bytes(out)
            (self.directory / f"{r['name']}.stderr.log").write_bytes(b"")
        schema = (ROOT / "schemas/local-run.schema.json").read_bytes()
        (self.directory / "manifest.schema.json").write_bytes(schema)
        manifest = {
            "schema_version": LOCAL_RUN_SCHEMA_VERSION, "run_id": "fixture-only", "kind": "DEVELOPMENT",
            "source_identity_algorithm": SOURCE_IDENTITY_ALGORITHM, "manifest_schema_sha256": sha256(schema),
            "status": "PASS", "commit": "1" * 40, "dirty": False,
            "source_tree_sha256": "2" * 64, "source_tree_after_sha256": "2" * 64,
            "python": "fixture", "platform": "fixture", "machine": "fixture",
            "environment_policy": "ALLOWLIST_NO_CREDENTIALS", "started_utc": "2026-12-01T00:00:00Z",
            "commands": self.rows, "limitations": ["Synthetic unit-test fixture, not evidence"],
        }
        content = canonical_json(manifest)
        (self.directory / "manifest.json").write_bytes(content)
        (self.directory / "manifest.sha256").write_text(sha256(content) + "\n")
        return verify(self.directory)


class VerifierTests(VerifierFixture):
    def test_fixture_passes(self):
        self.assertEqual(self.verify(), [])

    def test_manifest_with_450_s_tests_step_fails(self):
        self.tests_row()["wall_seconds"] = 450.0
        self.assertTrue(any("STOP_RULE_EXCEEDED" in e for e in self.verify()))

    def test_manifest_with_299_s_tests_step_passes(self):
        self.tests_row()["wall_seconds"] = 299.0
        self.assertEqual(self.verify(), [])

    def test_recorded_timeout_is_the_bound_for_wall_time(self):
        self.tests_row().update(timeout_seconds=120, wall_seconds=130.0)
        self.assertIn("tests: wall time exceeds the recorded timeout", self.verify())

    def test_timeout_above_the_version_maximum_fails(self):
        self.tests_row()["timeout_seconds"] = 601
        self.assertIn("tests: recorded timeout 601 s exceeds the 600 s maximum for schema 0.5", self.verify())

    def test_maximum_does_not_follow_the_current_constant(self):
        # The S2 self-reference case: raising the gate constant together with the
        # manifest no longer verifies, because the maximum is fixed by decision.
        self.tests_row()["timeout_seconds"] = 100000
        with mock.patch.dict(local_check.COMMAND_TIMEOUTS, {"tests": 100000}):
            self.assertIn("tests: recorded timeout 100000 s exceeds the 600 s maximum for schema 0.5",
                          self.verify())

    def test_current_constants_are_within_the_maximum(self):
        self.assertEqual(set(MAX_TIMEOUTS[LOCAL_RUN_SCHEMA_VERSION]), set(COMMAND_TIMEOUTS))
        for name, value in COMMAND_TIMEOUTS.items():
            self.assertLessEqual(value, MAX_TIMEOUTS[LOCAL_RUN_SCHEMA_VERSION][name], name)

    def test_verifier_no_longer_reads_the_gate_constant(self):
        self.assertFalse(hasattr(verify_local_run, "COMMAND_TIMEOUTS"))

    def test_retained_0_5_runs_still_verify(self):
        for run in RETAINED_0_5_PASS:
            self.assertEqual(verify(ROOT / run), [], run)


if __name__ == "__main__":
    unittest.main()


class VersionTableTests(VerifierFixture):
    """FIND-WP002-S3D-003: no schema version verifies without decided limits."""

    def test_every_schema_version_has_timeout_and_stop_rule_entries(self):
        self.assertEqual(set(SCHEMAS), set(MAX_TIMEOUTS))
        self.assertEqual(set(SCHEMAS), set(STOP_RULES))

    def test_0_5_stop_rule_is_the_dec_011_rule(self):
        self.assertEqual(STOP_RULES["0.5"], {"tests": 300})

    def test_schema_version_without_a_timeout_entry_fails_closed(self):
        with mock.patch.dict(verify_local_run.MAX_TIMEOUTS, clear=False):
            del verify_local_run.MAX_TIMEOUTS[LOCAL_RUN_SCHEMA_VERSION]
            errors = self.verify()
        self.assertTrue(any("No recorded timeout maximum or stop rule" in e for e in errors), errors)

    def test_schema_version_without_a_stop_rule_entry_fails_closed(self):
        with mock.patch.dict(verify_local_run.STOP_RULES, clear=False):
            del verify_local_run.STOP_RULES[LOCAL_RUN_SCHEMA_VERSION]
            errors = self.verify()
        self.assertTrue(any("No recorded timeout maximum or stop rule" in e for e in errors), errors)

    def test_command_missing_from_the_version_maximum_fails_closed(self):
        reduced = {k: v for k, v in MAX_TIMEOUTS[LOCAL_RUN_SCHEMA_VERSION].items() if k != "tests"}
        with mock.patch.dict(verify_local_run.MAX_TIMEOUTS, {LOCAL_RUN_SCHEMA_VERSION: reduced}):
            errors = self.verify()
        self.assertTrue(any("tests: no recorded timeout maximum" in e for e in errors), errors)

    def test_raising_the_gate_stop_rule_does_not_rejudge_a_run(self):
        # The S2-008 pattern for the stop rule: a later gate constant must not
        # change the verdict on a retained run.
        self.tests_row()["wall_seconds"] = 450.0
        with mock.patch.dict(local_check.STOP_RULE_SECONDS, {"tests": 1000}):
            self.assertTrue(any("STOP_RULE_EXCEEDED" in e for e in self.verify()))

    def test_verifier_does_not_import_the_gate_stop_rule(self):
        self.assertFalse(hasattr(verify_local_run, "STOP_RULE_SECONDS"))
