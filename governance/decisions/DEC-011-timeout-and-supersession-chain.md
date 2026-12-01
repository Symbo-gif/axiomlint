# DEC-011: tests timeout, recorded timeouts and supersession chains

Status: APPROVED (delegated decision under AMD-002/DEC-004)

Decided by: the /root orchestrator context of conversation
65871d7d-a719-4d05-90b4-eec92002e7cc, which is separate from the WP-002 S1
author context.

Recorded by: the WP-002 S1 author context (/root/wp002_s1_author). This is a
transcription only. No electronic signature is claimed.

Trigger: HP dev run `wp002-s1-dev4-f1ddad3` (commit
f1ddad3307f874cb45debb5c7ce6d99c13b6de24, retained under
`governance/evidence/wp002-s1-hp/runs/`). It was the first guard-exclusive
WP-002 S1 run (`exclusive=True`, `overlap_during_run=False`), and its test step
hit the 120 s timeout at 120.019 s after 324 of 330 tests reported ok with 0
failures. That was over the 110 s stop limit, so work stopped for a ruling.

Supersedes: the stop thresholds of APR-006 ruling 5 and DEC-010 ruling 3 only.

## Ruling as given

> Ruling DEC-011 (delegated, /root orchestrator context of conversation 65871d7d-a719-4d05-90b4-eec92002e7cc, separate from S1 author; supersedes APR-006 ruling 5 and DEC-010 ruling 3 stop thresholds):
> 1. Authorized (i): one HP per-module timing run (e.g. `python -m unittest` per test module with timings, or a timing wrapper outside the gate) to locate the cost; retain it as diagnostic evidence, not gate evidence.
> 2. Authorized (ii): optimize check_traceability (and/or memoize per root+content digest within a process) provided semantics are unchanged and tests prove the cache invalidates when inputs change.
> 3. Decided (iii): the 120 s per-command test timeout was a foundation default, not a preregistered threshold. Raise the `tests` command timeout in tools/local_check.py to 600 s; the timeout value must be recorded in the run manifest/command inventory (bump schema only if needed, preserving old schema bytes per the project pattern) and verify_local_run must check it. New stop rule: if the tests step exceeds 300 s (50% of the timeout) on a guard-exclusive run, stop and report. Rationale: each future WP adds tests; a fixed 120 s cap would force test deletion or evidence-weakening. Record DEC-011 in the decisions register and RISK-006.
> Delete the stale HP run dir when the connection returns. Then continue to the S1 commit, clean run + verify, and report.

## Addendum 1: governance.py schema map (option A)

> (A) approved. Record it as a DEC-011 addendum: a narrowly scoped exception to APR-006 ruling 2 limited to the LOCAL_RUN_SCHEMAS map entries in src/axiomlint/governance.py ("0.4": "local-run-0.4", "0.5": "local-run"), with tests showing 0.2/0.3/0.4 manifests still validate and 0.5 validates. Nothing else in governance.py changes. If governance.py is a WP-001 frozen-snapshot file, add a supersession entry under the existing mechanism scoped to that single file.

## Addendum 2: supersession chains (option A1)

> (A1) approved, as a DEC-011 addendum 2. Rationale: every later package will need to change snapshot files, so a verifiable supersession chain is the general mechanism; (C) would only defer the same work while leaving closure validation wrong. Constraints: chains must be append-only (no rewriting DEC-008), each link binds previous authority + previous digest + new digest; the checker treats a scope row as used only when a later link in the same path's chain consumes it; forged/broken/skipped/cyclic/duplicate links and unenumerated paths fail; schema bump keeps old bytes. Scope limited to governance.py (LOCAL_RUN_SCHEMAS entries only), check_wp001_delivery.py, test_wp_001_delivery.py and the wp001-supersessions schema. Flag it prominently in the handoff for S2.

Addendum 2 was needed because `src/axiomlint/governance.py` is in the
WP-001 S1 snapshot and already carries a DEC-008 supersession. The 0.1
mechanism allowed one entry per path with one authority, and it required
every scope row of a loaded authority to be used. So a second supersession
could not be recorded without rewriting DEC-008.

