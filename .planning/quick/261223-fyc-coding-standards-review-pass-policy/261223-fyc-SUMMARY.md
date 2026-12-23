---
phase: 261223-fyc
plan: 01
subsystem: review-policy
tags: [coding-standards, code-review, gsd-evidence, rules, skills, policy]

# Dependency graph
requires:
  - phase: none
    provides: origin/main 720f1bb (PR #29 merged; rules/cpp.md carries invariant 9)
provides:
  - Shared `coding-standards-review` checklist skill (nine checks, four handbook pages, scope and findings rules)
  - `coding-standards-review` registered for `gsd-code-reviewer` in `gda.py` GSD_SKILLS
  - `coding_standards` required field in `gda.py gsd evidence` (exit 1 when missing)
  - `## Coding standards pass` section required in the codex-review engine contract
  - One rule bullet in `rules/core.md` "## File editing" making the pass policy for every adopting repository
  - `rules/cpp.md` authority link repointed to the handbook C++ page (Revision 2.0)
affects: [gsd-code-reviewer, codex-review, PR evidence gate, every repository that adopts rules/core.md, PR #34 (gda.py split, rebases over the two gda.py lines)]

# Tech tracking
tech-stack:
  added: none (standard library only; Python 3.9-compatible)
  patterns: "A required evidence field is pinned three ways: gsd_evidence rejects its absence, the fixture carries it by default, and one test asserts the exit-1 message"

key-files:
  created:
    - skills/coding-standards-review/SKILL.md
  modified:
    - skills/codex-review/SKILL.md
    - gda.py
    - tests/test_gsd_evidence.py
    - tests/test_skill_text.py
    - README.md
    - rules/core.md
    - rules/cpp.md
    - docs/tool-checks.md
    - docs/rules-differences.md

key-decisions:
  - "Owner: the pass enforces the GNUS.AI Software Engineering Handbook page for each language (C++, Dart, Python, TypeScript), not a C++-only standard"
  - "Owner: after the local commits, run the code review, resolve findings, then push and open the draft PR (outside this plan)"
  - "Orchestrator default: rule line lives in rules/core.md (reaches every repository), not the C++ rules block"
  - "Orchestrator default: rules/cpp.md line 5 repointed to the handbook C++ page; the two documentation lines naming the old link corrected in the same, separable commit"
  - "Orchestrator default: scope is added and modified code; base-revision violations are inherited debt, listed separately, never blocking"
  - "Orchestrator default: a standards finding is never Info; Warning, or Critical when it also causes or risks a bug; unaccepted findings withhold APPROVED"
  - "Orchestrator default: one pass inside the existing review call at every depth; no added review round, no added engine invocation"
  - "Orchestrator default: not-applicable is stated explicitly; the engine result is still required"
  - "Orchestrator default: generated and vendored files are skipped"

patterns-established:
  - "Evidence field trio: gda.py gsd_evidence requires it, the write_record fixture carries it by default, one test proves the exit-1 path"

requirements-completed:
  - "CONTEXT change set 1: coding-standards-review skill"
  - "CONTEXT change set 2: codex-review contract"
  - "CONTEXT change set 3: gda.py registration and evidence field"
  - "CONTEXT change set 4: rules/core.md rule line"
  - "CONTEXT change set 5: rules/cpp.md authority link and two doc lines"
  - "CONTEXT change set 6: README skill name and role"
  - "CONTEXT change set 7: tests"
  - "Owner decision: handbook page per language (C++, Dart, Python, TypeScript)"

# Metrics
duration: 9min
completed: 2026-12-23
---

# Quick Task 261223-fyc: Coding-standards review pass (policy) Summary

**A shared `coding-standards-review` checklist (nine checks over the four handbook language pages) now runs inside every code review, is registered for `gsd-code-reviewer`, is required in the codex-review engine contract, and is enforced by a `coding_standards` field that `gda.py gsd evidence` rejects with exit 1 — plus one rule bullet in `rules/core.md` and the C++ authority link repointed to the handbook page.**

## Performance

- **Duration:** 9 min (19:57:51Z to 20:07:04Z, including four full-suite runs at about one minute each)
- **Started:** 2026-12-23T19:57:51Z
- **Completed:** 2026-12-23T20:07:04Z
- **Tasks:** 3 of 3
- **Files modified:** 10 (1 created, 9 modified; 106 insertions, 12 deletions over the base)

## Accomplishments

- New skill `skills/coding-standards-review/SKILL.md`: purpose, standards table (four handbook pages with revisions and how each relates to the C++ standard), the nine-check table copied from CONTEXT with every section number kept, scope and findings rules (never `Info`, not a style preference, inherited debt never blocks, one pass at every depth), recording rules, and the sibling Convergence and PR evidence handoff sentences verbatim. Every rule traces to CONTEXT "Verified standards content for the checklist".
- `gda.py`: `coding-standards-review` added to the `gsd-code-reviewer` tuple only (the other four tuples are untouched); `coding_standards` added to the `gsd_evidence` required-field tuple. Two lines changed in total; open PR #34, which splits `gda.py`, has to carry those two lines when it rebases (not tested here).
- `skills/codex-review/SKILL.md`: step 3 requires the checklist (or its explicit not-applicable statement) in the engine prompt and a `## Coding standards pass` section in the output; a result without that section is not a review; step 5 keeps the validated section and references it as `coding_standards`; the evidence field list carries the new key.
- Three new tests: `test_missing_coding_standards_evidence_fails` (record without the field exits 1 with "missing coding_standards evidence reference"), `test_coding_standards_reference_without_pass_section_fails` (field present, no `## Coding standards pass` section in the body, exits 1) and `test_coding_standards_pass_is_registered_routed_and_recorded` (registration, the names and the section heading in codex-review and the new skill, the four handbook URLs, never-Info, not-a-style-preference). The new skill joins `POINTER_SKILLS`, so the existing one-home and "also read" tests now cover it too.
- `rules/core.md`: exactly one bullet in "## File editing" (every code review applies the shared nine-check `coding-standards-review` skill in the same reviewer call; a review without that pass does not approve the change; the language page governs over the handbook landing page). `## Workflow cost` is untouched and remains the single home of the convergence rules.
- `rules/cpp.md` line 5 now links the handbook C++ page (`...c%2B%2B-coding-standards/`); `docs/tool-checks.md` and `docs/rules-differences.md` name that page as the authority. The superseded 2020 `Coding Standards.md` is named in `rules-differences.md` but linked nowhere outside `.planning/`.

## Task Commits

Each task was committed atomically, with exactly the subject the plan gives:

1. **Task 1: Add the coding-standards pass to every code review** - `b568556` (review skills)
2. **Task 2: Require the coding-standards pass in the shared rules** - `e9c7a83` (rules)
3. **Task 3: Point the C++ standards authority at the handbook page** - `48fa9cb` (rules)

Executed in worktree branch `worktree-agent-a6bc4d74f21f2d7c8`, based on `1c9d010` (the orchestrator's pre-dispatch docs commit on top of origin/main `720f1bb`). `git log 1c9d010..HEAD` shows exactly the three commits above; `git diff --stat 1c9d010..HEAD` lists exactly the ten files in the plan's `files_modified`. Nothing pushed, no PR opened.

## Files Created/Modified

- `skills/coding-standards-review/SKILL.md` - new: the nine-check checklist, four handbook pages, scope, findings and recording rules
- `skills/codex-review/SKILL.md` - four single-replacement edits: prompt requires the pass; absence is not a review; keep and reference the section; field list
- `gda.py` - reviewer tuple gains `coding-standards-review`; evidence tuple gains `coding_standards`
- `tests/test_gsd_evidence.py` - `write_record` gains `coding_standards="body"` and a docstring; new exit-1 test
- `tests/test_skill_text.py` - `HANDBOOK_PAGES` constant; new skill in `POINTER_SKILLS`; new contract test
- `README.md` - skill name on line 79; one role sentence on line 178
- `rules/core.md` - one bullet appended to "## File editing"
- `rules/cpp.md` - authority URL on line 5 repointed to the handbook C++ page
- `docs/tool-checks.md` - expected answer to question 2 is the handbook C++ page
- `docs/rules-differences.md` - names the handbook C++ page as the authority linked from `cpp.md`

## Decisions Made

None beyond the plan - followed plan as specified. Wording and section order of the new skill follow the plan's seven-section order; the HANDBOOK_PAGES constant holds the four full URLs literally so the test pins the exact pages.

## Deviations from Plan

None - plan executed exactly as written. No auto-fixes were needed; every done criterion matched on the first run.

## Verification (real results, exit codes captured directly)

- `python3 gda.py check`: exit 0 (run after each task and once more on the final HEAD).
- Full suite `python3 -m unittest discover -s tests`: `Ran 144 tests in 64.139s` / `OK`, exit 0 on the final committed HEAD (baseline measured before any change: `Ran 142 tests in 56.181s` / `OK`; the two new tests are the only additions). Also run after Task 1 and Task 2: 144 / OK both times.
- Targeted `discover -s tests -k coding_standards -v`: `Ran 2 tests` / `OK`, exit 0; both new tests listed by name.
- Grep gates: `"coding-standards-review"` and `"coding_standards"` each print one non-comment line in `gda.py`; `coding-standards-review` prints one bullet in `rules/core.md`; `Coding%20Standards.md` exits 1 for the three Task 3 files and for `git grep -- . ':!.planning'`; `c%2B%2B-coding-standards/` prints one line per Task 3 file.
- Pointer-skill constraints: the new skill contains no "also read" and none of the ten forbidden phrases (scanned case-insensitively); "Workflow cost" and "rules/core.md" each occur exactly once, in the Convergence sentence.
- `test_convergence_rules_have_one_home` and `test_rules_block_carries_workflow_cost` pass after the `rules/core.md` edit (run targeted).
- No formatter or linter is configured in this repository (no pyproject.toml, setup.cfg, .flake8 or .clang-format), so none was run. CI runs no formatter or linter for this repository either, so formatting was not verified by any tool.
- Python 3.9 compatibility: no 3.9 interpreter exists on this machine (local is 3.14.7). All three edited Python files parse under the 3.9 grammar (`ast.parse(..., feature_version=(3, 9))`), and the new code uses only keyword-default arguments, docstrings, `assertIn` and `for` loops. CI (3.9 on three operating systems and 3.13) is the authoritative runtime check.

## Independent review round 1 and fixes

Engine: Codex `gpt-6.3-astra`, effort `low`, gate `pr` attempt 1 of 2, on revision `5d68b49`. Verdict: CHANGES REQUIRED, 15 findings (1 Critical, 8 Warning, 6 Info). Record: `261223-fyc-REVIEW.md` in this directory.

Disposition of each finding (orchestrator, each checked against source):

| Finding | Disposition | Commit |
|---|---|---|
| CR-01 mandatory pass can be defeated; the gate accepted a bare label | Fixed. `gsd_evidence` requires a `## Coding standards pass` heading in each final record. The skill states its dependency on the calling reviewer instead of asserting precedence, and the `codex-review` Adoption section requires a known-defective fixture for the pass. | `8f8e82d`, `2936ebf`, `75d1130` |
| WR-01 a clean diff had no permitted outcome | Fixed: findings, an explicit no-violations line, or an explicit not-applicable line. | `2936ebf` |
| WR-02 the skill claimed to enforce the whole page | Fixed by stating that the nine checks are the whole pass. Not adopted: routing every Required rule of each page to the engine. The request defines the pass as the nine-item checklist and names the formatter and linter half as separate. | `2936ebf`, `75d1130` |
| WR-03 handbook pytest and mypy rules versus this repository's `unittest` mandate | Fixed by narrowing the rule line to the pass and by keeping test frameworks and tooling out of the nine checks. The owner question (adopt that tooling or record a deviation) stays open and is listed in the PR body. | `2936ebf`, `75d1130` |
| WR-04 new signatures lacked type hints | Fixed: `Optional`, `str`, `bool` and `None` annotations on the three signatures. | `8f8e82d`, `862da29` |
| WR-05 tests did not pin the section name | Fixed: the test pins the section heading in both skills and the not-a-review sentence, and uses the gate's own heading constant. | `862da29` |
| WR-06 rule line pointed at the conflicting landing page | Fixed: the line states that the language page governs over the landing page. | `2936ebf` |
| WR-07 dead-code row had no acceptance path | Fixed: the row says it is an owner checklist item, not a handbook rule, and is cited as a row. | `2936ebf` |
| WR-08 Dart ownership cell widened its page | Fixed to "view models and event/command structs crossing the FFI boundary", here and in CONTEXT. | `2936ebf` |
| IN-01 open PRs need fresh evidence after a policy change | No repository change; stated in the PR body. | none |
| IN-02 `gda.py` line over the column limit | Fixed: tuple wrapped. | `8f8e82d` |
| IN-03 URL literals over 100 columns | Accepted: the URLs are the objects under test and 120 columns is allowed. | none |
| IN-04 "vendored" had no page grounding | Fixed: named as a reviewer convention, not a handbook rule. | `2936ebf` |
| IN-05 Dart cell lead-in imprecise | Fixed: "No Dart release stated." | `2936ebf` |
| IN-06 rule line names a skill the rules block does not install | Fixed: "(installed from GeniusDevAgent)". | `2936ebf` |

Still open after these fixes, for the owner and for the GSD toolkit owner:

- The reviewer agent's own rules (style under Info, test files skipped, early exit when no source files remain) live in the GSD toolkit, which this repository does not control. The pass depends on the calling reviewer's behaviour and is verified at adoption, not by the evidence check alone.
- Whether this repository adopts the handbook's Python tooling (pytest, mypy) or records a deviation. Not enforced by the pass.

After the fixes: `Ran 145 tests` / `OK` and `gda.py check` exit 0, both run by the orchestrator with directly captured exit codes.

## Orchestrator defaults the PR body must carry (proposed, not owner-confirmed)

Listed so the owner can reverse any of them in review. Source: CONTEXT "Orchestrator defaults".

1. **Rule line location: `rules/core.md`, not the C++ rules block the request named.** `core.md` is the section every repository adopts; `cpp.md` reaches only C++ repositories (README line 12). Still one rule line.
2. **C++ authority link: `rules/cpp.md` line 5 repointed to the handbook C++ page.** The owner named that page as the C++ standard; leaving the superseded 2020 file linked would name two conflicting authorities (Revision 1.0 Standard 102 "use exceptions" vs Revision 2.0 section 7.1 `outcome::result<T>`). The two documentation lines are corrected in the same, separable commit.
3. **Pass scope: added and modified code in the diff.** A violation already present at the base revision is inherited debt: listed separately, never blocking.
4. **Findings: never Info.** A violation is a rule violation, not a style preference. `Warning`, or `Critical` when it also causes or risks a bug. An unaccepted finding withholds `gate_verdict: APPROVED`. Acceptance is a fix, or a recorded reason (team-lead approval for a Required rule, a compelling reason for a Recommended rule).
5. **One pass inside the existing review call, at every depth** (quick, standard, deep). No added review round, no added engine invocation.
6. **Not applicable is stated, never implied.** A diff with no covered-language source records the reason; the engine result is still required.
7. **Generated and vendored files are skipped.** Generated files by handbook rule; vendored trees as a reviewer convention.
8. **The gate requires the pass section, not only the field** (review round 1, CR-01). This goes beyond the request's wording, "add a coding_standards field", to meet its stated purpose. Commit `8f8e82d` stands alone so the owner can drop it.
9. **The pass is exactly the nine checks.** Test frameworks, layout and tooling stay with each project's own instructions and tools.
10. **The rule line mandates the pass, not the whole handbook page.**

Details: CONTEXT, "Corrections from independent review round 1".

## Issues Encountered

None.

## User Setup Required

None for this plan. Consumers adopt through the existing workflow after the PR merges: `python3 gda.py update`, then `gda.py gsd configure .` (adds the new `global:coding-standards-review` registration) and `gda.py rules update <project>` (rules block) in each project.

## Next Phase Readiness

- Per the owner decision, the next steps are outside this plan: run the code review on the branch and resolve its findings, then push and open the draft PR for independent owner approval (policy change, submitted separately from any implementation PR).
- Open PR #34 ("Split gda.py into one module per job") will rebase over the two `gda.py` lines; the diff there is two lines.

## Self-Check: PASSED

All ten files listed under "Files Created/Modified" exist on disk; all three task commits (`b568556`, `e9c7a83`, `48fa9cb`) exist with the exact subjects the plan gives; `git status` shows only this SUMMARY as untracked (the orchestrator commits the docs artifacts).

---
*Phase: 261223-fyc*
*Completed: 2026-12-23*
