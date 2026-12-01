# WP-002 S1 file-level declaration

Status: AUTHOR PROPOSAL AWAITING SCOPE APPROVAL. Not approved by its author.
Package: WP-002 Requirements and standards crosswalk. Stage: S1 Implementation.
Frozen brief: `governance/session-briefs/WP-002/S1.md`. Package declaration:
`governance/work-packages/WP-002.md` (unchanged by this session).

## Entry identity

- Branch `wp/WP-002-S1`, created from `5b820578af66f542c3468f9d68d7e228b6426c11`
  (`gov/amd-003-hp-host`, parents `a561db0` and `cf59466`). That branch is
  itself under independent review; if the review changes it, this branch is
  rebased and the entry baseline is re-run.
- Author: the WP-002 S1 implementation subagent working for `/root`. It is the
  same author lineage as the AMD-003 drafting work and is not independent.
- Entry baseline on the HP host, run `wp002-s1-entry-5b82057`, fresh clone of
  `5b82057`, clean: session briefs PASS (36 packages, 144 briefs); WP-002
  targeted suite BLOCKED as expected (no `test_wp_002_*.py`); DEVELOPMENT gate
  PASS with 255 tests. Source fingerprint
  `76de418c3047fbe1a556ab09739766ac66b7c639b2ca62cae2a63bacc805d2ba`, manifest
  SHA-256 `398bcc16557c769f923c1586e24434eeba24f7b597b3feeacc15f3949643677c`.
  Raw outputs: `governance/evidence/wp002-s1-hp/`.
- Disclosure: during entry reading the author ran
  `python3 tools/check_wp001_delivery.py` once in the Linux authoring sandbox
  to learn which files are frozen. That was an observation only. The task
  limits the sandbox to `py_compile`, so it is not evidence and is not cited
  as a result.

## Authority and boundaries

APR-004 activated WP-002 S1. AMD-003/APR-005 make the HP desktop an authorized
verification host. The task instruction from `/root` authorizes pushing the
`wp/WP-002-S1` branch to GitHub as source control only; no PR, no merge to
`main`, no hosted CI. No package installs are needed. The gate stays
network-free. This session does not claim S2, readiness, closure, G0 or any
standards compliance or certification.

## Scope: files

Create:

| Path | Purpose |
|---|---|
| `governance/requirements/traceability.json` | Bidirectional trace: every plan heading to requirements or a NON_NORMATIVE reason; requirement forward rows; package reverse rows; evidence reverse index; ambiguity links |
| `governance/requirements/ambiguity-review.md` | Author ambiguity review; each vague clause gets an `AMB-` entry with options and `OPEN_HUMAN_DECISION`. The independent ambiguity audit stays with S2 |
| `governance/requirements/baselines/requirements-0.1.json` | Exact bytes of the entry `requirements.json` (prior baseline) |
| `governance/requirements/baseline-history.json` | Baseline versions, digests, source commit, status, decision history and per-ID change entries |
| `docs/assurance-case/standards-crosswalk.md` | Versioned crosswalk with primary-source URLs (below) |
| `schemas/requirement-0.1.schema.json` | Byte copy of the entry requirement schema, kept for the prior baseline |
| `schemas/traceability.schema.json`, `schemas/baseline-history.schema.json` | Structural schemas within the existing validator vocabulary |
| `src/axiomlint/traceability.py` | Traceability and baseline checker |
| `tests/test_wp_002_traceability.py`, `tests/test_wp_002_baseline.py` | Package suite |
| `governance/evidence/wp002-s1-hp/` | Launcher, README and raw HP runs |
| `governance/approvals/APR-006-wp002-s1-scope.md` | The approver's decision on this declaration, recorded as given |
| `governance/execution/WP-002/S1/record.json`, `handoff.md` | S1 record and handoff |

Modify:

| Path | Change |
|---|---|
| `governance/requirements/requirements.json` | Expand from 16 seeds to an estimated 110-140 requirements drawn from every plan section. Seed IDs keep their title, package, status, source, rationale, owner, verification and evidence; they only gain the new 0.2 fields. No ID is reused or renumbered |
| `schemas/requirement.schema.json` | 0.1 to 0.2: adds `category`, `obligation` (MANDATORY/OPTIONAL), `statement`, `verification_method` (TEST/INSPECTION/ANALYSIS/DEMONSTRATION/REVIEW), `acceptance`, `human_decision` (NONE/REQUIRED) and `source_sections`. The frozen `governance.py` then enforces them structurally |
| `src/axiomlint/cli.py` | `governance check` also runs the traceability checker and reports `traceability`, `traceability_errors` and `open_human_decisions`. Exit stays 1 on any error. `approval_or_closure` stays false |
| `governance/registers/tools.json`, `evidence.json`, `risks.json`, `decisions.json` | TOOL-004 launcher (PENDING); WP-002 S1 evidence items; the risks below; decision records for the choices below |
| `governance/sessions/index.json`, `governance/STATE.md`, `README.md` | Truthful S1 status: S1 author delivery complete, awaiting S2 |

