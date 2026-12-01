# Independent delta review: AMD-003 remediation (`f020419..9b6f0a9`)

- **Scope:** read-only delta review of `f0204196ffdcbac15dd9518c4db557741735c203..9b6f0a92858fecc37216f8f82a5badb485bb0974`.
  - Remediation commit: `bd629012d6de140f5048a8e48dd9e66d9ef68021`.
  - Evidence commit: `9b6f0a9`.
  - Size: 59 files, +2456/-86.
  - Basis: findings F-1..F-7 of `governance/reviews/AMD-003-independent-review.md`, registered as FIND-AMD3-001..007.
- **Reviewed head:** `9b6f0a92858fecc37216f8f82a5badb485bb0974`.
  - v3 source fingerprint: `e7f0bacca8f1525dc12a7a8eb65bf92283add22dd9bde52060186e680a3bcf06`.
  - Algorithm: `sha256-path-bytes-gitindex-mode-v3`, local-run schema 0.4.
- **Reviewer and context:**
  - Same independent reviewer context as the original review (`/root/amd003_independent_reviewer`).
  - Separate from the author context `/root/host_amendment_author` and from the DEC-008 decider `/root`.
  - Not an S2 audit. Approves, closes and verifies nothing by itself.
- **Source read-only:** yes. This commit adds only this report and new files under `governance/evidence/hp-host-verification/independent-review/`.
- **Verdict:** **PASS** for the delta.
  - Each remediated finding is resolved.
  - No new D1, D2 or D3 findings.
  - One D4 observation (O-1).

## Per-finding verification

| Finding | Severity | Remediation checked | Result | Can be marked VERIFIED? |
|---|---|---|---|---|
| FIND-AMD3-001 (F-1) | D2 | DEC-008 record + per-file `supersession_scope()` | RESOLVED | Yes |
| FIND-AMD3-002 (F-2) | D3 | lstat-first `create_exclusive_nofollow()` + tests | RESOLVED | Yes |
| FIND-AMD3-003 (F-3) | D3 | transitive-dependency `blocks_package()` + tests | RESOLVED | Yes |
| FIND-AMD3-004 (F-4) | D4 | v3 algorithm (index mode always), schema 0.4, standard text | RESOLVED | Yes |
| FIND-AMD3-005 (F-5) | D4 | Deferred to DEFER-012 (WP-004) | Correctly DEFERRED, no change expected | No; stays DEFERRED under DEFER-012 |
| FIND-AMD3-006 (F-6) | D4 | `hp-run-v2.ps1` + CRLF console fold | RESOLVED | Yes |
| FIND-AMD3-007 (F-7) | D4 | Noted (reviewer self-disclosure) | Correctly recorded | Can be closed as noted; nothing to verify |

### FIND-AMD3-001: supersession authority (D2) — RESOLVED

What changed:

- All eight entries in `post-closure-supersessions.json` now name `governance/decisions/DEC-008-amd003-control-changes.json`. None names APR-005 any more.
- `tools/check_wp001_delivery.py` `supersession_scope()` requires three things:
  - the authority record validates against the new `schemas/supersession-authority.schema.json` (`decision_mode` const `DELEGATED_DECISION_UNDER_AMD-002`);
  - the decisions register contains the same id as `APPROVED`, citing that path in `evidence`;
  - the record lists the exact path with the same S1 digest and current digest.
- Unused scope rows, duplicate scope rows, APR-005 as authority, a ninth file, and a record missing from the register are each rejected. New tests cover these cases: `test_amendment_approval_is_not_supersession_authority`, `test_ninth_file_outside_dec008_scope_is_rejected`, `test_ninth_file_citing_apr005_is_rejected`, `test_authority_record_must_be_cited_by_approved_register_decision`, `test_authority_record_digest_mismatch_is_rejected` and `test_unused_scope_row_is_reported`.

Authority: DEC-008 is a disclosed AMD-002 delegated decision by `/root`, recorded by the author as a transcription.

- Its scope is exactly the eight files, plus the dependency-aware blocking rule.
- Its `not_approved` list excludes closure, S1-S4 order, independence, evidence tiers, other frozen files and DEV-003 verification.
- None of these is a power AMD-002 reserves to the principal. This satisfies the "proper authority" correction asked for in F-1 (see O-1 on the independence caveat).

**Independent recomputation of the eight DEC-008 digests.**

