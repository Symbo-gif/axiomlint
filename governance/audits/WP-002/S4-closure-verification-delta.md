# WP-002 S4 candidate 2: independent delta verification (read-only)

Verdict: **READY** for the principal's closure decision. **FIND-WP002-S4-001 can be marked VERIFIED.**
Two new D4 notes need a disposition in the closure-record commit; they do not block readiness.

## Identity and scope

- Auditor: `/root/wp002_s2_auditor` (wrote S2, both S3 delta reviews and the S4 closure verification `4db1fee`;
  took no part in APR-011, DEC-016 or any S1–S4 authoring).
- Delta: `4db1fee..1c05801`: `553dfc5` (candidate 2, records APR-011) and `1c05801` (its acceptance-run evidence).
  Candidate `553dfc5446cd3ff9ab13e3e57e8b2e9d7000f14e`; manifest `6b62ca65…ceda8`.
- Method: git, hash and JSON reads in the sandbox only; execution on the HP with the exclusivity guard
  (`governance/evidence/wp002-s4d-verify-hp/`). No product code, registers or records edited.

## APR-011 against the principal's answer

The text of the question, the answer and the option relayed by `/root` was compared character by character with
`governance/approvals/APR-011-dev003-principal-carry-to-wp004.md`.

| Element | Relayed | APR-011 | Match |
| --- | --- | --- | --- |
| Question | "WP-002 has passed its independent S2 and S3 audits … How do you want to resolve it?" | same | Yes, verbatim |
| Answer | "Carry DEV-003 to WP-004" | same | Yes |
| Option text | "Your own decision: the laptop comparison moves to WP-004 … already matched in independent review" | same | Yes, verbatim |
| Date | 2026-12-01 02:24 EST | 2026-12-01, 02:24 EST (minute precision) | Yes |
| Decider | the principal | Michael Maillet, actual answer, not delegated | Yes |
| Review flags | n/a | `principal_reviewed_record_text: false`, `personal_line_by_line_review: false` | Truthful, not overclaimed |

The option text's factual premise was checked: Linux-sandbox and HP source fingerprints matched for v2 at `a561db0`
and `5b82057` (`governance/reviews/AMD-003-independent-review.md`, `f020419`) and for v3 at both commits of the
delta review (`governance/reviews/AMD-003-delta-review.md`, `9c3db94`). The premise is accurate. Those reviews also say
that a Linux sandbox does not substitute for the laptop. APR-011 keeps that: DEV-003 stays D2 APPROVED (not VERIFIED)
and blocks WP-004.

## FIND-WP002-S4-001 resolution

The defect was that a delegate (DEC-016) carried a D2 and judged material residual risk. In the delta:

- APR-011 is the principal's own decision on exactly that question, and it names DEV-003, its D2 grade and the rule.
- DEV-003 `approval_ref` is now APR-011, `blocking_gate` WP-004, status APPROVED (`governance/registers/deviations.json`).
- DEC-016 is kept as history. Its file and register row now state that it lacked authority and that APR-011 supersedes it.
- FIND-WP002-S4-001 is registered as D2 APPROVED with gate WP-002. The machine check therefore keeps WP-002 blocked
  until the finding is VERIFIED, which is correct.

**Assessment: resolved; may be marked VERIFIED, citing this report.** The authority to depart from the methodology's
"No D1/D2 carry" sits only with Michael (constitutional owner; reserved amendment and material residual-risk powers).
His explicit decision, bounded to one deviation and backed by the accurate interim evidence, is a valid principal
exception. See D4 note FIND-WP002-S4D-001 on how the record describes that authority.

## Earlier D4 notes

| Note (from `4db1fee`) | Status |
| --- | --- |
| AMB-003 "fixed in before" typo | Fixed (`ambiguity-carry.json`) |
| Dossier principal-decision list omitted DEC-010 | Fixed: principal decisions APR-004, APR-005, APR-011, DEC-007, DEC-009, DEC-010 |
| S1 `reviewed_commit` b4626c6 unexplained | Fixed: `reviewed_commit_note` in `governance/execution/WP-002/S1/record.json`. Checked: b4626c6 is the APR-003 accepted WP-001 candidate and was set in `240cc3e` |
| AMB-004 → WP-034 carry had no approving record | Addressed: marked as a proposal pending the `/root` closure decision (`carry_confirmation: PENDING`) in the carry file, review table, dossier and handoff. Still needs that confirmation |

