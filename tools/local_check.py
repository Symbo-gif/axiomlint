"""Local-only source-bound development gate; no hosted operations or resolvers.

Executes trusted repository tooling/tests. It is not a hostile-code sandbox.
"""

import argparse
import hashlib
import os
import platform
import shutil
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from axiomlint.evidence.store import canonical_json, sha256  # noqa: E402
from axiomlint.schema import load_json, validate  # noqa: E402


SOURCE_IDENTITY_ALGORITHM = "sha256-path-bytes-gitindex-mode-v3"
LOCAL_RUN_SCHEMA_VERSION = "0.5"
# Per-command timeout in seconds, recorded in each 0.5 manifest row and checked
# by verify_local_run (DEC-011). Runs under schemas 0.2-0.4 used a fixed 120 s.
DEFAULT_TIMEOUT_SECONDS = 120
COMMAND_TIMEOUTS = {"governance": 120, "hygiene": 120, "syntax": 120, "tests": 600}
# DEC-011 stop rule: a tests step longer than 300 s means stop and report. The
# gate prints STOP_RULE_EXCEEDED and fails the run (FIND-WP002-S2-009).
STOP_RULE_SECONDS = {"tests": 300}
REGULAR, EXECUTABLE = 0o100644, 0o100755


def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE)


def same_path(git_path: str, root: Path) -> bool:
    """Compare Git's path spelling (forward slashes on Windows) with a Path."""
    def norm(value: Path) -> str:
        return os.path.normcase(os.path.normpath(str(value.resolve())))
    return norm(Path(git_path)) == norm(root)


def index_modes(root: Path) -> dict[bytes, int]:
    """Git index modes for tracked paths; unmerged or non-file entries fail closed."""
    modes: dict[bytes, int] = {}
    for entry in git(root, "ls-files", "-s", "-z").split(b"\0"):
        if not entry:
            continue
        meta, _, name = entry.partition(b"\t")
        mode, _, stage = meta.split(b" ")
        if stage != b"0":
            raise ValueError(f"Unmerged index entry: {name!r}")
        value = int(mode, 8)
        if value not in (REGULAR, EXECUTABLE):
            raise ValueError(f"Unsupported Git index mode {mode.decode()} for {name!r}")
        modes[name] = value
    return modes


def git_tracks_filemode(root: Path) -> bool:
    """Git's effective core.fileMode (default true); false on typical Windows clones."""
    try:
        value = git(root, "config", "--type=bool", "core.fileMode").decode().strip()
    except subprocess.CalledProcessError as exc:
        if exc.returncode == 1:  # unset: Git's documented default is true
            return True
        raise
    return value == "true"


def git_view_mode(path: Path, indexed: int | None, filemode: bool) -> int:
    """Mode Git records for this file (algorithm v3).

    Tracked files always use their index mode, whatever core.fileMode says, so
    the same index gives the same fingerprint on every host. A worktree-only
    chmod of a tracked file shows up in the dirty flag, not the fingerprint.
    Untracked files use the user-executable bit only where core.fileMode=true
    (POSIX), and are non-executable otherwise, as Git would add them.
    Umask-dependent read/write bits are never part of source identity.
    """
    if indexed is not None:
        return indexed
    if filemode:
        return EXECUTABLE if path.stat().st_mode & 0o100 else REGULAR
    return REGULAR


def tree_digest(entries: list[tuple[bytes, int, bytes]]) -> str:
    """Length-prefixed, unambiguous digest of (path, Git mode, content) entries."""
    digest = hashlib.sha256()
    for name, mode, content in sorted(entries):
        digest.update(len(name).to_bytes(8, "big"))
        digest.update(name)
        digest.update(mode.to_bytes(4, "big"))
        digest.update(len(content).to_bytes(8, "big"))
        digest.update(hashlib.sha256(content).digest())
    return digest.hexdigest()


