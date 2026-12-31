"""Tests of how this repository gives its own agents its rules.

GeniusDevAgent is the source of the shared rules. It keeps no generated copy of them: its
AGENTS.md sends every agent to the rule files before any work, and names each rule file.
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
        """AGENTS.md names every rule file, requires the rules before work, and holds no block.

        A managed block is a generated copy of the rules, and a copy goes stale. The one this
        repository carried was never refreshed after its file-editing rules were added, so those
        rules reached none of its agents.
        """
        agents = self.read("AGENTS.md")
        self.assertNotIn("gda:rules:", agents)
        self.assertRegex(agents, r"Before starting any task[^\n]*read `rules/core\.md`")
        for section in gda.RULE_SECTIONS:
            self.assertIn(f"`rules/{section}.md`", agents)

    def test_claude_code_reads_agents_md(self) -> None:
        """CLAUDE.md imports AGENTS.md, so Claude Code receives the same instruction."""
        self.assertIn("@AGENTS.md", self.read("CLAUDE.md"))


if __name__ == "__main__":
    unittest.main()
