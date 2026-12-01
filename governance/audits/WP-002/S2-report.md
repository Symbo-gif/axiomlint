# Independent S2 Audit Report: WP-002 Requirements and standards crosswalk

- **Work package:** WP-002 (Requirements and standards crosswalk)
- **Brief:** `BRIEF-WP-002-S2` (`governance/session-briefs/WP-002/S2.md`, sha256 `61ecb8e4742ad3e4cc93f0fc635d88f66a8849e75d0945935986b7beb1281b3f`)
- **Stage:** S2, independent read-only audit
- **Reviewer:** Computer S2 auditor, context `/root/wp002_s2_auditor`. This is a separate agent context from the S1 author (`/root/wp002_s1_author`) and from the `/root` orchestrator that made the delegated decisions. It shares no memory with them and read the source directly. Limits on independence: it was started by the same orchestrator and used the same HP host user account. It is not a personal review by Michael Maillet.
- **Reviewed S1 exit commit:** `b68b2ac90412d4c2c7e490aa90f6155d5951a66b` (source fingerprint `7664ec85fe5a40c430dba1ea77c3daf6c5b213009f6b4c76e097ad4e74f88264`, `sha256-path-bytes-gitindex-mode-v3`)
- **S1 evidence head (S2 base):** `17cacf5` (adds only retained evidence and the matching `governance/registers/evidence.json` row; checked by diff)
- **Entry / main:** entry `5b82057`, main `bf5a8e2`
- **Branch of record reviewed:** `wp/WP-002-S1-rebased-9b6f0a9`
- **Source discipline:** no product code, schema, test, standard, register or decision file was edited. Sandbox work used only `git`, file reads, JSON parsing and SHA-256. AxiomLint code was executed only on the HP host.
- **Verdict:** **PASS-WITH-FINDINGS** (no D1; 2 × D2, 6 × D3, 2 × D4). The two D2 findings must be resolved in S3 before S4 can close the package; this verdict is not closure, readiness or G0.

## 1. Reproduction on the HP host

Full chronology and digests: `governance/evidence/wp002-s2-hp/README.md`.

Clean run `wp002-s2-clean1-b68b2ac` used the committed TOOL-004 launcher (sha256 matched `3c037fd0…1122`), a fresh `git -c http.sslBackend=openssl clone` and a detached checkout of `b68b2ac`:

| Command | Exit | Outcome |
|---|---|---|
| `python tools/check_session_briefs.py` | 0 | `SESSION_BRIEFS=PASS packages=36 briefs=144` |
| `python tools/run_wp_tests.py WP-002` | 0 | `discovered=92 executed=92 skipped=0` |
| `python tools/local_check.py --require-clean` | 0 | run `20261201T044103Z-b4f01cf62b04`, schema 0.5, `ACCEPTANCE_CANDIDATE`, dirty False, tests 370/370 in 121.562 s, `timeout_seconds` 600 |
| `python tools/verify_local_run.py artifacts/gates/20261201T044103Z-b4f01cf62b04 --check-current-source` | 0 | `LOCAL_EVIDENCE=PASS; not independent approval` |

The host was exclusive for the whole run (`overlap_during_run=False`) and the scratch clone was deleted. The source fingerprint is identical to the S1 clean run `20261201T043228Z-618d13d8ef77`. Governance traceability on the reviewed tree is `INCONCLUSIVE` with 0 errors and AMB-001..019 open, which is the expected state while human decisions are pending.

The tests step took 121.6 s (S1: 124.2 s). Both exceed the old 120 s cap, which confirms the DEC-011 timeout raise was needed. Both are far below the 300 s stop rule.

In the sandbox, S2 byte-checked all seven retained gate runs (six S1, one S2): each `manifest.sha256` matches the manifest bytes, all 8 log files per run match their recorded digests and sizes, and each `manifest.schema.json` matches `manifest_schema_sha256`.

## 2. Top-priority items from the handoff

### 2.1 DEC-011 addendum 1: the governance.py `LOCAL_RUN_SCHEMAS` exception

- S2 diffed `src/axiomlint/governance.py` at `b68b2ac` against main `bf5a8e2` (the DEC-008-authorized bytes, sha256 `1fe471e…`). The only change is the `LOCAL_RUN_SCHEMAS` line, which adds `"0.4": "local-run-0.4"` and `"0.5": "local-run"`. The addendum is satisfied in fact.
- The test that is supposed to guard this (`test_governance_py_differs_from_dec008_bytes_only_in_the_map`) never compares against the DEC-008 bytes. Adversarial case C04 adds a further map entry, rewrites the DEC-011 row in place, and both the checker and that test pass → **FIND-WP002-S2-003**.
- Retained 0.2/0.3/0.4 manifests validate under their pinned schemas (part of the 92 WP-002 tests, passed on the HP). `schemas/local-run-0.4.schema.json` is byte-identical to the 0.4 schema at main.

