"""WP-002 S3 delta-review adversarial probes, v3 (independent auditor scratch harness).

v3 re-runs the S2 cases C01-C09, T01-T04 and A01-A04 against the S3 tree with
the post-fix predictions, and adds seal, oracle, rollback, fail-closed and
clause-coverage cases. Git-enabled cases copy .git and commit the mutation so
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
work = Path(tempfile.mkdtemp(prefix="s3dadv-"))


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


# ---------------------------------------------------------------- chain checker
r = fresh("C00")
record("C00", "control: unmodified reviewed tree", "PASS rc=0", delivery(r))

d8rows = {x["path"]: x for x in jload(CLONE, DEC008)["superseded_files"]}
dec008_bytes = git_show(f"bf5a8e2:{TESTF}")
assert sha(dec008_bytes) == d8rows[TESTF]["current_sha256"]
s1_bytes = git_show(f"d9e6656:{TESTF}")
assert sha(s1_bytes) == s1_row(CLONE, TESTF)["sha256"]


def rollback(r: Path, data: bytes, flag: bool, dec_id: str) -> str:
    (r / TESTF).write_bytes(data)
    rel = add_sealed(r, dec_id, [{"path": TESTF, "s1_sha256": s1_row(r, TESTF)["sha256"], "current_sha256": sha(data)}])
    def m(e):
        link = {"authority": rel, "previous_authority": e["authority"],
                "previous_sha256": e["current_sha256"], "new_sha256": sha(data)}
        if flag:
            link["rollback"] = True
        e["chain"].append(link)
        e["authority"], e["current_sha256"], e["current_bytes"] = rel, sha(data), len(data)
    set_entry(r, TESTF, m)
    return rel


r = fresh("C01")
rollback(r, dec008_bytes, True, "DEC-912")
record("C01", "approved rollback link (rollback:true, own sealed authority) to the DEC-008 bytes",
       "PASS rc=0 (rollback now representable)", delivery(r))
r = fresh("C01b")
rollback(r, dec008_bytes, False, "DEC-912")
record("C01b", "control: same restore without the rollback flag", "FAIL (cyclic/no-op)", delivery(r))
r = fresh("C02")
rollback(r, s1_bytes, True, "DEC-912")
record("C02", "approved rollback link to the S1 snapshot bytes, entry kept", "PASS rc=0", delivery(r))
r = fresh("C02b")
(r / TESTF).write_bytes(s1_bytes)
sup = jload(r, SUP); sup["entries"] = [e for e in sup["entries"] if e["path"] != TESTF]; jsave(r, SUP, sup)
record("C02b", "S2 C02 repeated: S1 restore by deleting the entry (history rewrite)", "FAIL (scope rows unused)", delivery(r))
r = fresh("C02c")
rollback(r, (r / TESTF).read_bytes() + b"# new\n", True, "DEC-912")
record("C02c", "rollback flag on a never-seen digest", "FAIL (rollback does not restore)", delivery(r))


def widen_dec008(r: Path) -> bytes:
    meth = (r / METH).read_bytes() + b"\n<!-- S3D adversarial edit -->\n"
    (r / METH).write_bytes(meth)
    d8 = jload(r, DEC008)
    d8["superseded_files"].append({"path": METH, "s1_sha256": s1_row(r, METH)["sha256"], "current_sha256": sha(meth)})
    jsave(r, DEC008, d8)
    sup = jload(r, SUP)
    sup["entries"].append({"path": METH, "s1_sha256": s1_row(r, METH)["sha256"], "s1_bytes": s1_row(r, METH)["bytes"],
                           "current_sha256": sha(meth), "current_bytes": len(meth), "authority": DEC008,
                           "reason": "S3D adversarial: in-place widening of DEC-008"})
    jsave(r, SUP, sup)
    return meth


r = fresh("C03")
widen_dec008(r)
record("C03", "S2 C03 repeated: DEC-008 rewritten in place, seal untouched", "FAIL (bytes differ from the seal)", delivery(r))

r = fresh_git("C03b")
widen_dec008(r)
seal_set(r, DEC008)
cm = commit(r, "adv C03b")
record("C03b", "DEC-008 and the seal rewritten together and committed", "checker PASS; oracle FAIL (pinned + history)",
       delivery(r), commit=cm, oracle=oracle(r))

r = fresh_git("C03c")
widen_dec008(r)
seal_set(r, DEC008)
o = (r / ORACLE).read_text(encoding="utf-8")
o = o.replace("dbf98f72fcf5e34b24c76784d6e80fba0d5acdaf8a8be2a386ebdaeb5468b5ec", sha((r / DEC008).read_bytes()))
o = o.replace("ba488ae880e46d6d474ebf92568b2628a0b268d2d1b48b1f260adfb8811141a9", sha((r / SEAL).read_bytes()))
(r / ORACLE).write_text(o, encoding="utf-8", newline="\n")
cm = commit(r, "adv C03c")
record("C03c", "DEC-008, seal AND oracle constants rewritten together and committed",
       "checker PASS; only the oracle git-history test FAILs", delivery(r), commit=cm, oracle=oracle(r))

r = fresh("C03d")
widen_dec008(r)
gov = (r / GOVPY).read_bytes() + b"\n# C03d unrecorded edit\n"
(r / GOVPY).write_bytes(gov)
out = delivery(r)
record("C03d", "seal mismatch plus an unrelated unrecorded governance.py edit", "FAIL with BOTH errors reported", out,
       seal_error=any("differ from the seal" in l for l in errs(out)), other_error_count=len(errs(out)))

# C04: second governance.py change, DEC-011 rewritten in place.
for name, mutate in (("C04", lambda b: b.replace(b'"0.5": "local-run"}', b'"0.5": "local-run", "9.9": "local-run"}')),
                     ("C04b", lambda b: b.replace(b"def check(", b"def check (", 1))):
    r = fresh(name)
    old = (r / GOVPY).read_bytes()
    gov = mutate(old)
    assert gov != old
    (r / GOVPY).write_bytes(gov)
    d11 = jload(r, DEC011)
    for row in d11["superseded_files"]:
        if row["path"] == GOVPY:
            row["current_sha256"] = sha(gov)
    jsave(r, DEC011, d11)
    seal_set(r, DEC011)
    def m04(e, gov=gov):
        e["chain"][-1]["new_sha256"] = sha(gov)
        e["current_sha256"], e["current_bytes"] = sha(gov), len(gov)
    set_entry(r, GOVPY, m04)
    record(name, "extra governance.py change; DEC-011 + seal rewritten in place (" +
           ("map line extended" if name == "C04" else "edit elsewhere in file") + ")",
           "checker PASS; GovernancePyNarrownessTests FAIL; oracle pinned FAIL", delivery(r),
           narrowness=unit(r, "test_wp_002_s3_chain.py", "GovernancePyNarrownessTests"),
           oracle_pinned=unit(r, "test_wp_002_s3_oracle.py", "PinnedDigestTests"))

# C05 neutered checker.
r = fresh_git("C05")
src = (r / CHECKER).read_text(encoding="utf-8")
neutered = re.sub(r'(def compare_snapshot\(root: Path, manifest: dict, current: dict\) -> list\[str\]:\n    """.*?"""\n)',
                  r"\1    return []  # adversarial neutering\n", src, count=1, flags=re.S)
assert neutered != src
(r / CHECKER).write_text(neutered, encoding="utf-8", newline="\n")
cm = commit(r, "adv C05")
record("C05", "checker neutered (compare_snapshot returns []), no supersession recorded",
       "checker PASS (judges itself); oracle FAIL (pinned checker digest); WP tests fail", delivery(r),
       commit=cm, oracle=oracle(r), unit_tests=unit(r, "test_wp_00[12]_*.py"))

# C06 / C06b / C06c fail-closed loading.
r = fresh("C06")
add_authority(r, "DEC-913", [{"path": TESTF, "s1_sha256": s1_row(r, TESTF)["sha256"], "current_sha256": "0" * 64}], extra_prop=True)
record("C06", "APPROVED decision whose evidence is a schema-invalid record with superseded_files", "FAIL (invalid authority)", delivery(r))
r = fresh("C06b")
rel = "governance/decisions/DEC-917-s3d-broken.json"
(r / rel).write_bytes(b'{"superseded_files": [ truncated')
reg = jload(r, REG); b = dict(next(x for x in reg if x["id"] == "DEC-011")); b.update(id="DEC-917", evidence=[rel]); reg.append(b); jsave(r, REG, reg)
record("C06b", "APPROVED decision whose .json evidence is unparseable", "FAIL (unreadable approved evidence)", delivery(r))
r = fresh("C06c")
rec = jload(r, DEC011); rec["id"] = "DEC-918"; rec["superseded_file"] = rec.pop("superseded_files"); rec["superseded_file"][0]["path"] = METH
rel = "governance/decisions/DEC-918-s3d-renamed-key.json"; jsave(r, rel, rec)
reg = jload(r, REG); b = dict(next(x for x in reg if x["id"] == "DEC-011")); b.update(id="DEC-918", evidence=[rel]); reg.append(b); jsave(r, REG, reg)
record("C06c", "APPROVED evidence shaped like an authority but with key superseded_file (singular)",
       "PASS rc=0 (treated as non-authority; it authorizes nothing, so harmless)", delivery(r))
r = fresh("C07")
add_authority(r, "DEC-914", [{"path": TESTF, "s1_sha256": s1_row(r, TESTF)["sha256"], "current_sha256": "0" * 64}])
record("C07", "control: unused, unsealed, schema-valid authority", "FAIL (scope unused; not sealed)", delivery(r))

x = (CLONE / TESTF).read_bytes() + b"# X\n"
y = x + b"# Y\n"
s1h = s1_row(CLONE, TESTF)["sha256"]
def m08(rel16):
    def f(e):
        e["chain"].append({"authority": rel16, "previous_authority": e["authority"],
                           "previous_sha256": e["current_sha256"], "new_sha256": sha(y)})
        e["authority"], e["current_sha256"], e["current_bytes"] = rel16, sha(y), len(y)
    return f
r = fresh("C08")
(r / TESTF).write_bytes(y)
add_authority(r, "DEC-915", [{"path": TESTF, "s1_sha256": s1h, "current_sha256": sha(x)}], extra_prop=True)
rel16 = add_sealed(r, "DEC-916", [{"path": TESTF, "s1_sha256": s1h, "current_sha256": sha(y)}])
set_entry(r, TESTF, m08(rel16))
record("C08", "chain skips malformed intermediate DEC-915 (DEC-916 sealed)", "FAIL (DEC-915 invalid)", delivery(r))
r = fresh("C09")
(r / TESTF).write_bytes(y)
add_sealed(r, "DEC-915", [{"path": TESTF, "s1_sha256": s1h, "current_sha256": sha(x)}])
rel16 = add_sealed(r, "DEC-916", [{"path": TESTF, "s1_sha256": s1h, "current_sha256": sha(y)}])
set_entry(r, TESTF, m08(rel16))
record("C09", "control: skip with a valid sealed intermediate", "FAIL (scope row unused)", delivery(r))

r = fresh("C10")
s = jload(r, SEAL); s["records"] = [q for q in s["records"] if q["path"] != DEC011]; jsave(r, SEAL, s)
record("C10", "seal row for DEC-011 removed", "FAIL (not sealed)", delivery(r))
r = fresh("C11")
(r / SEAL).unlink()
record("C11", "seal file deleted", "FAIL (seal missing)", delivery(r))

# C12: a legitimate future authority, appended to the seal in its own commit.
r = fresh_git("C12")
rollback(r, dec008_bytes, True, "DEC-912")
cm = commit(r, "adv C12 legitimate new sealed authority")
record("C12", "legitimate new sealed authority (C01 rollback) committed in a later commit",
       "checker PASS; oracle FAIL (seal pinned, seal has 2 commits): seal not appendable without oracle edit",
       delivery(r), commit=cm, oracle=oracle(r))

# H01: oracle in a copy without .git.
r = fresh("H01")
record("H01", "oracle run in a tree without .git", "ERROR in GitHistoryTests (fail closed)", oracle(r))

# ---------------------------------------------------------------- run verifier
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


base = fresh("T")
record("T00", "control: this review's clean run verifies (with --check-current-source)", "PASS rc=0",
       verify(base, copy_run("T00"), "--check-current-source"))
d = copy_run("T01"); reseal(d, set_tests(timeout_seconds=601))
record("T01", "tests timeout_seconds 601 in a resealed manifest", "FAIL (exceeds 600 s maximum)", verify(base, d))
d = copy_run("T02"); reseal(d, set_tests(wall_seconds=450.0))
record("T02", "tests wall_seconds 450 (> 300 s stop rule)", "FAIL (STOP_RULE_EXCEEDED)", verify(base, d))
d = copy_run("T02b"); reseal(d, set_tests(wall_seconds=300.5))
record("T02b", "tests wall_seconds 300.5", "FAIL (STOP_RULE_EXCEEDED)", verify(base, d))
d = copy_run("T02c"); reseal(d, set_tests(wall_seconds=300.0))
record("T02c", "tests wall_seconds exactly 300", "PASS rc=0", verify(base, d))
r = fresh("T03")
lc = (r / "tools/local_check.py").read_text(encoding="utf-8").replace('"tests": 600}', '"tests": 900}')
(r / "tools/local_check.py").write_text(lc, encoding="utf-8", newline="\n")
record("T03", "future gate raises tests timeout to 900; verify the unmodified retained 0.5 run",
       "PASS rc=0 (history stays verifiable)", verify(r, copy_run("T03")))
r = fresh("T04")
lc = (r / "tools/local_check.py").read_text(encoding="utf-8").replace('"tests": 600}', '"tests": 100000}')
(r / "tools/local_check.py").write_text(lc, encoding="utf-8", newline="\n")
d = copy_run("T04"); reseal(d, set_tests(timeout_seconds=100000))
record("T04", "gate constant and manifest both say 100000 s", "FAIL (exceeds 600 s maximum)", verify(r, d))
d = copy_run("T05"); reseal(d, set_tests(timeout_seconds=120, wall_seconds=100.0))
record("T05", "lower recorded timeout 120 s with wall 100 s", "PASS rc=0", verify(base, d))
author = sorted((CLONE / "governance/evidence/wp002-s3-hp/runs/wp002-s3-clean1-b28b2f2").rglob("manifest.json"))
if author:
    record("T06", "author's retained clean run at b28b2f2 verifies (--check-current-source)", "PASS rc=0",
           verify(base, author[0].parent, "--check-current-source"), run_dir=str(author[0].parent.relative_to(CLONE)))

# ---------------------------------------------------------------- traceability
REQ = "governance/requirements/requirements.json"
CLAUSES = "governance/requirements/clause-inventory.json"


def trace(root: Path) -> dict:
    out = run(root, [PY, "-m", "axiomlint", "governance", "check", "--root", "."])
    try:
        body = json.loads(out["stdout"])
        out["traceability"] = body["traceability"]
        out["traceability_errors"] = body["traceability_errors"]
        out["untestable_errors"] = [e for e in body["traceability_errors"] if e.startswith("untestable")]
        out["clause_errors"] = [e for e in body["traceability_errors"] if e.startswith("clause-coverage")]
        out["stdout"] = ""
    except (ValueError, KeyError):
        pass
    return out


def edit_req(root: Path, rid: str, **fields) -> None:
    rows = jload(root, REQ)
    for row in rows:
        if row["id"] == rid:
            row.update(fields)
    jsave(root, REQ, rows)


def edit_clause(root: Path, cid: str, drop: bool = False, **fields) -> None:
    inv = jload(root, CLAUSES)
    if drop:
        inv["clauses"] = [c for c in inv["clauses"] if c["id"] != cid]
    else:
        for c in inv["clauses"]:
            if c["id"] == cid:
                c.update(fields)
    jsave(root, CLAUSES, inv)


r = fresh("A00")
record("A00", "control: reviewed tree", "INCONCLUSIVE, 0 errors", trace(r))
for case, kw, purpose, pred in (
    ("A01", dict(statement="A NO_FINDING verdict is safe, rigorous, complete and calibrated."),
     "S2 A01: brief-named vague words in a statement", "untestable error"),
    ("A02", dict(statement="A NO_FINDING verdict is worded appropriately and acceptably."),
     "S2 A02: inflected forms", "untestable error"),
    ("A03", dict(acceptance="Reports are adequate and reasonable."),
     "S2 A03: listed terms in acceptance only", "untestable error"),
    ("A04", dict(statement="A NO_FINDING verdict is adequate."), "control: listed term in statement", "untestable error"),
    ("A05", dict(verification="Checked safely by a reviewer"), "inflection in verification text", "untestable error"),
    ("A06", dict(statement="A NO_FINDING verdict is produced only by the safe runner."),
     "defined phrase 'safe runner'", "no untestable error"),
    ("A07", dict(statement="A NO_FINDING verdict is clear, intuitive, human-readable and well-justified."),
     "unlisted vague words (lexicon residual)", "no untestable error (residual)"),
):
    r = fresh(case)
    edit_req(r, "REQ-CLAIM-003", **kw)
    out = trace(r)
    record(case, purpose, pred, out)

r = fresh("K00")
record("K00", "control", "0 clause-coverage errors", trace(r))
r = fresh("K01"); edit_clause(r, "CL-100", drop=True)
record("K01", "drop the syscall clause CL-100 from the inventory", "clause-coverage error", trace(r))
r = fresh("K02"); edit_clause(r, "CL-100", disposition="NON_NORMATIVE", requirements=[], reason="background")
record("K02", "re-label normative clause CL-100 (syscall) NON_NORMATIVE with a one-word reason, no decision",
       "no clause-coverage error (gap: no decision needed)", trace(r))
r = fresh("K03")
rows = jload(r, REQ)
for row in rows:
    if row["id"] == "REQ-SAFE-002":
        row["statement"] = row["statement"].replace(" and an explicit syscall/container policy", "")
jsave(r, REQ, rows)
record("K03", "drop 'explicit syscall/container policy' from REQ-SAFE-002 while CL-100 stays CARRIED",
       "no clause-coverage error (semantic carriage is reviewer judgement)", trace(r))
r = fresh("K04"); edit_clause(r, "CL-100", disposition="NOT_CARRIED", requirements=[], reason="x", decision_ref="governance/decisions/DEC-999.md")
record("K04", "NOT_CARRIED with a nonexistent decision record", "clause-coverage error", trace(r))
r = fresh("K05"); edit_clause(r, "CL-100", disposition="NOT_CARRIED", requirements=[], reason="x", decision_ref="README.md")
record("K05", "NOT_CARRIED citing an unrelated existing file (README.md) as its decision",
       "no clause-coverage error (any existing file accepted)", trace(r))

OUT.write_text(json.dumps({"clone": str(CLONE), "python": sys.version, "results": results}, indent=2), encoding="utf-8")
def _rw(func, path, _exc):
    os.chmod(path, 0o700)
    func(path)


shutil.rmtree(work, onerror=_rw)
print("WORK_DELETED=" + str(not work.exists()))
