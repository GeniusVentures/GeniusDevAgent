import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gdalib import common, sources  # noqa: E402


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(str(path), "w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def make_tree(root: Path) -> None:
    write(root / "skills" / "alpha" / "SKILL.md", "---\nname: alpha\ndescription: Does a thing.\n---\n\nBody\n")
    write(root / "gsm" / "skills" / "beta" / "SKILL.md", "---\nname: \"beta\"\ndescription: 'Other.'\n---\nBody\n")
    write(root / "agents" / "rev.md", "---\nname: rev\ndescription: Reviews.\nmodel: opus\n---\nBody\n")
    write(root / "rules" / "core.md", "core text\n")
    write(root / "rules" / "cpp.md", "cpp text\n")


class CheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        make_tree(self.root)

    def test_valid_tree_has_no_errors(self) -> None:
        self.assertEqual(sources.check(self.root), [])

    def test_skill_dirs_gsm_flag(self) -> None:
        self.assertEqual([p.name for p in sources.skill_dirs(self.root, False)], ["alpha"])
        self.assertEqual([p.name for p in sources.skill_dirs(self.root, True)], ["alpha", "beta"])

    def test_skill_name_must_equal_folder(self) -> None:
        write(self.root / "skills" / "alpha" / "SKILL.md", "---\nname: other\ndescription: x\n---\n")
        errors = sources.check(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("alpha", errors[0])

    def test_skill_needs_description(self) -> None:
        write(self.root / "gsm" / "skills" / "beta" / "SKILL.md", "---\nname: beta\n---\n")
        errors = sources.check(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("description", errors[0])

    def test_agent_needs_name_and_description(self) -> None:
        write(self.root / "agents" / "rev.md", "---\nmodel: opus\n---\nBody\n")
        errors = sources.check(self.root)
        self.assertEqual(len(errors), 2)

    def test_unclosed_frontmatter_raises(self) -> None:
        with self.assertRaises(ValueError):
            sources.parse_frontmatter("---\nname: a\n")
        with self.assertRaises(ValueError):
            sources.parse_frontmatter("no frontmatter\n")

    def test_unclosed_frontmatter_reported_by_check(self) -> None:
        write(self.root / "agents" / "rev.md", "---\nname: rev\n")
        self.assertEqual(len(sources.check(self.root)), 1)

    def test_crlf_frontmatter(self) -> None:
        meta, body = sources.parse_frontmatter("---\r\nname: a\r\ndescription: b\r\n---\r\nBody")
        self.assertEqual(meta, {"name": "a", "description": "b"})
        self.assertEqual(body, "Body")

    def test_missing_rule_section_reported(self) -> None:
        (self.root / "rules" / "cpp.md").unlink()
        errors = sources.check(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("cpp", errors[0])

    def test_real_repo_checks_clean(self) -> None:
        self.assertEqual(sources.check(common.ROOT), [])


if __name__ == "__main__":
    unittest.main()
