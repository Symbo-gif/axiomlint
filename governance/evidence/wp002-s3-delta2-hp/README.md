# WP-002 S3 round-2 delta review: HP host runs (independent reviewer)

Raw outputs from the HP OMEN Windows desktop (AMD-003/APR-005 verification
host), produced by the independent WP-002 S3 delta reviewer context for
`governance/audits/WP-002/S3-delta-review-round2-independent.md`. They are
engineering observations, not approvals, accepted benchmark results or Windows
supported-platform verification (DEFER-006). Bytes are kept exactly as
produced; `.gitattributes` (`* -text`) keeps the CRLF logs at their recorded
digests.

Host: Python 3.14.0, Git 2.51.2.windows.1, Windows 10.0.26300.10075, PowerShell 5.1.
Before the first run the host was checked quiet (no python processes; only the
`launchers` directory under `%TEMP%\axiomlint-runs`). Only this context used the
HP during these runs; both launchers ran the DEC-010 host-exclusivity guard
(`exclusivity.txt`: `exclusive=True`; the gate launcher also records
`overlap_during_run=False`).

## Chronology (UTC, 2026-12-01)

| Time | Run | What |
|---|---|---|
| 06:08:37-06:11:46 | `runs/wp002-s3r2d-clean1-71e1a73` | TOOL-004 launcher `hp-run-wp002-v2.ps1` (SHA-256 `3c037fd0…1122`, same bytes as in the earlier runs), mode `clean`, fresh openssl clone, detached at `71e1a7315aaa79bc0defb725eeb8d7e0c8e25b71`. briefs 0 (36 packages, 144 briefs), `run_wp_tests.py WP-002` 0 (196 tests), `local_check.py --require-clean` 0 (ACCEPTANCE_CANDIDATE PASS, 474 tests, tests step 160.271 s, source tree `e03836b5…4c08`, equal to the author's retained run `wp002-s3r2-clean1-71e1a73`), `verify_local_run.py --check-current-source` 0. Gate run `20261201T060904Z-8db8a7c1752f`, manifest SHA-256 `edc02af8…edef`. |
| 06:12:55-06:15:36 | `runs/wp002-s3r2d-adv1-71e1a73` | Reviewer launcher (SHA-256 `d8dde119…3bda`, same bytes as the S2 and round-1 adversarial launcher), fresh clone at `71e1a73`, harness v4 (`adv_wp002_s2.py` in the run directory is the v4 harness `adv_wp002_s3d2.py`, SHA-256 `0e2cca53…aecd`, 27601 B; the launcher copies any harness under that fixed name). Retained-run argument: the gate run above. Harness exit 0, 158.7 s, 47 cases in `adv_results.json`, `WORK_DELETED=True`, clone `git status` empty afterwards. |
| 06:17 | cleanup | Both run directories and the reviewer's staging directory (copied harness and launcher) deleted from `%TEMP%`; pre-existing launchers left untouched; no `s3d2adv-*` work directory left. |

Transfers: harness and launcher sent by base64 and checked by SHA-256 on the
host; `out.zip` files returned by base64 and checked: clean `793cb494…156f`,
adversarial `9e6059cd…c382`. The extracted files are stored; the zips are not.

## Known harness defects (kept, not hidden)

- K09: `run()` keeps only the last 4000 characters of stdout, so the JSON body
  of this 20-error case did not parse and `error_count` is missing. The stored
  stdout tail shows the DEC-015 `clause-coverage` errors (CL-128, 170, 187, 192,
  270 visible) and rc 1; the count of 20 is not shown by this run.
- T06 (verify the author's retained round-2 run) did not run: that run was
  committed in `ecf2d3d`, after the reviewed commit `71e1a73`, so it is not in
  the clone. The two manifests were compared by JSON read instead (same commit,
  same source tree digest, both PASS).
- The record line printed per case shows the checker rc as `rc`; the oracle
  result is in the `oracle` field of each row (`rc`, `summary`, `fail_lines`).
- C05b also ran the WP-001 and WP-002 test files (`wp_tests`); this was a
  side probe, not a prediction, and is reported as observed.