def source_identity(root: Path) -> tuple[str, bool, str]:
    commit = git(root, "rev-parse", "--verify", "HEAD").decode().strip()
    if not same_path(git(root, "rev-parse", "--show-toplevel").decode().strip(), root):
        raise ValueError("Project root must be its own Git worktree")
    dirty = bool(git(root, "status", "--porcelain=v1", "--untracked-files=all"))
    names = sorted(set(git(root, "ls-files", "-c", "-o", "--exclude-standard", "-z").split(b"\0")) - {b""})
    if not names:
        raise ValueError("No source files")
    modes = index_modes(root)
    filemode = git_tracks_filemode(root)
    entries = []
    for name in names:
        path = root / os.fsdecode(name)
        if path.is_symlink():
            raise ValueError(f"Source symlink prohibited: {name!r}")
        if not path.is_file():
            raise ValueError(f"Source missing/nonregular: {name!r}")
        # Paths are Git's forward-slash UTF-8 spelling on every OS; bytes are the
        # worktree bytes actually tested; mode is Git's view, not host permissions.
        entries.append((name, git_view_mode(path, modes.get(name), filemode), path.read_bytes()))
    return commit, dirty, tree_digest(entries)


POSIX_PATH = "/usr/local/bin:/usr/bin:/bin"
WINDOWS_PASSTHROUGH = ("SYSTEMROOT", "WINDIR", "SYSTEMDRIVE", "COMSPEC", "PATHEXT", "TEMP", "TMP")


def windows_path(python: str) -> str:
    """Only the Python, Git and OS system directories; no user PATH inheritance."""
    system_root = os.environ.get("SYSTEMROOT", r"C:\Windows")
    folders = [os.path.dirname(python)]
    found = shutil.which("git")
    if found:
        folders.append(os.path.dirname(os.path.abspath(found)))
    folders += [os.path.join(system_root, "System32"), system_root]
    unique: list[str] = []
    for folder in folders:
        if folder and os.path.normcase(folder) not in map(os.path.normcase, unique):
            unique.append(folder)
    return os.pathsep.join(unique)


def child_environment(root: Path, windows: bool | None = None) -> dict[str, str]:
    # No HOME/USERPROFILE, token, credential, proxy, API key or model endpoint inheritance.
    windows = os.name == "nt" if windows is None else windows
    env = {
        "PATH": windows_path(sys.executable) if windows else POSIX_PATH, "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8", "TZ": "UTC", "PYTHONHASHSEED": "0",
        "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(root / "src"),
        "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8",
    }
    if windows:
        # Windows processes need these to start Python, Git and temp files; none is a credential.
        env.update({name: os.environ[name] for name in WINDOWS_PASSTHROUGH if name in os.environ})
    return env


def command_inventory(python: str) -> list[tuple[str, list[str]]]:
    return [
        ("governance", [python, "-m", "axiomlint", "governance", "check", "--root", "."]),
        ("hygiene", [python, "tools/hygiene_check.py"]),
        ("syntax", [python, "tools/hygiene_check.py", "--syntax"]),
        ("tests", [python, "tools/run_tests.py"]),
    ]


def console_text(raw: bytes) -> str:
    """Child output for console relay only: UTF-8, CRLF folded to LF."""
    return raw.decode("utf-8", errors="replace").replace("\r\n", "\n")


def invoke(name: str, argv: list[str], root: Path, directory: Path | None,
           timeout: float = DEFAULT_TIMEOUT_SECONDS) -> dict:
    started = time.monotonic()
    try:
        result = subprocess.run(
            argv, cwd=root, env=child_environment(root), capture_output=True,
            timeout=timeout, check=False,
        )
        stdout, stderr, code = result.stdout, result.stderr, result.returncode
        status = "PASS" if code == 0 else "FAIL"
    except subprocess.TimeoutExpired as exc:
        stdout, stderr, code = exc.stdout or b"", exc.stderr or b"", 124
        status = "TIMEOUT"
    except OSError as exc:
        stdout, stderr, code = b"", str(exc).encode(), 127
        status = "ERROR"
    elapsed = time.monotonic() - started
    if directory is not None:
        (directory / f"{name}.stdout.log").write_bytes(stdout)
        (directory / f"{name}.stderr.log").write_bytes(stderr)
    print(f"{name}: {status} exit={code} ({elapsed:.3f}s)")
    # Relay outputs so the local operator sees failures and actual test counts.
    # The raw logs above keep exact bytes; the console copy drops the child's CR
    # so a Windows text-mode stream does not turn CRLF into CR CR LF.
    if stdout:
        print(console_text(stdout), end="")
    if stderr:
        print(console_text(stderr), end="", file=sys.stderr)
    return {
        "name": name, "argv": argv, "exit_code": code, "status": status,
        "wall_seconds": elapsed, "timeout_seconds": timeout, "stdout_sha256": sha256(stdout),
        "stderr_sha256": sha256(stderr), "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
    }


