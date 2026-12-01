# DEC-016: DEV-003 laptop comparison carried to WP-004

Status: APPROVED (delegated decision under AMD-002/DEC-004)

Decided by: the /root orchestrator context of conversation
65871d7d-a719-4d05-90b4-eec92002e7cc, which is separate from the WP-002
author context and from the reviewer contexts. Michael Maillet may override it.

Recorded by: the WP-002 S4 author context, which raised the blocker (DEV-003
blocked WP-002 closure). This is a transcription only. No electronic signature
is claimed. Date: recorded 2026-12-01; the decider gave no date.

## Decision as given (verbatim)

> The laptop (pop-os) is offline as of 2026-12-01 (device listing checked). The principal chose the HP as the verification host (APR-005). The laptop-versus-HP same-commit fingerprint comparison in DEV-003 is carried to WP-004 (Repository and environment bootstrap), whose scope covers environment reproducibility; DEV-003 blocking_gate is rebound from WP-002 to WP-004 and blocks WP-004 closure. Interim basis, not a substitute: independent cross-OS fingerprint matches between the Linux sandbox and the HP (AMD-003 review f020419, delta review 9c3db94). Judged non-material residual risk because acceptance runs are bound to the HP host and the fingerprint algorithm is independently reviewed; Michael may override.

Further instruction: keep DEV-003 APPROVED (not VERIFIED).

## Effect

- `governance/registers/deviations.json`: DEV-003 `blocking_gate` WP-002 → WP-004; status stays APPROVED; disposition appended.
- `tests/test_governance.py` (not a frozen file): the fixture assertion on DEV-003's `(severity, status, blocking_gate)` follows the register (`WP-004`). The test's purpose, that an open D2 naming a later package does not reopen closed WP-001, is unchanged.
- WP-002 closure is no longer blocked by DEV-003. WP-004 closure is.

## Not approved

Verification of DEV-003, WP-002 closure, readiness, G0, any standards-compliance claim.
