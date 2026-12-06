import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

import gda


class GsdEvidenceTests(unittest.TestCase):
    def test_missing_valid_and_stale_evidence(self):
        self.check_review_evidence("quick/test", "REVIEW.md", "ARCHITECTURE-REVIEW.md")

    def test_phase_review_ignores_supporting_records_but_requires_freshness(self):
        self.check_review_evidence("phases/23.2-pos-capabilities", "23.2-REVIEW.md",
                                   "23.2-ARCHITECTURE-REVIEW.md")

    def test_native_prefixed_quick_review(self):
        self.check_review_evidence("quick/261206-abc-evidence", "261206-abc-REVIEW.md",
                                   "261206-abc-CONSISTENCY-REVIEW.md")

    def check_review_evidence(self, directory, final_name, stage_name):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=repo,
                                               stderr=subprocess.STDOUT).decode().strip()
            def commit(message):
                git("add", ".")
                git("commit", "-m", message)
                return git("rev-parse", "HEAD")
            git("init")
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.invalid")
            source = repo / "source.txt"
            source.write_text("base\n")
            base = commit("base")
            source.write_text("candidate\n")
            task = repo / ".planning" / directory
            task.mkdir(parents=True)
            (task / "PLAN.md").write_text("plan\n")
            (task / "SUMMARY.md").write_text("summary\n")
            supporting = task / stage_name
            supporting.write_text("Supporting evidence without final Codex frontmatter.\n")
            reviewed = commit("candidate")
            policy = "a" * 40
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                self.assertEqual(gda.gsd_evidence(repo, base, reviewed, policy), 1)
            self.assertIn("no committed GSD task review evidence", stderr.getvalue())
            record = task / final_name
            record.write_text("---\nreviewer: codex/test\ngate_verdict: APPROVED\n"
                              "reviewed_revision: " + reviewed + "\nreviewed_base: " + base +
                              "\npolicy_revision: " + policy + "\nreasoning_effort: medium\n"
                              "architecture_memory: body\narchitecture_review: body\n"
                              "consistency_review: body\ninvocation_evidence: body\n---\n"
                              "Synthetic fixture; not actual review evidence.\n")
            head = commit("review")
            self.assertEqual(gda.gsd_evidence(repo, base, head, policy), 0)
            self.assertEqual(gda.gsd_evidence(repo, base, head, "b" * 40), 1)
            supporting.write_text("Supporting evidence changed after approval.\n")
            stale_support = commit("edit supporting review")
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                self.assertEqual(gda.gsd_evidence(repo, base, stale_support, policy), 1)
            self.assertIn("reviewed content changed after approval", stderr.getvalue())
            git("reset", "--hard", head)
            source.write_text("changed after review\n")
            head = commit("stale")
            self.assertEqual(gda.gsd_evidence(repo, base, head, policy), 1)
