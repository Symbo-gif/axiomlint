# APR-006: Delegated Scope Decision for WP-002 S1

- **Approval ID:** `APR-006`
- **Decider:** the `/root` orchestrator context of Perplexity conversation `65871d7d-a719-4d05-90b4-eec92002e7cc`, acting under AMD-002/DEC-004
- **Independence:** separate from the S1 author context; not a personal review by Michael Maillet
- **Recorder:** the WP-002 S1 author context, recording the decision as given; it did not make or alter the decision
- **Date:** 2026-11-30 (as stated by the decider; no time or electronic signature is asserted)
- **Status:** APPROVED
- **Reviewed:** `governance/execution/WP-002/S1/declaration.md`, SHA-256 `9e611859ba8f2ad87b29f53ad1ee4b7700c056d22ce47cf0efe97d135474fb0e`, at commit `dd4a1cf24170d22e0702e251e307f3083189e1c0`

## Decision as given (verbatim)

> "APR-006 — Delegated scope decision for WP-002 S1. Decider: the /root orchestrator context of Perplexity conversation 65871d7d-a719-4d05-90b4-eec92002e7cc, acting under AMD-002/DEC-004; separate from the S1 author context; not a personal review by Michael Maillet. Date 2026-11-30. Reviewed: governance/execution/WP-002/S1/declaration.md SHA-256 9e611859ba8f2ad87b29f53ad1ee4b7700c056d22ce47cf0efe97d135474fb0e at commit dd4a1cf24170d22e0702e251e307f3083189e1c0. Decision: APPROVED as declared, with these rulings: (1) Accepted: governance/standards/requirements-and-baselines.md stays byte-frozen; baseline/replacement rules live in governance/requirements/baseline-history.json enforced by the checker; record as a location deviation for S2 scrutiny. (2) Accepted: governance.py stays untouched; integration via src/axiomlint/traceability.py from cli.py. (3) Accepted: requirement schema 0.1→0.2 with the 0.1 schema and prior requirements.json preserved byte-exact. (4) SLSA: v1.2 (current per slsa.dev) is the governing mapping target; v1.1 mapped as the retired historical version the plan and briefs cite; keep the AMB entry so Michael can override. (5) Accepted risk and stop rule: if the HP gate test step exceeds 110 s of the fixed 120 s timeout, stop and report; do not change the timeout within S1. (6) Disclosure of the sandbox check_wp001_delivery run noted; not evidence. Not approved: any S2, readiness, closure, G0 claim, standards-compliance claim, or edits to frozen files. Upstream note: gov/amd-003-hp-host is being remediated (DEC-008, fsio, dependency-aware blocking); rebase when told."

## Rulings in effect

1. `governance/standards/requirements-and-baselines.md` stays byte-frozen. Baseline and replacement rules live in `governance/requirements/baseline-history.json`, enforced by the checker. Recorded as a location deviation for S2 scrutiny.
2. `src/axiomlint/governance.py` stays untouched. Integration is through `src/axiomlint/traceability.py`, called from `src/axiomlint/cli.py`.
3. Requirement schema 0.1 to 0.2, with the 0.1 schema and the prior `requirements.json` kept byte-exact.
4. SLSA v1.2 is the governing mapping target. v1.1 is mapped as the retired historical version that the plan and briefs cite. The AMB entry stays so Michael Maillet can override.
5. Stop rule: if the HP gate test step exceeds 110 s of the fixed 120 s timeout, stop and report. The timeout is not changed within S1.
6. The sandbox `check_wp001_delivery.py` run is noted and is not evidence.

## Not approved

Any S2, readiness, closure or G0 claim, any standards-compliance claim, and any edit to frozen files.
