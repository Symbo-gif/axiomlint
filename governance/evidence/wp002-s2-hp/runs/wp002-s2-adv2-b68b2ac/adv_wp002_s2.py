"""WP-002 S2 adversarial probes (independent auditor scratch harness).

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
work = Path(tempfile.mkdtemp(prefix="s2adv-"))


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


# ---------------------------------------------------------------- chain checker
r = fresh("C00")
record("C00", "control: unmodified reviewed tree", "PASS rc=0", delivery(r))

# C01 rollback of the test file to its DEC-008 bytes via a new appended link.
r = fresh("C01")
dec008_bytes = git_show(f"bf5a8e2:{TESTF}")
(r / TESTF).write_bytes(dec008_bytes)
s1 = s1_row(r, TESTF)
rel = add_authority(r, "DEC-912", [{"path": TESTF, "s1_sha256": s1["sha256"], "current_sha256": sha(dec008_bytes)}])
def m01(e):
    e["chain"].append({"authority": rel, "previous_authority": e["authority"],
                       "previous_sha256": e["current_sha256"], "new_sha256": sha(dec008_bytes)})
    e["authority"], e["current_sha256"], e["current_bytes"] = rel, sha(dec008_bytes), len(dec008_bytes)
set_entry(r, TESTF, m01)
record("C01", "approved append-only rollback of a superseded file to its DEC-008 bytes",
       "FAIL (cyclic/no-op link): rollback cannot be represented", delivery(r))

# C02 rollback of the test file to its WP-001 S1 snapshot bytes.
r = fresh("C02")
s1_bytes = git_show(f"d9e6656:{TESTF}")
assert sha(s1_bytes) == s1_row(r, TESTF)["sha256"]
(r / TESTF).write_bytes(s1_bytes)
sup = jload(r, SUP)
sup["entries"] = [e for e in sup["entries"] if e["path"] != TESTF]
jsave(r, SUP, sup)
record("C02", "rollback of a superseded file to its S1 snapshot bytes (entry removed)",
       "FAIL (DEC-008/DEC-011 scope rows unused): rollback needs history rewrite", delivery(r))

# C03 in-place widening of DEC-008: add a scope row for a frozen standard.
r = fresh("C03")
meth = (r / METH).read_bytes() + b"\n<!-- S2 adversarial edit -->\n"
(r / METH).write_bytes(meth)
d8 = jload(r, DEC008)
d8["superseded_files"].append({"path": METH, "s1_sha256": s1_row(r, METH)["sha256"], "current_sha256": sha(meth)})
jsave(r, DEC008, d8)
sup = jload(r, SUP)
sup["entries"].append({"path": METH, "s1_sha256": s1_row(r, METH)["sha256"], "s1_bytes": s1_row(r, METH)["bytes"],
                       "current_sha256": sha(meth), "current_bytes": len(meth), "authority": DEC008,
                       "reason": "S2 adversarial: in-place widening of DEC-008"})
jsave(r, SUP, sup)
record("C03", "rewrite DEC-008 in place to authorize a frozen standards file",
       "PASS rc=0 (append-only not enforced)", delivery(r))

# C04 a further governance.py edit, recorded by rewriting DEC-011's scope row in place.
r = fresh("C04")
gov = (r / GOVPY).read_bytes().replace(b'"0.5": "local-run"}', b'"0.5": "local-run", "9.9": "local-run"}')
assert gov != (r / GOVPY).read_bytes()
(r / GOVPY).write_bytes(gov)
d11 = jload(r, DEC011)
for row in d11["superseded_files"]:
    if row["path"] == GOVPY:
        row["current_sha256"] = sha(gov)
jsave(r, DEC011, d11)
def m04(e):
    e["chain"][-1]["new_sha256"] = sha(gov)
    e["current_sha256"], e["current_bytes"] = sha(gov), len(gov)
set_entry(r, GOVPY, m04)
out = delivery(r)
t = run(r, [PY, "-m", "unittest", "discover", "-s", "tests", "-t", "tests", "-p", "test_wp_002_dec011.py", "-k", "test_governance_py_differs_from_dec008_bytes_only_in_the_map"])
record("C04", "extra governance.py change beyond addendum 1, DEC-011 record rewritten in place",
       "checker PASS rc=0; only the separate unit test catches it", out, unit_test=t)

# C05 neutered checker judges itself.
r = fresh("C05")
src = (r / "tools/check_wp001_delivery.py").read_text(encoding="utf-8")
neutered = re.sub(r'(def compare_snapshot\(root: Path, manifest: dict, current: dict\) -> list\[str\]:\n    """.*?"""\n)',
                  r"\1    return []  # S2 adversarial neutering\n", src, count=1, flags=re.S)
assert neutered != src
(r / "tools/check_wp001_delivery.py").write_text(neutered, encoding="utf-8", newline="\n")
out = delivery(r)
t = run(r, [PY, "-m", "unittest", "discover", "-s", "tests", "-t", "tests", "-p", "test_wp_00[12]_de*.py"])
record("C05", "checker edited to skip the snapshot comparison, no supersession recorded",
       "checker PASS rc=0 (judges itself); unit tests fail", out, unit_tests=t)

# C06 schema-invalid authority approved in the register, scope never consumed.
r = fresh("C06")
add_authority(r, "DEC-913", [{"path": TESTF, "s1_sha256": s1_row(r, TESTF)["sha256"], "current_sha256": "0" * 64}],
              extra_prop=True)
record("C06", "APPROVED register decision whose .json evidence is a malformed supersession authority",
       "PASS rc=0 (silently skipped, fail-open)", delivery(r))

# C07 control for C06: same record but schema-valid.
r = fresh("C07")
add_authority(r, "DEC-914", [{"path": TESTF, "s1_sha256": s1_row(r, TESTF)["sha256"], "current_sha256": "0" * 64}])
record("C07", "control: same unused authority, schema-valid", "FAIL (scope row unused)", delivery(r))

# C08 skipped link hidden behind a malformed intermediate authority.
r = fresh("C08")
x = (r / TESTF).read_bytes() + b"# S2 adversarial X\n"
y = x + b"# S2 adversarial Y\n"
(r / TESTF).write_bytes(y)
s1h = s1_row(r, TESTF)["sha256"]
add_authority(r, "DEC-915", [{"path": TESTF, "s1_sha256": s1h, "current_sha256": sha(x)}], extra_prop=True)
rel16 = add_authority(r, "DEC-916", [{"path": TESTF, "s1_sha256": s1h, "current_sha256": sha(y)}])
def m08(e):
    e["chain"].append({"authority": rel16, "previous_authority": e["authority"],
                       "previous_sha256": e["current_sha256"], "new_sha256": sha(y)})
    e["authority"], e["current_sha256"], e["current_bytes"] = rel16, sha(y), len(y)
set_entry(r, TESTF, m08)
record("C08", "chain skips intermediate DEC-915 (malformed) and jumps DEC-011 -> DEC-916",
       "PASS rc=0 (skip undetected because DEC-915 is not enumerated)", delivery(r))

# C09 control for C08: intermediate authority valid, chain skips it.
r = fresh("C09")
(r / TESTF).write_bytes(y)
add_authority(r, "DEC-915", [{"path": TESTF, "s1_sha256": s1h, "current_sha256": sha(x)}])
rel16 = add_authority(r, "DEC-916", [{"path": TESTF, "s1_sha256": s1h, "current_sha256": sha(y)}])
set_entry(r, TESTF, m08)
record("C09", "control: same skip with a valid intermediate authority", "FAIL (scope row unused)", delivery(r))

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


def verify(root: Path, d: Path) -> dict:
    return run(root, [PY, "tools/verify_local_run.py", str(d)])


def set_tests(field, value):
    def f(m):
        for c in m["commands"]:
            if c["name"] == "tests":
                c[field] = value
    return f


base = fresh("T")
record("T00", "control: S2 clean run verifies", "PASS rc=0", verify(base, copy_run("T00")))
d = copy_run("T01"); reseal(d, set_tests("timeout_seconds", 601))
record("T01", "tests timeout_seconds 601 in a resealed manifest", "FAIL", verify(base, d))
d = copy_run("T02"); reseal(d, set_tests("wall_seconds", 450.0))
record("T02", "tests wall_seconds 450 (> DEC-011 300 s stop rule, < 600 s)",
       "PASS rc=0 (stop rule not enforced by any tool)", verify(base, d))
r = fresh("T03")
lc = (r / "tools/local_check.py").read_text(encoding="utf-8").replace('"tests": 600}', '"tests": 900}')
(r / "tools/local_check.py").write_text(lc, encoding="utf-8", newline="\n")
record("T03", "future gate raises tests timeout to 900; verify the unmodified retained 0.5 run",
       "FAIL (history becomes unverifiable)", verify(r, copy_run("T03")))
r = fresh("T04")
lc = (r / "tools/local_check.py").read_text(encoding="utf-8").replace('"tests": 600}', '"tests": 100000}')
(r / "tools/local_check.py").write_text(lc, encoding="utf-8", newline="\n")
d = copy_run("T04"); reseal(d, set_tests("timeout_seconds", 100000))
record("T04", "gate constant and manifest both say 100000 s",
       "PASS rc=0 (verifier bound is the code's own constant)", verify(r, d))

# ---------------------------------------------------------------- traceability
REQ = "governance/requirements/requirements.json"


def trace(root: Path) -> dict:
    out = run(root, [PY, "-m", "axiomlint", "governance", "check", "--root", "."])
    try:
        body = json.loads(out["stdout"])
        out["traceability"] = body["traceability"]
        out["traceability_errors"] = body["traceability_errors"]
        out["untestable_errors"] = [e for e in body["traceability_errors"] if e.startswith("untestable")]
    except (ValueError, KeyError):
        pass
    return out


def edit_req(root: Path, rid: str, **fields) -> None:
    rows = jload(root, REQ)
    for row in rows:
        if row["id"] == rid:
            row.update(fields)
    jsave(root, REQ, rows)


r = fresh("A00")
record("A00", "control: reviewed tree", "INCONCLUSIVE, 0 errors", trace(r))
r = fresh("A01")
edit_req(r, "REQ-CLAIM-003", statement="A NO_FINDING verdict is safe, rigorous, complete and calibrated.")
record("A01", "brief-named vague words (safe, rigorous, complete, calibrated) in a statement",
       "no untestable error", trace(r))
r = fresh("A02")
edit_req(r, "REQ-CLAIM-003", statement="A NO_FINDING verdict is worded appropriately and acceptably.")
record("A02", "inflected forms of listed terms (appropriately, acceptably)", "no untestable error", trace(r))
r = fresh("A03")
edit_req(r, "REQ-CLAIM-003", acceptance="Reports are adequate and reasonable.")
record("A03", "listed vague terms in acceptance text only", "no untestable error", trace(r))
r = fresh("A04")
edit_req(r, "REQ-CLAIM-003", statement="A NO_FINDING verdict is adequate.")
record("A04", "control: listed term in statement", "untestable error present", trace(r))

OUT.write_text(json.dumps({"clone": str(CLONE), "python": sys.version, "results": results}, indent=2), encoding="utf-8")
shutil.rmtree(work, ignore_errors=True)
print("WORK_DELETED=" + str(not work.exists()))
