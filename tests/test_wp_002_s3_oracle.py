"""WP-002 S3 oracle for the WP-001 S1 supersession chain (FIND-WP002-S2-005).

This file deliberately does not import tools/check_wp001_delivery.py, the code
whose own changes the chain records. It checks, independently and with plain
json and Git:

1. Genesis pins (DEC-013 condition (2)): the authority seal as it was added in
   commit ec8af24, its three records (DEC-008, DEC-011, DEC-013) with their
   digests, sizes and single adding commits, and the first links of the three
   chains. These constants are never edited.
2. The seal is append-only (FIND-WP002-S3D-002, scope DEC-014). Its first
   committed version is the genesis seal. Every later committed version keeps
   every earlier row unchanged and in order and only adds rows. The working
   tree equals the last committed version.
3. Every sealed record has exactly one commit touching it (the one that added
   it), and its committed bytes equal the working tree and its seal row. A row
   added after genesis must first appear in the same commit that adds its
   record, so a later authority is sealed when it is added and never rewritten.
4. Each chain starts with its pinned genesis links. Every later link cites a
   sealed authority and continues the previous digest. The last digest equals
   the file bytes, the entry's current digest, and the current_sha256 that the
   last link's authority record approves for that path.

A new sealed authority is therefore added by appending (its record, its seal
row and its chain link in one commit), without editing this file. Rewriting a
sealed record or a seal row still fails. Reviewer cases C12 (passes) and
C03b/C03c (fail) are replayed in a throwaway clone below.

Residual risk: history rewriting or force push before review, and shallow
clones, are outside what Git history can show; without full history these
tests fail closed. Author tests, not an independent review.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUPERSESSIONS = "governance/execution/WP-001/S1/post-closure-supersessions.json"
SEAL = "governance/execution/WP-001/S1/authority-seal.json"
REGISTER = "governance/registers/decisions.json"
S1_MANIFEST = "governance/execution/WP-001/S1/artifacts.json"
DEC008 = "governance/decisions/DEC-008-amd003-control-changes.json"
DEC011 = "governance/decisions/DEC-011-timeout-and-supersession-chain.json"
DEC013 = "governance/decisions/DEC-013-authority-seal-and-rollback.json"
TESTF = "tests/test_wp_001_delivery.py"

# Genesis: the seal as first committed, and each record's digest, size and
# single adding commit. Append-only from here; never edit these constants.
GENESIS_SEAL = ("ba488ae880e46d6d474ebf92568b2628a0b268d2d1b48b1f260adfb8811141a9", 1093,
                "ec8af24289aeb3586281946d2ac316e89bd46342")
GENESIS_RECORDS = {
    DEC008: ("dbf98f72fcf5e34b24c76784d6e80fba0d5acdaf8a8be2a386ebdaeb5468b5ec", 3830,
             "bd629012d6de140f5048a8e48dd9e66d9ef68021"),
    DEC011: ("fce03c939da8c1cd9bbe94db838854053e208555923064148b19341f77c29977", 2694,
             "1b971d0e28130e36e57f72afb9a9bd2a6d3bb5fc"),
    DEC013: ("a93419dfeec83e5baa4d79c19962a6e998e6b73bbd4a8d9b85ea88a91009f11f", 2509,
             "ec8af24289aeb3586281946d2ac316e89bd46342"),
}
# Genesis chain links (authority, previous digest, new digest) per chained file.
GENESIS_CHAINS = {
    "src/axiomlint/governance.py": (
        (DEC008, "7301dcfe53a18935a1fefd5023c3eeb08a90d3c5f177e0a5d106131594f0ea5d",
         "1fe471e04ebb01b34caf0547f42f0a59b9222e9984a266de9cefaf254bf2e776"),
        (DEC011, "1fe471e04ebb01b34caf0547f42f0a59b9222e9984a266de9cefaf254bf2e776",
         "99e47d0874985a27df5929e460e36c5d945354d3c7632b31abb159d07e2a5508"),
    ),
    TESTF: (
        (DEC008, "f753f25bf57042a8b36f1e5e88b58e1b9e93d886f34e08ef9c38839eb5f603ae",
         "1bccbcbc01563f114ff2032373a348246f5f0eafcbbfb787486ca9aef00b8f57"),
        (DEC011, "1bccbcbc01563f114ff2032373a348246f5f0eafcbbfb787486ca9aef00b8f57",
         "8addba0c2e81ebe40a4fc2f90a435f3370b7cce1a073ab5eae30a28d81d4ddac"),
    ),
    "tools/check_wp001_delivery.py": (
        (DEC008, "ae945fe61ad80724379fa101c97500d27cb8ddaea2aad70a0fd99411dfe0f198",
         "7224dcdb811934f2de0a2af57dfeb672b40352bd4db4b123ddce743289aa0bd5"),
        (DEC011, "7224dcdb811934f2de0a2af57dfeb672b40352bd4db4b123ddce743289aa0bd5",
         "82da82a70f8c8a4b967fbead38d577131f7a6a9ff9a4585430f94aa2bab48a43"),
        (DEC013, "82da82a70f8c8a4b967fbead38d577131f7a6a9ff9a4585430f94aa2bab48a43",
         "e417632d9b0f420c10d3af7228f07f135df0577eda2792a482e655f9c011a7ae"),
    ),
}
GENESIS = {"seal": GENESIS_SEAL, "records": GENESIS_RECORDS, "chains": GENESIS_CHAINS}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, timeout=120).stdout


def commits_touching(root: Path, path: str) -> list[str]:
    """Commits touching ``path``, oldest first (full history, no rename following)."""
    return git(root, "log", "--topo-order", "--reverse", "--format=%H", "--", path).decode("ascii").split()


def seal_versions(root: Path) -> list[tuple[str, bytes]]:
    return [(c, git(root, "show", f"{c}:{SEAL}")) for c in commits_touching(root, SEAL)]


def seal_problems(root: Path, genesis: dict = GENESIS) -> list[str]:
    """Problems with the append-only seal history."""
    return _seal_history(root, genesis)[0]


def _seal_history(root: Path, genesis: dict) -> tuple[list[str], dict[str, str]]:
    """Problems, and the commit that first added each sealed path's row."""
    problems: list[str] = []
    row_commit: dict[str, str] = {}
    versions = seal_versions(root)
    g_sha, g_bytes, g_commit = genesis["seal"]
    if not versions:
        return [f"{SEAL}: no committed version (full Git history is required)"], row_commit
    first_commit, first = versions[0]
    if (first_commit, sha(first), len(first)) != (g_commit, g_sha, g_bytes):
        problems.append(f"{SEAL}: first committed version is not the genesis seal at {g_commit[:7]}")
    previous: list = []
    header = None
    for commit, data in versions:
        try:
            seal = json.loads(data)
            rows = seal["records"]
            this_header = {k: v for k, v in seal.items() if k != "records"}
        except (ValueError, KeyError, TypeError):
            problems.append(f"{SEAL}: unreadable at {commit[:7]}")
            return problems, row_commit
        if header is not None and this_header != header:
            problems.append(f"{SEAL}: header changed at {commit[:7]}")
        header = this_header
        if rows[:len(previous)] != previous or len(rows) <= len(previous):
            problems.append(f"{SEAL}: version at {commit[:7]} does not keep every earlier row unchanged and only append")
        for row in rows[len(previous):]:
            row_commit.setdefault(row.get("path"), commit)
        previous = rows
    if (root / SEAL).read_bytes() != versions[-1][1]:
        problems.append(f"{SEAL}: working tree differs from its last committed version")
    paths = [row.get("path") for row in previous]
    if len(set(paths)) != len(paths):
        problems.append(f"{SEAL}: a record is sealed more than once")
    genesis_rows = json.loads(first)["records"]
    if {r["path"]: (r["sha256"], r["bytes"]) for r in genesis_rows} != {
            p: (s, b) for p, (s, b, _) in genesis["records"].items()}:
        problems.append(f"{SEAL}: genesis rows differ from the pinned genesis records")
    return problems, row_commit


