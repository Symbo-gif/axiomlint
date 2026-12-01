import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from hygiene_check import check as hygiene_check
from local_check import (
    EXECUTABLE, LOCAL_RUN_SCHEMA_VERSION, POSIX_PATH, REGULAR, SOURCE_IDENTITY_ALGORITHM,
    child_environment, command_inventory, console_text, git_tracks_filemode, git_view_mode, index_modes,
    invoke, same_path, source_identity, tree_digest,
)
import local_check

# SHA-256 of the exact local-run 0.2 schema bytes pinned before AMD-003.
HISTORICAL_LOCAL_RUN_0_2_SHA256 = "1462261e123749549ae20e5c84db9eeea4e7554c616db2c256aa4ba504954904"
HISTORICAL_LOCAL_RUN_0_3_SHA256 = "d54e03fa768ab83d8eafc5d4f63aeab3eba30b526b33354f43a8eb09852b1e2d"
import run_tests


class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def make_git(self):
        def git(*args):
            return subprocess.run(
                ["git", "-C", str(self.root), *args], check=True,
                capture_output=True,
            )
        git("init", "-b", "main")
        # Bytes, not text mode: Windows text mode would write CRLF and break cross-OS goldens.
        (self.root / "source.py").write_bytes(b"value = 1\n")
        (self.root / ".gitignore").write_bytes(b"artifacts/\n")
        git("config", "core.autocrlf", "false")
        git("add", ".")
        git("-c", "user.name=Test Fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "-m", "fixture")
        return git

    def test_clean_identity_has_commit_and_digest(self):
        self.make_git()
        commit, dirty, tree = source_identity(self.root)
        self.assertEqual(len(commit), 40)
        self.assertFalse(dirty)
        self.assertEqual(len(tree), 64)

    def test_dirty_modification_changes_tree(self):
        self.make_git()
        before = source_identity(self.root)
        (self.root / "source.py").write_text("value = 2\n")
        after = source_identity(self.root)
        self.assertTrue(after[1])
        self.assertNotEqual(before[2], after[2])

    def test_untracked_input_is_included(self):
        self.make_git()
        before = source_identity(self.root)
        (self.root / "new-input.txt").write_text("new")
        after = source_identity(self.root)
        self.assertTrue(after[1])
        self.assertNotEqual(before[2], after[2])

    def test_ignored_gate_artifacts_do_not_change_identity(self):
        self.make_git()
        before = source_identity(self.root)
        folder = self.root / "artifacts"
        folder.mkdir()
        (folder / "log").write_text("ignored")
        self.assertEqual(before, source_identity(self.root))

    def test_rename_changes_identity(self):
        self.make_git()
        (self.root / "untracked-old").write_text("same")
        before = source_identity(self.root)
        (self.root / "untracked-old").rename(self.root / "untracked-new")
        self.assertNotEqual(before[2], source_identity(self.root)[2])

    def test_umask_readwrite_permissions_do_not_change_git_source_identity(self):
        self.make_git()
        path = self.root / "source.py"
        path.chmod(0o644)
        before = source_identity(self.root)
        path.chmod(0o664)
        after = source_identity(self.root)
        self.assertEqual(before, after)

    def make_executable_as_git_sees_it(self, git):
        # Record +x in the index (what v3 hashes for tracked files); also set the
        # worktree bit so a later `git add` on a fileMode=true host keeps it.
        (self.root / "source.py").chmod(0o755)
        git("update-index", "--chmod=+x", "source.py")

    def test_worktree_only_chmod_of_tracked_file_is_dirty_not_a_new_fingerprint(self):
        self.make_git()
        before = source_identity(self.root)
        (self.root / "source.py").chmod(0o755)
        after = source_identity(self.root)
        self.assertEqual(before[2], after[2])
        # Where Git tracks the bit, the change is still visible as dirty state.
        self.assertEqual(after[1], git_tracks_filemode(self.root) and os.name != "nt")

    def test_untracked_executable_uses_worktree_bit_only_when_git_tracks_it(self):
        self.make_git()
        (self.root / "new.sh").write_bytes(b"echo\n")
        before = source_identity(self.root)[2]
        (self.root / "new.sh").chmod(0o755)
        after = source_identity(self.root)[2]
        if git_tracks_filemode(self.root) and os.name != "nt":
            self.assertNotEqual(before, after)
        else:
            self.assertEqual(before, after)

    def test_executable_bit_changes_source_identity(self):
        git = self.make_git()
        before = source_identity(self.root)
        self.make_executable_as_git_sees_it(git)
        self.assertNotEqual(before[2], source_identity(self.root)[2])

    def test_filemode_false_uses_index_mode_not_host_permissions(self):
        git = self.make_git()
        git("config", "core.fileMode", "false")
        before = source_identity(self.root)
        (self.root / "source.py").chmod(0o755)  # host bit only; Git does not see it
        self.assertEqual(before[2], source_identity(self.root)[2])
        git("update-index", "--chmod=+x", "source.py")
        self.assertNotEqual(before[2], source_identity(self.root)[2])

    def test_clean_fixture_digest_matches_cross_platform_golden(self):
        self.make_git()
        expected = tree_digest([
            (b".gitignore", REGULAR, b"artifacts/\n"), (b"source.py", REGULAR, b"value = 1\n"),
        ])
        self.assertEqual(expected, "051d18efd348e5b10f55ebf7933e067b09d9b7aa10031bba0677008f06c8c812")
        self.assertEqual(source_identity(self.root)[2], expected)

    def test_committed_executable_matches_golden_on_every_platform(self):
        git = self.make_git()
        self.make_executable_as_git_sees_it(git)
        git("add", "source.py")
        git("-c", "user.name=Test Fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "-m", "executable")
        commit, dirty, tree = source_identity(self.root)
        self.assertFalse(dirty)
        self.assertEqual(index_modes(self.root)[b"source.py"], EXECUTABLE)
        self.assertEqual(tree, tree_digest([
            (b".gitignore", REGULAR, b"artifacts/\n"), (b"source.py", EXECUTABLE, b"value = 1\n"),
        ]))

    def test_git_view_mode_rules(self):
        path = self.root / "plain"
        path.write_bytes(b"")
        for filemode in (False, True):
            self.assertEqual(git_view_mode(path, EXECUTABLE, filemode=filemode), EXECUTABLE)
            self.assertEqual(git_view_mode(path, REGULAR, filemode=filemode), REGULAR)
        self.assertEqual(git_view_mode(path, None, filemode=False), REGULAR)
        self.assertEqual(git_view_mode(path, None, filemode=True), REGULAR)
        path.chmod(0o755)
        # Tracked: the index wins even where the worktree bit differs.
        self.assertEqual(git_view_mode(path, REGULAR, filemode=True), REGULAR)
        self.assertEqual(git_view_mode(path, None, filemode=False), REGULAR)
        if os.name != "nt":
            self.assertEqual(git_view_mode(path, None, filemode=True), EXECUTABLE)

    def test_non_file_index_mode_fails_closed(self):
        git = self.make_git()
        blob = git("hash-object", "-w", "source.py").stdout.decode().strip()
        git("update-index", "--add", "--cacheinfo", f"120000,{blob},link")
        with self.assertRaises(ValueError):
            index_modes(self.root)
        with self.assertRaises(ValueError):
            source_identity(self.root)

    def test_tree_digest_is_length_prefixed_and_unambiguous(self):
        joined = tree_digest([(b"ab", REGULAR, b"c")])
        split = tree_digest([(b"a", REGULAR, b"bc")])
        self.assertNotEqual(joined, split)
        self.assertNotEqual(tree_digest([(b"a\nb", REGULAR, b"")]),
                            tree_digest([(b"a", REGULAR, b"\nb")]))
        self.assertEqual(tree_digest([(b"b", REGULAR, b""), (b"a", REGULAR, b"")]),
                         tree_digest([(b"a", REGULAR, b""), (b"b", REGULAR, b"")]))

    def test_filename_with_newline_is_unambiguous(self):
        self.make_git()
        name = self.root / "with\nnewline.txt"
        try:
            name.write_bytes(b"data")
        except OSError:
            # Windows forbids control characters in names; the length-prefixed
            # digest test above covers the encoding on every platform.
            self.assertEqual(os.name, "nt")
            name = self.root / "with unusual \u00e9 name.txt"
            name.write_bytes(b"data")
        before = source_identity(self.root)
        self.assertEqual(len(before[2]), 64)
        self.assertTrue(before[1])

    def test_git_forward_slash_toplevel_matches_native_root(self):
        self.make_git()
        toplevel = subprocess.run(
            ["git", "-C", str(self.root), "rev-parse", "--show-toplevel"],
            check=True, capture_output=True,
        ).stdout.decode().strip()
        self.assertTrue(same_path(toplevel, self.root))
        self.assertTrue(same_path(str(self.root.resolve()).replace("\\", "/"), self.root))
        self.assertFalse(same_path(str(self.root / "nested"), self.root))

    def test_console_relay_folds_crlf_but_raw_log_keeps_bytes(self):
        self.assertEqual(console_text(b"COUNTS a=1\r\nnext\r\n"), "COUNTS a=1\nnext\n")
        self.assertEqual(console_text(b"lone\rcr\n"), "lone\rcr\n")
        self.assertEqual(console_text(b"\xff\n"), "\ufffd\n")

    def test_manifest_constants_match_pinned_schemas(self):
        current = json.loads((ROOT / "schemas/local-run.schema.json").read_text(encoding="utf-8"))
        props = current["properties"]
        self.assertEqual(props["schema_version"]["const"], LOCAL_RUN_SCHEMA_VERSION)
        self.assertEqual(props["source_identity_algorithm"]["const"], SOURCE_IDENTITY_ALGORITHM)
        historical = (ROOT / "schemas/local-run-0.2.schema.json").read_bytes()
        self.assertEqual(hashlib.sha256(historical).hexdigest(), HISTORICAL_LOCAL_RUN_0_2_SHA256)
        self.assertNotEqual(SOURCE_IDENTITY_ALGORITHM, "sha256-path-bytes-gitmode-v1")
        self.assertNotEqual(SOURCE_IDENTITY_ALGORITHM, "sha256-path-bytes-gitview-mode-v2")
        v03 = ROOT / "schemas/local-run-0.3.schema.json"
        self.assertEqual(hashlib.sha256(v03.read_bytes()).hexdigest(), HISTORICAL_LOCAL_RUN_0_3_SHA256)
        old = json.loads(v03.read_text(encoding="utf-8"))["properties"]
        self.assertEqual((old["schema_version"]["const"], old["source_identity_algorithm"]["const"]),
                         ("0.3", "sha256-path-bytes-gitview-mode-v2"))

    def test_source_symlink_fails(self):
        self.make_git()
        (self.root / "link").symlink_to(self.root / "source.py")
        with self.assertRaises(ValueError):
            source_identity(self.root)

    def test_deleted_tracked_source_fails(self):
        self.make_git()
        (self.root / "source.py").unlink()
        with self.assertRaises(ValueError):
            source_identity(self.root)

    def test_non_git_directory_fails(self):
        with self.assertRaises(subprocess.CalledProcessError):
            source_identity(self.root)

    def test_nested_directory_cannot_inherit_parent_git_identity(self):
        self.make_git()
        nested = self.root / "nested"
        nested.mkdir()
        with self.assertRaises(ValueError):
            source_identity(nested)

    def test_child_environment_excludes_credentials_home_and_proxy(self):
        with patch.dict(os.environ, {
            "AXIOMLINT_TEST_SECRET": "not-to-copy", "HOME": "/private",
            "HTTPS_PROXY": "https://private.invalid", "OPENAI_API_KEY": "not-a-real-key",
        }):
            env = child_environment(self.root)
        self.assertNotIn("AXIOMLINT_TEST_SECRET", env)
        self.assertNotIn("HOME", env)
        self.assertNotIn("HTTPS_PROXY", env)
        self.assertNotIn("OPENAI_API_KEY", env)
        self.assertEqual(env["PYTHONHASHSEED"], "0")

    def test_posix_child_environment_is_fixed_allowlist(self):
        with patch.dict(os.environ, {"SYSTEMROOT": r"C:\Windows", "USERPROFILE": "/private"}):
            env = child_environment(self.root, windows=False)
        self.assertEqual(env["PATH"], POSIX_PATH)
        self.assertNotIn("SYSTEMROOT", env)
        self.assertNotIn("USERPROFILE", env)
        self.assertEqual(env["PYTHONUTF8"], "1")

    def test_windows_child_environment_keeps_system_vars_not_credentials(self):
        secret = {
            "SYSTEMROOT": r"C:\Windows", "TEMP": r"C:\Temp", "PATHEXT": ".COM;.EXE",
            "USERPROFILE": r"C:\Users\private", "APPDATA": r"C:\Users\private\AppData",
            "GITHUB_TOKEN": "not-a-real-token", "HTTPS_PROXY": "https://private.invalid",
            "PATH": os.pathsep.join([r"C:\Users\private\bin", os.environ.get("PATH", "")]),
        }
        with patch.dict(os.environ, secret):
            env = child_environment(self.root, windows=True)
        for name in ("SYSTEMROOT", "TEMP", "PATHEXT"):
            self.assertEqual(env[name], secret[name])
        for name in ("USERPROFILE", "APPDATA", "GITHUB_TOKEN", "HTTPS_PROXY", "HOME"):
            self.assertNotIn(name, env)
        self.assertNotIn(r"C:\Users\private\bin", env["PATH"])
        self.assertIn(os.path.dirname(sys.executable), env["PATH"].split(os.pathsep))

    def test_child_environment_can_run_python_and_git(self):
        self.make_git()
        for argv in ([sys.executable, "-c", "import tempfile, random; print(tempfile.gettempdir())"],
                     ["git", "-C", str(self.root), "rev-parse", "HEAD"]):
            exe = argv[0] if argv[0] == sys.executable else shutil.which(argv[0])
            result = subprocess.run([exe, *argv[1:]], env=child_environment(self.root),
                                    capture_output=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_command_inventory_mandatory_and_local(self):
        commands = command_inventory(sys.executable)
        self.assertEqual([x[0] for x in commands], ["governance", "hygiene", "syntax", "tests"])
        self.assertTrue(all(x[1][0] == sys.executable for x in commands))

    def test_failed_command_is_preserved_and_not_clean(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            report = invoke("failure", [sys.executable, "-c",
                            "import sys; print('negative outcome'); sys.exit(7)"],
                            self.root, self.root)
        self.assertEqual(report["status"], "FAIL")
        self.assertEqual(report["exit_code"], 7)
        self.assertIn(b"negative outcome", (self.root / "failure.stdout.log").read_bytes())

    def test_timeout_is_preserved(self):
        with contextlib.redirect_stdout(io.StringIO()):
            report = invoke("timeout", [sys.executable, "-c", "import time; time.sleep(1)"],
                            self.root, self.root, timeout=0.02)
        self.assertEqual(report["status"], "TIMEOUT")
        self.assertEqual(report["exit_code"], 124)

    def test_missing_executable_is_error(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            report = invoke("missing", ["/this/executable/does/not/exist"], self.root, self.root)
        self.assertEqual(report["status"], "ERROR")
        self.assertEqual(report["exit_code"], 127)

    def test_current_hygiene_passes(self):
        self.assertEqual(hygiene_check(ROOT), [])

    def test_hosted_workflow_rejected(self):
        folder = self.root / ".github/workflows"
        folder.mkdir(parents=True)
        (folder / "ci.yml").write_text("name: forbidden")
        self.assertTrue(any("prohibited" in x for x in hygiene_check(self.root)))

    def test_broken_document_link_rejected(self):
        (self.root / "README.md").write_text("[Missing](missing.md)")
        self.assertTrue(any("broken link" in x for x in hygiene_check(self.root)))

    def test_host_absolute_links_are_skipped_not_resolved(self):
        (self.root / "README.md").write_text(
            "[Laptop](/home/themichael/x.md) [Win](C:/Users/x/y.md) [Win2](D:\\a\\b.md) "
            "[Unc](\\\\server\\share\\c.md)", encoding="utf-8")
        self.assertFalse(any("broken link" in x for x in hygiene_check(self.root)))

    def test_relative_link_with_drive_like_name_is_still_checked(self):
        (self.root / "README.md").write_text("[Rel](C-drive/missing.md)",
                                             encoding="utf-8")
        broken = [x for x in hygiene_check(self.root) if "broken link" in x]
        self.assertEqual(len(broken), 1, broken)

    def test_broken_link_message_uses_forward_slashes(self):
        (self.root / "docs").mkdir(exist_ok=True)
        (self.root / "docs" / "page.md").write_text("[Missing](missing.md)", encoding="utf-8")
        self.assertIn("docs/page.md: broken link missing.md", hygiene_check(self.root))

    def test_acceptance_refuses_dirty_tree_before_commands(self):
        self.make_git()
        (self.root / "untracked").write_text("dirty")
        with patch.object(local_check, "ROOT", self.root), patch.object(
            local_check, "invoke"
        ) as invoked, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(local_check.main(["--require-clean"]), 1)
            invoked.assert_not_called()

    def test_acceptance_cannot_disable_record_capture(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            local_check.main(["--require-clean", "--no-record"])
        self.assertEqual(error.exception.code, 2)

    def test_empty_test_selection_fails(self):
        empty = unittest.TestSuite()
        with patch.object(unittest.defaultTestLoader, "discover", return_value=empty):
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(run_tests.run(), 1)
