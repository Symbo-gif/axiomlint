# WP-002 S1 HP host runs

Retained author engineering observations from the HP OMEN Windows desktop, the
verification host authorized by AMD-003/APR-005. They are not accepted
benchmark results, human approvals, independent S2 audit reports or Windows
supported-platform verification (DEFER-006). Raw bytes are preserved exactly as
produced; `.gitattributes` here turns off line-ending conversion so CRLF logs
keep their recorded digests. Failed and blocked runs are kept.

## Launcher

`hp-run-wp002.ps1` (proposed TOOL-004, derived from TOOL-003 `hp-run.ps1`).
SHA-256 `75c839338cf7e53fa36128e30c99ab8d3b3d45e6c330538c9a825d46bb6b7455`,
2600 bytes. Parameters: branch, expected commit, run id, mode (`dev` or
`clean`). For each run it:

1. refuses an existing `%TEMP%\axiomlint-runs\<run-id>` directory and records
   its own SHA-256 and a byte copy (`launcher.sha256.txt`, `launcher.ps1`);
2. runs `git -c http.sslBackend=openssl clone` into a fresh `scratch\ax`,
   checks out the expected commit and stops with `HEAD_MISMATCH` if
   `git rev-parse HEAD` differs;
3. records Python, Git, Windows and PowerShell versions in `env.txt`;
4. runs `python tools/check_session_briefs.py` (`briefs.*`),
   `python tools/run_wp_tests.py WP-002` (`wptests.*`), then in `dev` mode
   `python tools/local_check.py` (`gate.*`), or in `clean` mode
   `python tools/local_check.py --require-clean` (`gate_clean.*`) followed by
   `python tools/verify_local_run.py <run> --check-current-source`
   (`verify.*`). Native stdout/stderr go to files, exit codes to
   `exitcodes.txt`, and `git status --porcelain` afterwards to
   `status_after.txt`;
5. copies `artifacts/gates`, deletes the scratch clone (`cleanup.txt`), zips
   the outputs and writes `DONE`.

The zip is returned as base64 through the file-share connection, its SHA-256
is compared, and it is unpacked under `runs/<run-id>/`. The HP run directory is
deleted afterwards.

## Run chronology