def record_problems(root: Path, genesis: dict = GENESIS) -> list[str]:
    problems, row_commit = _seal_history(root, genesis)
    seal = json.loads((root / SEAL).read_bytes())
    for row in seal["records"]:
        path = row["path"]
        commits = commits_touching(root, path)
        if len(commits) != 1:
            problems.append(f"{path}: {len(commits)} commits touch this sealed record; it must be added once and never changed")
            continue
        added = git(root, "log", "--diff-filter=A", "--format=%H", "--", path).decode("ascii").split()
        committed = git(root, "show", f"{commits[0]}:{path}")
        if added != commits:
            problems.append(f"{path}: its only commit does not add it")
        if committed != (root / path).read_bytes():
            problems.append(f"{path}: working tree differs from its adding commit")
        if (sha(committed), len(committed)) != (row["sha256"], row["bytes"]):
            problems.append(f"{path}: committed bytes differ from its seal row")
        if path in genesis["records"]:
            if (row["sha256"], row["bytes"], commits[0]) != genesis["records"][path]:
                problems.append(f"{path}: differs from its pinned genesis digest or adding commit")
        elif row_commit.get(path) != commits[0]:
            problems.append(f"{path}: sealed in {str(row_commit.get(path))[:7]}, not in the commit that adds it")
    return problems


