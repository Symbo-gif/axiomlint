# WP-002 S3 round-2 delta review (independent)

## Identity and scope

- Reviewer: the WP-002 S2 independent auditor context (Computer assistant,
  task path `/root/wp002_s2_auditor`), the same context that wrote the round-1
  delta review `governance/audits/WP-002/S3-delta-review-independent.md`
  (`0acb2a0`). Separate from the WP-002 S3 author context and from the `/root`
  orchestrator context that decided APR-008, DEC-014 and DEC-015. Read-only for
  product code, registers and standards. No electronic signature is claimed.
- Requested by: `/root` orchestrator, 2026-12-01 (round-2 delta review request).
- Reviewed delta: `0acb2a0949009a722bf7089217caeb09fced048f` (round-1 delta
  review) to `ecf2d3df39163fc6f87a36fb6ad0c50b366b987d`, branch
  `wp/WP-002-S1-rebased-9b6f0a9`: `5ba3e7d` (remediation), `0ad204d` (dev run,
  `prefix_repro_round2.py`), `71e1a7315aaa79bc0defb725eeb8d7e0c8e25b71` (final
  round-2 commit: repro run, closure table, record, handoff) and `ecf2d3d`
  (retains the author's clean run `wp002-s3r2-clean1-71e1a73`, evidence only).
- Scope: FIND-WP002-S3D-001..003 only, against APR-008, DEC-014 and DEC-015.
  Everything verified in round 1 was not re-reviewed beyond the regression cases
  listed below.
- Sandbox use: only `git`, SHA-256 and JSON reads (AGENTS.md). Nothing from
  AxiomLint was imported or executed in the sandbox. All execution was on the
  HP host.

## Verdict

PASS. All three round-1 findings are fixed as described in the closure table
and reproduce as fixed on the HP: FIND-WP002-S3D-001 VERIFIED-WITH-NOTES,
FIND-WP002-S3D-002 VERIFIED-WITH-NOTES, FIND-WP002-S3D-003 VERIFIED. No new
finding. No WP-001 S1 frozen file changed and the changes stay inside APR-008
and DEC-014. From this review's side nothing blocks S3 exit: no D1 or D2 is
open and no S3D finding is open. S3 exit itself remains a decision for the
approver; this review does not approve it.

## HP reproduction at 71e1a73

Raw logs: `governance/evidence/wp002-s3-delta2-hp/` (README has the
chronology, digests and harness defects).

| Check | Result |
|---|---|
| Host exclusivity | quiet before start; `exclusive=True` for both runs; `overlap_during_run=False` for the gate run |
| Clone | fresh `git -c http.sslBackend=openssl clone`, detached at `71e1a7315aaa79bc0defb725eeb8d7e0c8e25b71` (`head.txt`) |
| Session briefs | rc 0: 36 packages, 144 briefs, S1-S4, 1103-1213 words |
| WP-002 suite (`run_wp_tests.py WP-002`) | rc 0: 196 discovered, 196 executed, 0 skipped, OK |
| `local_check.py --require-clean` | rc 0: ACCEPTANCE_CANDIDATE PASS, 474 tests OK, tests step 160.271 s (under the 300 s DEC-011 stop rule), governance/hygiene/syntax PASS, `dirty=False`, `source_unchanged=True` |
| Source tree digest | `e03836b525d1cc1d491e73d3604052108f41c074be15cb3a5e12d4e804754c08`, equal to the author's retained run `wp002-s3r2-clean1-71e1a73` (manifest `2d936666…567a`, tests 159.577 s) |
| `verify_local_run.py --check-current-source` | rc 0, `LOCAL_EVIDENCE=PASS`; manifest `edc02af8b0b278c10c73c16fc0614ffeacef44f0fd0b477207c617db53fcedef` |
| Adversarial harness v4 | rc 0, 47 cases, 158.7 s; every case matched its prediction (table below) |

## Per-finding verdicts

### FIND-WP002-S3D-001 (D3): VERIFIED-WITH-NOTES

Change: `src/axiomlint/traceability.py` now requires a NOT_CARRIED clause, or a
NON_NORMATIVE clause in a normative section, to cite a `DEC-NNN` that is
exactly one APPROVED register row, one of whose evidence files names the clause
ID (whole-ID match) together with the SHA-256 of a recorded clause-inventory
baseline. The inventory is under baseline change control
(`clause-inventory-history.json`, labelled `clause-change-control:`).

HP cases (traceability errors from `axiomlint governance check`):

| Case | Mutation | Predicted | Observed |
|---|---|---|---|
| K00 | none | 0 errors | 0 errors |
| K02 | round-1 K02: CL-100 relabelled NON_NORMATIVE, no decision, no history | coverage and change-control errors | rc 1: "needs an APPROVED decision register ID"; 2 `clause-change-control` errors |
| K02b | relabel citing DEC-015, history recorded correctly (0.2 stored, 0.3 current, MODIFIED entry) | coverage error only | rc 1: DEC-015 "does not name CL-100 together with the digest…"; 0 change-control errors |
| K02c | relabel citing DEC-013 (APPROVED, unrelated) | coverage error only | rc 1, same message for DEC-013 |
| K02e | relabel citing the DEC-015 file path | coverage error | rc 1: "needs an APPROVED decision register ID … not 'governance/decisions/DEC-015-non-normative-clauses.md'" |
| K02f | new PENDING row naming CL-100 and `18cb8133…` | coverage error | rc 1: "not exactly one APPROVED decision register row" |
| K02g | APPROVED row naming CL-1000, CL-10 and xCL-100 only | coverage error | rc 1 (boundary match holds) |
| K02h | APPROVED row naming CL-100 with an unrecorded digest | coverage error | rc 1 |
| K02d | APPROVED row naming CL-100 and `18cb8133…`, history recorded | PASS (designed path) | rc 0, 0 errors |
| K05 | round-1 K05: NOT_CARRIED citing README.md | coverage error | rc 1: "needs an APPROVED decision register ID … not 'README.md'" plus 2 change-control errors |
| K05b | NOT_CARRIED citing DEC-015, history recorded | coverage error only | rc 1 |
| K06 | reason of DEC-015 row CL-001 edited, no history | change-control error | rc 1: digest differs; "MODIFIED CL-001 does not bind prior and current row digests" |
| K06b | same edit, recorded, transition `decision_refs` = README.md | PASS (note) | rc 0 |
| K06c | `decision_ref` removed from CL-001, unrecorded | both | rc 1: coverage plus 2 change-control errors |
| K08 | stored 0.1 baseline bytes tampered | change-control error | rc 1: "prior baseline 0.1 bytes differ from its recorded digest" |
| K09 | `18cb8133…` removed from the DEC-015 evidence file | DEC-015 rows fail | rc 1, DEC-015 coverage errors (see harness defect: count not captured) |

DEC-015 binding, checked by JSON and text reads in the sandbox:

- `clause-inventory.json` at `ecf2d3d` is `18cb81335c57a52d1d4eec282f96f3130adad0b5fe0bc24145b4dfb645e00f31`
  (146788 B), the current DRAFT baseline 0.2. The stored baseline 0.1
  (`baselines/clause-inventory-0.1.json`, `56694f9b…b355`, 146648 B) is
  byte-identical to the inventory at `0acb2a0`.
- The 0.1 to 0.2 transition has exactly 20 MODIFIED entries, each binding the
  prior and current row digests. Diffing the two inventories shows the only
  change is `decision_ref: "DEC-015"` on exactly CL-001, 020, 021, 031, 032,
  046, 056, 063, 064, 089, 092, 099, 106, 110, 113, 128, 170, 187, 192, 270;
  header, order, dispositions, reasons and text are unchanged. These are the 20
  NON_NORMATIVE clauses in normative sections that round 1 read.
- The DEC-015 register row is APPROVED with one evidence file,
  `governance/decisions/DEC-015-non-normative-clauses.md`, which names all 20
  IDs and the `18cb8133…` digest. Among all APPROVED rows' evidence files, only
  that file names clause IDs together with a recorded inventory digest, so no
  other decision can currently authorize an uncarried clause.

Notes (not findings):

1. Legitimacy of a new decision is outside the checker (K02d): a new APPROVED
   register row whose evidence names the clause and a recorded digest passes.
   This is the intended design and matches DEC-015's residual risk; it rests on
   decision-register review.
2. Transition and baseline `decision_refs` only need to be existing files
   (K06b, README.md accepted). This is the same rule as the requirement
   register's change control and was already accepted there; the per-clause
   decision check above is the real gate for dispositions.
3. The digest condition accepts any recorded baseline digest, so DEC-015 stays
   valid for its 20 clauses after later inventory versions. That matches its
   wording ("bound to clause inventory digest") as a point-in-time binding,
   not a requirement that the current inventory equal `18cb8133…`.

### FIND-WP002-S3D-002 (D4): VERIFIED-WITH-NOTES

Change: `tests/test_wp_002_s3_oracle.py` is now append-only from pinned
genesis constants (seal `ba488ae8…`/1093 B first committed in `ec8af24`;
DEC-008, DEC-011, DEC-013 with digest, size and single adding commit; each
chain's genesis links). It reads the seal's Git history, requires every
committed version to keep earlier rows unchanged and in order, the working tree
to equal the last committed version, each sealed record to have exactly one
adding commit whose bytes equal its row, and each new row to first appear in the
commit that adds its record. Chains must extend genesis with sealed authorities
and end at the file bytes.

HP cases (each in a Git-enabled copy with the mutation committed; "oracle" is
`GenesisPinTests`, `AppendOnlySealTests` and `ChainTests`; "checker" is
`tools/check_wp001_delivery.py`):

| Case | Mutation | Predicted | Observed |
|---|---|---|---|
| O00 | none; whole oracle file incl. the author's `ReviewerScenarioTests` | PASS | oracle OK, checker rc 0 |
| C12 | round-1 C12: new sealed rollback authority DEC-912 (record, register row, seal row, chain link) in one later commit | checker PASS, oracle PASS | checker rc 0, oracle OK, no oracle edit |
| C12s | same, record in one commit and seal row in the next | oracle FAIL | 1 failure: `test_sealed_records_have_a_single_adding_commit` |
| C12r | C12, then the new authority and its seal row rewritten in a later commit | checker PASS, oracle FAIL | checker rc 0; 2 failures (append-only, single adding commit) |
| C12d | C12, then the authority deleted and re-added with new bytes | oracle FAIL | 2 failures |
| C12u | C12 left uncommitted | oracle FAIL | 2 failures |
| C13 | seal rows reordered, committed | oracle FAIL | 2 failures |
| C13b | seal header `decision` changed, committed | oracle FAIL | 2 failures; the checker also fails (`$.decision: wrong constant`) |
| C03 | round-1 regression: DEC-008 rewritten in place | checker FAIL | rc 1: "record bytes differ from the seal (rewritten in place)" |
| C03b | DEC-008 and its seal row rewritten together, committed | checker PASS, oracle FAIL | checker rc 0; 3 oracle failures |
| C03c | C03b plus the oracle's genesis constants forged to match, committed | checker PASS, oracle FAIL | checker rc 0; 3 oracle failures (Git history: second commit of DEC-008, seal not append-only) |
| C03f | C03b plus `oracle_problems` neutered to `return []` | oracle FAIL | 3 failures (class tests call the part functions directly) |
| C05 | checker neutered (`compare_snapshot` returns `[]`), committed, no chain link | checker PASS, oracle FAIL | checker rc 0; oracle: "tools/check_wp001_delivery.py: file bytes differ from the end of its chain" |
| C05b | C05 plus a new sealed authority DEC-919 approving the neutered digest, one commit | checker PASS, oracle PASS (residual) | checker rc 0, oracle OK; side probe: WP-001/WP-002 test files 276 run, 51 failures (`test_wp_002_s3_chain.SealTests` and others) |
| H01 | oracle in a tree without `.git` | fail closed | rc 1, 4 errors (`git log` exit 128) |
| H02 | oracle in a `--depth 1` clone | fail closed | rc 1, 4 failures (first seal version is `71e1a73`, not `ec8af24`) |

Notes (not findings):

1. Residual trade-off of the redesign, recorded by the author: a well-formed
   new authority added in one commit passes the oracle and the checker with no
   oracle edit, including one that re-approves a neutered checker (C05b).
   Whether such an authority is legitimate is a decision-register and review
   question. C05b also shows a second layer: the WP-002 behavioural tests of
   the checker fail (51 failures), so the gate's tests step would not pass
   unless those tests were changed too, which this delta review would see.
2. History rewriting, force push and shallow clones remain outside what the
   oracle can judge; H01 and H02 show it fails closed rather than passing when
   history is missing.
3. The oracle walks `git log --topo-order`; a merge that brings the seal in on
   two paths could give a false failure, never a false pass. No merge touches
   the seal today.

### FIND-WP002-S3D-003 (D4): VERIFIED

Change: `tools/verify_local_run.py` gives `MAX_TIMEOUTS` and the new
`STOP_RULES` an explicit entry for every `SCHEMAS` version (0.2-0.4: none and
`{}`; 0.5: DEC-011 maximums and tests 300 s). A version missing from either
table, or a command missing from its maximums, is a hard error; the verifier no
longer imports `STOP_RULE_SECONDS` from the gate.

| Case | Mutation | Predicted | Observed |
|---|---|---|---|
| V00 | this review's clean run, `--check-current-source`, in the clone | PASS | rc 0 |
| V00b | same run, Git-less copy | PASS | rc 0 |
| V01 | verifier copy with 0.5 removed from `MAX_TIMEOUTS` | fail closed | rc 1: "No recorded timeout maximum or stop rule for schema version '0.5'" |
| V02 | 0.5 removed from `STOP_RULES` | fail closed | rc 1, same message |
| V03 | `hygiene` removed from the 0.5 maximums | fail closed | rc 1: "hygiene: no recorded timeout maximum for schema 0.5" |
| V04 | round-1 probe 003a: SCHEMAS-only version 0.6, resealed 0.6 run | fail closed | rc 1: "… for schema version '0.6'" |
| V05 | round-1 probe 003b: gate stop rule raised to 1000 s, resealed 450 s run | FAIL | rc 1: `STOP_RULE_EXCEEDED` 450.0 s over 300 s |
| V06 | gate stop rule lowered to 100 s, unmodified run | PASS (not re-judged) | rc 0 |
| V07 | verifier 0.5 stop rule lowered to 100 s, unmodified run | FAIL | rc 1: 160.27 s over the 100 s stop rule (the bound is the verifier's table) |
| T01, T02, T02c, T03, T04, T05 | round-1 regressions (601 s timeout; 450 s wall; 300 s wall; gate 900 s; gate and manifest 100000 s; 120 s / 100 s) | FAIL, FAIL, PASS, PASS, FAIL, PASS | as predicted |

## Frozen files and scope

- None of the 36 files in `governance/execution/WP-001/S1/artifacts.json`
  changed in `0acb2a0..ecf2d3d`. The authority seal, the supersession record
  and `tools/check_wp001_delivery.py` are unchanged.
- Non-evidence files changed (19): `governance/STATE.md`, APR-008, DEC-014,
  DEC-015, the S3 handoff and record, the closure table, the decisions,
  evidence and findings registers, the clause inventory, its history, its
  stored 0.1 baseline and history schema, `src/axiomlint/traceability.py`,
  `tools/verify_local_run.py`, and `tests/test_wp_002_s3_clauses.py`,
  `test_wp_002_s3_gate.py`, `test_wp_002_s3_oracle.py`. The other 68 changed
  files are retained HP evidence under `governance/evidence/`.
- DEC-014 limits S3D-002 to the unfrozen oracle and seal files and tests: the
  only S3D-002 change is `tests/test_wp_002_s3_oracle.py`; the seal is not
  touched. `traceability.py` (S3D-001) and `verify_local_run.py` (S3D-003) are
  unfrozen WP-002 product files covered by APR-008's S3D-001 and S3D-003 items,
  not by DEC-014. No scope creep found.
- The register additions are DEC-014 and DEC-015 (both APPROVED, delegated
  under AMD-002 by the `/root` context) plus the matching evidence and findings
  updates. The S3D findings are marked FIXED by the author with verification
  PENDING this review.

## Limitations

- The author's retained run `wp002-s3r2-clean1-71e1a73` was compared by JSON
  read (same commit and source tree digest, both PASS); it was not re-verified
  on the HP because it is committed after the reviewed commit (harness T06 did
  not run).
- K09's error count was cut off by the harness output limit (README).
- The harness exercises the cases above; it does not prove the absence of other
  bypasses. Semantic correctness of the 20 DEC-015 dispositions was judged in
  round 1 and is not re-judged here.
- HP results are local, unsigned engineering evidence on an AMD-003 host, not
  platform certification.
