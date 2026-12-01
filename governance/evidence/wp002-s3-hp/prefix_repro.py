"""WP-002 S3 pre-fix reproduction of FIND-WP002-S2-001..010 (author evidence, not a test).

Usage (on the HP PC only, from a fresh clone):
    python prefix_repro.py OLD_ROOT NEW_ROOT OUT_JSON

OLD_ROOT is a checkout of the S2-reviewed tree (522a969, which contains the S1
code S2 audited), NEW_ROOT the S3 remediated head. Every probe runs in its own
Python process with that tree's src/ and tools/ first on sys.path, on a
temporary copy of the tree where it mutates files. A probe prints whether the
reported defect is PRESENT. The expected result is PRESENT on OLD_ROOT (the
finding reproduces before the fix, for the reason S2 gave) and ABSENT on
NEW_ROOT. Probes marked static inspect code or data instead of running it;
they are weaker and are labelled so in the output. Nothing here is a sandbox
result or an approval.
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
SUP = "governance/execution/WP-001/S1/post-closure-supersessions.json"
MANIFEST = "governance/execution/WP-001/S1/author-manifest.json"
DEC008 = "governance/decisions/DEC-008-amd003-control-changes.json"
DEC011 = "governance/decisions/DEC-011-timeout-and-supersession-chain.json"
GOV_PY = "src/axiomlint/governance.py"
RETAINED_RUN = "governance/evidence/wp002-s1-hp/runs/wp002-s1-dev5-1b971d0/gates/20261201T042616Z-259e5cd80a28"

PROBES = {
    "001": "dynamic: drop the only register row carrying a mandatory plan clause (reverse links and history kept consistent); traceability reports no error",
    "002": "dynamic: S2 case C03, widen DEC-008 in place to cover methodology.md; delivery checker reports no error",
    "003": "dynamic: S2 case C04, extra '9.9' map entry in governance.py with DEC-011 and the chain rewritten to match; the narrowness test passes",
    "004": "dynamic: S2 case C06, schema-invalid JSON evidence with superseded_files on an APPROVED decision; delivery checker reports no error",
    "005": "static: no test module outside the delivery checker pins the checker's current digest",
    "006": "static: the supersessions schema has no rollback field, so a restore to earlier approved bytes cannot be recorded",
    "007": "dynamic: vague_terms() misses S2 words (safe, rigorous, complete, calibrated, appropriately, acceptably); acceptance-field scanning is covered by tests, not this probe",
    "008": "dynamic: S2 case T03, the retained 0.5 run fails verification once the gate constant changes to 900 s",
    "009": "dynamic: S2 case T02, a resealed 0.5 manifest with a 450 s tests step verifies; the gate has no stop-rule status",
    "010": "static: REQ-FUNC-006 lists abstention reasons as a closed list ('one reason from')",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path: Path, value, indent=2) -> None:
    path.write_text(json.dumps(value, indent=indent) + "\n", encoding="utf-8")


def copy(root: Path, tmp: str) -> Path:
    target = Path(tmp) / "repo"
    shutil.copytree(root, target, ignore=IGNORE)
    return target


def use(root: Path) -> None:
    sys.path[:0] = [str(root / "src"), str(root / "tools")]


def rechain(repo: Path, path: str, authority: str) -> None:
    """Rebind the supersession entry, its last link and the authority row to the file's bytes."""
    data = (repo / path).read_bytes()
    digest = sha(data)
    sup = load(repo / SUP)
    for entry in sup["entries"]:
        if entry["path"] == path:
            entry["current_sha256"], entry["current_bytes"] = digest, len(data)
            if entry.get("chain"):
                link = entry["chain"][-1]
                for key in ("new_sha256", "current_sha256"):
                    if key in link:
                        link[key] = digest
                for key in ("new_bytes", "current_bytes"):
                    if key in link:
                        link[key] = len(data)
    dump(repo / SUP, sup)
    dec = load(repo / authority)
    for item in dec["superseded_files"]:
        if item["path"] == path:
            item["current_sha256"] = digest
    dump(repo / authority, dec, indent=1)


def run_unittest(repo: Path, name: str) -> tuple[int, str]:
    proc = subprocess.run([sys.executable, "-m", "unittest", name], cwd=repo, capture_output=True, text=True,
                          env={**os.environ, "PYTHONPATH": str(repo / "src")}, timeout=600)
    return proc.returncode, (proc.stdout + proc.stderr)[-1500:]


