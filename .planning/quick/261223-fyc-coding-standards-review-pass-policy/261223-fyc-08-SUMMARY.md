---
phase: 261223-fyc
plan: 08
subsystem: testing
tags: [coding-standards, standards-package, adoption, installer, check, full-mode, snapshots, arch-ownership, unittest, python-3.9]

# Dependency graph
requires:
  - phase: 261223-fyc-02
    provides: standards_tool.py check with its snapshot and coverage validation, the installer layout that never ships the snapshots, and gda.py's _standards_errors and run_standards_tool
  - phase: 261223-fyc-05
    provides: tests/test_adoption.py with test_check_repo_accepts_an_adopting_project marked expectedFailure and the defect recorded
provides:
  - standards_tool.py check --full, the only mode that reads the snapshots or rules/cpp.md; plain check validates what an installed copy has and prints a second line naming what it left out
  - gda.py check and gda.py standards check pinned to --full, so every validation they made before this plan they still make
  - seven tests that pin both modes; the adoption test unmarked and green
  - README and tool-paths wording that matches what each command validates
affects: [261223-fyc-08 every adopting repository's rollout verification, the two later layout-cleanup plans for standards_tool.py and gda.py, gsd-review-playbook sentence that gda.py check validates the package]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - a check that needs files only the owning repository has takes an explicit flag, and the owning repository's checker always passes it; a plain pass names what it did not check
    - a marker on a test of a defect comes off in the commit after the fix, never in the same one, so each commit changes exactly its own files

key-files:
  created: []
  modified:
    - standards_tool.py
    - gda.py
    - tests/test_standards.py
    - tests/test_check.py
    - tests/test_adoption.py
    - README.md
    - docs/tool-paths.md

key-decisions:
  - "coverage_problems takes sections as Optional: None stops it after the table-presence and row-shape checks, so the report that a document naming source pages has no coverage table runs in both modes without splitting the function in two"
  - "The '--full needs --repo' guard lives in check(), which prints the message to stderr and returns 1; main only passes the flag through, as the plan says"
  - "The expectedFailure marker stays on the adoption test through Task 8.1 and comes off in Task 8.2, as the plan's two commits name them, even though that leaves Task 8.1's commit with one unexpected success"
  - "docs/tool-checks.md is untouched: it says nothing about the package check. docs/tool-paths.md gains one phrase naming check --full as the other consumer of the snapshots"

patterns-established:
  - "Plain check prints two lines on success, the second naming what gda.py check runs in the owning repository; --full prints standards: ok alone"

requirements-completed:
  - "Owner section 6: installed skills locate standards locally without a checkout"
  - "Owner section 18: both distribution paths verified with fixture repositories"
  - "REV-008: a missing required check never appears as a passing check"

# Metrics
duration: 23min
completed: 2026-12-24
---

# Quick Task 261223-fyc Plan 08: Check an installed copy Summary

**The README's rollout verification, `standards_tool.py check --repo <project>`, now exits 0 from an installed copy for every kind of project, because `check` only validates what an installed copy has unless given `--full`, which `gda.py check` and `gda.py standards check` always pass; a plain pass names what it did not check, and the adoption test that recorded the defect is unmarked and green.**

**Orchestrator integration note.** The two task commits, `1a78794` and `7a23c4e`, were squashed into `4160bb6` before the merge `91b6456`. The first of them left the suite red by `unittest`'s accounting, because a fixed defect turns a marked test into an unexpected success, and every commit on the branch has to be green. The tree of `4160bb6` is the tree that was tested at `7a23c4e`: `bd67f572b7b2c96cbb41acd5693cd3fc752fe54f`.

## Performance

- **Duration:** 23 min (1379 s)
- **Started:** 2026-12-24T02:42:51Z
- **Completed:** 2026-12-24T03:05:50Z
- **Tasks:** 2 of 2
- **Files modified:** 7 (6 in Task 8.1, 1 in Task 8.2); nothing under `standards/`, `rules/` or `skills/` changed

## Accomplishments

- `standards_tool.py`: `check` takes a third argument, `full`. `snapshot_problems`, the comparison of coverage rows and counts to the snapshots, and `arch_problems` run only when it is true. The report that a document naming source pages has no coverage table stays in both modes: `coverage_problems` takes `sections` as Optional and stops after the table-presence and row-shape checks when it is None. `build_parser` adds `--full` to `check` with a help line that says what it adds and that it needs `--repo`; `main` passes it through; the `check` docstring states both modes. `--full` without `--repo` exits 1 with `standards: --full needs --repo, the repository that owns the package`. A plain pass prints `standards: ok` and then `standards: not checked here: source coverage and ARCH ownership, which gda.py check runs in the GeniusDevAgent repository`; `--full` prints `standards: ok` alone. `resolve`, `index`, `upstream`, `snapshot` and `freeze` are untouched.
- `gda.py`: `_standards_errors` and `run_standards_tool` pass `--full` for `check` (`run_standards_tool` for `check` only), and both docstrings say so. Proven directly: with `standards/sources/cpp.txt` moved aside, `gda.py check` exits 1 and reports `standards/sources/cpp.txt: missing`; restored, it exits 0.
- `tests/test_standards.py`: the fixture is the owning repository, so `check` and `assert_clean` pass `--full`; six new tests pin the new behavior (a copy without `sources/` passes plain check with the two lines exactly, with and without `--repo`; plain check with a `--repo` that has no `rules/cpp.md` says nothing about `ARCH` while `--full` reports it; plain check still reports a document that names source pages and has no coverage table; `--full` without `--repo` exits 1 with its message; a missing snapshot and a tampered snapshot are each reported by `--full` and by plain check not at all).
- `tests/test_check.py`: the recorded argument list for `gda.py standards check` is `--repo <root> --full --extra`; one new test proves `gda.check` hands the tool `--full` through a double.
- `tests/test_adoption.py`: `test_check_repo_accepts_an_adopting_project` loses `@unittest.expectedFailure` and its defect docstring; the one-line docstring and every assertion are unchanged.
- `README.md`: the paragraph on changing a document says `gda.py check` and `gda.py standards check` validate the package in full, against its snapshots and this repository's `rules/cpp.md`; the sentence after the rollout commands says what the installed `check` validates and that it prints the line naming what it does not check.

## Task Commits

1. **Task 8.1: Check an installed copy without its source snapshots** - `1a78794` (standards tool: check an installed copy without its source snapshots) - `standards_tool.py`, `gda.py`, `tests/test_standards.py`, `tests/test_check.py`, `README.md`, `docs/tool-paths.md`
2. **Task 8.2: The adoption check passes for every kind of project** - `7a23c4e` (tests: the adoption check passes for every kind of project) - `tests/test_adoption.py`

No planning artifact is committed, no STATE.md or ROADMAP.md exists, and nothing is pushed, as the orchestrator directed. Both commits are on `worktree-agent-a5ea6787cd8286cfb` on top of `ddd158f`.

## Files Created/Modified

- `standards_tool.py` - `check(standards, repo, full)`, `coverage_problems(text, sections: Optional, rules)`, the `--full` argument and its pass-through; 22 lines added, 10 removed.
- `gda.py` - `--full` on both paths to the tool; two docstrings.
- `tests/test_standards.py` - `import shutil`, `PLAIN_PASS`, the two helpers with `--full`, six new tests; 15 + 6 = 21 tests.
- `tests/test_check.py` - the recorded list gains `--full`; one new test; 14 tests.
- `tests/test_adoption.py` - the marker and the defect docstring removed from one test; 1 insertion, 10 deletions.
- `README.md` - two sentences.
- `docs/tool-paths.md` - one phrase.

## Decisions Made

- `coverage_problems` keeps one function. The plan names what leaves plain check ("the validation of coverage rows against the snapshots") and what stays ("the report that a document naming source pages has no coverage table"), not how to split them. Everything after the row-shape loop depends on the snapshots; everything before it does not. One early return on `sections is None` is the smallest gate that keeps every snapshot-free report in both modes without a second function or a duplicated table-presence check. Plain check therefore also checks each coverage row's shape and that the rules it cites exist, which need no snapshot and pass on the real package.
- The `--full needs --repo` guard is in `check()`, not `main()`. `check` is the function that knows what `full` means, so it enforces its own contract at its boundary; `main` does what the plan says and only passes the flag through. The message goes to stderr because it is a usage error, not a package problem; the exit code is 1 as the plan specifies.
- The marker stays through Task 8.1. The plan's two tasks name two commits with exact file lists, and `tests/test_adoption.py` belongs to Task 8.2. Taking the marker off in 8.1 would have merged the tasks; leaving it on makes 8.1's commit carry one unexpected success. The plan's structure was followed; the consequence is recorded below.

## Deviations from Plan

1. **The worktree was not at the stated base.** Before any work, `git log -1` showed `720f1bb` (the merge-base on `main`), not `ddd158f`; the plan file, `standards_tool.py` and `tests/test_adoption.py` were absent. The working tree was clean and `720f1bb` a strict ancestor of `ddd158f`, so the branch was fast-forwarded with `git merge --ff-only ddd158f`: no branch created or switched, nothing lost, refused by construction had it not been a pure fast-forward. Setup correction, not a change to the plan's work.
2. **Task 8.1's `<done>` text does not match unittest's semantics.** It says the suite passes "with `expected failures=1`, which is the adoption test still marked". At commit `1a78794` the suite reports `FAILED (unexpected successes=1)`, exit 1, on both interpreters: the fix makes the marked test pass, and a passing `expectedFailure` test is an unexpected success. This was confirmed with an isolated probe before any code was written, and the plan 05 summary predicted it ("it becomes an unexpected success, which fails the suite, the moment the product is fixed"). Every other test passes (zero `FAIL:` or `ERROR:` lines); `gda.py check` exits 0 with no output and `gda.py standards check` prints `standards: ok`. The suite is green from `7a23c4e`. This is the one exception the orchestrator named ("except the adoption test still marked in task 8.1").
3. **`docs/tool-checks.md` is unchanged.** It is in Task 8.1's file list, but it describes checking that a tool reads GeniusDevAgent and says nothing about the package check, so the plan's "correct it where it is now wrong" found nothing to correct.
4. **`docs/tool-paths.md` gained one phrase.** Its sentence on the snapshots said they "serve the `upstream` comparison, which runs from a checkout of this repository". Not wrong, but it is the document's statement of what the snapshots are for, and this plan makes `check --full` their other consumer; it now reads "the `upstream` comparison and the full package check (`standards_tool.py check --full`), both of which run from a checkout". A judgment call within the plan's search-and-correct instruction; one phrase, trivially reverted if unwanted.

No auto-fix was made to any file outside the two tasks' lists; no test was adjusted to pass; nothing under `standards/`, `rules/` or `skills/` was touched.

## What the design got right, and the one thing the plan got wrong

The design was not contradicted by the code. `check` mixed exactly the three kinds of validation the objective describes, and the split fell along the one seam the code already had: every line of `coverage_problems` after the row-shape loop reads `sections`, and nothing before it does. The two `gda.py` paths are the only callers that needed `--full`, and both had a single argument list to extend.

The one thing the plan got wrong is its prediction in Task 8.1's `<done>`, recorded as deviation 2: the marked test cannot stay an expected failure once the product is fixed. The plan's own structure (marker off in 8.2, in its own commit) is what makes the suite green, and that structure was kept.

## Issues Encountered

None. Both verification blocks ran as the plan wrote them, exit codes captured directly, and passed on the first run after the changes.

## Verification Results

Real results, run from the worktree root, exit codes captured directly, never through a pipe.

| Check | Result |
|---|---|
| `python3 -m unittest discover -s tests` at `1a78794` (3.14.7) | `Ran 209 tests in 145.778s`, `FAILED (unexpected successes=1)`, exit 1; the one item is `test_check_repo_accepts_an_adopting_project`, still marked; zero `FAIL:`/`ERROR:` lines |
| `/usr/bin/python3 -m unittest discover -s tests` at `1a78794` (3.9.6) | `Ran 209 tests in 108.726s`, `FAILED (unexpected successes=1)`, exit 1; same single item |
| `python3 gda.py check` at `1a78794` and at `7a23c4e` | exit 0, no output |
| `python3 gda.py standards check` at `1a78794` and at `7a23c4e` | `standards: ok`, exit 0 |
| `python3 -m unittest discover -s tests -k adoption -v` at `7a23c4e` | `Ran 6 tests in 8.269s`, `OK`, exit 0; no expected failure |
| `python3 -m unittest discover -s tests` at `7a23c4e` (3.14.7) | `Ran 209 tests in 119.731s`, `OK`, exit 0 |
| `/usr/bin/python3 -m unittest discover -s tests` at `7a23c4e` (3.9.6) | `Ran 209 tests in 128.023s`, `OK`, exit 0 |
| Reproduction (temporary home; the plan 05 commands verbatim) | `install: 62 written, 0 unchanged, 0 skipped, 0 removed`, install exit 0; `check --repo <temp project>` exit 0, two lines: `standards: ok` and `standards: not checked here: source coverage and ARCH ownership, which gda.py check runs in the GeniusDevAgent repository`. Before this plan: 175 lines, exit 1 |
| `gda.py check` with `standards/sources/cpp.txt` moved aside | exit 1, first line `standards/sources/cpp.txt: missing`; file restored, `git status` shows nothing under `standards/` |
| `ast.parse(..., feature_version=(3, 9))` on `standards_tool.py` and `gda.py` under 3.9.6 | parses |
| `--full` on this repository's package, both interpreters | `standards: ok`, exit 0 |
| `--full` without `--repo`, both interpreters | `standards: --full needs --repo, the repository that owns the package`, exit 1 |
| The real home folder, read-only | `~/.claude/skills/coding-standards-review` and `~/.agents/skills/coding-standards-review` do not exist; every install went to a `mktemp -d` or `TemporaryDirectory` home, removed afterwards |
| Pushed, branches created or switched, `gda.py install` or `update` against the real home | none |

## Known Stubs

None. No placeholder text, no empty data path; the only expected failure the quick task recorded is now a passing test.

## Threat Flags

None. No new network endpoint, authentication path, file access pattern or schema at a trust boundary. Plain `check` reads strictly fewer files than before (no snapshots); `--full` reads what `check` always read, and only `gda.py` in the owning repository passes it.

## Self-Check: PASSED

- All seven files exist in the worktree and in the two commits (`git show --stat 1a78794`: six files, no deletions; `git show --stat 7a23c4e`: one file, no deletions).
- `git log --oneline --all` finds `1a78794` and `7a23c4e`, in that order, on `worktree-agent-a5ea6787cd8286cfb` above `ddd158f`.
- `grep -c expectedFailure tests/test_adoption.py` is 0; `git diff ddd158f HEAD -- tests/test_adoption.py` changes no line containing `assert`.
- `git diff --name-only ddd158f HEAD` lists nothing under `standards/`, `rules/` or `skills/`.
- Both verification blocks were run after their tasks' changes and before the commits; the committed files are the files that produced them.
