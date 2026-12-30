"""Tests of gda.py check: validating a repository's skills, agents, rules and standards package.

The helpers write and make_tree build the fixture tree that the other test modules reuse.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gda  # noqa: E402
from test_standards import DOCS, build_package  # noqa: E402


def write(path: Path, text: str) -> None:
    """Write text to a path as UTF-8 with its line endings unchanged, creating parent folders."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(str(path), "w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def make_tree(root: Path) -> None:
    """Build a minimal repository tree that checks clean, complete with a standards package."""
    write(root / "skills" / "alpha" / "SKILL.md", "---\nname: alpha\ndescription: Does a thing.\n---\n\nBody\n")
    write(root / "gsm" / "skills" / "beta" / "SKILL.md", "---\nname: \"beta\"\ndescription: 'Other.'\n---\nBody\n")
    write(root / "agents" / "rev.md", "---\nname: rev\ndescription: Reviews.\nmodel: opus\n---\nBody\n")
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
        write(self.root / "skills" / "alpha" / "SKILL.md", "---\nname: other\ndescription: x\n---\n")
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
        self.assertTrue(errors[0].startswith("standards/python.md: hash differs from the manifest"), errors[0])

    def test_standards_subcommand_passes_arguments_and_exit_code_through(self) -> None:
        """The standards subcommand passes arguments and exit code through; an unknown one exits."""
        # A double for the tool records what it is given and exits with a code of its own.
        calls = self.root / "calls.jsonl"
        write(self.root / "standards_tool.py",
              "import json, sys\nwith open(sys.argv[0] + '.calls', 'a') as handle:\n"
              "    handle.write(json.dumps(sys.argv[1:]) + '\\n')\nsys.exit(3)\n")
        with mock.patch.object(gda, "ROOT", self.root):
            self.assertEqual(gda.main(["standards", "check", "--extra"]), 3)
            self.assertEqual(gda.main(["standards", "index", "--namespace", "CPP"]), 3)
        package = str(self.root / "standards")
        with open(str(self.root / "standards_tool.py.calls"), encoding="utf-8") as handle:
            self.assertEqual([json.loads(line) for line in handle], [
                ["check", "--standards", package, "--repo", str(self.root), "--full", "--extra"],
                ["index", "--standards", package, "--namespace", "CPP"]])
        with self.assertRaises(SystemExit):
            gda.main(["standards", "unknown"])

    def test_check_runs_the_standards_tool_in_full(self) -> None:
        """gda.py check runs the standards tool once, in full, against the repository."""
        # A double for the tool records what it is given and passes.
        write(self.root / "standards_tool.py",
              "import json, sys\nwith open(sys.argv[0] + '.calls', 'a') as handle:\n"
              "    handle.write(json.dumps(sys.argv[1:]) + '\\n')\n")
        with mock.patch.object(gda, "ROOT", self.root):
            self.assertEqual(gda.check(self.root), [])
        with open(str(self.root / "standards_tool.py.calls"), encoding="utf-8") as handle:
            self.assertEqual([json.loads(line) for line in handle],
                             [["check", "--standards", str(self.root / "standards"),
                               "--repo", str(self.root), "--full"]])

    def test_real_repo_checks_clean(self) -> None:
        """This repository itself checks clean, or reports only a missing standards package."""
        # The package arrives in another plan; until then this clone has exactly that one error.
        expected = [] if (gda.ROOT / "standards").is_dir() else ["standards: package missing"]
        self.assertEqual(gda.check(gda.ROOT), expected)


if __name__ == "__main__":
    unittest.main()