## How it was applied

Item 1, the diagnostic timing run:
- Run `wp002-s1-diag1-921ea44` on the HP, at commit 921ea44 (same code as
  f1ddad3), with `exclusive=True` and `overlap_during_run=False`.
- The run used `hp-diag-timing.ps1` and `time_tests.py`. Both are retained.
- Result: 330 tests, 0 failures, 116.07 s in total.
- In-process `check_traceability` takes about 0.08 s per call, and
  `governance.check` about 0.2 s.
- The cost sits in the pre-existing suites:

  | Suite | Tests | Time |
  |---|---|---|
  | `test_session_briefs` | 29 | 32.4 s |
  | `test_wp_001_delivery` | 43 | 28.2 s |
  | `test_governance` | 31 | 21.3 s |
  | `test_wp_001_ratification` | 23 | 13.5 s |
  | WP-002 suites | 54 | 3.2 s |

Item 2, optimising `check_traceability`, was not used. The measurement shows
that traceability is not where the time goes, and a cache would add risk to
its semantics for under 1 s of total gain.

Item 3, the timeout:
- `tools/local_check.py` now has `COMMAND_TIMEOUTS`: governance, hygiene and
  syntax keep 120 s, and tests gets 600 s.
- Every command row records `timeout_seconds`. This needed local-run schema
  0.5, because 0.4 rows forbid extra properties. The 0.4 bytes are kept
  exactly as `schemas/local-run-0.4.schema.json`
  (sha256 `26aeb552e02df6c2b9a7ff9dbf839c3aff234fac6ee4074b8d4d7b6fb1e86eb0`).
- `tools/verify_local_run.py` handles each manifest version as follows:
  - It verifies 0.2, 0.3 and 0.4 manifests against their own pinned
    schemas.
  - For 0.5 manifests it requires each row's `timeout_seconds` to equal
    `COMMAND_TIMEOUTS`, and its `wall_seconds` not to exceed that timeout.
- The new stop rule is 300 s for the tests step on a guard-exclusive run.

Addendum 1:
- The only change in `src/axiomlint/governance.py` is the one
  `LOCAL_RUN_SCHEMAS` line.
- `tests/test_wp_002_dec011.py` validates retained 0.2, 0.3 and 0.4
  manifests and a 0.5 fixture against the mapped schemas.

Addendum 2:
- `schemas/wp001-supersessions.schema.json` is now 0.2 and adds an optional
  `chain`: oldest link first, and each link binds `authority`,
  `previous_authority`, `previous_sha256` and `new_sha256`. The 0.1 bytes are
  kept as `schemas/wp001-supersessions-0.1.schema.json`.
- `tools/check_wp001_delivery.py` validates the list against the schema of
  its version. An entry without a chain is one link from the S1 snapshot.
- A chain must start at the S1 snapshot bytes and must not break or skip a
  link. It must not repeat an authority or a digest, and it must end at the
  entry's authority and current bytes.
- Each link must be granted by its own authority's scope row, at the S1
  digest and that link's new digest.
- Every APPROVED register decision whose evidence includes a supersession
  authority record is enumerated. So a scope row that no link consumes
  fails, even if no entry cites that authority. This covers skipped links
  and paths that are not enumerated.
- `governance/decisions/DEC-008-amd003-control-changes.json` is not changed.
  The three chained files keep DEC-008 as their first link.
- The DEC-011 authority record,
  `governance/decisions/DEC-011-timeout-and-supersession-chain.json`, lists
  exactly the three snapshot files: `src/axiomlint/governance.py`,
  `tools/check_wp001_delivery.py` and `tests/test_wp_001_delivery.py`.
  The fourth file in scope, `schemas/wp001-supersessions.schema.json`, is not
  in the WP-001 S1 snapshot, so it needs no supersession entry.

## Not approved

Any change to the governance, hygiene or syntax timeouts. Any other edit to
`governance.py`. Rewriting DEC-008. Any S2, readiness, closure, G0 or
standards-compliance claim.