### 2.2 DEC-011 addendum 2: supersession chains (the checker judges changes to itself)

S2 recomputed the chain digests from Git: DEC-008 digests `1fe471e…`, `7224dcdb…`, `1bccbcbc…` and head digests `99e47d08…`, `82da82a7…`, `8addba0c…` match DEC-008/DEC-011 JSON, the chain entries and the S1 snapshot. `schemas/wp001-supersessions-0.1.schema.json` is byte-identical to the 0.1 schema at main, and DEC-008's JSON is unchanged from main.

Adversarial results (HP run `wp002-s2-adv2-b68b2ac`, 20 cases, each with a control):

| Case | Mutation | Checker | Expected by addendum | Finding |
|---|---|---|---|---|
| C00 | none (control) | PASS | PASS | — |
| C01 | roll a file back to its DEC-008 bytes via a new approved link | FAIL "cyclic or no-op" | should be representable | 006 |
| C02 | roll a file back to its S1 bytes, drop the entry | FAIL "scope has no matching supersession" | should be representable | 006 |
| C03 | rewrite DEC-008 in place to authorize a frozen standard | **PASS** | FAIL (append-only, forged) | 002 |
| C04 | extra governance.py edit, DEC-011 row rewritten | **PASS** (unit test also passes) | FAIL | 003 |
| C05 | checker neutered (`compare_snapshot` returns `[]`) | **PASS**; tests: 34 of 83 fail | caught only by tests | 005 |
| C06 | malformed approved authority, scope never used | **PASS** | FAIL | 004 |
| C07 | same, schema-valid (control) | FAIL | FAIL | — |
| C08 | chain skips a malformed intermediate authority | **PASS** | FAIL (skipped link) | 004 |
| C09 | same skip, valid intermediate (control) | FAIL | FAIL | — |

The checker correctly rejects broken, skipped (with valid records), unused and unenumerated cases. Its weak points are that the authority records themselves are mutable and unpinned (C03, C04), fail-open handling of malformed records (C06, C08), self-judgement (C05), and no way to record a rollback (C01, C02).

### 2.3 600 s timeout and `timeout_seconds` verification

`tools/local_check.py:30` sets tests to 600 s and the other commands to 120 s. Every 0.5 row records `timeout_seconds`, and the verifier checks it and `wall_seconds ≤ timeout`. Cases: T00 control PASS; T01 (601 s, resealed) FAIL as intended; T02 (wall 450 s) PASS, so the 300 s stop rule is not enforced → **FIND-WP002-S2-009**; T03 (future gate at 900 s) makes the unmodified retained run FAIL, and T04 (constant and manifest both 100000 s) PASS → **FIND-WP002-S2-008**. DEC-011 item 2 (cache) was not used; DEC-011 records why with the diagnostic timing run, which S2 accepts.

### 2.4 DEV-004 (baseline rules location)

DEV-004 is OPEN, D3, blocking gate G0, and records that baseline rules live in `governance/requirements/baseline-history.json` and `src/axiomlint/traceability.py` instead of the frozen `governance/standards/requirements-and-baselines.md`, as APR-006 ruling 1 directed. S2 confirms the standard is unchanged from main (no `governance/standards/` file differs between `bf5a8e2` and `b68b2ac`) and that the deviation is disclosed, not hidden. No new finding. Under the methodology, a D3 carries only with explicit policy-approved disposition, so DEV-004 needs a principal disposition before S4. It is also the context for FIND-WP002-S2-002: the rules that matter now sit in mutable records, not frozen bytes.

## 3. Independent ambiguity audit of the requirements

The original acceptance clause requires an independent ambiguity audit. The S1 author's review explicitly is not that audit. Method: S2 read clauses directly from `docs/reference/axiomlint-plan.md` in 16 sections and searched all 165 rows of `governance/requirements/requirements.json` (statement, acceptance, title) for each clause. It also read every row statement for untestable wording. This was a sample, not an exhaustive clause inventory.

