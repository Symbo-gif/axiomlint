# WP-002 S4 HP acceptance run

This is the author's run on the HP Windows host (AMD-003/APR-005) of the exact S4 closure candidate. It started from a fresh `git -c http.sslBackend=openssl clone` into `%TEMP%\axiomlint-runs\<id>`, and the scratch directory was deleted afterwards (`cleanup.txt`). It is not independent verification and not closure approval. Bytes are kept as fetched (`* -text`).

| Run | Commit | Result |
|---|---|---|
| `wp002-s4-clean1-f123f02` | `f123f021e438cb487cd361c7b7bcff22ddd35132` | `--require-clean` ACCEPTANCE_CANDIDATE PASS. briefs, WP-002 targeted (196/196), gate and `verify_local_run.py --check-current-source` all exited 0. 474 tests, 0 skipped; tests step 167.6 s (DEC-011 limit 600 s, stop rule 300 s). Exclusive for the whole run (`exclusivity.txt`, `overlap_during_run=False`) |

- Gate run ID: `20261201T063356Z-34c8fa0a644e`
- Manifest: `runs/wp002-s4-clean1-f123f02/gates/20261201T063356Z-34c8fa0a644e/manifest.json`, SHA-256 `b13514a1a61823c0fbfdb620e02e0adecf2bb8b4d42961547a80541c4a8bcb82`. A byte copy is at `governance/closures/WP-002-manifest.json`.
- Source tree (before = after): `93906ecc31fc9b9fa16ce45ae5b76033d47949410c7e1709f1b81ecdef6b8cab`
- out.zip SHA-256 as fetched: `d56932e89046ac9feb7eed033b9821f3e399f5904eebe421c77025f2d8418062`
- Host: Python 3.14.0, Git 2.51.2.windows.1, Windows 10.0.26300 (`env.txt`)
- The governance verdict was structural PASS, traceability INCONCLUSIVE (AMB-001..023 open), `approval_or_closure: false`.
