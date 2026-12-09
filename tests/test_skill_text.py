import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gda  # noqa: E402

SKILLS = gda.ROOT / "skills"
PLAYBOOK = SKILLS / "architecture-review" / "references" / "gsd-review-playbook.md"
REVIEW_FILES = [
    SKILLS / "architecture-review" / "SKILL.md",
    SKILLS / "gsd-consistency-review" / "SKILL.md",
    SKILLS / "architecture-memory" / "SKILL.md",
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

    def test_convergence_rules_in_review_skills(self):
        for path in REVIEW_FILES:
            with self.subTest(path=str(path.relative_to(gda.ROOT))):
                text = self.read(path).lower()
                self.assertIn("optional improvements never block", text)
                self.assertIn("two failed correction rounds", text)
                self.assertIn("compare by git hash", text)

    def test_review_skills_reference_the_canonical_playbook(self):
        for path in REVIEW_FILES + [SKILLS / "codex-review" / "SKILL.md"]:
            if path == PLAYBOOK:
                continue
            with self.subTest(path=str(path.relative_to(gda.ROOT))):
                self.assertIn("gsd-review-playbook.md", self.read(path))

    def test_playbook_owns_the_full_rule_set(self):
        text = self.read(PLAYBOOK)
        for phrase in ("One independent review per required gate",
                       "same reviewer call when the stage allows",
                       "Never reopen a resolved finding without new evidence",
                       "advance to the next native GSD step automatically"):
            self.assertIn(phrase, text)

    def test_rules_block_carries_workflow_cost(self):
        text = self.read(gda.ROOT / "rules" / "core.md")
        for phrase in ("## Workflow cost", "compare by git hash",
                       "Optional improvements never block",
                       "ruling documents, addenda or disposition ledgers"):
            self.assertIn(phrase, text)
