# WP-002 S3 HP host runs

These are the author's engineering observations from the HP OMEN Windows desktop,
the verification host authorized by AMD-003/APR-005. They are not accepted
benchmark results, human approvals, independent S3 delta reviews or Windows
supported-platform verification (DEFER-006). Raw bytes are kept exactly as they
were produced. The `.gitattributes` file here (copied from `../wp002-s1-hp/`)
turns off line-ending conversion, so the CRLF logs keep their recorded digests.
Failed and inconclusive runs are kept.

## Gate runs

The gate runs use the S1 launcher `../wp002-s1-hp/hp-run-wp002-v2.ps1`. Each run
keeps a byte copy of the launcher and its SHA-256 (`launcher.ps1`,
`launcher.sha256.txt`). Each run uses a fresh `%TEMP%\axiomlint-runs\<run-id>`
directory and an `openssl` clone, and checks the expected HEAD. The host guard
records `exclusivity.txt`; DEC-010 exit 4 means HOST_NOT_EXCLUSIVE. The scratch
directory was deleted after each run was retrieved.

| Run | Commit | Mode | Result |
|---|---|---|---|
| `wp002-s3-dev1-29259aa` | `29259aa` (part A, before DEC-013 record and seal) | dev | briefs 0, WP-002 tests 1, gate 1 (443 tests, 12 failures, 4 errors). Every failure comes from the part-B items that did not exist yet (DEC-013 JSON, seal, third checker link, oracle placeholders). Kept as a failed run. |
| `wp002-s3-dev2-ec8af24` | `ec8af24` (part B) | dev | briefs 0, WP-002 tests 0 (165), gate 0 (443 tests, tests step 134.8 s), exclusive, no overlap |
| `wp002-s3-clean1-b28b2f2` | `b28b2f2` (final S3 commit) | clean | briefs 0, WP-002 tests 0 (165), `--require-clean` gate 0 (ACCEPTANCE_CANDIDATE PASS, 443 tests, tests step 139.1 s, source tree `c38de446…`), `verify_local_run.py --check-current-source` 0 (`LOCAL_EVIDENCE=PASS; not independent approval`), exclusive, no overlap. Stored in the evidence commit after `b28b2f2`. |
| `wp002-s3r2-dev1-5ba3e7d` | `5ba3e7d` (round 2 remediation) | dev | briefs 0, WP-002 tests 0 (196), gate 0 (474 tests, tests step 158.0 s), exclusive, no overlap |
| `wp002-s3r2-clean1-71e1a73` | `71e1a73` (final S3 round-2 commit) | clean | briefs 0, WP-002 tests 0 (196), `--require-clean` gate 0 (ACCEPTANCE_CANDIDATE PASS, 474 tests, tests step 159.6 s, manifest `2d936666…`, source tree `e03836b5…`), `verify_local_run.py --check-current-source` 0 (`LOCAL_EVIDENCE=PASS; not independent approval`), exclusive, no overlap. Stored in the evidence commit after `71e1a73`. |
| `wp002-s3exit-dev1-1f7d070` | `1f7d070` (S3 exit recording: APR-009, S3D-001..003 VERIFIED) | dev | briefs 0, WP-002 tests 0 (196), gate 0 (474 tests, tests step 164.8 s, manifest `6494105b…`), exclusive, no overlap. Confirms the register changes; not the S3 exit run (that is `wp002-s3r2-clean1-71e1a73`). |

## Pre-fix reproduction runs

`prefix_repro.py` reproduces each S2 finding on the S2-reviewed tree `522a969`
and checks that the defect is absent on the remediated head. It runs from a
fresh clone with a `git worktree` of `522a969`. The launcher used for each run
is kept as `repro-launcher.ps1` in that run's directory. No timing in these runs
is used as evidence.

| Run | Commit | Result |
|---|---|---|
| `wp002-s3-repro1-690e190` | `690e190` | exit 1. Seven findings reproduced pre-fix and were absent post-fix. 002, 003 and 010 were INCONCLUSIVE because of defects in the probe script itself (wrong manifest path, unittest names resolved from the wrong directory, a substring that also matched the remediated wording). Kept as a failed run. |
| `wp002-s3-repro2-f119f33` | `f119f33` | exit 0. All ten: REPRODUCED_PRE_FIX_AND_ABSENT_POST_FIX (`repro.json`) |

Probes 005, 006 and 010 are static: they inspect code or data instead of running a
scenario, and are weaker for that reason. The S2 HP adversarial runs
(`../wp002-s2-hp/`) remain the primary reproduction of the findings.

## Round 2 pre-fix reproduction

`prefix_repro_round2.py` reproduces each round-1 delta review finding (FIND-WP002-S3D-001..003) on `b28b2f2`, the tree the delta review read, and checks that the defect is absent on the round-2 head. Probes: 001a (K02 file-path decision ref), 001b (K05 NOT_CARRIED with an arbitrary file), 002 (the reviewer's C12 legitimate separate-commit authority), 003a (a schema version only in `SCHEMAS`) and 003b (the gate stop rule raised after a run). The launcher is kept as `repro-launcher.ps1`. Its `head.txt` and `env.txt` were written by PowerShell `Out-File` and are UTF-16.

| Run | Commit | Result |
|---|---|---|
| `wp002-s3r2-repro1-0ad204d` | `0ad204d` vs `b28b2f2` | exit 0. All five: REPRODUCED_PRE_FIX_AND_ABSENT_POST_FIX (`repro.json`) |