- S1 bytes come from `git show d9e66561d0aba946a987c85ded87ecd51b112649:<path>`, the commit that added `governance/execution/WP-001/S1/artifacts.json`. Current bytes come from the worktree at `9b6f0a9`.
- Every row matched all eight checks:
  - S1 SHA-256 against DEC-008, the frozen snapshot and the supersession entry;
  - S1 size against the snapshot;
  - current SHA-256 against DEC-008 and the entry;
  - current size against the entry;
  - authority path equals DEC-008.
- The set of snapshot files whose bytes now differ from S1 is exactly these eight. No unlisted frozen file changed.

| Path | S1 SHA-256 (bytes) | Current SHA-256 at `9b6f0a9` (bytes) |
|---|---|---|
| `governance/charter/ACTIVE-BASELINE.json` | `7111b3c1da901902945ec39acebf40529161890e0184e649b47e1776e1d1fe19` (996) | `4ffea0fdab6d666447029434438c91b686e6f9e79326bcd3a08bdea6e0067e7b` (1404) |
| `governance/decisions/authority-map.md` | `ecadcb6894764351ff5ba6a983494a041cb7ed2e1e26ba8d3597d9f09326f6ad` (3026) | `5bffc76fa7bb24c4cb8326c4c13bfeb02aa8d1dcb21c97d2ee084ad76e0b9e3b` (3454) |
| `governance/licenses/foundation-materials.json` | `fc27b9186d294e967ded890170e9de76a55ab3a7abafc6efeed742a8f074cc2b` (1266) | `16109b1a6716635af09f670fd589495b02f0ab22cef9e8ca8dcc5a6acbcba539` (2002) |
| `governance/standards/testing-and-local-gates.md` | `0545bf629e00c3d7b7a01bc3c05ada8da1b7979383564e5bebd0a7b9064b94d6` (2680) | `a3b558880c056dde9ff0657ba123d2a0d1c507731c1537b035c1afe55b2950f4` (3726) |
| `src/axiomlint/authority.py` | `c85389234f2eb5925d810cd056e76b31c780ebe333adfe7a353a4456769a684d` (3167) | `3f764c48697e6a91f1794a6ae1a613d8195445fcc24e373100a1c07bd7d3b4e4` (5268) |
| `src/axiomlint/governance.py` | `7301dcfe53a18935a1fefd5023c3eeb08a90d3c5f177e0a5d106131594f0ea5d` (9449) | `1fe471e04ebb01b34caf0547f42f0a59b9222e9984a266de9cefaf254bf2e776` (11247) |
| `tests/test_wp_001_delivery.py` | `f753f25bf57042a8b36f1e5e88b58e1b9e93d886f34e08ef9c38839eb5f603ae` (7708) | `1bccbcbc01563f114ff2032373a348246f5f0eafcbbfb787486ca9aef00b8f57` (15461) |
| `tools/check_wp001_delivery.py` | `ae945fe61ad80724379fa101c97500d27cb8ddaea2aad70a0fd99411dfe0f198` (5635) | `7224dcdb811934f2de0a2af57dfeb672b40352bd4db4b123ddce743289aa0bd5` (10382) |

DEC-008 says `/root` approved the file list and not each digest. This recomputation independently confirms all sixteen digests.

### FIND-AMD3-002: Windows dangling-symlink create (D3) — RESOLVED

- `create_exclusive_nofollow()` now calls `os.lstat(path)` first. Any existing name, including a dangling link or reparse point, raises `FileExistsError`. Only `FileNotFoundError` proceeds to `O_CREAT|O_EXCL|O_NOFOLLOW|O_BINARY`. Other lstat errors propagate, so it fails closed.
- POSIX keeps the kernel O_NOFOLLOW/O_EXCL refusal.
- The docstring now discloses the remaining same-user lstat/create race on Windows.
- New tests:
  - `test_put_onto_dangling_symlink_never_creates_target` uses a real symlink. It runs on the HP, and the acceptance run has 0 skips.
  - `test_exclusive_create_checks_lstat_before_open` and `test_exclusive_create_without_kernel_nofollow_still_refuses_link` cover the path without O_NOFOLLOW on POSIX.
  - `test_exclusive_create_of_new_name_still_works`.
- All pass in the HP run below. This addresses exactly the behaviour reproduced in `fsio-windows-probe.txt`.

### FIND-AMD3-003: D1/D2 dependents (D3) — RESOLVED

