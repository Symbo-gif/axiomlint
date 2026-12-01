# WP-002 S4 Handoff (documentation and closure candidate)

- **Session:** `SESSION-WP-002-S4`, IN_PROGRESS. Record: [record.json](record.json).
- **Author context:** `/root/wp002_s1_author` (not independent; same context as S1 and S3).
- **Entry commit:** `ddf8201a7ec3b5cf4350e60d06816b77924cba68`. **Reviewed (S3 exit):** `71e1a7315aaa79bc0defb725eeb8d7e0c8e25b71`.
- **Candidate:** candidate 2 `553dfc5446cd3ff9ab13e3e57e8b2e9d7000f14e` (records APR-011). Acceptance run `wp002-s4-clean2-553dfc5`, manifest `6b62ca65b2e5266040779b2bb96e746c7838675594c41f8123b2b0a514cceda8`, recorded in the following evidence commit and the [closure dossier](../../../closures/WP-002.md). Candidate 1 `f123f02` (run `wp002-s4-clean1-f123f02`, manifest `b13514a1…bcb82`) is superseded after the closure verification `4db1fee` found it NOT READY.
- **Closure:** not approved and not claimed. WP-002 stays ACTIVE and G0 stays BLOCKED.

The recipient must read the governing sources, not take this summary as authority.

## Files changed in S4

- Records: `governance/approvals/APR-011-dev003-principal-carry-to-wp004.md` (principal), FIND-WP002-S4-001 in `governance/registers/findings.json`, the DEC-016 supersession note, `governance/approvals/APR-010-wp002-s1-s2-exit.md`, `governance/decisions/DEC-016-dev003-carry-to-wp004.md`, `governance/registers/decisions.json` (DEC-016), `governance/registers/deviations.json` (DEV-003 rebound to WP-004; new DEV-005), `governance/sessions/index.json` (S1-S3 CLOSED, S4 IN_PROGRESS), `governance/execution/WP-002/S1/record.json` (exit object).
- Closure: `governance/closures/WP-002.md`, this handoff, `record.json`, `ambiguity-carry.json`, `governance/state-reports/WP-002-S4.md`, `STATE.md`.
- Requirements docs: `governance/requirements/ambiguity-review.md` (status header and S4 carry section only). `requirements.json`, `traceability.json` and the clause inventory are unchanged, so the baseline digests stay the same.
- Docs: `README.md`, `HANDOFF.md`, `CHANGELOG.md`, `docs/user-guide/local-development.md`, `docs/architecture/overview.md`, `docs/assurance-case/standards-crosswalk.md` (status and limitation wording; no version facts changed).
- Test: `tests/test_governance.py`, where the DEV-003 assertion now expects blocking gate `WP-004` because of the DEV-003 rebind, now held under APR-011 (principal). The file is not frozen. No product code changed. No frozen file changed.

## Files examined

The WP-002 declaration and S4 brief, the S2 report, both S3 delta reviews, the S3 record and handoff, the registers, `src/axiomlint/governance.py` (session and closure rules; read-only), and the WP-001 S4 models.

## Criteria

See the dossier: the original clause, the scope clause and WP-002-AC-01..04 are each mapped to evidence and to the independent check.

## Commands

Sandbox (not evidence, APR-006): all JSON files load, `py_compile` passes for `tests/test_governance.py`, and every path in the sessions index exists. Acceptance comes from `tools/local_check.py --require-clean` and `tools/verify_local_run.py --check-current-source` on the HP, for the exact candidate. Results are recorded in the evidence commit. Candidate 2 HP run `wp002-s4-clean2-553dfc5`: briefs 0, WP-002 targeted 0 (196/196), `--require-clean` 0 (474 tests, 173.6 s), verify 0, exclusive. Candidate 1 HP run `wp002-s4-clean1-f123f02` (superseded): briefs 0, `run_wp_tests.py WP-002` 0 (196/196), `local_check.py --require-clean` 0 (474 tests, 167.6 s), `verify_local_run.py --check-current-source` 0, exclusive. Raw logs: `governance/evidence/wp002-s4-hp/`.

## Limitations and outstanding obligations

- AMB-001..023 stay open. Each blocks its owning package's S1 entry, not WP-002 closure ([S4 carry](../../../requirements/ambiguity-review.md)). The author proposed carrying AMB-004 to WP-034; /root will confirm it in the closure decision.
- DEV-003 is carried to WP-004 and blocks WP-004 closure (APR-011, principal; DEC-016 kept as history without authority).
- FIND-WP002-S4-001 (D2), from the S4 closure verification at `4db1fee`, was resolved by APR-011. It is APPROVED, not VERIFIED, and needs independent confirmation before the closure commit.
- The AMB-004 carry to WP-034 is to be confirmed by the /root closure decision.
- DEV-005 (D4): the S1 and S2 exits were recorded late.
- Residual risks are listed in the dossier.

## Next-stage decision

Requested: the principal's closure decision on the exact candidate and manifest, including whether to freeze the baseline. Only after that may a separate closure-record commit set WP-002 CLOSED, and that commit must be verified separately. Successor: `WP-003-S1` (threat model and trust case). Its owner is Michael Maillet; its scope approval is PENDING; it needs a separate author context. It is not activated here.
