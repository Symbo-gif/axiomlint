# WP-002 S4 candidate 2 delta verification: HP reproduction evidence

Independent auditor context (`/root/wp002_s2_auditor`), read-only for product code. No axiomlint code ran in the
cloud sandbox (git, hashes and JSON reads only). All execution was on the HP host.

## Chronology (UTC, 2026-12-01)

- 07:30–07:33: the HP connector briefly refused connections; no command reached the host in that window.
- Pre-run: host quiet (no python or git processes; only the pre-existing launcher files under `%TEMP%\axiomlint-runs`).
- Launcher `%TEMP%\axiomlint-runs\launchers\hp-run-wp002-v2.ps1`, sha256
  `3c037fd087012df571f7b44fbab38db4d4122cb7db74d6acab273186847a1122` (re-verified; copy in run `launcher.ps1`).
- 07:35:32 started (`-Branch/-Commit 553dfc5446cd3ff9ab13e3e57e8b2e9d7000f14e -RunId wp002-s4dv-clean1-553dfc5 -Mode clean`),
  fresh `git -c http.sslBackend=openssl clone`, detached checkout; exclusivity `exclusive=True`.
- 07:35:59 gate run `20261201T073559Z-96db2e96fa42`; 07:38:49 end check `overlap_during_run=False`.
- `out.zip` sha256 `3738b2288b82f6d63223faf37808501b115d3939559984dacfe653baf9dac09b`, transferred by base64, hash
  identical after decoding, extracted into `runs/wp002-s4dv-clean1-553dfc5/`.
- HP run directory deleted afterwards (`Test-Path` False); pre-existing launchers left in place.

## Digests

| Item | Value |
| --- | --- |
| Head checked out | `553dfc5446cd3ff9ab13e3e57e8b2e9d7000f14e` |
| Reproduced manifest sha256 | `a63a7989a622f85b5d2317031e9c258d3743aa52063235f9df0b1cb236fd2723` (equals `manifest.sha256`) |
| Author manifest sha256 (`governance/closures/WP-002-manifest.json`) | `6b62ca65b2e5266040779b2bb96e746c7838675594c41f8123b2b0a514cceda8` |
| source_tree_sha256 (before = after) | `9d1f56c43db12dfde776dfa12b85625551aa55ffebf35fc8c34ecedff6deebb5` (equals the author's) |

The manifests differ only in `run_id` and `started_utc`. Command names, statuses, exit codes and stdout sha256 are identical.

## Exit codes

`briefs=0 wptests=0 gate_clean=0 verify=0`. WP-002 suite 196/196; gate 474/474 (tests step 167.617 s);
`LOCAL_GATE=PASS source_unchanged=True dirty=False`; `LOCAL_EVIDENCE=PASS`.
