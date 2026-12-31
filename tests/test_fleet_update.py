"""Tests of gda_fleet_update: updating the managed rules block of a fleet and publishing it.

Each test builds its fixture offline in a temporary folder: the rules source with its bare
origin, a bare fleet origin and one managed project cloned from it. The updater runs against
these file paths, so nothing reaches the network. isolate_git keeps the configuration of the
machine out of every repository: the updater runs in the test process and hands the environment
of that process to each git it starts.
"""

import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Optional, Set, Tuple
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gda  # noqa: E402
import gda_fleet_update  # noqa: E402
from test_check import isolate_git, make_tree, write  # noqa: E402

# How git ends when it fails outright, and how argparse ends when it refuses a command line.
GIT_FATAL = 128
USAGE = 2
# The mode of a hook file that git runs.
HOOK_MODE = 0o755


class FleetUpdateTests(unittest.TestCase):
    """One run of the updater over the fixture, branch by branch."""

    def setUp(self) -> None:
        """Build the rules source, its origin, the fleet origin and one managed project."""
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        isolate_git(self)
        base = Path(self.tmp.name)
        # The rules source: the real gda.py over a tree that checks clean, on main at origin/main.
        self.gda_root = base / "gda"
        self.gda_root.mkdir()
        shutil.copyfile(str(gda.ROOT / "gda.py"), str(self.gda_root / "gda.py"))
        make_tree(self.gda_root)
        self.run_git(self.gda_root, "init")
        self.give_identity(self.gda_root)
        self.run_git(self.gda_root, "add", ".")
        self.run_git(self.gda_root, "commit", "-m", "root base")
        self.run_git(self.gda_root, "branch", "-M", "main")
        self.gda_origin = base / "gda-origin.git"
        self.run_git(base, "init", "--bare", str(self.gda_origin))
        self.run_git(self.gda_origin, "symbolic-ref", "HEAD", "refs/heads/main")
        self.run_git(self.gda_root, "remote", "add", "origin", str(self.gda_origin))
        self.run_git(self.gda_root, "push", "-u", "origin", "main")
        # The fleet: a bare origin and the managed project cloned from it.
        self.origin = base / "origin.git"
        self.run_git(base, "init", "--bare", str(self.origin))
        self.run_git(self.origin, "symbolic-ref", "HEAD", "refs/heads/main")
        self.fleet = base / "fleet"
        self.fleet.mkdir()
        self.repo = self.fleet / "project"
        self.run_git(base, "clone", str(self.origin), str(self.repo))
        self.give_identity(self.repo)
        write(self.repo / "README.md", "project\n")
        self.run_git(self.repo, "add", ".")
        self.run_git(self.repo, "commit", "-m", "initial commit")
        self.run_git(self.repo, "branch", "-M", "main")
        self.run_gda_rules("add", "--sections", "core")
        self.run_git(self.repo, "add", "AGENTS.md", "CLAUDE.md")
        self.run_git(self.repo, "commit", "-m", "adopt shared rules")
        self.run_git(self.repo, "push", "-u", "origin", "main")

    def run_git(self, cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
        """Run Git in a folder of the fixture and return the completed process.

        Args:
            cwd: The folder Git runs in.
            *args: The arguments that follow git.
            check: Whether a failed command stops the test.

        Returns:
            The completed process.

        Raises:
            AssertionError: The command failed and check is set.
        """
        result = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True)
        if check and result.returncode:
            raise AssertionError(f"git {' '.join(args)} failed: {result.stderr}")
        return result

    def run_gda_rules(self, action: str, *args: str) -> subprocess.CompletedProcess:
        """Run gda.py rules of the fixture source against the project; return the completed process.

        Args:
            action: The rules action, such as add or update.
            *args: The arguments that follow the path of the project.

        Returns:
            The completed process.

        Raises:
            AssertionError: The command failed.
        """
        command = [sys.executable, str(self.gda_root / "gda.py"), "rules", action, str(self.repo)]
        result = subprocess.run(
            command + list(args), cwd=str(self.gda_root), capture_output=True, text=True
        )
        if result.returncode:
            raise AssertionError(f"gda rules {action} failed: {result.stderr}")
        return result

    def run_fleet(self) -> Tuple[int, str]:
        """Run the updater over the fixture fleet; return its exit code and what it printed."""
        out = io.StringIO()
        err = io.StringIO()
        argv = ["gda_fleet_update.py", str(self.fleet), "--gda", str(self.gda_root)]
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = gda_fleet_update.main()
        return code, out.getvalue() + err.getvalue()

    def read_rev(self, ref: str) -> str:
        """Return the commit that a ref of the project points to."""
        return self.run_git(self.repo, "rev-parse", ref).stdout.strip()

    def read_remote_refs(self) -> Set[str]:
        """Return the refs that the fleet origin holds."""
        out = self.run_git(self.repo, "ls-remote", "--heads", "origin").stdout
        return {line.split("\t")[1] for line in out.splitlines() if line}

    def read_remote_sha(self, branch: str) -> Optional[str]:
        """Return the commit the fleet origin holds on a branch, or None when it holds none."""
        out = self.run_git(
            self.repo, "ls-remote", "--heads", "origin", "refs/heads/" + branch
        ).stdout
        return out.split("\t")[0].strip() if out.strip() else None

    def give_identity(self, repo: Path) -> None:
        """Give a repository of the fixture the identity that its test commits carry."""
        self.run_git(repo, "config", "user.name", "Test")
        self.run_git(repo, "config", "user.email", "test@example.invalid")

    def refuse_every_push(self) -> None:
        """Install on the fleet origin a hook that turns every push away."""
        hook = self.origin / "hooks" / "pre-receive"
        hook.write_bytes(b"#!/bin/sh\nexit 1\n")
        hook.chmod(HOOK_MODE)

    def advance_root(self) -> None:
        """Move the rules source forward and publish it, which makes every block stale."""
        write(self.gda_root / "rules" / "core.md", "core text v2\n")
        self.run_git(self.gda_root, "add", ".")
        self.run_git(self.gda_root, "commit", "-m", "rules v2")
        self.run_git(self.gda_root, "push", "origin", "main")

    def add_develop(self) -> None:
        """Give the project a develop branch, on the project and on its origin."""
        self.run_git(self.repo, "branch", "develop")
        self.run_git(self.repo, "push", "-u", "origin", "develop")

    def advance_bare(self, bare: Path, branch: str, name: str) -> Path:
        """Advance a branch of a bare origin from a clone made for that purpose.

        Args:
            bare: The bare repository whose branch moves.
            branch: The branch that moves.
            name: The folder the clone is made in.

        Returns:
            The clone the branch moved from.
        """
        remote = Path(self.tmp.name) / name
        self.run_git(Path(self.tmp.name), "clone", str(bare), str(remote))
        self.give_identity(remote)
        self.run_git(remote, "checkout", "--quiet", "-B", branch, "origin/" + branch)
        write(remote / "remote-note.txt", "remote work\n")
        self.run_git(remote, "add", ".")
        self.run_git(remote, "commit", "-m", "remote work on " + branch)
        self.run_git(remote, "push", "origin", branch)
        return remote

    def add_sibling_branch(self, name: str = "remote-sibling") -> str:
        """Push feature/main, a branch at another revision, to the fleet origin.

        Returns:
            The commit the branch was pushed at.
        """
        remote = Path(self.tmp.name) / name
        self.run_git(Path(self.tmp.name), "clone", str(self.origin), str(remote))
        self.give_identity(remote)
        self.run_git(remote, "checkout", "--quiet", "-b", "feature/main")
        write(remote / "sibling.txt", "feature work\n")
        self.run_git(remote, "add", ".")
        self.run_git(remote, "commit", "-m", "advance feature/main")
        self.run_git(remote, "push", "origin", "feature/main")
        return self.read_remote_sha("feature/main")

    def test_stale_rules_updates_and_pushes(self) -> None:
        """Blocks that are stale on main and on develop are updated, committed and pushed."""
        self.add_develop()
        self.advance_root()
        before = self.read_rev("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertIn("develop: pushed", out)
        self.assertNotEqual(self.read_rev("main"), before)
        self.assertEqual(self.read_remote_sha("main"), self.read_rev("main"))
        self.assertEqual(self.read_remote_sha("develop"), self.read_rev("develop"))

    def test_unpushed_prior_update_pushed_when_current(self) -> None:
        """A branch updated earlier but not pushed is pushed; a branch already pushed is not."""
        self.add_develop()
        self.advance_root()
        self.run_git(self.repo, "checkout", "--quiet", "develop")
        self.run_gda_rules("update")
        self.run_git(self.repo, "add", "AGENTS.md")
        self.run_git(self.repo, "commit", "-m", "rules v2 on develop")
        self.run_git(self.repo, "push", "origin", "develop")
        self.run_git(self.repo, "checkout", "--quiet", "main")
        self.run_gda_rules("update")
        self.run_git(self.repo, "add", "AGENTS.md")
        self.run_git(self.repo, "commit", "-m", "rules v2 on main")
        before = self.read_rev("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertIn("develop: current (nothing to push)", out)
        self.assertEqual(self.read_rev("main"), before)
        self.assertEqual(self.read_remote_sha("main"), self.read_rev("main"))
        self.assertEqual(self.read_remote_sha("develop"), self.read_rev("develop"))

    def test_working_branch_never_pushed(self) -> None:
        """The branch that is checked out is updated but never pushed; main and develop are."""
        self.add_develop()
        self.run_git(self.repo, "checkout", "-b", "feature")
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertIn("develop: pushed", out)
        self.assertEqual(self.read_remote_refs(), {"refs/heads/main", "refs/heads/develop"})
        self.assertEqual(self.read_remote_sha("main"), self.read_rev("main"))
        self.assertEqual(self.read_remote_sha("develop"), self.read_rev("develop"))
        subject = self.run_git(self.repo, "log", "-1", "--format=%s", "feature").stdout.strip()
        self.assertEqual(subject, gda_fleet_update.MESSAGE)

    def test_divergent_branch_not_pushed_no_force(self) -> None:
        """A main that diverged from its origin is neither pushed nor forced."""
        self.add_develop()
        self.advance_bare(self.origin, "main", "remote2")
        advanced = self.read_remote_sha("main")
        write(self.repo / "notes.txt", "local work\n")
        self.run_git(self.repo, "add", ".")
        self.run_git(self.repo, "commit", "-m", "local work")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertEqual(self.read_remote_sha("main"), advanced)

    def test_push_rejection_reported_as_failure(self) -> None:
        """A push that the origin refuses is reported as a failed branch; nothing reaches it."""
        self.add_develop()
        self.refuse_every_push()
        before_main = self.read_remote_sha("main")
        before_develop = self.read_remote_sha("develop")
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("main: failed", out)
        self.assertIn("develop: failed", out)
        self.assertEqual(self.read_remote_sha("main"), before_main)
        self.assertEqual(self.read_remote_sha("develop"), before_develop)

    def test_reverted_change_blocks_push(self) -> None:
        """Commits that add a project file and then remove it still block the push."""
        agents = self.repo / "AGENTS.md"
        with agents.open("ab") as handle:
            handle.write(b"\nlocal note outside the block\n")
        self.run_git(self.repo, "add", "AGENTS.md")
        self.run_git(self.repo, "commit", "-m", "note")
        write(self.repo / "app.py", "print('app')\n")
        self.run_git(self.repo, "add", ".")
        self.run_git(self.repo, "commit", "-m", "touch app")
        self.run_git(self.repo, "rm", "--quiet", "app.py")
        self.run_git(self.repo, "commit", "-m", "revert app")
        before = self.read_remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("app.py", out)
        self.assertEqual(self.read_remote_sha("main"), before)

    def test_remote_absent_branch_not_published(self) -> None:
        """A branch that its origin does not hold is not published."""
        self.run_git(self.repo, "branch", "develop")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("develop: divergent", out)
        self.assertEqual(self.read_remote_refs(), {"refs/heads/main"})

    def test_root_not_at_origin_main_refuses(self) -> None:
        """A rules source that is not at origin/main stops the run before anything changes."""
        write(self.gda_root / "rules" / "cpp.md", "cpp text v2\n")
        self.run_git(self.gda_root, "add", ".")
        self.run_git(self.gda_root, "commit", "-m", "unapproved root change")
        before = self.read_rev("main")
        before_refs = self.read_remote_refs()
        out = io.StringIO()
        err = io.StringIO()
        argv = ["gda_fleet_update.py", str(self.fleet), "--gda", str(self.gda_root)]
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            with self.assertRaises(SystemExit) as raised:
                gda_fleet_update.main()
        self.assertEqual(raised.exception.code, USAGE)
        self.assertEqual(self.read_rev("main"), before)
        self.assertEqual(self.read_remote_refs(), before_refs)

    def test_merge_resolution_smuggle_blocks_push(self) -> None:
        """A project file added while a merge was resolved blocks the push."""
        agents = self.repo / "AGENTS.md"
        base = agents.read_bytes()
        with agents.open("wb") as handle:
            handle.write(base + b"\nnote A\n")
        self.run_git(self.repo, "add", "AGENTS.md")
        self.run_git(self.repo, "commit", "-m", "note A")
        self.run_git(self.repo, "branch", "side", "origin/main")
        self.run_git(self.repo, "checkout", "--quiet", "side")
        with agents.open("wb") as handle:
            handle.write(base + b"\nnote B\n")
        self.run_git(self.repo, "add", "AGENTS.md")
        self.run_git(self.repo, "commit", "-m", "note B")
        self.run_git(self.repo, "checkout", "--quiet", "main")
        self.run_git(self.repo, "merge", "--no-commit", "--no-ff", "side", check=False)
        with agents.open("wb") as handle:
            handle.write(base + b"\nnote A\nnote B\n")
        write(self.repo / "smuggled.txt", "smuggled\n")
        self.run_git(self.repo, "add", "AGENTS.md", "smuggled.txt")
        self.run_git(self.repo, "commit", "-m", "merge side")
        before = self.read_remote_sha("main")
        # Per-commit enumeration misses the content of the merge resolution...
        log_files = self.run_git(
            self.repo, "log", "--format=", "--name-only", "origin/main..main"
        ).stdout.split()
        self.assertNotIn("smuggled.txt", log_files)
        # ...so only the union of the files catches it.
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("smuggled.txt", out)
        self.assertEqual(self.read_remote_sha("main"), before)

    def test_main_in_other_worktree_not_pushed_repo_fails(self) -> None:
        """A main checked out in another worktree fails the repository; develop is still pushed."""
        self.add_develop()
        self.run_git(self.repo, "checkout", "-b", "feature")
        self.advance_root()
        worktree = Path(self.tmp.name) / "wt-main"
        self.run_git(self.repo, "worktree", "add", str(worktree), "main")
        self.addCleanup(self.run_git, self.repo, "worktree", "remove", "--force", str(worktree))
        before_main = self.read_remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("SKIPPED/FAILED", out)
        self.assertIn("1 repo(s) skipped/failed", out)
        self.assertIn("develop: pushed", out)
        self.assertEqual(self.read_remote_sha("main"), before_main)
        self.assertEqual(self.read_remote_sha("develop"), self.read_rev("develop"))
        self.assertNotIn("refs/heads/feature", self.read_remote_refs())

    def test_rename_evasion_blocks_push(self) -> None:
        """A block carried under another name and then renamed into AGENTS.md blocks the push."""
        # origin/main carries a valid block under another name and no AGENTS.md;
        # a single git mv renames it into AGENTS.md.
        self.run_git(self.repo, "rm", "--quiet", "AGENTS.md", "CLAUDE.md")
        root_head = self.run_git(self.gda_root, "rev-parse", "HEAD").stdout.strip()
        write(self.repo / "block.md", gda.render_block(self.gda_root, ["core"], root_head, "\n"))
        self.run_git(self.repo, "add", ".")
        self.run_git(self.repo, "commit", "-m", "carry the block under another name")
        self.run_git(self.repo, "push", "origin", "main")
        self.run_git(self.repo, "mv", "block.md", "AGENTS.md")
        self.run_git(self.repo, "commit", "-m", "rename into AGENTS.md")
        before = self.read_remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("block.md", out)
        self.assertEqual(self.read_remote_sha("main"), before)

    def test_enumeration_failure_fails_closed(self) -> None:
        """A failed enumeration of the unpushed files fails the branch; nothing is published."""
        self.advance_root()
        before = self.read_remote_sha("main")
        real_git = gda_fleet_update.git

        def failing_git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
            """Answer like git, except that an enumeration of files fails."""
            if args[0] in ("log", "diff") and "--name-only" in args:
                return subprocess.CompletedProcess(
                    ("git",) + args, GIT_FATAL, "", "fatal: bad object"
                )
            return real_git(repo, *args, check=check)

        out = io.StringIO()
        err = io.StringIO()
        argv = ["gda_fleet_update.py", str(self.fleet), "--gda", str(self.gda_root)]
        with (
            mock.patch.object(sys, "argv", argv),
            mock.patch.object(gda_fleet_update, "git", failing_git),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = gda_fleet_update.main()
        self.assertEqual(code, 1)
        self.assertIn("main: failed", out.getvalue() + err.getvalue())
        self.assertEqual(self.read_remote_sha("main"), before)
        report = {"committed": [], "pushed": [], "current": [], "divergent": [], "failed": []}
        out = io.StringIO()
        err = io.StringIO()
        with (
            mock.patch.object(gda_fleet_update, "git", failing_git),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            gda_fleet_update.publish(self.repo, "main", report)
        self.assertEqual(len(report["failed"]), 1)
        self.assertEqual(report["pushed"], [])

    def test_paired_merge_netting_blocks_push(self) -> None:
        """Two merges that add and then remove the same file still block the push."""
        agents = self.repo / "AGENTS.md"
        base = agents.read_bytes()
        self.run_git(self.repo, "branch", "side", "origin/main")
        self.run_git(self.repo, "checkout", "--quiet", "side")
        self.run_git(self.repo, "commit", "--allow-empty", "-m", "side empty 1")
        self.run_git(self.repo, "checkout", "--quiet", "main")
        with agents.open("wb") as handle:
            handle.write(base + b"\nnote A\n")
        self.run_git(self.repo, "add", "AGENTS.md")
        self.run_git(self.repo, "commit", "-m", "note A")
        self.run_git(self.repo, "merge", "--no-commit", "--no-ff", "side", check=False)
        write(self.repo / "smuggled.txt", "smuggled\n")
        self.run_git(self.repo, "add", "smuggled.txt")
        self.run_git(self.repo, "commit", "-m", "M1 adds smuggled")
        self.run_git(self.repo, "checkout", "--quiet", "side")
        self.run_git(self.repo, "commit", "--allow-empty", "-m", "side empty 2")
        self.run_git(self.repo, "checkout", "--quiet", "main")
        self.run_git(self.repo, "merge", "--no-commit", "--no-ff", "side", check=False)
        self.run_git(self.repo, "rm", "--quiet", "smuggled.txt")
        self.run_git(self.repo, "commit", "-m", "M2 removes smuggled")
        before = self.read_remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("smuggled.txt", out)
        self.assertEqual(self.read_remote_sha("main"), before)

    def test_lease_refuses_after_remote_rewind(self) -> None:
        """A remote that moved back after the analysis refuses the push."""
        self.advance_root()
        rewind_to = self.read_rev("main~1")
        real_git = gda_fleet_update.git
        rewound = False

        def rewound_git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
            """Answer like git, after the origin was rewound ahead of the first push."""
            # The rewind falls between the analysis of classify() and the push.
            # main() resolves the scan folder, so the resolved paths are what can be compared.
            nonlocal rewound
            pushing_to_project = args[0] == "push" and Path(repo).resolve() == self.repo.resolve()
            if pushing_to_project and not rewound:
                rewound = True
                self.run_git(self.origin, "update-ref", "refs/heads/main", rewind_to)
            return real_git(repo, *args, check=check)

        with mock.patch.object(gda_fleet_update, "git", rewound_git):
            code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("main: failed", out)
        self.assertEqual(self.read_remote_sha("main"), rewind_to)
        self.assertNotEqual(self.read_remote_sha("main"), self.read_rev("main"))

    def test_push_publishes_validated_sha_not_moved_ref(self) -> None:
        """The push publishes the commit that was validated, not a branch moved afterwards."""
        self.advance_root()
        real_git = gda_fleet_update.git
        validated = None

        def moving_git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
            """Answer like git, after moving the local branch ahead of the first push."""
            # Only the validated commit may be published.
            nonlocal validated
            pushing_to_project = args[0] == "push" and Path(repo).resolve() == self.repo.resolve()
            if pushing_to_project and validated is None:
                validated = real_git(self.repo, "rev-parse", "refs/heads/main").stdout.strip()
                write(self.repo / "evil2.py", "evil2\n")
                real_git(self.repo, "add", "evil2.py")
                real_git(self.repo, "commit", "-m", "move main after validation")
            return real_git(repo, *args, check=check)

        with mock.patch.object(gda_fleet_update, "git", moving_git):
            code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertIsInstance(validated, str)
        self.assertEqual(self.read_remote_sha("main"), validated)
        self.assertNotEqual(self.read_remote_sha("main"), self.read_rev("main"))
        self.assertNotEqual(
            self.run_git(
                self.repo, "cat-file", "-e", validated + ":evil2.py", check=False
            ).returncode,
            0,
        )
        self.assertEqual(
            self.run_git(
                self.repo, "cat-file", "-e", self.read_rev("main") + ":evil2.py", check=False
            ).returncode,
            0,
        )

    def test_restricted_refspec_stale_tracking_ref(self) -> None:
        """A tracking ref left stale by a restricted fetch refspec does not vouch for a branch.

        Local develop looks publishable against that ref; the answer of its origin does not.
        """
        self.add_develop()
        self.run_git(
            self.repo, "config", "remote.origin.fetch", "+refs/heads/main:refs/remotes/origin/main"
        )
        self.advance_bare(self.origin, "develop", "remote-dev")
        advanced = self.read_remote_sha("develop")
        # Against its stale tracking ref, local develop would look publishable;
        # the classification has to take the ls-remote answer instead.
        self.run_git(self.repo, "checkout", "--quiet", "develop")
        with (self.repo / "AGENTS.md").open("ab") as handle:
            handle.write(b"\nlocal note outside the block\n")
        self.run_git(self.repo, "add", "AGENTS.md")
        self.run_git(self.repo, "commit", "-m", "note on develop")
        self.run_git(self.repo, "checkout", "--quiet", "main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("develop: divergent", out)
        self.assertNotIn("develop: current (nothing to push)", out)
        self.assertEqual(self.read_remote_sha("develop"), advanced)

    def test_root_gate_ignores_stale_tracking_ref(self) -> None:
        """A rules source behind its origin does not pass, whatever its stale tracking ref says."""
        # The tracking ref of the source is stale at the base commit while the
        # real origin/main moved; a stale ref must not approve the run.
        self.run_git(
            self.gda_root,
            "config",
            "remote.origin.fetch",
            "+refs/heads/other:refs/remotes/origin/other",
        )
        self.advance_bare(self.gda_origin, "main", "remote-root")
        before = self.read_remote_sha("main")
        out = io.StringIO()
        err = io.StringIO()
        argv = ["gda_fleet_update.py", str(self.fleet), "--gda", str(self.gda_root)]
        with (
            mock.patch.object(sys, "argv", argv),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            with self.assertRaises(SystemExit) as raised:
                gda_fleet_update.main()
        self.assertEqual(raised.exception.code, USAGE)
        self.assertEqual(self.read_remote_sha("main"), before)

    def test_behind_origin_ff_then_pushed(self) -> None:
        """A main behind its origin is fast-forwarded first.

        The rule commit then lands on the remote base and is pushed.
        """
        self.advance_bare(self.origin, "main", "remote-adv")
        advanced = self.read_remote_sha("main")
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertEqual(self.read_remote_sha("main"), self.read_rev("main"))
        self.assertEqual(
            self.run_git(
                self.repo, "merge-base", "--is-ancestor", advanced, "main", check=False
            ).returncode,
            0,
        )
        self.assertNotEqual(self.read_rev("main"), advanced)

    def test_exact_ref_lookup_classifies_true_main(self) -> None:
        """A sibling branch named feature/main does not change how main is classified."""
        sibling = self.add_sibling_branch()
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertEqual(self.read_remote_sha("main"), self.read_rev("main"))
        self.assertEqual(self.read_remote_sha("feature/main"), sibling)

    def test_root_gate_exact_ref_with_sibling_branch(self) -> None:
        """A sibling branch on the source's origin does not stop the run."""
        # feature/main lives on the source's origin at another revision;
        # a gate that looks for refs/heads/main exactly has to pass.
        remote = Path(self.tmp.name) / "root-sibling"
        self.run_git(Path(self.tmp.name), "clone", str(self.gda_origin), str(remote))
        self.give_identity(remote)
        self.run_git(remote, "checkout", "--quiet", "-b", "feature/main")
        write(remote / "sibling.txt", "root sibling work\n")
        self.run_git(remote, "add", ".")
        self.run_git(remote, "commit", "-m", "root feature/main")
        self.run_git(remote, "push", "origin", "feature/main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)

    def test_catch_up_exact_ref_with_sibling_branch(self) -> None:
        """A main behind its origin is fast-forwarded to its own commit, not to a sibling's."""
        self.add_sibling_branch()
        self.advance_bare(self.origin, "main", "remote-adv")
        advanced = self.read_remote_sha("main")
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: pushed", out)
        self.assertEqual(self.read_remote_sha("main"), self.read_rev("main"))
        self.assertEqual(
            self.run_git(
                self.repo, "merge-base", "--is-ancestor", advanced, "main", check=False
            ).returncode,
            0,
        )
        self.assertNotEqual(
            self.run_git(
                self.repo, "cat-file", "-e", self.read_rev("main") + ":sibling.txt", check=False
            ).returncode,
            0,
        )

    def test_claude_md_only_commit_blocks_push(self) -> None:
        """A commit that touches only CLAUDE.md counts as unpushed project work."""
        write(self.repo / "CLAUDE.md", "@AGENTS.md\n\nproject claude notes\n")
        self.run_git(self.repo, "add", "CLAUDE.md")
        self.run_git(self.repo, "commit", "-m", "claude note")
        before = self.read_remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("CLAUDE.md", out)
        self.assertEqual(self.read_remote_sha("main"), before)

    def test_unreachable_origin_reports_failure(self) -> None:
        """An origin that cannot be reached is a failed branch, not a divergent one."""
        self.run_git(
            self.repo, "remote", "set-url", "origin", str(Path(self.tmp.name) / "missing.git")
        )
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("main: failed", out)
        self.assertNotIn("main: divergent", out)

    def test_summary_separates_repo_and_branch_failures(self) -> None:
        """The summary counts the repositories that failed apart from the branches that failed."""
        self.add_develop()
        self.refuse_every_push()
        self.advance_root()
        code, out = self.run_fleet()
        self.assertEqual(code, 1)
        self.assertIn("0 repo(s) skipped/failed", out)
        self.assertIn("commits: 2", out)
        self.assertIn("failed branches: 2", out)
        self.assertIn("main: failed", out)
        self.assertIn("develop: failed", out)

    def test_replace_refs_never_defeat_predicate(self) -> None:
        """A refs/replace entry cannot hide a commit that adds a project file."""
        # main really ends at A (adds evil.py); refs/replace/A->B makes the
        # sanitized view show an AGENTS.md-only sibling instead. The updater
        # has to judge the real objects, so the push stays blocked.
        base = self.read_rev("main")
        write(self.repo / "evil.py", "evil\n")
        self.run_git(self.repo, "add", ".")
        self.run_git(self.repo, "commit", "-m", "A adds evil")
        a_sha = self.read_rev("main")
        self.run_git(self.repo, "checkout", "--quiet", "-b", "sibling", base)
        with (self.repo / "AGENTS.md").open("ab") as handle:
            handle.write(b"\nsibling note outside the block\n")
        self.run_git(self.repo, "add", "AGENTS.md")
        self.run_git(self.repo, "commit", "-m", "B touches AGENTS.md only")
        b_sha = self.read_rev("sibling")
        self.run_git(self.repo, "replace", a_sha, b_sha)
        self.run_git(self.repo, "checkout", "--quiet", "-b", "feature", base)
        before = self.read_remote_sha("main")
        code, out = self.run_fleet()
        self.assertEqual(code, 0)
        self.assertIn("main: divergent", out)
        self.assertIn("evil.py", out)
        # Nothing was published, so origin/main did not move back either.
        self.assertEqual(self.read_remote_sha("main"), before)
        self.assertNotIn("refs/heads/feature", self.read_remote_refs())


if __name__ == "__main__":
    unittest.main()