| Plan section (sample) | Result |
|---|---|
| Executive decision / Immediate starting set | REQ-FUNC-001 uses "small" and "compact" with no bound and no AMB entry (007) |
| Sandbox and hostile-code policy | "explicit syscall/container policy" missing from REQ-SAFE-002 (001); REQ-SAFE-003 "unsafe" unbounded (007) |
| Calibration and abstention | REQ-FUNC-006 closes the plan's open "such as" list (010); REQ-BENCH-004 faithful |
| WP-006 Safe runner | "signal handling" not carried (001); locale/timezone/audit log carried (REQ-SAFE-006) |
| Acceptance decision | four mandatory clauses missing (plan:630, 631, 633, 637) (001); REQ-BENCH-020 keeps "acceptable" quoted, with an open AMB |
| Soundness discipline, Privacy and licensing | no omission found in the sampled clauses; offline/telemetry-off carried (REQ-PRIV-002) |
| Product claims, Audit independence, Primary question | no omission found in the sampled clauses; REQ-BENCH-016 "strongest" unbounded (007) |
| Phase gates | G1/G5/G6/G8 gate-specific conditions folded into the generic REQ-GOV-011 (001) |
| WP-002 | rollback "retain rejected drafts" not carried (001); REQ-TRACE-005 covers prior baseline bytes and history |
| WP-019, WP-025 | carried (REQ-EVID-019; calibration/abstention rows) |
| WP-035 | "novice and expert walkthroughs" and "offline mode documented" not carried (001) |
| Repository layout | REQ-GOV-012 "too large for Git" unbounded (007) |
| Work-package rules (Rollback fields) | only WP-003's rollback is a requirement (REQ-SAFE-004); REQ-GOV-006 checks only that the field exists (001) |

Untestable-wording checker: the brief names safe, rigorous, fast, complete and calibrated. Only "fast" is in `VAGUE_TERMS`. HP cases A01–A03 show that those words, inflected forms of listed words, and listed words in acceptance text all go unflagged; control A04 is flagged → **FIND-WP002-S2-007**.

Requirement status: 22 rows are `IMPLEMENTED`, set by the S1 author (including REQ-TRACE-001..006 for this package). `requirements-and-baselines.md:5` says IMPLEMENTED is not independently VERIFIED, so this is not a promotion. S2 does not verify those rows beyond the checks in this report.

Reverse traces: every row's `package` exists, cited headings exist, and no mandatory row lacks a source (the checker shows 0 errors and S2 found no counterexample). Traceability completeness is not implementation correctness; S2 makes no claim about the correctness of the 142 DRAFT rows.

## 4. Standards crosswalk against primary sources

S2 checked every version fact in `docs/assurance-case/standards-crosswalk.md` against the primary source on 2026-11-30/12-01:

