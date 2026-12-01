# WP-002 S3 delta review: HP host runs (independent reviewer)

Raw outputs from the HP OMEN Windows desktop (AMD-003/APR-005 verification
host), produced by the independent WP-002 S3 delta reviewer context. They are
engineering observations for `governance/audits/WP-002/S3-delta-review-independent.md`,
not approvals, accepted benchmark results or Windows supported-platform
verification (DEFER-006). Bytes are kept exactly as produced; `.gitattributes`
(`* -text`) keeps the CRLF logs at their recorded digests.

Host: Python 3.14.0, Git 2.51.2.windows.1, Windows 10.0.26300.10075, PowerShell 5.1.
Only this context used the HP during these runs; both launchers ran the
DEC-010 host-exclusivity guard (`exclusivity.txt`: `exclusive=True`; the gate
launcher also records `overlap_during_run=False`).

## Chronology (UTC, 2026-12-01)

| Time | Run | What |
|---|---|---|
| 05:32:52-05:35:31 | `runs/wp002-s3d-clean1-b28b2f2` | TOOL-004 launcher `hp-run-wp002-v2.ps1` (SHA-256 `3c037fd0…1122`, same bytes as `../wp002-s1-hp/`), mode `clean`, fresh openssl clone, detached at `b28b2f2451eee317bbd09f105613adedf6c70f1a`. briefs 0, `run_wp_tests.py WP-002` 0 (165 tests), `local_check.py --require-clean` 0 (ACCEPTANCE_CANDIDATE PASS, 443 tests, tests step 140.675 s, source tree `c38de446…dc29`, equal to the author's clean run), `verify_local_run.py --check-current-source` 0. Gate run `20261201T053308Z-d4886d2f40a6`, manifest SHA-256 `8f2d8a93…db98`. |
| 05:36:45-05:38:43 | `runs/wp002-s3d-adv1-b28b2f2` | Reviewer launcher (SHA-256 `d8dde119…3bda`, same bytes as the S2 adversarial launcher in `../wp002-s2-hp/`), fresh clone at `b28b2f2`, harness v3 (`adv_wp002_s2.py` in the run directory is the v3 harness `adv_wp002_s3d.py`, SHA-256 `b63241a5…2594`; the launcher copies any harness under that fixed name). Retained-run argument: the gate run above. Harness exit 0, 116 s, 45 cases in `adv_results.json`. |
| 05:40 | cleanup | Both run directories and the two copied files (harness, reviewer launcher) deleted from `%TEMP%`; pre-existing launchers left untouched. Harness work dirs (`%TEMP%\s3dadv-*`) were deleted by the harness (`WORK_DELETED=True`). |

Transfers: harness and launcher sent by base64 and checked by SHA-256 on the
host; `out.zip` files returned by base64 and checked: clean `5349f24e…ab98`
(31302 B), adversarial `5abe1106…e6a2` (18678 B). The extracted files are
stored; the zips are not.

## Known harness defects (kept, not hidden)

- T00 ran `verify_local_run.py --check-current-source` in a copy without
  `.git`, so it errors (`git rev-parse` exit 128). This is a harness defect.
  The same run verified with `--check-current-source` in the real clone in the
  clean run (`verify.stdout.txt`: `LOCAL_EVIDENCE=PASS`). T01-T05 do not use
  `--check-current-source` and are unaffected.
- T06 (verify the author's retained run) did not execute: that run is stored
  only in the evidence commit `c5d52bc`, not in `b28b2f2`. Not re-run.
- A06, A07 and K03 edit `requirements.json`, which also raises two
  baseline-history change-control errors; only the `untestable` and
  `clause-coverage` error lists are used for those cases.
