# DEC-015: NON_NORMATIVE clauses in normative plan sections

Status: APPROVED (delegated decision under AMD-002/DEC-004)

Decided by: the /root orchestrator context of conversation
65871d7d-a719-4d05-90b4-eec92002e7cc, which is separate from the WP-002
author context and from the S3 delta reviewer context. It approved the wording
below exactly as the author proposed it, and added the condition that the
decision is bound to the clause inventory digest at the round-2 baseline as
well as to the 20 clause IDs.

Recorded by: the WP-002 S3 author context. The author proposed the wording; the
decider approved it. No electronic signature is claimed. Date: recorded
2026-12-01; the decider gave no date.

Context: FIND-WP002-S3D-001 (`governance/audits/WP-002/S3-delta-review-independent.md`,
commit `0acb2a0`); instruction `governance/approvals/APR-008-wp002-s3-round2-scope.md`.

## Decision as approved (verbatim)

> The 20 NON_NORMATIVE dispositions in normative sections of clause-inventory.json (CL-001, 020, 021, 031, 032, 046, 056, 063, 064, 089, 092, 099, 106, 110, 113, 128, 170, 187, 192, 270, with the reasons recorded per clause in the inventory at the S3 round-2 baseline) are accepted as non-normative; basis: S3 delta review 0acb2a0 S3D-001 'I read all 20 … and agree with each'. Any later NON_NORMATIVE-in-normative-section or NOT_CARRIED disposition needs its own APPROVED decision naming the clause.

Condition added by the decider:

> Bind it to the clause-inventory.json digest at the round-2 baseline as well as the 20 IDs.

## Binding

- Clause inventory `governance/requirements/clause-inventory.json` at the
  round-2 baseline (inventory baseline version 0.2 in
  `governance/requirements/clause-inventory-history.json`): SHA-256
  `18cb81335c57a52d1d4eec282f96f3130adad0b5fe0bc24145b4dfb645e00f31`, 146788 bytes.
- The 20 clause IDs:
  - CL-001, CL-020, CL-021, CL-031, CL-032;
  - CL-046, CL-056, CL-063, CL-064, CL-089;
  - CL-092, CL-099, CL-106, CL-110, CL-113;
  - CL-128, CL-170, CL-187, CL-192, CL-270.
- Each of these clauses has `decision_ref: "DEC-015"` in the inventory. The
  clause text, disposition and reason are unchanged from inventory baseline
  0.1 (the bytes the delta review read).

## Effect

The traceability check accepts a NON_NORMATIVE clause in a normative section,
or a NOT_CARRIED clause, only when it cites an APPROVED decision register row.
That row's evidence must name the clause ID and the digest of a recorded clause
inventory baseline. This record satisfies that rule for the 20 IDs above and
for no other clause.

## Not approved

Any other clause disposition, any NOT_CARRIED clause, the S3 exit, readiness,
closure or G0.
