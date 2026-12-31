"""Bound paid Codex review attempts across GSD sessions and linked worktrees.

This is an operational guard, not a security boundary or an approval mechanism.
Only invoke it for an actual required gate of the existing native GSD task.

``--extension REFERENCE`` is the one authorized way past the routine gate limit: an
owner's explicit, recorded authorization of one further attempt at a gate. The
reference must name the owner decision recorded in the native review record; it is
stored beside the attempt and never resets or removes an earlier count. It is
admitted only once the gate's routine attempts are used, so an authorization is
never spent on an attempt the gate already had.
"""

import argparse
import enum
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Optional, Tuple, Union

MAX_GATE_ATTEMPTS = 2
MAX_EXTENSIONS_PER_GATE = 1
MAX_TASK_ATTEMPTS = 12
MAX_PROMPT_BYTES = 64 * 1024
MAX_RESULT_BYTES = 32 * 1024
TIMEOUT_SECONDS = 300


class Risk(enum.Enum):
    """A risk a medium-effort review names with its --reason."""

    SECURITY = "security"
    MONEY = "money"
    CONCURRENCY = "concurrency"
    ARCHITECTURE = "architecture"


RISKS = tuple(risk.value for risk in Risk)


class Effort(enum.Enum):
    """A reasoning effort an invocation runs with."""

    LOW = "low"
    MEDIUM = "medium"


EFFORTS = tuple(effort.value for effort in Effort)


def find_git_path(repo: Union[str, Path], option: str) -> Path:
    """Return the path ``git rev-parse`` names for a repository, resolved from the repository.

    Args:
        repo: The repository, as ``git`` accepts a working directory.
        option: The ``git rev-parse`` option, such as ``--show-toplevel`` or ``--git-common-dir``.

    Raises:
        subprocess.CalledProcessError: When ``git`` fails.
    """
    raw = subprocess.check_output(["git", "rev-parse", option], cwd=repo, text=True).strip()
    return (Path(repo) / raw).resolve()


def find_review_context(repo: Union[str, Path], task: str, stage: str) -> Tuple[Path, Path]:
    """Return a task's repository root and the attempts database every worktree of it shares.

    Args:
        repo: The repository, as given on the command line.
        task: The native task directory under ``.planning/quick`` or ``.planning/phases``.
        stage: The gate: ``plan``, ``verify``, ``pr`` or ``wave-N``.

    Raises:
        ValueError: When the task path, its directory or the stage is not a native one.
    """
    root = find_git_path(repo, "--show-toplevel")
    # Canonical native task directory, not a review-round name or a HEAD SHA.
    if re.fullmatch(r"\.planning/(quick|phases)/[A-Za-z0-9][A-Za-z0-9._-]*", task) is None:
        raise ValueError("use the existing native .planning/quick or phases task path")
    directory = root / task
    if not directory.is_dir() or directory.resolve() != directory:
        raise ValueError("native task directory is missing or aliased")
    if re.fullmatch(r"plan|verify|pr|wave-[1-9][0-9]*", stage) is None:
        raise ValueError("use plan, verify, pr, or the actual native wave-N")
    return root, find_git_path(root, "--git-common-dir") / "gda-review-attempts.sqlite3"