def chain_problems(root: Path, genesis: dict = GENESIS) -> list[str]:
    problems: list[str] = []
    sealed = {row["path"] for row in json.loads((root / SEAL).read_bytes())["records"]}
    entries = {e["path"]: e for e in json.loads((root / SUPERSESSIONS).read_bytes())["entries"]}
    for path, pinned in genesis["chains"].items():
        entry = entries.get(path)
        chain = entry.get("chain", []) if entry else []
        links = [(link.get("authority"), link.get("previous_sha256"), link.get("new_sha256")) for link in chain]
        if tuple(links[:len(pinned)]) != pinned:
            problems.append(f"{path}: chain does not start with its pinned genesis links")
            continue
        for index, link in enumerate(chain):
            if link.get("authority") not in sealed:
                problems.append(f"{path}: chain link {index} cites an unsealed authority")
            if index and link.get("previous_sha256") != chain[index - 1].get("new_sha256"):
                problems.append(f"{path}: chain link {index} does not continue the previous digest")
        final, last = chain[-1]["new_sha256"], chain[-1]["authority"]
        if (entry.get("current_sha256"), entry.get("authority")) != (final, last):
            problems.append(f"{path}: entry does not end at its last chain link")
        if sha((root / path).read_bytes()) != final:
            problems.append(f"{path}: file bytes differ from the end of its chain")
        try:
            approved = {r["path"]: r["current_sha256"] for r in json.loads((root / last).read_bytes())["superseded_files"]}
        except (OSError, ValueError, KeyError, TypeError):
            approved = {}
        if approved.get(path) != final:
            problems.append(f"{path}: last authority {last} does not approve the final digest")
    return problems


def oracle_problems(root: Path, genesis: dict = GENESIS) -> list[str]:
    return record_problems(root, genesis) + chain_problems(root, genesis)


class GenesisPinTests(unittest.TestCase):
    def test_genesis_seal_is_the_first_committed_version(self):
        commit, data = seal_versions(ROOT)[0]
        self.assertEqual((sha(data), len(data), commit), GENESIS_SEAL)

    def test_genesis_records_keep_their_pinned_bytes(self):
        for path, (digest, size, _) in GENESIS_RECORDS.items():
            data = (ROOT / path).read_bytes()
            self.assertEqual((sha(data), len(data)), (digest, size), path)

    def test_a_changed_digest_is_detected(self):
        # Negative control: the comparison used above rejects one changed byte.
        data = bytearray((ROOT / SEAL).read_bytes())
        data[-2] ^= 1
        self.assertNotEqual(sha(bytes(data)), GENESIS_SEAL[0])


