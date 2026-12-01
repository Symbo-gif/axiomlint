# APR-008: Delegated scope decision for WP-002 S3 round 2

- **Approval ID:** `APR-008`
- **Decider:** the `/root` orchestrator context of Perplexity conversation `65871d7d-a719-4d05-90b4-eec92002e7cc`, acting under AMD-002/DEC-004
- **Independence:** separate from the WP-002 S3 author context and from the S3 delta reviewer context; not a personal review by Michael Maillet
- **Recorder:** the WP-002 S3 author context, recording the instruction as given; it did not make or alter it
- **Date:** not stated by the decider; recorded in the S3 session on 2026-12-01. No time or electronic signature is asserted
- **Status:** APPROVED (scope of S3 round 2 only)
- **Reviewed basis:** `governance/audits/WP-002/S3-delta-review-independent.md` on branch `review/WP-002-S3-delta`, commit `0acb2a0949009a722bf7089217caeb09fced048f`

## Instruction as given (verbatim)

> S3 delta review round 1: PASS-WITH-FINDINGS, branch review/WP-002-S3-delta commit 0acb2a0949009a722bf7089217caeb09fced048f (governance/audits/WP-002/S3-delta-review-independent.md). FIND-WP002-S2-001..010 can be recorded VERIFIED citing it (001/002/005/007 with notes). Merge 0acb2a0 (no rebase/force) and do S3 round 2, finding-only, for the three new findings (register them first):
> - S3D-001 (D3): NON_NORMATIVE relabel and NOT_CARRIED dispositions must cite an actual APPROVED decision register row (not an arbitrary file); put the clause inventory under baseline change control (digest + change entries like requirements).
> - S3D-002 (D4): redesign the oracle to be append-only: new sealed authorities are added by appending entries (each pinned to its single adding commit) rather than editing constants; prove with the reviewer's C12 scenario that a legitimate separate-commit authority passes and a rewrite still fails. Scope ruling for this round, recorded as DEC-014 (delegated, /root orchestrator context of conversation 65871d7d-a719-4d05-90b4-eec92002e7cc, separate from author and reviewer): changes limited to the unfrozen oracle/seal files and tests; if a frozen file must change, stop and ask.
> - S3D-003 (D4): verify_local_run fails closed for any schema version missing from MAX_TIMEOUTS, and the stop-rule seconds are recorded per manifest/schema version, not read from the current gate constant.
> HP gate (guard on), retained runs, updated closure table and S3 record, clean run + verify on the final commit, push, report.

## Related decisions

- DEC-014: the scope ruling for S3D-002 quoted above.
- DEC-015: approved by the same decider after the author asked for it during this round. It accepts the 20 NON_NORMATIVE dispositions in normative sections.

## Earlier rulings still in force

APR-006 (rulings 1-4 and 6), APR-007, DEC-010 with addendum 1, DEC-011 with addenda 1 and 2, DEC-012 and DEC-013.
Force push, rebase, pull requests and merges to `main` are not authorized.

## Not approved

S3 delta review by the author context, S3 exit, S4, readiness, closure, G0, any
standards-compliance claim, and any frozen-file edit.
