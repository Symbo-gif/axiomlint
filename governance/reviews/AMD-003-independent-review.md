# Independent review: AMD-003 / APR-005 HP host change (branch `gov/amd-003-hp-host`)

- **Scope reviewed:** AMD-003, APR-005, DEV-003, EVID-HP-001 and the full diff `cf59466..5b82057`
  (86 files, +3731/-97), on top of main `cf594667c8c81f978baa8b8806c1cb4aaef70085`.
- **Reviewed head:** `5b820578af66f542c3468f9d68d7e228b6426c11` (evidence commit on top of
  `a561db05136f8c8f6c7735e8902de7ac53661a05`).
- **Source fingerprint at reviewed head** (`sha256-path-bytes-gitview-mode-v2`):
  `76de418c3047fbe1a556ab09739766ac66b7c639b2ca62cae2a63bacc805d2ba`.
- **Reviewer and context:** Computer assistant, independent read-only reviewer subagent
  `/root/amd003_independent_reviewer`. This is a separate execution context from the author of
  `a561db0`/`5b82057`. I share no state with it beyond the repository and the parent's task message.
  This is not an S2 audit of any work package. It does not approve, close or verify anything by itself.
- **Source read-only:** Yes. The only files this review commits are this report and
  `governance/evidence/hp-host-verification/independent-review/`.
- **Verdict:** **PASS-WITH-FINDINGS** (1 x D2, 2 x D3, 4 x D4; no D1).

## Contracts read and files examined

`AGENTS.md`, `governance/charter/CHARTER.md` (precedence and closure rules), AMD-001, AMD-002, AMD-003,
`ACTIVE-BASELINE.json`, APR-004, and APR-005 (`.md` and `.json`). I also read
`governance/standards/methodology.md` (D1-D4 scale), `governance/standards/testing-and-local-gates.md`,
`governance/standards/amendments-and-exceptions.md`, `governance/decisions/authority-map.md`,
`governance/STATE.md`, and every changed register (decisions, deviations, deferred-validations,
evidence, tcb, tools), plus `governance/licenses/foundation-materials.json`.
Other files I examined: `governance/evidence/hp-host-verification/` (README, `hp-run.ps1`,
`.gitattributes`, both preserved gate runs and the baseline), and
`governance/execution/WP-001/S1/post-closure-supersessions.json` with its schema.
I read every changed source file in full: `src/axiomlint/{authority,fsio,governance}.py`,
`evidence/store.py`, `intake/static.py`, `tools/{local_check,verify_local_run,hygiene_check,check_wp001_delivery,check_session_briefs,initialize_scaffold}.py`,
the three schemas and the changed tests.

## Fidelity of APR-005 to the principal's actual decisions

I compared the text against the parent's relayed record of the 2026-11-30 22:11 EST answers.

| Item | Relayed decision | APR-005 (`.md` and `.json`) | Result |
|---|---|---|---|
| Q1 question | "Your ratified AMD-001/APR-004 require all testing on your laptop, but pop-os is offline right now (only the HP is online). How should I proceed?" | identical | MATCH |
| Q1 answer | "Use the HP PC" | identical | MATCH |
| Q1 option text | "Tests run on Windows via PowerShell; this adds Windows as a platform, which the docs currently mark as deferred" | identical | MATCH |
| Q2 question | "Later WPs need Hypothesis, CrossHair, Z3, cvc5, SymPy, Lean and similar tools, but APR-004 says no package installs. Do you authorize installing these, isolated per project?" | identical | MATCH |
| Q2 answer | "Yes, isolated installs" | identical | MATCH |
| Q2 option text | "Pinned versions go into a project venv or toolchain dir, never system-wide, and each one is recorded in the license and TCB registers" | identical | MATCH |
| Time | 22:11 EST | `2026-11-30T22:11-05:00`, precision MINUTE | MATCH |

APR-005 records `principal_reviewed_amendment_text: false`. Its binding basis also says that delegate text going beyond Q1/Q2 falls back to the stricter prior rule, which is an honest framing. The Q1 option text says "adds Windows as a platform". AMD-003 reads that as verification host only and keeps DEFER-006 open, which is the stricter reading and consistent with the binding basis.

Digests checked: AMD-003 SHA-256 `920b77be...6f546` and APR-005 `.json` SHA-256 `964c9c8c...35a17` both match `ACTIVE-BASELINE.json`. `check_amendments()` validates the record against `schemas/amendment-approval.schema.json` and requires `decision_mode == ACTUAL_PRINCIPAL_USER_RESPONSE` and principal == maintainer.

