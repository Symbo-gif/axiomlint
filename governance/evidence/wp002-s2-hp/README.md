# WP-002 S2 HP evidence (independent auditor)

Host: the AMD-003 HP Windows verification host (Windows 10.0.26300.10075,
PowerShell 5.1.26100.10068, Python 3.14.0, Git 2.51.2.windows.1), reached
through the user's Windows file-system-access connector. The S2 auditor was the
only context using the host during these runs; every run passed the
host-exclusivity guard (`exclusive=True`).

Files in `runs/` are the raw bytes copied off the host (`* -text` keeps CRLF
and digests intact). Nothing was edited after retrieval except unpacking the
zip archives with forward-slash paths.

## Chronology (UTC, 2026-12-01)

| Run | Launcher (sha256) | Start | End | Result |
|---|---|---|---|---|
| `wp002-s2-clean1-b68b2ac` | committed TOOL-004 `hp-run-wp002-v2.ps1` (`3c037fd087012df571f7b44fbab38db4d4122cb7db74d6acab273186847a1122`) | 04:40:54 | 04:43:06 | briefs=0, wptests=0, gate_clean=0, verify=0; `overlap_during_run=False`; scratch deleted |
| `wp002-s2-adv1-b68b2ac` | `s2-adv-launcher.ps1` (`d8dde119c80dd3f2a9a6bc75a9bf4ee613de6b66c084980e62742ed6a2613bda`), harness v1 `461199e1b417767e036e7e1ce300124b5fc2a0a4db96f54077fe9951375dbf83` | 04:47:04 | 04:47:27 | adv=0 (20.7 s). Harness defect: the C04/C05 unit-test sub-steps used dotted module names and failed to import (tests/ is not a package). Retained as a failed attempt; superseded by adv2 |
| `wp002-s2-adv2-b68b2ac` | same launcher, harness v2 `0fabf932f62991ed51ed4228029b207586ee050d2c743222583ecd93a19d1588` (only change: unit-test sub-steps use `unittest discover -s tests`) | 04:48:08 | 04:49:00 | adv=0 (49.5 s); all 20 cases match adv1 for the checker/verifier/traceability outcome; unit-test sub-steps now run |

After retrieval the three host run directories and the copied launchers and
harnesses under `%TEMP%\axiomlint-runs\launchers` were deleted (04:50:20).
Older files that existed before S2 (`hp-run.ps1`, `hp-run-v2.ps1`) were left alone.

## Clean run `wp002-s2-clean1-b68b2ac`

Fresh `git -c http.sslBackend=openssl clone`, detached checkout of
`b68b2ac90412d4c2c7e490aa90f6155d5951a66b` (head.txt confirms it).

- `python tools/check_session_briefs.py`: `SESSION_BRIEFS=PASS packages=36 briefs=144`.
- `python tools/run_wp_tests.py WP-002`: `discovered=92 executed=92 skipped=0`.
- `python tools/local_check.py --require-clean`: run `20261201T044103Z-b4f01cf62b04`,
  schema 0.5, `ACCEPTANCE_CANDIDATE`, dirty False, source fingerprint
  `7664ec85fe5a40c430dba1ea77c3daf6c5b213009f6b4c76e097ad4e74f88264`
  (identical to the S1 clean run `20261201T043228Z-618d13d8ef77`), tests
  370/370 in 121.562 s with `timeout_seconds` 600, `MANIFEST_SHA256=ff2a0877a130ef838313563483d15db5963f15ba8e3966f924f60ed4a6e3e685`.
- `python tools/verify_local_run.py <run> --check-current-source`: `LOCAL_EVIDENCE=PASS; not independent approval`.
- Archive `out.zip` sha256 `d9379935daf2f0ab1ab3604059b18a82bdfa7163de9d411c6c6be2945baebc30` (26512 bytes) before unpacking.

## Adversarial runs

`adv_wp002_s2.py` copies the fresh clone (without `.git`) into a temporary
directory per case, applies one mutation, and runs the repository's own tools
as subprocesses. The reviewed checkout is never modified (`status_after.txt`
is empty). Results are in `adv_results.json`; `adv.stdout.txt` lists each case
with its predicted outcome. adv1 `out.zip` sha256
`2761e3c91ff590eea258171fb4bf85955aff7453d997d0559f5e8d3d9046175d`; adv2
`out.zip` sha256 `8c9ac60b7e79acd40cae73139d23a0119ac3dc66add6de30301a4ff378c7893c`.

| File | sha256 |
|---|---|
| `runs/wp002-s2-adv1-b68b2ac/adv_results.json` | `e38815a90161ccb75774ac0ede01883daed1e11c2122432f66dae42b6ffd44a4` |
| `runs/wp002-s2-adv2-b68b2ac/adv_results.json` | `3058ffc8464e4aa83ce8e96e7020b8caadef814e9f77f6e9bc738139b275f21f` |
| `runs/wp002-s2-clean1-b68b2ac/gate_clean.stdout.txt` | `94ea2342a45cd5b261fe722c68c4439076dabcb351b242f321d120d25184500b` |
| `runs/wp002-s2-clean1-b68b2ac/verify.stdout.txt` | `dbc4d5f59da9c21c86d9047a31ecfec2fc73bc89ff527feae8209f05f292c527` |
| `runs/wp002-s2-clean1-b68b2ac/wptests.stdout.txt` | `4f8a32a81eada1091681cb00aa6423f6316600cb406a064bb6b1a8e0555216d6` |
| `runs/wp002-s2-clean1-b68b2ac/briefs.stdout.txt` | `7b6f451699c220328eddd2ecf20b5a75bd0c3d078e3d5bec1d3cf8585d90498b` |

These runs are S2 audit evidence of what ran on the host. They are not
approval, readiness or closure.
