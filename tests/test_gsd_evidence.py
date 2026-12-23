import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from typing import Optional

import gda

POLICY = "a" * 40
FINAL_CASES = [
    ("quick/test", "REVIEW.md", "ARCHITECTURE-REVIEW.md"),
    ("phases/23.2-pos-capabilities", "23.2-REVIEW.md", "23.2-ARCHITECTURE-REVIEW.md"),
    ("quick/261206-abc-evidence", "261206-abc-REVIEW.md", "261206-abc-CONSISTENCY-REVIEW.md"),
]


class GsdEvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo,
                                       stderr=subprocess.STDOUT).decode().strip()

    def commit(self, message):
        self.git("add", ".")
        self.git("commit", "-m", message)
        return self.git("rev-parse", "HEAD")

    def make_repo(self, directory, base_reviewers, stage_name, head_reviewers=None, raw=None):
        self.git("init")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        config = self.repo / ".planning" / "config.json"
        config.parent.mkdir(parents=True, exist_ok=True)
        config.write_text(raw if raw is not None
                          else json.dumps({"review": {"default_reviewers": base_reviewers}}))
        (self.repo / "source.txt").write_text("base\n")
        base = self.commit("base")
        if head_reviewers is not None:
            config.write_text(json.dumps({"review": {"default_reviewers": head_reviewers}}))
        (self.repo / "source.txt").write_text("candidate\n")
        self.task = self.repo / ".planning" / directory
        self.task.mkdir(parents=True)
        (self.task / "PLAN.md").write_text("plan\n")
        (self.task / "SUMMARY.md").write_text("summary\n")
        (self.task / stage_name).write_text("Supporting evidence without final review frontmatter.\n")
        return base, self.commit("candidate")

    def write_record(self, name: str, reviewed: str, base: str, reviewer: str = "codex/test",
                     implementer: Optional[str] = "claude/main",
                     coding_standards: Optional[str] = "body",
                     pass_text: Optional[str] = "Synthetic pass section.\n") -> None:
        """Write a final review record whose frontmatter carries every PR-gate field."""
        meta = ["reviewer: " + reviewer]
        if implementer is not None:
            meta.append("implementer: " + implementer)
        meta += ["gate_verdict: APPROVED",
                 "reviewed_revision: " + reviewed,
                 "reviewed_base: " + base,
                 "policy_revision: " + POLICY,
                 "reasoning_effort: medium",
                 "architecture_memory: body", "architecture_review: body",
                 "consistency_review: body", "invocation_evidence: body"]
        if coding_standards is not None:
            meta.append("coding_standards: " + coding_standards)
        body = "Synthetic fixture; not actual review evidence.\n"
        if pass_text is not None:
            body += "\n## Coding standards pass\n\n" + pass_text
        (self.task / name).write_text("---\n" + "\n".join(meta) + "\n---\n" + body)

    def evidence(self, base, head, policy=POLICY):
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = gda.gsd_evidence(self.repo, base, head, policy)
        return code, stderr.getvalue()

    def test_final_record_names_pass(self):
        for directory, final_name, stage_name in FINAL_CASES:
            with self.subTest(directory=directory):
                base, reviewed = self.make_repo(directory, ["codex"], stage_name)
                self.write_record(final_name, reviewed, base)
                head = self.commit("review")
                self.assertEqual(self.evidence(base, head)[0], 0)
                code, err = self.evidence(base, head, "b" * 40)
                self.assertEqual(code, 1)
                self.assertIn("stale base or policy", err)

    def test_fallback_engine_listed_in_base_config_passes(self):
        base, reviewed = self.make_repo("quick/test", ["codex", "gemini"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="gemini/flash")
        head = self.commit("review")
        self.assertEqual(self.evidence(base, head)[0], 0)

    def test_engine_only_listed_in_head_config_fails(self):
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md",
                                        head_reviewers=["codex", "gemini"])
        self.write_record("REVIEW.md", reviewed, base, reviewer="gemini/flash")
        head = self.commit("review")
        code, err = self.evidence(base, head)
        self.assertEqual(code, 1)
        self.assertIn("not in base review.default_reviewers", err)

    def test_arbitrary_engine_fails(self):
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="qwen/2.5")
        head = self.commit("review")
        code, err = self.evidence(base, head)
        self.assertEqual(code, 1)
        self.assertIn("not in base review.default_reviewers", err)

    def test_reviewer_equals_implementer_engine_fails(self):
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="codex/x", implementer="codex/y")
        head = self.commit("review")
        code, err = self.evidence(base, head)
        self.assertEqual(code, 1)
        self.assertIn("equals implementer engine", err)

    def test_missing_implementer_fails(self):
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, implementer=None)
        head = self.commit("review")
        code, err = self.evidence(base, head)
        self.assertEqual(code, 1)
        self.assertIn("implementer", err)

    def test_missing_coding_standards_evidence_fails(self) -> None:
        """A record without the coding_standards reference is not a passing review."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, coding_standards=None)
        head = self.commit("review")
        code, err = self.evidence(base, head)
        self.assertEqual(code, 1)
        self.assertIn("missing coding_standards evidence reference", err)

    def test_coding_standards_reference_without_pass_section_fails(self) -> None:
        """A coding_standards reference whose body has no pass section does not pass."""
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, pass_text=None)
        head = self.commit("review")
        code, err = self.evidence(base, head)
        self.assertEqual(code, 1)
        self.assertIn("missing coding standards pass section", err)

    def test_malformed_reviewer_field_fails(self):
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="codex")
        head = self.commit("review")
        code, err = self.evidence(base, head)
        self.assertEqual(code, 1)
        self.assertIn("reviewer must be", err)

    def test_padded_implementer_engine_still_counts_as_self_review(self):
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="codex/x", implementer="codex /y")
        head = self.commit("review")
        code, err = self.evidence(base, head)
        self.assertEqual(code, 1)
        self.assertIn("equals implementer engine", err)

    def test_malformed_base_default_reviewers_fails_closed(self):
        # A dict (or null/string) at the base revision is malformed configuration,
        # reported distinctly from an unlisted reviewer, and authorizes nothing.
        base, reviewed = self.make_repo("quick/test", {"gemini": False}, "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="gemini/x")
        head = self.commit("review")
        code, err = self.evidence(base, head)
        self.assertEqual(code, 1)
        self.assertIn("malformed base reviewer configuration", err)

    def test_duplicate_base_reviewer_key_fails(self):
        # Plain json.loads would keep the last duplicate key and authorize it.
        raw = ('{"review": {"default_reviewers": ["codex"], '
               '"default_reviewers": ["gemini"]}}')
        base, reviewed = self.make_repo("quick/test", None, "ARCHITECTURE-REVIEW.md", raw=raw)
        self.write_record("REVIEW.md", reviewed, base, reviewer="gemini/x")
        head = self.commit("review")
        code, err = self.evidence(base, head)
        self.assertEqual(code, 1)
        self.assertIn("malformed base reviewer configuration", err)
        self.assertNotIn("not in base review.default_reviewers", err)

    def test_null_member_in_base_reviewers_fails(self):
        # A malformed member must invalidate the whole list, not be filtered
        # out while the valid strings still authorize.
        base, reviewed = self.make_repo("quick/test", ["codex", None], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base, reviewer="codex/x")
        head = self.commit("review")
        code, err = self.evidence(base, head)
        self.assertEqual(code, 1)
        self.assertIn("malformed base reviewer configuration", err)
        self.assertNotIn("not in base review.default_reviewers", err)

    def test_supporting_doc_edited_after_approval_fails(self):
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base)
        head = self.commit("review")
        self.assertEqual(self.evidence(base, head)[0], 0)
        (self.task / "ARCHITECTURE-REVIEW.md").write_text("Changed after approval.\n")
        stale = self.commit("edit supporting review")
        code, err = self.evidence(base, stale)
        self.assertEqual(code, 1)
        self.assertIn("reviewed content changed after approval", err)

    def test_source_edited_after_review_fails(self):
        base, reviewed = self.make_repo("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")
        self.write_record("REVIEW.md", reviewed, base)
        head = self.commit("review")
        self.assertEqual(self.evidence(base, head)[0], 0)
        (self.repo / "source.txt").write_text("changed after review\n")
        stale = self.commit("stale")
        self.assertEqual(self.evidence(base, stale)[0], 1)


class MarkdownSectionTests(unittest.TestCase):
    """The gate's heading check must accept a real section and reject look-alikes."""

    HEADING = gda.CODING_STANDARDS_PASS_HEADING
    REAL_SECTIONS = (
        "## Coding standards pass\n\nNo violations in the two Python files.\n",
        "## Coding standards pass (round 2)\n\nFindings below.\n",
        "## Coding standards pass  \n\n```text\nengine result\n```\n",
    )
    LOOK_ALIKES = (
        "```markdown\n## Coding standards pass\nquoted template\n```\n## Evidence\nrun\n",
        "  ## Coding standards pass\n  indented list item\n",
        "## Coding standards passed to owner\ncontent\n",
        "## Coding standards pass\n\n## Invocation evidence\ncontent\n",
        "## Coding standards pass\n",
        "",
    )

    def test_has_markdown_section_accepts_a_real_section(self) -> None:
        """An unindented heading with content passes, in any letter case."""
        for body in self.REAL_SECTIONS:
            with self.subTest(body=body):
                self.assertTrue(gda.has_markdown_section(body, self.HEADING))

    def test_has_markdown_section_rejects_look_alikes(self) -> None:
        """A quoted, indented, longer or empty heading is not a recorded pass."""
        for body in self.LOOK_ALIKES:
            with self.subTest(body=body):
                self.assertFalse(gda.has_markdown_section(body, self.HEADING))