## Reproduction

### HP Windows host (authorized under AMD-003)

The run id was `amd003-indep-20261201`. The exact launcher body is in `independent-review/review-launcher.ps1`, and the raw outputs are under `independent-review/hp-5b82057/`.

- Host: `HP`, Windows `10.0.26300.10075` (manifest `Windows-11-10.0.26300-SP0`, `AMD64`), PowerShell `5.1.26100.10068`, Python `3.14.0 ... [MSC v.1944 64 bit (AMD64)]`, Git `2.51.2.windows.1`.
- Git config: system `core.autocrlf=true`, clone `core.fileMode=false`. The root `.gitattributes` setting `* text=auto eol=lf` overrides autocrlf.
- Steps: fresh `%TEMP%\axiomlint-review\amd003-indep-20261201\scratch`, then `git -c http.sslBackend=openssl clone`, then `git checkout 5b82057`, which gave HEAD `5b820578af66f542c3468f9d68d7e228b6426c11`.
- Exit codes: `clone=0 checkout=0 gate_clean=0 verify=0`. `git status` afterwards was empty. After deletion, `scratch_exists_after_delete=False`, and the whole run directory was then removed.
- `python tools/local_check.py --require-clean` passed: governance PASS, hygiene PASS, syntax PASS (37 files), tests PASS with `COUNTS discovered=255 executed=255 skipped=0` (87.359 s). Output was `LOCAL_GATE=PASS source_unchanged=True commit=5b82057... dirty=False`.
- Run `20261201T033803Z-19b9ea6e92e8`: kind `ACCEPTANCE_CANDIDATE`, schema `0.3`, manifest SHA-256 `d43778b551be07b619d3334012eb1adba28a079aef4d0fa51a3f62cc8950b7d1`, schema snapshot `d54e03fa...b1e2d`. The snapshot is byte-identical to `schemas/local-run.schema.json` at the reviewed head.
- `python tools/verify_local_run.py <run> --check-current-source` gave `LOCAL_EVIDENCE=PASS; not independent approval`, with empty stderr. I re-ran the verifier without `--check-current-source` in a separate checkout after unpacking, and it also passed.

### Cross-OS fingerprint observation

Details are in `independent-review/linux-fingerprint-observation.txt`. This was a Linux sandbox clone; the sandbox is not an authorized host, so this is an observation only.

| Commit | Linux sandbox | HP (this review) | HP (author, EVID-HP-001) |
|---|---|---|---|
| `5b82057` | `76de418c...05d2ba` | `76de418c...05d2ba` | not run |
| `a561db0` | `8ebe1e6e...de134e` | not run | `8ebe1e6e...de134e` (both manifests) |

The fingerprints are identical for both commits. The author's two preserved HP runs also verify byte-for-byte with `verify_local_run.py`. Their `manifest.sha256` values (`e995eb9d...`, `037aae2d...`) match the README.

### Additional Windows probe (fsio)

Details are in `independent-review/fsio-windows-probe.txt`. On the HP host, `os.open(link, O_WRONLY|O_CREAT|O_EXCL|O_BINARY)` on a dangling symlink succeeded and created the link target (see F-2).

## Assessment of the author-declared scrutiny items

- **(a) Fingerprint v2 / schema 0.3.** It hashes length-prefixed (path, Git-view mode, content digest).
  - Paths are Git's forward-slash bytes.
  - Mode is the worktree user-x bit when `core.fileMode=true`. It is the index mode (or regular for untracked files) when `core.fileMode=false`.
  - Unmerged, symlink and gitlink index entries fail closed, and symlinked or nonregular worktree files fail.
  - For a clean tree the two views agree with each other and with Git, and that matches what I observed across OSs.
  - For dirty trees with untracked executables, the hosts legitimately diverge; dirty runs are never acceptance candidates.
  - The algorithm id and schema version are new. `local-run-0.2.schema.json` is byte-identical (`1462261e...`) to the pre-change `local-run.schema.json`.
  - Historical 0.2 manifests stay verifiable, and they are refused for current-source comparison.
  - Sound, apart from the doc wording issue in F-4.
