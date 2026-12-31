"""Tests of the shared review text: what the skills, rules and docs must say and not restate."""

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gda  # noqa: E402

SKILLS = gda.ROOT / "skills"
PLAYBOOK = SKILLS / "architecture-review" / "references" / "gsd-review-playbook.md"
CONVERGENCE_HOME = gda.ROOT / "rules" / "core.md"
# The files install writes beside the coding-standards-review skill, under standards/.
INSTALLED_STANDARDS_FILES = [
    "coding-standards.md",
    "cpp.md",
    "dart.md",
    "python.md",
    "typescript.md",
    "review-checklist.md",
    "cleanup.md",
    "autonomy.md",
    "manifest.json",
]
# The top-level keys of the evidence block the PR gate validates, read from the gate. The gate
# checks `cleanup` as an object in its own helper, so that one key is named here.
EVIDENCE_BLOCK_KEYS = gda.EVIDENCE_TEXT_KEYS + gda.EVIDENCE_LIST_KEYS + ("cleanup",)
RULE_ID = re.compile(r"[A-Z][A-Z0-9]*-[0-9]{3}")
POINTER_SKILLS = [
    SKILLS / "architecture-review" / "SKILL.md",
    SKILLS / "gsd-consistency-review" / "SKILL.md",
    SKILLS / "architecture-memory" / "SKILL.md",
    SKILLS / "codex-review" / "SKILL.md",
    SKILLS / "coding-standards-review" / "SKILL.md",
    PLAYBOOK,
]


