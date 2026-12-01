# WP-002 S3 delta review (independent)

## Identity and scope

- Reviewer: the WP-002 S2 independent auditor context (Computer assistant,
  task path `/root/wp002_s2_auditor`), separate from the WP-002 S3 author
  context and from the `/root` orchestrator context that decided DEC-012 and
  DEC-013. Read-only for product code, registers and standards. No electronic
  signature is claimed.
- Requested by: `/root` orchestrator, 2026-12-01.
- Reviewed delta: `522a9692cade171c4878d61673784d5712ffb9af` (S2 audit commit)
  to `b28b2f2451eee317bbd09f105613adedf6c70f1a` (final S3 commit), plus the
  evidence-only commit `c5d52bc92a1d782d6d1af3fc092a85c0cc376bf1`, branch
  `wp/WP-002-S1-rebased-9b6f0a9`.
- Inputs read: `governance/session-briefs/WP-002/S3.md`,
  `governance/findings/WP-002/closure-table.md`,
  `governance/execution/WP-002/S3/*`, APR-007, DEC-012, DEC-013 (`.md` and
  `.json`), the authority seal, the supersession record, the code and test
  diffs, `clause-inventory.json`, `requirement-changes.json`,
  `requirements.json` and the S2-reviewed draft copy.
- Sandbox use: only `git`, SHA-256 and JSON reads (AGENTS.md). Nothing from
  AxiomLint was imported or executed in the sandbox. All execution was on the
  HP host.
- File name: the brief names this file `S3-delta-review.md`; `/root` asked for
  `S3-delta-review-independent.md`, following the WP-001 precedent. This file
  uses `/root`'s name.

## Verdict

**PASS-WITH-FINDINGS.** All ten S2 findings are fixed. Every adversarial case
that failed in S2 now gives the intended result on the HP. Seven findings are
VERIFIED and three are VERIFIED-WITH-NOTES. The delta adds three new findings:
one D3 (the clause-coverage check can be bypassed without a decision record)
and two D4. None is D1 or D2. I found no unreported change or scope creep in
product code. This review approves nothing and does not close WP-002.

## HP reproduction at b28b2f2

Raw outputs are in `governance/evidence/wp002-s3-delta-hp/` (README has the
chronology and digests). Host: Python 3.14.0, Git 2.51.2.windows.1, Windows
10.0.26300.10075. The guard reported `exclusive=True` and no overlap.

