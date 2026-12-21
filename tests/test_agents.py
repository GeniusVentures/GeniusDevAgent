import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gdalib import agents, install  # noqa: E402
from test_check import make_tree, write  # noqa: E402
from test_install import run  # noqa: E402

BODY = "Use '''x''' and \"\"\"y\"\"\" and \\d+ here.\nSecond line\twith tab.\n"
SOURCE = "---\nname: rev\ndescription: Reviews code.\nmodel: opus\ntools: Read, Grep\n---\n" + BODY


class AgentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.root = base / "clone"
        self.home = base / "home"
        self.home.mkdir()
        self.env = {}
        make_tree(self.root)
        write(self.root / "agents" / "rev.md", SOURCE)

    def install(self, env=None):
        return run(install.install, self.root, self.home, False, self.env if env is None else env, False)

    def state(self):
        return json.loads((self.home / ".gda" / "state.json").read_text(encoding="utf-8"))

    def test_claude_agent_is_verbatim(self) -> None:
        write(self.root / "agents" / "rev.md", SOURCE.replace("\n", "\r\n"))
        self.install()
        data = (self.home / ".claude" / "agents" / "rev.md").read_bytes()
        self.assertEqual(data, SOURCE.encode("utf-8"))

    def test_codex_toml_round_trips(self) -> None:
        self.install()
        text = (self.home / ".codex" / "agents" / "rev.toml").read_text(encoding="utf-8")
        self.assertNotIn("model", text)
        self.assertNotIn("tools", text)
        try:
            import tomllib
        except ImportError:
            expected = ('name = "rev"\ndescription = "Reviews code."\n'
                        'developer_instructions = "Use \'\'\'x\'\'\' and \\"\\"\\"y\\"\\"\\" and \\\\d+ here.'
                        '\\nSecond line\\twith tab.\\n"\n')
            self.assertEqual(text, expected)
            return
        data = tomllib.loads(text)
        self.assertEqual(sorted(data), ["description", "developer_instructions", "name"])
        self.assertEqual(data["developer_instructions"], BODY)
        self.assertEqual(data["name"], "rev")

    def test_codex_home_honored(self) -> None:
        custom = self.home / "elsewhere" / "codex"
        code, _ = self.install({"CODEX_HOME": str(custom)})
        self.assertEqual(code, 0)
        self.assertTrue((custom / "agents" / "rev.toml").is_file())
        self.assertFalse((self.home / ".codex" / "agents" / "rev.toml").exists())
        self.assertIn("elsewhere/codex/agents/rev.toml", self.state()["files"])

    def test_codex_home_outside_home_is_skipped_with_warning(self) -> None:
        outside = Path(self.tmp.name) / "outside"
        code, out = self.install({"CODEX_HOME": str(outside)})
        self.assertEqual(code, 0)
        self.assertIn("warning: CODEX_HOME is outside the home folder; Codex agents not installed", out)
        self.assertFalse(outside.exists())
        self.assertTrue((self.home / ".claude" / "agents" / "rev.md").is_file())
        self.assertTrue((self.home / ".copilot" / "agents" / "rev.agent.md").is_file())

    def test_custom_codex_agents_dir_kept_when_empty(self) -> None:
        custom = self.home / "elsewhere" / "codex"
        self.install({"CODEX_HOME": str(custom)})
        code, _ = run(install.uninstall, self.home)
        self.assertEqual(code, 0)
        self.assertFalse((custom / "agents" / "rev.toml").exists())
        self.assertTrue((custom / "agents").is_dir())

    def test_old_state_without_codex_home_still_works(self) -> None:
        self.install()
        state = self.state()
        state.pop("codex_home", None)
        (self.home / ".gda" / "state.json").write_text(json.dumps(state), encoding="utf-8")
        code, _ = run(install.uninstall, self.home)
        self.assertEqual(code, 0)
        self.assertTrue((self.home / ".codex" / "agents").is_dir())

    def test_copilot_agent_has_name_description_body_only(self) -> None:
        self.install()
        text = (self.home / ".copilot" / "agents" / "rev.agent.md").read_text(encoding="utf-8")
        self.assertEqual(text, "---\nname: rev\ndescription: Reviews code.\n---\n" + BODY)

    def test_copilot_quotes_awkward_description(self) -> None:
        text = agents.render_copilot_agent({"name": "a", "description": "Reviews: code"}, "B\n")
        self.assertEqual(text, '---\nname: a\ndescription: "Reviews: code"\n---\nB\n')

    def test_agents_tracked_and_uninstalled(self) -> None:
        self.install()
        files = self.state()["files"]
        for rel in (".claude/agents/rev.md", ".codex/agents/rev.toml", ".copilot/agents/rev.agent.md"):
            self.assertIn(rel, files)
        code, _ = run(install.uninstall, self.home)
        self.assertEqual(code, 0)
        for rel in (".claude/agents/rev.md", ".codex/agents/rev.toml", ".copilot/agents/rev.agent.md"):
            self.assertFalse((self.home / rel).exists())
        for folder in (".claude/agents", ".codex/agents", ".copilot/agents"):
            self.assertTrue((self.home / folder).is_dir())

    def test_retired_agent_removed(self) -> None:
        self.install()
        (self.root / "agents" / "rev.md").unlink()
        code, _ = self.install()
        self.assertEqual(code, 0)
        self.assertFalse((self.home / ".claude" / "agents" / "rev.md").exists())
        self.assertFalse(any(k.endswith("rev.toml") for k in self.state()["files"]))


if __name__ == "__main__":
    unittest.main()
