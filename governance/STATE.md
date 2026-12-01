# Current project state

Constitution ratified. **WP-001 is CLOSED** under APR-003.
**WP-002 is CLOSED** under APR-012 (principal, 2026-12-01 06:49 EST) at accepted S4 candidate `553dfc5` (manifest `6b62ca65…ceda8`). S1 `b68b2ac`, S2 `522a969`, S3 `71e1a73` and S4 `553dfc5` are distinct. All findings are VERIFIED (FIND-WP002-S2-001..010, S3D-001..003, S4-001), and the D4 notes S4D-001/002 are PENDING verification of the closure record. The requirement baseline 0.2 and clause inventory 0.2 are frozen (APPROVED). AMB-001..023 stay open, owned by later packages. DEV-003 (laptop comparison) is carried to WP-004 by the principal's exception APR-011 and blocks WP-004 closure. The closure-record commit is verified separately before it merges to main.
DEV-001 and DEV-002 are fully ratified and VERIFIED.
AMD-003 (HP Windows desktop as an authorized local verification host) and
isolated pinned tool installs were ratified by the principal in APR-005;
DEV-003 records the mid-stage change to the WP-002 S1 boundary.
WP-003 through WP-036 remain PLANNED. WP-003 (threat model and trust case) is next, but it is not activated.
Constitutional gate G0 remains BLOCKED: WP-001 and WP-002 are accepted, and WP-003 is not.

## Closed Work Packages

### WP-001: Charter and authority
- **Status:** CLOSED (under APR-003)
- **Closure Approval:** `governance/approvals/APR-003-wp001-closure-and-deviations.md`
- **Acceptance Manifest:** `governance/closures/WP-001-manifest.json` (SHA-256 `c9ac4cf02bb2004cb46526fe78cc8bc2ac897e705504a382f34ad064da3cd313`, copied from candidate run `artifacts/gates/20261021T075436Z-7f90f1824266/manifest.json`)
- **Four Distinct Session Commits:**
  - S1 (Implementation): `846b0dcbae94b0eb268fe10571c395c90a4f1228` (readiness VERIFIED)
  - S2 (Independent Audit): `63bd5f8bc6e66803cd4d5a06c92b6701b1ac09f6` (report `governance/audits/WP-001/S2-report.md`)
  - S3 (Remediation & Delta Review): `0b4dfbf54663bd129e92b2e4819eb63959326117` (delta review `governance/audits/WP-001/S3-delta-review-independent.md`; exit record `governance/execution/WP-001/S3/exit.md`)
  - S4 (Documentation & Closure): `b4626c6651bb2912674c3be1843e6a19cbc4ba25` (handoff `governance/execution/WP-001/S4/handoff.md`; dossier `governance/closures/WP-001.md`)

### WP-002: Requirements and standards crosswalk
- **Status:** CLOSED (under APR-012, `governance/approvals/APR-012-wp002-closure.md`)
- **Acceptance Manifest:** `governance/closures/WP-002-manifest.json` (SHA-256 `6b62ca65b2e5266040779b2bb96e746c7838675594c41f8123b2b0a514cceda8`, author run `wp002-s4-clean2-553dfc5`; independent reproduction `governance/evidence/wp002-s4d-verify-hp/`)
- **Four Distinct Session Commits:** S1 `b68b2ac90412d4c2c7e490aa90f6155d5951a66b`, S2 `522a9692cade171c4878d61673784d5712ffb9af`, S3 `71e1a7315aaa79bc0defb725eeb8d7e0c8e25b71`, S4 `553dfc5446cd3ff9ab13e3e57e8b2e9d7000f14e`
- **Closure verification:** `governance/audits/WP-002/S4-closure-verification.md` (`4db1fee`, NOT READY), `S4-closure-verification-delta.md` (`624728c`, READY)
- **Scope Approval:** `governance/approvals/APR-004-wp002-activation.md` (APR-004)
- **Stages:** all four CLOSED in `governance/sessions/index.json` (S1/S2 exits under APR-010, recorded late as
  DEV-005; S3 APR-009; S4 and package APR-012).