class AppendOnlySealTests(unittest.TestCase):
    def test_seal_history_is_append_only_from_genesis(self):
        self.assertEqual(seal_problems(ROOT), [])

    def test_sealed_records_have_a_single_adding_commit(self):
        self.assertEqual(record_problems(ROOT), [])

    def test_history_check_sees_modifications(self):
        # Negative control: post-closure-supersessions.json has been modified
        # after it was added, and the same query reports more than one commit.
        self.assertGreater(len(commits_touching(ROOT, SUPERSESSIONS)), 1)


class ChainTests(unittest.TestCase):
    def test_chains_extend_genesis_with_sealed_authorities(self):
        self.assertEqual(chain_problems(ROOT), [])

    def test_a_changed_genesis_link_is_detected(self):
        # Negative control: a chain that no longer starts with the pinned links fails.
        changed = dict(GENESIS_CHAINS)
        changed[TESTF] = ((DEC011,) + GENESIS_CHAINS[TESTF][0][1:],) + GENESIS_CHAINS[TESTF][1:]
        problems = chain_problems(ROOT, dict(GENESIS, chains=changed))
        self.assertIn(f"{TESTF}: chain does not start with its pinned genesis links", problems)


def _jload(root: Path, rel: str):
    return json.loads((root / rel).read_bytes())


def _jsave(root: Path, rel: str, value) -> None:
    (root / rel).write_bytes((json.dumps(value, indent=2) + "\n").encode("utf-8"))


