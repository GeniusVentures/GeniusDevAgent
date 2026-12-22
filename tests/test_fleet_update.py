import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
import shutil
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gdalib import common, rules  # noqa: E402
import gda_fleet_update  # noqa: E402
from test_check import make_tree, write  # noqa: E402


class FleetUpdateTests(unittest.TestCase):
    """Offline end-to-end runs of gda_fleet_update against bare file-path origins."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        # GeniusDevAgent fixture root: real gda.py, valid tree, HEAD == origin/main.
        self.gda_root = base / "gda"
        self.gda_root.mkdir()
        shutil.copyfile(str(common.ROOT / "gda.py"), str(self.gda_root / "gda.py"))
        shutil.copytree(str(common.ROOT / "gdalib"), str(self.gda_root / "gdalib"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copyfile(str(common.ROOT / ".gitignore"), str(self.gda_root / ".gitignore"))
        make_tree(self.gda_root)
        self.git(self.gda_root, "init")
        self.git(self.gda_root, "config", "user.name", "Test")
        self.git(self.gda_root, "config", "user.email", "test@example.invalid")
        self.git(self.gda_root, "add", ".")
        self.git(self.gda_root, "commit", "-m", "root base")
        self.git(self.gda_root, "branch", "-M", "main")
        self.gda_origin = base / "gda-origin.git"
        self.git(base, "init", "--bare", str(self.gda_origin))
        self.git(self.gda_origin, "symbolic-ref", "HEAD", "refs/heads/main")
        self.git(self.gda_root, "remote", "add", "origin", str(self.gda_origin))
        self.git(self.gda_root, "push", "-u", "origin", "main")
        # Fleet bare origin plus the managed project clone under the scan folder.
        self.origin = base / "origin.git"
        self.git(base, "init", "--bare", str(self.origin))
        self.git(self.origin, "symbolic-ref", "HEAD", "refs/heads/main")
        self.fleet = base / "fleet"
        self.fleet.mkdir()
        self.repo = self.fleet / "project"
        self.git(base, "clone", str(self.origin), str(self.repo))
        self.git(self.repo, "config", "user.name", "Test")
        self.git(self.repo, "config", "user.email", "test@example.invalid")
        write(self.repo / "README.md", "project\n")
        write(self.repo / "sub" / "AGENTS.md", "nested project doc\n")
        write(self.repo / "sub" / "src.py", "print('app')\n")
        self.git(self.repo, "add", ".")
        self.git(self.repo, "commit", "-m", "initial commit")
        self.git(self.repo, "branch", "-M", "main")
        self.gda_rules("add", "--sections", "core")
        self.git(self.repo, "add", "AGENTS.md", "CLAUDE.md")
        self.git(self.repo, "commit", "-m", "adopt shared rules")
        self.git(self.repo, "push", "-u", "origin", "main")

    def git(self, cwd, *args, check=True):
        result = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True)
        if check and result.returncode:
            raise AssertionError("git {} failed: {}".format(" ".join(args), result.stderr))
        return result

    def gda_rules(self, action, *args):
        result = subprocess.run(
            [sys.executable, str(self.gda_root / "gda.py"), "rules", action, str(self.repo)]
            + list(args), cwd=str(self.gda_root), capture_output=True, text=True)
        if result.returncode:
            raise AssertionError("gda rules {} failed: {}".format(action, result.stderr))
        return result

    def run_fleet(self):
        out, err = io.StringIO(), io.StringIO()
        argv = ["gda_fleet_update.py", str(self.fleet), "--gda", str(self.gda_root)]
        with mock.patch.object(sys, "argv", argv), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = gda_fleet_update.main()
        return code, out.getvalue() + err.getvalue()

    def rev(self, ref):
        return self.git(self.repo, "rev-parse", ref).stdout.strip()

    def remote_refs(self):
        out = self.git(self.repo, "ls-remote", "--heads", "origin").stdout
        return {line.split("\t")[1] for line in out.splitlines() if line}

    def remote_sha(self, branch):
        out = self.git(self.repo, "ls-remote", "--heads", "origin",
                       "refs/heads/" + branch).stdout
        return out.split("\t")[0].strip() if out.strip() else None

    def advance_root(self):
        """Move the rules source forward and publish it (blocks become stale)."""
        write(self.gda_root / "rules" / "core.md", "core text v2\n")
        self.git(self.gda_root, "add", ".")
        self.git(self.gda_root, "commit", "-m", "rules v2")
        self.git(self.gda_root, "push", "origin", "main")

    def add_develop(self):
        self.git(self.repo, "branch", "develop")
        self.git(self.repo, "push", "-u", "origin", "develop")

    def advance_bare(self, bare, branch, name, note="remote work\n"):
        """Advance <branch> on a bare origin from an explicit-branch clone."""
        remote = Path(self.tmp.name) / name
        self.git(Path(self.tmp.name), "clone", str(bare), str(remote))
        self.git(remote, "config", "user.name", "Test")
        self.git(remote, "config", "user.email", "test@example.invalid")
        self.git(remote, "checkout", "--quiet", "-B", branch, "origin/" + branch)
        write(remote / "remote-note.txt", note)
        self.git(remote, "add", ".")
        self.git(remote, "commit", "-m", "remote work on " + branch)
        self.git(remote, "push", "origin", branch)
        return remote

    def local_diverge(self, name):
        """Commit a local change touching files other than AGENTS.md."""
        write(self.repo / name, "local work\n")
        self.git(self.repo, "add", name)
        self.git(self.repo, "commit", "-m", "local work")

    def test_stale_rules_updates_and_pushes(self):
        self.add_develop()
        self.advance_root()
        before = self.rev("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertIn("develop: pushed", out)
        self.assertNotEqual(self.rev("main"), before)
        self.assertEqual(self.remote_sha("main"), self.rev("main"))
        self.assertEqual(self.remote_sha("develop"), self.rev("develop"))

    def test_unpushed_prior_update_pushed_when_current(self):
        self.add_develop()
        self.advance_root()
        self.git(self.repo, "checkout", "--quiet", "develop")
        self.gda_rules("update")
        self.git(self.repo, "add", "AGENTS.md")
        self.git(self.repo, "commit", "-m", "rules v2 on develop")
        self.git(self.repo, "push", "origin", "develop")
        self.git(self.repo, "checkout", "--quiet", "main")
        self.gda_rules("update")
        self.git(self.repo, "add", "AGENTS.md")
        self.git(self.repo, "commit", "-m", "rules v2 on main")
        before = self.rev("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertIn("develop: current (nothing to push)", out)
        self.assertEqual(self.rev("main"), before)
        self.assertEqual(self.remote_sha("main"), self.rev("main"))
        self.assertEqual(self.remote_sha("develop"), self.rev("develop"))

    def test_working_branch_never_pushed(self):
        self.add_develop()
        self.git(self.repo, "checkout", "-b", "feature")
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertIn("develop: pushed", out)
        self.assertEqual(self.remote_refs(), {"refs/heads/main", "refs/heads/develop"})
        self.assertEqual(self.remote_sha("main"), self.rev("main"))
        self.assertEqual(self.remote_sha("develop"), self.rev("develop"))
        subject = self.git(self.repo, "log", "-1", "--format=%s", "feature").stdout.strip()
        self.assertEqual(subject, gda_fleet_update.MESSAGE)

    def test_divergent_branch_not_pushed_no_force(self):
        self.add_develop()
        self.advance_bare(self.origin, "main", "remote2")
        advanced = self.remote_sha("main")
        write(self.repo / "notes.txt", "local work\n")
        self.git(self.repo, "add", ".")
        self.git(self.repo, "commit", "-m", "local work")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertEqual(self.remote_sha("main"), advanced)

    def test_push_rejection_reported_as_failure(self):
        self.add_develop()
        hook = self.origin / "hooks" / "pre-receive"
        hook.write_bytes(b"#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        before_main = self.remote_sha("main")
        before_develop = self.remote_sha("develop")
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("main: failed", out)
        self.assertIn("develop: failed", out)
        self.assertEqual(self.remote_sha("main"), before_main)
        self.assertEqual(self.remote_sha("develop"), before_develop)

    def test_reverted_change_blocks_push(self):
        agents = self.repo / "AGENTS.md"
        with open(str(agents), "ab") as handle:
            handle.write(b"\nlocal note outside the block\n")
        self.git(self.repo, "add", "AGENTS.md")
        self.git(self.repo, "commit", "-m", "note")
        write(self.repo / "app.py", "print('app')\n")
        self.git(self.repo, "add", ".")
        self.git(self.repo, "commit", "-m", "touch app")
        self.git(self.repo, "rm", "--quiet", "app.py")
        self.git(self.repo, "commit", "-m", "revert app")
        before = self.remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("app.py", out)
        self.assertEqual(self.remote_sha("main"), before)

    def test_remote_absent_branch_not_published(self):
        self.git(self.repo, "branch", "develop")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("develop: divergent", out)
        self.assertEqual(self.remote_refs(), {"refs/heads/main"})

    def test_root_not_at_origin_main_refuses(self):
        write(self.gda_root / "rules" / "cpp.md", "cpp text v2\n")
        self.git(self.gda_root, "add", ".")
        self.git(self.gda_root, "commit", "-m", "unapproved root change")
        before = self.rev("main")
        before_refs = self.remote_refs()
        out, err = io.StringIO(), io.StringIO()
        argv = ["gda_fleet_update.py", str(self.fleet), "--gda", str(self.gda_root)]
        with mock.patch.object(sys, "argv", argv), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            with self.assertRaises(SystemExit) as raised:
                gda_fleet_update.main()
        self.assertEqual(raised.exception.code, 2)
        self.assertEqual(self.rev("main"), before)
        self.assertEqual(self.remote_refs(), before_refs)

    def test_dirty_gdalib_refuses(self):
        write(self.gda_root / "gdalib" / "common.py", "# local edit\n")
        before = self.rev("main")
        before_refs = self.remote_refs()
        out, err = io.StringIO(), io.StringIO()
        argv = ["gda_fleet_update.py", str(self.fleet), "--gda", str(self.gda_root)]
        with mock.patch.object(sys, "argv", argv), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            with self.assertRaises(SystemExit) as raised:
                gda_fleet_update.main()
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("gdalib/ or rules/ has uncommitted changes", err.getvalue())
        self.assertEqual(self.rev("main"), before)
        self.assertEqual(self.remote_refs(), before_refs)

    def test_merge_resolution_smuggle_blocks_push(self):
        agents = self.repo / "AGENTS.md"
        base = agents.read_bytes()
        with open(str(agents), "wb") as handle:
            handle.write(base + b"\nnote A\n")
        self.git(self.repo, "add", "AGENTS.md")
        self.git(self.repo, "commit", "-m", "note A")
        self.git(self.repo, "branch", "side", "origin/main")
        self.git(self.repo, "checkout", "--quiet", "side")
        with open(str(agents), "wb") as handle:
            handle.write(base + b"\nnote B\n")
        self.git(self.repo, "add", "AGENTS.md")
        self.git(self.repo, "commit", "-m", "note B")
        self.git(self.repo, "checkout", "--quiet", "main")
        self.git(self.repo, "merge", "--no-commit", "--no-ff", "side", check=False)
        with open(str(agents), "wb") as handle:
            handle.write(base + b"\nnote A\nnote B\n")
        write(self.repo / "smuggled.txt", "smuggled\n")
        self.git(self.repo, "add", "AGENTS.md", "smuggled.txt")
        self.git(self.repo, "commit", "-m", "merge side")
        before = self.remote_sha("main")
        # Per-commit enumeration misses the merge-resolution content...
        log_files = self.git(self.repo, "log", "--format=", "--name-only",
                             "origin/main..main").stdout.split()
        self.assertNotIn("smuggled.txt", log_files)
        # ...so only the union predicate catches it.
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("smuggled.txt", out)
        self.assertEqual(self.remote_sha("main"), before)

    def test_main_in_other_worktree_not_pushed_repo_fails(self):
        self.add_develop()
        self.git(self.repo, "checkout", "-b", "feature")
        self.advance_root()
        wt = Path(self.tmp.name) / "wt-main"
        self.git(self.repo, "worktree", "add", str(wt), "main")
        self.addCleanup(self.git, self.repo, "worktree", "remove", "--force", str(wt))
        before_main = self.remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("SKIPPED/FAILED", out)
        self.assertIn("1 repo(s) skipped/failed", out)
        self.assertIn("develop: pushed", out)
        self.assertEqual(self.remote_sha("main"), before_main)
        self.assertEqual(self.remote_sha("develop"), self.rev("develop"))
        self.assertNotIn("refs/heads/feature", self.remote_refs())

    def test_rename_evasion_blocks_push(self):
        # origin/main carries a valid block under another name and no
        # AGENTS.md; a single git mv renames it into AGENTS.md.
        self.git(self.repo, "rm", "--quiet", "AGENTS.md", "CLAUDE.md")
        root_head = self.git(self.gda_root, "rev-parse", "HEAD").stdout.strip()
        write(self.repo / "block.md",
              rules.render_block(self.gda_root, ["core"], root_head, "\n"))
        self.git(self.repo, "add", ".")
        self.git(self.repo, "commit", "-m", "carry the block under another name")
        self.git(self.repo, "push", "origin", "main")
        self.git(self.repo, "mv", "block.md", "AGENTS.md")
        self.git(self.repo, "commit", "-m", "rename into AGENTS.md")
        before = self.remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("block.md", out)
        self.assertEqual(self.remote_sha("main"), before)

    def test_enumeration_failure_fails_closed(self):
        self.advance_root()
        before = self.remote_sha("main")
        real_git = gda_fleet_update.git

        def failing_git(repo, *args, check=True):
            if args[0] in ("log", "diff") and "--name-only" in args:
                return subprocess.CompletedProcess(("git",) + args, 128, "", "fatal: bad object")
            return real_git(repo, *args, check=check)

        out, err = io.StringIO(), io.StringIO()
        argv = ["gda_fleet_update.py", str(self.fleet), "--gda", str(self.gda_root)]
        with mock.patch.object(sys, "argv", argv), \
                mock.patch.object(gda_fleet_update, "git", failing_git), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = gda_fleet_update.main()
        self.assertEqual(code, 1)
        self.assertIn("main: failed", out.getvalue() + err.getvalue())
        self.assertEqual(self.remote_sha("main"), before)
        report = {"committed": [], "pushed": [], "current": [], "divergent": [], "failed": []}
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(gda_fleet_update, "git", failing_git), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            gda_fleet_update.publish(self.gda_root, self.repo, "main", report)
        self.assertEqual(len(report["failed"]), 1)
        self.assertEqual(report["pushed"], [])

    def test_paired_merge_netting_blocks_push(self):
        agents = self.repo / "AGENTS.md"
        base = agents.read_bytes()
        self.git(self.repo, "branch", "side", "origin/main")
        self.git(self.repo, "checkout", "--quiet", "side")
        self.git(self.repo, "commit", "--allow-empty", "-m", "side empty 1")
        self.git(self.repo, "checkout", "--quiet", "main")
        with open(str(agents), "wb") as handle:
            handle.write(base + b"\nnote A\n")
        self.git(self.repo, "add", "AGENTS.md")
        self.git(self.repo, "commit", "-m", "note A")
        self.git(self.repo, "merge", "--no-commit", "--no-ff", "side", check=False)
        write(self.repo / "smuggled.txt", "smuggled\n")
        self.git(self.repo, "add", "smuggled.txt")
        self.git(self.repo, "commit", "-m", "M1 adds smuggled")
        self.git(self.repo, "checkout", "--quiet", "side")
        self.git(self.repo, "commit", "--allow-empty", "-m", "side empty 2")
        self.git(self.repo, "checkout", "--quiet", "main")
        self.git(self.repo, "merge", "--no-commit", "--no-ff", "side", check=False)
        self.git(self.repo, "rm", "--quiet", "smuggled.txt")
        self.git(self.repo, "commit", "-m", "M2 removes smuggled")
        before = self.remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("smuggled.txt", out)
        self.assertEqual(self.remote_sha("main"), before)

    def test_lease_refuses_after_remote_rewind(self):
        self.advance_root()
        rewind_to = self.rev("main~1")
        real_git = gda_fleet_update.git
        rewound = []

        def rewinding_git(repo, *args, check=True):
            # Rewind the bare origin between classify's analysis and the
            # push. main() resolves the scan folder, so compare resolved
            # paths.
            if args[0] == "push" and \
                    Path(repo).resolve() == self.repo.resolve() and not rewound:
                rewound.append(True)
                self.git(self.origin, "update-ref", "refs/heads/main", rewind_to)
            return real_git(repo, *args, check=check)

        with mock.patch.object(gda_fleet_update, "git", rewinding_git):
            code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("main: failed", out)
        self.assertEqual(self.remote_sha("main"), rewind_to)
        self.assertNotEqual(self.remote_sha("main"), self.rev("main"))

    def test_push_publishes_validated_sha_not_moved_ref(self):
        self.advance_root()
        real_git = gda_fleet_update.git
        validated = {"sha": None}

        def moving_git(repo, *args, check=True):
            # Move the local branch between validation and the push; only
            # the validated sha may be published.
            if args[0] == "push" and \
                    Path(repo).resolve() == self.repo.resolve() and \
                    validated["sha"] is None:
                validated["sha"] = real_git(self.repo, "rev-parse",
                                            "refs/heads/main").stdout.strip()
                write(self.repo / "evil2.py", "evil2\n")
                real_git(self.repo, "add", "evil2.py")
                real_git(self.repo, "commit", "-m", "move main after validation")
            return real_git(repo, *args, check=check)

        with mock.patch.object(gda_fleet_update, "git", moving_git):
            code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertEqual(self.remote_sha("main"), validated["sha"])
        self.assertNotEqual(self.remote_sha("main"), self.rev("main"))
        self.assertNotEqual(self.git(self.repo, "cat-file", "-e",
                                     validated["sha"] + ":evil2.py",
                                     check=False).returncode, 0)
        self.assertEqual(self.git(self.repo, "cat-file", "-e",
                                  self.rev("main") + ":evil2.py",
                                  check=False).returncode, 0)

    def test_restricted_refspec_stale_tracking_ref(self):
        self.add_develop()
        self.git(self.repo, "config", "remote.origin.fetch",
                 "+refs/heads/main:refs/remotes/origin/main")
        self.advance_bare(self.origin, "develop", "remote-dev")
        advanced = self.remote_sha("develop")
        # Local develop would look publishable against the stale tracking
        # ref; classification must use the ls-remote truth instead.
        self.git(self.repo, "checkout", "--quiet", "develop")
        with open(str(self.repo / "AGENTS.md"), "ab") as handle:
            handle.write(b"\nlocal note outside the block\n")
        self.git(self.repo, "add", "AGENTS.md")
        self.git(self.repo, "commit", "-m", "note on develop")
        self.git(self.repo, "checkout", "--quiet", "main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("develop: divergent", out)
        self.assertNotIn("develop: current (nothing to push)", out)
        self.assertEqual(self.remote_sha("develop"), advanced)

    def test_root_gate_ignores_stale_tracking_ref(self):
        # The root's tracking ref is stale at the base commit while the
        # real origin/main moved; a stale ref must not approve the run.
        self.git(self.gda_root, "config", "remote.origin.fetch",
                 "+refs/heads/other:refs/remotes/origin/other")
        self.advance_bare(self.gda_origin, "main", "remote-root")
        before = self.remote_sha("main")
        out, err = io.StringIO(), io.StringIO()
        argv = ["gda_fleet_update.py", str(self.fleet), "--gda", str(self.gda_root)]
        with mock.patch.object(sys, "argv", argv), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            with self.assertRaises(SystemExit) as raised:
                gda_fleet_update.main()
        self.assertEqual(raised.exception.code, 2)
        self.assertEqual(self.remote_sha("main"), before)

    def test_behind_origin_ff_then_pushed(self):
        self.advance_bare(self.origin, "main", "remote-adv")
        advanced = self.remote_sha("main")
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        # The rule commit landed on the advanced remote base and shipped.
        self.assertEqual(self.remote_sha("main"), self.rev("main"))
        self.assertEqual(self.git(self.repo, "merge-base", "--is-ancestor",
                                  advanced, "main", check=False).returncode, 0)
        self.assertNotEqual(self.rev("main"), advanced)

    def add_sibling_branch(self, name="remote-sibling"):
        """Push feature/main (a different revision) onto the bare origin."""
        remote = Path(self.tmp.name) / name
        self.git(Path(self.tmp.name), "clone", str(self.origin), str(remote))
        self.git(remote, "config", "user.name", "Test")
        self.git(remote, "config", "user.email", "test@example.invalid")
        self.git(remote, "checkout", "--quiet", "-b", "feature/main")
        write(remote / "sibling.txt", "feature work\n")
        self.git(remote, "add", ".")
        self.git(remote, "commit", "-m", "advance feature/main")
        self.git(remote, "push", "origin", "feature/main")
        return self.remote_sha("feature/main")

    def test_exact_ref_lookup_classifies_true_main(self):
        sibling = self.add_sibling_branch()
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertEqual(self.remote_sha("main"), self.rev("main"))
        self.assertEqual(self.remote_sha("feature/main"), sibling)

    def test_root_gate_exact_ref_with_sibling_branch(self):
        # feature/main lives on the root's origin at a different revision;
        # an exact-match gate on refs/heads/main must still pass.
        remote = Path(self.tmp.name) / "root-sibling"
        self.git(Path(self.tmp.name), "clone", str(self.gda_origin), str(remote))
        self.git(remote, "config", "user.name", "Test")
        self.git(remote, "config", "user.email", "test@example.invalid")
        self.git(remote, "checkout", "--quiet", "-b", "feature/main")
        write(remote / "sibling.txt", "root sibling work\n")
        self.git(remote, "add", ".")
        self.git(remote, "commit", "-m", "root feature/main")
        self.git(remote, "push", "origin", "feature/main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)

    def test_catch_up_exact_ref_with_sibling_branch(self):
        self.add_sibling_branch()
        self.advance_bare(self.origin, "main", "remote-adv")
        advanced = self.remote_sha("main")
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertEqual(self.remote_sha("main"), self.rev("main"))
        self.assertEqual(self.git(self.repo, "merge-base", "--is-ancestor",
                                  advanced, "main", check=False).returncode, 0)
        self.assertNotEqual(self.git(self.repo, "cat-file", "-e",
                                     self.rev("main") + ":sibling.txt",
                                     check=False).returncode, 0)

    def test_claude_md_only_commit_blocks_push(self):
        write(self.repo / "CLAUDE.md", "@AGENTS.md\n\nproject claude notes\n")
        self.git(self.repo, "add", "CLAUDE.md")
        self.git(self.repo, "commit", "-m", "claude note")
        before = self.remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("CLAUDE.md", out)
        self.assertEqual(self.remote_sha("main"), before)

    def test_unreachable_origin_reports_failure(self):
        self.git(self.repo, "remote", "set-url", "origin",
                 str(Path(self.tmp.name) / "missing.git"))
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("main: failed", out)
        self.assertNotIn("main: divergent", out)

    def test_summary_separates_repo_and_branch_failures(self):
        self.add_develop()
        hook = self.origin / "hooks" / "pre-receive"
        hook.write_bytes(b"#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("0 repo(s) skipped/failed", out)
        self.assertIn("commits: 2", out)
        self.assertIn("failed branches: 2", out)
        self.assertIn("main: failed", out)
        self.assertIn("develop: failed", out)

    def test_replace_refs_never_defeat_predicate(self):
        # main really ends at A (adds evil.py); refs/replace/A->B makes the
        # sanitized view show an AGENTS.md-only sibling instead. The updater
        # must judge the real objects, so the push stays blocked.
        base = self.rev("main")
        write(self.repo / "evil.py", "evil\n")
        self.git(self.repo, "add", ".")
        self.git(self.repo, "commit", "-m", "A adds evil")
        a_sha = self.rev("main")
        self.git(self.repo, "checkout", "--quiet", "-b", "sibling", base)
        with open(str(self.repo / "AGENTS.md"), "ab") as handle:
            handle.write(b"\nsibling note outside the block\n")
        self.git(self.repo, "add", "AGENTS.md")
        self.git(self.repo, "commit", "-m", "B touches AGENTS.md only")
        b_sha = self.rev("sibling")
        self.git(self.repo, "replace", a_sha, b_sha)
        self.git(self.repo, "checkout", "--quiet", "-b", "feature", base)
        before = self.remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("evil.py", out)
        # Nothing was published, so no rewind of origin/main either.
        self.assertEqual(self.remote_sha("main"), before)
        self.assertNotIn("refs/heads/feature", self.remote_refs())

    def test_diverged_branches_update_remote_tips(self):
        self.add_develop()
        self.advance_root()
        self.advance_bare(self.origin, "main", "remote-main")
        self.advance_bare(self.origin, "develop", "remote-dev")
        tips = {"main": self.remote_sha("main"), "develop": self.remote_sha("develop")}
        self.local_diverge("notes.txt")
        self.git(self.repo, "checkout", "--quiet", "develop")
        self.local_diverge("devnotes.txt")
        self.git(self.repo, "checkout", "--quiet", "main")
        locals_ = {"main": self.rev("main"), "develop": self.rev("develop")}
        config = self.repo / ".git" / "config"
        before_config = config.read_bytes()
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertEqual(config.read_bytes(), before_config)
        self.assertIn("main: divergent", out)
        self.assertIn("develop: divergent", out)
        self.assertIn("origin main: pushed", out)
        self.assertIn("origin develop: pushed", out)
        self.assertIn("commits: 2, pushed: 2, current: 0, divergent: 2, failed branches: 0", out)
        for branch, tip in tips.items():
            new = self.remote_sha(branch)
            self.assertNotEqual(new, tip)
            # exactly one rules-only commit on top of the fetched remote tip
            self.assertEqual(
                self.git(self.repo, "rev-list", "--parents", "-n", "1", new).stdout.split(),
                [new, tip])
            self.assertEqual(
                self.git(self.repo, "diff", "--name-only", "--no-renames", tip, new).stdout.split(),
                ["AGENTS.md"])
            # every remote file survives; no local-only commit leaks
            for path in ("README.md", "remote-note.txt", "CLAUDE.md",
                         "sub/AGENTS.md", "sub/src.py"):
                self.assertEqual(
                    self.git(self.repo, "cat-file", "-e", new + ":" + path, check=False).returncode, 0)
            for path in ("notes.txt", "devnotes.txt"):
                self.assertNotEqual(
                    self.git(self.repo, "cat-file", "-e", new + ":" + path, check=False).returncode, 0)
        # local history keeps its own commits and its own rules update
        for branch, sha in locals_.items():
            self.assertEqual(self.git(self.repo, "merge-base", "--is-ancestor",
                                      sha, branch, check=False).returncode, 0)
            self.assertNotEqual(self.rev(branch), sha)
        # the pushed block is the current managed rules
        probe = Path(self.tmp.name) / "verify"
        self.git(Path(self.tmp.name), "clone", "--quiet", str(self.origin), str(probe))
        result = subprocess.run(
            [sys.executable, str(self.gda_root / "gda.py"), "rules", "check", "--latest", str(probe)],
            cwd=str(self.gda_root), capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_ahead_touching_other_files_updates_remote(self):
        self.advance_root()
        base = self.remote_sha("main")
        self.local_diverge("notes.txt")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("unpushed commits touch: notes.txt", out)
        self.assertIn("origin main: pushed", out)
        new = self.remote_sha("main")
        self.assertEqual(
            self.git(self.repo, "rev-list", "--parents", "-n", "1", new).stdout.split(), [new, base])
        self.assertEqual(
            self.git(self.repo, "diff", "--name-only", "--no-renames", base, new).stdout.split(),
            ["AGENTS.md"])
        self.assertNotEqual(
            self.git(self.repo, "cat-file", "-e", new + ":notes.txt", check=False).returncode, 0)

    def test_remote_update_worktree_sparse_and_unpopulated(self):
        self.advance_root()
        self.advance_bare(self.origin, "main", "remote-adv")
        self.local_diverge("notes.txt")
        real_git = gda_fleet_update.git
        seen = {}

        def spying_git(repo, *args, check=True):
            wt = seen.get("wt")
            if wt is not None:
                watching = os.path.realpath(str(repo)) == os.path.realpath(str(wt)) or (
                    args[:2] == ("worktree", "remove")
                    and os.path.realpath(str(args[-1])) == os.path.realpath(str(wt)))
                if watching:
                    seen.setdefault("during", set()).update(
                        p.name for p in wt.iterdir() if p.name != ".git")
            result = real_git(repo, *args, check=check)
            if args[:2] == ("worktree", "add") and "--no-checkout" in args:
                seen["wt"] = Path(args[-2])
                seen["after_add"] = sorted(p.name for p in seen["wt"].iterdir())
            return result

        with mock.patch.object(gda_fleet_update, "git", spying_git):
            code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("origin main: pushed", out)
        # the worktree starts empty and only the root AGENTS.md is ever populated
        self.assertEqual(seen["after_add"], [".git"])
        self.assertEqual(seen["during"], {"AGENTS.md"})
        # no worktree registration or shared sparse state is left behind
        entries = [chunk for chunk in self.git(self.repo, "worktree", "list", "--porcelain")
                   .stdout.split("\n\n") if chunk.strip()]
        self.assertEqual(len(entries), 1)
        self.assertNotEqual(
            self.git(self.repo, "config", "--get", "extensions.worktreeConfig", check=False).returncode, 0)
        self.assertNotEqual(
            self.git(self.repo, "config", "--get", "core.sparseCheckout", check=False).returncode, 0)
        self.assertTrue((self.repo / "README.md").is_file())
        self.assertTrue((self.repo / "sub" / "src.py").is_file())

    def test_remote_update_rerun_already_current(self):
        self.advance_root()
        self.advance_bare(self.origin, "main", "remote-adv")
        self.local_diverge("notes.txt")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("origin main: pushed", out)
        after = self.remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("origin main: already current", out)
        self.assertIn("commits: 0, pushed: 0, current: 1, divergent: 1, failed branches: 0", out)
        self.assertEqual(self.remote_sha("main"), after)

    def test_remote_hand_edited_rules_report_conflict(self):
        remote = Path(self.tmp.name) / "remote-edit"
        self.git(Path(self.tmp.name), "clone", str(self.origin), str(remote))
        self.git(remote, "config", "user.name", "Test")
        self.git(remote, "config", "user.email", "test@example.invalid")
        agents = remote / "AGENTS.md"
        lines = agents.read_text().splitlines(keepends=True)
        write(agents, "".join(lines[:1] + ["hand edit inside the block\n"] + lines[1:]))
        self.git(remote, "add", "AGENTS.md")
        self.git(remote, "commit", "-m", "hand edit on origin")
        self.git(remote, "push", "origin", "main")
        tip = self.remote_sha("main")
        self.local_diverge("notes.txt")
        code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("main: divergent", out)
        self.assertIn("origin main: conflict", out)
        self.assertIn("failed branches: 1", out)
        self.assertEqual(self.remote_sha("main"), tip)
        # failure path cleans up too
        entries = [chunk for chunk in self.git(self.repo, "worktree", "list", "--porcelain")
                   .stdout.split("\n\n") if chunk.strip()]
        self.assertEqual(len(entries), 1)
        self.assertNotEqual(
            self.git(self.repo, "config", "--get", "extensions.worktreeConfig", check=False).returncode, 0)

    def test_remote_rewind_after_fetch_rejected(self):
        self.advance_root()
        rewind = self.remote_sha("main")
        self.advance_bare(self.origin, "main", "remote-adv")
        self.local_diverge("notes.txt")
        real_git = gda_fleet_update.git
        moved = []

        def moving_git(repo, *args, check=True):
            if args[0] == "push" and not moved and \
                    any(str(arg).startswith("--force-with-lease=refs/heads/main:") for arg in args):
                moved.append(True)
                self.git(self.origin, "update-ref", "refs/heads/main", rewind)
            return real_git(repo, *args, check=check)

        with mock.patch.object(gda_fleet_update, "git", moving_git):
            code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("origin main: rejected", out)
        self.assertIn("failed branches: 1", out)
        self.assertEqual(self.remote_sha("main"), rewind)

    def test_remote_advance_after_fetch_rejected(self):
        self.advance_root()
        self.advance_bare(self.origin, "main", "remote-adv")
        self.local_diverge("notes.txt")
        tip = self.remote_sha("main")
        real_git = gda_fleet_update.git
        landed = []

        def advancing_git(repo, *args, check=True):
            # A genuinely new commit lands on origin main between the
            # fetch and the lease push.
            if args[0] == "push" and not landed and \
                    any(str(arg).startswith("--force-with-lease=refs/heads/main:") for arg in args):
                self.advance_bare(self.origin, "main", "remote-mid", "concurrent work\n")
                landed.append(self.remote_sha("main"))
            return real_git(repo, *args, check=check)

        config = self.repo / ".git" / "config"
        before_config = config.read_bytes()
        with mock.patch.object(gda_fleet_update, "git", advancing_git):
            code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("origin main: rejected", out)
        self.assertIn("failed branches: 1", out)
        self.assertNotEqual(landed[0], tip)
        self.assertEqual(self.remote_sha("main"), landed[0])
        # the failure path still removes the temporary worktree and
        # leaves the shared config untouched
        entries = [chunk for chunk in self.git(self.repo, "worktree", "list", "--porcelain")
                   .stdout.split("\n\n") if chunk.strip()]
        self.assertEqual(len(entries), 1)
        self.assertEqual(config.read_bytes(), before_config)

    def test_remote_update_leaves_local_worktree_untouched(self):
        self.advance_root()
        self.advance_bare(self.origin, "main", "remote-adv")
        self.local_diverge("notes.txt")
        write(self.repo / "staged.txt", "staged\n")
        self.git(self.repo, "add", "staged.txt")
        write(self.repo / "sub" / "src.py", "print('dirty')\n")
        write(self.repo / "untracked.txt", "untracked\n")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("origin main: pushed", out)
        status = self.git(self.repo, "status", "--porcelain").stdout
        self.assertIn("A  staged.txt", status)
        self.assertIn(" M sub/src.py", status)
        self.assertIn("?? untracked.txt", status)
        self.assertTrue((self.repo / "untracked.txt").is_file())
        self.assertEqual(self.git(self.repo, "diff", "--cached", "--name-only").stdout.split(),
                         ["staged.txt"])

    def test_worktree_config_extension_preserved_when_set(self):
        self.advance_root()
        self.advance_bare(self.origin, "main", "remote-adv")
        self.local_diverge("notes.txt")
        self.git(self.repo, "config", "extensions.worktreeConfig", "true")
        self.git(self.repo, "config", "--worktree", "fleet.sentinel", "keep")
        self.git(self.repo, "config", "core.sparseCheckout", "true")
        self.git(self.repo, "config", "core.sparseCheckoutCone", "false")
        info = self.repo / ".git" / "info"
        info.mkdir(parents=True, exist_ok=True)
        write(info / "sparse-checkout", "/*\n!/sub/\n")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("origin main: pushed", out)
        self.assertEqual(self.git(self.repo, "config", "--get", "extensions.worktreeConfig").stdout.strip(),
                         "true")
        self.assertEqual(self.git(self.repo, "config", "--get", "fleet.sentinel").stdout.strip(), "keep")
        self.assertEqual((info / "sparse-checkout").read_text(), "/*\n!/sub/\n")
        self.assertEqual(self.git(self.repo, "config", "--get", "core.sparseCheckout").stdout.strip(),
                         "true")
        self.assertTrue((self.repo / "README.md").is_file())


if __name__ == "__main__":
    unittest.main()
