# WP-002 requirement ambiguity review

Status: AUTHOR REVIEW (WP-002 S1, updated in S3 and S4), not the independent
ambiguity audit the WP-002 acceptance clause asks for. That audit was done by
the separate S2 context (`governance/audits/WP-002/S2-report.md`, section 3).
No entry below is resolved. The author has not picked an option for any of them.
The S4 carry section binds each entry to its owning package.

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

## S3 update (FIND-WP002-S2-007)

S2 found that the lexicon missed words the brief lists and that only the
statement field was scanned. In S3 the list gained safe, unsafe, rigorous,
complete, calibrated, small, compact, "too large" and strongest; single words
also match -ly, -er and -est forms; and the statement, acceptance and
verification fields are all scanned. Two phrases that contain a listed word but
have a recorded meaning are exempt and name their definition in
`DEFINED_PHRASES`: "safe runner" (the WP-006 title) and "unsafe paths"
(REQ-EVID-002, defined by `src/axiomlint/evidence/store.py`).

The wider scan found four DRAFT rows with no entry: REQ-FUNC-001 (small,
compact), REQ-SAFE-003 (unsafe), REQ-GOV-012 (too large) and REQ-BENCH-016
(strongest). They are now `human_decision: REQUIRED` with AMB-020 to AMB-023.
No option is picked for any of them.

Residual risk: a word list cannot be complete. Wording that is vague but not
listed still passes the check, so the independent ambiguity audit
(REQ-TRACE-008) remains needed for every baseline change.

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
| AMB-020 | REQ-FUNC-001 | WP-007 | small, compact | What size bounds define a small function and a compact patch for the initial milestone? | (1) Fixed limits (lines, cyclomatic complexity, changed lines) set by the WP-007 declaration; (2) Limits derived from the PyRS supported-construct matrix only; (3) Principal sets the limits before WP-007 activates |
| AMB-021 | REQ-SAFE-003 | WP-006 | unsafe | When is subject execution unsafe, so that static-only mode is selected? | (1) Whenever no audited sandbox package is closed (REQ-SAFE-001); (2) Whenever any REQ-SAFE-002 default cannot be enforced on the host; (3) Both of the above, plus any execution the threat model marks hostile |
| AMB-022 | REQ-GOV-012 | WP-004 | too large | Above what size does raw benchmark data move to content-addressed storage? | (1) A fixed per-file byte limit set in the WP-026 corpus policy; (2) Any raw benchmark output, regardless of size; (3) The hosting provider's file-size limit |
| AMB-023 | REQ-BENCH-016 | WP-029 | strongest | How is the strongest matched comparator chosen? | (1) The arm with the best pilot score on the primary metric, frozen in E1; (2) A comparator named by the principal in E1; (3) Each matched comparator is tested; the best one is reported as strongest |

## S4 carry (open decisions bound to owning packages)

All 23 entries stay open. WP-002 does not pick an option for any of them and does not treat any as approved. Each entry is carried to the package below and **blocks that package's S1 entry**: its scope approval may not accept acceptance wording that depends on the entry until a decision record resolves it. Entries marked E1 must also be fixed in the E1 preregistration before any data exists. **None of them blocks WP-002 closure.** WP-002 closes with traceability INCONCLUSIVE, not PASS, for exactly this reason. Decision owner for every entry: Michael Maillet (principal), or a delegate only as AMD-002 allows. Machine-readable copy: `governance/execution/WP-002/S4/ambiguity-carry.json`.

| ID | Requirement | Carried to (blocks S1 entry) | Kind |
|---|---|---|---|
| AMB-001 | REQ-SPEC-002 (WP-011) | WP-011 | human decision |
| AMB-002 | REQ-EVID-008 (WP-015) | WP-015 | human decision |
| AMB-003 | REQ-PERF-002 (WP-028) | WP-028 | human decision |
| AMB-004 | REQ-TRACE-007 (WP-002) | WP-034 | human decision |
| AMB-005 | REQ-ENV-002 (WP-004) | WP-004 | human decision |
| AMB-006 | REQ-SPEC-004 (WP-010) | WP-010 | human decision |
| AMB-007 | REQ-EVID-015 (WP-014) | WP-014 | human decision |
| AMB-008 | REQ-EVID-018 (WP-017) | WP-017 | human decision |
| AMB-009 | REQ-SEM-005 (WP-018) | WP-018 | human decision |
| AMB-010 | REQ-SEM-007 (WP-020) | WP-020 | human decision |
| AMB-011 | REQ-FUNC-011 (WP-024) | WP-024 | human decision |
| AMB-012 | REQ-FUNC-014 (WP-025) | WP-025 | human decision |
| AMB-013 | REQ-BENCH-006 (WP-026) | WP-026 | human decision |
| AMB-014 | REQ-BENCH-008 (WP-027) | WP-027 | E1 preregistration |
| AMB-015 | REQ-BENCH-014 (WP-032) | WP-032 | E1 preregistration |
| AMB-016 | REQ-A11Y-001 (WP-035) | WP-035 | human decision |
| AMB-017 | REQ-FUNC-015 (WP-035) | WP-035 | human decision |
| AMB-018 | REQ-BENCH-019 (WP-031) | WP-031 | E1 preregistration |
| AMB-019 | REQ-BENCH-020 (WP-033) | WP-033 | E1 preregistration |
| AMB-020 | REQ-FUNC-001 (WP-007) | WP-007 | human decision |
| AMB-021 | REQ-SAFE-003 (WP-006) | WP-006 | human decision |
| AMB-022 | REQ-GOV-012 (WP-004) | WP-004 | human decision |
| AMB-023 | REQ-BENCH-016 (WP-029) | WP-029 | E1 preregistration |

AMB-004 is the only entry whose requirement row belongs to WP-002 (REQ-TRACE-007, governing SLSA version). APR-006 ruling 4 already made SLSA v1.2 the governing target, and the crosswalk keeps v1.1 as a historical mapping. What remains open is the principal's option to override, so the entry is carried to WP-034 (Security and supply-chain hardening), the first package that produces SLSA provenance. REQ-TRACE-007 stays DRAFT with `human_decision: REQUIRED`. This cross-package carry was proposed by the S4 author and confirmed at WP-002 closure by the /root orchestrator context in its closure-coordination role (delegated under AMD-002), as recorded in `governance/approvals/APR-012-wp002-closure.md`. The entry itself stays open.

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