class ReviewerScenarioTests(unittest.TestCase):
    """S3 delta review cases replayed in a throwaway clone of the committed HEAD.

    C12: a legitimate new sealed authority (an approved rollback of
    tests/test_wp_001_delivery.py to its DEC-008 bytes) added in its own later
    commit must pass. C03b: DEC-008 widened in place with its seal row
    replaced, committed, must fail. C03c: the same, with the genesis constants
    rewritten to match, must still fail on Git history.
    """

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="wp002-oracle-")
        cls.base = Path(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def clone(self, name: str) -> Path:
        dst = self.base / name
        subprocess.run(["git", "-c", "core.autocrlf=false", "clone", "-q", "--no-hardlinks", str(ROOT), str(dst)],
                       check=True, capture_output=True, timeout=300)
        return dst

    @staticmethod
    def commit(root: Path, message: str) -> None:
        g = ["git", "-C", str(root), "-c", "user.name=oracle-fixture", "-c", "user.email=fixture@example.invalid",
             "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false"]
        subprocess.run([*g, "add", "-A"], check=True, capture_output=True, timeout=120)
        subprocess.run([*g, "commit", "-q", "-m", message], check=True, capture_output=True, timeout=120)

    @staticmethod
    def seal_append(root: Path, rel: str) -> None:
        seal = _jload(root, SEAL)
        data = (root / rel).read_bytes()
        seal["records"].append({"path": rel, "sha256": sha(data), "bytes": len(data),
                                "first_used": "fixture: sealed in the commit that adds it"})
        _jsave(root, SEAL, seal)

    def apply_c12(self, root: Path) -> None:
        data = git(root, "show", f"bf5a8e2fae0e0cea4b120c03b89a764585449787:{TESTF}")
        s1 = {r["path"]: r for r in _jload(root, S1_MANIFEST)["files"]}[TESTF]["sha256"]
        (root / TESTF).write_bytes(data)
        rel = "governance/decisions/DEC-912-oracle-fixture.json"
        record = _jload(root, DEC011)
        record["id"] = "DEC-912"
        record["superseded_files"] = [{"path": TESTF, "s1_sha256": s1, "current_sha256": sha(data)}]
        _jsave(root, rel, record)
        register = _jload(root, REGISTER)
        row = dict(next(r for r in register if r["id"] == "DEC-011"))
        row.update(id="DEC-912", status="APPROVED", evidence=[rel])
        register.append(row)
        _jsave(root, REGISTER, register)
        self.seal_append(root, rel)
        sup = _jload(root, SUPERSESSIONS)
        for entry in sup["entries"]:
            if entry["path"] == TESTF:
                entry["chain"].append({"authority": rel, "previous_authority": entry["authority"],
                                       "previous_sha256": entry["current_sha256"], "new_sha256": sha(data),
                                       "rollback": True})
                entry["authority"], entry["current_sha256"], entry["current_bytes"] = rel, sha(data), len(data)
        _jsave(root, SUPERSESSIONS, sup)
        self.commit(root, "fixture C12: legitimate new sealed authority")

    def apply_c03b(self, root: Path) -> None:
        meth = "governance/standards/methodology.md"
        data = (root / meth).read_bytes() + b"\n<!-- oracle fixture edit -->\n"
        (root / meth).write_bytes(data)
        s1 = {r["path"]: r for r in _jload(root, S1_MANIFEST)["files"]}[meth]
        record = _jload(root, DEC008)
        record["superseded_files"].append({"path": meth, "s1_sha256": s1["sha256"], "current_sha256": sha(data)})
        _jsave(root, DEC008, record)
        sup = _jload(root, SUPERSESSIONS)
        sup["entries"].append({"path": meth, "s1_sha256": s1["sha256"], "s1_bytes": s1["bytes"],
                               "current_sha256": sha(data), "current_bytes": len(data), "authority": DEC008,
                               "reason": "fixture: in-place widening of DEC-008"})
        _jsave(root, SUPERSESSIONS, sup)
        seal = _jload(root, SEAL)
        seal["records"] = [r for r in seal["records"] if r["path"] != DEC008]
        _jsave(root, SEAL, seal)
        self.seal_append(root, DEC008)
        self.commit(root, "fixture C03b: DEC-008 and its seal row rewritten")

    def checker(self, root: Path) -> subprocess.CompletedProcess:
        env = dict(os.environ, PYTHONPATH=str(root / "src"), PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, "tools/check_wp001_delivery.py"], cwd=root, env=env,
                              capture_output=True, timeout=300)

    def test_c12_legitimate_separate_commit_authority_passes(self):
        root = self.clone("C12")
        self.apply_c12(root)
        self.assertEqual(oracle_problems(root), [])
        result = self.checker(root)
        self.assertEqual(result.returncode, 0, result.stdout.decode("utf-8", "replace")[-2000:])

    def test_c12_then_rewriting_the_new_authority_fails(self):
        root = self.clone("C12r")
        self.apply_c12(root)
        rel = "governance/decisions/DEC-912-oracle-fixture.json"
        record = _jload(root, rel)
        record["decision_text"] = "rewritten after sealing"
        _jsave(root, rel, record)
        seal = _jload(root, SEAL)
        seal["records"][-1].update(sha256=sha((root / rel).read_bytes()), bytes=len((root / rel).read_bytes()))
        _jsave(root, SEAL, seal)
        self.commit(root, "fixture: rewrite the C12 authority and its seal row")
        problems = oracle_problems(root)
        self.assertTrue(any("commits touch this sealed record" in p for p in problems), problems)
        self.assertTrue(any("does not keep every earlier row" in p for p in problems), problems)

    def test_c03b_record_and_seal_rewrite_fails(self):
        root = self.clone("C03b")
        self.apply_c03b(root)
        problems = oracle_problems(root)
        self.assertTrue(any(p.startswith(DEC008) and "commits touch" in p for p in problems), problems)
        self.assertTrue(any("does not keep every earlier row" in p for p in problems), problems)

    def test_c03c_rewrite_with_genesis_constants_changed_still_fails(self):
        root = self.clone("C03c")
        self.apply_c03b(root)
        forged = dict(GENESIS_RECORDS)
        data = (root / DEC008).read_bytes()
        forged[DEC008] = (sha(data), len(data), GENESIS_RECORDS[DEC008][2])
        seal = (root / SEAL).read_bytes()
        problems = oracle_problems(root, dict(GENESIS, records=forged,
                                              seal=(sha(seal), len(seal), GENESIS_SEAL[2])))
        self.assertTrue(any(p.startswith(DEC008) and "commits touch" in p for p in problems), problems)

    def test_uncommitted_seal_row_fails(self):
        root = self.clone("U01")
        self.seal_append(root, DEC011)
        problems = seal_problems(root)
        self.assertTrue(any("working tree differs" in p for p in problems), problems)


if __name__ == "__main__":
    unittest.main()
