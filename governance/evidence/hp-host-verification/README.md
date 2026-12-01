# HP host verification record

These are retained author engineering observations from the HP OMEN Windows
desktop, the verification host authorized by AMD-003/APR-005. They are not
accepted benchmark results, formal evidence tiers, human approvals, independent
S2 audit reports or Windows supported-platform verification (DEFER-006).
Raw bytes are preserved exactly as produced. `.gitattributes` in this directory
turns off line-ending conversion, because Windows logs contain CRLF and the
repository default would rewrite them and break the recorded digests.

## How each run was made

`hp-run.ps1` is the launcher (TOOL-003). Its parameters are branch, expected
commit, run id and mode. For each run it:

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

## Limits

Same user, same author context, unsigned digests. A gate pass on the HP host
covers only the exact commit tested. The evidence commit that adds this
directory has a different source identity and is re-verified separately. It
does not inherit these exact-revision observations.