Not modified, on purpose:

- `src/axiomlint/governance.py`, `authority.py`, every `governance/standards/*.md`,
  templates, charter files and the other WP-001 S1 snapshot files. They are
  byte-frozen by `tools/check_wp001_delivery.py`. A change needs a supersession
  backed by a ratified amendment, and APR-005 does not cover WP-002 content.
  Adding any new file under `governance/standards/` also breaks the snapshot,
  because the snapshot uses a glob there.
- The brief lists `governance/standards/requirements-and-baselines.md` as a
  planned location. It already exists and is frozen. This session leaves it
  unchanged. The baseline and replacement rules it calls for live in
  `baseline-history.json` and are enforced by the checker. That is a deviation
  from the planned location; the approver should accept or reject it.
- `governance/work-packages/WP-002.md`, the `requirements` lists in
  `governance/work-packages/index.json` and the session briefs. The brief
  catalogue binds them. Package-to-requirement reverse links go in
  `traceability.json`, and the checker confirms they include each package's
  governing seed list from the index.

## Checker behaviour (WP-002-AC-01 to AC-04)

`check_traceability(root)` returns errors plus a verdict. `PASS` means no
errors and no open human decisions. `INCONCLUSIVE` means no errors but some
requirements are DRAFT with `human_decision: REQUIRED` and an open `AMB-`
entry; that blocks any claim that those requirements are approved. `FAIL`
means one or more errors. The checker fails on:

1. duplicate requirement IDs, duplicate AMB IDs, duplicate plan-section rows;
2. a mandatory requirement with no plan source section, no owning package, an
   owner that is empty or a placeholder (TBD, PENDING, TODO, UNASSIGNED,
   NONE), or no verification method or acceptance text (orphan or missing owner);
3. a `package` or reverse-link package that is not in the work-package index;
4. a missing reverse link: a requirement absent from its package's reverse row,
   a reverse row naming a requirement that does not point back, or an index
   seed requirement missing from the package row;
5. orphan evidence: a trace evidence entry not claimed by any requirement, or
   a requirement evidence path absent from the evidence index;
6. deleted evidence: an evidence path that no longer exists, unless the
   baseline history declares the removal;
7. untestable wording: vague terms in a mandatory statement (for example
   appropriate, adequate, sufficient, reasonable, acceptable, meaningful,
   practical, when practical, where supported, where available, leading,
   robust, user-friendly, fast, easy, as needed), unless the requirement is
   DRAFT with `human_decision: REQUIRED` and an open AMB entry that names it and
   is listed in `ambiguity-review.md`. A non-DRAFT status on such a
   requirement fails, so ambiguity cannot be approved by inference;
8. plan coverage: a plan heading with neither requirements nor a
   NON_NORMATIVE reason, or a trace `plan_sha256` that differs from the pinned
   plan digest;
9. change control: the prior baseline file differs from its recorded digest;
   a prior ID is missing without a RETIRED entry; a prior row changed without a
   MODIFIED entry that binds old and new row digests; a retired ID is reused;
   the current file digest differs from the history's current entry.

The checker reads only repository files, makes no network calls and executes
nothing from the subject.

## Requirements content plan

Categories: functional, security, evidence, privacy, accessibility,
interoperability, reproducibility, performance, benchmark, governance,
licensing, safety, semantics. Each new row names its originating plan
section(s), rationale, owner (Michael Maillet, the declared package owner),
owning package (WP-001 to WP-036), verification method and acceptance
evidence. New rows are `DRAFT` with empty evidence unless real evidence already
exists, which is then cited. DRAFT means not approved. IMPLEMENTED is not
VERIFIED. Expected human decisions include: the "practically meaningful gain"
threshold, the "acceptable" abstention rate, "when practical" Z3/cvc5 cross
checking, "Windows ... where supported", the "leading LLMs" comparator set,
"concurrency where supported", "energy proxy where available", report
accessibility targets and "actionable" failure messages.

## Standards crosswalk plan

Versions are fixed to primary sources checked on 2026-11-30:

