import subprocess
import tempfile
import unittest
from pathlib import Path

import gda


class GsdEvidenceTests(unittest.TestCase):
    def test_missing_valid_and_stale_evidence(self):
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
            task = repo / ".planning" / "quick" / "test"
            task.mkdir(parents=True)
            (task / "PLAN.md").write_text("plan\n")
            (task / "SUMMARY.md").write_text("summary\n")
            reviewed = commit("candidate")
            policy = "a" * 40
            self.assertEqual(gda.gsd_evidence(repo, base, reviewed, policy), 1)
            record = task / "REVIEW.md"
            record.write_text("---\nreviewer: codex/test\ngate_verdict: APPROVED\n"
                              "reviewed_revision: " + reviewed + "\nreviewed_base: " + base +
                              "\npolicy_revision: " + policy + "\nreasoning_effort: medium\n"
                              "architecture_memory: body\narchitecture_review: body\n"
                              "consistency_review: body\ninvocation_evidence: body\n---\n"
                              "Synthetic fixture; not actual review evidence.\n")
            head = commit("review")
            self.assertEqual(gda.gsd_evidence(repo, base, head, policy), 0)
            self.assertEqual(gda.gsd_evidence(repo, base, head, "b" * 40), 1)
            source.write_text("changed after review\n")
            head = commit("stale")
            self.assertEqual(gda.gsd_evidence(repo, base, head, policy), 1)
