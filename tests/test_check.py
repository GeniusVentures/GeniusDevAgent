"""Tests of gda.py check: validating a repository's skills, agents, rules and standards package.

The helpers write, make_tree, isolate_git and digest serve the other test modules too. write is
defined in test_standards, beside the package builder that shares it, so that one copy exists.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Dict
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gda  # noqa: E402
from test_standards import DOCS, build_package, write  # noqa: E402

# The environment of a machine that passes its git configuration to every process.
ENVIRONMENT_CONFIGURATION = {
    "GIT_CONFIG_COUNT": "2",
    "GIT_CONFIG_KEY_0": "user.name",
    "GIT_CONFIG_VALUE_0": "Environment Developer",
    "GIT_CONFIG_KEY_1": "user.email",
    "GIT_CONFIG_VALUE_1": "machine@example.invalid",
}
IDENTITY = ("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid")


def isolate_git(test: unittest.TestCase) -> None:
    """Keep the git configuration of this machine out of a test.

    The environment of the test process is replaced until the test ends. A git that the test
    starts inherits it, and so does a tool that runs in the test process. Neither reads the
    global or the system configuration, so a machine that signs commits through an agent, or
    that installs global hooks, cannot change what the test does. Each fixture repository sets
    its own identity.

    Args:
        test: The test being set up. Its cleanup restores the environment and removes the file.

    Raises:
        RuntimeError: Git would still read the configuration of the machine. A Git older than
            2.32 does not know GIT_CONFIG_GLOBAL.
    """
    holder = tempfile.TemporaryDirectory()
    test.addCleanup(holder.cleanup)
    config = Path(holder.name) / "gitconfig"
    config.write_bytes(b"")
    # Configuration that arrives through the environment overrides the files, so it is dropped.
    environment = {
        key: value for key, value in os.environ.items() if not key.startswith("GIT_CONFIG_")
    }
    environment["GIT_CONFIG_NOSYSTEM"] = "1"
    environment["GIT_CONFIG_GLOBAL"] = str(config)
    listing = subprocess.run(
        ["git", "config", "--global", "--list"], env=environment, capture_output=True, text=True
    )
    if listing.returncode or listing.stdout:
        raise RuntimeError(
            "git would read the configuration of this machine; GIT_CONFIG_GLOBAL "
            "needs Git 2.32 or newer: " + (listing.stderr + listing.stdout).strip()
        )
    patcher = mock.patch.dict(os.environ, environment, clear=True)
    patcher.start()
    test.addCleanup(patcher.stop)


def digest(data: bytes) -> str:
    """Return a file's SHA-256 as the installed tool computes it.

    The bytes have CRLF folded to LF before they are hashed.
    """
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def make_tree(root: Path) -> None:
    """Build a minimal repository tree that checks clean, complete with a standards package."""
    write(
        root / "skills" / "alpha" / "SKILL.md",
        "---\nname: alpha\ndescription: Does a thing.\n---\n\nBody\n",
    )
    write(
        root / "gsm" / "skills" / "beta" / "SKILL.md",
        "---\nname: \"beta\"\ndescription: 'Other.'\n---\nBody\n",
    )
    write(
        root / "agents" / "rev.md",
        "---\nname: rev\ndescription: Reviews.\nmodel: opus\n---\nBody\n",
    )
    write(root / "rules" / "core.md", "core text\n")
    write(root / "rules" / "cpp.md", "cpp text\n")
    write(root / "standards_tool.py", "# placeholder for the clone's tool\n")
    build_package(root)


class CheckTests(unittest.TestCase):
    """What gda.py check reports for a repository tree: nothing, or one named error per fault."""

    def setUp(self) -> None:
        """Create a temporary repository tree that checks clean."""
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        make_tree(self.root)

    def test_valid_tree_has_no_errors(self) -> None:
        """A well-formed tree checks clean: no errors."""
        self.assertEqual(gda.check(self.root), [])

    def test_skill_dirs_gsm_flag(self) -> None:
        """list_skill_dirs finds the opt-in gsm skills only when asked for them."""
        self.assertEqual([p.name for p in gda.list_skill_dirs(self.root, False)], ["alpha"])
        self.assertEqual([p.name for p in gda.list_skill_dirs(self.root, True)], ["alpha", "beta"])

    def test_skill_name_must_equal_folder(self) -> None:
        """A skill whose name differs from its folder is the one error, and it names the folder."""
        write(
            self.root / "skills" / "alpha" / "SKILL.md", "---\nname: other\ndescription: x\n---\n"
        )
        errors = gda.check(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("alpha", errors[0])

    def test_skill_needs_description(self) -> None:
        """A skill frontmatter without a description is the one error, and it names the field."""
        write(self.root / "gsm" / "skills" / "beta" / "SKILL.md", "---\nname: beta\n---\n")
        errors = gda.check(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("description", errors[0])

    def test_agent_needs_name_and_description(self) -> None:
        """An agent with neither name nor description is reported twice, once per missing field."""
        write(self.root / "agents" / "rev.md", "---\nmodel: opus\n---\nBody\n")
        errors = gda.check(self.root)
        self.assertEqual(len(errors), 2)

    def test_unclosed_frontmatter_raises(self) -> None:
        """parse_frontmatter raises ValueError for frontmatter that never closes or never starts."""
        with self.assertRaises(ValueError):
            gda.parse_frontmatter("---\nname: a\n")
        with self.assertRaises(ValueError):
            gda.parse_frontmatter("no frontmatter\n")

    def test_unclosed_frontmatter_reported_by_check(self) -> None:
        """check reports an agent whose frontmatter never closes as its one error."""
        write(self.root / "agents" / "rev.md", "---\nname: rev\n")
        self.assertEqual(len(gda.check(self.root)), 1)

    def test_crlf_frontmatter(self) -> None:
        """parse_frontmatter reads CRLF frontmatter: its keys, and the body that follows."""
        meta, body = gda.parse_frontmatter("---\r\nname: a\r\ndescription: b\r\n---\r\nBody")
        self.assertEqual(meta, {"name": "a", "description": "b"})
        self.assertEqual(body, "Body")

    def test_missing_rule_section_reported(self) -> None:
        """A missing rules/cpp.md is the one error check reports, and it names the rule."""
        (self.root / "rules" / "cpp.md").unlink()
        errors = gda.check(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("cpp", errors[0])

    def test_tree_without_standards_reports_the_missing_package(self) -> None:
        """A tree without the standards package is reported as exactly that one error."""
        import shutil

        shutil.rmtree(str(self.root / "standards"))
        self.assertEqual(gda.check(self.root), ["standards: package missing"])

    def test_broken_package_reports_the_tool_lines(self) -> None:
        """A standards document edited by hand is the only error, in the tool's own words."""
        write(self.root / "standards" / "python.md", DOCS["python.md"] + "edited by hand\n")
        errors = gda.check(self.root)
        self.assertEqual(len(errors), 1)
        self.assertTrue(
            errors[0].startswith("standards/python.md: hash differs from the manifest"), errors[0]
        )

    def test_standards_subcommand_passes_arguments_and_exit_code_through(self) -> None:
        """The standards subcommand passes arguments and exit code through; an unknown one exits."""
        # A double for the tool records what it is given and exits with a code of its own.
        write(
            self.root / "standards_tool.py",
            "import json, sys\nwith open(sys.argv[0] + '.calls', 'a') as handle:\n"
            "    handle.write(json.dumps(sys.argv[1:]) + '\\n')\nsys.exit(3)\n",
        )
        with mock.patch.object(gda, "ROOT", self.root):
            self.assertEqual(gda.main(["standards", "check", "--extra"]), 3)
            self.assertEqual(gda.main(["standards", "index", "--namespace", "CPP"]), 3)
        package = str(self.root / "standards")
        with open(str(self.root / "standards_tool.py.calls"), encoding="utf-8") as handle:
            self.assertEqual(
                [json.loads(line) for line in handle],
                [
                    [
                        "check",
                        "--standards",
                        package,
                        "--repo",
                        str(self.root),
                        "--full",
                        "--extra",
                    ],
                    ["index", "--standards", package, "--namespace", "CPP"],
                ],
            )
        with self.assertRaises(SystemExit):
            gda.main(["standards", "unknown"])

    def test_check_runs_the_standards_tool_in_full(self) -> None:
        """gda.py check runs the standards tool once, in full, against the repository."""
        # A double for the tool records what it is given and passes.
        write(
            self.root / "standards_tool.py",
            "import json, sys\nwith open(sys.argv[0] + '.calls', 'a') as handle:\n"
            "    handle.write(json.dumps(sys.argv[1:]) + '\\n')\n",
        )
        with mock.patch.object(gda, "ROOT", self.root):
            self.assertEqual(gda.check(self.root), [])
        with open(str(self.root / "standards_tool.py.calls"), encoding="utf-8") as handle:
            self.assertEqual(
                [json.loads(line) for line in handle],
                [
                    [
                        "check",
                        "--standards",
                        str(self.root / "standards"),
                        "--repo",
                        str(self.root),
                        "--full",
                    ]
                ],
            )

    def test_real_repo_checks_clean(self) -> None:
        """This repository itself checks clean."""
        self.assertEqual(gda.check(gda.ROOT), [])


