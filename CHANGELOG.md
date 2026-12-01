# Changelog

## Unreleased: WP-002 requirements and standards crosswalk (CLOSED, APR-012)

- Requirement register 0.2 (226 rows, schema 0.2, 0.1 bytes kept) with source,
  rationale, verification method, owner, status and plan-section sources.
- `src/axiomlint/traceability.py`: bidirectional traceability, orphan checks,
  untestable-wording lexicon with human-decision entries, per-clause plan
  coverage (387 clauses), decision-backed NON_NORMATIVE/NOT_CARRIED
  dispositions, and baseline change control for requirements and clauses.
- Standards crosswalk (`docs/assurance-case/standards-crosswalk.md`): SSDF 1.1,
  SARIF 2.1.0, SLSA v1.2 (v1.1 historical), in-toto, SPDX, CycloneDX, optional
  ASVS. No compliance claim.
- Local gate: tests timeout 600 s recorded per command, 300 s stop rule
  (local-run schema 0.5); verifier tables per schema version.
- WP-001 S1 supersession chains with an authority seal and an append-only
  git-history oracle (DEC-011, DEC-013, DEC-014).
- Not done: AMB-001..023 are open (carried to their owning packages); the
  laptop comparison is carried to WP-004 by the principal's decision APR-011, which supersedes the delegated DEC-016; WP-002 closed by the
  principal (APR-012) at `553dfc5`; requirement baseline 0.2 frozen; WP-003 not activated.

## 0.0.1.dev0

Foundation only: governance drafts and registers, local-only tailoring,
standard-library validation and evidence utilities, bounded static inventory,
local test capture, and future component boundaries. Independent S2 and all
phase-gate closures remain pending.

