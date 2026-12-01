# HP host verification record

These are retained author engineering observations from the HP OMEN Windows
desktop, the verification host authorized by AMD-003/APR-005. They are not
accepted benchmark results, formal evidence tiers, human approvals, independent
S2 audit reports or Windows supported-platform verification (DEFER-006).
Raw bytes are preserved exactly as produced. `.gitattributes` in this directory
turns off line-ending conversion, because Windows logs contain CRLF and the
repository default would rewrite them and break the recorded digests.

## How each run was made

`hp-run.ps1` is the original launcher (TOOL-003), used for the `a561db0`
runs. It is kept byte-for-byte. `hp-run-v2.ps1` (SHA-256
`6b3a444341fe5e096b1e13576f00c2963387753f0363363da5398e7512fb374c`) is the
remediated launcher for review finding F-6: all four parameters are mandatory
and validated, it runs `git checkout -q --detach <commit>`, it records the
branch tip in `branch_head.txt`, and it always stops with `HEAD_MISMATCH` if
HEAD is not the expected commit. It was used for every run from `bd62901`
on. Both launchers do the following for each run:

1. creates a new scratch directory `%TEMP%\axiomlint-runs\<run-id>\scratch`;
2. runs `git -c http.sslBackend=openssl clone` of the GitHub repository, checks
   out the branch and records `git rev-parse HEAD`. It stops with
   `HEAD_MISMATCH` if HEAD is not the expected commit;
3. records `python --version`, `git --version`, `ver` and the PowerShell
   version in `env.txt`;
4. in `gate` mode runs `python tools/local_check.py`, then
   `python tools/local_check.py --require-clean`, then
   `python tools/verify_local_run.py <clean run> --check-current-source`, and
   records `git status --porcelain=v1 --untracked-files=all` afterwards. In
   `tests` mode it runs only `python tools/run_tests.py`. Native stdout and
   stderr go straight to files, and exit codes go to `exitcodes.txt`;
5. copies `artifacts/gates`, deletes the scratch clone, then zips the outputs.

The zip was returned through the file-share connection and unpacked here.
`launcher/` holds the console files, and `gates/` holds the raw gate run
directories, each with its own manifest, schema snapshot and logs.

## Run chronology

| Run | Source state | Mode | Tests | Interpretation |
|---|---|---|---:|---|
| baseline-main-20261130T231613 | `cf59466` (main), fresh clone | tests | 205 | FAIL: 3 failures, 31 errors before the portability work |
| amd003-a561db0-1 / 20261201T032747Z-f0da9f4520f6 | `a561db0`, fresh clone, clean | gate (DEVELOPMENT) | 255 | PASS |
| amd003-a561db0-1 / 20261201T032904Z-6633b9e64cc2 | `a561db0`, same clone, clean | `--require-clean` (ACCEPTANCE_CANDIDATE) | 255 | PASS; verifier `LOCAL_EVIDENCE=PASS` with `--check-current-source` |
| amd003-indep-20261201 / 20261201T033803Z-19b9ea6e92e8 | `5b82057`, reviewer's fresh clone | `--require-clean` (ACCEPTANCE_CANDIDATE) | 255 | PASS; independent reviewer run, recorded in `independent-review/` and `governance/reviews/AMD-003-independent-review.md` (commit `f020419`), not by the author |
| amd003-bd62901-1 / 20261201T034856Z-d35b23e41408 | `bd62901` (remediation), fresh clone, clean, `hp-run-v2.ps1` | gate (DEVELOPMENT) | 274 | PASS |
| amd003-bd62901-1 / 20261201T035028Z-903f132e8f5c | `bd62901`, same clone, clean | `--require-clean` (ACCEPTANCE_CANDIDATE) | 274 | PASS; verifier `LOCAL_EVIDENCE=PASS` with `--check-current-source`; `git status` afterwards empty |
| amd003-dde1686-1 / 20261201T040315Z-99b65405b312 | `dde1686` (delta-review recording commit), fresh clone, clean, `hp-run-v2.ps1` | gate (DEVELOPMENT) | 274 | PASS |
| amd003-dde1686-1 / 20261201T040504Z-eb91ceb8d0f3 | `dde1686`, same clone, clean | `--require-clean` (ACCEPTANCE_CANDIDATE) | 274 | PASS; verifier `LOCAL_EVIDENCE=PASS` with `--check-current-source`; `git status` afterwards empty |