class GitIsolationTests(unittest.TestCase):
    """What isolate_git keeps out of a test that works with fixture repositories."""

    environment_before: Dict[str, str]

    @classmethod
    def setUpClass(cls) -> None:
        """Remember the environment of the process, to prove that the tests leave it as it was."""
        cls.environment_before = dict(os.environ)
        cls.addClassCleanup(cls.assert_environment_restored)

    @classmethod
    def assert_environment_restored(cls) -> None:
        """Fail when a test of this class left a change in the environment of the process."""
        after = dict(os.environ)
        changed = {
            key
            for key in set(after) | set(cls.environment_before)
            if after.get(key) != cls.environment_before.get(key)
        }
        if changed:
            raise AssertionError(
                "the environment of the process was changed and not restored: "
                + str(sorted(changed))
            )

    def setUp(self) -> None:
        """Create a temporary base folder that holds the fixture repository."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()

    def hold_environment(self, changes: Dict[str, str]) -> None:
        """Hold the environment of the process, with changes applied, until the test's cleanup.

        A test's cleanups run last in, first out. A test that holds the environment and then
        calls isolate_git therefore ends the isolation first and the hold last, and the process is
        left as it was.
        """
        patcher = mock.patch.dict(os.environ, changes)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_git(self, *args: str) -> subprocess.CompletedProcess:
        """Run Git in the fixture repository with the environment of this process."""
        return subprocess.run(["git", *args], cwd=str(self.repo), capture_output=True, text=True)

    def make_repo(self) -> None:
        """Create a fixture repository with one staged file and no identity of its own."""
        self.repo = self.base / "project"
        self.repo.mkdir()
        write(self.repo / "file.txt", "text\n")
        self.run_git("init").check_returncode()
        self.run_git("add", ".").check_returncode()

    def read_author(self) -> str:
        """Return the author name of the fixture repository's last commit."""
        return self.run_git("log", "-1", "--format=%an").stdout.strip()

    def test_configuration_of_the_environment_never_reaches_a_fixture_repository(self) -> None:
        """What the environment passes to git is not inherited once a test is isolated."""
        # The control keeps the configuration files empty, as isolation does, so only the
        # environment differs between the two commits.
        self.hold_environment(
            dict(
                ENVIRONMENT_CONFIGURATION,
                GIT_CONFIG_NOSYSTEM="1",
                GIT_CONFIG_GLOBAL=str(self.base / "no-configuration"),
            )
        )
        self.make_repo()
        # Without isolation the repository inherits what the environment says.
        self.run_git("commit", "-m", "inherited").check_returncode()
        self.assertEqual(self.read_author(), "Environment Developer")
        isolate_git(self)
        self.assertEqual(self.run_git("config", "--get", "user.name").returncode, 1)
        self.run_git(*IDENTITY, "commit", "--allow-empty", "-m", "isolated").check_returncode()
        self.assertEqual(self.read_author(), "Fixture")

    def test_home_folder_never_reaches_a_fixture_repository(self) -> None:
        """A commit stands while the home folder asks for a signature that no program can make."""
        home = self.base / "home"
        home.mkdir()
        not_a_program = self.base / "not-a-program"
        not_a_program.write_bytes(b"")
        # The path goes into the configuration quoted and with forward slashes: a backslash is
        # an escape in a configuration value, and git refuses a file that holds an unknown one.
        (home / ".gitconfig").write_text(
            "[user]\n\tname = Machine Developer\n\temail = machine@example.invalid\n"
            "[commit]\n\tgpgsign = true\n[gpg]\n\tformat = ssh\n"
            '[gpg "ssh"]\n\tprogram = "' + not_a_program.as_posix() + '"\n'
        )
        self.hold_environment({"HOME": str(home)})
        self.make_repo()
        isolate_git(self)
        # Made with not_a_program, the signature could not exist.
        self.run_git(*IDENTITY, "commit", "-m", "isolated").check_returncode()
        self.assertEqual(self.read_author(), "Fixture")
        # Outside every repository git still finds no configuration at all.
        listing = subprocess.run(
            ["git", "config", "--list"], cwd=str(self.base), capture_output=True, text=True
        )
        self.assertEqual((listing.returncode, listing.stdout, listing.stderr), (0, "", ""))

    def test_a_git_that_reads_the_machine_configuration_is_refused(self) -> None:
        """A Git too old to know GIT_CONFIG_GLOBAL stops the test instead of leaking silently."""
        listing = subprocess.CompletedProcess(
            ["git", "config", "--global", "--list"], 0, "[user]\n\tname = Machine Developer\n", ""
        )
        with mock.patch.object(subprocess, "run", return_value=listing) as run:
            with self.assertRaisesRegex(RuntimeError, "(?s)Git 2.32 or newer.*Machine Developer"):
                isolate_git(self)
        run.assert_called_once()
        self.assertNotIn("GIT_CONFIG_GLOBAL", os.environ)


if __name__ == "__main__":
    unittest.main()