- **S4 dossier, record, handoff and state report:** `governance/closures/WP-002.md`,
  `governance/execution/WP-002/S4/record.json`, `handoff.md`, `ambiguity-carry.json`,
  `governance/state-reports/WP-002-S4.md`. AMB-001..023 stay open, carried to their owning packages
  (each blocks that package's S1 entry, not WP-002 closure). AMB-004 → WP-034 confirmed by /root (APR-012).
- **S4 candidate 1:** `f123f02` (run `wp002-s4-clean1-f123f02`, manifest `b13514a1…bcb82`, EVID-WP002-S4-001).
  The independent closure verification `4db1fee` found it NOT READY (FIND-WP002-S4-001, D2), so it is superseded. Candidate 2
  `553dfc5` records APR-011. Its HP run `wp002-s4-clean2-553dfc5` was ACCEPTANCE_CANDIDATE PASS
  (474 tests, 173.6 s, exclusive), manifest `6b62ca65…ceda8` (`governance/closures/WP-002-manifest.json`, EVID-WP002-S4-002).
  Candidate 2 was accepted by APR-012 after FIND-WP002-S4-001 was VERIFIED by the delta verification `624728c`.
- **S2:** `governance/audits/WP-002/S2-report.md` (commit `522a969`), PASS-WITH-FINDINGS,
  FIND-WP002-S2-001..010 (D2 x2, D3 x6, D4 x2), VERIFIED citing the S3 delta review
  (001/002/005/007 with notes).
- **S3 delta review round 1:** `governance/audits/WP-002/S3-delta-review-independent.md` (commit `0acb2a0`),
  PASS-WITH-FINDINGS; FIND-WP002-S3D-001 (D3), -002 (D4), -003 (D4) remediated in round 2.
- **S3 delta review round 2:** `governance/audits/WP-002/S3-delta-review-round2-independent.md` (commit `166fa9c`),
  PASS; S3D-001/002 VERIFIED with notes, S3D-003 VERIFIED. S3 exit: APR-009.
- **S3 round-2 scope and decisions:** APR-008, DEC-014 (S3D-002 oracle scope), DEC-015 (20 NON_NORMATIVE
  clauses in normative sections, bound to clause inventory digest `18cb8133…`)
- **S3 scope and decisions:** APR-007, DEC-012 (DEV-004 accepted), DEC-013 (authority seal,
  fail-closed authority loading, rollback links; seal first-use-bound by the author context)
- **S3 record, handoff and closure table:** `governance/execution/WP-002/S3/record.json`, `handoff.md`,
  `governance/findings/WP-002/closure-table.md`
- **S1 scope and decisions:** APR-006, DEC-010, DEC-011 (with addenda 1 and 2)
- **S1 record and handoff:** `governance/execution/WP-002/S1/record.json`, `handoff.md`
  (branch of record `wp/WP-002-S1-rebased-9b6f0a9`; S2 should start with DEC-011 addendum 2)
- **Declaration:** `governance/work-packages/WP-002.md`
- **Brief:** `governance/session-briefs/WP-002/S1.md`
- **Boundary change:** APR-004's laptop-only, no-install boundary is amended by
  AMD-003/APR-005 (`governance/approvals/APR-005-amd003-hp-host-and-isolated-installs.md`).
  No WP-002 stage exit follows from it.

## Registers and Evidence Summary

- `DEV-001` (D2): VERIFIED (ratified in APR-003; bootstrap scaffolding accepted).
- `DEV-002` (D2): VERIFIED (ratified in APR-003; local-only workflow ratified, GitHub for remote source control only).
- `READINESS-WP001-001` (D2): VERIFIED.
- `FIND-S1-001` (D3): VERIFIED.
- `FIND-S2-001` (D3): VERIFIED.
- `FIND-S2-002` (D4): VERIFIED.
- `FIND-S3-001` (D4): OPEN, CARRIED to WP-005 under principal authority.
- `DEV-003` (D2): APPROVED by APR-005, not VERIFIED. HP portion independently verified
  (review `f020419`, and delta review `9c3db94` for v3 at `9b6f0a9`); laptop comparison still open;
  carried to WP-004 by the principal's APR-011, superseding the delegated DEC-016 (blocking_gate WP-004; blocks WP-004 closure, not WP-002).
- `DEV-005` (D4): APPROVED by APR-010; the S1 and S2 exits were recorded late, after S2/S3 were done.
- `EVID-HP-001`: author HP host gate at `a561db0`, 255 tests, PASS (`governance/evidence/hp-host-verification/README.md`).
- `EVID-HP-002`: author HP host gate at remediation commit `bd62901` with `hp-run-v2.ps1`, source identity
  `sha256-path-bytes-gitindex-mode-v3` (schema 0.4), 274 tests, PASS; not independent verification.
- `EVID-HP-003`: author HP host gate at delta-review recording commit `dde1686`, 274 tests, PASS;
  not independent verification.
- Independent review of `5b82057` (`governance/reviews/AMD-003-independent-review.md`, commit `f020419`):
  PASS-WITH-FINDINGS. Findings registered as `FIND-AMD3-001`..`007`.
- Independent delta review of the remediation (`governance/reviews/AMD-003-delta-review.md`,
  commit `9c3db94`): PASS. `FIND-AMD3-001`..`004` and `-006` VERIFIED; `-007` closed as noted
  (recorded VERIFIED, since the register has no CLOSED status); `-005` DEFERRED under DEFER-012.
  `FIND-AMD3-001` no longer blocks WP-002 closure. Observation O-1 (DEC-008 decider independence,
  D4, informational) is recorded in DEC-008; the principal may optionally confirm DEC-008.
- `DEC-008`: delegated decision by the `/root` context authorizing exactly the eight WP-001 S1
  supersessions and dependency-aware D1/D2 blocking; replaces APR-005 as their authority.
- `DEC-011`: delegated decision: gate tests timeout 600 s, recorded and verified
  per command (local-run 0.5), stop at 300 s; addendum 1 limits the governance.py
  change to `LOCAL_RUN_SCHEMAS`; addendum 2 chains three WP-001 S1 supersessions
  append-only after DEC-008 (supersessions schema 0.2). `RISK-006` updated.
- `DEC-007`: AMD-003/APR-005 ratification. `TCB-004`, `TOOL-003`: HP host and
  PowerShell launcher, PENDING.
- WP-001 S1 snapshot files changed after closure are listed with both digests in
  `governance/execution/WP-001/S1/post-closure-supersessions.json`, each within the
  per-file scope of DEC-008, and three of them also chained to DEC-011; the S1
  snapshot itself is not rewritten.
- All testing remains local on an authorized host (laptop or HP desktop); no
  hosted CI or remote model calls. Gate runs make no network calls; the HP host
  only clones the exact pushed commit before a run.
