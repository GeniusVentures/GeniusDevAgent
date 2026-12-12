"""Bound paid Codex review attempts across GSD sessions and linked worktrees.

This is an operational guard, not a security boundary or an approval mechanism.
Only invoke it for an actual required gate of the existing native GSD task.
"""
import argparse
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile

MAX_GATE_ATTEMPTS = 2
MAX_TASK_ATTEMPTS = 12
MAX_PROMPT_BYTES = 64 * 1024
MAX_RESULT_BYTES = 32 * 1024
TIMEOUT_SECONDS = 300
RISKS = ("security", "money", "concurrency", "architecture")


def git_path(repo, option):
    raw = subprocess.check_output(
        ["git", "rev-parse", option], cwd=repo, text=True
    ).strip()
    return (Path(repo) / raw).resolve()


def review_context(repo, task, stage):
    root = git_path(repo, "--show-toplevel")
    # Canonical native task directory, not a review-round name or a HEAD SHA.
    if not re.fullmatch(r"\.planning/(quick|phases)/[A-Za-z0-9][A-Za-z0-9._-]*", task):
        raise ValueError("use the existing native .planning/quick or phases task path")
    directory = root / task
    if not directory.is_dir() or directory.resolve() != directory:
        raise ValueError("native task directory is missing or aliased")
    if not re.fullmatch(r"plan|verify|pr|wave-[1-9][0-9]*", stage):
        raise ValueError("use plan, verify, pr, or the actual native wave-N")
    return root, git_path(root, "--git-common-dir") / "gda-review-attempts.sqlite3"


def reserve(db_path, task, stage, effort):
    # One transaction prevents concurrent subagents from racing the limits.
    with sqlite3.connect(str(db_path), timeout=10) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS attempts (
            task TEXT NOT NULL, stage TEXT NOT NULL, effort TEXT NOT NULL,
            started TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        db.execute("BEGIN IMMEDIATE")
        total, gate = db.execute(
            "SELECT COUNT(*), COUNT(CASE WHEN stage = ? THEN 1 END) "
            "FROM attempts WHERE task = ?", (stage, task)
        ).fetchone()
        if gate >= MAX_GATE_ATTEMPTS or total >= MAX_TASK_ATTEMPTS:
            raise ValueError(
                f"REVIEW_BUDGET_EXHAUSTED: {task}/{stage}: "
                f"{gate}/{MAX_GATE_ATTEMPTS} gate attempts, "
                f"{total}/{MAX_TASK_ATTEMPTS} task attempts; no further invocation"
            )
        db.execute("INSERT INTO attempts(task, stage, effort) VALUES (?, ?, ?)",
                   (task, stage, effort))
        return gate + 1, total + 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".")
    parser.add_argument("--task", required=True)
    parser.add_argument("--stage", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--prompt", type=Path, required=True)
    parser.add_argument("--effort", choices=("low", "medium"), default="low")
    parser.add_argument("--risk", choices=RISKS)
    parser.add_argument("--reason", default="")
    args = parser.parse_args(argv)
    try:
        if os.environ.get("GDA_REVIEW_ACTIVE"):
            raise ValueError("nested review invocation is forbidden")
        if args.effort == "medium" and (not args.risk or not args.reason.strip()):
            raise ValueError("medium requires a concrete --risk and --reason")
        if not args.model.strip():
            raise ValueError("use the approved configured model")
        root, db = review_context(args.repo, args.task, args.stage)
        with args.prompt.open("rb") as prompt_file:
            prompt = prompt_file.read(MAX_PROMPT_BYTES + 1)
        if not prompt.strip() or len(prompt) > MAX_PROMPT_BYTES:
            raise ValueError("empty or oversized review prompt; scope to affected inputs")
        attempt, total = reserve(db, args.task, args.stage, args.effort)
        print(f"gda review: gate attempt {attempt}/{MAX_GATE_ATTEMPTS}; "
              f"task attempt {total}/{MAX_TASK_ATTEMPTS}; effort={args.effort}",
              file=sys.stderr, flush=True)
        # The slot is consumed before launch, including failures and timeouts.
        # Do not stream the engine's verbose transcript into the author context.
        with tempfile.TemporaryDirectory(prefix="gda-review-") as temp:
            result = Path(temp) / "result.md"
            with (Path(temp) / "diagnostics").open("w+b") as diagnostics:
                completed = subprocess.run(
                    ["codex", "-a", "never", "exec", "--ephemeral", "-m", args.model,
                     "-c", f'model_reasoning_effort="{args.effort}"',
                     "-s", "read-only", "-o", str(result), "-"],
                    cwd=root, input=prompt, stdout=subprocess.DEVNULL,
                    stderr=diagnostics, timeout=TIMEOUT_SECONDS,
                    env={**os.environ, "GDA_REVIEW_ACTIVE": "1"},
                )
                if completed.returncode:
                    diagnostics.seek(max(0, diagnostics.tell() - 4096))
                    tail = diagnostics.read().lower()
                    detail = ("workspace out of credits" if b"out of credits" in tail
                              else f"Codex exit {completed.returncode}")
                    raise ValueError(detail)
            with result.open("rb") as output:
                review = output.read(MAX_RESULT_BYTES + 1)
            if not review.strip() or len(review) > MAX_RESULT_BYTES:
                raise ValueError("empty or oversized result; review incomplete")
            sys.stdout.write(review.decode("utf-8"))
        return 0
    except (OSError, ValueError, sqlite3.Error, subprocess.SubprocessError) as exc:
        # A failed/budget-exhausted invocation never emits an approval.
        print(f"CODEX_REVIEW_BLOCKED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
