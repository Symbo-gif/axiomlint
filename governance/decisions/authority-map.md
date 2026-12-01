# Active authority map

Status: derived view of the principal-ratified baseline, not a new delegation.
Read `governance/charter/ACTIVE-BASELINE.json` and APR-001 before interpreting
historical DRAFT/PROPOSED labels in the preserved source snapshots.

## Precedence and decision roles

| Level or role | Active rule |
|---|---|
| Principal | Michael Maillet, ultimate authority; actual ratification is recorded in APR-001 |
| Constitution | Charter plus ratified AMD-001 and AMD-002; AMD-003 ratified later by APR-005 and listed under `amendments`; exact bytes/digests preserved |
| Standards | Evidence, safety, methodology and benchmark requirements below the constitution |
| Declarations | Approved package/experiment contracts below standards |
| Specifications | Versioned semantics and technical contracts below declarations |
| Briefs | Session instructions below specifications; draft catalogue is not runtime state |
| Artifacts | Raw and derived evidence, logs and reports do not grant authority |
| Agents | Prompts/explanations are lowest authority; cannot certify themselves |

## Boundaries by decision

- **Routine implementation:** a disclosed delegate may choose details inside
  actually authorized scope, preserving requirements, tests, safety and science.
- **Ordinary scope/readiness/administrative closure:** AMD-002 permits the
  principal or a disclosed authorized delegate only after every actual required
  dependency/evidence/review condition is met. The delegated approver must be
  genuinely separate from the implementation author.
- **Audit and protocol review:** a genuinely independent context must read and
  assess actual source/evidence. Delegation cannot substitute an author's
  self-review, erase a verdict or supply missing EXP-E2 retrospectively.
- **Findings:** D1/D2 cannot be carried. Required independent verification,
  valid amendment/decline and bounded lower-severity dispositions remain.
- **Constitution, material expansion and material risks:** retain Michael's
  reserved decision authority; routine delegation cannot expand itself.
- **EV-E6 and release:** retain their separately required review and approval
  conditions; a routine delegation is not correspondence/release acceptance.
- **Consequential external actions:** pushes/publication, payments, installations,
  remote source disclosure and signing credentials need separate exact-scope
  authorization. No hosted CI; local-only checks remain mandatory. Pushing a
  branch so the HP verification host can clone it is source control (AMD-003).
- **Isolated tool installs:** APR-005 allows pinned installs only into a project
  venv or toolchain directory, each recorded in the license and TCB registers
  before use, and never during a gate run. System-wide installs still need a
  separate exact-scope authorization.

## Disclosed approval identity

A delegated decision must identify the real delegate/context, principal's
delegation basis, scope, exact source/declaration/evidence digests, rationale,
time, restrictions and independence checks. It must not say Michael personally
reviewed evidence unless he actually did. No unknown future commit hash is
invented to satisfy a circular record field.

Constitutional ratification is now real; package acceptance is not thereby real.
WP-001 remains the only active package and its S1 remains open. Subsequent
approval, audit, finding and experiment records must establish their own gates.

