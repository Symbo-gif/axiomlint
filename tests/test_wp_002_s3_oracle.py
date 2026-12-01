"""WP-002 S3 oracle for the WP-001 S1 supersession chain (FIND-WP002-S2-005).

This file deliberately does not import tools/check_wp001_delivery.py, the code
whose own changes the chain records. It checks, independently:

1. Known-good SHA-256 constants for the three chained files, the authority
   records and the authority seal (DEC-013 condition (2)).
2. Git history: each authority record and the seal has exactly one commit
   touching it (the one that added it), and its committed bytes equal the
   working tree, so rewriting a record and its seal together is detected.
3. The supersession record, parsed here with plain json, ends each chain at
   the pinned digest.

Residual risk: an edit to this file can change the constants. The delta
reviewer and Git history are the check on that. Author tests, not an
independent review.
"""

import hashlib
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUPERSESSIONS = "governance/execution/WP-001/S1/post-closure-supersessions.json"
SEAL = "governance/execution/WP-001/S1/authority-seal.json"

# Known-good digests of the chained WP-001 S1 snapshot files, as approved by
# the last link of each chain (DEC-011 for the first two, DEC-013 for the checker).
CHAINED = {
    "src/axiomlint/governance.py": "99e47d0874985a27df5929e460e36c5d945354d3c7632b31abb159d07e2a5508",
    "tests/test_wp_001_delivery.py": "8addba0c2e81ebe40a4fc2f90a435f3370b7cce1a073ab5eae30a28d81d4ddac",
    "tools/check_wp001_delivery.py": "e417632d9b0f420c10d3af7228f07f135df0577eda2792a482e655f9c011a7ae",
}
# Known-good digests of every supersession authority record and the seal.
AUTHORITY_RECORDS = {
    "governance/decisions/DEC-008-amd003-control-changes.json":
        "dbf98f72fcf5e34b24c76784d6e80fba0d5acdaf8a8be2a386ebdaeb5468b5ec",
    "governance/decisions/DEC-011-timeout-and-supersession-chain.json":
        "fce03c939da8c1cd9bbe94db838854053e208555923064148b19341f77c29977",
    "governance/decisions/DEC-013-authority-seal-and-rollback.json": "a93419dfeec83e5baa4d79c19962a6e998e6b73bbd4a8d9b85ea88a91009f11f",
}
SEAL_SHA256 = "ba488ae880e46d6d474ebf92568b2628a0b268d2d1b48b1f260adfb8811141a9"


def digest(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def git(*args: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True, timeout=60).stdout


class PinnedDigestTests(unittest.TestCase):
    def test_chained_files_match_known_good_digests(self):
        for path, expected in CHAINED.items():
            self.assertEqual(digest(path), expected, path)

    def test_authority_records_match_known_good_digests(self):
        for path, expected in AUTHORITY_RECORDS.items():
            self.assertEqual(digest(path), expected, path)

    def test_seal_matches_known_good_digest(self):
        self.assertEqual(digest(SEAL), SEAL_SHA256)

    def test_seal_lists_exactly_the_pinned_records_at_their_digests(self):
        seal = json.loads((ROOT / SEAL).read_text(encoding="utf-8"))
        self.assertEqual({r["path"]: r["sha256"] for r in seal["records"]}, AUTHORITY_RECORDS)
        for row in seal["records"]:
            self.assertEqual(row["bytes"], len((ROOT / row["path"]).read_bytes()), row["path"])

    def test_each_chain_ends_at_the_pinned_digest(self):
        record = json.loads((ROOT / SUPERSESSIONS).read_text(encoding="utf-8"))
        entries = {e["path"]: e for e in record["entries"]}
        for path, expected in CHAINED.items():
            entry = entries[path]
            self.assertEqual((entry["current_sha256"], entry["chain"][-1]["new_sha256"]), (expected, expected), path)
            self.assertIn(entry["chain"][-1]["authority"], AUTHORITY_RECORDS, path)
            for link in entry["chain"]:
                self.assertIn(link["authority"], AUTHORITY_RECORDS, path)

    def test_a_changed_digest_is_detected(self):
        # Negative control: the comparison used above rejects one changed byte.
        data = bytearray((ROOT / SEAL).read_bytes())
        data[-2] ^= 1
        self.assertNotEqual(hashlib.sha256(bytes(data)).hexdigest(), SEAL_SHA256)


class GitHistoryTests(unittest.TestCase):
    """Each authority record and the seal is unchanged since the commit that added it."""

    def history(self, path: str) -> list[str]:
        return git("log", "--format=%H", "--", path).decode("ascii").split()

    def test_records_and_seal_have_a_single_adding_commit(self):
        for path in [*AUTHORITY_RECORDS, SEAL]:
            commits = self.history(path)
            self.assertEqual(len(commits), 1, f"{path} was changed after it was first added: {commits}")
            added = git("log", "--diff-filter=A", "--format=%H", "--", path).decode("ascii").split()
            self.assertEqual(added, commits, path)
            committed = git("show", f"{commits[0]}:{path}")
            self.assertEqual(committed, (ROOT / path).read_bytes(), f"{path} differs from its adding commit")

    def test_history_check_sees_modifications(self):
        # Negative control: post-closure-supersessions.json has been modified
        # after it was added, and the same query reports more than one commit.
        self.assertGreater(len(self.history(SUPERSESSIONS)), 1)


if __name__ == "__main__":
    unittest.main()
