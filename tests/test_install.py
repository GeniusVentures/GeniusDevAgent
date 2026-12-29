import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gda  # noqa: E402
from test_check import make_tree, write  # noqa: E402
from test_standards import DOCS  # noqa: E402


def run(func, *args, **kwargs):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = func(*args, **kwargs)
    return code, out.getvalue()


class InstallTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.root = base / "clone"
        self.home = base / "home"
        self.home.mkdir()
        self.env = {}
        make_tree(self.root)
        write(self.root / "skills" / "alpha" / "refs" / "extra.md", "extra\n")

    def install(self, gsm=False, force=False):
        return run(gda.install, self.root, self.home, gsm, self.env, force)

    def state(self):
        return json.loads((self.home / ".gda" / "state.json").read_text(encoding="utf-8"))

    def retire_alpha(self) -> None:
        shutil.rmtree(str(self.root / "skills" / "alpha"))

    def test_install_copies_skills_to_claude_and_agents_folders(self) -> None:
        code, _ = self.install()
        self.assertEqual(code, 0)
        for folder in (".claude", ".agents"):
            skill = self.home / folder / "skills" / "alpha"
            self.assertTrue((skill / "SKILL.md").is_file())
            self.assertEqual((skill / "refs" / "extra.md").read_text(encoding="utf-8"), "extra\n")
        self.assertFalse((self.home / ".copilot" / "skills").exists())
        self.assertFalse((self.home / ".cursor").exists())
        self.assertIn(".claude/skills/alpha/SKILL.md", self.state()["files"])

    def test_platform_adapter_files_install_as_siblings(self) -> None:
        write(self.root / "skills" / "alpha" / "copilot.md", "# Copilot adapter\n")
        write(self.root / "skills" / "alpha" / "claude.md", "# Claude adapter\n")
        code, _ = self.install()
        self.assertEqual(code, 0)
        for folder in (".claude", ".agents"):
            skill = self.home / folder / "skills" / "alpha"
            self.assertEqual((skill / "copilot.md").read_text(encoding="utf-8"), "# Copilot adapter\n")
            self.assertEqual((skill / "claude.md").read_text(encoding="utf-8"), "# Claude adapter\n")
        self.assertIn(".agents/skills/alpha/copilot.md", self.state()["files"])

    def test_gsm_skills_only_with_flag(self) -> None:
        self.install()
        self.assertFalse((self.home / ".claude" / "skills" / "beta").exists())
        self.install(gsm=True)
        self.assertTrue((self.home / ".claude" / "skills" / "beta" / "SKILL.md").is_file())
        self.assertTrue(self.state()["gsm"])

    def test_output_is_lf_even_from_crlf_source(self) -> None:
        write(self.root / "skills" / "alpha" / "SKILL.md", "---\r\nname: alpha\r\n---\r\nBody\r\n")
        self.install()
        data = (self.home / ".claude" / "skills" / "alpha" / "SKILL.md").read_bytes()
        self.assertNotIn(b"\r", data)

    def test_binary_file_copied_unchanged(self) -> None:
        blob = b"\xff\xfe\r\n\x00"
        (self.root / "skills" / "alpha" / "img.bin").write_bytes(blob)
        self.install()
        self.assertEqual((self.home / ".agents" / "skills" / "alpha" / "img.bin").read_bytes(), blob)

    def test_install_twice_changes_nothing(self) -> None:
        self.install()
        before = self.state()
        code, out = self.install()
        self.assertEqual(code, 0)
        self.assertEqual(self.state(), before)
        self.assertNotIn("skipped (", out)
        self.assertIn("0 written", out)

    def test_foreign_skill_skipped_and_reported(self) -> None:
        mine = self.home / ".claude" / "skills" / "alpha" / "SKILL.md"
        write(mine, "mine\n")
        code, out = self.install()
        self.assertEqual(code, 1)
        self.assertEqual(mine.read_bytes(), b"mine\n")
        folder = self.home / ".claude" / "skills" / "alpha"
        self.assertEqual(out.count("skipped (not ours)"), 1)
        self.assertIn("skipped (not ours): " + str(folder), out)
        self.assertFalse((folder / "refs").exists())
        self.assertNotIn(".claude/skills/alpha/SKILL.md", self.state()["files"])
        self.assertNotIn(".claude/skills/alpha/refs/extra.md", self.state()["files"])
        self.assertTrue((self.home / ".agents" / "skills" / "alpha" / "SKILL.md").is_file())

    def test_identical_untracked_file_is_adopted(self) -> None:
        self.install()
        (self.home / ".gda" / "state.json").unlink()
        code, out = self.install()
        self.assertEqual(code, 0)
        self.assertNotIn("skipped (", out)
        self.assertIn(".claude/skills/alpha/SKILL.md", self.state()["files"])

    def test_failed_write_is_reported_and_others_recorded(self) -> None:
        (self.home / ".claude" / "skills" / "alpha" / "refs" / "extra.md").mkdir(parents=True)
        code, out = self.install()
        self.assertEqual(code, 1)
        self.assertIn("skipped (error): ", out)
        files = self.state()["files"]
        self.assertIn(".claude/skills/alpha/SKILL.md", files)
        self.assertIn(".agents/skills/alpha/refs/extra.md", files)
        self.assertNotIn(".claude/skills/alpha/refs/extra.md", files)

    def test_unsafe_state_keys_are_ignored(self) -> None:
        outside = Path(self.tmp.name) / "outside.txt"
        outside.write_text("keep", encoding="utf-8")
        digest = gda._hash_bytes(b"keep")
        (self.home / ".gda").mkdir()
        bad = {"../outside.txt": digest, str(outside): digest}
        (self.home / ".gda" / "state.json").write_text(json.dumps({"files": bad}), encoding="utf-8")
        code, out = run(gda.uninstall, self.home)
        self.assertEqual(code, 0)
        self.assertTrue(outside.is_file())
        self.assertIn("ignoring unsafe state entry", out)

    def test_drive_relative_state_keys_are_ignored(self) -> None:
        self.assertEqual(gda._tracked_files({"files": {"C:foo": "x", "D:": "y", "ok/file": "z"}}),
                         {"ok/file": "z"})

    def test_force_overwrites_foreign(self) -> None:
        mine = self.home / ".claude" / "skills" / "alpha" / "SKILL.md"
        write(mine, "mine\n")
        code, _ = self.install(force=True)
        self.assertEqual(code, 0)
        self.assertIn("name: alpha", mine.read_text(encoding="utf-8"))
        self.assertIn(".claude/skills/alpha/SKILL.md", self.state()["files"])

    def test_edited_file_left_alone(self) -> None:
        self.install()
        target = self.home / ".claude" / "skills" / "alpha" / "SKILL.md"
        write(target, "edited\n")
        write(self.root / "skills" / "alpha" / "SKILL.md", "---\nname: alpha\ndescription: New.\n---\n")
        code, out = self.install()
        self.assertEqual(code, 1)
        self.assertEqual(target.read_bytes(), b"edited\n")
        self.assertIn("skipped (edited): " + str(target), out)
        code, _ = self.install(force=True)
        self.assertEqual(code, 0)
        self.assertIn("New.", target.read_text(encoding="utf-8"))

    def test_changed_source_updates_unedited_file(self) -> None:
        self.install()
        write(self.root / "skills" / "alpha" / "SKILL.md", "---\nname: alpha\ndescription: New.\n---\n")
        code, _ = self.install()
        self.assertEqual(code, 0)
        text = (self.home / ".claude" / "skills" / "alpha" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("New.", text)

    def test_retired_skill_removed_with_empty_dirs(self) -> None:
        self.install()
        keep = self.home / ".claude" / "skills" / "other" / "mine.md"
        write(keep, "mine\n")
        self.retire_alpha()
        code, out = self.install()
        self.assertEqual(code, 0)
        self.assertIn("removed: " + str(self.home / ".claude" / "skills" / "alpha" / "SKILL.md"), out)
        self.assertFalse((self.home / ".claude" / "skills" / "alpha").exists())
        self.assertFalse((self.home / ".agents" / "skills" / "alpha").exists())
        self.assertTrue((self.home / ".claude" / "skills").is_dir())
        self.assertTrue((self.home / ".agents" / "skills").is_dir())
        self.assertTrue(keep.is_file())
        # The standards package is not a skill and is not retired with one.
        remaining = [k for k in self.state()["files"] if "/skills/" in k]
        self.assertTrue(remaining)
        self.assertTrue(all(k.startswith((".claude/skills/coding-standards-review/",
                                         ".agents/skills/coding-standards-review/")) for k in remaining), remaining)

    def test_retired_but_edited_file_kept(self) -> None:
        self.install()
        target = self.home / ".claude" / "skills" / "alpha" / "refs" / "extra.md"
        write(target, "edited\n")
        self.retire_alpha()
        code, out = self.install()
        self.assertEqual(code, 1)
        self.assertEqual(target.read_bytes(), b"edited\n")
        self.assertIn("kept (edited, no longer ours): " + str(target), out)
        self.assertFalse((self.home / ".claude" / "skills" / "alpha" / "SKILL.md").exists())
        self.assertNotIn(".claude/skills/alpha/refs/extra.md", self.state()["files"])
        code, _ = self.install()
        self.assertEqual(code, 0)
        self.assertEqual(target.read_bytes(), b"edited\n")

    def test_force_deletes_retired_edited_file(self) -> None:
        self.install()
        target = self.home / ".claude" / "skills" / "alpha" / "refs" / "extra.md"
        write(target, "edited\n")
        self.retire_alpha()
        code, _ = self.install(force=True)
        self.assertEqual(code, 0)
        self.assertFalse(target.exists())
        self.assertFalse((self.home / ".claude" / "skills" / "alpha").exists())

    def test_uninstall_removes_only_unchanged_files_and_state(self) -> None:
        self.install()
        edited = self.home / ".claude" / "skills" / "alpha" / "SKILL.md"
        write(edited, "edited\n")
        code, out = run(gda.uninstall, self.home)
        self.assertEqual(code, 1)
        self.assertTrue(edited.is_file())
        self.assertIn("skipped (edited): " + str(edited), out)
        self.assertFalse((self.home / ".agents" / "skills" / "alpha").exists())
        self.assertFalse((self.home / ".gda" / "state.json").exists())

    def test_uninstall_clean_exits_zero(self) -> None:
        self.install()
        code, _ = run(gda.uninstall, self.home)
        self.assertEqual(code, 0)
        self.assertFalse((self.home / ".claude" / "skills" / "alpha").exists())

    def test_update_remembers_gsm(self) -> None:
        self.install(gsm=True)
        calls = []

        def fake_git(args, cwd):
            calls.append(list(args))
            return 0, "abc123"

        with mock.patch.object(gda, "_capture_git", fake_git), mock.patch.object(gda, "install", return_value=0) as inst:
            code, _ = run(gda.update, self.root, self.home, self.env)
        self.assertEqual(code, 0)
        self.assertTrue(any("pull" in c and "--ff-only" in c for c in calls))
        self.assertTrue(inst.call_args[0][2])

    def test_update_failed_pull_does_not_install(self) -> None:
        self.install()
        with mock.patch.object(gda, "_capture_git", lambda args, cwd: (1, "boom")), \
                mock.patch.object(gda, "install") as inst:
            code, _ = run(gda.update, self.root, self.home, self.env)
        self.assertEqual(code, 1)
        inst.assert_not_called()

    def test_update_warns_when_clone_differs(self) -> None:
        self.install()
        other = Path(self.tmp.name) / "other"
        other.mkdir()
        with mock.patch.object(gda, "_capture_git", lambda args, cwd: (0, "abc")), \
                mock.patch.object(gda, "install", return_value=0):
            code, out = run(gda.update, other, self.home, self.env)
        self.assertEqual(code, 0)
        self.assertIn(str(self.root), out)
        self.assertIn(str(other), out)

    def test_install_copies_the_tool_and_standards_into_both_skill_folders(self) -> None:
        code, out = self.install()
        self.assertEqual(code, 0)
        self.assertNotIn("warning:", out)
        installed = [k for k in self.state()["files"] if "coding-standards-review" in k]
        self.assertEqual(sorted(installed), sorted(
            "{}/skills/coding-standards-review/{}".format(folder, name)
            for folder in (".claude", ".agents")
            for name in ("standards_tool.py", "standards/manifest.json", "standards/coding-standards.md",
                         "standards/cpp.md", "standards/dart.md", "standards/python.md", "standards/typescript.md",
                         "standards/review-checklist.md")))
        for folder in (".claude", ".agents"):
            skill = self.home / folder / "skills" / "coding-standards-review"
            self.assertEqual((skill / "standards_tool.py").read_text(encoding="utf-8"),
                             "# placeholder for the clone's tool\n")
            self.assertEqual((skill / "standards" / "cpp.md").read_bytes(),
                             (self.root / "standards" / "cpp.md").read_bytes())
            self.assertFalse((skill / "standards" / "sources").exists())

    def test_edited_standards_document_is_reported_like_a_skill_file(self) -> None:
        self.install()
        target = self.home / ".claude" / "skills" / "coding-standards-review" / "standards" / "cpp.md"
        rel = ".claude/skills/coding-standards-review/standards/cpp.md"
        recorded = self.state()["files"][rel]
        write(target, "edited\n")
        write(self.root / "standards" / "cpp.md", DOCS["cpp.md"] + "Changed upstream.\n")
        write(self.root / "standards" / "python.md", DOCS["python.md"] + "Changed upstream.\n")
        code, out = self.install()
        self.assertEqual(code, 1)
        self.assertEqual(target.read_bytes(), b"edited\n")
        self.assertIn("skipped (edited): " + str(target), out)
        self.assertIn("Changed upstream.", (target.parent / "python.md").read_text(encoding="utf-8"))
        self.assertEqual(self.state()["files"][rel], recorded)
        code, _ = self.install(force=True)
        self.assertEqual(code, 0)
        self.assertIn("Changed upstream.", target.read_text(encoding="utf-8"))

    def test_uninstall_removes_the_tool_and_standards(self) -> None:
        self.install()
        code, out = run(gda.uninstall, self.home)
        self.assertEqual(code, 0)
        for folder in (".claude", ".agents"):
            self.assertFalse((self.home / folder / "skills" / "coding-standards-review").exists())
        tool = self.home / ".claude" / "skills" / "coding-standards-review" / "standards_tool.py"
        self.assertIn("removed: " + str(tool), out)

    def test_upgrade_from_a_state_without_the_standards_writes_them(self) -> None:
        # An older version recorded no standards: its state and home lack them both.
        self.install()
        state = self.state()
        for rel in [k for k in state["files"] if "coding-standards-review" in k]:
            del state["files"][rel]
        (self.home / ".gda" / "state.json").write_text(json.dumps(state), encoding="utf-8")
        shutil.rmtree(str(self.home / ".claude" / "skills" / "coding-standards-review"))
        shutil.rmtree(str(self.home / ".agents" / "skills" / "coding-standards-review"))
        code, out = self.install()
        self.assertEqual(code, 0)
        self.assertIn("16 written", out)
        self.assertIn(".agents/skills/coding-standards-review/standards/manifest.json", self.state()["files"])
        self.assertTrue((self.home / ".claude" / "skills" / "coding-standards-review" / "standards_tool.py").is_file())

    def test_tool_installs_without_a_package_and_one_warning_names_it(self) -> None:
        import shutil
        shutil.rmtree(str(self.root / "standards"))
        code, out = self.install()
        self.assertEqual(code, 0)
        self.assertEqual(out.count("warning:"), 1)
        self.assertIn("warning: standards: package missing; no standards documents are installed", out)
        self.assertTrue((self.home / ".claude" / "skills" / "coding-standards-review" / "standards_tool.py").is_file())
        self.assertFalse((self.home / ".claude" / "skills" / "coding-standards-review" / "standards").exists())


if __name__ == "__main__":
    unittest.main()