class SkillTextTests(unittest.TestCase):
    """Skills and rules name the standards, the pass and Workflow cost once, and restate nothing."""

    def read(self, path: Path) -> str:
        """Read a text file as UTF-8."""
        return path.read_text(encoding="utf-8")

    def test_codex_review_effort_and_failure_policy(self) -> None:
        """The codex-review skill sets routine effort to low and keeps going past a dead engine.

        It never self-reviews, and binds an exception to the owner's recorded decision and revision.
        """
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
        self.assertIn(
            "without the `## Coding standards pass` section (a refusal, a truncated response "
            "or a result with no coding-standards pass is not a review)",
            codex,
        )
        text = self.read(SKILLS / "coding-standards-review" / "SKILL.md")
        self.assertEqual(gda.CODING_STANDARDS_PASS_HEADING, "## coding standards pass")
        # Every place that names the section, and the rules block that makes the pass mandatory.
        self.assertIn("a required `## Coding standards pass` section", codex)
        self.assertIn("Keep the validated `## Coding standards pass` section", codex)
        self.assertIn("no covered-language source", codex)
        self.assertIn("confirms the full-file cleanup below", self.read(CONVERGENCE_HOME))
        for skill_text in (codex, text):
            self.assertIn(gda.CODING_STANDARDS_PASS_HEADING, skill_text.lower())
        # The skill carries no rule text: it loads the installed standards through the
        # tool and names the nine installed files, not the handbook pages.
        self.assertIn("standards_tool.py resolve", text)
        for name in INSTALLED_STANDARDS_FILES:
            self.assertIn(name, text)
        self.assertNotIn("https://docs.gnus.ai", text)
        self.assertIn("never `Info`", text)
        self.assertIn("not a style preference", text)

    def test_coding_standards_skill_records_the_evidence_block(self) -> None:
        """The skill is the one place the evidence block's shape is written."""
        text = self.read(SKILLS / "coding-standards-review" / "SKILL.md")
        example = json.loads(text.split("```json", 1)[1].split("```", 1)[0])
        for key in EVIDENCE_BLOCK_KEYS:
            self.assertIn(key, example)
        # The example names languages in the gate's own vocabulary. Its version is a
        # placeholder on purpose: the gate accepts only the approved package's version,
        # so a verbatim copy of the example can never satisfy it.
        for language in example["languages"]:
            self.assertIn(language, ("cpp", "dart", "python", "typescript"))
        manifest = json.loads(
            (gda.ROOT / "standards" / "manifest.json").read_text(encoding="utf-8")
        )
        self.assertNotEqual(example["standards_version"], manifest["version"])
        # A finding carries its origin, and the two origins and three dispositions are named.
        for token in (
            "origin",
            "introduced",
            "existing",
            "fixed",
            "accepted",
            "open",
            "warning",
            "critical",
            "not_applicable",
            "generated_only",
        ):
            self.assertIn(f"`{token}`", text)
        self.assertIn("REV-029", text)
        # Every check of the example carries what the gate demands of a tool run, and no more.
        check_keys = set(gda.CHECK_TEXT_KEYS + gda.CHECK_RUN_KEYS + ("files",))
        for check in example["automated_checks"]:
            self.assertEqual(set(check), check_keys)
        # The example is a placeholder in its version only. With the approved package's version
        # the gate accepts it for a change that touches gda.py alone, so the shape the skill
        # shows is the shape the gate validates; as written, the placeholder is refused.
        rule_ids, rule_exceptions = gda.read_package_rules()
        filled = dict(example, standards_version=manifest["version"])
        self.assertIsNone(
            gda.describe_evidence_problem(
                filled, manifest["version"], rule_ids, rule_exceptions, {"gda.py"}, {}
            )
        )
        self.assertIsNotNone(
            gda.describe_evidence_problem(
                example, manifest["version"], rule_ids, rule_exceptions, {"gda.py"}, {}
            )
        )

    def test_the_engine_prompt_carries_the_standards_and_the_evidence(self) -> None:
        """Registration alone is not enforcement: the prompt contract names every input."""
        codex = self.read(SKILLS / "codex-review" / "SKILL.md")
        step = codex.split("3. Before each external invocation", 1)[1].split("\n4. ", 1)[0]
        for required in (
            "standards references and the rule IDs for the languages in the diff",
            "changed-file inventory",
            "full-file cleanup requirement",
            "formatter and static-analysis evidence",
            "manual review requirements",
            "approved exceptions",
            "required `## Coding standards pass` section",
        ):
            self.assertIn(required, step)
        # Every GSD agent that plans, checks, builds, verifies or reviews loads the skill.
        for agent in (
            "gsd-planner",
            "gsd-plan-checker",
            "gsd-executor",
            "gsd-verifier",
            "gsd-code-reviewer",
        ):
            self.assertIn("coding-standards-review", gda.GSD_SKILLS[agent])

    def test_mandatory_standards_findings_stay_reportable(self) -> None:
        """No shared review text drops a mandatory standards violation as a nit."""
        for path in sorted(SKILLS.rglob("*.md")):
            with self.subTest(path=str(path.relative_to(gda.ROOT))):
                text = self.read(path).lower()
                self.assertNotIn("omit trivial style nits", text)
                self.assertNotIn("omit cosmetic nits", text)
        review = self.read(SKILLS / "architecture-review" / "SKILL.md")
        self.assertIn(
            "A violation of a mandatory rule of the installed engineering standards, "
            "and incomplete full-file cleanup, is never Info",
            review,
        )
        # Full-file cleanup of a modified file stays reportable, as cleanup and not as churn.
        self.assertIn(
            "the full-file cleanup policy, the `CLEAN` rules, requires the whole file "
            "to be brought into compliance",
            review,
        )
        self.assertIn(
            "Cleanup that an applicable mandatory standard requires of a modified file is not "
            "cosmetic churn.",
            review,
        )
        self.assertIn(
            "Omit subjective preferences, never a violation of a mandatory rule of the installed "
            "engineering standards or incomplete full-file cleanup.",
            self.read(PLAYBOOK),
        )

    def test_cleanup_and_autonomy_rules_reach_the_agent(self) -> None:
        """The rules the owner named for implementation and autonomy are where agents read them.

        The cleanup policy states the formatting of a whole file, static analysis and the
        separation of mechanical from functional changes. The autonomy policy states every
        routine decision and the escalation list. The managed rules block, which every agent
        reads at every stage, points at both.
        """
        standards = gda.ROOT / "standards"
        cleanup = self.read(standards / "cleanup.md")
        autonomy = self.read(standards / "autonomy.md")
        for rule in ("CLEAN-003", "CLEAN-010", "CLEAN-032"):
            with self.subTest(rule=rule):
                self.assertIsNotNone(re.search(rf"^### {rule} · \S", cleanup, re.M))
        for number in range(2, 19):
            with self.subTest(rule=f"AUTO-{number:03d}"):
                self.assertIsNotNone(re.search(rf"^### AUTO-{number:03d} · \S", autonomy, re.M))
        core = self.read(CONVERGENCE_HOME)
        section = core.split("## Engineering standards", 1)[1].split("## Workflow cost", 1)[0]
        for sentence in (
            "review and bring the whole file into compliance with the applicable standards",
            "not only the changed lines",
            "Apply the project's approved formatter and static analysis before requesting review",
            "a check that did not run is never shown as passed",
            "Resolve routine engineering decisions without asking, "
            "escalate only as the `AUTO` rules",
        ):
            with self.subTest(sentence=sentence):
                self.assertIn(sentence, section)

    def test_every_rule_id_outside_the_package_names_a_rule(self) -> None:
        """Skills, rules, README and docs name rule IDs; each names a rule that exists."""
        known = set()
        for document in sorted((gda.ROOT / "standards").glob("*.md")):
            known.update(
                RULE_ID.findall(
                    "\n".join(
                        line for line in self.read(document).splitlines() if line.startswith("### ")
                    )
                )
            )
        self.assertTrue(known)
        # A token is a rule ID only in a namespace the package defines: SHA-256 and the
        # standup examples' STU-202 and COR-202 are not rules.
        namespaces = {rule.split("-")[0] for rule in known}
        targets = [gda.ROOT / "README.md"]
        for folder in ("skills", "rules", "docs"):
            targets.extend(sorted((gda.ROOT / folder).rglob("*.md")))
        this_file = Path(__file__).resolve()
        for path in targets:
            if path.resolve() == this_file:
                continue
            for number, line in enumerate(self.read(path).splitlines(), 1):
                for token in RULE_ID.findall(line):
                    if token.split("-")[0] not in namespaces:
                        continue
                    with self.subTest(
                        path=str(path.relative_to(gda.ROOT)), line=number, token=token
                    ):
                        self.assertIn(token, known)

    def test_managed_rules_reference_the_standards_without_restating_them(self) -> None:
        """The rules block points to the installed standards; it carries no rule text."""
        core = self.read(CONVERGENCE_HOME)
        for phrase in (
            "## Engineering standards",
            "standards_tool.py resolve",
            "standards-exceptions.json",
        ):
            self.assertIn(phrase, core)
        # The section sits between File editing and Workflow cost, which stays the one home.
        self.assertLess(core.index("## File editing"), core.index("## Engineering standards"))
        self.assertLess(core.index("## Engineering standards"), core.index("## Workflow cost"))
        cpp = self.read(gda.ROOT / "rules" / "cpp.md")
        self.assertEqual(len(re.findall(r"^### [1-9]\. .* \(ARCH-00[1-9]\)$", cpp, re.M)), 9)
        self.assertNotIn("Use `nullptr` for null pointers.", cpp)
        self.assertIn("the `CPP` rules in `standards/cpp.md`", cpp)

    def test_effective_skill_verification_is_fail_closed(self) -> None:
        """The architecture-review skill states gda.py's checks precisely.

        It returns REVIEW INCOMPLETE when loaded-skill verification is unavailable.
        """
        text = self.read(SKILLS / "architecture-review" / "SKILL.md")
        # gda.py's checks are stated precisely, and the loaded-skill gap is
        # closed by trusted verification, not dropped.
        self.assertIn(
            "do not verify the effective resolution or content of the loaded skills", text.lower()
        )
        self.assertIn("return REVIEW INCOMPLETE when that verification is unavailable", text)

    def test_convergence_rules_have_one_home(self) -> None:
        """Every skill points to rules/core.md for the cost directives and restates none of them."""
        home = self.read(CONVERGENCE_HOME)
        for phrase in (
            "One independent review per required gate",
            "Never reopen a resolved finding without new evidence",
            "no new full review",
            "two external review attempts per native gate",
            "twelve per native task",
            "no splitting or renaming tasks",
            "advance to the next native GSD step automatically",
            "ruling documents, addenda or disposition ledgers",
        ):
            self.assertIn(phrase, home)
        for path in POINTER_SKILLS:
            with self.subTest(path=str(path.relative_to(gda.ROOT))):
                text = self.read(path)
                self.assertIn("Workflow cost", text)
                self.assertIn("rules/core.md", text)
                # No skill or the playbook keeps a second copy, not even a
                # summarized restatement of the directives.
                for phrase in (
                    "never reopen a resolved finding without new evidence",
                    "one independent review per required gate",
                    "evidence reuse compared by git hash",
                    "compare by git hash",
                    "re-review only the corrected findings",
                    "re-review only the changed component",
                    "targeted re-review",
                    "stop-and-diagnose after two failed correction rounds",
                    "native records only",
                    "automatic advance",
                ):
                    self.assertNotIn(phrase, text.lower())

    def test_architecture_review_references_the_playbook_on_demand(self) -> None:
        """architecture-review names the playbook as an on-demand reference, not a default load.

        No other skill says to also read it.
        """
        text = self.read(SKILLS / "architecture-review" / "SKILL.md")
        self.assertIn("gsd-review-playbook.md", text)
        # The playbook must not be a default load.
        self.assertIn("on-demand reference, not part of the default load", text)
        for path in POINTER_SKILLS:
            if path == PLAYBOOK:
                continue
            with self.subTest(path=str(path.relative_to(gda.ROOT))):
                self.assertNotIn("also read", self.read(path))

    def test_skills_do_not_demand_hash_checks(self) -> None:
        """No review skill tells agents to verify skill hashes; they say to run the rules check."""
        for path in (
            SKILLS / "architecture-review" / "SKILL.md",
            SKILLS / "gsd-consistency-review" / "SKILL.md",
            PLAYBOOK,
        ):
            with self.subTest(path=str(path.relative_to(gda.ROOT))):
                text = self.read(path)
                # Agents must not be told to verify skill revisions/hashes themselves.
                self.assertNotIn("Verify the actual loaded skill path", text)
                self.assertNotIn("revision and hashes of this skill", text)
                self.assertIn("Do not compute", text)
                self.assertIn("rules check", text)

    def test_rules_block_carries_workflow_cost(self) -> None:
        """The rules block carries Workflow cost: compare by hash, and options never block."""
        text = self.read(CONVERGENCE_HOME)
        for phrase in (
            "## Workflow cost",
            "compare by git hash",
            "Optional improvements never block",
            "ruling documents, addenda or disposition ledgers",
        ):
            self.assertIn(phrase, text)