## Nothing else changed

- Changed paths in `4db1fee..1c05801` are 18 record or doc files plus the new run under `governance/evidence/wp002-s4-hp/`.
  There is no `src/` or `tools/` change. `requirements.json`, `traceability.json`, the clause inventory and the sessions
  index are unchanged, so the baseline digests stay the same.
- `tests/test_governance.py`: comment-only change (`# DEC-016 rebinding` → `# DEV-003 rebinding (APR-011)`).
- The S4 record moves candidate 1 to `superseded_candidates` and adds `closure_verification`. `evidence.json` adds
  EVID-WP002-S4-002 (PENDING). The docs (CHANGELOG, HANDOFF, STATE, dossier, handoff, state report) replace DEC-016 with
  APR-011 and claim no closure.
- The closure manifest copy is byte-identical to the author run manifest at `1c05801`
  (`6b62ca65…ceda8`, equal to its `manifest.sha256`): commit 553dfc5, dirty False, PASS, ACCEPTANCE_CANDIDATE.

## HP reproduction at 553dfc5

| Check | Result |
| --- | --- |
| Exclusivity | `exclusive=True`, `overlap_during_run=False` (07:35:32–07:38:49 UTC) |
| Head | 553dfc5, fresh clone, detached, `dirty=False`, status after empty |
| Briefs | PASS (36 packages / 144 briefs) |
| WP-002 suite | 196/196, 0 skipped |
| `--require-clean` gate | all four steps PASS; 474/474 (tests 167.617 s); `LOCAL_GATE=PASS source_unchanged=True` |
| verify | `LOCAL_EVIDENCE=PASS`, exit 0 |
| Source-tree identity | `9d1f56c4…eebb5` before = after, equal to the author manifest |
| Manifest | reproduced `a63a7989…2723` differs from the author's only in `run_id`/`started_utc`; command statuses, exit codes and stdout hashes identical |

## New findings (D4, no closure impact if dispositioned)

### FIND-WP002-S4D-001 (D4): authority basis paraphrased loosely

The relayed question says "Your charter forbids delegates from carrying a D2, so only you can decide this", and APR-011's
binding basis says "only Michael may make that decision". The governing text is stricter:
`governance/standards/methodology.md` ("No D1/D2 carry") and the decision-route table in
`governance/standards/amendments-and-exceptions.md` ("D1/D2 | No carry") forbid the carry for everyone. Only the
principal's reserved amendment and risk powers allow a departure. The substance is unaffected, because the principal decided
it himself. My own `4db1fee` remedy 2 used similar wording ("accept the residual risk, or approve the rebind as a
constitutional exception"). Expected remedy: in the closure-record commit, state that APR-011 is a principal exception
to the methodology's no-D2-carry rule, limited to DEV-003, ending at WP-004 closure, with the cross-OS matches as
compensating evidence. Alternatively, record an explicit approval to carry this note.

### FIND-WP002-S4D-002 (D4): one stale status line

`governance/state-reports/WP-002-S4.md` line 13 still says "No D1/D2 finding or deviation blocks WP-002". At 553dfc5
that is false, because FIND-WP002-S4-001 (D2, APPROVED, gate WP-002) blocks until VERIFIED. Other lines in the same file and in the dossier
disclose this correctly. Expected remedy: correct the line when the finding is marked VERIFIED.

## Verdict

**READY.** Candidate 2 `553dfc5` reproduces cleanly on the HP with identical source-tree identity. The committed
manifest is the genuine author run. APR-011 faithfully records the principal's answer. FIND-WP002-S4-001 is resolved
and can be VERIFIED. The earlier D4 notes are fixed or correctly marked pending. Nothing else changed.

Remaining steps before WP-002 can be CLOSED:

1. Mark FIND-WP002-S4-001 VERIFIED, citing this report.
2. Disposition the two D4 notes above.
3. Confirm the AMB-004 → WP-034 carry.
4. Get the principal's closure decision for `553dfc5` / `6b62ca65…`.

A later records commit changes the head. As the dossier already states, the closure-record commit then needs its own
separate verification.

## Limitations

- One HP reproduction; no laptop run (DEV-003, carried by APR-011).
- The principal's answer was checked against the text relayed by `/root`, not against the original conversation UI.
- This is an independent audit, not an approval, closure or risk acceptance.
