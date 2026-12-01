# APR-007: Delegated scope decision for WP-002 S3

- **Approval ID:** `APR-007`
- **Decider:** the `/root` orchestrator context of Perplexity conversation `65871d7d-a719-4d05-90b4-eec92002e7cc`, acting under AMD-002/DEC-004
- **Independence:** separate from the WP-002 S3 author context and from the WP-002 S2 auditor context; not a personal review by Michael Maillet
- **Recorder:** the WP-002 S3 author context, recording the instruction as given; it did not make or alter it
- **Date:** not stated by the decider; recorded in the S3 session on 2026-12-01. No time or electronic signature is asserted
- **Status:** APPROVED (scope of S3 activation only)
- **Reviewed basis:** `governance/audits/WP-002/S2-report.md` and `governance/audits/WP-002/S2-findings.json` on branch `review/WP-002-S2`, commit `522a9692cade171c4878d61673784d5712ffb9af`

## Instruction as given (verbatim)

> You're now the WP-002 S3 (finding-only remediation) author. S2 verdict PASS-WITH-FINDINGS: branch review/WP-002-S2, commit 522a9692cade171c4878d61673784d5712ffb9af — read governance/audits/WP-002/S2-report.md and S2-findings.json in full, plus governance/session-briefs/WP-002/S3.md (your contract). Merge 522a969 into your branch of record (no rebase/force). Register FIND-WP002-S2-001..010 in findings.json, then remediate ONLY those findings (no unreported improvements):
> - 001 D2: per-clause coverage of mandatory plan clauses (not per heading); add the missing requirements; checker must detect a dropped clause.
> - 002 D2: enforce append-only for authority records — bind each authority record's digest at the time it is first used (e.g. recorded in the chain link / a sealed index) so an in-place rewrite fails.
> - 003-005, 006, 007, 008, 009, 010 per the report's recommendations. For 005, add an oracle independent of the chain checker (e.g. tests pinning expected digests via git history/known-good constants). For 008, the verifier must check against the timeout recorded in each manifest bounded by a per-schema-version maximum, not the current constant. For 009, enforce the 300 s stop rule mechanically (gate warns/fails a stop-rule breach status) with a non-tautological test.
> - DEV-004 disposition — record as delegated decision DEC-012 (by /root orchestrator context of conversation 65871d7d-a719-4d05-90b4-eec92002e7cc under AMD-002, separate from author and auditor): "DEV-004 accepted: baseline/replacement rules live in governance/requirements/baseline-history.json rather than the frozen governance/standards/requirements-and-baselines.md; the standards file gains no content in WP-002; revisit when the standards snapshot is next superseded."
> - HP only for tests (guard on), retain failed runs, distinct S3 commit, S3 record + handoff with a finding-by-finding disposition table, clean run + verify on the final S3 commit, push, message me.

## Earlier rulings still in force

APR-006 (rulings 1-4 and 6), DEC-010 with addendum 1, and DEC-011 with addenda 1 and 2.
Force push, rebase, pull requests and merges to `main` are not authorized.

## Not approved

S3 delta review by the author context, S4, readiness, closure, G0, any
standards-compliance claim, and any edit to a frozen file other than those
DEC-013 authorizes.
