# DEC-014: Scope ruling for FIND-WP002-S3D-002 (append-only oracle)

Status: APPROVED (delegated decision under AMD-002/DEC-004)

Decided by: the /root orchestrator context of conversation
65871d7d-a719-4d05-90b4-eec92002e7cc, which is separate from the WP-002
author context and from the S3 delta reviewer context.

Recorded by: the WP-002 S3 author context. This is a transcription only. No
electronic signature is claimed. Date: recorded 2026-12-01; the decider gave
no date.

Instruction: `governance/approvals/APR-008-wp002-s3-round2-scope.md` (S3D-002 item).

## Decision as given (verbatim)

> changes limited to the unfrozen oracle/seal files and tests; if a frozen file must change, stop and ask.

## Effect

- FIND-WP002-S3D-002 is remediated only in `tests/test_wp_002_s3_oracle.py`,
  in other tests, and, if needed, in the unfrozen seal
  `governance/execution/WP-001/S1/authority-seal.json`.
- `tools/check_wp001_delivery.py` and every other frozen WP-001 S1 file stay unchanged.
- If a frozen file must change, the author stops and asks.

## Not approved

Any frozen-file edit, the S3 exit, readiness, closure or G0.