- **(b) D1/D2 blocking scoped by `blocking_gate`.** It is fail-closed for every non-`WP-NNN` gate and for case or whitespace variants, and tests cover both directions. The authority basis and the handling of dependent packages are inadequate (F-1, F-3).
- **(c) Eight post-closure supersessions.** Every entry's `s1_*` digest and size match the frozen S1 snapshot, and every `current_*` value matches the bytes at the head. The checker rejects unlisted, stale, duplicate and unknown entries. The authority check only tests membership in the set of ratified amendment approval records, with no per-file scope, and APR-005 does not cover all eight changes (F-1).
- **(d) Hygiene and host-absolute links.** 63 skipped links, all in `governance/readiness/WP-001/round-1/review.md`, which matches DEFER-012. The skip is unconditional, so the laptop also loses a check it used to perform (F-5).
- **(e) DEV-003 recorded as APPROVED, not VERIFIED.** This is correct; see the DEV-003 section.
- **(f) fsio no-follow helper.** The read path is sound for its stated same-user threat model: lstat reject, then an identity compare after open, which I confirmed on the HP host. The create path does not hold on Windows (F-2).

Other checks:
- No `.github/workflows` was added; `.github/` holds only community templates from `cf59466`.
- The Windows child environment passes only system variables (no USERPROFILE, HOME or credentials).
- No network call happens during the gate. No install was performed.
- Registers TCB-004, TOOL-003 and the two license rows are present and marked PENDING / DEFERRED.

## Findings

### F-1 (D2): Post-closure changes cite APR-005 authority beyond what APR-005 ratified, and the checker cannot tell

- **Governing clauses:**
  - APR-005 binding basis: delegate text beyond Q1/Q2 "is not ratified and falls back to the stricter prior rule". Its `not_approved` list includes `PACKAGE_STAGE_OR_GATE_CLOSURE`.
  - AMD-002: the implementer cannot approve their own scope extension.
  - The methodology rule that D2 blocks package closure.
- **Location:**
  - `governance/execution/WP-001/S1/post-closure-supersessions.json`, entries for `src/axiomlint/governance.py`, `tools/check_wp001_delivery.py` and `tests/test_wp_001_delivery.py`.
  - `tools/check_wp001_delivery.py` `compare_snapshot()`, at `entry["authority"] not in authorities`.
- **Failure mode:**
  - Two of the eight frozen-file changes alter governance controls themselves: the closed-package D1/D2 blocking rule (`blocks_package`), and the S1 snapshot equality check that became a supersession list. Neither answer authorizes either change. Q1 authorizes the host and Q2 authorizes installs. Both changes were made and self-attributed to APR-005 by the same author context.
  - The checker accepts any path in `ACTIVE-BASELINE.amendments[*].approval_record` as authority for any frozen file. So from now on, any context can change any WP-001 S1 file by adding an entry that names APR-005.
- **Impact:** A frozen-artifact control and a closure-blocking control are weakened without recorded authority that covers them. No closure is currently wrong, because WP-001 has no open finding naming it, but the controls are now weaker than their recorded basis.
- **Reproduction:** Read APR-005 §2 and §4 against the `reason` fields of those entries. Then add a ninth entry for any other S1 file with `authority` set to the APR-005 path and matching digests; `compare_snapshot()` accepts it.
- **Expected correction:**
  - Record the authority for the two control changes properly: either Michael's actual decision, or a delegated decision under AMD-002 by a context separate from the author.
  - Bind supersession authority to scope, for example an approval record that lists the paths or scope tags it covers, checked by `compare_snapshot()`.
  - Point the entries at that record.
- **Owner:** Michael Maillet (decision); next WP-002 S1 author (implementation).
- **Disposition:** OPEN. Blocks WP-002 closure. No D2 carry.

### F-2 (D3): `create_exclusive_nofollow()` follows a dangling final symlink on Windows

- **Governing clauses:** the security standard's symlink refusal, and the AGENTS.md rule that unsupported outcomes stay recorded.
- **Location:** `src/axiomlint/fsio.py` `create_exclusive_nofollow()`, used by `ArtifactStore.put()`.
- **Failure mode:** Windows has no `O_NOFOLLOW`, so `_NOFOLLOW == 0`. Reproduced on the HP host: with a dangling symlink at the name, `O_CREAT|O_EXCL` succeeds and creates the symlink's target, possibly outside the store. The docstring says the opposite: "never follows a final symlink... fails with FileExistsError everywhere". No test covers `put()` onto a pre-existing symlink, so the 255/255 pass does not exercise this.
- **Impact:** This is a same-user threat model, and Windows is a verification host, not a supported platform (DEFER-006), so it is not blocking. It is still a false safety statement in TCB code that now runs on the HP host.
- **Expected correction:** On platforms without `O_NOFOLLOW`, call `_reject_final_link()` before the create. Correct the docstring. Add a regression test for `put()` onto a dangling symlink.
- **Owner:** WP-002 S1 author, or an amendment-maintenance session.
- **Disposition:** OPEN. Bound before WP-002 closure, or explicitly recorded under DEFER-006 with that restriction.

