# Standards crosswalk

Status: WP-002 S4 closure candidate, written by the WP-002 author. Independently
checked against primary sources in the S2 audit (`governance/audits/WP-002/S2-report.md`,
section 4, commit `522a969`). Not yet approved: it becomes the frozen crosswalk
only through the principal's WP-002 closure decision, at the digest named in
`governance/closures/WP-002.md`.

This document maps AxiomLint requirements and controls to external standards.
It does not claim conformance, compliance or certification against any
standard. A mapping only says which requirement covers which part of a
standard and how far the current repository goes.

## Mapping status values

| Status | Meaning |
|---|---|
| MAPPED-DESIGN | A requirement covers the item. It is designed or partly built. Nobody has independently verified it. |
| PARTIAL | Some of the item is covered. The gap is written down. |
| NOT_IMPLEMENTED | A requirement covers the item, but nothing is built yet. |
| NOT_APPLICABLE | The item is out of scope, and the reason is given. |
| OPTIONAL | A draft or optional standard. It is tracked for information only and nothing depends on it. |

Requirement IDs refer to `governance/requirements/requirements.json`
(baseline 0.2, DRAFT until the WP-002 closure decision; see
`governance/requirements/baseline-history.json`).

## Versions checked

All versions below were checked against the primary sources on 2026-11-30.

