# DEC-010: governance test copy scope and stop-rule amendment

Status: APPROVED (delegated decision under AMD-002/DEC-004)

Decided by: the /root orchestrator context of conversation
65871d7d-a719-4d05-90b4-eec92002e7cc, which is separate from the WP-002 S1
author context.

Recorded by: the WP-002 S1 author context (/root/wp002_s1_author). This is a
transcription only. No electronic signature is claimed.

Trigger: HP dev run `wp002-s1-dev1-8076a6e` (commit 8076a6e, retained under
`governance/evidence/wp002-s1-hp/runs/`). Its test step took 110.212 s, over the
110 s stop limit of APR-006 ruling 5, and 6 `tests/test_governance.py` tests
failed.

## Ruling as given

> Ruling (record as DEC-010, delegated decision under AMD-002/DEC-004 by the /root orchestrator context of conversation 65871d7d-a719-4d05-90b4-eec92002e7cc, separate from the S1 author; it amends APR-006 ruling 5 only as stated):
> 1. Do NOT change DEV-004's severity to satisfy a test; severities must reflect reality. The defect is the test: tests/test_governance.py must locate the D2 deviation it mutates by ID/severity, not rows[-1].
> 2. Approved option (b): test_governance's repository copy may exclude governance/evidence/**/runs/ and artifacts/ (bulk raw logs not needed for those governance assertions); add a test proving the exclusion doesn't hide a governance check input. If test_governance.py is in the WP-001 frozen snapshot, record its supersession under DEC-010 with S1/current digests, scope limited to exactly that one file, using the supersession_scope mechanism now on gov/amd-003-hp-host head 9b6f0a9 (rebase your branch onto 9b6f0a9 first; it's under delta review).
> 3. Timeout stays 120 s; stop rule remains, now at 110 s measured after these fixes. Options (a), (c) rejected for now. If the margin is still thin after (b), stop and report again with measurements.
> 4. Retain the failed run as you did. Then continue: fix, re-run on HP, finish record/handoff/STATE, final clean run + verify.

## How it was applied

- DEV-004 keeps severity D3.
- `tests/test_governance.py` now finds the deviation it mutates by ID
  (`DEV-003`) and asserts that it is D2.
- The test copy leaves out `artifacts/` (already excluded by name) and every
  file under `governance/evidence/**/runs/`. The exception is any file named by
  a governance or config JSON record, because `governance.check` checks that
  those references exist.
  - A new test records every file that `governance.check` opens on the real
    repository, using a Python audit hook, and asserts that none of them is
    excluded.
  - A second test asserts that the exclusion really drops unreferenced run
    logs.
- `tests/test_governance.py` is not listed in
  `governance/execution/WP-001/S1/artifacts.json`, so no supersession entry
  is needed. None is recorded under this decision.
- The branch was rebased onto 9b6f0a9. The pre-rebase head 5552cd9 is kept
  reachable as `archive/wp002-s1-pre-rebase-5552cd9`, so the commit behind
  the retained failed run (8076a6e) still exists.

## Not approved

Any change to the 120 s timeout. Options (a) and (c). Any S2, readiness,
closure or G0 claim.
