# DEC-013: authority-record seal, fail-closed authority loading and rollback links

Status: APPROVED (delegated decision under AMD-002/DEC-004), with two conditions

Decided by: the /root orchestrator context of conversation
65871d7d-a719-4d05-90b4-eec92002e7cc, which is separate from the WP-002 S3
author context and from the WP-002 S2 auditor context.

Recorded by: the WP-002 S3 author context. This is a transcription only. No
electronic signature is claimed. Date: recorded 2026-12-01; the decider gave
no date.

Trigger: WP-002 S2 findings FIND-WP002-S2-002, -004, -005 and -006
(`governance/audits/WP-002/S2-findings.json`, commit
522a9692cade171c4878d61673784d5712ffb9af). Fixing them needs a change to
`tools/check_wp001_delivery.py`, a WP-001 S1 snapshot file, so a third
supersession link is required.

## Request as approved

The S3 author asked for, and the decider approved "as stated":

- Scope: only `tools/check_wp001_delivery.py`, added as a third append-only
  link (DEC-011 then DEC-013) in
  `governance/execution/WP-001/S1/post-closure-supersessions.json`. DEC-008
  and DEC-011 are not rewritten.
- (a) FIND-002: every authority record's bytes must match a new sealed index,
  `governance/execution/WP-001/S1/authority-seal.json` (SHA-256 and bytes,
  bound at first use). A mismatch is reported, and scope still loads so other
  errors are not masked.
- (b) FIND-004: an APPROVED decision's `.json` evidence that has
  `superseded_files`, or that cannot be parsed, but fails the authority schema
  now fails closed.
- (c) FIND-006: a link with `"rollback": true`, granted by its own distinct
  approved authority, may restore an earlier digest, including the S1 bytes;
  then the entry may stay for an unchanged file. Cycle and no-op detection stay
  for links without the flag.
- Schema: the supersessions schema goes to 0.3 (optional link field
  `rollback`); the 0.2 bytes are kept as
  `schemas/wp001-supersessions-0.2.schema.json`.
- Untouched: `tests/test_wp_001_delivery.py` and `src/axiomlint/governance.py`.
  If an existing test breaks, stop and ask.
- New, unfrozen files: the seal and its schema, and tests
  `tests/test_wp_002_s3_*.py`.
- FIND-005 oracle: a test pins known-good digests of the chained files, the
  authority records and the seal file, and uses Git history to check that each
  authority record's (and the seal's) current bytes are unchanged since first
  added. It does not import the chain checker.

## Approval as given (verbatim)

> DEC-013 approved as stated (delegated, /root orchestrator context of conversation 65871d7d-a719-4d05-90b4-eec92002e7cc under AMD-002, separate from author and S2 auditor), with two conditions: (1) a seal mismatch must be a hard error for the check (reported alongside the others, never a warning); (2) the seal file itself is covered by the 005 git-history oracle so rewriting a record and its seal together is still detected. Flag for S3 delta review that the seal is first-use-bound by the author context.

## Flag for the S3 delta review

The seal file was written by the S3 author context, not by the decider. Its
entries for DEC-008 and DEC-011 bind the bytes those records have had since
the commits that added them (bd62901 and 1b971d0); its DEC-013 entry binds the
bytes of this decision's JSON record as first committed. The delta reviewer
should confirm those digests independently from Git history.

## Not approved

Any change to another WP-001 S1 snapshot file, to `src/axiomlint/governance.py`
or to `tests/test_wp_001_delivery.py`; rewriting DEC-008 or DEC-011; any S2,
S4, readiness, closure, G0 or standards-compliance claim.
