# WP-002 S4 closure-candidate verification (independent, read-only)

Verdict: **NOT READY** (one D2 blocker, FIND-WP002-S4-001). Everything else checked is in order.

## Identity and scope

- Auditor: `/root/wp002_s2_auditor`. This context wrote the S2 audit (522a969) and both S3 delta reviews
  (0acb2a0, 166fa9c). It did not write S1–S4 product or record changes and did not take part in DEC-016.
- Candidate: `f123f021e438cb487cd361c7b7bcff22ddd35132`. Evidence head: `cb2bbb9` on `wp/WP-002-S1-rebased-9b6f0a9`.
- Checked against: `governance/session-briefs/WP-002/S4.md`, `governance/charter/AMD-002-delegated-decisions.md`
  (package-closure preconditions), `governance/standards/methodology.md`, `governance/decisions/delegated-authority.json`,
  the dossier `governance/closures/WP-002.md` and the manifest `governance/closures/WP-002-manifest.json`.
- Method: git, hash and JSON reads in the sandbox only. All execution was on the HP with the host-exclusivity guard
  (evidence in `governance/evidence/wp002-s4-verify-hp/`). No product code, registers or records were edited.

## HP reproduction at f123f02

| Check | Result |
| --- | --- |
| Exclusivity | `exclusive=True`, `overlap_during_run=False` (06:45:14–06:48:30 UTC) |
| Checked-out head | f123f02 (fresh clone, detached), `dirty=False`, status after run empty |
| Session briefs | PASS, 36 packages / 144 briefs |
| WP-002 suite | 196 discovered / 196 executed / 0 skipped, OK |
| `--require-clean` gate | governance, hygiene, syntax, tests all PASS; 474/474 in 166.444 s; `LOCAL_GATE=PASS source_unchanged=True` |
| verify | `LOCAL_EVIDENCE=PASS; not independent approval`, exit 0 |
| Source-tree identity | `93906ecc…8cab` before = after, equal to the author manifest |
| Manifest identity | Committed `WP-002-manifest.json` is byte-identical to the author run manifest (`b13514a1…cb82`). The reproduced manifest (`fa0bab3e…8da4`) differs only in `run_id` and `started_utc`; command statuses, exit codes and stdout hashes are identical |

## Closure precondition checklist (AMD-002 and S4 brief)

