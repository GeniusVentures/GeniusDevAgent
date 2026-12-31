---
phase: 261223-fyc
plan: 09
subsystem: testing
tags: [python, unittest, coding-standards, cleanup, docstrings, type-hints, naming]

requires:
  - phase: 261223-fyc-05, 06, 07, 08
    provides: the production renames the tests already call, and the test modules this plan cleans
provides:
  - Nine test modules in line with the Python rules the plan names, with every assertion, fixture value and test name unchanged
  - Verb-noun helper names, with the cross-module imports in test_adoption.py updated
  - No implicit truthiness condition, no backslash continuation, no .format() call and no line over 120 columns in the nine modules
affects: [tests, test_adoption, test_gsd_evidence, test_standards, test_install]

tech-stack:
  added: []
  patterns: [
    "Module docstring first in every test module; one-line docstrings state what each test proves",
    "Helpers named verb-noun; assert_ prefixes for helpers that require a verdict",
    "Long with statements and conditionals wrapped inside parentheses, operators at the line end",
    "Repeated expected-message fragments held in one local or constant and interpolated with f-strings"
  ]

key-files:
  created: []
  modified:
    - tests/test_gsd_evidence.py
    - tests/test_install.py
    - tests/test_check.py
    - tests/test_review_budget.py
    - tests/test_gsd.py
    - tests/test_skill_text.py
    - tests/test_standards.py
    - tests/test_adoption.py
    - tests/test_rules.py

key-decisions:
  - "GsdEvidenceTests.evidence became run_evidence_gate, not build_evidence: it runs the gate, and build_evidence beside build_evidence_with would misdescribe it"
  - "test_standards.rule became build_rule, not read_rule: it builds a rule section from an id and a title"
  - "fresh became make_fresh_repo and fixture became build_fixture to match the make_ and build_ names beside them"
  - "Repeated message fragments stay in one local or constant and are interpolated with f-strings rather than inlined several times"
  - "The docstring filter in test_adoption's self-check became not in (None, \"\"), the explicit form that keeps exactly what truthiness accepted"
  - "Lines between 101 and 120 columns that this plan did not write or change are left as they are"

patterns-established: []

requirements-completed: [
  "Owner section 7: a modified file is brought into compliance as a whole",
  "Owner section 8: behavior preserved; mechanical cleanup in its own commits",
  "Owner section 11: test files are not exempt from engineering requirements"
]

duration: 47 min
completed: 2026-12-30
---

# Phase 261223-fyc Plan 09: Bring the test modules in line with standards/python.md Summary

**Nine unittest modules brought to the Python standard: module, class, test and helper docstrings, full hints, verb-noun helpers, explicit conditions, parenthesized continuations, f-strings; 212 tests before and after, every assertion intact.**

**Orchestrator integration note.** The three task commits were merged as `656d102`. Two commits followed and touched two of these modules: `782bd53` gives the evidence gate a separate message for a changed file that is missing from the reviewed files, and updates the two assertions in `test_cleanup_cross_check_against_changed_source_files` that expected the old message; `93fe337` puts the imports of `tests/test_review_budget.py` in the order `PY-024` requires, which this plan had recorded and left. After both, the orchestrator ran the full suite on Python 3.9.6, 3.11.6 and 3.14.7: `Ran 212 tests`, `OK` each. The task's report below describes the tree as it stood at `e0d06c3`.

## Performance

- **Duration:** 47 min
- **Started:** 2026-12-29T23:49:52Z
- **Completed:** 2026-12-30T00:37:00Z
- **Tasks:** 3 of 3
- **Files modified:** 9, all under `tests/`

## Verification

Every command below was run from the worktree root after the last task; exit codes were captured directly.

| Check | python3 3.14.7 | /usr/bin/python3 3.9.6 |
| --- | --- | --- |
| Before Task 9.1: `python3 -m unittest discover -s tests` | Ran 212 tests, OK, exit 0 | not run (the plan records one baseline) |
| After Task 9.1 | Ran 212 tests, OK, exit 0 | Ran 212 tests, OK, exit 0 |
| After Task 9.2 | Ran 212 tests, OK, exit 0 | Ran 212 tests, OK, exit 0 |
| After Task 9.3 | Ran 212 tests, OK, exit 0 | Ran 212 tests, OK, exit 0 |

