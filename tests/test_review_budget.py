"""Tests of the codex-review launcher's review budget: attempts, extensions and caps."""

import contextlib
import importlib.util
import io
import os
import sqlite3
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr
from pathlib import Path
from typing import List, Tuple
from unittest.mock import patch

from test_check import isolate_git

spec = importlib.util.spec_from_file_location(
    "review_budget", Path(__file__).resolve().parents[1] / "skills/codex-review/review_budget.py"
)
budget = importlib.util.module_from_spec(spec)
spec.loader.exec_module(budget)

OWNER_DECISION = "owner decision 2026-12-23, recorded in 261223-fyc-REVIEW.md"


class ReviewBudgetTests(unittest.TestCase):
    """What the budget records and refuses: two attempts per gate, one extension, a cap per task."""

    def setUp(self) -> None:
        """Create a temporary folder for one task's attempts, with no database yet."""
        isolate_git(self)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / "attempts.sqlite3"
        self.task = ".planning/phases/01-example"

    def read_rows(self) -> List[Tuple[str, str, str]]:
        """Return the attempt rows the database holds, oldest first; no database means no rows."""
        if not self.db.exists():
            return []
        with contextlib.closing(sqlite3.connect(str(self.db))) as db:
            return db.execute(
                "SELECT stage, effort, extension FROM attempts ORDER BY rowid"
            ).fetchall()

    def test_third_attempt_is_blocked_even_with_new_finding(self) -> None:
        """A third attempt at the same gate raises REVIEW_BUDGET_EXHAUSTED, whatever the finding."""
        self.assertEqual(budget.reserve(self.db, self.task, "plan", "low"), (1, 1))
        self.assertEqual(budget.reserve(self.db, self.task, "plan", "medium"), (2, 2))
        with self.assertRaisesRegex(ValueError, "REVIEW_BUDGET_EXHAUSTED"):
            budget.reserve(self.db, self.task, "plan", "low")

    def test_reference_admits_one_further_attempt_and_a_second_is_refused(self) -> None:
        """An owner reference admits one further attempt at a gate; a second reference is refused.

        Another stage counts from one.
        """
        budget.reserve(self.db, self.task, "plan", "low")
        budget.reserve(self.db, self.task, "plan", "low")
        self.assertEqual(budget.reserve(self.db, self.task, "plan", "low", OWNER_DECISION), (3, 3))
        with self.assertRaisesRegex(ValueError, "REVIEW_BUDGET_EXHAUSTED.*1/1 extensions"):
            budget.reserve(self.db, self.task, "plan", "low", "a second reference")
        self.assertEqual(budget.reserve(self.db, self.task, "pr", "low"), (1, 4))

    def test_blank_reference_is_refused_and_reserves_nothing(self) -> None:
        """A blank reference is refused and reserves nothing; an empty one is the routine path."""
        with self.assertRaisesRegex(ValueError, "reference"):
            budget.reserve(self.db, self.task, "plan", "low", "   ")
        self.assertEqual(self.read_rows(), [])
        # No extension at all is the routine path.
        self.assertEqual(budget.reserve(self.db, self.task, "plan", "low", ""), (1, 1))

    def test_extension_keeps_earlier_rows_in_order(self) -> None:
        """An extension keeps the earlier rows in order with its reference, and admits no more."""
        budget.reserve(self.db, self.task, "plan", "low")
        budget.reserve(self.db, self.task, "plan", "medium")
        budget.reserve(self.db, self.task, "plan", "low", OWNER_DECISION)
        self.assertEqual(
            self.read_rows(),
            [("plan", "low", ""), ("plan", "medium", ""), ("plan", "low", OWNER_DECISION)],
        )
        with self.assertRaises(ValueError):
            budget.reserve(self.db, self.task, "plan", "low", OWNER_DECISION)
        self.assertEqual(len(self.read_rows()), 3)

    def test_database_from_the_previous_version_still_works(self) -> None:
        """A database from the previous schema, without the extension column, takes an extension."""
        with contextlib.closing(sqlite3.connect(str(self.db))) as db, db:
            db.execute("""CREATE TABLE attempts (
                task TEXT NOT NULL, stage TEXT NOT NULL, effort TEXT NOT NULL,
                started TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            db.executemany(
                "INSERT INTO attempts(task, stage, effort) VALUES (?, ?, ?)",
                [(self.task, "plan", "low")] * 2,
            )
        self.assertEqual(budget.reserve(self.db, self.task, "plan", "low", OWNER_DECISION), (3, 3))
        self.assertEqual(
            self.read_rows(),
            [("plan", "low", ""), ("plan", "low", ""), ("plan", "low", OWNER_DECISION)],
        )

    def test_extension_does_not_lift_the_task_cap(self) -> None:
        """An extension is refused once the task cap is reached, even at an exhausted gate."""
        for n in range(budget.MAX_TASK_ATTEMPTS - budget.MAX_GATE_ATTEMPTS):
            budget.reserve(self.db, self.task, f"wave-{n + 1}", "low")
        budget.reserve(self.db, self.task, "plan", "low")
        budget.reserve(self.db, self.task, "plan", "low")
        with self.assertRaisesRegex(ValueError, "REVIEW_BUDGET_EXHAUSTED.*12/12 task attempts"):
            budget.reserve(self.db, self.task, "plan", "low", OWNER_DECISION)
        self.assertEqual(len(self.read_rows()), budget.MAX_TASK_ATTEMPTS)

    def test_extension_before_exhaustion_is_refused_and_reserves_nothing(self) -> None:
        """An extension is refused and reserves nothing before exhaustion, admitted after it."""
        with self.assertRaisesRegex(ValueError, "REVIEW_BUDGET_EXTENSION_EARLY"):
            budget.reserve(self.db, self.task, "plan", "low", OWNER_DECISION)
        budget.reserve(self.db, self.task, "plan", "low")
        with self.assertRaisesRegex(ValueError, "REVIEW_BUDGET_EXTENSION_EARLY"):
            budget.reserve(self.db, self.task, "plan", "low", OWNER_DECISION)
        self.assertEqual(self.read_rows(), [("plan", "low", "")])
        # The authorization is still whole once the gate is exhausted.
        budget.reserve(self.db, self.task, "plan", "low")
        self.assertEqual(budget.reserve(self.db, self.task, "plan", "low", OWNER_DECISION), (3, 3))

    def test_launcher_records_the_reference_and_refuses_an_empty_one(self) -> None:
        """The launcher refuses a blank reference and one before exhaustion without launching.

        On the third attempt it records the reference and launches.
        """
        prompt = self.root / "prompt"
        prompt.write_text("review changed files")
        args = ["--task", self.task, "--stage", "plan", "--model", "test", "--prompt", str(prompt)]
        with (
            patch.dict(os.environ, {"GDA_REVIEW_ACTIVE": ""}),
            patch.object(budget, "find_review_context", return_value=(self.root, self.db)),
            patch.object(
                budget.subprocess, "run", return_value=subprocess.CompletedProcess([], 1)
            ) as run,
        ):
            err = io.StringIO()
            with redirect_stderr(err):
                self.assertEqual(budget.main(args + ["--extension", "  "]), 1)
            self.assertIn("CODEX_REVIEW_BLOCKED: --extension needs the reference", err.getvalue())
            run.assert_not_called()
            self.assertEqual(self.read_rows(), [])
            with redirect_stderr(err):
                self.assertEqual(budget.main(args), 1)
            # Before the gate is exhausted the reference is refused and nothing is reserved.
            launches = run.call_count
            with redirect_stderr(err):
                self.assertEqual(budget.main(args + ["--extension", OWNER_DECISION]), 1)
            self.assertIn("CODEX_REVIEW_BLOCKED: REVIEW_BUDGET_EXTENSION_EARLY", err.getvalue())
            self.assertEqual(run.call_count, launches)
            self.assertEqual(self.read_rows(), [("plan", "low", "")])
            with redirect_stderr(err):
                self.assertEqual(budget.main(args), 1)
            err = io.StringIO()
            with redirect_stderr(err):
                self.assertEqual(budget.main(args + ["--extension", OWNER_DECISION]), 1)
            self.assertIn(
                f"gate attempt 3/{budget.MAX_GATE_ATTEMPTS + budget.MAX_EXTENSIONS_PER_GATE}",
                err.getvalue(),
            )
            self.assertEqual(
                self.read_rows(),
                [("plan", "low", ""), ("plan", "low", ""), ("plan", "low", OWNER_DECISION)],
            )
            self.assertEqual(run.call_count, 3)

    def test_total_cap_across_stages(self) -> None:
        """reserve raises REVIEW_BUDGET_EXHAUSTED once attempts reach the task cap across stages."""
        for n in range(budget.MAX_TASK_ATTEMPTS):
            budget.reserve(self.db, self.task, f"wave-{n + 1}", "low")
        with self.assertRaisesRegex(ValueError, "REVIEW_BUDGET_EXHAUSTED"):
            budget.reserve(self.db, self.task, "pr", "low")

    def test_concurrent_attempts_cannot_exceed_cap(self) -> None:
        """Concurrent reservations at one gate cannot exceed the gate's two attempts."""

        def reserve(_: object) -> bool:
            """Reserve one attempt and return whether it was admitted."""
            try:
                budget.reserve(self.db, self.task, "plan", "low")
                return True
            except ValueError:
                return False

        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(sum(pool.map(reserve, range(8))), 2)

    def test_shared_worktree_counter(self) -> None:
        """A linked worktree shares the main checkout's database, so both count to the same gate."""

        def run_git(*args: str) -> None:
            """Run Git quietly in the fixture repository."""
            subprocess.check_call(
                ["git", *args], cwd=self.root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )

        run_git("init")
        (self.root / self.task).mkdir(parents=True)
        (self.root / self.task / "PLAN.md").write_text("plan")
        run_git("add", ".")
        run_git(
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-m",
            "initial",
        )
        with tempfile.TemporaryDirectory() as tmp:
            linked = Path(tmp) / "linked"
            run_git("worktree", "add", "--detach", str(linked), "HEAD")
            _, primary_db = budget.find_review_context(self.root, self.task, "plan")
            _, linked_db = budget.find_review_context(linked, self.task, "plan")
            self.assertEqual(primary_db, linked_db)
            budget.reserve(primary_db, self.task, "plan", "low")
            budget.reserve(linked_db, self.task, "plan", "low")
            with self.assertRaises(ValueError):
                budget.reserve(primary_db, self.task, "plan", "low")

    def test_failed_launch_consumes_attempt_and_default_is_low(self) -> None:
        """A failed launch consumes an attempt up to the gate cap; the default effort is low."""
        prompt = self.root / "prompt"
        prompt.write_text("review changed files")
        args = ["--task", self.task, "--stage", "plan", "--model", "test", "--prompt", str(prompt)]
        with (
            patch.dict(os.environ, {"GDA_REVIEW_ACTIVE": ""}),
            patch.object(budget, "find_review_context", return_value=(self.root, self.db)),
            patch.object(
                budget.subprocess, "run", return_value=subprocess.CompletedProcess([], 1)
            ) as run,
        ):
            self.assertEqual(budget.main(args), 1)
            self.assertIn('model_reasoning_effort="low"', run.call_args.args[0])
            self.assertEqual(budget.main(args), 1)
            self.assertEqual(budget.main(args), 1)
            self.assertEqual(run.call_count, 2)

    def test_high_effort_rejected_before_launch(self) -> None:
        """A high effort is rejected before anything is launched."""
        with patch.object(budget.subprocess, "run") as run:
            with self.assertRaises(SystemExit):
                budget.main(
                    [
                        "--task",
                        self.task,
                        "--stage",
                        "plan",
                        "--model",
                        "test",
                        "--prompt",
                        "unused",
                        "--effort",
                        "high",
                    ]
                )
            run.assert_not_called()