| Step | Result |
|---|---|
| `check_session_briefs.py` | exit 0 |
| `run_wp_tests.py WP-002` | exit 0, 165 tests OK |
| `local_check.py --require-clean` | exit 0, ACCEPTANCE_CANDIDATE PASS, 443 tests, tests step 140.675 s (under the 300 s stop rule), commit `b28b2f2`, dirty False, source tree `c38de446b495822e0d4f7ec85de8202e7839a2a5748b6fad4c0e82d4b4dcdc29` (same as the author's clean run `wp002-s3-clean1-b28b2f2`), manifest SHA-256 `8f2d8a938e610749691ef2a0ba40d5d8605260093395099758304490656adb98` |
| `verify_local_run.py <run> --check-current-source` | exit 0, `LOCAL_EVIDENCE=PASS; not independent approval` |
| Adversarial harness v3 (`b63241a5…2594`) | exit 0, 45 cases, 116 s |

## Per-finding verdicts

"Can be VERIFIED" means the fix can be marked VERIFIED in the closure table.
For VERIFIED-WITH-NOTES, the notes are residual risks that do not block that
status, or they are carried as new findings.

| Finding | S2 sev | Verdict | HP evidence (b28b2f2) |
|---|---|---|---|
| FIND-WP002-S2-001 clause-level coverage gaps | D2 | VERIFIED-WITH-NOTES (new D3 FIND-WP002-S3D-001) | There is a 387-clause inventory (322 CARRIED, 65 NON_NORMATIVE, 0 NOT_CARRIED) that must equal `plan_clauses()` of the pinned plan exactly. K01: dropping CL-100 (syscall) is detected. All the clauses S2 found dropped are now CARRIED by rows that state them (sample below). Notes: K02 and K05 bypass the check without any decision (S3D-001). K03 shows that whether a requirement really carries a clause is reviewer judgement. |
| FIND-WP002-S2-002 DEC-008 in-place rewrite passes | D2 | VERIFIED-WITH-NOTES | C03: an in-place rewrite is now a hard error ("bytes differ from the seal"). C03d: that error is reported alongside the other errors (condition 1). C03b: rewriting the record and the seal together still passes the checker, but the oracle fails 4 tests (pinned and history). C03c: rewriting the record, the seal and the oracle constants together is caught only by the oracle's Git-history test (condition 2). Notes: history rewriting or force-push before review, and shallow clones (where `git log` cannot see the earlier commits), are outside what the oracle can detect. H01: without `.git` the oracle errors, so it fails closed. |
| FIND-WP002-S2-003 vacuous narrowness test | D3 | VERIFIED | C04 (map line extended) and C04b (an edit elsewhere in `governance.py`), each with DEC-011 and the seal rewritten in place: the checker passes, as expected, but `GovernancePyNarrownessTests` fails (failures=1, errors=1 / failures=1) and the oracle's pinned tests fail (5). The new test rebuilds the DEC-008 bytes and compares digests, so it is not vacuous. |
| FIND-WP002-S2-004 fail-open on malformed authority | D3 | VERIFIED | C06: a schema-invalid record that has `superseded_files` gives "authority invalid". C06b: unparseable approved JSON evidence gives "unreadable approved evidence". C08: a skip behind a malformed intermediate record is now caught. C06c (key renamed to `superseded_file`) is still treated as not being an authority, but it authorizes nothing, so it is harmless. |
| FIND-WP002-S2-005 checker judges itself | D3 | VERIFIED-WITH-NOTES | C05: with the checker neutered, the checker passes, but the independent oracle fails (pinned checker digest), and so do 52 of 245 WP-001/002 tests. The oracle does not import the checker. Note: the oracle file is itself unfrozen and unpinned, and its own docstring says so. A coordinated edit of the checker, the chain, the seal and the oracle is caught only by Git history (C03c pattern) and by review. |
| FIND-WP002-S2-006 rollback unrepresentable | D3 | VERIFIED | C01: a rollback link to the DEC-008 bytes, with its own sealed authority, passes. C02: a rollback to the S1 bytes with the entry kept passes. C01b: the same restore without the flag is still a cycle. C02c: the flag on a digest never seen before fails. C02b: deleting the entry still fails. |
| FIND-WP002-S2-007 vague lexicon misses words | D3 | VERIFIED-WITH-NOTES | A01 (safe, rigorous, complete, calibrated), A02 (appropriately, acceptably), A03 (acceptance text only) and A05 (`safely` in verification text) now give untestable errors. A06: the defined phrase "safe runner" is exempt, as designed. AMB-020 to AMB-023 are open, and REQ-FUNC-001, SAFE-003, GOV-012 and BENCH-016 are `human_decision: REQUIRED`. Note: A07 (clear, intuitive, human-readable, well-justified) passes. This residual is acknowledged in the ambiguity review and is assigned to REQ-TRACE-008's independent audit. |
| FIND-WP002-S2-008 verifier uses the current constant | D3 | VERIFIED (see D4 FIND-WP002-S3D-003) | T03: when a future gate raises the timeout to 900 s, the retained 0.5 run still verifies. T04: if the constant and the manifest both say 100000 s, verification fails against the per-schema maximum (600 s). T01 (601 s) fails. T05 (a lower recorded timeout) passes. |
| FIND-WP002-S2-009 stop rule unenforced | D4 | VERIFIED | T02 (450 s) and T02b (300.5 s) give `STOP_RULE_EXCEEDED` in the verifier. T02c (exactly 300 s) passes. The gate fails on a breach with a marker (`stop_rule_breaches`, author gate tests ran inside the clean run's 443). The former tautological test was removed. |
| FIND-WP002-S2-010 REQ-FUNC-006 closed list | D4 | VERIFIED | REQ-FUNC-006 now says "at least one reason from the abstention-reason registry, which initially contains …; further reasons are added only by a recorded decision". Its acceptance text adds registry-membership and decision-record checks. This is faithful to the plan's "such as". |

## New findings

### FIND-WP002-S3D-001 (D3): clause coverage can be bypassed without a decision

`_check_clauses` lets a normative section hold `NON_NORMATIVE` clauses, and the
only condition is a non-empty reason. `NOT_CARRIED` needs a `decision_ref`
that is any existing file. The inventory is not under baseline change control.

- K02: relabelling the normative syscall clause CL-100 as `NON_NORMATIVE` with
  reason "background" gives 0 errors and the same INCONCLUSIVE result as the
  control.
- K05: `NOT_CARRIED` with `decision_ref: README.md` gives 0 errors.

So a mandatory plan clause can still be dropped silently. This is the S2-001
failure mode, moved from "missing row" to "relabelled row".

Current state: no instance. There are 0 NOT_CARRIED rows. I read all 20
NON_NORMATIVE rows in normative sections: they are table headers, list
lead-ins, citations and rationale (CL-001, 020, 021, 031, 032, 046, 056, 063,
064, 089, 092, 099, 106, 110, 113, 128, 170, 187, 192, 270), and I agree with
each one.

Recommendation:
- Require `decision_ref` to resolve to an APPROVED register decision that names
  the clause.
- Allow NON_NORMATIVE inside a normative section only for an enumerated reason
  class (header, lead-in, citation, rationale), or flag such rows for the
  independent ambiguity audit.
- Pin the inventory digest in `baseline-history.json`.

### FIND-WP002-S3D-002 (D4): the seal cannot be extended without editing the oracle

The oracle pins `SEAL_SHA256` and the exact record set, and it requires the
seal to have exactly one commit. C12: a legitimate new sealed authority (the C01
rollback, committed separately) passes the checker but fails 5 oracle tests.
So every future supersession must edit the oracle's constants and replace its
single-commit rule. That is the weakest moment for this control, and it falls
inside a later author's own change.

Recommendation: before the next supersession, replace "one commit" with an
append-only rule. Each later seal version must keep every earlier row
byte-identical and only add rows, and each authority record keeps its own
single adding commit. Make that change through the decision that adds the
authority, with a delta review.

### FIND-WP002-S3D-003 (D4): verifier timeout and stop checks are conditional on a table entry

This is static; it was not executed. In `verify_local_run.py` the timeout
maximum and the stop-rule checks sit under `if version in MAX_TIMEOUTS`. A
future schema version added to `SCHEMAS` but not to `MAX_TIMEOUTS` would verify
with no timeout or stop-rule check at all (fail-open). `STOP_RULE_SECONDS` is
also still imported from the current gate. A later change to the stop rule
would therefore re-judge retained runs, which is the S2-008 pattern for the stop
rule.

Recommendation: make an unknown version a hard error (or assert that the
`SCHEMAS` and `MAX_TIMEOUTS` keys are equal in a test), and key the stop rule by
schema version as well.

## Requirement changes (sample)

- The draft copy `governance/requirements/drafts/requirements-0.2-s2-reviewed.json`
  is byte-identical to `requirements.json` at `522a969` (`cb7e7ca6…b209`). I
  recomputed the diff independently: 61 added, 50 modified, 0 retired. This
  equals `requirement-changes.json` row for row.
- Modified (all 50 checked by field): 38 `source_sections` and 34 `source`
  updates (citation only), 12 statements, 10 acceptance texts, 4
  `human_decision` changes to REQUIRED (the S2-007 rows), 1 title and 1
  verification text (both REQ-FUNC-006). I read all 12 statement changes
  (REQ-BENCH-009, -013, -015, EVID-013, FUNC-006, -017, GOV-010, -015,
  SAFE-002, -006, SEC-005, SEM-006). Each one only adds plan wording that S2
  found missing. None weakens an obligation.
- Added (12 of 61, seeded random sample, plus the S2 dropped clauses): REQ-GATE-000,
  -001, -003, -005, -006, ROLLBACK-033, -034, TRACE-008, CLAIM-011, ENV-004,
  FUNC-018 and GOV-019 each restate their carrying clause faithfully.
  The S2 dropped clauses are now carried:
  - syscall policy: CL-100 by REQ-SAFE-002;
  - signal handling: CL-144 by REQ-SAFE-006;
  - plan lines 630-637: CL-297/298/300/303 by REQ-BENCH-021/023/024/025 and REQ-EVID-022;
  - gates G0-G8: REQ-GATE-000 to -008;
  - "retain rejected drafts": REQ-ROLLBACK-002 (and the drafts copy);
  - walkthroughs and offline documentation: REQ-FUNC-018 and REQ-PRIV-005;
  - package rollbacks: REQ-ROLLBACK-0NN.
- 60 of the added rows are DRAFT. REQ-GOV-017 is IMPLEMENTED; it is backed by
  `test_declarations_reproduce_their_plan_section_verbatim`, which ran in the
  clean run.
- Notes, no finding:
  - REQ-BENCH-023 adds "latency" to plan line 630's budgets. This is consistent with plan line 605.
  - REQ-FUNC-018 says "for the CLI", where WP-035's plan text is not limited to the CLI. Worth a look when WP-035 is declared.
  - CL-144's "output caps" and "environment allowlist" are carried only through REQ-SAFE-005 (excessive output test), REQ-SAFE-002 (sanitized environment) and the verbatim declaration rule (REQ-GOV-017).

## Scope and unreported changes

- Product code changed only in `src/axiomlint/traceability.py`,
  `tools/check_wp001_delivery.py`, `tools/local_check.py` and
  `tools/verify_local_run.py`. Each change maps to a finding.
  - `src/axiomlint/governance.py`, `tests/test_wp_001_delivery.py`, the
    standards, DEC-008 and DEC-011 have no commits in `522a969..b28b2f2`.
  - The checker is at `e417632d…a7ae`, the third-link digest that DEC-013
    approved, and it was not changed after `29259aa`.
- Schemas:
  - `wp001-supersessions-0.2.schema.json` is byte-identical to the 0.2 schema at `522a969` (`3ccfb158…a45d`).
  - 0.3 only adds the optional `rollback` boolean.
  - The new seal and clause-inventory schemas are as DEC-013 and APR-007 describe.
- Supersession record:
  - The third link (DEC-011 `82da82a7…` to DEC-013 `e417632d…`) is appended.
  - The first two links are unchanged.
  - DEC-013's `superseded_files` lists only the checker.
- Seal (first-use binding by the author context, flagged by `/root`): checked
  independently against Git history.
  - DEC-008: `dbf98f72…` (3830 B), single commit `bd62901`.
  - DEC-011: `fce03c93…` (2694 B), single commit `1b971d0`.
  - DEC-013: `a93419df…` (2509 B), single commit `ec8af24`.
  - Seal: `ba488ae8…` (1093 B), single commit `ec8af24`.

  All match. DEC-013's JSON reproduces the approval conditions, and its
  transcription role is disclosed.
- Registers:
  - Findings are registered.
  - DEV-004 is APPROVED by DEC-012. That is a delegated `/root` decision; I do not review its merits here.
  - The evidence register gains the S3 runs.
- `c5d52bc` adds only the retained clean run, the README row and one evidence
  register row.
- Process observations:
  - `29259aa` (part A) committed the checker change before the DEC-013 JSON
    and the seal existed. That tree fails its own gate. The author disclosed
    this and kept the failed run. The decision `.md` was already APPROVED in
    that commit.
  - The S3 handoff calls these "author tests, not an independent review". That
    is correct.

## Limitations

- This is one Windows host, and the run is not a supported-platform claim
  (DEFER-006).
- Harness defects are recorded in the evidence README:
  - T00 ran `--check-current-source` without `.git`. It is covered by the
    clean run's own verify step.
  - T06 was not reachable at `b28b2f2`.
- The 61/50 requirement review is a sample with full field-level counts. It is
  not a line-by-line re-derivation of all 387 clauses.
- The oracle residual risks are inherent to an unsigned local repository:
  history rewriting, shallow clones, and a coordinated edit that includes the
  oracle.
- No approval, closure, readiness, G0 or standards-compliance claim is made.
