import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "review_budget", Path(__file__).resolve().parents[1] /
    "skills/codex-review/review_budget.py"
)
budget = importlib.util.module_from_spec(spec)
spec.loader.exec_module(budget)


class ReviewBudgetTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / "attempts.sqlite3"
        self.task = ".planning/phases/01-example"

    def test_third_attempt_is_blocked_even_with_new_finding(self):
        self.assertEqual(budget.reserve(self.db, self.task, "plan", "low"), (1, 1))
        self.assertEqual(budget.reserve(self.db, self.task, "plan", "medium"), (2, 2))
        with self.assertRaisesRegex(ValueError, "REVIEW_BUDGET_EXHAUSTED"):
            budget.reserve(self.db, self.task, "plan", "low")

    def test_total_cap_across_stages(self):
        for n in range(budget.MAX_TASK_ATTEMPTS):
            budget.reserve(self.db, self.task, f"wave-{n + 1}", "low")
        with self.assertRaisesRegex(ValueError, "REVIEW_BUDGET_EXHAUSTED"):
            budget.reserve(self.db, self.task, "pr", "low")

    def test_concurrent_attempts_cannot_exceed_cap(self):
        def reserve(_):
            try:
                budget.reserve(self.db, self.task, "plan", "low")
                return True
            except ValueError:
                return False
        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(sum(pool.map(reserve, range(8))), 2)

    def test_shared_worktree_counter(self):
        def git(*args):
            subprocess.check_call(["git", *args], cwd=self.root,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        git("init")
        (self.root / self.task).mkdir(parents=True)
        (self.root / self.task / "PLAN.md").write_text("plan")
        git("add", ".")
        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-m", "initial")
        with tempfile.TemporaryDirectory() as tmp:
            linked = Path(tmp) / "linked"
            git("worktree", "add", "--detach", str(linked), "HEAD")
            _, primary_db = budget.review_context(self.root, self.task, "plan")
            _, linked_db = budget.review_context(linked, self.task, "plan")
            self.assertEqual(primary_db, linked_db)
            budget.reserve(primary_db, self.task, "plan", "low")
            budget.reserve(linked_db, self.task, "plan", "low")
            with self.assertRaises(ValueError):
                budget.reserve(primary_db, self.task, "plan", "low")

    def test_failed_launch_consumes_attempt_and_default_is_low(self):
        prompt = self.root / "prompt"
        prompt.write_text("review changed files")
        args = ["--task", self.task, "--stage", "plan", "--model", "test",
                "--prompt", str(prompt)]
        with patch.dict(os.environ, {"GDA_REVIEW_ACTIVE": ""}), \
             patch.object(budget, "review_context", return_value=(self.root, self.db)), \
             patch.object(budget.subprocess, "run", return_value=subprocess.CompletedProcess([], 1)) as run:
            self.assertEqual(budget.main(args), 1)
            self.assertIn('model_reasoning_effort="low"', run.call_args.args[0])
            self.assertEqual(budget.main(args), 1)
            self.assertEqual(budget.main(args), 1)
            self.assertEqual(run.call_count, 2)

    def test_high_effort_rejected_before_launch(self):
        with patch.object(budget.subprocess, "run") as run:
            with self.assertRaises(SystemExit):
                budget.main(["--task", self.task, "--stage", "plan", "--model",
                             "test", "--prompt", "unused", "--effort", "high"])
            run.assert_not_called()