| Run | Commit | Mode | Outcome | Interpretation |
|---|---|---|---|---|
| `wp002-s1-entry-5b82057` | `5b82057` | dev | briefs PASS; WP-002 targeted suite BLOCKED (exit 1, no `test_wp_002_*.py`); gate PASS, 255 tests | Pre-change entry baseline; the BLOCKED targeted suite is the expected entry state |
| `wp002-s1-dev1-8076a6e` | `8076a6e` | dev | briefs PASS; WP-002 targeted suite PASS (54 discovered, 54 executed, 0 skipped, 3.4 s); gate FAIL: governance, hygiene, syntax PASS; tests FAIL, 309 executed, 6 failures, step 110.212 s | Failed run, retained. The test step went over the 110 s stop limit (APR-006 ruling 5), so work stopped for a ruling. The 6 failures are all in `tests/test_governance.py` (`test_open_d2_*`). Those tests change `rows[-1]` of `deviations.json` and expect it to be a D2 deviation; the appended DEV-004 is D3, so the mutation no longer triggers the expected block |
| `wp002-s1-dev2-27dfdfe` | `27dfdfe` (rebased on 9b6f0a9, DEC-010 fixes) | dev | briefs PASS; WP-002 targeted suite PASS (54 executed, 0 skipped, 3.6 s); gate FAIL: governance, hygiene, syntax PASS; tests TIMEOUT exit 124 at 120.023 s after 295 tests passed with 0 failures | Failed run, retained. Over the stop limit, so work stopped again for a ruling. The upstream author's HP gate run `20261201T040315Z-99b65405b312` (in `amd003-dde1686-1`, started 04:03:13Z, tests 108.3 s) ran at the same time as this one (started 04:03:25Z) |
| `wp002-s1-dev3-f1ddad3` | `f1ddad3` (merge of main `bf5a8e2`) | dev | No tests ran: launcher stopped with `HEAD_MISMATCH expected=f1ddad3f actual=f1ddad3307f874cb45debb5c7ce6d99c13b6de24` | Author error, retained: an 8-character prefix with a typo was passed instead of the full SHA. Guard result `exclusive=True`, `overlap_during_run=False` |
| `wp002-s1-dev4-f1ddad3` | `f1ddad3307f874cb45debb5c7ce6d99c13b6de24` | dev | briefs PASS; WP-002 targeted suite PASS (54 discovered, 54 executed, 0 skipped, 3.799 s); gate FAIL: governance PASS (traceability INCONCLUSIVE, 19 open AMB items), hygiene, syntax PASS; tests TIMEOUT exit 124 at 120.019 s, 324 of 330 tests reported ok, 0 failures | Failed run, retained. Quiet-host measurement after "HP QUIET": guard `exclusive=True` at 04:12:11Z and `overlap_during_run=False` at 04:14:21Z. Over the 110 s stop limit, so work stopped for a ruling |
| `wp002-s1-diag1-921ea44` | `921ea449413eab15bdba0cec8822f8337ccad2eb` (same code as f1ddad3) | diagnostic (DEC-011 item 1) | No gate. `time_tests.py` ran the full suite once in the gate's child environment: 330 tests, 0 failures, 0 errors, 116.07 s | Diagnostic only, not gate evidence. Guard `exclusive=True` at 04:18:45Z, `overlap_during_run=False` at 04:20:45Z. Per-module times are in `timing.json` |
| `wp002-s1-dev5-1b971d0` | `1b971d0e28130e36e57f72afb9a9bd2a6d3bb5fc` (DEC-011 implemented) | DEVELOPMENT | Briefs PASS (36 packages, 144 briefs); WP-002 package 92/92 OK; gate PASS, 370 tests discovered and executed, 0 skipped, tests step 116.695 s of the 600 s timeout, `dirty=False`, `source_unchanged=True`. Manifest SHA-256 `8495a50c1e9838f95548647c4fc5d5d460976055764273989d77855a738ce885` (local-run 0.5, every command row has `timeout_seconds`) | Guard `exclusive=True` 04:26:06Z, `overlap_during_run=False` 04:28:14Z. Under the DEC-011 300 s stop threshold. Zip SHA-256 `174155013e113f882f45be056340d65bc770f5d4a2596a0553c53999a939ce4c` (compared, then removed). Launcher v2 SHA-256 `3c037fd0…1122` |
| `wp002-s1-clean1-b68b2ac` | `b68b2ac90412d4c2c7e490aa90f6155d5951a66b` (S1 author delivery commit) | clean (`--require-clean`, ACCEPTANCE_CANDIDATE) | Briefs PASS (36/144); WP-002 package 92/92 OK; gate PASS, 370 tests discovered and executed, 0 skipped, tests step 124.218 s of 600 s, `dirty=False`, `source_unchanged=True`; `verify_local_run.py --check-current-source` exit 0, `LOCAL_EVIDENCE=PASS; not independent approval`. Manifest SHA-256 `cc4699446ec365ce22b3737a3f0c6cdd0a5b3cffc79ffcd0d5470af102d7df74`, local-run 0.5, source fingerprint `7664ec85fe5a40c430dba1ea77c3daf6c5b213009f6b4c76e097ad4e74f88264` | Guard `exclusive=True` 04:32:19Z, `overlap_during_run=False` 04:34:34Z. Under the 300 s stop threshold; above the old 120 s limit, so the DEC-011 timeout was needed. Zip SHA-256 `894cf31cbd0cc16688f32cdb9712370ee00b1d3bb192c74a878c31d1992518f6` (compared, then removed). Retained in the later evidence commit, not in the commit it verifies |

Entry baseline identities (from `runs/wp002-s1-entry-5b82057/gates/20261201T033932Z-31e6f9ce9f27/manifest.json`):
source fingerprint `76de418c3047fbe1a556ab09739766ac66b7c639b2ca62cae2a63bacc805d2ba`
(before and after), DEVELOPMENT manifest SHA-256
`398bcc16557c769f923c1586e24434eeba24f7b597b3feeacc15f3949643677c`,
returned zip SHA-256 `40ea98c1f92c6e4f31d51b3810bb1f258ab7c967ceb14dc445d4fe2ce5eddeca`.
Host strings: Python `3.14.0 ... [MSC v.1944 64 bit (AMD64)]`, platform
`Windows-11-10.0.26300-SP0`, Git `2.51.2.windows.1`, PowerShell `5.1.26100.10068`.

The full test step took 100.7 s against the gate's fixed 120 s per-command
timeout (EVID-HP-001 observed about 76 s). New tests must therefore stay cheap.

Run `wp002-s1-dev1-8076a6e` (`runs/wp002-s1-dev1-8076a6e/gates/20261201T035705Z-a91706bcf45e/manifest.json`):
source fingerprint `f3d435ae285e6d147d606ac32c3eebfb32bb8b50faddbf5717793985d17c81d5`
(before and after), DEVELOPMENT manifest SHA-256
`45ade34fc24f47e286373f67b17f0af09fa161586d5334c86eac052d11b106c7`, status FAIL,
returned zip SHA-256 `19ad27ef9e5954bcdeeaf99cee46bee19aac2b15c9cfc64e7df6d2044f36c788`
(the zip was compared and then removed; its unpacked contents are kept).
The test step took 110.212 s (unittest reported 109.962 s), which is over the 110 s stop limit.

