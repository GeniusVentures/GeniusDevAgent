import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gda  # noqa: E402
from gdalib import common, rules  # noqa: E402
from test_check import make_tree  # noqa: E402


def run(func, *args, **kwargs):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = func(*args, **kwargs)
    return code, out.getvalue()


class RulesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.root = base / "clone"
        self.repo = base / "project"
        self.repo.mkdir()
        make_tree(self.root)
        self.commit = mock.patch.object(rules, "head_commit", return_value="aaa111")
        self.commit.start()
        self.addCleanup(self.commit.stop)
        self.agents = self.repo / "AGENTS.md"
        self.claude = self.repo / "CLAUDE.md"

    def add(self, sections=("core",)):
        return run(rules.rules_add, self.root, self.repo, list(sections))

    def update(self):
        return run(rules.rules_update, self.root, self.repo)

    def check(self, latest=False):
        return run(rules.rules_check, self.root, self.repo, latest)

    def test_add_appends_block_and_keeps_text(self) -> None:
        self.agents.write_bytes(b"# Mine\n\nkeep me\n")
        code, _ = self.add(("core", "cpp"))
        self.assertEqual(code, 0)
        text = self.agents.read_bytes().decode("utf-8")
        self.assertTrue(text.startswith("# Mine\n\nkeep me\n\n<!-- gda:rules:start sections=core,cpp commit=aaa111 sha256="))
        self.assertTrue(text.endswith("core text\n\ncpp text\n<!-- gda:rules:end -->\n"))

    def test_add_creates_agents_md(self) -> None:
        code, _ = self.add()
        self.assertEqual(code, 0)
        text = self.agents.read_bytes().decode("utf-8")
        self.assertTrue(text.startswith("<!-- gda:rules:start sections=core "))
        self.assertTrue(text.endswith("core text\n<!-- gda:rules:end -->\n"))

    def test_add_puts_import_in_claude_md(self) -> None:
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
        self.add()
        before = self.agents.read_bytes()
        code, _ = self.add()
        self.assertEqual(code, 1)
        self.assertEqual(self.agents.read_bytes(), before)

    def test_update_refreshes_content_and_commit_keeps_sections(self) -> None:
        self.add(("core", "cpp"))
        self.agents.write_bytes(b"top\n\n" + self.agents.read_bytes() + b"\ntail\n")
        (self.root / "rules" / "core.md").write_text("new core\n", encoding="utf-8")
        with mock.patch.object(rules, "head_commit", return_value="bbb222"):
            code, _ = self.update()
        self.assertEqual(code, 0)
        text = self.agents.read_bytes().decode("utf-8")
        self.assertIn("sections=core,cpp commit=bbb222 ", text)
        self.assertIn("new core\n\ncpp text\n<!-- gda:rules:end -->", text)
        self.assertTrue(text.startswith("top\n\n"))
        self.assertTrue(text.endswith("\ntail\n"))
        self.assertEqual(self.check()[0], 0)

    def test_update_without_block_exits_1_and_writes_nothing(self) -> None:
        self.agents.write_bytes(b"plain\n")
        code, _ = self.update()
        self.assertEqual(code, 1)
        self.assertEqual(self.agents.read_bytes(), b"plain\n")

    def test_update_unknown_section_in_marker_exits_1(self) -> None:
        self.add()
        raw = self.agents.read_bytes().replace(b"sections=core ", b"sections=nope ")
        self.agents.write_bytes(raw)
        code, _ = self.update()
        self.assertEqual(code, 1)
        self.assertEqual(self.agents.read_bytes(), raw)

    def test_crlf_file_stays_crlf_outside_text_identical(self) -> None:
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
        self.add(("core", "cpp"))
        self.assertEqual(self.check()[0], 0)
        self.assertEqual(self.check(latest=True)[0], 0)

    def test_check_fails_hand_edit(self) -> None:
        self.add()
        raw = self.agents.read_bytes().replace(b"core text", b"core tampered")
        self.agents.write_bytes(raw)
        self.assertEqual(self.check()[0], 1)
        self.assertEqual(self.agents.read_bytes(), raw)

    def test_check_latest_fails_when_behind(self) -> None:
        self.add()
        with mock.patch.object(rules, "head_commit", return_value="bbb222"):
            self.assertEqual(self.check(latest=False)[0], 0)
            self.assertEqual(self.check(latest=True)[0], 1)

    def test_check_without_block_fails(self) -> None:
        self.assertEqual(self.check()[0], 1)
        self.agents.write_bytes(b"plain\n")
        self.assertEqual(self.check()[0], 1)

    def test_broken_markers_exit_1_and_write_nothing(self) -> None:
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
        with self.assertRaises(ValueError):
            rules.find_block("<!-- gda:rules:start sections=core -->" + chr(10) + "text" + chr(10) + "<!-- gda:rules:end -->")

    def test_bom_on_first_line_is_still_found(self) -> None:
        self.add()
        raw = b"\xef\xbb\xbf" + self.agents.read_bytes()
        self.agents.write_bytes(raw)
        self.assertEqual(self.check()[0], 0)
        self.assertEqual(self.add()[0], 1)
        self.assertEqual(self.update()[0], 0)
        self.assertTrue(self.agents.read_bytes().startswith(b"\xef\xbb\xbf<!-- gda:rules:start"))

    def test_claude_md_as_directory_writes_nothing(self) -> None:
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
        real = rules.write_text

        def flaky(path, text):
            if path == self.claude:
                raise OSError("disk full")
            real(path, text)

        for before in (None, b"keep\r\n"):
            with self.subTest(before=before):
                if before is None:
                    self.agents.unlink() if self.agents.exists() else None
                else:
                    self.agents.write_bytes(before)
                with mock.patch.object(rules, "write_text", side_effect=flaky):
                    self.assertEqual(self.add()[0], 1)
                if before is None:
                    self.assertFalse(self.agents.exists())
                else:
                    self.assertEqual(self.agents.read_bytes(), before)
                self.assertFalse(self.claude.exists())

    def test_failed_update_write_leaves_agents_md_unchanged(self) -> None:
        self.agents.write_bytes(b"# Mine\r\n\r\n")
        self.assertEqual(self.add()[0], 0)
        before = self.agents.read_bytes()
        with mock.patch.object(common.os, "replace", side_effect=OSError("disk full")):
            code, _ = self.update()
        self.assertEqual(code, 1)
        self.assertEqual(self.agents.read_bytes(), before)
        self.assertEqual([p.name for p in self.repo.iterdir() if p.name.endswith(".tmp")], [])

    def test_agents_md_as_directory_exits_1(self) -> None:
        self.agents.mkdir()
        self.assertEqual(self.add()[0], 1)

    def test_claude_md_linked_to_agents_md_is_skipped(self) -> None:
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
        with self.assertRaises(ValueError):
            rules.find_block("<!-- gda:rules:start sections=core commit=a sha256=b -->\n")
        self.assertIsNone(rules.find_block("nothing here\n"))

    def test_unknown_section_rejected(self) -> None:
        self.agents.write_bytes(b"keep\n")
        code, _ = self.add(("core", "nope"))
        self.assertEqual(code, 1)
        self.assertEqual(self.agents.read_bytes(), b"keep\n")
        self.assertFalse(self.claude.exists())

    def test_block_follows_rule_order_not_cli_order(self) -> None:
        self.add(("cpp", "core"))
        text = self.agents.read_text(encoding="utf-8")
        self.assertIn("sections=core,cpp ", text)
        self.assertIn("core text\n\ncpp text\n", text)

    def test_warns_over_32_kib(self) -> None:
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
        self.assertNotIn("32 KiB", self.add()[1])


class RulesMainTests(unittest.TestCase):
    def test_main_refuses_the_home_folder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            with mock.patch.object(Path, "home", return_value=home):
                code, _ = run(gda.main, ["rules", "add", str(home), "--sections", "core"])
            self.assertEqual(code, 1)
            self.assertFalse((home / "AGENTS.md").exists())


if __name__ == "__main__":
    unittest.main()
