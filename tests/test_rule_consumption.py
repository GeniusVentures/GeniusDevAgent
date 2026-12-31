"""Tests of how this repository gives its own agents its rules.

GeniusDevAgent is the source of the shared rules. It keeps no generated copy of them. Its AGENTS.md
sends every agent to the rule files before any work and names each rule file, and its CLAUDE.md
loads the core rules into every Claude Code session as they are in the working tree.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gda  # noqa: E402


class RuleConsumptionTests(unittest.TestCase):
    """The instruction files of the source repository point at the rule files and copy nothing."""

    def read(self, name: str) -> str:
        """Return a file of this repository as text."""
        return (gda.ROOT / name).read_text(encoding="utf-8")

    def test_agents_md_requires_the_rules_before_any_work(self) -> None:
        """AGENTS.md requires the rules before work and after a context reset, and holds no block.

        A managed block is a generated copy of the rules, and a copy goes stale. The one this
        repository carried was never refreshed after its file-editing rules were added, so those
        rules reached none of its agents.

        Codex does not expand an import in AGENTS.md, so the instruction has to stand there
        itself and rely on none. It asks for the read in Claude Code too, where CLAUDE.md loads
        the file: in the sessions this was measured in, a session that had read the file followed
        a rule of it more often than one that had only been given it.
        """
        agents = self.read("AGENTS.md")
        self.assertNotIn("gda:rules:", agents)
        self.assertRegex(agents, r"Before starting any task[^\n]*read `rules/core\.md`")
        self.assertIn("Read them again when work resumes after a context reset", agents)
        self.assertIn("even where its text is already in your context", agents)
        for section in gda.RULE_SECTIONS:
            self.assertIn(f"`rules/{section}.md`", agents)

    def test_claude_code_loads_the_instructions_and_the_core_rules(self) -> None:
        """CLAUDE.md imports AGENTS.md and rules/core.md, so Claude Code receives both as they are.

        An agent that is only told to read the rules may read them late. A session that is given
        them needs no step of its own, and every agent it starts is given them too.

        The file is pinned whole. A line that names the rules and points somewhere else, a stale
        path or a backup suffix, would load nothing and read as an import to a substring.
        """
        self.assertEqual(self.read("CLAUDE.md"), "@AGENTS.md\n@rules/core.md\n")


if __name__ == "__main__":
    unittest.main()