The baseline run kept the failures that motivated the portable gate: the
forward-slash Git toplevel did not match the backslash path ("Project root must
be its own Git worktree"), there is no `os.O_NOFOLLOW` or `os.mkfifo`, a test
filename contains a newline, `read_text()` without an encoding used cp1252,
hygiene treated laptop-absolute links as broken, and the WP-001 snapshot used
backslash paths. That run used an earlier copy of the same launcher in `tests`
mode. The launcher bytes for it were not separately retained, and it ran before
any fix commit.

## Identities at `a561db0`

Commit: `a561db05136f8c8f6c7735e8902de7ac53661a05`.
Source fingerprint (`sha256-path-bytes-gitview-mode-v2`, local-run schema 0.3),
both runs, before and after:
`8ebe1e6e64f50a9d6795447661b491c87037827980ae670d2e77bd9a02de134e`.
DEVELOPMENT manifest SHA-256:
`e995eb9d4e0840ed27158166a375f871c46bcc71cbe17073b09e5b5a72ce2fff`.
ACCEPTANCE_CANDIDATE manifest SHA-256:
`037aae2daf7133264078c2f8e853518ff273328157b4775bcaca1208b788a535`.
Host strings from the manifest: Python `3.14.0 ... [MSC v.1944 64 bit (AMD64)]`,
platform `Windows-11-10.0.26300-SP0`, machine `AMD64`.

The author separately computed the same algorithm, without running any tests,
on a fresh Linux clone of `a561db0` in the authoring sandbox, and got the same
fingerprint. The sandbox is not an authorized verification host. That
computation is an observation, not evidence for DEV-003. The laptop-versus-HP
comparison DEV-003 asks for is still pending.

## Identities at `bd62901`

Commit: `bd629012d6de140f5048a8e48dd9e66d9ef68021`, the author remediation of
review findings F-1 to F-4 and F-6. This commit changes the source identity
algorithm for F-4: tracked files now always take their mode from the Git
index, whatever `core.fileMode` says. The new algorithm is
`sha256-path-bytes-gitindex-mode-v3` with local-run schema `0.4`. The schema
0.3 bytes are kept as `schemas/local-run-0.3.schema.json`, so the earlier v2/0.3
manifests here and in `independent-review/` still verify. On a clean checkout
v2 and v3 give the same mode for every tracked file. They differ only when a
worktree mode differs from the index, which v3 now reports as dirty instead
of a different fingerprint. The independent review and DEV-003 verified
v2/0.3 at `5b82057`, not v3. The v3 change itself awaits independent
verification.

Source fingerprint (v3), both runs, before and after:
`1d979d6962d1858be6f2a00a3e4c017ee061c3f090e32a5bcd17176bbdf24e14`.
DEVELOPMENT manifest SHA-256:
`25758ea9a991b1b496e38fb3f80510391f21397abb4745b212bf5c480d58cbee`.
ACCEPTANCE_CANDIDATE manifest SHA-256:
`b4c9b32c6584bded9ebdd5b32f5305b233e1b2eccefca04973fc83364b08f3f1`.
Schema snapshot SHA-256 (0.4):
`26aeb552e02df6c2b9a7ff9dbf839c3aff234fac6ee4074b8d4d7b6fb1e86eb0`.
Tests: `COUNTS discovered=274 executed=274 skipped=0` in both runs.
Host strings are unchanged from `a561db0`.
The console logs from `hp-run-v2.ps1` contain no `\r\r\n` sequences (F-6).

The author also computed v3, without running tests, on a fresh Linux clone of
`bd62901` in the authoring sandbox, and got the same fingerprint. As before,
that is an observation and not evidence.

## Identities at `dde1686`

Commit: `dde168628270f6d1a38a292785b1185ec9487f97`. It records the outcome of the
independent delta review (`governance/reviews/AMD-003-delta-review.md`, commit
`9c3db94`) in the registers, STATE and DEC-008 notes, and changes no code.
Source fingerprint (v3, schema 0.4), both runs, before and after:
`f533e146d305b663c7381ed554a466cd4dfaf851bd124a9a3f1a8843b3177966`.
DEVELOPMENT manifest SHA-256:
`b33ed08da1e863c5472b2bbe350114881d655df21d9a3363a301bed5771b71cb`.
ACCEPTANCE_CANDIDATE manifest SHA-256:
`cbf2d5c22d3efc14d49c1a28058bdee43b246618b72b6c44f86c2b2b9b8d34b1`.
Tests: `COUNTS discovered=274 executed=274 skipped=0` in both runs. These are
author runs, not independent verification.

## Limits

Same user, same author context, unsigned digests. A gate pass on the HP host
covers only the exact commit tested. The evidence commit that adds this
directory has a different source identity and is re-verified separately. It
does not inherit these exact-revision observations.
