# WP-002 S4 HP acceptance runs

This is the author's run on the HP Windows host (AMD-003/APR-005) of the exact S4 closure candidate. It started from a fresh `git -c http.sslBackend=openssl clone` into `%TEMP%\axiomlint-runs\<id>`, and the scratch directory was deleted afterwards (`cleanup.txt`). It is not independent verification and not closure approval. Bytes are kept as fetched (`* -text`).

| Run | Commit | Result |
|---|---|---|
| `wp002-s4-closure1-83af751` | `83af751e6f905bdeb07140b4738980654cb450cd` | Closure-record commit, first run. **FAIL, kept as evidence.** briefs 0 and WP-002 targeted 0, but gate_clean exited 1 and verify exited 1 (`LOCAL_EVIDENCE=FAIL`). Governance, hygiene and syntax PASS. Tests: 474 executed, 0 skipped, 1 failure, tests step 180.6 s. The failure was `test_governance.GovernanceTests.test_multiple_active_packages_fail`: its fixture activated only one package and relied on WP-002 being ACTIVE, which closure ended. The fixture was fixed in the next commit. Exclusive (11:53:50–11:57:25 UTC, `overlap_during_run=False`). Gate run `20261201T115422Z-8210a9f09bcc`, manifest `dd16fe3d9756f36fb8155507da08ab8775e525320b6bab6710e674783d98ac27` (status FAIL), source tree `e767772a9c42be6d54b323bda2e34ac3cb797aaa04eb6376e153c246ff6e6518`, out.zip `7735d0016ada7a5b3167440d63d9cfd883d1ddd098d60712f73afdc21763e210` |
| `wp002-s4-clean2-553dfc5` | `553dfc5446cd3ff9ab13e3e57e8b2e9d7000f14e` | Candidate 2 (records APR-011). `--require-clean` ACCEPTANCE_CANDIDATE PASS. briefs, WP-002 targeted (196/196), gate and verify all exited 0. 474 tests, 0 skipped; tests step 173.6 s. Exclusive (07:27:44–07:31:09 UTC, `overlap_during_run=False`). Gate run `20261201T072813Z-c7254ef15a81`, manifest `6b62ca65b2e5266040779b2bb96e746c7838675594c41f8123b2b0a514cceda8`, source tree `9d1f56c43db12dfde776dfa12b85625551aa55ffebf35fc8c34ecedff6deebb5`, out.zip `8dcaddb518f998699da5eaaaa728f55978b0cb4fd10a62a67b65f70569b25a2e`. The byte copy of this manifest is now `governance/closures/WP-002-manifest.json` |
| `wp002-s4-clean1-f123f02` | `f123f021e438cb487cd361c7b7bcff22ddd35132` | `--require-clean` ACCEPTANCE_CANDIDATE PASS. briefs, WP-002 targeted (196/196), gate and `verify_local_run.py --check-current-source` all exited 0. 474 tests, 0 skipped; tests step 167.6 s (DEC-011 limit 600 s, stop rule 300 s). Exclusive for the whole run (`exclusivity.txt`, `overlap_during_run=False`) |

Candidate 1 details:

- Gate run ID: `20261201T063356Z-34c8fa0a644e`
- Manifest: `runs/wp002-s4-clean1-f123f02/gates/20261201T063356Z-34c8fa0a644e/manifest.json`, SHA-256 `b13514a1a61823c0fbfdb620e02e0adecf2bb8b4d42961547a80541c4a8bcb82`. Candidate 1, superseded after the closure verification `4db1fee` found it NOT READY. Its manifest was the closure copy until candidate 2.
- Source tree (before = after): `93906ecc31fc9b9fa16ce45ae5b76033d47949410c7e1709f1b81ecdef6b8cab`
- out.zip SHA-256 as fetched: `d56932e89046ac9feb7eed033b9821f3e399f5904eebe421c77025f2d8418062`
- Host: Python 3.14.0, Git 2.51.2.windows.1, Windows 10.0.26300 (`env.txt`)
- The governance verdict was structural PASS, traceability INCONCLUSIVE (AMB-001..023 open), `approval_or_closure: false`.