def reserve(
    db_path: Path, task: str, stage: str, effort: str, extension: str = ""
) -> Tuple[int, int]:
    """Consume one attempt at a gate and return its gate and task ordinals.

    Args:
        db_path: The SQLite file shared by every worktree of the repository.
        task: The native task directory, such as ``.planning/phases/01-example``.
        stage: The gate, such as ``plan``, ``verify``, ``pr`` or ``wave-2``.
        effort: The reasoning effort the invocation will use.
        extension: The reference to the owner's recorded authorization of one further
            attempt, or ``""`` for a routine attempt. One extension at most per gate, and
            only once the gate's routine attempts are used.

    Raises:
        ValueError: With ``REVIEW_BUDGET_EXTENSION_EARLY`` when an extension is offered
            before the gate is exhausted, and with ``REVIEW_BUDGET_EXHAUSTED`` when the
            gate, its extension or the task total is used up.
    """
    if extension != "" and extension.strip() == "":
        raise ValueError("an extension needs the reference to the owner's recorded decision")
    # One transaction prevents concurrent subagents from racing the limits or the schema step.
    with sqlite3.connect(str(db_path), timeout=10) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS attempts (
            task TEXT NOT NULL, stage TEXT NOT NULL, effort TEXT NOT NULL,
            started TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        if "extension" not in {row[1] for row in db.execute("PRAGMA table_info(attempts)")}:
            # A database written by the previous version keeps its rows; the column is added.
            db.execute("ALTER TABLE attempts ADD COLUMN extension TEXT NOT NULL DEFAULT ''")
        total, gate, extended = db.execute(
            "SELECT COUNT(*), COUNT(CASE WHEN stage = ? THEN 1 END), "
            "COUNT(CASE WHEN stage = ? AND extension != '' THEN 1 END) "
            "FROM attempts WHERE task = ?",
            (stage, stage, task),
        ).fetchone()
        if extension != "" and gate < MAX_GATE_ATTEMPTS:
            # An owner's authorization extends an exhausted gate. Admitted earlier, it would
            # be spent on an attempt the gate still had, and leave the gate with no way back.
            raise ValueError(
                f"REVIEW_BUDGET_EXTENSION_EARLY: {task}/{stage}: "
                f"{gate}/{MAX_GATE_ATTEMPTS} gate attempts used; "
                "an extension needs an exhausted gate"
            )
        limit = MAX_GATE_ATTEMPTS + (MAX_EXTENSIONS_PER_GATE if extension != "" else 0)
        if (
            (extension != "" and extended >= MAX_EXTENSIONS_PER_GATE)
            or gate >= limit
            or total >= MAX_TASK_ATTEMPTS
        ):
            raise ValueError(
                f"REVIEW_BUDGET_EXHAUSTED: {task}/{stage}: "
                f"{gate}/{limit} gate attempts, {extended}/{MAX_EXTENSIONS_PER_GATE} extensions, "
                f"{total}/{MAX_TASK_ATTEMPTS} task attempts; no further invocation"
            )
        db.execute(
            "INSERT INTO attempts(task, stage, effort, extension) VALUES (?, ?, ?, ?)",
            (task, stage, effort, extension),
        )
        return gate + 1, total + 1


def main(argv: Optional[List[str]] = None) -> int:
    """Parse the command line, reserve one attempt at the gate and run one Codex review.

    Args:
        argv: The arguments after the script name; ``sys.argv`` when None.

    Returns:
        0 after writing the review to stdout; 1 when the attempt was refused or failed, with a
        ``CODEX_REVIEW_BLOCKED:`` line on stderr and no approval emitted.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".")
    parser.add_argument("--task", required=True)
    parser.add_argument("--stage", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--prompt", type=Path, required=True)
    parser.add_argument("--effort", choices=EFFORTS, default="low")
    parser.add_argument("--risk", choices=RISKS)
    parser.add_argument("--reason", default="")
    parser.add_argument(
        "--extension",
        default="",
        help="reference to the owner's recorded authorization of one further "
        "attempt at an exhausted gate",
    )
    args = parser.parse_args(argv)
    extension = args.extension.strip()
    try:
        if os.environ.get("GDA_REVIEW_ACTIVE", "") != "":
            raise ValueError("nested review invocation is forbidden")
        if args.extension != "" and extension == "":
            raise ValueError("--extension needs the reference to the owner's recorded decision")
        if args.effort == "medium" and (
            args.risk is None or args.risk == "" or args.reason.strip() == ""
        ):
            raise ValueError("medium requires a concrete --risk and --reason")
        if args.model.strip() == "":
            raise ValueError("use the approved configured model")
        root, db = find_review_context(args.repo, args.task, args.stage)
        with args.prompt.open("rb") as prompt_file:
            prompt = prompt_file.read(MAX_PROMPT_BYTES + 1)
        if prompt.strip() == b"" or len(prompt) > MAX_PROMPT_BYTES:
            raise ValueError("empty or oversized review prompt; scope to affected inputs")
        attempt, total = reserve(db, args.task, args.stage, args.effort, extension)
        limit = MAX_GATE_ATTEMPTS + (MAX_EXTENSIONS_PER_GATE if extension != "" else 0)
        print(
            f"gda review: gate attempt {attempt}/{limit}; "
            f"task attempt {total}/{MAX_TASK_ATTEMPTS}; effort={args.effort}",
            file=sys.stderr,
            flush=True,
        )
        # The slot is consumed before launch, including failures and timeouts.
        # Do not stream the engine's verbose transcript into the author context.
        with tempfile.TemporaryDirectory(prefix="gda-review-") as temp:
            result = Path(temp) / "result.md"
            with (Path(temp) / "diagnostics").open("w+b") as diagnostics:
                completed = subprocess.run(
                    [
                        "codex",
                        "-a",
                        "never",
                        "exec",
                        "--ephemeral",
                        "-m",
                        args.model,
                        "-c",
                        f'model_reasoning_effort="{args.effort}"',
                        "-s",
                        "read-only",
                        "-o",
                        str(result),
                        "-",
                    ],
                    cwd=root,
                    input=prompt,
                    stdout=subprocess.DEVNULL,
                    stderr=diagnostics,
                    timeout=TIMEOUT_SECONDS,
                    env={**os.environ, "GDA_REVIEW_ACTIVE": "1"},
                )
                if completed.returncode != 0:
                    diagnostics.seek(max(0, diagnostics.tell() - 4096))
                    tail = diagnostics.read().lower()
                    detail = (
                        "workspace out of credits"
                        if b"out of credits" in tail
                        else f"Codex exit {completed.returncode}"
                    )
                    raise ValueError(detail)
            with result.open("rb") as output:
                review = output.read(MAX_RESULT_BYTES + 1)
            if review.strip() == b"" or len(review) > MAX_RESULT_BYTES:
                raise ValueError("empty or oversized result; review incomplete")
            sys.stdout.write(review.decode("utf-8"))
        return 0
    except (OSError, ValueError, sqlite3.Error, subprocess.SubprocessError) as exc:
        # A failed/budget-exhausted invocation never emits an approval.
        print(f"CODEX_REVIEW_BLOCKED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
