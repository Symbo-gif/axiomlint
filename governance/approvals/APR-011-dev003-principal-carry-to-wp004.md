# APR-011: Principal decision carrying DEV-003 to WP-004

- **Approval ID:** `APR-011`
- **Principal:** Michael Maillet
- **Decision mode:** actual principal user response, given in the conversation in answer to a question. It is not a delegated decision.
- **Conversation:** [Perplexity conversation 65871d7d-a719-4d05-90b4-eec92002e7cc](https://www.perplexity.ai/computer/tasks/65871d7d-a719-4d05-90b4-eec92002e7cc)
- **Date:** 2026-12-01, 02:24 EST (minute precision, as relayed by the `/root` orchestrator; no exact second is asserted)
- **Recorder:** the WP-002 S4 author context (`/root/wp002_s1_author`), transcribing the question, answer and option text relayed by `/root`. The recorder did not take part in the decision and is not impersonating the principal. No electronic signature is asserted.
- **Status:** APPROVED (DEV-003 carry and residual-risk acceptance only)

## Question and answer (verbatim)

- **Question put to the principal:** "WP-002 has passed its independent S2 and S3 audits and its closure gate on the HP (474 tests). The last blocker is DEV-003 (D2): it requires the same commit to give the same fingerprint on pop-os and on the HP. Your charter forbids delegates from carrying a D2, so only you can decide this. How do you want to resolve it?"
- **Principal's answer:** "Carry DEV-003 to WP-004"
- **Option description shown to the principal:** "Your own decision: the laptop comparison moves to WP-004, which covers environment reproducibility. Interim evidence is that Linux and HP fingerprints already matched in independent review"

## What the principal reviewed (truthful flags)

- `principal_answered_question`: true. He chose the option above.
- `principal_reviewed_record_text`: false. He did not read this record, DEC-016, the registers or the review files. The question and option text above are everything he saw.
- `personal_line_by_line_review`: false.
- **Binding basis:** the answer is the principal's actual decision on the substance: DEV-003's laptop-versus-HP same-commit comparison moves to WP-004. That carries a D2 out of WP-002 and accepts the residual risk of closing WP-002 without the comparison. Under AMD-002 and `governance/standards/methodology.md` only Michael may make that decision. Anything this record adds beyond the question, answer and option text is the recorder's transcription. It is not ratified, and where it differs the stricter prior rule applies.

## Authority and effect

- APR-011 is the principal's risk-acceptance and carry authority for DEV-003 (D2). DEV-003 keeps severity D2 and status APPROVED (not VERIFIED). Its `blocking_gate` is WP-004, so it blocks WP-004 closure.
- Interim basis, not a substitute for the comparison: the independent cross-OS fingerprint matches between the Linux sandbox and the HP (AMD-003 independent review `f020419`, delta review `9c3db94`).
- **Supersedes DEC-016's authority for the carry.** DEC-016 (`governance/decisions/DEC-016-dev003-carry-to-wp004.md`) was a delegated decision by the `/root` orchestrator. It lacked authority to carry a D2 or to judge the residual risk non-material, because AMD-002 says "No D1/D2 carry" and reserves material residual-risk acceptance to Michael. It stays in the record as history. Its substance (the same rebind to WP-004) is now held under APR-011, not DEC-016.
- Resolves FIND-WP002-S4-001 (D2), raised by the independent S4 closure-candidate verification (`governance/audits/WP-002/S4-closure-verification.md`, commit `4db1fee`). The resolution still needs independent confirmation before WP-002 can close.

## Not approved

WP-002 closure, S4 completion, verification of DEV-003, the AMB-004 carry to WP-034, G0, readiness, release, any standards-compliance claim, and any change to frozen files.

## Basis of authority (appended at WP-002 closure; FIND-WP002-S4D-001)

The question and binding-basis wording above ("Your charter forbids delegates from carrying a D2, so only you can decide this"; "only Michael may make that decision") understate the rule. `governance/standards/methodology.md` ("No D1/D2 carry") and the decision-route table in `governance/standards/amendments-and-exceptions.md` ("D1/D2 | No carry") forbid a D1/D2 carry for everyone, the principal included. The departure in APR-011 rests on the principal's reserved powers as constitutional owner: amendment, and acceptance of material residual risk. APR-011 is therefore recorded as a **principal exception** to the methodology's no-D2-carry rule, with these limits:

- **Scope:** DEV-003 only. It sets no precedent for any other D1/D2 finding or deviation.
- **Duration:** it ends at WP-004 closure. DEV-003 keeps blocking WP-004 closure until the laptop-versus-HP same-commit comparison is recorded and independently verified, or until the principal makes a new decision.
- **Compensating evidence:** the independent cross-OS source-fingerprint matches between the Linux sandbox and the HP (AMD-003 independent review `f020419`, delta review `9c3db94`). The Linux sandbox is not a substitute for the laptop.

This section is the recorder's description of the authority basis, as required by the independent S4 delta verification (`governance/audits/WP-002/S4-closure-verification-delta.md`, `624728c`). It does not change the quoted question, answer or option text, and the principal did not review it.