| Standard | Governing version | Status at source | Primary source |
|---|---|---|---|
| NIST SSDF | SP 800-218 Version 1.1 (February 2022) | Final | [NIST SSDF project](https://csrc.nist.gov/projects/ssdf), [SP 800-218 PDF](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-218.pdf) |
| NIST SSDF 1.2 | SP 800-218r1 Initial Public Draft (December 2025) | Draft, OPTIONAL | [SP 800-218 Rev. 1 ipd](https://csrc.nist.gov/pubs/sp/800/218/r1/ipd) |
| SARIF | 2.1.0 OASIS Standard (27 March 2020) plus Errata 01 (28 August 2023) | OASIS Standard | [OASIS SARIF v2.1.0](https://www.oasis-open.org/standard/sarifv2-1-os/), [SARIF 2.1.0 specification](https://docs.oasis-open.org/sarif/sarif/v2.1.0/os/sarif-v2.1.0-os.html) |
| SLSA | v1.2 (Build and Source tracks) | Approved; governing target per APR-006 ruling 4 | [SLSA v1.2](https://slsa.dev/spec/v1.2/), [SLSA v1.2 source requirements](https://slsa.dev/spec/v1.2/source-requirements) |
| SLSA v1.1 | v1.1 | Retired; kept as a historical mapping only | [SLSA v1.1 levels](https://slsa.dev/spec/v1.1/levels) |
| in-toto Attestation Framework | v1.2 (Statement `_type` `https://in-toto.io/Statement/v1`) | Current | [in-toto attestation spec](https://github.com/in-toto/attestation/blob/main/spec/README.md) |
| SPDX | 3.0.1 (2024-12-17); 2.3 (2022) still widely used; ISO/IEC 5962:2021 = SPDX 2.2.1 | Current release | [SPDX 3.0.1](https://spdx.github.io/spdx-spec/v3.0.1/), [SPDX changelog](https://github.com/spdx/spdx-spec/blob/develop/CHANGELOG.md), [ISO/IEC 5962:2021](https://www.iso.org/standard/81870.html) |
| SPDX 3.1 | 3.1 release candidate | Pre-release, OPTIONAL | [SPDX spec releases](https://github.com/spdx/spdx-spec/releases) |
| CycloneDX | 1.7 (released 2025-10-21; ECMA-424 2nd edition, December 2025). 1.6 = ECMA-424 1st edition (June 2024) | Current release | [CycloneDX specification overview](https://www.cyclonedx.org/specification/overview/), [ECMA-424](https://ecma-international.org/publications-and-standards/standards/ecma-424/), [CycloneDX specification repository](https://github.com/cyclonedx/specification) |
| OWASP ASVS | 5.0.0 (30 May 2025) | Stable; OPTIONAL for AxiomLint | [OWASP ASVS](https://asvs.owasp.org/), [ASVS repository](https://github.com/OWASP/ASVS) |

The plan and the WP-002 brief name "SLSA 1.1". SLSA v1.1 is now marked
Retired at its source, so APR-006 ruling 4 makes v1.2 the governing target.
The principal can still override that choice through AMB-004 (REQ-TRACE-007).

## NIST SSDF 1.1 (SP 800-218)

Practice groups: Prepare the Organization (PO), Protect the Software (PS),
Produce Well-Secured Software (PW), Respond to Vulnerabilities (RV).

| Practice | AxiomLint coverage | Requirements | Status |
|---|---|---|---|
| PO.1 Define security requirements for software development | Charter, ratified standards and a requirement register traced to every plan section | REQ-GOV-009, REQ-TRACE-001, REQ-TRACE-002 | MAPPED-DESIGN |
| PO.2 Implement roles and responsibilities | Named owner on every requirement and register item; author, reviewer and principal kept separate | REQ-GOV-001, REQ-GOV-003, REQ-TRACE-001 | MAPPED-DESIGN |
| PO.3 Implement supporting toolchains | Pinned local tools, a tool register and the local gate. Hosted CI is prohibited (AMD-001) | REQ-LOCAL-001, REQ-ENV-001, REQ-EVID-003 | PARTIAL: the tool register is open; isolated pinned installs exist only for the approved HP host (APR-005) |
| PO.4 Define and use criteria for software security checks | Phase gates, acceptance criteria and evidence levels | REQ-GOV-011, REQ-TEST-001 | MAPPED-DESIGN |
| PO.5 Implement and maintain secure environments | Subject code is never executed; a sandbox is required before execution is enabled | REQ-SAFE-001, REQ-SAFE-002 | NOT_IMPLEMENTED: execution sandbox (WP-006) |
| PS.1 Protect all forms of code from unauthorized access and tampering | Git history and digests in evidence manifests | REQ-EVID-002, REQ-PRIV-004 | PARTIAL: no signing; branch protection is not part of this repository |
| PS.2 Provide a mechanism for verifying software release integrity | Release digests and provenance planned for WP-034 and WP-036 | REQ-INTEROP-004, REQ-RELEASE-001 | NOT_IMPLEMENTED |
| PS.3 Archive and protect each software release | Evidence retention and release archive planned | REQ-RELEASE-002, REQ-TRACE-005 | NOT_IMPLEMENTED |
| PW.1 Design software to meet security requirements and mitigate security risks | Threat model in `docs/assurance-case/threat-model.md` | REQ-SEC-001, REQ-SEC-005 | PARTIAL |
| PW.2 Review the software design | Independent S2 review of every session | REQ-GOV-001, REQ-GOV-014 | MAPPED-DESIGN |
| PW.4 Reuse existing, well-secured software | Free/open-source stack with licence checks | REQ-LIC-001, REQ-SEC-009 | PARTIAL |
| PW.5 Create source code by adhering to secure coding practices | Engineering standard, static checks in the local gate | REQ-TEST-001 | MAPPED-DESIGN |
| PW.6 Configure the compilation, interpreter and build processes | Pinned interpreter and tools, recorded environment fingerprints | REQ-ENV-001, REQ-REPRO-004, REQ-EVID-003 | PARTIAL |
| PW.7 Review and/or analyze human-readable code | AxiomLint's own purpose; also S2 review of AxiomLint code | REQ-GOV-014, REQ-FUNC-003 | PARTIAL |
| PW.8 Test executable code | Positive, negative and inconclusive tests per package on the local gate | REQ-TEST-001, REQ-TEST-002 | MAPPED-DESIGN |
| PW.9 Configure software to have secure settings by default | Subject execution disabled by default; trusted-input-only inventory | REQ-SAFE-001, REQ-PRIV-002 | MAPPED-DESIGN |
| RV.1 Identify and confirm vulnerabilities on an ongoing basis | Risk register; dependency monitoring not built | REQ-SEC-009, REQ-SEC-003 | NOT_IMPLEMENTED |
| RV.2 Assess, prioritize and remediate vulnerabilities | Risk register with severity and blocking gate | REQ-GOV-007, REQ-SEC-010 | PARTIAL |
| RV.3 Analyze vulnerabilities to identify their root causes | Not planned before release work | REQ-SEC-010 | NOT_IMPLEMENTED |

SSDF 1.2 (SP 800-218r1, Initial Public Draft) is OPTIONAL. It is a draft and
does not change any of the statuses above.

## SARIF 2.1.0

| Item | AxiomLint coverage | Requirements | Status |
|---|---|---|---|
| Findings as SARIF `result` objects in a `run` | Review findings export | REQ-INTEROP-001 | NOT_IMPLEMENTED (WP-024) |
| `tool.driver` identifies the producer and its rules | Exporter names AxiomLint, version and rule IDs | REQ-INTEROP-001 | NOT_IMPLEMENTED |
| `level` and `kind` carry the outcome | AxiomLint evidence status (E0–E6, INCONCLUSIVE, UNSUPPORTED) must be kept in a property bag, not squeezed into `level` | REQ-FUNC-013, REQ-INTEROP-001 | NOT_IMPLEMENTED |
| Locations and artifacts with hashes | Findings point to source locations and file digests | REQ-INTEROP-001, REQ-EVID-002 | NOT_IMPLEMENTED |
| Schema validation of the output | Exported logs checked against the SARIF 2.1.0 schema | REQ-INTEROP-001, REQ-FUNC-016 | NOT_IMPLEMENTED |
| Stable output | Same input gives byte-identical SARIF | REQ-INTEROP-002 | NOT_IMPLEMENTED |

## SLSA v1.2 (governing)

| Track and level | Requirement at source | AxiomLint position | Status |
|---|---|---|---|
| Build L0 | No guarantees | Current state of the repository | — |
| Build L1 | Provenance exists | Local runs record hashes and environment fingerprints, but there is no SLSA provenance document | NOT_IMPLEMENTED |
| Build L2 | Hosted build platform, signed provenance | Conflicts with the local-only rule (AMD-001); would need a principal decision | NOT_APPLICABLE until decided |
| Build L3 | Hardened build platform | As L2 | NOT_APPLICABLE until decided |
| Source L1 | Version controlled | Git repository on GitHub | PARTIAL: met as a fact, not assessed against the track |
| Source L2 | History and provenance | Git history kept; no source provenance attestations | NOT_IMPLEMENTED |
| Source L3 | Continuous technical controls | Not configured | NOT_IMPLEMENTED |
| Source L4 | Two-party review | Independent S2 review is a process control, not an enforced technical control | NOT_IMPLEMENTED |

Local unsigned hashes and HP run manifests do not reach any SLSA level. They
are recorded evidence of what ran, nothing more. Requirements: REQ-TRACE-007,
REQ-INTEROP-004.

### SLSA v1.1 (retired, historical)

SLSA v1.1 defined only the Build track, levels L0–L3. Each v1.1 Build level
maps one-to-one to the v1.2 Build level with the same number. There is no
v1.1 Source track, so the Source rows above have no v1.1 equivalent. Status:
historical mapping only; nothing in this repository depends on v1.1.

## in-toto Attestation Framework

| Item | AxiomLint coverage | Requirements | Status |
|---|---|---|---|
| Statement (`_type`, `subject` with digests, `predicateType`, `predicate`) | Evidence records already bind subjects by SHA-256; a Statement wrapper is planned | REQ-EVID-007, REQ-INTEROP-004 | NOT_IMPLEMENTED |
| Envelope (DSSE signature) | No signing in the local-only foundation | REQ-INTEROP-004 | NOT_IMPLEMENTED |
| Bundle | Not planned before release | none | NOT_IMPLEMENTED |
| Predicate for AxiomLint verdicts | Custom predicate type for evidence-carrying findings | REQ-INTEROP-004, REQ-EVID-005 | NOT_IMPLEMENTED |

## SPDX and CycloneDX

| Item | AxiomLint coverage | Requirements | Status |
|---|---|---|---|
| SBOM of AxiomLint releases (SPDX 3.0.1 or 2.3) | Planned with release packaging | REQ-INTEROP-003, REQ-ENV-003 | NOT_IMPLEMENTED |
| SBOM of AxiomLint releases (CycloneDX 1.7 or 1.6) | Either format; choice left to the release package | REQ-INTEROP-003 | NOT_IMPLEMENTED |
| Licence identifiers | SPDX licence identifiers used in licence records | REQ-LIC-001 | PARTIAL |
| SPDX 3.1 release candidate | Draft only | none | OPTIONAL |

## OWASP ASVS 5.0.0 (optional)

AxiomLint has no web surface today. ASVS is tracked as OPTIONAL and only
applies if a hosted report viewer or API is added later. Status:
NOT_APPLICABLE today.

## Repository standards

| Repository standard | External anchors |
|---|---|
| `governance/standards/` engineering and testing rules | SSDF PW.5, PW.7, PW.8 |
| Evidence and reproducibility rules | SSDF PO.3, PW.6; in-toto Statement subjects; SLSA Build L1 provenance (not yet met) |
| Change control for requirements (this package) | SSDF PO.1; SLSA Source L2 history (process only) |
| Review independence (S2) | SSDF PW.2; SLSA Source L4 two-party review (process only, not enforced) |

## Limitations

- These mappings are the author's reading of each standard. The S2 audit
  checked every version fact against the primary source; it did not check each
  practice mapping line by line (for example the SSDF practice list).
- No row says or implies compliance, conformance or certification.
- Draft standards (SSDF 1.2, SPDX 3.1 release candidate) and ASVS are OPTIONAL
  and nothing depends on them.