- `package_ancestors()` walks `dependencies` from `governance/work-packages/index.json` transitively. The walk is iterative and cycle-safe, and it keeps unknown ids.
- `blocks_package(record, pid, ancestors)` gives these results:
  - a non-`WP-NNN` gate (G-gates, S1_EXIT, malformed, case or whitespace variants) blocks every package;
  - a `WP-NNN` gate blocks that package and every package that depends on it, directly or transitively;
  - a `WP-NNN` gate does not block that package's own dependencies (one-directional).
- This matches the methodology's "stop affected and dependent work" and DEC-008 item (2). It is applied to both D1 and D2, which is stricter than required.
- Tests: `test_open_d2_on_a_dependency_blocks_the_dependent_closed_package`, `test_dependency_scoping_is_transitive_and_one_directional` and `test_dependency_walk_survives_cycles`.
- At `9b6f0a9` the current state still passes, because WP-001 does not depend on WP-002.

### FIND-AMD3-004: v2 doc/code mode mismatch (D4) — RESOLVED

The author fixed the code to match the stated intent, rather than only editing the text.

- **v3 algorithm:** `git_view_mode()` returns the index mode for every tracked file. Untracked files use the worktree x-bit only when `core.fileMode=true`, and are otherwise regular.
- **New versions:** new algorithm id and schema 0.4.
- **Schema 0.3 preserved:** `schemas/local-run-0.3.schema.json` is byte-identical (`d54e03fa...b1e2d`) to the 0.3 schema at `f020419`. `governance.py` and `verify_local_run.py` map 0.2, 0.3 and 0.4 to their pinned schemas.
- **Historical runs:** my 0.3 run `hp-5b82057/.../20261201T033803Z-19b9ea6e92e8` still byte-verifies (`LOCAL_EVIDENCE=PASS`). It is correctly refused with `--check-current-source` ("Historical source identity algorithm cannot be compared with current source").
- **Chmod detection:** a worktree-only chmod of a tracked file still changes `dirty`. `local_check.py` compares `(commit, dirty, tree)` before and after, so a mid-run chmod still fails the gate.
- **Standard:** the text now describes v3 accurately and records how v2 differed.
- **Tests:** `test_worktree_only_chmod_of_tracked_file_is_dirty_not_a_new_fingerprint` and `test_untracked_executable_uses_worktree_bit_only_when_git_tracks_it`.

### FIND-AMD3-005 (D4) — DEFERRED, correctly

`tools/hygiene_check.py` is unchanged in the delta. DEFER-012 still covers this finding. Nothing to verify until WP-004.

### FIND-AMD3-006: launcher (D4) — RESOLVED

`hp-run-v2.ps1` (SHA-256 `6b3a4443...b374c`, matching the README):

- makes all four parameters mandatory and validates them; `-Commit` must be 40 hex characters;
- runs `git checkout -q --detach <commit>` and records `branch_head.txt`;
- runs nothing unless HEAD equals `-Commit`.

The original `hp-run.ps1` is byte-identical to `f020419` (`c27c357d...2f7d`).

`local_check.py` `console_text()` folds CRLF to LF only in the console relay, and the raw `*.log` files keep exact bytes (`test_console_relay_folds_crlf_but_raw_log_keeps_bytes`). My HP `gate_clean.stderr.txt` at `9b6f0a9` contains 0 `\r\r\n` sequences, against 281 CRLF.

The author's run `amd003-bd62901-1` shows HEAD and branch head both `bd629012...`, with exit codes 0/0/0.

### FIND-AMD3-007 (D4) — recorded

This was my own disclosure, and it is recorded accurately. In this delta review no tests ran outside the HP host. The Linux sandbox computed `source_identity()` only.

## Unrelated-change check

- Every file in `f020419..9b6f0a9` traces to F-1..F-6, the register and STATE records, or the author's `bd62901` evidence.
- The evidence commit `bd62901..9b6f0a9` touches only `governance/STATE.md`, `governance/registers/evidence.json` (EVID-HP-002) and `governance/evidence/`.
- None of my review files changed: `governance/reviews/AMD-003-independent-review.md` and everything under `independent-review/`.
- The original `hp-run.ps1`, the `a561db0` runs and the baseline run are untouched.
- No `.github/workflows` file, network client, install or other frozen-file change was found.
- The DEV-003 disposition and STATE text describe the review accurately. They keep DEV-003 APPROVED, not VERIFIED, and keep the laptop comparison open.