- NIST SSDF: SP 800-218 v1.1, final, February 2022 (practices PO, PS, PW,
  RV) at [NIST CSRC](https://csrc.nist.gov/projects/ssdf). SP 800-218 Rev. 1
  (SSDF 1.2) is an Initial Public Draft from December 2025 at
  [NIST SP 800-218r1 ipd](https://csrc.nist.gov/pubs/sp/800/218/r1/ipd) and is
  labelled DRAFT, optional.
- SARIF 2.1.0 OASIS Standard plus Errata 01 at
  [OASIS](https://www.oasis-open.org/standard/sarifv2-1-os/).
- SLSA: the task names v1.1, which
  [slsa.dev](https://slsa.dev/spec/v1.1/levels) now marks Retired, with v1.2
  current ([SLSA v1.2](https://slsa.dev/spec/v1.2/), Build and Source tracks).
  The crosswalk maps both and raises an AMB decision on which version governs.
  Local unsigned hashes reach no SLSA Build level.
- in-toto Attestation Framework per
  [in-toto/attestation](https://github.com/in-toto/attestation/blob/main/spec/README.md)
  (Statement `https://in-toto.io/Statement/v1`).
- SPDX 3.0.1 (December 2024) at [SPDX 3.0.1](https://spdx.github.io/spdx-spec/v3.0.1/),
  SPDX 2.3, and ISO/IEC 5962:2021 = SPDX 2.2.1 at
  [ISO](https://www.iso.org/standard/81870.html). SPDX 3.1-RC1 is a release
  candidate, labelled DRAFT.
- CycloneDX 1.7 (October 2025, ECMA-424 2nd edition) and 1.6 (ECMA-424 1st
  edition) at [CycloneDX](https://www.cyclonedx.org/specification/overview/).
- OWASP ASVS 5.0.0 (May 2025) at [OWASP ASVS](https://asvs.owasp.org/),
  OPTIONAL and applicable only to a future web surface (DEFER-listed).

Each row says MAPPED-DESIGN, PARTIAL, NOT_IMPLEMENTED or NOT_APPLICABLE. None
says compliant. The crosswalk also maps the repository's own standards.

## Risks

| Risk | Mitigation |
|---|---|
| Test-step timeout: the gate allows 120 s per command and the entry run took 100.7 s | WP-002 tests use in-memory fixtures and a single read-only pass over the real repository, with no full-tree copies. Measured on HP. If the margin falls below about 10 s, stop and report rather than change the timeout |
| Breaking the WP-001 frozen snapshot | No edits to frozen files, nothing new under `governance/standards/`, checked by the gate |
| Breaking the brief catalogue | No edits to WP-002.md, briefs or index requirement lists, checked by `check_session_briefs.py` |
| Derived requirements read as approved | All new rows DRAFT; human decisions INCONCLUSIVE; record says author-derived |
| Crosswalk read as compliance | Status words exclude "compliant"; draft and optional standards labelled |
| Upstream branch changes after review | Rebase on instruction and re-run all HP checks |
| Self-review | S2 must be a separate context; this session sets no independent field to true |

## Test and evidence plan

Package suite, about 25-35 tests: positive (real repository passes, coverage
complete, reverse links consistent); negative (one mutation per failure mode
in items 1-9 above); inconclusive (a vague requirement with an open AMB entry
gives INCONCLUSIVE without failing; the same row marked IMPLEMENTED fails); and
change control (baseline digest, silent drop, silent modification, ID reuse,
declared retirement passing).

HP runs, all through `hp-run-wp002.ps1` with a fresh clone of the pushed
commit: one dev run per pushed implementation increment (briefs, WP-002
suite, gate), then a clean run on the final S1 commit (`--require-clean` and
`verify_local_run.py --check-current-source`). Every run, including failures,
is unpacked under `governance/evidence/wp002-s1-hp/runs/`. The sandbox does
only `py_compile`.

## Acceptance mapping

| Criterion | S1 evidence planned |
|---|---|
| WP-002-AC-01 every mandatory clause has owner, verification method and source | `requirements.json`, `traceability.json`, positive tests, HP gate output showing `traceability` with zero errors |
| WP-002-AC-02 duplicate IDs, orphan evidence, nonexistent packages and missing reverse links fail | Negative tests in `test_wp_002_traceability.py`, HP WP-002 suite log |
| WP-002-AC-03 ambiguous requirements flagged for human resolution | `ambiguity-review.md`, AMB rows, inconclusive tests, gate verdict INCONCLUSIVE with open-decision count |
| WP-002-AC-04 replaced baseline keeps prior version and decision history | `baselines/requirements-0.1.json`, `baseline-history.json`, change-control tests |
| Original clause: register with source, rationale, verification, owner, status, bidirectional traceability; no orphan mandatory requirements; independent ambiguity audit | AC-01 to AC-04 evidence. The independent ambiguity audit is not claimed by S1 and is left to S2 |

## Exit

S1 ends with a distinct commit carrying `record.json`, `handoff.md` and the
status update ("S1 author delivery complete, awaiting S2"), pushed to
`wp/WP-002-S1`. DEV-003 still blocks WP-002 closure. Nothing here closes it.
