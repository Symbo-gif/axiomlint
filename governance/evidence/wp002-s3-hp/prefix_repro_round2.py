"""WP-002 S3 round 2 pre-fix reproduction of FIND-WP002-S3D-001..003 (author evidence, not a test).

Usage (on the HP PC only, from a fresh clone with full history):
    python prefix_repro_round2.py OLD_ROOT NEW_ROOT OUT_JSON

OLD_ROOT is a checkout of the tree the S3 delta review read (b28b2f2), NEW_ROOT
the round-2 head. NEW_ROOT must be a Git clone that contains both commits. Each
probe runs in its own Python process with that tree's src/ and tools/ first on
sys.path, on a temporary copy (or a temporary Git clone) of the tree. A probe
prints whether the reported defect is PRESENT. The expected result is PRESENT
on OLD_ROOT and ABSENT on NEW_ROOT. Probes marked static inspect code or data
instead of running it. Nothing here is a sandbox result or an approval.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IGNORE = shutil.ignore_patterns(".git", "artifacts", "__pycache__", ".venv")
CLAUSES = "governance/requirements/clause-inventory.json"
SUP = "governance/execution/WP-001/S1/post-closure-supersessions.json"
SEAL = "governance/execution/WP-001/S1/authority-seal.json"
DEC011 = "governance/decisions/DEC-011-timeout-and-supersession-chain.json"
REG = "governance/registers/decisions.json"
S1_MANIFEST = "governance/execution/WP-001/S1/artifacts.json"
TESTF = "tests/test_wp_001_delivery.py"
RETAINED_RUN = "governance/evidence/wp002-s1-hp/runs/wp002-s1-dev5-1b971d0/gates/20261201T042616Z-259e5cd80a28"

PROBES = {
    "001a": "dynamic: S3 delta review case K02, CL-100 relabelled NON_NORMATIVE with reason 'background'; "
            "traceability reports nothing about CL-100 or the inventory",
    "001b": "dynamic: S3 delta review case K05, CL-100 NOT_CARRIED with decision_ref README.md; "
            "traceability reports nothing about CL-100 or the inventory",
    "002": "dynamic: S3 delta review case C12, a legitimate new sealed authority (rollback of "
           "tests/test_wp_001_delivery.py to its DEC-008 bytes) committed in a later commit; the tree's own oracle fails",
    "003a": "dynamic: a schema version present in SCHEMAS but missing from MAX_TIMEOUTS (simulated by removing the "
            "0.5 entry); a resealed retained run with a 450 s tests step verifies",
    "003b": "dynamic: the gate's STOP_RULE_SECONDS raised to 1000 s; a resealed retained 0.5 run with a 450 s tests "
            "step verifies (the stop rule is read from the current gate)",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load(path: Path):
    return json.loads(path.read_bytes())


def save(path: Path, value) -> None:
    path.write_bytes((json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


def copy(root: Path, tmp: str) -> Path:
    target = Path(tmp) / "repo"
    shutil.copytree(root, target, ignore=IGNORE)
    return target


def use(root: Path) -> None:
    sys.path[:0] = [str(root / "src"), str(root / "tools")]


def relabel(root: Path, tmp: str, disposition: str, decision_ref: str) -> dict:
    use(root)
    from axiomlint import traceability as t
    repo = copy(root, tmp)
    base = t.check_traceability(repo)
    inventory = load(repo / CLAUSES)
    for clause in inventory["clauses"]:
        if clause["id"] == "CL-100":
            clause.update(disposition=disposition, requirements=[], reason="background", decision_ref=decision_ref)
    save(repo / CLAUSES, inventory)
    after = t.check_traceability(repo)
    new = [e for e in after.errors if e not in base.errors]
    flagged = [e for e in new if "CL-100" in e or "clause-inventory" in e or e.startswith("clause-change-control")]
    return {"present": not flagged, "flagged": flagged[:6], "new_errors": new[:8],
            "verdict_before": base.verdict, "verdict_after": after.verdict}


def probe_001a(root: Path, tmp: str):
    return relabel(root, tmp, "NON_NORMATIVE", "")


def probe_001b(root: Path, tmp: str):
    return relabel(root, tmp, "NOT_CARRIED", "README.md")


def git(repo: Path, *args: str) -> str:
    g = ["git", "-C", str(repo), "-c", "user.name=repro", "-c", "user.email=repro@example.invalid",
         "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false"]
    return subprocess.run([*g, *args], check=True, capture_output=True, text=True, timeout=300).stdout


def probe_002(root: Path, tmp: str):
    commit = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], check=True, capture_output=True,
                            text=True).stdout.strip()
    repo = Path(tmp) / "clone"
    subprocess.run(["git", "-c", "core.autocrlf=false", "clone", "-q", "--no-hardlinks", str(NEW_CLONE), str(repo)],
                   check=True, capture_output=True, timeout=300)
    git(repo, "checkout", "-q", commit)
    data = subprocess.run(["git", "-C", str(repo), "show", f"bf5a8e2:{TESTF}"], check=True,
                          capture_output=True).stdout
    s1 = {r["path"]: r for r in load(repo / S1_MANIFEST)["files"]}[TESTF]["sha256"]
    (repo / TESTF).write_bytes(data)
    rel = "governance/decisions/DEC-912-repro.json"
    record = load(repo / DEC011)
    record["id"] = "DEC-912"
    record["superseded_files"] = [{"path": TESTF, "s1_sha256": s1, "current_sha256": sha(data)}]
    save(repo / rel, record)
    reg = load(repo / REG)
    row = dict(next(r for r in reg if r["id"] == "DEC-011"))
    row.update(id="DEC-912", status="APPROVED", evidence=[rel])
    reg.append(row)
    save(repo / REG, reg)
    seal = load(repo / SEAL)
    seal["records"].append({"path": rel, "sha256": sha((repo / rel).read_bytes()),
                            "bytes": len((repo / rel).read_bytes()), "first_used": "repro C12"})
    save(repo / SEAL, seal)
    sup = load(repo / SUP)
    for entry in sup["entries"]:
        if entry["path"] == TESTF:
            entry["chain"].append({"authority": rel, "previous_authority": entry["authority"],
                                   "previous_sha256": entry["current_sha256"], "new_sha256": sha(data),
                                   "rollback": True})
            entry["authority"], entry["current_sha256"], entry["current_bytes"] = rel, sha(data), len(data)
    save(repo / SUP, sup)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "repro C12")
    env = {**os.environ, "PYTHONPATH": str(repo / "src"), "PYTHONDONTWRITEBYTECODE": "1"}
    checker = subprocess.run([sys.executable, "tools/check_wp001_delivery.py"], cwd=repo, env=env,
                             capture_output=True, text=True, timeout=300)
    oracle_src = (repo / "tests/test_wp_002_s3_oracle.py").read_text(encoding="utf-8")
    # The replayed scenarios inside the new oracle clone this clone again; run only the repository checks.
    names = (["test_wp_002_s3_oracle.GenesisPinTests", "test_wp_002_s3_oracle.AppendOnlySealTests",
              "test_wp_002_s3_oracle.ChainTests"] if "ReviewerScenarioTests" in oracle_src
             else ["test_wp_002_s3_oracle"])
    oracle = subprocess.run([sys.executable, "-m", "unittest", *names], cwd=repo / "tests", env=env,
                            capture_output=True, text=True, timeout=600)
    return {"present": oracle.returncode != 0, "checker_rc": checker.returncode,
            "checker_tail": (checker.stdout + checker.stderr)[-600:], "oracle_rc": oracle.returncode,
            "oracle_tests": names, "oracle_tail": oracle.stderr[-1500:]}


def resealed_450(root: Path, tmp: str) -> Path:
    from axiomlint.evidence.store import canonical_json, sha256
    run = Path(tmp) / "run"
    shutil.copytree(root / RETAINED_RUN, run)
    manifest = load(run / "manifest.json")
    for row in manifest["commands"]:
        if row["name"] == "tests":
            row["wall_seconds"] = 450.0
    content = canonical_json(manifest)
    (run / "manifest.json").write_bytes(content)
    (run / "manifest.sha256").write_text(sha256(content) + "\n")
    return run


def probe_003a(root: Path, tmp: str):
    use(root)
    import verify_local_run
    run = resealed_450(root, tmp)
    control = verify_local_run.verify(run)
    del verify_local_run.MAX_TIMEOUTS["0.5"]
    errors = verify_local_run.verify(run)
    return {"present": not errors, "errors": errors[:5], "control_errors": control[:5],
            "schemas_without_timeout_entry": sorted(set(verify_local_run.SCHEMAS) - set(verify_local_run.MAX_TIMEOUTS))}


def probe_003b(root: Path, tmp: str):
    use(root)
    import local_check
    import verify_local_run
    run = resealed_450(root, tmp)
    control = verify_local_run.verify(run)
    local_check.STOP_RULE_SECONDS["tests"] = 1000
    if hasattr(verify_local_run, "STOP_RULE_SECONDS"):
        verify_local_run.STOP_RULE_SECONDS["tests"] = 1000
    errors = verify_local_run.verify(run)
    return {"present": not any("STOP_RULE_EXCEEDED" in e for e in errors), "errors": errors[:5],
            "control_errors": control[:5]}


NEW_CLONE = Path(os.environ.get("REPRO_NEW_CLONE", "."))


def child(number: str, root: str) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        try:
            result = globals()[f"probe_{number}"](Path(root), tmp)
        except Exception as exc:  # recorded, never hidden
            result = {"present": None, "error": f"{type(exc).__name__}: {exc}"}
    print(json.dumps(result))


def main() -> int:
    if sys.argv[1] == "--child":
        child(sys.argv[2], sys.argv[3])
        return 0
    old, new, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3])
    env = {**os.environ, "REPRO_NEW_CLONE": str(new)}
    results, ok = [], True
    for number, description in PROBES.items():
        row = {"finding": f"FIND-WP002-S3D-{number[:3]}", "probe_id": number, "probe": description}
        for label, root in (("old", old), ("new", new)):
            proc = subprocess.run([sys.executable, __file__, "--child", number, str(root)],
                                  capture_output=True, text=True, timeout=1800, env=env)
            try:
                row[label] = json.loads(proc.stdout.strip().splitlines()[-1])
            except Exception:
                row[label] = {"present": None, "rc": proc.returncode, "stderr": proc.stderr[-1500:]}
        row["verdict"] = ("REPRODUCED_PRE_FIX_AND_ABSENT_POST_FIX"
                          if row["old"].get("present") is True and row["new"].get("present") is False
                          else "INCONCLUSIVE")
        ok &= row["verdict"].startswith("REPRODUCED")
        results.append(row)
        print(row["probe_id"], row["verdict"])
    out.write_text(json.dumps({"old_root": str(old), "new_root": str(new), "python": sys.version,
                               "results": results}, indent=2) + "\n", encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
