# WP-002 S3 remediation author delivery and handoff to the independent delta review

Status: ROUND 2 AUTHOR DELIVERY COMPLETE, AWAITING INDEPENDENT S3 ROUND-2 DELTA REVIEW. Round 1 was reviewed independently (`governance/audits/WP-002/S3-delta-review-independent.md`, commit `0acb2a0`, PASS-WITH-FINDINGS). This handoff does not approve anything. It does not verify findings, exit S3, close the package, grant readiness or claim G0 or compliance. The author is not independent and approved none of its own scope. A round-2 delta review is for a separate reviewer context and is not written here.

- Branch of record: `wp/WP-002-S1-rebased-9b6f0a9`.
- Entry: S2 audit commit `522a969`, merged as a fast-forward with no rebase and no force.
- Scope: APR-007 (the S3 mail), DEC-012 and DEC-013 (approved with two conditions).
- Finding-by-finding table: `governance/findings/WP-002/closure-table.md`.
- Machine record: `record.json`.

## Round 2 (FIND-WP002-S3D-001..003)

- Entry: delta review commit `0acb2a0`, merged as a fast-forward (no rebase, no force).
- Scope: APR-008 (round-2 mail, transcribed), DEC-014 (S3D-002 scope: unfrozen oracle and seal files and tests only) and DEC-015 (the 20 NON_NORMATIVE clauses in normative sections, bound to inventory digest `18cb8133…`).
- Commits: `5ba3e7d` (remediation and registers), `0ad204d` (dev run evidence and `prefix_repro_round2.py`), then the final round-2 commit that adds this text, followed by the clean-run evidence commit.
- Register changes: FIND-WP002-S2-001..010 VERIFIED citing the review (001/002/005/007 with notes); FIND-WP002-S3D-001..003 registered PENDING; DEC-014 and DEC-015 APPROVED rows.
- Unchanged: the frozen files listed below, `tools/check_wp001_delivery.py`, the DEC-008/011/013 records and the authority seal.

Flags for the round-2 reviewer:
1. **DEC-015's wording was proposed by the author** and approved as worded by the /root orchestrator context. The checker now requires an APPROVED decision row whose evidence names the clause and a recorded inventory digest. It cannot judge whether the decision is right.
2. **Append-only cuts both ways.** A well-formed new sealed authority, with its record and seal row added in one commit, passes the oracle without any oracle edit (C12). Its legitimacy rests on the checker's APPROVED-row requirement and on review. Rewrites of any committed row, record or genesis constant fail (C12 rewrite, C03b, C03c).
3. **Clause change control** reuses the requirement history checker with a separate label (`clause-change-control:`). Baseline 0.1 keeps the `b28b2f2` bytes; 0.2 is DRAFT with 20 MODIFIED entries (`decision_ref` only).
4. **verify_local_run tables** for 0.2-0.4 record no timeout and no stop rule, because those schemas predate DEC-011. A version missing from either table fails closed.

| Run | Commit | briefs | WP-002 tests | gate | Note |
|---|---|---|---|---|---|
| `wp002-s3r2-dev1-5ba3e7d` | `5ba3e7d` | 0 | 0 (196 OK) | 0 (474 OK, tests step 158.0 s) | Exclusive, no overlap |
| `wp002-s3r2-repro1-0ad204d` | `0ad204d` vs `b28b2f2` | n/a | n/a | n/a | Exit 0: all 5 probes REPRODUCED_PRE_FIX_AND_ABSENT_POST_FIX |
| clean run | final round-2 commit | | | | `--require-clean` and `verify_local_run.py --check-current-source`, retained in the following evidence commit |

Sandbox use in round 2 was limited to py_compile and data-generation scripts that imported `traceability.row_digest`. None of it is evidence (APR-006).

## Round 1 flags for the delta review