Run `wp002-s1-dev4-f1ddad3` (`runs/wp002-s1-dev4-f1ddad3/gates/20261201T041220Z-fba1c65a5ae0/manifest.json`):
source fingerprint `480dfc00c3337b7c953b58f91d1744c35b91b3114d22f2fabdbd72822ce24838`
(before and after), DEVELOPMENT manifest SHA-256
`6d80f4db9a588f5fa5608354db97aa77fe3a41a633827d2dd4c8f36dcf39a5df`, status FAIL,
returned zip SHA-256 `a185b2466792b24643e0a4b3d76701021445fe1fecc49f56464735bea54d1eb4`
(compared, then removed; unpacked contents kept). Launcher v2 SHA-256 is in
`launcher.sha256.txt`. This is the first WP-002 S1 run with no overlap recorded, so
under DEC-010 addendum 1 it is the one timing that counts for the stop rule: the
test step hit the fixed 120 s timeout. The cut-off came while
`test_wp_002_traceability` ran (`test_unsafe_evidence_path` was in progress); the 54
WP-002 tests take 3.8 s alone, so the other 276 tests take about 116 s on this host now.

## Diagnostic timing run (DEC-011 item 1)

`hp-diag-timing.ps1` is launcher v2 with its brief, package and gate steps
swapped for one timing step. It copies `time_tests.py` from the HP launcher folder into the
run output and records its SHA-256. The retained copy is
`runs/wp002-s1-diag1-921ea44/time_tests.py`
(`d126d892417691e1ced8ffd1d710528aaaa7cec0fd7dfb175ceb6e28ba0e78dc`). The
launcher SHA-256 is `35bd2b31d61964b71b633ab3fd726e03e1d88339acfa2f3ab799c68dabe9e529`, and
the returned zip SHA-256 is `cc6c629211e6c038de7cda3cde355b824bff3fcf6b2c802a7a88dc5ab7cea848`
(compared, then removed; unpacked contents kept).

| Module | Tests | Seconds |
|---|---|---|
| `test_session_briefs` | 29 | 32.37 |
| `test_wp_001_delivery` | 43 | 28.20 |
| `test_governance` | 31 | 21.26 |
| `test_wp_001_ratification` | 23 | 13.50 |
| `test_gate` | 40 | 8.62 |
| `test_amd_003_authority` | 13 | 8.28 |
| `test_wp_002_traceability` | 35 | 2.12 |
| `test_wp_002_baseline` | 19 | 1.11 |
| other five modules | 97 | 0.59 |

In-process probes on the same clone: `governance.check` took 0.25, 0.19 and
0.20 s, and `check_traceability` took 0.099, 0.080 and 0.080 s. Traceability
is not where the time goes, so the DEC-011 item 2 optimisation was not used.

## Launcher v2 (DEC-010 addendum 1)

`hp-run-wp002-v2.ps1` is v1 with a host-exclusivity guard added. Before
cloning, it lists every other run directory under `%TEMP%\axiomlint-runs` and
`%TEMP%\axiomlint-review`:

- A directory with no `DONE` file and a write in the last 30 minutes is an
  active run. The launcher refuses with `HOST_NOT_EXCLUSIVE` and exits 4.
- An older directory with no `DONE` file is stale. It is recorded as
  `STALE_NOT_DELETED` and left in place.

At the end of the run, it records any other run directory written to during the
run as `OVERLAP_DURING_RUN`. Everything goes to `exclusivity.txt`. Under the
addendum, timings from a run that overlapped another run are not evidence for or
against the stop rule.

## Host contention

The HP host is shared with the AMD-003 author context. Its run manifests on this
host (`%TEMP%\axiomlint-runs\amd003-*`) show start times that overlap every WP-002 S1 run:

| WP-002 S1 run | Started (UTC) | Test step | Overlapping AMD-003 run | Started (UTC) | Its test step |
|---|---|---|---|---|---|
| `wp002-s1-entry-5b82057` | 03:39:31 | 100.7 s | `20261201T033803Z-19b9ea6e92e8` | 03:38:01 | 87.4 s |
| `wp002-s1-dev1-8076a6e` | 03:57:04 | 110.2 s | `20261201T035735Z-6384c25230ca` | 03:57:33 | 107.7 s |
| `wp002-s1-dev2-27dfdfe` | 04:03:25 | 120.0 s (timeout) | `20261201T040315Z-99b65405b312` | 04:03:13 | 108.3 s |

The same AMD-003 suite took 75.6 to 76.1 s at 03:27 to 03:29Z, when no WP-002 run was active. The
WP-002 S1 timings above are therefore not measurements on a quiet host. The
AMD-003 values are read from that context's own manifests on the HP host and are
not copied into this repository.

## Rebase onto 9b6f0a9

Under DEC-010 the work was rebased from 5b82057 onto `gov/amd-003-hp-host`
head 9b6f0a9. Runs before the rebase name pre-rebase commits: `wp002-s1-entry-5b82057`
(5b82057, still in upstream history) and `wp002-s1-dev1-8076a6e` (8076a6e, reachable
through branch `archive/wp002-s1-pre-rebase-5552cd9`). After the rebase, the same
author changes sit in different commits; later runs name those.

## Limits

Same user, same author context, unsigned digests. A pass covers only the exact
commit tested; the commit that adds this directory is re-verified separately.
