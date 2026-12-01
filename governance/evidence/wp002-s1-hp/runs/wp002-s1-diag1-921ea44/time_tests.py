"""DIAGNOSTIC ONLY (DEC-011 item 1): per-test and per-module wall times of the
repository unittest suite, run outside the gate. Not gate evidence.

Run from a clone root. The parent re-executes itself in the gate's child
environment (tools/local_check.child_environment) so timings are comparable.
"""
import json, subprocess, sys, time, unittest
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "tools"))


def child(out: Path) -> int:
    times = []

    class Result(unittest.TextTestResult):
        def startTest(self, test):
            self._started = time.perf_counter(); super().startTest(test)

        def stopTest(self, test):
            times.append((test.id(), time.perf_counter() - self._started)); super().stopTest(test)

    from axiomlint.governance import check
    from axiomlint.traceability import check_traceability
    probes = {}
    for name, fn in (("governance.check", check), ("check_traceability", check_traceability)):
        samples = []
        for _ in range(3):
            t = time.perf_counter(); fn(ROOT); samples.append(time.perf_counter() - t)
        probes[name] = samples
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern="test_*.py")
    started = time.perf_counter()
    result = unittest.TextTestRunner(verbosity=1, resultclass=Result).run(suite)
    total = time.perf_counter() - started
    modules = {}
    for test_id, seconds in times:
        key = test_id.split(".")[0]
        count, acc = modules.get(key, (0, 0.0)); modules[key] = (count + 1, acc + seconds)
    report = {
        "kind": "DIAGNOSTIC_NOT_GATE_EVIDENCE", "total_seconds": total, "tests_run": result.testsRun,
        "failures": len(result.failures), "errors": len(result.errors), "skipped": len(result.skipped),
        "in_process_probes_seconds": probes,
        "modules": {k: {"tests": c, "seconds": s} for k, (c, s) in sorted(modules.items(), key=lambda kv: -kv[1][1])},
        "slowest_tests": sorted(times, key=lambda kv: -kv[1])[:40],
    }
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "timing.json").resolve()
    if len(sys.argv) > 1 and sys.argv[1] == "--child":
        raise SystemExit(child(out))
    from local_check import child_environment
    raise SystemExit(subprocess.run([sys.executable, __file__, "--child", str(out)], cwd=ROOT,
                                    env=child_environment(ROOT), check=False).returncode)
