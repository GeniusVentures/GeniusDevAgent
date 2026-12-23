import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gda  # noqa: E402

SKILLS = gda.ROOT / "skills"
PLAYBOOK = SKILLS / "architecture-review" / "references" / "gsd-review-playbook.md"
CONVERGENCE_HOME = gda.ROOT / "rules" / "core.md"
HANDBOOK_PAGES = [
    "https://docs.gnus.ai/technical-information/software-engineering-handbook/c%2B%2B-coding-standards/",
    "https://docs.gnus.ai/technical-information/software-engineering-handbook/dart-coding-standards/",
    "https://docs.gnus.ai/technical-information/software-engineering-handbook/python-coding-standards/",
    "https://docs.gnus.ai/technical-information/software-engineering-handbook/typescript-coding-standards/",
]
POINTER_SKILLS = [
    SKILLS / "architecture-review" / "SKILL.md",
    SKILLS / "gsd-consistency-review" / "SKILL.md",
    SKILLS / "architecture-memory" / "SKILL.md",
    SKILLS / "codex-review" / "SKILL.md",
    SKILLS / "coding-standards-review" / "SKILL.md",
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
        # Absent key vs failed lookup must stay distinct; resolution must be
        # base-revision-bound, never a working-directory lookup.
        self.assertIn("never from a working-directory config lookup", text)
        self.assertIn("only when the key is confirmed absent at that revision", text)
        # Blocked-gate scope and one-run exception binding.
        self.assertIn("at earlier integration gates, block the affected successors", text)
        self.assertIn("bind any exception to the exact revision, stage and gate", text)

    def test_coding_standards_pass_is_registered_routed_and_recorded(self) -> None:
        """The pass is registered for the reviewer, routed through the engine and recorded."""
        self.assertIn("coding-standards-review", gda.GSD_SKILLS["gsd-code-reviewer"])
        codex = self.read(SKILLS / "codex-review" / "SKILL.md")
        self.assertIn("coding-standards-review", codex)
        self.assertIn("`coding_standards`", codex)
        # A result without the pass section is not a review, and both skills name
        # the section under the heading the evidence gate requires.
        self.assertIn("without the `## Coding standards pass` section (a refusal, a truncated response "
                      "or a result with no coding-standards pass is not a review)", codex)
        text = self.read(SKILLS / "coding-standards-review" / "SKILL.md")
        self.assertEqual(gda.CODING_STANDARDS_PASS_HEADING, "## coding standards pass")
        # Every place that names the section, and the split the records promise.
        self.assertIn("a required `## Coding standards pass` section", codex)
        self.assertIn("Keep the validated `## Coding standards pass` section", codex)
        self.assertIn("no covered-language source", codex)
        self.assertIn("eight drawn from", text)
        self.assertIn("plus the dead-code check", self.read(CONVERGENCE_HOME))
        for skill_text in (codex, text):
            self.assertIn(gda.CODING_STANDARDS_PASS_HEADING, skill_text.lower())
        for url in HANDBOOK_PAGES:
            self.assertIn(url, text)
        self.assertIn("never `Info`", text)
        self.assertIn("not a style preference", text)

    def test_effective_skill_verification_is_fail_closed(self):
        text = self.read(SKILLS / "architecture-review" / "SKILL.md")
        # gda.py's checks are stated precisely, and the loaded-skill gap is
        # closed by trusted verification, not dropped.
        self.assertIn("do not verify the effective resolution or content of the loaded skills",
                      text.lower())
        self.assertIn("return REVIEW INCOMPLETE when that verification is unavailable", text)

    def test_convergence_rules_have_one_home(self):
        home = self.read(CONVERGENCE_HOME)
        for phrase in ("One independent review per required gate",
                       "Never reopen a resolved finding without new evidence",
                       "no new full review",
                       "two external review attempts per native gate",
                       "twelve per native task",
                       "no splitting or renaming tasks",
                       "advance to the next native GSD step automatically",
                       "ruling documents, addenda or disposition ledgers"):
            self.assertIn(phrase, home)
        for path in POINTER_SKILLS:
            with self.subTest(path=str(path.relative_to(gda.ROOT))):
                text = self.read(path)
                self.assertIn("Workflow cost", text)
                self.assertIn("rules/core.md", text)
                # No skill or the playbook keeps a second copy, not even a
                # summarized restatement of the directives.
                for phrase in ("never reopen a resolved finding without new evidence",
                               "one independent review per required gate",
                               "evidence reuse compared by git hash",
                               "compare by git hash",
                               "re-review only the corrected findings",
                               "re-review only the changed component",
                               "targeted re-review",
                               "stop-and-diagnose after two failed correction rounds",
                               "native records only",
                               "automatic advance"):
                    self.assertNotIn(phrase, text.lower())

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