- `python3 gda.py check`: exit 0, no output.
- Backslash continuations, lines starting with `and` or `or`, `.format(` calls: 0 in each of the nine modules.
- `awk 'length($0) > 120'` over `tests/test_*.py`: prints nothing.
- `ast` recount (PY-005): no two statements share a line in any of the nine modules.
- `ast` recount (PY-001, PY-014, PY-020): module docstring in all nine; no class, test or helper without a docstring; no signature without full hints.

## Task Commits

Each task was committed on its own with `git -c commit.gpgsign=false commit`, adding exactly the task's files by path:

1. **Task 9.1: Document every test module, class, test and helper** - `76dd450`
2. **Task 9.2: Name helpers for what they do** - `c5a94e1`
3. **Task 9.3: State conditions explicitly and finish the layout** - `e0d06c3`

Worktree `.claude/worktrees/agent-aa6d22f59d8ecef4d`, branch `worktree-agent-aa6d22f59d8ecef4d`, fast-forwarded from `720f1bb` to `307c00d` before the first task. Nothing was pushed. This summary file is written and left uncommitted, as the plan's output and the task instructions direct.

## Inventory Before and After

Measured with `ast` (the scratch tool's counts were confirmed with `ast` before acting on them).

| Module | Functions | Without docstring | Without full hints | Module docstring | `.format()` | Backslash | Lines over 120 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `test_gsd_evidence.py` | 41 | 27 -> 0 | 23 -> 0 | no -> yes | 8 -> 0 | 0 | 0 |
| `test_install.py` | 33 | 33 -> 0 | 4 -> 0 | no -> yes | 1 -> 0 | 2 -> 0 | 1 -> 0 |
| `test_check.py` | 17 | 17 -> 0 | 0 | no -> yes | 0 | 0 | 0 |
| `test_review_budget.py` | 17 | 17 -> 0 | 17 -> 0 | no -> yes | 0 | 4 -> 0 | 0 |
| `test_gsd.py` | 14 | 14 -> 0 | 14 -> 0 | no -> yes | 0 | 0 | 0 |
| `test_skill_text.py` | 13 | 7 -> 0 | 7 -> 0 | no -> yes | 1 -> 0 | 0 | 0 |
| `test_standards.py` | 31 | 23 -> 0 | 0 | no -> yes | 2 -> 0 | 1 -> 0 | 1 -> 0 |
| `test_adoption.py` | 22 | 1 -> 0 | 0 | yes | 6 -> 0 | 1 -> 0 | 4 -> 0 |
| `test_rules.py` | 32 | 32 -> 0 | 5 -> 0 | no -> yes | 0 | 0 | 2 -> 0 |

Classes without a docstring: 9 before (GsdEvidenceTests, InstallTests, CheckTests, ReviewBudgetTests, GsdConfigTests, SkillTextTests, StandardsToolTests, RulesTests, RulesMainTests), 0 after. The plan's table predates plans 06 and 07; the counts above are what the files held at `307c00d`.

Implicit truthiness operands: 9 before (two `or {}` defaults, one `or []`, one `and` on a list, one docstring filter, four `if scenario.legacy` / `if scenario.exceptions` on bool fields); the first five are now explicit, the four on bool fields were already boolean and stay.

## Helpers Renamed

| Module | Old | New |
| --- | --- | --- |
| `test_gsd_evidence.py` | `evidence_with` | `build_evidence_with` (imported by `test_adoption.py`) |
| `test_gsd_evidence.py` | `evidence` | `run_evidence_gate` |
| `test_gsd_evidence.py` | `git` | `run_git` |
| `test_gsd_evidence.py` | `fresh` | `make_fresh_repo` |
| `test_gsd_evidence.py` | `rejected` | `assert_rejected` |
| `test_gsd_evidence.py` | `accepted` | `assert_accepted` |
| `test_install.py` | `state` | `read_state` |
| `test_install.py` | `fake_git` | `record_git_call` |
| `test_review_budget.py` | `rows` | `read_rows` |
| `test_review_budget.py` | `git` | `run_git` |
| `test_standards.py` | `rule` | `build_rule` |
| `test_standards.py` | `manifest` | `read_manifest` |
| `test_standards.py` | `tool` | `run_tool` |
| `test_adoption.py` | `fixture` | `build_fixture` |
| `test_adoption.py` | `exceptions_file` | `build_exceptions_text` |
| `test_adoption.py` | `excluded` | `build_exclusions` |
| `test_adoption.py` | `owned_files` | `collect_owned_files` |
| `test_adoption.py` | `git` | `run_git` |
| `test_adoption.py` | `tool` | `run_tool` |
| `test_adoption.py` | `cleanup` | `build_cleanup` |
| `test_rules.py` | `flaky` | `raise_on_claude_write` |

`cleanup` (a noun) and `flaky` (an adjective) were not in the plan's table; the task's rule, every helper that does not start with a verb, named them. The one-line docstring in `test_gsd_evidence.py` that names `evidence_with` was updated with it.

## Conditions Left Implicit

None. Every `if`, `elif`, `while` and comprehension condition and every `and`, `or`, `not` operand whose value is not already a boolean is now an explicit comparison:

- `test_gsd_evidence.py` `make_repo`: `(base_files or {})` and `(candidate_files or {})` became `({} if x is None else x)`; iteration is identical for `None` and for `{}`.
- `test_adoption.py` `build_cleanup`: `excluded or []` became `[] if excluded is None else excluded`; the serialized evidence is identical.
- `test_adoption.py` self-check: `positional and ...` became `len(positional) > 0 and ...`.
- `test_adoption.py` self-check: `if ast.get_docstring(node)` became `if ast.get_docstring(node) not in (None, "")`, which keeps exactly the set the truthiness test accepted; `is not None` alone would have admitted an empty docstring.

Operands left as they were, because the value is a bool: `isinstance(...)`, `Path.exists()`, `Path.is_dir()`, `Path.is_file()`, `str.startswith`, `str.endswith`, the `frozen` flag in `test_check_reports_rule_problems`, and the `Scenario.legacy` / `Scenario.exceptions` fields (declared `bool` in the NamedTuple).

## Rules of standards/python.md a Module Still Does Not Meet

| Rule | Location | Why left |
| --- | --- | --- |
| PY-004 (Recommended, 100 columns) | 137 lines between 101 and 120 columns: `test_gsd_evidence.py` 27, `test_install.py` 15, `test_check.py` 5, `test_review_budget.py` 2, `test_gsd.py` 7, `test_skill_text.py` 8, `test_standards.py` 43, `test_adoption.py` 30 | None was written or changed by this plan; each meets the 120 limit the plan's PY-004 task sets, and the plan's 100 target is for lines written or changed. Every line written or changed is within 100 (verified by comparing each line's text against the pre-plan file). |
| PY-008 (Recommended, factories start with `create_`) | `build_evidence_with`, `build_rule`, `build_fixture`, `build_cleanup`, `build_exceptions_text`, `build_exclusions` (this plan); `build_package`, `build_project`, `make_tree`, `make_repo`, `make_fresh_repo`, `make_submodule_source` (earlier) | The plan's own table prescribes `build_`; a mixed `create_` would be less consistent than the house style. |
| PY-008 (verb-noun) | Bare verbs: `install`, `add`, `update`, `check`, `commit`, `read`, `write`, `run`, `reserve`, `digest` | The task's criterion is "starting with a verb", which they meet; they mirror the production command names and are not in the plan's table. |
| PY-013 (Required, `with` for resources) | `tempfile.TemporaryDirectory()` released through `addCleanup(tmp.cleanup)` in `test_gsd_evidence.py:73`, `test_install.py:35`, `test_check.py:40`, `test_review_budget.py:31`, `test_gsd.py:24`, `test_standards.py:127`, `test_adoption.py:137`, `test_rules.py:29` | The unittest lifecycle idiom: cleanup is explicit and deterministic, not `__del__`; the plan forbids a new fixture. |
| PY-014, PY-001 (hints and docstrings on signatures) | Lambdas: `test_gsd_evidence.py:474` (`without`), `test_install.py:293`, `:304` | A lambda cannot carry either; the `# noqa: E731` on line 474 predates this plan. |
| PY-015 (Recommended, dataclasses) | `Scenario(NamedTuple)` in `test_adoption.py` | Deliberate immutable carrier; changing it is outside the plan. |
| PY-017 (Recommended, minimize `continue`) | `test_skill_text.py:156`, `:160`, `:231` | Guard-clause filters in scan loops; Recommended, and restructuring is outside the plan. |
| PY-018 (Required, no public data members) | `MarkdownSectionTests.HEADING`, `REAL_SECTIONS`, `LOOK_ALIKES` in `test_gsd_evidence.py` | UPPER_CASE constants, a separate row of PY-008's table, documented in the class docstring under PY-020; not mutable state. Read strictly, the manual check would flag them. |
| PY-024 (Required, import order) | `test_review_budget.py:6-8`: three `from` imports between `import os` and `import sqlite3`; `test_install.py:388` and `test_check.py:101`: `import shutil` inside a function body | Import order is in none of the plan's tasks; the local imports predate this plan (in `test_install.py` the module already imports `shutil`). The `typing` import added in Task 9.1 sits with the other `from` imports. |
| PY-030 (Required, pytest) | all nine modules use `unittest` | The repository's convention (AGENTS.md); this plan adds no new logic. |
| PY-032 (Required, run ruff and mypy) | not run | Neither `ruff` nor `mypy` is installed on this machine and the rules forbid new dependencies; the suite ran on both interpreters and `gda.py check` exits 0. |

PY-007 (blank lines) was checked and is met in all nine modules. PY-005, PY-006, PY-009, PY-010, PY-012, PY-016, PY-021, PY-022, PY-025, PY-026, PY-027, PY-029 and PY-031 are met or not applicable.

## Deviations from Plan

None that changed what a task required. Four choices inside Task 9.2's "unless one would misdescribe it" and one inside Task 9.3's letter:

1. **[Task 9.2] `evidence` -> `run_evidence_gate`, not `build_evidence`.** The table pairs `evidence, evidence_with` with `build_evidence, build_evidence_with`. The method runs `gda.check_gsd_evidence` and returns its exit code and stderr; `build_evidence` beside `build_evidence_with` (which does build a dict) would tell the reader the opposite of what happens. Commit `c5a94e1`.
2. **[Task 9.2] `rule` -> `build_rule`, not `read_rule`.** The table groups `rule` with `state, rows, manifest` as readers; `rule(rule_id, title, **overrides)` builds a rule section's markdown from scratch. Commit `c5a94e1`.
3. **[Task 9.2] `fake_git` -> `record_git_call`.** The table asks for "a verb-noun name that says what it installs or writes"; the double installs and writes nothing, it records the arguments and reports a successful pull. The name says what it does. Commit `c5a94e1`.
4. **[Task 9.2] Two helpers outside the table renamed.** `cleanup` (nested in `test_adoption.py`) and `flaky` (nested in `test_rules.py`) do not start with a verb; the task's sentence names them even though its table does not. Commit `c5a94e1`.
5. **[Task 9.3] `.format()` templates used more than once kept one home.** `wrong_type`, `not_approved` and `DEMANDED` held a message used two to four times. Inlining each use would have duplicated a 60-character expected message up to four times, against the repository's "one home per format string" invariant; each became a local or constant holding the repeated phrase, interpolated with an f-string. The assertion text is identical and `.format(` is gone. Commit `e0d06c3`.

Also noted: the plan's Task 9.3 says "the seven backslash continuations"; its own table and the files held eight (two in `test_install.py`, four in `test_review_budget.py`, one in `test_standards.py`, one in `test_adoption.py`). All eight went.

## Issues Encountered

- Parenthesized `with` items are documented from Python 3.10. Before relying on them for the 3.9 run, each form was executed on `/usr/bin/python3` 3.9.6 (`with (a, b):`, `with (a as p, b):`, `with (a, b as q):` and longer lists): all parse and run, so the rewrites stayed inside parentheses as the plan asks.
- The first draft of Task 9.1 wrote about 80 docstrings over 100 columns, some over 120; every one was rewritten to one line of at most 100 columns, or a summary and a body where one line could not carry it, before the task was committed.
- The Task 9.2 renames widened 49 lines into the 101 to 120 band; Task 9.3 wrapped each of them to 100 or below, four of them through an `evidence = build_evidence_with(...)` local in the file's existing style.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

The nine test modules meet every rule the plan's tasks name. The remaining items are listed above with their locations; none blocks the pull request.

## Self-Check: PASSED

- `261223-fyc-09-SUMMARY.md` exists at the plan's path.
- Commits `76dd450`, `c5a94e1` and `e0d06c3` exist with the plan's commit subjects; each touched files under `tests/` only.
- After the last task: `python3 -m unittest discover -s tests` ran 212 tests, OK, exit 0; `/usr/bin/python3 -m unittest discover -s tests` ran 212 tests, OK, exit 0; `python3 gda.py check` exit 0.
- The working tree holds only this summary file, uncommitted as instructed; nothing was pushed.

---
*Phase: 261223-fyc*
*Completed: 2026-12-30*
