---
phase: 261223-fyc
plan: 05
subsystem: testing
tags: [coding-standards, standards-package, adoption, installer, managed-rules, evidence-gate, submodule, generated-source, unittest, python-3.9]

# Dependency graph
requires:
  - phase: 261223-fyc-02
    provides: standards_tool.py (resolve, check) and the installer layout that copies standards/*.md and manifest.json beside the skill and never the snapshots
  - phase: 261223-fyc-04
    provides: rules/core.md with the Engineering standards section, rules/cpp.md with the ARCH-001 to ARCH-009 labels and the pointer to the CPP rules, and the README rollout that names GAIB and GCS
provides:
  - tests/test_adoption.py, six tests over one scenario table of the ten kinds of project the owner named, GAIB and GCS among them
  - end-to-end proof that install, rules add, rules check, resolve from both installed skill folders and uninstall work for every kind of project, on Python 3.14 and 3.9
  - proof that rules update is idempotent and that no rules command modifies a file the project owns
  - proof that the evidence gate demands a generated source file unless it is excluded with a reason and never demands a submodule's path
  - one recorded product defect: the README's rollout command `standards_tool.py check --repo <project>` cannot pass from an installed copy
affects: [261223-fyc-02 standards_tool.py check and gda.py installer, README rollout section, every adopting repository's verification step]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - adoption fixtures carry no rules/ folder: an adopting project receives the invariants in its AGENTS.md block and never has a checkout of this repository
    - a step the product fails is a test of its own, marked expectedFailure with the defect in its docstring, so it can neither skip nor mask the proofs around it

key-files:
  created:
    - tests/test_adoption.py
  modified: []

key-decisions:
  - "The check --repo step (plan bullet 5) is two tests of its own, not a step inside the walkthrough: a failure there ends the subTest before the uninstall proof, and an expectedFailure over the whole walkthrough would mask install, add and resolve regressions"
  - "The exit-0 half of bullet 5 is @unittest.expectedFailure with the defect in its docstring; it becomes an unexpected success, which fails the suite, the moment the product is fixed"
  - "resolve runs from both installed skill folders, .claude and .agents, since both are distribution targets; check runs from the Claude Code folder, the path the README gives"
  - "The evidence-gate fixture imports POLICY and evidence_with from tests/test_gsd_evidence.py and writes the same frontmatter its write_record method writes, since a method cannot be imported"
  - "The exceptions scenario cites CPP-002 (a real rule) and the broken variant cites CPP-999 (no rule), so the exit-0 and exit-1 halves of bullet 5 are both exercised on the project kind the owner named"

patterns-established:
  - "Scenario table as a NamedTuple: languages, sections, submodule, generated, exceptions, legacy; one row per kind, the owner's examples first"

requirements-completed:
  - "Owner section 18: verify both distribution paths with temporary fixture repositories for each kind of project"
  - "Owner section 17: distribution, generated and vendored file handling, submodule ownership, preservation of unrelated files"

# Metrics
duration: 10min
completed: 2026-12-24
---

# Quick Task 261223-fyc Plan 05: Adoption scenarios Summary

**Both distribution paths are proved end to end on fixture projects of each kind the owner named, on Python 3.14 and 3.9; the proof found that the README's final rollout command, `standards_tool.py check --repo <project>`, can never pass from an installed copy, which is recorded as an expected failure rather than made green.**

## Performance

- **Duration:** 10 min (635 s)
- **Started:** 2026-12-24T02:16:45Z
- **Completed:** 2026-12-24T02:27:20Z
- **Tasks:** 1 of 1
- **Files modified:** 1 created (434 insertions); nothing else in the repository changed

## Accomplishments

- `tests/test_adoption.py` holds one scenario table of ten rows: GAIB (C++ and Dart with a `cmaketemplate` submodule and generated Dart, sections `core,cpp`) and GCS (Python only with legacy violations, sections `core`), the owner's examples as the README gives them, then C++ only, Dart only, Python only, TypeScript only, mixed without C++, with existing project exceptions, with a Git submodule, and with generated source.
- `test_fresh_adoption_of_both_paths` walks every row: install this repository's real skills into a temporary home (both skill folders hold the tool and exactly the nine standards files, no `standards/sources`); `rules_add` keeps the project's own `AGENTS.md` text, puts `@AGENTS.md` above the project's own `CLAUDE.md` text, and writes a block with `## Engineering standards` and `standards_tool.py resolve`; a `cpp` project's block has the nine `ARCH` labels, the `CPP` pointer and the `C++` heading and not the restated `nullptr` bullet, a project without `cpp` has neither the labels nor the heading; `rules_check` exits 0; `resolve --languages ... --review --repo` exits 0 from both skill folders and lists `coding-standards.md`, one file per language, `review-checklist.md`, no other language and the exceptions file only when the project has one; uninstall removes the tool and the standards from both folders and leaves `AGENTS.md` and `CLAUDE.md` byte for byte as adoption left them.
- `test_update_twice_leaves_the_block_and_never_touches_project_files`: after the first `rules_add`, a second `rules_update` leaves `AGENTS.md` byte for byte unchanged; a hand edit inside the block makes `rules_check` exit 1; every other file the project owns, including the legacy-violation files, `standards-exceptions.json` and `.gitmodules`, keeps its bytes through add, update and check.
- `test_evidence_gate_demands_generated_source_and_never_the_submodule`: a pull request that changes a handwritten file, a generated file and a submodule's commit passes only with both files in `cleanup.reviewed_in_full`, or the handwritten file reviewed and the generated one in `cleanup.excluded` with a reason; each rejection names the file that is missing; the submodule's path appears in no record and in no rejection, and the fixture's diff is asserted to contain it.
- `test_module_is_python_39_syntax_with_hints_and_docstrings`: the module parses with `feature_version=(3, 9)`, every signature is fully hinted and every test has a docstring.
- `test_check_repo_names_an_exception_whose_rule_does_not_exist`: the installed tool's `check --repo` exits 1 and names `standards-exceptions.json: exceptions[0]: rule CPP-999 does not exist`.

## Task Commits

1. **Task 5.1: adoption scenarios** - `f83d296` (tests: prove standards adoption on fixture projects of each kind)

No planning artifact is committed and no STATE.md or ROADMAP.md exists, as the orchestrator directed.

## Files Created/Modified

- `tests/test_adoption.py` - the scenario table, the fixture builders (project, submodule source), the six tests; 434 lines, standard library only.

## Decisions Made

- The `check --repo` step is two tests of its own. The first run, with the step inline as the plan lists it, failed at that step for all nine scenarios that reached it, and the subTest ended there, so the uninstall proof was never reached. Moving the step out keeps every assertion the plan lists and keeps the uninstall proof independent of the product defect.
- The exit-0 half is `@unittest.expectedFailure`. The plan's constraint allows "leave that test failing or mark it expectedFailure with the reason"; a hard failure turns both full-suite runs red and buries every other signal, while the marker keeps `expected failures=1` in every run and names the defect in the docstring. Once the product is fixed the test reports an unexpected success, which fails the suite until the decorator is removed.
- Fixtures carry no `rules/` folder. `coding-standards.md` states the invariants' "one home is the block itself, `rules/cpp.md` in this repository, which the installer writes into a project's agent instructions", the fleet updater commits only `AGENTS.md`, and the plan says a project has no checkout of this repository.

## Deviations from Plan

1. **Bullet 5 lives in two tests, not in the walkthrough.** `test_check_repo_names_an_exception_whose_rule_does_not_exist` (exits 1 naming the entry) and `test_check_repo_accepts_an_adopting_project` (exits 0, expected failure). Every assertion the plan lists for the bullet is made; the walkthrough carries bullets 1, 2, 3, 4 and 6. Why: see Decisions Made.
2. **The exit-0 half is marked expectedFailure.** Why: see Decisions Made. The failing output is in the next section.
3. **`resolve` runs from both skill folders.** The plan says "from the installed skill folder"; the README names both `~/.claude/skills/` and `~/.agents/skills/` as installation targets, so both installed copies are exercised. Cost: one more subprocess per scenario.
4. **The evidence record is written by a module-level `write_review`.** `tests/test_gsd_evidence.py` builds its record in a `write_record` method, which cannot be imported; the frontmatter is the same and `POLICY` and `evidence_with` are imported from that module. `standards_version` is read from the real package through `gda.approved_standards_version()` instead of mocked, since the real package now exists.

No auto-fix was made to any product file; `gda.py`, `standards_tool.py`, `standards/`, `rules/`, `skills/` and every other test are untouched.

## Product defect found by a test

**The README's rollout verification cannot pass from an installed copy.** README lines 180 to 186 tell an adopting project to run `python3 ~/.claude/skills/coding-standards-review/standards_tool.py check --repo <project>` and promise that it "validates the installed package and the project's `standards-exceptions.json`". From an installed copy it exits 1 for every project, whatever its languages or exceptions file.

Reproduction (temporary home only; the real home folder is never touched):

```sh
REPRO=$(mktemp -d); mkdir -p "$REPRO/home" "$REPRO/project"
python3 -c "import sys, pathlib; sys.path.insert(0, '.'); import gda; gda.install(gda.ROOT, pathlib.Path(sys.argv[1]), False, {}, False)" "$REPRO/home"
python3 "$REPRO/home/.claude/skills/coding-standards-review/standards_tool.py" check --repo "$REPRO/project"; echo "exit=$?"
```

Output: 175 lines, exit 1. First lines, last line:

```
standards/sources/cpp.txt: missing
standards/sources/dart.txt: missing
standards/sources/python.txt: missing
standards/sources/typescript.txt: missing
standards/sources/handbook.txt: missing
standards/coding-standards.md: line 322: coverage row 'Preferred contributor guidelines' is not a section of the source page
... 168 more "coverage row '...' is not a section of the source page" lines, through standards/typescript.md line 649 ...
rules/cpp.md: missing, so ARCH-001, ARCH-002, ARCH-003, ARCH-004, ARCH-005, ARCH-006, ARCH-007, ARCH-008, ARCH-009 cannot be confirmed
```

For contrast, the same tool against this repository's own package prints `standards: ok`, exit 0, which is why `gda.py check` is green: it passes `--repo` this repository, which has `standards/sources/` and `rules/cpp.md`.

Two independent causes, both outside this plan's file list, so neither is fixed here:

1. **The installer and `check` disagree about what a package is.** `gda._standards_files` installs `standards/*.md` and `manifest.json` and, by decision in plan 02, never the snapshots ("snapshots never install"). `standards_tool.check` always runs `snapshot_problems` (every snapshot must exist with its hash) and `coverage_problems` (every coverage row must match a section of its snapshot), so the five `sources/*.txt: missing` lines and the 169 cascading coverage lines are produced by the installed layout itself. `resolve` needs only the documents and the manifest, which is why the skill's own loading path works.
2. **`arch_problems` with `--repo` demands `<repo>/rules/cpp.md`.** Plan 02's summary states it as designed: "With `--repo`, every `ARCH-NNN` named anywhere in the standards must appear in the repository's `rules/cpp.md`." That is right for this repository, the source of the block, and wrong for an adopting project, which receives the invariants inside its `AGENTS.md` block and has no `rules/` folder; the README says of GCS that it "does not receive the `ARCH` invariants", yet the command demands a C++ rules file of it. With cause 1 fixed, every project would still fail on this line.

Where a fix belongs, for the owner to choose: either install the snapshots, or have `check` validate snapshots and coverage only when `sources/` is present (an installed copy) and run `arch_problems` only for the package's own repository or against the labels in the `AGENTS.md` block; README lines 183 to 186 then need to match. No data is lost and nothing else is affected: `resolve`, `rules add`, `rules update`, `rules check` and the evidence gate are all proven working by the same run.

## Issues Encountered

- My own fixture bug, fixed before the commit: the first run built the submodule *source* repository under the submodule's parent path (`thirdparty/lib-source`), which does not exist, and the two `Git submodule` subTests raised `FileNotFoundError`. `make_submodule_source` now uses the last path component. That is the only error in the first run's log that is not the product defect above.
- Under `@unittest.expectedFailure`, a failing `subTest` is absorbed into the one expected failure on both interpreters and the loop continues, so the marker covers all ten rows of the exit-0 test without ten separate reports.

## Verification Results

Real results, run from the worktree root, exit codes captured directly.

| Check | Result |
|---|---|
| `python3 -m unittest discover -s tests -k adoption -v` (3.14.7) | `Ran 6 tests in 7.292s`, `OK (expected failures=1)`, exit 0; every subTest of the walkthrough passed for all ten scenarios |
| Same command, first run before the restructure | `FAILED (failures=9, errors=2)`, exit 1; the 9 failures are all the `check --repo` step with the 175-line output above, the 2 errors are my fixture bug |
| `python3 -m unittest discover -s tests` (3.14.7) | `Ran 201 tests in 123.678s`, `OK (expected failures=1)`, exit 0 |
| `/usr/bin/python3 -m unittest discover -s tests` (3.9.6) | `Ran 201 tests in 102.630s`, `OK (expected failures=1)`, exit 0 |
| `python3 gda.py check` | exit 0, no output |
| `ast.parse(source, feature_version=(3, 9))` on `tests/test_adoption.py` under 3.9.6 | parses; 22 function definitions |
| Files under `standards/`, `gda.py`, `standards_tool.py`, `rules/`, `skills/`, other tests | untouched (`git show --stat f83d296`: one file) |
| Pushed, PR opened, `gda.py install` or `update` against the real home | none |

### The real home folder's skill folders, before and after the suite

Listed read-only with `ls -laR` into a file before the first test run and after the last; `diff` of the two listings: identical (684 lines each). A marker file was touched before the first run; `find ~/.claude/skills ~/.agents/skills -newer <marker>` after the last run printed nothing. `coding-standards-review` occurs in neither listing.

Top level, before and after the same:

- `~/.claude/skills`: 73 folders (architecture-memory, architecture-review, codex-review, gnus-standup, gsd-add-tests, gsd-ai-integration-phase, gsd-audit-fix, gsd-audit-milestone, gsd-audit-uat, gsd-autonomous, gsd-capture, gsd-cleanup, gsd-code-review, gsd-complete-milestone, gsd-config, gsd-consistency-review, ...), plus `.DS_Store`; no `coding-standards-review`.
- `~/.agents/skills`: architecture-memory, architecture-review, codex-review, find-skills, gnus-standup, gsd-consistency-review, pending-reviews, security-audit; no `coding-standards-review`.

The suite's installs go to a `TemporaryDirectory` home under `/private/var/folders/.../T/`, and each is removed by `addCleanup`.

## Known Stubs

None. Every fixture is built from real files of this repository; no placeholder text, no empty data path. The one expected failure is a recorded product defect, not a stub.

## Self-Check: PASSED

- `tests/test_adoption.py` exists in the worktree and in commit `f83d296` (434 insertions, no deletions, no other file).
- `git log --oneline --all` finds `f83d296 tests: prove standards adoption on fixture projects of each kind`.
- Both full-suite runs and `gda.py check` were run after the restructure and before the commit; the committed file is the file that produced them.
