import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gda  # noqa: E402

SKILLS = gda.ROOT / "skills"
PLAYBOOK = SKILLS / "architecture-review" / "references" / "gsd-review-playbook.md"
CONVERGENCE_HOME = gda.ROOT / "rules" / "core.md"
POINTER_SKILLS = [
    SKILLS / "architecture-review" / "SKILL.md",
    SKILLS / "gsd-consistency-review" / "SKILL.md",
    SKILLS / "architecture-memory" / "SKILL.md",
    SKILLS / "codex-review" / "SKILL.md",
    PLAYBOOK,
]


class SkillTextTests(unittest.TestCase):
    def read(self, path):
        return path.read_text(encoding="utf-8")

    def test_codex_review_effort_and_failure_policy(self):
        text = self.read(SKILLS / "codex-review" / "SKILL.md")
        self.assertIn("Routine effort is `low`", text)
        # A dead engine must not stop other work.
        self.assertIn("keep going with implementation, tests and unrelated tasks", text)
        self.assertIn("Never self-review as fallback", text)
        self.assertIn("explicit owner decision recorded in the review", text)

    def test_convergence_rules_have_one_home(self):
        home = self.read(CONVERGENCE_HOME)
        for phrase in ("One independent review per required gate",
                       "Never reopen a resolved finding without new evidence",
                       "no new full review",
                       "advance to the next native GSD step automatically",
                       "ruling documents, addenda or disposition ledgers"):
            self.assertIn(phrase, home)
        for path in POINTER_SKILLS:
            with self.subTest(path=str(path.relative_to(gda.ROOT))):
                text = self.read(path)
                self.assertIn("Workflow cost", text)
                self.assertIn("rules/core.md", text)
                # No skill or the playbook keeps a second full copy.
                self.assertNotIn("never reopen a resolved finding without new evidence",
                                 text.lower())

    def test_architecture_review_references_the_playbook_on_demand(self):
        text = self.read(SKILLS / "architecture-review" / "SKILL.md")
        self.assertIn("gsd-review-playbook.md", text)
        # The playbook must not be a default load.
        self.assertIn("on-demand reference, not part of the default load", text)
        for path in POINTER_SKILLS:
            if path == PLAYBOOK:
                continue
            with self.subTest(path=str(path.relative_to(gda.ROOT))):
                self.assertNotIn("also read", self.read(path))

    def test_skills_do_not_demand_hash_checks(self):
        for path in (SKILLS / "architecture-review" / "SKILL.md",
                     SKILLS / "gsd-consistency-review" / "SKILL.md",
                     PLAYBOOK):
            with self.subTest(path=str(path.relative_to(gda.ROOT))):
                text = self.read(path)
                # Agents must not be told to verify skill revisions/hashes themselves.
                self.assertNotIn("Verify the actual loaded skill path", text)
                self.assertNotIn("revision and hashes of this skill", text)
                self.assertIn("Do not compute", text)
                self.assertIn("rules check", text)

    def test_rules_block_carries_workflow_cost(self):
        text = self.read(CONVERGENCE_HOME)
        for phrase in ("## Workflow cost", "compare by git hash",
                       "Optional improvements never block",
                       "ruling documents, addenda or disposition ledgers"):
            self.assertIn(phrase, text)