| Claim | Primary source | Result |
|---|---|---|
| SSDF SP 800-218 v1.1 final | [NIST SSDF project](https://csrc.nist.gov/projects/ssdf) | correct ("Version 1.1 ... final"). The practice list (no PW.3) was not checked line by line against the PDF; S2 records this as unverified, not as a finding |
| SP 800-218r1 ipd = SSDF v1.2, December 2025, draft | [NIST SP 800-218 Rev. 1 ipd](https://csrc.nist.gov/pubs/sp/800/218/r1/ipd) | correct: 17 Dec 2025, comments closed 30 Jan 2026, still a draft |
| SARIF 2.1.0 OASIS Standard 27 Mar 2020 + Errata 01 28 Aug 2023 | [OASIS SARIF v2.1.0](https://www.oasis-open.org/standard/sarifv2-1-os/) | correct |
| SLSA v1.2 approved, Build + Source tracks; Source L1–L4 titles | [SLSA v1.2](https://slsa.dev/spec/v1.2/), [source requirements](https://slsa.dev/spec/v1.2/source-requirements) | correct (Version controlled, History & Provenance, Continuous technical controls, Two-party review) |
| SLSA v1.1 retired, Build track only L0–L3 | [SLSA v1.1 levels](https://slsa.dev/spec/v1.1/levels) | correct ("Status: Retired"; "Version 1.2 is the current version") |
| in-toto attestation v1.2, Statement `_type` `https://in-toto.io/Statement/v1` | [in-toto attestation releases](https://github.com/in-toto/attestation/releases) | correct (v1.2.0 is the latest release) |
| SPDX 3.0.1 current; 3.1 is a release candidate | [SPDX spec releases](https://github.com/spdx/spdx-spec/releases) | correct (3.0.1 released 17 Dec; v3.1-RC1 is a pre-release; no 3.1 final) |
| CycloneDX 1.7 released 2025-10-21 = ECMA-424 2nd ed. (Dec 2025); 1.6 = 1st ed. (Jun 2024) | [ECMA-424](https://ecma-international.org/publications-and-standards/standards/ecma-424/), [CycloneDX releases](https://github.com/CycloneDX/specification/releases) | correct. Note: patch releases 1.7.1 and 1.7.2 exist; "1.7" stays accurate for the minor version |
| OWASP ASVS 5.0.0, 30 May 2025 | [OWASP ASVS releases](https://github.com/OWASP/ASVS/releases) | correct |

No row claims compliance, conformance or certification (lines 7 and 147 disclaim it, and a search for "complian|conforman|certif" finds only those disclaimers). Draft standards (SSDF 1.2, SPDX 3.1-RC) are marked OPTIONAL and nothing depends on them, so no draft is silently promoted. SLSA v1.2 as the governing target follows APR-006 ruling 4, with AMB-004 open so the principal can override. The SLSA mapping does not overclaim: Build L1 is NOT_IMPLEMENTED because no provenance document exists. No crosswalk finding.

## 5. Scope inventory

`git diff --stat bf5a8e2 b68b2ac` over code, schemas, tests, standards, charter and approvals shows 21 files. All are inside APR-006 and DEC-010/011 scope: `cli.py` (APR-006 ruling 2), `traceability.py`, the one-line `governance.py` change (addendum 1), the delivery checker and its test (addendum 2), `local_check.py` and `verify_local_run.py` (DEC-011 ruling 3), new or bumped schemas with predecessor bytes preserved, and new WP-002 tests. No `governance/standards/` or `governance/charter/` file changed relative to main. Requirement schema 0.1 and the prior `requirements.json` baseline are byte-preserved (APR-006 ruling 3).

## 6. Findings

Full records: `governance/audits/WP-002/S2-findings.json`.

| ID | Sev | Title |
|---|---|---|
| FIND-WP002-S2-001 | D2 | Requirement register drops mandatory plan clauses; coverage is checked per heading, not per clause |
| FIND-WP002-S2-002 | D2 | DEC-011 addendum 2 append-only constraint not enforced: rewriting DEC-008 in place passes |
| FIND-WP002-S2-003 | D3 | The addendum-1 narrowness test does not compare governance.py with the DEC-008 bytes |
| FIND-WP002-S2-004 | D3 | Schema-invalid authority records are skipped, which hides a skipped chain link |
| FIND-WP002-S2-005 | D3 | The delivery checker judges supersessions of itself; no oracle outside the chain |
| FIND-WP002-S2-006 | D3 | A rollback to earlier approved bytes cannot be recorded without rewriting history |
| FIND-WP002-S2-007 | D3 | Untestable-wording check misses the brief's words and several real register wordings |
| FIND-WP002-S2-008 | D3 | Timeout verification uses the current code constant; historical 0.5 runs stop verifying after a change |
| FIND-WP002-S2-009 | D4 | The 300 s stop rule is not enforced by any tool and its test is tautological |
| FIND-WP002-S2-010 | D4 | REQ-FUNC-006 turns the plan's open list of abstention reasons into a closed list |

## 7. Criteria assessment

| Criterion | S2 assessment |
|---|---|
| Original: register with source, rationale, verification method, owner, status and bidirectional traceability | Met structurally; reproduced on the HP |
| Original: no orphan mandatory requirements | Met for rows; not met for clauses (001) |
| Original: independent ambiguity audit | Performed in section 3 of this report |
| WP-002-AC-01 positive | Partly met (001) |
| WP-002-AC-02 negative | Met for the cases tested; WP-002 negative tests pass on the HP |
| WP-002-AC-03 semantic | Partly met (007, 010) |
| WP-002-AC-04 change control | Met for the requirement baseline (prior bytes and history retained; A01–A03 show unrecorded edits fail). The related WP-001 supersession mechanism has gaps (002, 004, 006) |

## 8. Limitations

- The ambiguity audit is a clause sample of 16 sections, not an exhaustive inventory. More dropped clauses may exist; FIND-001 asks for a mechanism rather than relying on this list.
- Adversarial run adv1 had a harness defect in its unit-test sub-steps; it is kept as a failed attempt and adv2 repeats all cases with the fix. Checker outcomes were identical in both.
- Independence is that of a separate agent context, not a separate person or organization; same orchestrator and host user.
- No hosted CI, push of product code, installation or credential access was used. Standards checks used public web pages on the dates above.

## 9. Next stage

Successor: WP-002-S3 (remediation) by an owner and context to be named by the principal or the orchestrator under AMD-002. S3 must resolve both D2 findings and dispose of every D3/D4 explicitly, and its delta must be reviewed by a context separate from the S3 author. This report is not S4 closure and grants no G0 readiness.
