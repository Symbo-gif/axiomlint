# WP-002 S4 closure-candidate verification: HP reproduction evidence

Independent auditor context (`/root/wp002_s2_auditor`), read-only for product code.
No axiomlint code was imported or executed in the cloud sandbox; only git,
hashes and JSON reads ran there. All execution happened on the HP host.

## Chronology (UTC, 2026-12-01)

- Pre-run: host quiet (no python processes; no other axiomlint run directory active).
- Launcher `%TEMP%\axiomlint-runs\launchers\hp-run-wp002-v2.ps1`, sha256
  `3c037fd087012df571f7b44fbab38db4d4122cb7db74d6acab273186847a1122` (re-verified; copy in run `launcher.ps1`).
- Parameters: `-Branch/-Commit f123f021e438cb487cd361c7b7bcff22ddd35132 -RunId wp002-s4v-clean1-f123f02 -Mode clean`.
- Fresh directory, `git -c http.sslBackend=openssl clone`, detached checkout of f123f02.
- 06:45:14 exclusivity check `exclusive=True`; 06:45:41 gate run started; 06:48:30 end check `overlap_during_run=False`.
- Output zipped on the HP (`out.zip`, 33095 bytes, sha256
  `f9b1b55c16c9bc97d42f407436f0f190dba8e205c8db88d2dc61d2cd63bb66ac`), transferred by base64,
  hash re-checked after decoding (identical), extracted into `runs/wp002-s4v-clean1-f123f02/`.
- HP run directory deleted afterwards (`Test-Path` False); the pre-existing launchers were left in place.

## Digests

| Item | Value |
| --- | --- |
| Head checked out | `f123f021e438cb487cd361c7b7bcff22ddd35132` |
| Gate run id | `20261201T064541Z-afa77c096ede` |
| Reproduced manifest sha256 | `fa0bab3eb4d22bd45d9ad24073dbcd2e7f4bed05e6afdf18c026c0abff0e8da4` (equals `manifest.sha256`) |
| Author manifest sha256 | `b13514a1a61823c0fbfdb620e02e0adecf2bb8b4d42961547a80541c4a8bcb82` |
| source_tree_sha256 (before = after) | `93906ecc31fc9b9fa16ce45ae5b76033d47949410c7e1709f1b81ecdef6b8cab` (equals the author's) |

The manifests differ only in `run_id` and `started_utc`, as expected for a separate run.
Command names, statuses, exit codes and stdout sha256 for governance, hygiene, syntax and tests are identical.

## Exit codes

`briefs=0 wptests=0 gate_clean=0 verify=0`. WP-002 suite 196/196, full gate 474/474
(166.444 s), `LOCAL_GATE=PASS source_unchanged=True dirty=False`, `LOCAL_EVIDENCE=PASS`.