def probe_001(root: Path, tmp: str):
    use(root)
    from axiomlint import traceability as t
    repo = copy(root, tmp)
    req_path, trace_path = repo / "governance/requirements/requirements.json", repo / "governance/requirements/traceability.json"
    hist_path = repo / "governance/requirements/baseline-history.json"
    base = t.check_traceability(repo)
    rid = "REQ-SAFE-002"  # carries the plan clause naming the syscall/container policy
    rows = [r for r in load(req_path) if r["id"] != rid]
    trace = load(trace_path)
    for s in trace["plan_sections"]:
        s["requirements"] = [x for x in s["requirements"] if x != rid]
    for p in trace["packages"]:
        p["owned"] = [x for x in p["owned"] if x != rid]
    dump(trace_path, trace)
    data = (json.dumps(rows, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    req_path.write_bytes(data)
    hist = load(hist_path)
    current = [b for b in hist["baselines"] if b["status"] != "SUPERSEDED"][0]
    current["sha256"], current["bytes"] = sha(data), len(data)
    by_id = {r["id"]: r for r in rows}
    last = hist["transitions"][-1]
    last["changes"] = [c for c in last["changes"] if c["id"] in by_id or c["change"] == "RETIRED"]
    for c in hist["transitions"][-1]["changes"]:
        if c["id"] in by_id and c["change"] in ("ADDED", "MODIFIED"):
            c["current_sha256"] = t.row_digest(by_id[c["id"]])
    dump(hist_path, hist)
    after = t.check_traceability(repo)
    clause = [e for e in after.errors if "clause" in e]
    return {"present": not clause, "baseline_errors": list(base.errors)[:5],
            "errors_after_drop": list(after.errors)[:8]}


def probe_002(root: Path, tmp: str):
    use(root)
    import check_wp001_delivery as c
    repo = copy(root, tmp)
    frozen = {r["path"]: r for r in load(repo / MANIFEST)["files"]}
    target = "governance/standards/methodology.md"
    with (repo / target).open("ab") as stream:
        stream.write(b"\nWidened without approval\n")
    data = (repo / target).read_bytes()
    dec = load(repo / DEC008)
    dec["superseded_files"].append({"path": target, "s1_sha256": frozen[target]["sha256"], "current_sha256": sha(data)})
    dump(repo / DEC008, dec, indent=1)
    sup = load(repo / SUP)
    sup["entries"].append({"path": target, "s1_sha256": frozen[target]["sha256"], "s1_bytes": frozen[target]["bytes"],
                           "current_sha256": sha(data), "current_bytes": len(data), "authority": DEC008,
                           "reason": "C03 reproduction"})
    dump(repo / SUP, sup)
    errors = c.check(repo)
    return {"present": not any("DEC-008" in e or target in e for e in errors), "errors": errors[:8]}


def probe_003(root: Path, tmp: str):
    repo = copy(root, tmp)
    text = (repo / GOV_PY).read_text(encoding="utf-8")
    old = '"0.5": "local-run"}'
    assert old in text, "map line not found"
    (repo / GOV_PY).write_bytes(text.replace(old, '"0.5": "local-run", "9.9": "local-run-9.9"}', 1).encode("utf-8"))
    rechain(repo, GOV_PY, DEC011)
    if (repo / "tests/test_wp_002_s3_chain.py").exists():
        name = "tests.test_wp_002_s3_chain.GovernancePyNarrownessTests"
    else:
        name = "tests.test_wp_002_dec011.GovernanceSchemaMapTests.test_governance_py_differs_from_dec008_bytes_only_in_the_map"
    rc, tail = run_unittest(repo, name)
    return {"present": rc == 0, "test": name, "rc": rc, "tail": tail}


def probe_004(root: Path, tmp: str):
    use(root)
    import check_wp001_delivery as c
    repo = copy(root, tmp)
    path = "governance/decisions/DEC-950-repro.json"
    (repo / path).write_text(json.dumps({"id": "DEC-950", "superseded_files": [
        {"path": "f.py", "s1_sha256": "a" * 64, "current_sha256": "e" * 64}]}), encoding="utf-8")
    reg = load(repo / "governance/registers/decisions.json")
    reg.append({"id": "DEC-950", "category": "DECISION", "status": "APPROVED", "severity": "NA", "owner": "repro",
                "summary": "repro", "requirements": [], "evidence": [path], "disposition": "repro",
                "blocking_gate": "NONE", "approval_ref": ""})
    dump(repo / "governance/registers/decisions.json", reg)
    errors = c.check(repo)
    return {"present": not any(path in e for e in errors), "errors": errors[:8]}


def probe_005(root: Path, tmp: str):
    current = sha((root / "tools/check_wp001_delivery.py").read_bytes())
    pinning = []
    for test in sorted((root / "tests").glob("test_*.py")):
        source = test.read_text(encoding="utf-8")
        if current in source and "check_wp001_delivery" not in source.replace("tools/check_wp001_delivery.py", ""):
            pinning.append(test.name)
    return {"present": not pinning, "checker_sha256": current, "independent_pinning_tests": pinning}


def probe_006(root: Path, tmp: str):
    sup = load(root / SUP)
    text = json.dumps(load(root / "schemas/wp001-supersessions.schema.json"))
    return {"present": "rollback" not in text, "supersessions_schema_version": sup["schema_version"]}


def probe_007(root: Path, tmp: str):
    use(root)
    from axiomlint import traceability as t
    words = "The result is safe, rigorous, complete and calibrated; appropriately and acceptably adequate."
    found = {w.lower() for w in t.vague_terms(words)}
    wanted = {"safe", "rigorous", "complete", "calibrated", "appropriately", "acceptably"}
    return {"present": not wanted <= found, "found": sorted(found), "missing": sorted(wanted - found)}


def probe_008(root: Path, tmp: str):
    use(root)
    import local_check
    import verify_local_run
    local_check.COMMAND_TIMEOUTS["tests"] = 900
    if hasattr(verify_local_run, "COMMAND_TIMEOUTS"):
        verify_local_run.COMMAND_TIMEOUTS["tests"] = 900
    errors = verify_local_run.verify(root / RETAINED_RUN)
    return {"present": bool(errors), "errors": errors[:5]}


def probe_009(root: Path, tmp: str):
    use(root)
    import local_check
    import verify_local_run
    from axiomlint.evidence.store import canonical_json, sha256
    src = root / RETAINED_RUN
    run = Path(tmp) / "run"
    shutil.copytree(src, run)
    manifest = load(run / "manifest.json")
    for row in manifest["commands"]:
        if row["name"] == "tests":
            row["wall_seconds"] = 450.0
    content = canonical_json(manifest)
    (run / "manifest.json").write_bytes(content)
    (run / "manifest.sha256").write_text(sha256(content) + "\n")
    errors = verify_local_run.verify(run)
    gate_has_status = hasattr(local_check, "STOP_RULE_SECONDS")
    return {"present": not errors or not gate_has_status, "errors": errors[:5], "gate_stop_rule": gate_has_status}


def probe_010(root: Path, tmp: str):
    row = next(r for r in load(root / "governance/requirements/requirements.json") if r["id"] == "REQ-FUNC-006")
    return {"present": "one reason from" in row["statement"], "statement": row["statement"]}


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
    results, ok = [], True
    for number, description in PROBES.items():
        row = {"finding": f"FIND-WP002-S2-{number}", "probe": description}
        for label, root in (("old", old), ("new", new)):
            proc = subprocess.run([sys.executable, __file__, "--child", number, str(root)],
                                  capture_output=True, text=True, timeout=900)
            try:
                row[label] = json.loads(proc.stdout.strip().splitlines()[-1])
            except Exception:
                row[label] = {"present": None, "rc": proc.returncode, "stderr": proc.stderr[-1500:]}
        row["verdict"] = ("REPRODUCED_PRE_FIX_AND_ABSENT_POST_FIX"
                          if row["old"].get("present") is True and row["new"].get("present") is False
                          else "INCONCLUSIVE")
        ok &= row["verdict"].startswith("REPRODUCED")
        results.append(row)
        print(row["finding"], row["verdict"])
    out.write_text(json.dumps({"old_root": str(old), "new_root": str(new), "python": sys.version,
                               "results": results}, indent=2) + "\n", encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
