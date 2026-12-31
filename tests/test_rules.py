"""Tests of the gda.py rules subcommands: the rules block they add, update and check."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Callable, Sequence, Tuple
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gda  # noqa: E402
from test_check import make_tree  # noqa: E402


def run(func: Callable[..., int], *args: object, **kwargs: object) -> Tuple[int, str]:
    """Call a gda function with its output captured; return its exit code and what it printed."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = func(*args, **kwargs)
    return code, out.getvalue()


class RulesTests(unittest.TestCase):
    """What rules add, update and check write to AGENTS.md and CLAUDE.md, and what they refuse."""

    def setUp(self) -> None:
        """Build a clone tree and an empty project folder, with gda._commit pinned to one hash."""
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.root = base / "clone"
        self.repo = base / "project"
        self.repo.mkdir()
        make_tree(self.root)
        self.commit = mock.patch.object(gda, "_commit", return_value="aaa111")
        self.commit.start()
        self.addCleanup(self.commit.stop)
        self.agents = self.repo / "AGENTS.md"
        self.claude = self.repo / "CLAUDE.md"

    def add(self, sections: Sequence[str] = ("core",)) -> Tuple[int, str]:
        """Run gda.add_rules on the fixture project with the given sections."""
        return run(gda.add_rules, self.root, self.repo, list(sections))

    def update(self) -> Tuple[int, str]:
        """Run gda.update_rules on the fixture project."""
        return run(gda.update_rules, self.root, self.repo)

    def check(self, latest: bool = False) -> Tuple[int, str]:
        """Run gda.check_rules on the fixture project, against the latest commit when asked."""
        return run(gda.check_rules, self.root, self.repo, latest)

    def test_add_appends_block_and_keeps_text(self) -> None:
        """add appends the block after the project's text, with sections, commit and hash marked."""
        self.agents.write_bytes(b"# Mine\n\nkeep me\n")
        code, _ = self.add(("core", "cpp"))
        self.assertEqual(code, 0)
        text = self.agents.read_bytes().decode("utf-8")
        self.assertTrue(
            text.startswith(
                "# Mine\n\nkeep me\n\n<!-- gda:rules:start sections=core,cpp commit=aaa111 sha256="
            )
        )
        self.assertTrue(text.endswith("core text\n\ncpp text\n<!-- gda:rules:end -->\n"))

    def test_add_creates_agents_md(self) -> None:
        """add creates an AGENTS.md that holds only the rules block."""
        code, _ = self.add()
        self.assertEqual(code, 0)
        text = self.agents.read_bytes().decode("utf-8")
        self.assertTrue(text.startswith("<!-- gda:rules:start sections=core "))
        self.assertTrue(text.endswith("core text\n<!-- gda:rules:end -->\n"))

    def test_add_puts_import_in_claude_md(self) -> None:
        """add writes @AGENTS.md into CLAUDE.md once, before its own notes, whatever exists."""
        self.assertEqual(self.add()[0], 0)
        self.assertEqual(self.claude.read_bytes(), b"@AGENTS.md\n")
        self.claude.write_bytes(b"# Claude notes\n")
        self.agents.unlink()
        self.assertEqual(self.add()[0], 0)
        self.assertEqual(self.claude.read_bytes(), b"@AGENTS.md\n\n# Claude notes\n")
        self.agents.unlink()
        self.assertEqual(self.add()[0], 0)
        self.assertEqual(self.claude.read_bytes().count(b"@AGENTS.md"), 1)

    def test_add_refuses_when_block_exists(self) -> None:
        """add exits 1 and changes nothing when AGENTS.md already holds a block."""
        self.add()
        before = self.agents.read_bytes()
        code, _ = self.add()
        self.assertEqual(code, 1)
        self.assertEqual(self.agents.read_bytes(), before)

    def test_update_refreshes_content_and_commit_keeps_sections(self) -> None:
        """update rewrites the block's text and commit from the new rules, keeping its sections.

        The text around the block stays, and the result checks clean.
        """
        self.add(("core", "cpp"))
        self.agents.write_bytes(b"top\n\n" + self.agents.read_bytes() + b"\ntail\n")
        (self.root / "rules" / "core.md").write_text("new core\n", encoding="utf-8")
        with mock.patch.object(gda, "_commit", return_value="bbb222"):
            code, _ = self.update()
        self.assertEqual(code, 0)
        text = self.agents.read_bytes().decode("utf-8")
        self.assertIn("sections=core,cpp commit=bbb222 ", text)
        self.assertIn("new core\n\ncpp text\n<!-- gda:rules:end -->", text)
        self.assertTrue(text.startswith("top\n\n"))
        self.assertTrue(text.endswith("\ntail\n"))
        self.assertEqual(self.check()[0], 0)

    def test_update_without_block_exits_1_and_writes_nothing(self) -> None:
        """update exits 1 and writes nothing when AGENTS.md holds no block."""
        self.agents.write_bytes(b"plain\n")
        code, _ = self.update()
        self.assertEqual(code, 1)
        self.assertEqual(self.agents.read_bytes(), b"plain\n")

    def test_update_unknown_section_in_marker_exits_1(self) -> None:
        """update exits 1 and writes nothing when the marker names a section that does not exist."""
        self.add()
        raw = self.agents.read_bytes().replace(b"sections=core ", b"sections=nope ")
        self.agents.write_bytes(raw)
        code, _ = self.update()
        self.assertEqual(code, 1)
        self.assertEqual(self.agents.read_bytes(), raw)

    def test_crlf_file_stays_crlf_outside_text_identical(self) -> None:
        """A CRLF AGENTS.md stays CRLF through add and update, and the block checks clean.

        Its own text stays, and CLAUDE.md gets a CRLF import line.
        """
        head = b"# Mine\r\n\r\nkeep\r\n"
        self.agents.write_bytes(head)
        self.claude.write_bytes(b"# C\r\n")
        self.assertEqual(self.add(("core", "cpp"))[0], 0)
        raw = self.agents.read_bytes()
        self.assertTrue(raw.startswith(head + b"\r\n<!-- gda:rules:start"))
        self.assertNotIn(b"\n", raw.replace(b"\r\n", b""))
        self.assertEqual(self.claude.read_bytes(), b"@AGENTS.md\r\n\r\n# C\r\n")
        self.assertEqual(self.check()[0], 0)
        self.agents.write_bytes(raw + b"tail\r\n")
        (self.root / "rules" / "cpp.md").write_text("new cpp\n", encoding="utf-8")
        self.assertEqual(self.update()[0], 0)
        after = self.agents.read_bytes()
        self.assertTrue(after.startswith(head + b"\r\n"))
        self.assertTrue(after.endswith(b"new cpp\r\n<!-- gda:rules:end -->\r\ntail\r\n"))
        self.assertNotIn(b"\n", after.replace(b"\r\n", b""))
        self.assertEqual(self.check()[0], 0)

    def test_check_passes_clean_block(self) -> None:
        """check exits 0 on an untouched block, whether or not compared with the latest commit."""
        self.add(("core", "cpp"))
        self.assertEqual(self.check()[0], 0)
        self.assertEqual(self.check(latest=True)[0], 0)

    def test_check_fails_hand_edit(self) -> None:
        """check exits 1 on a block edited by hand, and leaves the file as edited."""
        self.add()
        raw = self.agents.read_bytes().replace(b"core text", b"core tampered")
        self.agents.write_bytes(raw)
        self.assertEqual(self.check()[0], 1)
        self.assertEqual(self.agents.read_bytes(), raw)

    def test_check_latest_fails_when_behind(self) -> None:
        """check with latest exits 1 when the repository's commit is not the block's, else 0."""
        self.add()
        with mock.patch.object(gda, "_commit", return_value="bbb222"):
            self.assertEqual(self.check(latest=False)[0], 0)
            self.assertEqual(self.check(latest=True)[0], 1)

    def test_check_without_block_fails(self) -> None:
        """check exits 1 whether AGENTS.md is missing or holds no block."""
        self.assertEqual(self.check()[0], 1)
        self.agents.write_bytes(b"plain\n")
        self.assertEqual(self.check()[0], 1)

    def test_broken_markers_exit_1_and_write_nothing(self) -> None:
        """A start without its end, two starts, two blocks or a lone end fail every subcommand.

        Each exits 1 and changes nothing.
        """
        self.add()
        good = self.agents.read_bytes().decode("utf-8")
        start = good.splitlines()[0]
        cases = {
            "no end": good.replace("<!-- gda:rules:end -->", ""),
            "two starts": good + start + "\nmore\n",
            "two blocks": good + good,
            "end only": "text\n<!-- gda:rules:end -->\n",
        }
        for label, text in cases.items():
            with self.subTest(label):
                raw = text.encode("utf-8")
                self.agents.write_bytes(raw)
                self.claude.write_bytes(b"c\n")
                for result in (self.check()[0], self.update()[0], self.add()[0]):
                    self.assertEqual(result, 1)
                self.assertEqual(self.agents.read_bytes(), raw)
                self.assertEqual(self.claude.read_bytes(), b"c\n")

    def test_start_marker_missing_attributes_raises(self) -> None:
        """find_block raises ValueError when the start marker carries no attributes."""
        with self.assertRaises(ValueError):
            gda.find_block(
                "<!-- gda:rules:start sections=core -->"
                + chr(10)
                + "text"
                + chr(10)
                + "<!-- gda:rules:end -->"
            )

    def test_bom_on_first_line_is_still_found(self) -> None:
        """A byte-order mark before the start marker does not hide the block from any subcommand."""
        self.add()
        raw = b"\xef\xbb\xbf" + self.agents.read_bytes()
        self.agents.write_bytes(raw)
        self.assertEqual(self.check()[0], 0)
        self.assertEqual(self.add()[0], 1)
        self.assertEqual(self.update()[0], 0)
        self.assertTrue(self.agents.read_bytes().startswith(b"\xef\xbb\xbf<!-- gda:rules:start"))

    def test_claude_md_as_directory_writes_nothing(self) -> None:
        """When CLAUDE.md is a directory, add exits 1 and leaves AGENTS.md, present or absent."""
        self.claude.mkdir()
        for before in (None, b"keep\n"):
            with self.subTest(before=before):
                if before is None:
                    self.agents.unlink() if self.agents.exists() else None
                else:
                    self.agents.write_bytes(before)
                self.assertEqual(self.add()[0], 1)
                if before is None:
                    self.assertFalse(self.agents.exists())
                else:
                    self.assertEqual(self.agents.read_bytes(), before)

    def test_failed_claude_write_restores_agents_md(self) -> None:
        """When the CLAUDE.md write fails, add exits 1 and AGENTS.md is restored, present or absent.

        No CLAUDE.md remains.
        """
        real = gda._write

        def raise_on_claude_write(path: Path, text: str) -> None:
            """Write through the real function, but raise OSError for CLAUDE.md like a full disk."""
            if path == self.claude:
                raise OSError("disk full")
            real(path, text)

        for before in (None, b"keep\r\n"):
            with self.subTest(before=before):
                if before is None:
                    self.agents.unlink() if self.agents.exists() else None
                else:
                    self.agents.write_bytes(before)
                with mock.patch.object(gda, "_write", side_effect=raise_on_claude_write):
                    self.assertEqual(self.add()[0], 1)
                if before is None:
                    self.assertFalse(self.agents.exists())
                else:
                    self.assertEqual(self.agents.read_bytes(), before)
                self.assertFalse(self.claude.exists())

    def test_failed_update_write_leaves_agents_md_unchanged(self) -> None:
        """A failed final write makes update exit 1, AGENTS.md unchanged, no temp file left."""
        self.agents.write_bytes(b"# Mine\r\n\r\n")
        self.assertEqual(self.add()[0], 0)
        before = self.agents.read_bytes()
        with mock.patch.object(gda.os, "replace", side_effect=OSError("disk full")):
            code, _ = self.update()
        self.assertEqual(code, 1)
        self.assertEqual(self.agents.read_bytes(), before)
        self.assertEqual([p.name for p in self.repo.iterdir() if p.name.endswith(".tmp")], [])

    def test_agents_md_as_directory_exits_1(self) -> None:
        """add exits 1 when AGENTS.md is a directory."""
        self.agents.mkdir()
        self.assertEqual(self.add()[0], 1)

    def test_claude_md_linked_to_agents_md_is_skipped(self) -> None:
        """When CLAUDE.md links to AGENTS.md, add skips it as the same file; the block is clean.

        It says so, and raises unittest.SkipTest where symlinks are unavailable.
        """
        self.agents.write_bytes(b"# Mine\n")
        try:
            self.claude.symlink_to(self.agents)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks not available")
        code, out = self.add()
        self.assertEqual(code, 0)
        self.assertIn("same file", out)
        text = self.agents.read_bytes().decode("utf-8")
        self.assertTrue(text.startswith("# Mine\n\n<!-- gda:rules:start"))
        self.assertNotIn("@AGENTS.md", text)
        self.assertEqual(self.check()[0], 0)

    def test_find_block_raises_on_broken_markers(self) -> None:
        """find_block raises ValueError on a start marker with no end, None with no block."""
        with self.assertRaises(ValueError):
            gda.find_block("<!-- gda:rules:start sections=core commit=a sha256=b -->\n")
        self.assertIsNone(gda.find_block("nothing here\n"))

    def test_unknown_section_rejected(self) -> None:
        """add exits 1 and writes neither file when a requested section does not exist."""
        self.agents.write_bytes(b"keep\n")
        code, _ = self.add(("core", "nope"))
        self.assertEqual(code, 1)
        self.assertEqual(self.agents.read_bytes(), b"keep\n")
        self.assertFalse(self.claude.exists())

    def test_block_follows_rule_order_not_cli_order(self) -> None:
        """add writes the block's sections in rule order, whatever the command line's order."""
        self.add(("cpp", "core"))
        text = self.agents.read_text(encoding="utf-8")
        self.assertIn("sections=core,cpp ", text)
        self.assertIn("core text\n\ncpp text\n", text)

    def test_warns_over_32_kib(self) -> None:
        """add, update and check each warn once a file passes 32 KiB, and exit 0."""
        self.agents.write_bytes(b"x" * 33000 + b"\n")
        code, out = self.add()
        self.assertEqual(code, 0)
        self.assertIn("32 KiB", out)
        code, out = self.update()
        self.assertEqual(code, 0)
        self.assertIn("32 KiB", out)
        code, out = self.check()
        self.assertEqual(code, 0)
        self.assertIn("32 KiB", out)

    def test_no_warning_for_small_file(self) -> None:
        """add prints no size warning for a small AGENTS.md."""
        self.assertNotIn("32 KiB", self.add()[1])


class RulesMainTests(unittest.TestCase):
    """What the gda.py rules command refuses at the command line."""

    def test_main_refuses_the_home_folder(self) -> None:
        """gda.py rules add refuses the home folder: exit 1 and no AGENTS.md written."""
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            with mock.patch.object(Path, "home", return_value=home):
                code, _ = run(gda.main, ["rules", "add", str(home), "--sections", "core"])
            self.assertEqual(code, 1)
            self.assertFalse((home / "AGENTS.md").exists())


if __name__ == "__main__":
    unittest.main()
