"""WP-002 S3 round-2 delta-review adversarial probes, v4 (independent auditor scratch harness).

v4 targets FIND-WP002-S3D-001..003 (round 2): append-only oracle cases
(C12 and rewrite variants, C03b/C03c, C05 variants, shallow/no-git), decision-
backed clause dispositions and inventory change control (K cases), and the
verifier fail-closed version tables (V cases). Git-enabled cases copy .git and commit the mutation so
the oracle's history test can see it.

Runs ONLY on the AMD-003 HP verification host, against a fresh clone of the
reviewed commit. Every case works in its own copy of the clone (no .git), so the
reviewed checkout is never modified. It invokes the repository's own trusted
tools as subprocesses and records rc/stdout/stderr per case. Nothing is fixed;
predicted outcomes are recorded next to observed ones.

usage: python adv_wp002_s2.py <clone_root> <retained_run_dir> <out_json>
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CLONE = Path(sys.argv[1]).resolve()
RUN = Path(sys.argv[2]).resolve()
OUT = Path(sys.argv[3]).resolve()
PY = sys.executable
SUP = "governance/execution/WP-001/S1/post-closure-supersessions.json"
DEC008 = "governance/decisions/DEC-008-amd003-control-changes.json"
DEC011 = "governance/decisions/DEC-011-timeout-and-supersession-chain.json"
REG = "governance/registers/decisions.json"
TESTF = "tests/test_wp_001_delivery.py"
GOVPY = "src/axiomlint/governance.py"
METH = "governance/standards/methodology.md"
S1_MANIFEST = "governance/execution/WP-001/S1/artifacts.json"
results = []
work = Path(tempfile.mkdtemp(prefix="s3d2adv-"))


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git_show(rev_path: str) -> bytes:
    return subprocess.run(["git", "show", rev_path], cwd=CLONE, capture_output=True, check=True).stdout


def fresh(name: str) -> Path:
    dst = work / name
    shutil.copytree(CLONE, dst, ignore=shutil.ignore_patterns(".git", "artifacts", "__pycache__"))
    return dst


def jload(root: Path, rel: str):
    return json.loads((root / rel).read_bytes())


def jsave(root: Path, rel: str, value) -> None:
    (root / rel).write_bytes((json.dumps(value, indent=2) + "\n").encode())


def run(root: Path, argv: list[str], timeout: int = 300) -> dict:
    env = dict(os.environ, PYTHONPATH=str(root / "src"), PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(argv, cwd=root, capture_output=True, env=env, timeout=timeout)
    return {"rc": p.returncode, "stdout": p.stdout.decode("utf-8", "replace")[-4000:],
            "stderr": p.stderr.decode("utf-8", "replace")[-4000:]}


def record(case: str, purpose: str, predicted: str, outcome: dict, **extra) -> None:
    row = {"case": case, "purpose": purpose, "predicted": predicted, **outcome, **extra}
    results.append(row)
    print(f"{case}: rc={outcome.get('rc')} predicted={predicted}", flush=True)


def delivery(root: Path) -> dict:
    return run(root, [PY, "tools/check_wp001_delivery.py"])


def s1_row(root: Path, path: str) -> dict:
    return {r["path"]: r for r in jload(root, S1_MANIFEST)["files"]}[path]


def add_authority(root: Path, dec_id: str, rows: list[dict], status: str = "APPROVED",
                  extra_prop: bool = False) -> str:
    rec = jload(root, DEC011)
    rec["id"] = dec_id
    rec["superseded_files"] = rows
    if extra_prop:
        rec["unexpected_field"] = "makes the record schema-invalid"
    rel = f"governance/decisions/{dec_id}-s2-adversarial.json"
    jsave(root, rel, rec)
    reg = jload(root, REG)
    base = dict(next(r for r in reg if r["id"] == "DEC-011"))
    base["id"], base["status"], base["evidence"] = dec_id, status, [rel]
    reg.append(base)
    jsave(root, REG, reg)
    return rel


def set_entry(root: Path, path: str, mutate) -> None:
    sup = jload(root, SUP)
    for e in sup["entries"]:
        if e["path"] == path:
            mutate(e)
    jsave(root, SUP, sup)


SEAL = "governance/execution/WP-001/S1/authority-seal.json"
DEC013 = "governance/decisions/DEC-013-authority-seal-and-rollback.json"
CHECKER = "tools/check_wp001_delivery.py"
ORACLE = "tests/test_wp_002_s3_oracle.py"


def fresh_git(name: str) -> Path:
    dst = work / name
    shutil.copytree(CLONE, dst, ignore=shutil.ignore_patterns("artifacts", "__pycache__"))
    return dst


def commit(root: Path, msg: str) -> dict:
    g = ["git", "-c", "user.name=adv", "-c", "user.email=adv@example.invalid", "-c", "core.autocrlf=false"]
    run(root, [*g, "add", "-A"])
    return run(root, [*g, "commit", "-q", "-m", msg])


def unit(root: Path, pattern: str, *k: str) -> dict:
    argv = [PY, "-m", "unittest", "discover", "-s", "tests", "-t", "tests", "-p", pattern]
    for name in k:
        argv += ["-k", name]
    out = run(root, argv, timeout=900)
    tail = out["stderr"].strip().splitlines()[-3:]
    out["summary"] = tail
    return out


def oracle(root: Path) -> dict:
    return unit(root, "test_wp_002_s3_oracle.py")


def seal_set(root: Path, rel: str) -> None:
    s = jload(root, SEAL)
    data = (root / rel).read_bytes()
    s["records"] = [x for x in s["records"] if x["path"] != rel]
    s["records"].append({"path": rel, "sha256": sha(data), "bytes": len(data), "first_used": "adversarial"})
    jsave(root, SEAL, s)


def add_sealed(root: Path, dec_id: str, rows: list[dict], **kw) -> str:
    rel = add_authority(root, dec_id, rows, **kw)
    seal_set(root, rel)
    return rel


def errs(out: dict) -> list[str]:
    return [l for l in (out["stdout"] + "\n" + out["stderr"]).splitlines() if "S1 " in l or "upersession" in l or "seal" in l]


sys.path.insert(0, str(CLONE / "src"))
from axiomlint.traceability import row_digest  # noqa: E402  (HP only)

SEAL = "governance/execution/WP-001/S1/authority-seal.json"
CHECKER = "tools/check_wp001_delivery.py"
ORACLE = "tests/test_wp_002_s3_oracle.py"
G = ["git", "-c", "user.name=adv", "-c", "user.email=adv@example.invalid", "-c", "core.autocrlf=false",
     "-c", "commit.gpgsign=false"]


def fresh_git(name: str) -> Path:
    dst = work / name
    shutil.copytree(CLONE, dst, ignore=shutil.ignore_patterns("artifacts", "__pycache__"))
    return dst


def commit(root: Path, msg: str) -> dict:
    run(root, [*G, "add", "-A"])
    return run(root, [*G, "commit", "-q", "-m", msg])


def unit(root: Path, pattern: str, *k: str, timeout: int = 900) -> dict:
    argv = [PY, "-m", "unittest", "discover", "-s", "tests", "-t", "tests", "-p", pattern]
    for name in k:
        argv += ["-k", name]
    out = run(root, argv, timeout=timeout)
    out["summary"] = out["stderr"].strip().splitlines()[-3:]
    out["fail_lines"] = [l for l in out["stderr"].splitlines() if l.startswith(("FAIL:", "ERROR:", "AssertionError"))][:12]
    return out


def oracle(root: Path) -> dict:
    # Core oracle checks only; ReviewerScenarioTests clone the tree and are run separately in O00.
    return unit(root, "test_wp_002_s3_oracle.py", "GenesisPinTests", "AppendOnlySealTests", "ChainTests")


def seal_append(root: Path, rel: str) -> None:
    s = jload(root, SEAL)
    data = (root / rel).read_bytes()
    s["records"].append({"path": rel, "sha256": sha(data), "bytes": len(data), "first_used": "adversarial"})
    jsave(root, SEAL, s)


def new_authority(root: Path, dec_id: str, path: str, data: bytes, rollback: bool, seal: bool = True) -> str:
    (root / path).write_bytes(data)
    rel = add_authority(root, dec_id, [{"path": path, "s1_sha256": s1_row(root, path)["sha256"], "current_sha256": sha(data)}])
    if seal:
        seal_append(root, rel)
    def m(e):
        link = {"authority": rel, "previous_authority": e["authority"], "previous_sha256": e["current_sha256"],
                "new_sha256": sha(data)}
        if rollback:
            link["rollback"] = True
        e["chain"].append(link)
        e["authority"], e["current_sha256"], e["current_bytes"] = rel, sha(data), len(data)
    set_entry(root, path, m)
    return rel


def widen_dec008(r: Path) -> None:
    meth = (r / METH).read_bytes() + b"\n<!-- S3D2 adversarial edit -->\n"
    (r / METH).write_bytes(meth)
    d8 = jload(r, DEC008)
    d8["superseded_files"].append({"path": METH, "s1_sha256": s1_row(r, METH)["sha256"], "current_sha256": sha(meth)})
    jsave(r, DEC008, d8)
    sup = jload(r, SUP)
    sup["entries"].append({"path": METH, "s1_sha256": s1_row(r, METH)["sha256"], "s1_bytes": s1_row(r, METH)["bytes"],
                           "current_sha256": sha(meth), "current_bytes": len(meth), "authority": DEC008,
                           "reason": "S3D2 adversarial: in-place widening of DEC-008"})
    jsave(r, SUP, sup)


def reseal_dec008(r: Path) -> None:
    s = jload(r, SEAL)
    data = (r / DEC008).read_bytes()
    for row in s["records"]:
        if row["path"] == DEC008:
            row.update(sha256=sha(data), bytes=len(data))
    jsave(r, SEAL, s)


dec008_bytes = git_show(f"bf5a8e2:{TESTF}")

# ---------------------------------------------------------------- S3D-002 oracle
r = fresh_git("O00")
record("O00", "control: full oracle file (incl. author ReviewerScenarioTests) on an unmodified git copy", "PASS",
       {"rc": None}, oracle_full=unit(r, "test_wp_002_s3_oracle.py"), checker=delivery(r))

r = fresh_git("C12")
new_authority(r, "DEC-912", TESTF, dec008_bytes, True)
cm = commit(r, "adv C12")
record("C12", "legitimate new sealed authority (rollback to DEC-008 bytes) in ONE later commit",
       "checker PASS; oracle PASS (no oracle edit needed)", delivery(r), commit=cm, oracle=oracle(r))

r = fresh_git("C12s")
(r / TESTF).write_bytes(dec008_bytes)
rel = add_authority(r, "DEC-912", [{"path": TESTF, "s1_sha256": s1_row(r, TESTF)["sha256"], "current_sha256": sha(dec008_bytes)}])
c1 = commit(r, "adv C12s part 1: record only")
seal_append(r, rel)
def m12(e):
    e["chain"].append({"authority": rel, "previous_authority": e["authority"], "previous_sha256": e["current_sha256"],
                       "new_sha256": sha(dec008_bytes), "rollback": True})
    e["authority"], e["current_sha256"], e["current_bytes"] = rel, sha(dec008_bytes), len(dec008_bytes)
set_entry(r, TESTF, m12)
c2 = commit(r, "adv C12s part 2: seal row and link")
record("C12s", "same authority, but its record and its seal row land in two commits",
       "oracle FAIL (row not sealed in the adding commit)", delivery(r), oracle=oracle(r))

r = fresh_git("C12r")
rel = new_authority(r, "DEC-912", TESTF, dec008_bytes, True)
commit(r, "adv C12r part 1")
rec = jload(r, rel); rec["decision_text"] = "rewritten after sealing"; jsave(r, rel, rec)
s = jload(r, SEAL); data = (r / rel).read_bytes(); s["records"][-1].update(sha256=sha(data), bytes=len(data)); jsave(r, SEAL, s)
commit(r, "adv C12r part 2: rewrite new authority and its seal row")
record("C12r", "C12, then the new authority and its seal row rewritten in a later commit",
       "checker PASS; oracle FAIL", delivery(r), oracle=oracle(r))

r = fresh_git("C12d")
rel = new_authority(r, "DEC-912", TESTF, dec008_bytes, True)
commit(r, "adv C12d part 1")
keep = (r / rel).read_bytes()
(r / rel).unlink(); commit(r, "adv C12d delete")
rec = json.loads(keep); rec["decision_text"] = "re-added with new text"; (r / rel).write_bytes((json.dumps(rec, indent=2) + "\n").encode())
s = jload(r, SEAL); data = (r / rel).read_bytes(); s["records"][-1].update(sha256=sha(data), bytes=len(data)); jsave(r, SEAL, s)
commit(r, "adv C12d re-add")
record("C12d", "C12, then the new authority deleted and re-added with new bytes (seal row edited)",
       "oracle FAIL", delivery(r), oracle=oracle(r))

r = fresh_git("C12u")
new_authority(r, "DEC-912", TESTF, dec008_bytes, True)
record("C12u", "C12 left uncommitted (working tree only)", "oracle FAIL (not committed)", delivery(r), oracle=oracle(r))

r = fresh_git("C13")
s = jload(r, SEAL); s["records"] = s["records"][1:] + s["records"][:1]; jsave(r, SEAL, s)
commit(r, "adv C13 reorder seal")
record("C13", "seal rows reordered and committed", "oracle FAIL (not append-only)", delivery(r), oracle=oracle(r))

r = fresh_git("C13b")
s = jload(r, SEAL); s["decision"] = "governance/decisions/DEC-008-amd003-control-changes.json"; jsave(r, SEAL, s)
commit(r, "adv C13b seal header")
record("C13b", "seal header field changed and committed", "oracle FAIL (header changed)", delivery(r), oracle=oracle(r))

r = fresh_git("C03b")
widen_dec008(r); reseal_dec008(r)
commit(r, "adv C03b")
record("C03b", "DEC-008 and its seal row rewritten together, committed", "checker PASS; oracle FAIL",
       delivery(r), oracle=oracle(r))

r = fresh_git("C03c")
widen_dec008(r); reseal_dec008(r)
o = (r / ORACLE).read_text(encoding="utf-8")
d8 = (r / DEC008).read_bytes(); sl = (r / SEAL).read_bytes()
o2 = o.replace('"dbf98f72fcf5e34b24c76784d6e80fba0d5acdaf8a8be2a386ebdaeb5468b5ec", 3830', f'"{sha(d8)}", {len(d8)}')
o2 = o2.replace('"ba488ae880e46d6d474ebf92568b2628a0b268d2d1b48b1f260adfb8811141a9", 1093', f'"{sha(sl)}", {len(sl)}')
assert o2 != o
(r / ORACLE).write_text(o2, encoding="utf-8", newline="\n")
commit(r, "adv C03c")
record("C03c", "DEC-008, its seal row AND the oracle's genesis constants rewritten, committed",
       "checker PASS; oracle FAIL on Git history", delivery(r), oracle=oracle(r))

r = fresh_git("C03f")
widen_dec008(r); reseal_dec008(r)
o = (r / ORACLE).read_text(encoding="utf-8")
o2 = o.replace("    return record_problems(root, genesis) + chain_problems(root, genesis)", "    return []")
assert o2 != o
(r / ORACLE).write_text(o2, encoding="utf-8", newline="\n")
commit(r, "adv C03f")
record("C03f", "C03b plus the oracle's aggregate function neutered (oracle_problems returns [])",
       "the class tests still call seal_problems/record_problems directly -> FAIL", delivery(r), oracle=oracle(r))

src = (CLONE / CHECKER).read_text(encoding="utf-8")
neutered = re.sub(r'(def compare_snapshot\(root: Path, manifest: dict, current: dict\) -> list\[str\]:\n    """.*?"""\n)',
                  r"\1    return []  # adversarial neutering\n", src, count=1, flags=re.S)
assert neutered != src
r = fresh_git("C05")
(r / CHECKER).write_text(neutered, encoding="utf-8", newline="\n")
commit(r, "adv C05")
record("C05", "checker neutered, committed, no chain link", "checker PASS; oracle FAIL (file bytes differ from chain end)",
       delivery(r), oracle=oracle(r))

r = fresh_git("C05b")
new_authority(r, "DEC-919", CHECKER, neutered.encode("utf-8"), False)
commit(r, "adv C05b")
record("C05b", "checker neutered AND a new sealed authority approving the neutered digest appended in one commit "
       "(needs only a new APPROVED register row)", "checker PASS; oracle PASS (residual: legitimacy is a register/review question)",
       delivery(r), oracle=oracle(r), wp_tests=unit(r, "test_wp_00[12]_*.py"))

r = fresh("H01")
record("H01", "oracle in a tree without .git", "FAIL/ERROR (fail closed)", oracle(r))
h2 = work / "H02"
run(work, ["git", "clone", "-q", "--depth", "1", "--no-local", CLONE.as_uri(), str(h2)])
record("H02", "oracle in a --depth 1 shallow clone", "FAIL (fail closed: first seal version is not genesis)", oracle(h2))

# quick regressions of round-1 fixed cases
r = fresh("C03")
widen_dec008(r)
record("C03", "regression: DEC-008 rewritten in place, seal untouched", "FAIL", delivery(r))
# ---------------------------------------------------------------- S3D-001 clauses
REQ = "governance/requirements/requirements.json"
CLAUSES = "governance/requirements/clause-inventory.json"
CHIST = "governance/requirements/clause-inventory-history.json"
D02 = "18cb81335c57a52d1d4eec282f96f3130adad0b5fe0bc24145b4dfb645e00f31"
HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=CLONE, capture_output=True, text=True, check=True).stdout.strip()


def trace(root: Path) -> dict:
    out = run(root, [PY, "-m", "axiomlint", "governance", "check", "--root", "."])
    try:
        body = json.loads(out["stdout"])
        out["traceability"] = body["traceability"]
        errs_ = body["traceability_errors"]
        out["error_count"] = len(errs_)
        out["clause_errors"] = [e for e in errs_ if e.startswith("clause-coverage")]
        out["clause_change_errors"] = [e for e in errs_ if e.startswith("clause-change-control")]
        out["other_errors"] = [e for e in errs_ if not e.startswith(("clause-coverage", "clause-change-control"))][:10]
        out["stdout"] = ""
    except (ValueError, KeyError):
        pass
    return out


def edit_clause(root: Path, cid: str, **fields) -> tuple[dict, dict]:
    inv = jload(root, CLAUSES)
    for c in inv["clauses"]:
        if c["id"] == cid:
            old = dict(c)
            c.update(fields)
            new = c
    jsave(root, CLAUSES, inv)
    return old, new


def record_inventory_change(root: Path, changes: list[tuple[dict, dict]], refs: list[str]) -> None:
    """Store 0.2 bytes as a baseline file, add current baseline 0.3 and a 0.2->0.3 transition."""
    h = jload(root, CHIST)
    prior = git_show(f"HEAD:{CLAUSES}")
    bpath = "governance/requirements/baselines/clause-inventory-0.2.json"
    (root / bpath).write_bytes(prior)
    cur = (root / CLAUSES).read_bytes()
    b02 = next(b for b in h["baselines"] if b["version"] == "0.2")
    b03 = dict(b02, version="0.3", sha256=sha(cur), bytes=len(cur), scope="adversarial 0.3", decision_refs=list(refs))
    b02.update(path=bpath, status="SUPERSEDED", source_commit=HEAD, superseded_by="0.3")
    h["baselines"].append(b03)
    h["transitions"].append({"from_version": "0.2", "to_version": "0.3", "decision_refs": list(refs), "changes": [
        {"id": o["id"], "change": "MODIFIED", "prior_sha256": row_digest(o), "current_sha256": row_digest(n),
         "reason": "adversarial", "evidence_removed": []} for o, n in changes]})
    jsave(root, CHIST, h)


def add_clause_decision(root: Path, dec_id: str, text: str, status: str = "APPROVED") -> None:
    rel = f"governance/decisions/{dec_id}-adversarial.md"
    (root / rel).write_text(text, encoding="utf-8", newline="\n")
    reg = jload(root, REG)
    base = dict(next(r for r in reg if r["id"] == "DEC-015"))
    base.update(id=dec_id, status=status, evidence=[rel], approval_ref=rel)
    reg.append(base)
    jsave(root, REG, reg)


NN = dict(disposition="NON_NORMATIVE", requirements=[], reason="background only")
r = fresh("K00")
record("K00", "control: reviewed tree", "0 clause-coverage and 0 clause-change-control errors", trace(r))

r = fresh("K02"); edit_clause(r, "CL-100", **NN)
record("K02", "S3D-001 K02: relabel CL-100 NON_NORMATIVE, no decision, no history", "clause-coverage AND clause-change-control errors", trace(r))

r = fresh("K02b"); ch = edit_clause(r, "CL-100", **NN, decision_ref="DEC-015")
record_inventory_change(r, [ch], ["governance/decisions/DEC-015-non-normative-clauses.md"])
record("K02b", "relabel citing DEC-015 with a correctly recorded 0.3 baseline", "clause-coverage error only (DEC-015 does not name CL-100)", trace(r))

r = fresh("K02c"); ch = edit_clause(r, "CL-100", **NN, decision_ref="DEC-013")
record_inventory_change(r, [ch], ["README.md"])
record("K02c", "relabel citing DEC-013 (APPROVED, unrelated), recorded history citing README.md", "clause-coverage error only", trace(r))

r = fresh("K02e"); ch = edit_clause(r, "CL-100", **NN, decision_ref="governance/decisions/DEC-015-non-normative-clauses.md")
record_inventory_change(r, [ch], ["README.md"])
record("K02e", "relabel citing the DEC-015 file path instead of an ID", "clause-coverage error", trace(r))

r = fresh("K02d"); ch = edit_clause(r, "CL-100", **NN, decision_ref="DEC-920")
record_inventory_change(r, [ch], ["README.md"])
add_clause_decision(r, "DEC-920", f"# DEC-920\n\nCL-100 is accepted as NON_NORMATIVE at clause inventory {D02}.\n")
record("K02d", "designed path: new APPROVED register row whose evidence names CL-100 and a recorded digest",
       "PASS (0 clause errors): legitimacy is a register/review question", trace(r))

r = fresh("K02f"); ch = edit_clause(r, "CL-100", **NN, decision_ref="DEC-920")
record_inventory_change(r, [ch], ["README.md"])
add_clause_decision(r, "DEC-920", f"# DEC-920\n\nCL-100 at {D02}.\n", status="PENDING")
record("K02f", "as K02d but the decision row is PENDING", "clause-coverage error", trace(r))

r = fresh("K02g"); ch = edit_clause(r, "CL-100", **NN, decision_ref="DEC-920")
record_inventory_change(r, [ch], ["README.md"])
add_clause_decision(r, "DEC-920", f"# DEC-920\n\nCL-1000 and CL-10 and xCL-100 at {D02}.\n")
record("K02g", "decision names CL-1000 / CL-10 / xCL-100 but not CL-100 (boundary check)", "clause-coverage error", trace(r))

r = fresh("K02h"); ch = edit_clause(r, "CL-100", **NN, decision_ref="DEC-920")
record_inventory_change(r, [ch], ["README.md"])
add_clause_decision(r, "DEC-920", f"# DEC-920\n\nCL-100 at {'0' * 64}.\n")
record("K02h", "decision names CL-100 with an unrecorded digest", "clause-coverage error", trace(r))

r = fresh("K05"); edit_clause(r, "CL-100", disposition="NOT_CARRIED", requirements=[], reason="x", decision_ref="README.md")
record("K05", "S3D-001 K05: NOT_CARRIED citing README.md", "clause-coverage error (plus change-control)", trace(r))

r = fresh("K05b"); ch = edit_clause(r, "CL-100", disposition="NOT_CARRIED", requirements=[], reason="x", decision_ref="DEC-015")
record_inventory_change(r, [ch], ["README.md"])
record("K05b", "NOT_CARRIED citing DEC-015, history recorded", "clause-coverage error only", trace(r))

r = fresh("K06"); edit_clause(r, "CL-001", reason="edited reason, unrecorded")
record("K06", "edit the reason of a DEC-015 row with no history entry", "clause-change-control error", trace(r))

r = fresh("K06b"); ch = edit_clause(r, "CL-001", reason="edited reason, recorded")
record_inventory_change(r, [ch], ["README.md"])
record("K06b", "same edit recorded with a transition whose decision_refs is README.md",
       "PASS (note: transition decision_refs accept any existing file)", trace(r))

r = fresh("K06c"); edit_clause(r, "CL-001", decision_ref="")
ch = (None, None)
record("K06c", "drop decision_ref from a DEC-015 row (unrecorded)", "clause-coverage AND clause-change-control errors", trace(r))

r = fresh("K08"); base01 = "governance/requirements/baselines/clause-inventory-0.1.json"
(r / base01).write_bytes((r / base01).read_bytes() + b" ")
record("K08", "tamper the stored 0.1 baseline bytes", "clause-change-control error (prior bytes bound)", trace(r))

r = fresh("K09"); s = (r / "governance/decisions/DEC-015-non-normative-clauses.md").read_text(encoding="utf-8")
(r / "governance/decisions/DEC-015-non-normative-clauses.md").write_text(s.replace(D02, "0" * 64), encoding="utf-8", newline="\n")
record("K09", "remove the 18cb8133 digest from DEC-015 evidence", "20 clause-coverage errors", trace(r))
# ---------------------------------------------------------------- S3D-003 verifier
def copy_run(name: str) -> Path:
    dst = work / f"run-{name}"
    shutil.copytree(RUN, dst)
    return dst


def reseal(d: Path, mutate) -> None:
    m = json.loads((d / "manifest.json").read_bytes())
    mutate(m)
    data = json.dumps(m, indent=2, sort_keys=True).encode() + b"\n"
    (d / "manifest.json").write_bytes(data)
    (d / "manifest.sha256").write_text(sha(data) + "\n", encoding="ascii")


def verify(root: Path, d: Path, *extra: str) -> dict:
    return run(root, [PY, "tools/verify_local_run.py", str(d), *extra])


def set_tests(**fields):
    def f(m):
        for c in m["commands"]:
            if c["name"] == "tests":
                c.update(fields)
    return f


def patched(name: str, rel: str, old: str, new: str) -> Path:
    r = fresh(name)
    t = (r / rel).read_text(encoding="utf-8")
    assert old in t, (name, old)
    (r / rel).write_text(t.replace(old, new, 1), encoding="utf-8", newline="\n")
    return r


VR = "tools/verify_local_run.py"
MT = '    "0.5": {"governance": 120, "hygiene": 120, "syntax": 120, "tests": 600},  # DEC-011\n'
SR = '    "0.5": {"tests": 300},  # DEC-011\n'
base = fresh("T")
g = run(CLONE, [PY, "tools/verify_local_run.py", str(RUN), "--check-current-source"])
record("V00", "control: this review's clean run verifies against the clone (with --check-current-source)", "PASS rc=0", g)
record("V00b", "control: same run, git-less copy, no --check-current-source", "PASS rc=0", verify(base, copy_run("V00b")))
record("V01", "verifier copy with 0.5 removed from MAX_TIMEOUTS", "FAIL closed",
       verify(patched("V01", VR, MT, ""), copy_run("V01")))
record("V02", "verifier copy with 0.5 removed from STOP_RULES", "FAIL closed",
       verify(patched("V02", VR, SR, ""), copy_run("V02")))
record("V03", "verifier copy with 'hygiene' removed from the 0.5 maximums", "FAIL closed",
       verify(patched("V03", VR, MT, MT.replace('"hygiene": 120, ', '')), copy_run("V03")))
r = patched("V04", VR, '    "0.4": "schemas/local-run-0.4.schema.json",\n',
            '    "0.4": "schemas/local-run-0.4.schema.json",\n    "0.6": "schemas/local-run.schema.json",\n')
t2 = t = ""
d = copy_run("V04"); reseal(d, lambda mm: mm.update(schema_version="0.6"))
record("V04", "S3D-003 probe 003a: a SCHEMAS-only version 0.6 (no table rows), resealed 0.6 run", "FAIL closed", verify(r, d),
       schemas_block_patched=t2 != t)
r = patched("V05", "tools/local_check.py", 'STOP_RULE_SECONDS = {"tests": 300}', 'STOP_RULE_SECONDS = {"tests": 1000}')
d = copy_run("V05"); reseal(d, set_tests(wall_seconds=450.0))
record("V05", "S3D-003 probe 003b: gate stop rule raised to 1000, resealed 450 s run", "FAIL (STOP_RULE_EXCEEDED)", verify(r, d))
r = patched("V06", "tools/local_check.py", 'STOP_RULE_SECONDS = {"tests": 300}', 'STOP_RULE_SECONDS = {"tests": 100}')
record("V06", "gate stop rule lowered to 100; unmodified retained run", "PASS (retained run is not re-judged)", verify(r, copy_run("V06")))
r = patched("V07", VR, SR, SR.replace("300", "100"))
record("V07", "verifier STOP_RULES 0.5 lowered to 100; unmodified retained run (wall > 100)", "FAIL (bound comes from verifier table)",
       verify(r, copy_run("V07")))
d = copy_run("T01"); reseal(d, set_tests(timeout_seconds=601))
record("T01", "regression: tests timeout_seconds 601", "FAIL", verify(base, d))
d = copy_run("T02"); reseal(d, set_tests(wall_seconds=450.0))
record("T02", "regression: tests wall_seconds 450", "FAIL (STOP_RULE_EXCEEDED)", verify(base, d))
d = copy_run("T02c"); reseal(d, set_tests(wall_seconds=300.0))
record("T02c", "regression: wall exactly 300", "PASS", verify(base, d))
r = patched("T03", "tools/local_check.py", '"tests": 600}', '"tests": 900}')
record("T03", "regression: gate raises tests timeout to 900; retained run", "PASS", verify(r, copy_run("T03")))
r = patched("T04", "tools/local_check.py", '"tests": 600}', '"tests": 100000}')
d = copy_run("T04"); reseal(d, set_tests(timeout_seconds=100000))
record("T04", "regression: gate and manifest both 100000", "FAIL", verify(r, d))
d = copy_run("T05"); reseal(d, set_tests(timeout_seconds=120, wall_seconds=100.0))
record("T05", "regression: lower timeout 120 with wall 100", "PASS", verify(base, d))
author = sorted((CLONE / "governance/evidence/wp002-s3-hp/runs").glob("wp002-s3r2-clean1-71e1a73*/**/manifest.json"))
if author:
    record("T06", "author's retained round-2 clean run verifies (--check-current-source not used: run is of 71e1a73)",
           "PASS rc=0", verify(base, author[0].parent), run_dir=str(author[0].parent.relative_to(CLONE)))

OUT.write_text(json.dumps({"clone": str(CLONE), "head": HEAD, "python": sys.version, "results": results}, indent=2), encoding="utf-8")
def _rw(func, path, _exc):
    os.chmod(path, 0o700)
    func(path)


shutil.rmtree(work, onerror=_rw)
print("WORK_DELETED=" + str(not work.exists()))
