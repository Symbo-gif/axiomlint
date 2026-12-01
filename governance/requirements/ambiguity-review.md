# WP-002 requirement ambiguity review

Status: AUTHOR REVIEW (WP-002 S1), not the independent ambiguity audit the
WP-002 acceptance clause asks for. That audit belongs to a separate S2 context.
No entry below is resolved. The author has not picked an option for any of them.

## Method

Every requirement statement was checked against the vague-term list in
`src/axiomlint/traceability.py` (`VAGUE_TERMS`). Where the plan's own wording
is vague, the statement quotes it unchanged rather than inventing a threshold.
Each such requirement is `DRAFT` with `human_decision: REQUIRED` and an open
`AMB-` entry in `governance/requirements/traceability.json`. The checker fails
if vague wording has no open entry, or if a requirement with an open entry is
marked anything other than DRAFT. The governance check therefore reports
`INCONCLUSIVE` until a human decision record resolves each entry.

To resolve an entry: record the decision (an approval file), set the entry
`status` to `RESOLVED` with `resolution` and `decision_ref`, rewrite the
requirement statement without the vague wording, set `human_decision` to
`NONE`, and record the row change in `baseline-history.json`.

## Open decisions

| ID | Requirement | Package | Term | Question | Options |
|---|---|---|---|---|---|
| AMB-001 | REQ-SPEC-002 | WP-011 | where meaningful | Which specifications must have both a positive and a negative witness? | (1) Every specification; (2) Every specification except declared total/trivial predicates, listed per spec; (3) Only specifications attached to E3+ claims |
| AMB-002 | REQ-EVID-008 | WP-015 | when practical | Which SMT obligations must be cross-checked on both Z3 and cvc5? | (1) Every obligation in the shared SMT-LIB subset; (2) Only obligations backing E3 claims shown to users; (3) A preregistered sample with a minimum fraction |
| AMB-003 | REQ-PERF-002 | WP-028 | where available | Which energy proxy is recorded, and on which hosts? | (1) None until a measurement package defines one; (2) RAPL/powercap counters on Linux hosts only, null elsewhere; (3) CPU-time-derived estimate on every host, labelled as estimate |
| AMB-004 | REQ-TRACE-007 | WP-002 | governing SLSA version | Which SLSA version governs the crosswalk and later provenance work? | (1) SLSA v1.2 (current; APR-006 ruling 4); (2) SLSA v1.1 as cited by the plan and briefs (retired) |
| AMB-005 | REQ-ENV-002 | WP-004 | where supported | What Windows support is in scope (see DEFER-006)? | (1) Windows is a verification host only; no supported-platform claim; (2) Windows is a supported platform for the CLI with its own gate; (3) Windows support deferred past G8 |
| AMB-006 | REQ-SPEC-004 | WP-010 | practical | How is practicality of the specification language judged? | (1) Each WP-010 example is expressible in at most N lines (N preregistered); (2) A recorded walkthrough by a reviewer other than the author; (3) Drop the objective wording; keep only REQ-SPEC-003 coverage |
| AMB-007 | REQ-EVID-015 | WP-014 | where supported | Which unsat-core/proof artifacts are mandatory for Z3 results? | (1) Unsat cores for every UNSAT result; proofs optional; (2) Both cores and proofs when the pinned Z3 build emits them; otherwise record NOT_EMITTED; (3) Neither mandatory; archive when emitted |
| AMB-008 | REQ-EVID-018 | WP-017 | higher-risk | Which CAS claims count as higher-risk and need Sage/Maxima cross-checks? | (1) Claims backing E4 wording shown to users; (2) Claims in listed domains (limits, assumptions on reals, special functions); (3) A preregistered sample of all CAS claims |
| AMB-009 | REQ-SEM-005 | WP-018 | where applicable | When are interval/high-precision checks required? | (1) For every floating-point postcondition; (2) Only when conditioning or cancellation warnings fire; (3) Optional advisory checks only |
| AMB-010 | REQ-SEM-007 | WP-020 | where possible | Which Lean translations need round-trip structural checks? | (1) All generated definitions and theorem statements; (2) Only constructs listed in the PyRS round-trip table; (3) None; rely on golden suite and review |
| AMB-011 | REQ-FUNC-011 | WP-024 | cheapest appropriate | How are verifier cost and appropriateness defined for routing? | (1) Static cost table per backend plus PyRS capability matrix; (2) Measured median cost from WP-030 runs; (3) Fixed backend sequence (rollback mode) |
| AMB-012 | REQ-FUNC-014 | WP-025 | useful | What makes a review report useful enough to accept WP-025? | (1) Walkthrough acceptance by a named reviewer against a checklist; (2) Preregistered reviewer-time or acceptance metric; (3) Drop the objective wording; keep REQ-FUNC-013 |
| AMB-013 | REQ-BENCH-006 | WP-026 | where supported | Is concurrency in the defect taxonomy for the initial milestone? | (1) Excluded: PyRS has no concurrency; (2) Included only as unsupported-semantics tasks that must abstain; (3) Included as a scored category |
| AMB-014 | REQ-BENCH-008 | WP-027 | defensible | What ground-truth standard does a seed task need? | (1) Two independent labels plus adjudication and an executable oracle; (2) Two labels plus adjudication; oracle or formal rationale; (3) One expert label plus executable oracle |
| AMB-015 | REQ-BENCH-014 | WP-032 | leading | Which external LLMs and agents form the comparator set, and how is the set frozen? | (1) A named list frozen in E1 preregistration with version snapshots; (2) Top-N systems on a named public leaderboard on a fixed date; (3) Locally runnable open-weight models only |
| AMB-016 | REQ-A11Y-001 | WP-035 | accessibility of reports | Which accessibility target applies to reports? | (1) WCAG 2.2 AA for any HTML output; Markdown follows heading/alt-text rules; (2) Plain-text/Markdown only, screen-reader checked; (3) Defer until a UI exists |
| AMB-017 | REQ-FUNC-015 | WP-035 | actionable | What makes a failure message actionable? | (1) Each message names the failed check, the file/field and a documented next step; (2) Each message has a stable code linked to documentation; (3) Both |
| AMB-018 | REQ-BENCH-019 | WP-031 | practically meaningful | What effect size is practically meaningful on the primary metric? | (1) A minimum absolute gain fixed in E1 after the variance pilot; (2) A minimum relative gain fixed in E1; (3) Principal sets the threshold directly before E1 |
| AMB-019 | REQ-BENCH-020 | WP-033 | acceptable | What abstention rate on unsupported cases is acceptable? | (1) A minimum abstention fraction fixed in E1 preregistration; (2) 100% abstention or explicit UNSUPPORTED on unsupported tasks; (3) Rate set by the principal before E1 |

## Other observations for S2

- The plan's "authoritative CI" clauses (Work-package rules, WP-036) conflict with
  the ratified local-only rule. REQ-LOCAL-001 and REQ-RELEASE-003 record AMD-001 as
  the replacement instead of restating the hosted-CI wording.
- "Strongest matched comparator" and "non-inferiority margin" (Acceptance decision)
  are left to E1 preregistration (REQ-BENCH-016, REQ-BENCH-021). They are not vague
  terms, but their values do not exist yet.
- REQ-A11Y-001 contains no listed vague word. It is marked for a decision because
  the plan names "accessibility of reports" without any target.
- REQ-TRACE-007 (governing SLSA version) is a version choice, not vague wording.
  APR-006 ruling 4 picked v1.2 and kept this entry open so the principal can
  override it.
- The list of vague terms is itself an author choice. S2 should look for vague
  wording the list misses.