1. **The authority seal was first-use-bound by the author context.** The seal is `governance/execution/WP-001/S1/authority-seal.json`, under DEC-013. It records the bytes of DEC-008, DEC-011 and DEC-013 as the author found or wrote them in commit `ec8af24`. The reviewer should confirm them against git history:
   - DEC-008 and DEC-011 were unchanged since they were added;
   - DEC-013 JSON and the seal each have a single adding commit (`ec8af24`).

   `tests/test_wp_002_s3_oracle.py` checks this without importing the checker (DEC-013 condition 2).
2. **The checker changed itself again.** `tools/check_wp001_delivery.py` now has a third chain link (DEC-011 `82da82a7…` → `e417632d…`, authority DEC-013). The oracle pins `e417632d…` independently.
3. **Clause dispositions are author judgement.** `governance/requirements/clause-inventory.json` has 387 clauses: 322 CARRIED and 65 NON_NORMATIVE. The register changed under the 0.2 DRAFT replacement rule: 61 rows ADDED and 50 MODIFIED relative to the S2-reviewed bytes (`requirement-changes.json`; the old bytes are in `governance/requirements/drafts/requirements-0.2-s2-reviewed.json`). The reviewer should sample NON_NORMATIVE reasons and the rows each CARRIED clause names.
4. **Four new ambiguity entries.** AMB-020..023 (REQ-FUNC-001, REQ-SAFE-003, REQ-GOV-012, REQ-BENCH-016) came from the wider wording check and need human decisions. Their acceptance text is not replaced by an approved criterion yet, so dependent work on those rows must wait.

## DEC-013 conditions

| Condition | How it is met | Test |
|---|---|---|
| (1) A seal mismatch is a hard error, reported alongside the others, never a warning | `seal_errors()` adds its messages to the same error list that every other check uses. Any entry makes the checker fail. | `SealTests.test_seal_mismatch_is_reported_alongside_other_errors`, `test_in_place_widening_of_an_authority_fails_on_the_seal` |
| (2) The seal is covered by the 005 git-history oracle | Round 1: `SEAL` pinned in `PinnedDigestTests`, and `GitHistoryTests` required a single adding commit for the seal and each record. Round 2 (S3D-002): the seal's genesis bytes at `ec8af24` are pinned, and every committed seal version must extend it append-only; each sealed record has a single adding commit and matches its row | Round 1: `test_seal_matches_known_good_digest`, `test_records_and_seal_have_a_single_adding_commit`. Round 2: `GenesisPinTests`, `AppendOnlySealTests`, `ReviewerScenarioTests` |

## Changed files (relative to `522a969`)

- **Delivery checker:** `tools/check_wp001_delivery.py` (findings 002, 004, 006).
- **Gate and verifier:** `tools/local_check.py` (009) and `tools/verify_local_run.py` (008, 009).
- **Traceability checker:** `src/axiomlint/traceability.py` (001, 007).
- **Schemas:**
  - `schemas/wp001-supersessions.schema.json` 0.3, with `-0.2` kept;
  - `schemas/wp001-authority-seal.schema.json`;
  - `schemas/clause-inventory.schema.json`.
- **Requirement data:**
  - `governance/requirements/requirements.json`, `traceability.json`, `baseline-history.json` and `clause-inventory.json`;
  - `governance/requirements/ambiguity-review.md`;
  - `governance/requirements/drafts/requirements-0.2-s2-reviewed.json`.
- **Supersession chain:**
  - `governance/execution/WP-001/S1/post-closure-supersessions.json` (0.3);
  - `governance/execution/WP-001/S1/authority-seal.json`.
- **Decision and approval records:**
  - `governance/approvals/APR-007-wp002-s3-scope.md`;
  - `governance/decisions/DEC-012-dev004-disposition.md`;
  - `governance/decisions/DEC-013-authority-seal-and-rollback.md` and `.json`.
- **Registers:**
  - `governance/registers/findings.json`: FIND-WP002-S2-001..010, PENDING;
  - `decisions.json`: DEC-012 and DEC-013;
  - `deviations.json`: DEV-004 APPROVED via DEC-012.