| Precondition | Assessment |
| --- | --- |
| Every mandatory criterion mapped to real evidence | PASS. The original clause, the scope clause and AC-01..AC-04 map to existing files and tests. Baseline digests (requirements `eedf90cd…`, traceability `331caea5…`, clause inventory `18cb8133…`, crosswalk `45147804…`) and counts (226 rows: 224 MANDATORY, 2 OPTIONAL; 387 clauses: 322 CARRIED, 65 NON_NORMATIVE) match the dossier |
| Distinct S1–S4 commits | PASS. S1 b68b2ac, S2 522a969, S3 71e1a73, S4 f123f02, all distinct ancestors of cb2bbb9. Minor: the S1 index row's `reviewed_commit` b4626c6 is not explained (D4 note) |
| Clean local gate | PASS (author run and this reproduction) |
| Independent S2 and S3-delta review | PASS. `S2-report.md` (522a969), `S3-delta-review-independent.md` (0acb2a0), `S3-delta-review-round2-independent.md` (166fa9c, PASS); stage exits APR-010 (S1/S2) and APR-009 (S3) |
| Finding dispositions | PASS. All 13 FIND-WP002 findings are VERIFIED. The open non-WP-002 items (FIND-S3-001 D4 → WP-005, FIND-AMD3-005 D4 → WP-004) do not bind WP-002 |
| Deviation dispositions | **FAIL on DEV-003** (see FIND-WP002-S4-001). DEV-001/002 D2 VERIFIED; DEV-004 D3 APPROVED (G0); DEV-005 D4 APPROVED via APR-010 with blocking_gate WP-002, disclosed in the dossier: acceptable |
| Required risk approval exists | **FAIL** for DEV-003. It needs a decision reserved to Michael or a valid re-grade (below) |
| AMB carry plan | PASS with a note. 23 entries, all OPEN_HUMAN_DECISION, consistent with traceability. `carried_to` equals the owning package except AMB-004 (REQ-TRACE-007, a WP-002 MANDATORY row) → WP-034. This is consistent with APR-006 ruling 4 (SLSA v1.2 governs; the entry is kept for Michael's override), but no decision record approves the cross-package carry. The closure decision should confirm it explicitly |
| Docs truthful | PASS. README, HANDOFF, CHANGELOG, overview, crosswalk status and local-development only state status; closure is "not claimed" throughout. The statement "DEV-003 carried to WP-004, no longer blocks WP-002" is true of the record but rests on DEC-016 |
| No hidden product fix in S4 diff 71e1a73..f123f02 | PASS. No `src/` or `tools/` change. The only test change is a one-line fixture in `tests/test_governance.py` ((D2, APPROVED, "WP-002") → "WP-004"), which follows DEC-016 and keeps the test's purpose. Its validity depends on DEC-016 |

## Findings

### FIND-WP002-S4-001 (D2, OPEN): a delegated decision carries a D2 deviation out of WP-002

DEV-003 is graded D2 with blocking_gate WP-002. DEC-016 (`governance/decisions/DEC-016-dev003-carry-to-wp004.md`) is a
delegated decision by the `/root` orchestrator that rebinds it to WP-004, keeps it D2 and APPROVED (not VERIFIED), and
judges the residual risk non-material. The binding rules forbid this:

- `governance/standards/methodology.md`: "D2: ... Blocks package closure, claims and releases." and "No D1/D2 carry."
- `governance/charter/AMD-002-delegated-decisions.md`: "No D1/D2 carry"; "Michael retains ... material residual-risk
  acceptance"; package closure needs "required risk approval must already exist", and delegated closure "does not create
  the missing evidence".
- `governance/decisions/delegated-authority.json` `not_implied` lists `RESIDUAL_RISK_ACCEPTANCE` and `PACKAGE_OR_GATE_CLOSURE`.
- `governance/approvals/APR-005-amd003-hp-host-and-isolated-installs.md` states that no verification of DEV-003 or
  material residual-risk acceptance follows from APR-005.

Moving an open D2 to a later package so the current one can close is a D2 carry, whatever it is called. Judging the
risk "non-material" while keeping the D2 grade is not consistent: if the severity is D2 it blocks closure, and the
delegate cannot itself decide materiality for a reserved acceptance. The finding is not about the merits; the
laptop being offline is a real constraint and WP-004 is a sensible home for the comparison.

Remedies (any one):

1. Close DEV-003 on the merits: run the laptop-versus-HP same-commit comparison and verify it independently.
2. Michael records his own decision (re-grade, accept the residual risk, or approve the rebind as a constitutional
   exception).
3. A reasoned severity re-grade of DEV-003 to D3 (for example because the principal authorized the HP as a
   verification host alongside the laptop), with a bounded disposition (owner, expiry, downstream restrictions),
   decided by a context separate from the author and checked independently. The WP-004 binding can then stand as a
   D3 disposition. The `tests/test_governance.py` fixture would need to follow the new grade.

### D4 notes (no closure impact)

- AMB-003 text: "must also be fixed in before any energy measurement" (stray "in").
- The dossier's list of principal decisions "DEC-007/DEC-009" omits DEC-010, which Michael also made.
- S1 index row `reviewed_commit` b4626c6 is not explained in the record.
- AMB-004 → WP-034 carry has no approving decision record (see checklist).

## Verdict

**NOT READY.** The candidate f123f02 reproduces cleanly on the HP with identical source-tree identity, the manifest
in `governance/closures/` is the genuine author run, the evidence mapping, commits, reviews, findings and docs are in
order, and the S4 diff hides no product fix. Closure is blocked only by FIND-WP002-S4-001: DEV-003 (D2) was carried out of
WP-002 by a delegated decision, which AMD-002 and the methodology prohibit. Once one of the remedies is recorded, the
remaining checks need only a short delta confirmation (plus a gate rerun if the test fixture changes).

## Limitations

- Single HP reproduction; no laptop run (the laptop is offline), which is the subject of DEV-003 itself.
- Static review relies on reading records; it does not re-derive scientific content of the requirements.
- This report is an independent audit, not an approval, closure or residual-risk acceptance.
