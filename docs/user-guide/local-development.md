# Local development and handoff

Run commands from the project root on an authorized local verification host
(AMD-003): the laptop, or the HP Windows desktop. No install is needed.

```sh
python3 tools/local_check.py
python3 tools/verify_local_run.py artifacts/gates/RUN-ID --check-current-source
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m axiomlint status
PYTHONPATH=src python3 -m axiomlint inventory examples/absolute.py
PYTHONPATH=src python3 -m axiomlint governance check --root .
```

On the HP Windows desktop (Windows PowerShell 5.1, Python 3.14 as `python`),
use a fresh scratch clone of the exact pushed commit for every run, and send
native output to files instead of the console:

```powershell
git -c http.sslBackend=openssl clone -q https://github.com/Symbo-gif/axiomlint ax
cd ax; git checkout BRANCH
python tools/local_check.py > gate.stdout.txt 2> gate.stderr.txt
python tools/local_check.py --require-clean > clean.stdout.txt 2> clean.stderr.txt
python tools/verify_local_run.py artifacts/gates/RUN-ID --check-current-source > verify.stdout.txt 2> verify.stderr.txt
```

Delete the scratch clone after copying `artifacts/gates` and the logs into the
repository evidence tree. The retained HP launchers (`hp-run-wp002-v2.ps1` under
`governance/evidence/wp002-s1-hp/`) do this and also record a host-exclusivity
guard; a run with overlap is not evidence (DEC-010, exit 4 HOST_NOT_EXCLUSIVE).
The gate's tests step has a 600 s timeout and a 300 s stop rule recorded per
manifest schema version (DEC-011); `verify_local_run.py` fails closed for a
schema version it has no recorded limits for.

## Requirements and traceability

`axiomlint governance check` also runs the WP-002 traceability check
(`src/axiomlint/traceability.py`) and prints its verdict. PASS needs no errors
and no open ambiguity; open `AMB-` decisions give INCONCLUSIVE, which is the
expected state until the principal resolves them. The check covers the
requirement register, reverse links, the per-clause plan inventory, baseline
change control for the register and the clause inventory, and decision-backed
clause dispositions. To change a requirement or clause, edit it and record the
change in `governance/requirements/baseline-history.json` or
`clause-inventory-history.json`; an unrecorded edit fails. Structural validity
is not approval and not implementation.

`inventory` is static metadata, not a defect detector. The deliberately faulty
example must not receive a NO_FINDING or proof claim merely because parsing works.

CLI exits: 0 means the selected operation completed (structural validity or
inventory only), 1 means governance/test check failure, 2 means usage/data error
or inventory parse diagnostics. No exit code means correctness.

Gate runs use unique directories under artifacts/gates. Each has a manifest and
raw per-command logs with digests. A failed run is retained. Avoid reusing a run
directory. Run with `--require-clean` only after committing source; it refuses a
dirty/unversioned tree and is still not an independent approval.

Do not use a shell pipe that hides the command's exit status. If displaying logs
with tee, use `set -o pipefail`. Source-tree fingerprints exclude Git-ignored
artifacts but include untracked nonignored files, file names and the Git
user-executable mode, not umask-dependent read/write permissions. Credentials
and the complete host environment are never captured.

The verifier checks manifest/schema, raw log digests/sizes, exact command
inventory, exit/status consistency and nonempty test counts. With
`--check-current-source`, it also compares the current Git/source-tree identity.
It is a separate byte-integrity check, not a different reviewer or authenticated
signature. Historical evidence can be checked without current-source matching.

## Independent review

Hand the reviewer the S1 commit, full package contract, requirements, raw gate
directory and limitations. Reviewer starts a new context, reads actual contracts
and source, reproduces checks, records examined scope, then commits an S2 audit
report. This authoring session must not invent that review.

## Environment portability

Implemented/tested environment is to be recorded from actual runs on an
authorized host; each manifest names its Python, platform and machine.
An author-run fresh local checkout passed the recorded suite; that is not an
independent environment or S2 review. Running the gate on the HP Windows host
is not Windows supported-platform verification (DEFER-006). Locked environments,
Nix/OCI and package installation remain deferred; isolated pinned tool installs
are allowed only as AMD-003 describes. The optional pre-commit configuration uses a local
hook but is not installed. No hosted workflow is present.