## Reproduction on the HP host (authorized under AMD-003)

Run id `amd003-delta-20261201`.

- **Launcher:** the executed body is in `independent-review/delta-review-launcher.ps1`. The comment lines were corrected after the run; the executable lines are byte-identical.
- **Invocation:** started detached with process-scope `-ExecutionPolicy Bypass`. No host setting was persisted.
- **Raw outputs:** `independent-review/hp-9b6f0a9/`.
- **Host:** `HP`, Windows 11 (`Windows-11-10.0.26300-SP0`, AMD64), PowerShell 5.1.26100.10068, Python 3.14.0 (MSC v.1944 64-bit), Git 2.51.2.windows.1. System `core.autocrlf=true`; clone `core.fileMode=false`.
- **Steps:** fresh clone under `%TEMP%\axiomlint-review\amd003-delta-20261201\scratch`, then `git checkout 9b6f0a92858fecc37216f8f82a5badb485bb0974`. HEAD was `9b6f0a92858fecc37216f8f82a5badb485bb0974`.
- **Exit codes:** `clone=0 checkout=0 gate_clean=0 verify=0`. `git status` afterwards was empty, and `scratch_exists_after_delete=False`. The run directory and the launcher file were then deleted (`Test-Path` False for both).
- **Gate:** `python tools/local_check.py --require-clean` passed governance, hygiene, syntax (37 files) and tests: `COUNTS discovered=274 executed=274 skipped=0` (107.7 s). It reported `LOCAL_GATE=PASS source_unchanged=True dirty=False`.
- **Manifest:** run `20261201T035735Z-6384c25230ca`, ACCEPTANCE_CANDIDATE, schema 0.4.
  - Manifest SHA-256: `77ace5e714fd07627c323f4c1db158c862ddc2ef2de84d8610f4434050ecc91b`.
  - Fingerprint before and after: `e7f0bacc...bcf06`.
- **Verifier:** `python tools/verify_local_run.py <run> --check-current-source` returned `LOCAL_EVIDENCE=PASS; not independent approval`, with empty stderr. The run also re-verified byte-for-byte after unpacking.
- **Author runs:** both `amd003-bd62901-1` runs verify (`LOCAL_EVIDENCE=PASS`). Their fingerprint is `1d979d69...24e14`.

Cross-OS observation (`independent-review/delta-fingerprint-observation.txt`). The v3 fingerprint from a Linux sandbox clone equals the HP fingerprint at both commits:

| Commit | Fingerprint |
|---|---|
| `9b6f0a9` | `e7f0bacc...bcf06` |
| `bd62901` | `1d979d69...24e14` |

## Observation

**O-1 (D4): independence of the DEC-008 decider.**

- `/root` is a context separate from the author `/root/host_amendment_author`, as AMD-002 requires.
- However, `/root` also directs that author and this reviewer, and it drafted DEC-008 from this review's F-1 text.
- This is disclosed in DEC-008 and is permissible under AMD-002. The decision covers only non-reserved, ordinary governance-control scope.
- The principal may still choose to confirm DEC-008 personally. No change is required for verification.
- Owner: Michael Maillet. Disposition: OPEN, informational, non-blocking.

## DEV-003 and the FIND-AMD3 statuses

FIND-AMD3-001, -002, -003, -004 and -006 can be marked **VERIFIED**, citing this report and `independent-review/hp-9b6f0a9/`:

- Once FIND-AMD3-001 is VERIFIED, it no longer blocks WP-002 closure.
- FIND-AMD3-005 stays DEFERRED under DEFER-012.
- FIND-AMD3-007 can be closed as recorded.

On DEV-003:

- The HP portion now also covers v3 at `9b6f0a9`: an independent fresh-clone gate passed, and the fingerprint is equal on HP and Linux.
- DEV-003 as a whole stays **APPROVED, not VERIFIED**, until the laptop-versus-HP comparison for the same commit is recorded.
- This report changes no register; a later recording session does that.

## Limits

- The same user controls the HP host, the remote and the sandbox, and all digests are unsigned.
- The HP run covers only the exact commit tested. It is not Windows supported-platform verification (DEFER-006).
- The commit that adds this report has a different source identity.
- No S2, approval, closure or risk acceptance is implied.

Approval/reference: none. Separate review commit: branch `review/amd-003-delta`.