def stop_rule_breaches(commands: list[dict]) -> list[str]:
    """Names of commands whose wall time exceeds their DEC-011 stop limit."""
    return [row["name"] for row in commands
            if row["name"] in STOP_RULE_SECONDS and row["wall_seconds"] > STOP_RULE_SECONDS[row["name"]]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-clean", action="store_true")
    parser.add_argument("--no-record", action="store_true", help="Development only, no acceptance")
    args = parser.parse_args(argv)
    if args.require_clean and args.no_record:
        parser.error("Acceptance candidate must retain a run record")
    started = datetime.now(timezone.utc).isoformat()
    try:
        commit, dirty, tree = source_identity(ROOT)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"FAIL: cannot establish source identity: {exc}", file=sys.stderr)
        return 1
    if args.require_clean and dirty:
        print("FAIL: acceptance requires clean Git worktree", file=sys.stderr)
        return 1
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-") + uuid.uuid4().hex[:12]
    directory = None if args.no_record else ROOT / "artifacts" / "gates" / run_id
    if directory is not None:
        directory.mkdir(parents=True, exist_ok=False)
    commands = [
        invoke(name, command, ROOT, directory, COMMAND_TIMEOUTS[name])
        for name, command in command_inventory(sys.executable)
    ]
    try:
        after_commit, after_dirty, after_tree = source_identity(ROOT)
        unchanged = (commit, dirty, tree) == (after_commit, after_dirty, after_tree)
    except (OSError, ValueError, subprocess.SubprocessError):
        after_tree, unchanged = "0" * 64, False
    breaches = stop_rule_breaches(commands)
    for name in breaches:
        print(f"STOP_RULE_EXCEEDED {name} wall>{STOP_RULE_SECONDS[name]}s: stop and report (DEC-011)",
              file=sys.stderr)
    passed = unchanged and not breaches and all(command["status"] == "PASS" for command in commands)
    schema_path = ROOT / "schemas/local-run.schema.json"
    schema_bytes = schema_path.read_bytes()
    manifest = {
        "schema_version": LOCAL_RUN_SCHEMA_VERSION, "run_id": run_id,
        "source_identity_algorithm": SOURCE_IDENTITY_ALGORITHM,
        "manifest_schema_sha256": sha256(schema_bytes),
        "kind": "ACCEPTANCE_CANDIDATE" if args.require_clean else "DEVELOPMENT",
        "status": "PASS" if passed else "FAIL", "commit": commit, "dirty": dirty,
        "source_tree_sha256": tree, "source_tree_after_sha256": after_tree,
        "python": sys.version, "platform": platform.platform(), "machine": platform.machine(),
        "environment_policy": "ALLOWLIST_NO_CREDENTIALS", "started_utc": started,
        "commands": commands,
        "limitations": [
            "Not independent S2, maintainer approval, package closure or security certification",
            "Trusted repository tests only; no subject-code sandbox or memory/PID/output isolation",
            "No hosted checks, network clients, dependency resolvers or model/solver calls invoked",
            "Child allowlist is hygiene, not enforcement preventing trusted tests from networking",
            "Ruff/mypy/coverage/SCA/SBOM/Nix/OCI/formal backends deferred; Windows is an AMD-003 host, not a release platform claim",
            "Local unsigned digests do not provide authenticated malicious-host protection",
        ],
    }
    validate(manifest, load_json(schema_path))
    if directory is not None:
        content = canonical_json(manifest)
        (directory / "manifest.json").write_bytes(content)
        (directory / "manifest.schema.json").write_bytes(schema_bytes)
        (directory / "manifest.sha256").write_text(sha256(content) + "\n", encoding="ascii")
        print(f"RUN_DIRECTORY={directory}")
        print(f"MANIFEST_SHA256={sha256(content)}")
    print(f"LOCAL_GATE={'PASS' if passed else 'FAIL'} source_unchanged={unchanged} commit={commit} dirty={dirty}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