### F-3 (D3): `blocks_package()` ignores dependent packages for D1

- **Governing clause:** methodology D1, "stop affected and dependent work".
- **Location:** `src/axiomlint/governance.py` `blocks_package()`.
- **Failure mode:** An open D1 whose `blocking_gate` is `WP-002` would not block closing a later package that depends on WP-002. The checker has no dependency model.
- **Impact:** None today, since only WP-001 is closed. It becomes a latent fail-open once a dependent package nears closure.
- **Expected correction:** Treat D1 as blocking every closed or closing package, or every package that depends on the named one. Add a test.
- **Owner:** Same as F-1. Decide together with F-1.
- **Disposition:** OPEN. Expires before any package other than WP-001 or WP-002 closes.

### F-4 (D4): Standards wording on the v2 mode source

- **Location:** `governance/standards/testing-and-local-gates.md`, the paragraph on `sha256-path-bytes-gitview-mode-v2`.
- **Failure mode:** The text says the index mode is used for tracked files. With `core.fileMode=true` (POSIX), `git_view_mode()` uses the worktree bit for tracked files too. The two agree for clean trees, and the `dirty` flag catches any difference.
- **Expected correction:** Align the wording with the code.
- **Owner:** Next standards edit.
- **Disposition:** OPEN, low impact.

### F-5 (D4): The host-absolute link skip also applies on the laptop

- **Location:** `tools/hygiene_check.py` `host_absolute()`.
- **Failure mode:** The 63 laptop-absolute links used to be resolved on the laptop and are now skipped everywhere.
- **Disposition:** Already recorded as DEFER-012 (D4, WP-004). No further action beyond DEFER-012. A host-conditional check is an option.

### F-6 (D4): Launcher robustness and retention

- **Location:** `governance/evidence/hp-host-verification/hp-run.ps1`.
- **Failure mode:**
  - It checks out a branch name rather than the commit. The `HEAD_MISMATCH` guard only applies when `-Commit` is passed, because an empty `$Commit` skips the guard.
  - The baseline run's launcher bytes were not retained. The README discloses this.
  - Console logs contain `\r\r\n` sequences, an artifact of the cmd redirection. The verifier still parses them.
- **Expected correction:** Make `-Commit` mandatory and check out the commit directly.
- **Owner:** Next HP run.
- **Disposition:** OPEN, low impact.

### F-7 (D4, reviewer self-disclosure): Unauthorized-host test run during this review

- **Governing clause:** AGENTS.md, "Run tests only on an authorized local verification host".
- **What happened:** While setting up the cross-OS observation, I ran `tools/local_check.py --require-clean` once in the Linux sandbox (255 tests, PASS). The sandbox is not an AMD-003 host. That run directory was deleted and is not offered as evidence. The cross-OS comparison uses only the side-effect-free `source_identity()` computation.
- **Owner:** This reviewer.
- **Disposition:** Recorded. No evidence depends on that run.

## DEV-003: can the HP portion be marked VERIFIED?

DEV-003's disposition names two open items:

1. An independent check that the HP evidence and the portable fingerprint are sound.
2. A laptop-versus-HP fingerprint comparison for the same commit.

Item 1 is satisfied for the HP portion by this review:
- An independent fresh-clone `--require-clean` gate passed on the HP host at `5b82057`, 255/255 with 0 skipped.
- The verifier passed with current source.
- The author's preserved HP runs verify byte-for-byte.
- The v2 algorithm is sound for clean trees, and its HP and Linux fingerprints are identical at both `a561db0` and `5b82057`.

Item 2 is still pending, because the laptop (`pop-os`) was unreachable, and a Linux sandbox does not substitute for it. Separately, F-1 (D2) concerns authority recorded inside the same change set.

So the HP-host portion of DEV-003 can be recorded as independently verified, citing this report and `independent-review/hp-5b82057/`. **DEV-003 as a whole should stay APPROVED, not VERIFIED**, until the laptop comparison is recorded, and it is best not to close it before F-1 is resolved. This report does not change any register; a later recording session does that.

## Limits

- The same user controls the HP host, the GitHub remote and this sandbox, and all digests are unsigned.
- The HP run proves only that the gate passes on that host for the exact commit tested. It is not Windows supported-platform verification (DEFER-006).
- The evidence commit that adds this report has a different source identity and does not inherit these observations.
- No independent S2, approval, closure or risk acceptance is implied.

Approval/reference: none. Separate review commit: branch `review/amd-003`.