- **Tests:**
  - new `tests/test_wp_002_s3_chain.py`, `test_wp_002_s3_oracle.py`, `test_wp_002_s3_gate.py` and `test_wp_002_s3_clauses.py`;
  - updated `tests/test_wp_002_dec011.py` and `test_wp_002_traceability.py`.
- **Evidence:** `governance/evidence/wp002-s3-hp/` (README, `.gitattributes`, `prefix_repro.py`, runs).
- **This stage's records:** `governance/execution/WP-002/S3/`, `governance/findings/WP-002/closure-table.md` and `governance/STATE.md`.

These are unchanged: `governance/standards/requirements-and-baselines.md` (byte-frozen; DEC-012), `src/axiomlint/governance.py` and `tests/test_wp_001_delivery.py`.

## Acceptance criteria from the S3 role

| Criterion | S3 change | Assessment |
|---|---|---|
| WP-002-AC-01 every mandatory clause has an owner, verification method and source | Coverage is now checked per clause (001), and every mandatory row carries a clause | Independent: PENDING |
| WP-002-AC-02 duplicate IDs, orphan evidence, nonexistent packages and missing reverse links fail | Unchanged negative tests still pass. Clause-level negatives were added. Both trace directions were re-checked by `check_traceability` on HP (structural PASS). | PENDING |
| WP-002-AC-03 ambiguous requirements are flagged, not inferred | The wider wording check (007) flags them, and AMB-020..023 are opened as REQUIRED human decisions. Traceability stays INCONCLUSIVE. | PENDING |
| WP-002-AC-04 a replaced baseline keeps its prior version and decision history | The 0.2 DRAFT was updated under its recorded replacement rule. The S2-reviewed bytes are retained, and the change list is appended. | PENDING |

## Round 1 command outcomes (HP, AMD-003; guard exclusive)

| Run | Commit | briefs | WP-002 tests | gate | Note |
|---|---|---|---|---|---|
| `wp002-s3-dev1-29259aa` | `29259aa` | 0 | 1 (165: 5 F, 4 E) | 1 (443: 12 F, 4 E) | Failed only on the then-missing part-B items. Retained. |
| `wp002-s3-dev2-ec8af24` | `ec8af24` | 0 | 0 (165 OK) | 0 (443 OK, tests step 134.8 s) | Within the 300 s stop rule |
| `wp002-s3-repro1-690e190` | `690e190` | n/a | n/a | n/a | Pre-fix reproduction exited 1: 7 reproduced, 3 INCONCLUSIVE because of probe defects. Retained. |
| `wp002-s3-repro2-f119f33` | `f119f33` | n/a | n/a | n/a | Pre-fix reproduction exited 0: all 10 reproduced at `522a969` and were absent post-fix |
| clean run | final S3 commit | | | | `--require-clean` and `verify_local_run.py --check-current-source`, retained in the following evidence commit |

Raw stdout and stderr, exit codes, launcher copies and digests, environment and exclusivity are kept under each run directory, with the bytes unconverted (`.gitattributes`). The scratch directories were deleted after retrieval.

## Limitations and residual risks

- No word list for untestable wording can be complete (007).
- Clause extraction (`plan-clauses-v1`) and dispositions depend on author judgement (001).
- AMB-001..023 are open, so traceability is INCONCLUSIVE, not PASS.
- Pre-fix probes 005, 006 and 010 are static. S2's HP adversarial runs remain the primary reproduction.
- The sandbox was used only for py_compile, data-generation scripts and one ad-hoc `check_model` call. None of it is evidence (APR-006).
- DEV-003 laptop comparison and RISK-006 are unchanged by S3.

## Outstanding obligations and next-stage decision

- Round 1 was reviewed in `governance/audits/WP-002/S3-delta-review-independent.md` (commit `0acb2a0`). A separate reviewer context must now review round 2 for the final round-2 head and verify or reopen FIND-WP002-S3D-001..003.
- Human decisions are needed on AMB-001..023 before dependent work on those rows.
- S4 must not start until the delta review is clean. This author makes no S3 exit decision.
