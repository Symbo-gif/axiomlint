# WP-002 S1 author delivery and handoff to independent S2

Status: AUTHOR DELIVERY COMPLETE, AWAITING INDEPENDENT S2. This is not
readiness approval, not S2, not closure and not a G0 claim. Formal S1 stays
IN_PROGRESS until a separate context records its exit decision. The author is
not independent and approved none of its own scope.

## Flag for S2 first: DEC-011 addendum 2 (supersession chain)

DEC-011 addendum 2 changed how WP-001 S1 snapshot supersessions are checked. S2 should
review it first and treat it as the highest-risk change in this stage. It edits
two frozen WP-001 S1 files, and those files hold the checker that guards the frozen snapshot itself.

- Scope is exactly three files: `src/axiomlint/governance.py` (addendum 1,
  below), `tools/check_wp001_delivery.py` and `tests/test_wp_001_delivery.py`.
  It also adds the `wp001-supersessions` schema 0.2, and the 0.1 bytes are kept
  as `schemas/wp001-supersessions-0.1.schema.json`.
- `governance/execution/WP-001/S1/post-closure-supersessions.json` is now 0.2.
  Each of the three entries has an append-only `chain`: snapshot to DEC-008
  current digest (DEC-008), then DEC-008 current digest to the present bytes
  (DEC-011). Each link binds the previous authority, the previous digest and the new digest.
  The DEC-008 record and its eight scope rows are not rewritten. The other five
  entries are unchanged.
- The checker now lists every APPROVED register decision whose `.json`
  evidence validates as a supersession authority. A scope row counts as used
  only when a link in the same path's chain uses it. It rejects a chain that is
  forged, broken, skipped, cyclic or duplicated, or that names an unlisted
  path. Tests: `tests/test_wp_002_dec011.py` `ChainTests` (synthetic DEC-901 to
  DEC-905) and `RealChainTests`, plus two new negative tests in
  `tests/test_wp_001_delivery.py`.
- Points for S2 to challenge:
  - Whether the checker can be trusted when it judges changes to itself.
  - Whether listing authorities from the register could miss an authority
    recorded somewhere else.
  - Whether a later chain could quietly widen DEC-008's scope.

## Also flagged

- DEC-011 addendum 1 is a narrow exception to APR-006 ruling 2. In
  `governance.py`, the only change is the `LOCAL_RUN_SCHEMAS` map (`"0.4":
  "local-run-0.4"`, `"0.5": "local-run"`). `GovernanceSchemaMapTests` check
  two things: that manifests at 0.2, 0.3, 0.4 and 0.5 all still validate, and
  that the file differs from its DEC-008 bytes only in that map.
- DEC-011 timeout: the gate `tests` command now has 600 s, and the other
  commands keep 120 s. Every local-run 0.5 command row records
  `timeout_seconds`. `verify_local_run.py` rejects a timeout that differs from
  the gate's own value, and a wall time over the timeout. The new stop rule is:
  a guard-exclusive tests step over 300 s means stop and report. The old 110 s
  rule (APR-006 ruling 5, DEC-010) is superseded. Item 2 (optimising
  traceability) was authorised but not used. The diagnostic run measured
  `check_traceability` at about 0.08 s, and the time is spent in older suites (README table).
- DEV-004: under APR-006 ruling 1, the baseline rules live in
  `governance/requirements/baseline-history.json`, and the frozen standards
  file is unchanged. This is a location deviation for S2 to scrutinise.
- AMB-001 to AMB-019 stay OPEN_HUMAN_DECISION, so traceability reports
  INCONCLUSIVE by design. The independent ambiguity audit is S2 work and has
  not been done.
- The crosswalk maps to standards with cited primary-source URLs. It makes
  no compliance or certification claim. SLSA v1.2 is the governing target
  (APR-006 ruling 4).

## Branch of record

`wp/WP-002-S1-rebased-9b6f0a9` is the branch of record. It was rebased onto
`9b6f0a9` (DEC-010) and later merged with main `bf5a8e2`. Force push was not
authorised, so `wp/WP-002-S1` stays untouched at `5552cd9`, and
`archive/wp002-s1-pre-rebase-5552cd9` is kept. Entry commit:
`5b820578af66f542c3468f9d68d7e228b6426c11`.

## Acceptance map

`record.json` maps the original clause and WP-002-AC-01 to AC-04 to artifacts
and tests, with every independent assessment PENDING. In short:

- AC-01: requirements and trace rows, plus `RepositoryBaselineTests`.
- AC-02: `NegativeTests` in `tests/test_wp_002_traceability.py`.
- AC-03: `InconclusiveTests` and the open AMB entries.
- AC-04: `tests/test_wp_002_baseline.py` and the retained 0.1 baseline and schema.

## HP evidence and disclosures

Raw runs are under `governance/evidence/wp002-s1-hp/runs/`, with a chronology
in that folder's README. Failed and invalid runs are kept:

- dev1: 6 failures, broke the stop rule.
- dev2: TIMEOUT under overlap.
- dev3: author typo in the commit argument (HEAD_MISMATCH), so no tests ran.
- dev4: guard-exclusive TIMEOUT at 120.019 s.

Timings taken under overlap (entry, dev2) are not performance evidence
(DEC-010 addendum 1). diag1 is diagnostic only. dev5 at `1b971d0` passed: 370
tests, with a 116.695 s tests step. The final `--require-clean` run and
`verify_local_run.py --check-current-source` are run against the S1 commit and
kept in a later evidence commit.

During entry reading, the author ran `check_wp001_delivery.py` once in the
Linux sandbox as an observation. APR-006 ruling 6 records that it is not
evidence. No other test ran outside the HP host.

## Commands

```sh
python tools/check_session_briefs.py
python tools/run_wp_tests.py WP-002
python tools/local_check.py --require-clean
python tools/verify_local_run.py artifacts/gates/RUN-ID --check-current-source
```
