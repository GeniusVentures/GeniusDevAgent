---
phase: 261223-fyc
plan: 01-09
subsystem: review-policy
tags: [coding-standards, code-review, gsd-evidence, rules, skills, policy]

# Dependency graph
requires:
  - phase: none
    provides: origin/main 720f1bb (PR #29 merged; rules/cpp.md carries invariant 9)
provides:
  - A version-controlled standards package under `standards/`: eight documents, 314 rules with stable IDs, a manifest and the handbook snapshots
  - `standards_tool.py`, installed beside the standards, for offline selective loading, validation, the rule index and the upstream check
  - `coding-standards-review` as a loader and procedure with no rule text, registered for the GSD planner, plan checker, executor, verifier and code reviewer
  - The coding-standards pass in every code review, enforced by a `coding_standards` field, a `## Coding standards pass` section and a structured evidence block that `gda.py gsd evidence` validates
  - The managed rules reference the installed standards instead of restating them; the C++ authority link points at the handbook page, Revision 2.0
  - The full-file cleanup, review and autonomy rules as `CLEAN`, `REV` and `AUTO` rules
  - This repository's approved pytest and mypy exceptions in `standards-exceptions.json`
  - One owner-authorized review budget extension per gate through the launcher's `--extension`
  - The file-level cleanup policy applied to every Python file this change touches, in behavior-preserving commits
  - Corrections from two same-model reviews of the complete diff, twenty-six confirmed findings, and five docstrings corrected after an equivalence check of the cleanup
affects: [gsd-code-reviewer, gsd-planner, gsd-plan-checker, gsd-executor, gsd-verifier, codex-review, architecture-review, PR evidence gate, every repository that adopts rules/core.md, PR #34 (gda.py split, has to carry the gda.py changes when it rebases)]

# Tech tracking
tech-stack:
  added: "ruff 0.17.8, the repository's formatter and linter: a development tool only, pinned in CI; gda.py and standards_tool.py stay standard library only, Python 3.9-compatible"
  patterns: "A required evidence field is pinned three ways: gsd_evidence rejects its absence, the fixture carries it by default, and one test asserts the exit-1 message"

key-files:
  created:
    - skills/coding-standards-review/SKILL.md
    - standards/coding-standards.md
    - standards/cpp.md
    - standards/dart.md
    - standards/python.md
    - standards/typescript.md
    - standards/review-checklist.md
    - standards/cleanup.md
    - standards/autonomy.md
    - standards/manifest.json
    - standards/sources
    - standards_tool.py
    - standards-exceptions.json
    - tests/test_standards.py
    - tests/test_adoption.py
    - pyproject.toml
    - tests/test_tooling.py
  modified:
    - .github/workflows/ci.yml
    - AGENTS.md
    - tests/test_fleet_update.py
    - skills/codex-review/SKILL.md
    - skills/codex-review/review_budget.py
    - skills/architecture-review/SKILL.md
    - skills/architecture-review/references/gsd-review-playbook.md
    - gda.py
    - tests/test_gsd_evidence.py
    - tests/test_skill_text.py
    - tests/test_install.py
    - tests/test_check.py
    - tests/test_review_budget.py
    - tests/test_gsd.py
    - tests/test_rules.py
    - README.md
    - docs/tool-paths.md
    - rules/core.md
    - rules/cpp.md
    - docs/tool-checks.md
    - docs/rules-differences.md

key-decisions:
  - "Owner: the pass enforces the GNUS.AI Software Engineering Handbook page for each language (C++, Dart, Python, TypeScript), not a C++-only standard"
  - "Owner: after the local commits, run the code review, resolve findings, then push and open the draft PR (outside this plan)"
  - "Owner, scope extension of 2026-12-23: keep the requirement in rules/core.md, the C++ Revision 2.0 reference, the section validation and its tests; require the pass without imposing every handbook tooling rule; keep Python 3.9+, unittest and the standard library; document the pytest and mypy exceptions; preserve the effort and budget policies"
  - "Owner, scope extension: one further independent review attempt through the approved extension mechanism; commit, push and open a PR against main; no merge, no self-approval"
  - "Owner, 2026-12-29: commits on this branch need not be signed, after commit signing through 1Password had blocked every commit. They are made through a one-off option and the global configuration is not changed."
  - "Orchestrator: the rule line lives in rules/core.md, which every repository adopts; it was a proposal and the owner approved it in the extension"
  - "Orchestrator: rules/cpp.md line 5 points at the handbook C++ page; approved in the extension"
  - "Orchestrator: TEST and DOC are reserved namespaces with no rule, because each cross-cutting testing and documentation requirement already has one home in REV, CLEAN or AUTO"
  - "Orchestrator: a principle the handbook states without a label is Recommended, never Required; an unlabelled imperative sentence is Required"
  - "Orchestrator: the standards tool lives at the repository root and is installed beside the standards, so one default path serves the checkout and both installed layouts"
  - "Orchestrator: an exception counts only when the project's exceptions file held it at the base revision"
  - "Orchestrator: the first-round limits (added and modified lines only; generated and vendored files skipped; the unused-parameter exception) are replaced by the owner's full-file cleanup policy"
  - "Owner, 2026-12-30: review the complete change against the original requirements, the approved architecture and the standards; complete every incomplete requirement and fix defects at their root; make routine decisions autonomously; do not weaken tests, standards, review requirements or evidence checks, add review gates or reset review budgets; keep the pull request in draft and do not claim completion"
  - "Orchestrator, completion pass: ruff 0.17.8 is the repository's formatter and linter at 100 columns, a development tool pinned in CI; the five Python files no change had touched are a debt baseline, excluded until a change touches them (AUTO-003, AUTO-004, AUTO-006)"
  - "Orchestrator, completion pass: the evidence block is bound to what it claims, and a finding left standing is accepted only by an approved exception or an approval of a kind its rule names (AUTO-003)"
  - "Orchestrator, completion pass: fixture repositories are kept out of the machine's git configuration by one helper that replaces the environment of the test process"
  - "Orchestrator, completion pass: the closed vocabularies are enums, as PY-010 requires; their constants are the tuples derived from them"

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
  - "Owner scope extension, sections 3 to 18: the standards package and its identifiers, local-first loading, distribution and versioning, the cleanup policy, tool evidence, manual review, engine integration, findings and evidence, autonomy, ownership, exceptions, regression tests and adoption fixtures"

# Metrics
duration: 9min
status: incomplete
---

# Quick Task 261223-fyc: Coding-standards review pass (policy) Summary

**A shared `coding-standards-review` checklist (nine checks: eight from the four handbook language pages, plus dead code) now runs inside every code review, is registered for `gsd-code-reviewer`, is required in the codex-review engine contract, and is enforced by a `coding_standards` field and a `## Coding standards pass` section that `gda.py gsd evidence` rejects without, with exit 1 — plus one rule bullet in `rules/core.md` and the C++ authority link repointed to the handbook page.**

**Status: incomplete.** The implementation and the local verification are done through the completion pass of 2026-12-30, which the section with that name records; the product code head is `4e241df` and one test fixture follows in `7a61b53`. One requirement is not satisfied: an independent review of the code after `c245be5`. Its budget is exhausted and its one authorized attempt ended without a verdict, so the pull request stays a draft.

## Performance

Execution of the plan only, at `5d68b49`, before any review round. Later changes are in the review sections below.

- **Duration:** 9 min (19:57:51Z to 20:07:04Z, including four full-suite runs at about one minute each)
- **Started:** 2026-12-23T19:57:51Z
- **Completed:** 2026-12-23T20:07:04Z
- **Tasks:** 3 of 3
- **Files modified:** 10 (1 created, 9 modified; 106 insertions, 12 deletions over the base at that point)

## Accomplishments

- New skill `skills/coding-standards-review/SKILL.md`: purpose, standards table (four handbook pages with revisions and how each relates to the C++ standard), the nine-check table copied from CONTEXT with every section number kept, scope and findings rules (never `Info`, not a style preference, inherited debt never blocks, one pass at every depth), recording rules, and the sibling Convergence and PR evidence handoff sentences verbatim. Every rule traces to CONTEXT "Verified standards content for the checklist".
- `gda.py`: `coding-standards-review` added to the `gsd-code-reviewer` tuple only (the other four tuples are untouched); `coding_standards` added to the `gsd_evidence` required-field tuple. After review rounds 1 and 2 four places change in total (the tuple, the field, the heading constant with `has_markdown_section`, and the section check); open PR #34, which splits `gda.py`, has to carry them when it rebases (not tested here).
- `skills/codex-review/SKILL.md`: step 3 requires the checklist (or its explicit not-applicable statement) in the engine prompt and a `## Coding standards pass` section in the output; a result without that section is not a review; step 5 keeps the validated section and references it as `coding_standards`; the evidence field list carries the new key.
- Six new tests: `test_missing_coding_standards_evidence_fails` (record without the field exits 1 with "missing coding_standards evidence reference"), `test_coding_standards_reference_without_pass_section_fails` (field present, no `## Coding standards pass` section in the body, exits 1), `test_quoted_pass_heading_does_not_pass_the_gate` (the heading exists only inside a code fence, exits 1), `test_has_markdown_section_accepts_a_real_section` and `test_has_markdown_section_rejects_look_alikes` (the gate's heading check), and `test_coding_standards_pass_is_registered_routed_and_recorded` (registration, the names and the section heading in codex-review and the new skill, the four handbook URLs, never-Info, not-a-style-preference). The new skill joins `POINTER_SKILLS`, so the existing one-home and "also read" tests now cover it too.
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
- `skills/codex-review/SKILL.md` - six edits: prompt requires the pass; absence is not a review; keep and reference the section; field list; the paragraph on what the gate verifies names the field and the section; the Adoption section names the two fixtures for the pass
- `gda.py` - reviewer tuple gains `coding-standards-review`; evidence tuple gains `coding_standards`; `strip_code_and_comments`, `has_markdown_section` and the heading constant feed the section check in `gsd_evidence`
- `tests/test_gsd_evidence.py` - `write_record` gains `coding_standards`, `pass_text`, annotations and a docstring; three gate-level exit-1 tests; `MarkdownSectionTests` with fifteen real sections and nineteen look-alikes
- `tests/test_skill_text.py` - `HANDBOOK_PAGES` constant; new skill in `POINTER_SKILLS`; new contract test
- `README.md` - skill name on line 79; role sentence on line 178; line 208 states the section the gate requires
- `rules/core.md` - one bullet appended to "## File editing"
- `rules/cpp.md` - authority URL on line 5 repointed to the handbook C++ page
- `docs/tool-checks.md` - expected answer to question 2 is the handbook C++ page
- `docs/rules-differences.md` - names the handbook C++ page as the authority linked from `cpp.md`

## Decisions Made

None beyond the plan in the execution itself - it followed the plan as specified. Wording and section order of the new skill follow the plan's seven-section order; the HANDBOOK_PAGES constant holds the four full URLs literally so the test pins the exact pages. The two independent review rounds that followed changed more; both are recorded below.

## Deviations from Plan

None in the execution - the plan was executed exactly as written, with no auto-fixes, and every done criterion matched on the first run. Changes made afterwards came from independent review rounds 1 and 2, not from the execution, and are recorded below.

## Verification (real results, exit codes captured directly)

- `python3 gda.py check`: exit 0 (run after each task and once more on the final HEAD).
- Full suite `python3 -m unittest discover -s tests`: `Ran 144 tests in 64.139s` / `OK`, exit 0 on the final committed HEAD (baseline measured before any change: `Ran 142 tests in 56.181s` / `OK`; the two new tests are the only additions). Also run after Task 1 and Task 2: 144 / OK both times.
- Targeted `discover -s tests -k coding_standards -v`: `Ran 2 tests` / `OK`, exit 0; both new tests listed by name.
- Grep gates: `"coding-standards-review"` and `"coding_standards"` each print one non-comment line in `gda.py`; `coding-standards-review` prints one bullet in `rules/core.md`; `Coding%20Standards.md` exits 1 for the three Task 3 files and for `git grep -- . ':!.planning'`; `c%2B%2B-coding-standards/` prints one line per Task 3 file.
- Pointer-skill constraints: the new skill contains no "also read" and none of the ten forbidden phrases (scanned case-insensitively); "Workflow cost" and "rules/core.md" each occur exactly once, in the Convergence sentence.
- `test_convergence_rules_have_one_home` and `test_rules_block_carries_workflow_cost` pass after the `rules/core.md` edit (run targeted).
- No formatter or linter is configured in this repository (no pyproject.toml, setup.cfg, .flake8 or .clang-format), so none was run. CI runs no formatter or linter for this repository either, so formatting was not verified by any tool.
- Python 3.9 compatibility: `/usr/bin/python3` (3.9.6, Xcode) runs the full suite, `Ran 148 tests` / `OK`, and so do 3.11.6 and 3.14.7. The execution-time report said no 3.9 interpreter existed on this machine; that was wrong, and so were later revisions of this record. The 3.9 and 3.11 runs matter: 3.14 defers evaluating annotations, so it would not catch a name that is used only in an annotation. CI remains the 3.9 check for the other operating systems.

## Independent review round 1 and fixes

Engine: Codex `gpt-6.3-astra`, effort `low`, gate `pr` attempt 1 of 2, on revision `5d68b49`. Verdict: CHANGES REQUIRED, 15 findings (1 Critical, 8 Warning, 6 Info). Record: `261223-fyc-REVIEW.md` in this directory.

Disposition of each finding (orchestrator, each checked against source):

| Finding | Disposition | Commit |
|---|---|---|
| CR-01 mandatory pass can be defeated; the gate accepted a bare label | Fixed. `gsd_evidence` requires a `## Coding standards pass` heading in each final record. The skill states its dependency on the calling reviewer instead of asserting precedence, and the `codex-review` Adoption section requires a known-defective fixture for the pass. | `8f8e82d`, `2936ebf`, `75d1130` |
| WR-01 a clean diff had no permitted outcome | Fixed: findings, an explicit no-violations line, or an explicit not-applicable line. | `2936ebf` |
| WR-02 the skill claimed to enforce the whole page | Fixed by stating that the nine checks are the whole pass. Not adopted: routing every Required rule of each page to the engine. The request defines the pass as the nine-item checklist and names the formatter and linter half as separate. | `2936ebf`, `75d1130` |
| WR-03 handbook pytest and mypy rules versus this repository's `unittest` mandate | Fixed by narrowing the rule line to the pass and by keeping test frameworks and tooling out of the nine checks. The owner question (adopt that tooling or record a deviation) stayed open at that point and is carried for the PR body by item 14 below. | `2936ebf`, `75d1130` |
| WR-04 new signatures lacked type hints | Fixed: `Optional`, `str` and `None` annotations on the three signatures. | `8f8e82d`, `862da29` |
| WR-05 tests did not pin the section name | Fixed: the test pins the section heading in both skills and the not-a-review sentence, and uses the gate's own heading constant. | `862da29` |
| WR-06 rule line pointed at the conflicting landing page | Fixed: the line states that the language page governs over the landing page. | `2936ebf` |
| WR-07 dead-code row had no acceptance path | Fixed: the row says it is an owner checklist item, not a handbook rule, and is cited as a row. | `2936ebf` |
| WR-08 Dart ownership cell widened its page | Fixed to "view models and event/command structs crossing the FFI boundary", here and in CONTEXT. | `2936ebf` |
| IN-01 open PRs need fresh evidence after a policy change | No repository change; carried for the PR body by item 15 below. | none |
| IN-02 `gda.py` line over the column limit | Fixed: tuple wrapped. | `8f8e82d` |
| IN-03 URL literals over 100 columns | Accepted: the URLs are the objects under test and 120 columns is allowed. | none |
| IN-04 "vendored" had no page grounding | Fixed: named as a reviewer convention, not a handbook rule. | `2936ebf` |
| IN-05 Dart cell lead-in imprecise | Fixed: "No Dart release stated." | `2936ebf` |
| IN-06 rule line names a skill the rules block does not install | Fixed: "(installed from GeniusDevAgent)". | `2936ebf` |

Still open after these fixes, for the owner and for the GSD toolkit owner:

- The reviewer agent's own rules (style under Info, test files skipped, early exit when no source files remain) live in the GSD toolkit, which this repository does not control. The pass depends on the calling reviewer's behaviour and is verified at adoption, not by the evidence check alone.
- Whether this repository adopts the handbook's Python tooling (pytest, mypy) or records a deviation. Not enforced by the pass.

After the round 1 fixes: `Ran 145 tests` / `OK` and `gda.py check` exit 0, both run by the orchestrator with directly captured exit codes.

## Independent review round 2 and fixes

Engine: Codex `gpt-6.3-astra`, effort `low`, gate `pr` attempt 2 of 2, on revision `c245be5`. Verdict: CHANGES REQUIRED, eight new findings (0 Critical, 5 Warning, 3 Info). On the fifteen round 1 findings, the review's disposition table marks nine resolved or accepted, four resolved with a residual (CR-01, WR-02, WR-05, WR-07) and two more with a residual note (WR-03, IN-01); those residuals became the round 2 findings. The record is the same `261223-fyc-REVIEW.md`, round 2 section.

**The external review budget for this gate is exhausted.** The fixes below were made after the last permitted engine run, so the engine has not re-verified them. The review record still says CHANGES REQUIRED for `c245be5`, and the merge gate stays blocked until the owner authorizes another review attempt or accepts the fixes in the PR.

| Finding | Disposition |
|---|---|
| R2-WR-01 the gate check was a line-prefix match; README overstated it | Fixed in code. `has_markdown_section` in `gda.py` requires a `## Coding standards pass` heading at column 0 outside code fences and HTML comments, followed by a line that is neither blank nor a rule before the next heading of the same or higher level. A suffix after the heading, such as the ` (round 2)` the engine writes, is accepted; a longer word such as `passed` is not. `MarkdownSectionTests` covers fifteen real sections and nineteen look-alikes, and one gate-level test sends a quoted heading through `gsd_evidence`. README unchanged, because it is now accurate. |
| R2-WR-02 adoption demonstration covered only part of the reviewer behaviour | Fixed: the `codex-review` Adoption section names two fixtures (known-defective, and one with no covered-language source); the skill names both. |
| R2-WR-03 dead-code check contradicted the "drawn from the handbook" claim | Fixed: eight checks from the handbook plus the owner's dead-code check, in the skill, its description, `rules/core.md` and README; findings cite a handbook section or a checklist row; an owner checklist item is accepted by a fix or a stated reason. |
| R2-WR-04 records said commit `8f8e82d` could be dropped alone | Fixed in CONTEXT and here (item 8 below). It cannot: two test files read the heading constant, and that commit also carries the tuple wrap, the README sentence and the `write_record` annotations. |
| R2-WR-05 the PR-body list omitted material decisions | Fixed: items 11 to 15 below. |
| R2-IN-01 test pinned a fragment of the rejection rule | Fixed: pins the clause with its consequence, and asserts the heading constant's value. |
| R2-IN-02 record inventories described the round 1 tree | Fixed: CONTEXT carries a note on the three narrowed cells and updated change-set counts; the inventories here describe the final tree or say which revision they describe. |
| R2-IN-03 three blank lines before the new constant | Fixed. |

After the first round 2 fixes: `Ran 147 tests` / `OK` and `gda.py check` exit 0, both run by the orchestrator with directly captured exit codes.

## Adversarial verification after round 2 and fixes

The round 2 fixes were then checked by nine same-model agents in a read-only workflow (run `wf_67fd0501-a31`): one adversary per group of fixes, three trying to break the new heading check from different angles, and two critics. **This is not the independent gate.** It used no external engine, and it does not change the review record's verdict.

What it found, and what was done:

| Finding | Disposition |
|---|---|
| The heading check rejected real sections that start with a `###` sub-heading (for example one per language), and a first content line such as `#123 fixed`. | Fixed in `fef287f`: only a heading of the same or a higher level ends the section, and a heading needs a space after its marks. |
| It accepted a template quoted inside a wider fence or a tilde fence, a `---` rule or an HTML comment as the section's only content, and a heading inside an HTML comment. | Fixed in `fef287f`: the check remembers the fence it opened, ignores rules and comment lines, and skips comment blocks. |
| Rewiring the gate back to the old prefix check left every test green. | Fixed: `test_quoted_pass_heading_does_not_pass_the_gate` fails under that change, checked on a mutated copy. |
| A tilde-fenced template had no test; two other places that name the section were not pinned; new wording was not pinned. | Fixed in `fef287f` and `3d8d2cd`. |
| The precedence sentence covered the dead-code row, which cites no page; "a second fixture" was ambiguous; the list of what the gate verifies omitted the new checks. | Fixed in `3d8d2cd`. |
| Stale or incomplete statements in CONTEXT and SUMMARY, including which tests read the heading constant. | Fixed in this record update. |

Known limits of the heading check, accepted for now: it does not parse blockquotes, raw HTML blocks other than comments, setext headings, inline code spans, or list structure beyond a fence opened on a list-item line; a tab counts as one column; and it does not read the section's meaning. A section that says the pass was skipped still passes, which is consistent with the README's statement that the check verifies labels, not truth.

After the first set of these fixes: `Ran 148 tests` / `OK` on Python 3.14.7 and on Python 3.11.6, and `gda.py check` exit 0, all run by the orchestrator with directly captured exit codes. An earlier revision of this paragraph said Python 3.9 was not installed here; that was wrong.

## Second adversarial verification and fixes

Five more same-model agents then checked the rewritten heading check and the updated records (run `wf_844f1e5b-2c5`): three trying to break the check, one checking the records, one critic. Again, this is not the independent gate. The owner then directed that no further verification cycles be run; the demonstrated defects below were fixed and the work moved on.

| Finding | Disposition |
|---|---|
| A `<!--` mentioned in prose, such as a review noting a stray `<!--` in an HTML file, opened a comment and hid the real pass heading, which would block a legitimate PR. | Fixed in `b368eb3`: only a line that begins with a comment opens one. |
| A code fence opened on a list-item line and closed by a fence at column 0 let the heading through as real; a list-marker line inside an ordinary fence closed it; a link definition under the heading counted as content. | Fixed in `b368eb3`: a list item's fence ends where the item does, a closing fence never carries a list marker, and a link definition is not content. |
| Six new lines tested strings and match objects by truthiness. | Fixed in `b368eb3`: explicit comparisons. |
| Lines were split on Unicode separators, which Markdown does not treat as line endings. | Fixed in `b368eb3`: only LF, CR and CRLF end a line. |
| This record said no Python 3.9 interpreter exists here, and that CI was the only 3.9 check. False: `/usr/bin/python3` is 3.9.6. | Fixed in this record; the suite now runs on 3.9.6. |
| Stale or incomplete statements in CONTEXT and SUMMARY: the count of codex-review edits, which tests block removal of the gate check, the known limits, the fixture counts, a stale line pointer. | Fixed in this record update. |

Final verification after these fixes: `Ran 148 tests` / `OK` on Python 3.9.6, 3.11.6 and 3.14.7, and `gda.py check` exit 0, all run by the orchestrator with directly captured exit codes. `MarkdownSectionTests` now holds fifteen real sections and nineteen look-alikes.

## Orchestrator defaults the PR body must carry (proposed, not owner-confirmed)

Listed so the owner can reverse any of them in review. Source: CONTEXT "Orchestrator defaults".

1. **Rule line location: `rules/core.md`, not the C++ rules block the request named.** `core.md` is the section every repository adopts; `cpp.md` reaches only C++ repositories (README line 12). Still one rule line.
2. **C++ authority link: `rules/cpp.md` line 5 repointed to the handbook C++ page.** The owner named that page as the C++ standard; leaving the superseded 2020 file linked would name two conflicting authorities (Revision 1.0 Standard 102 "use exceptions" vs Revision 2.0 section 7.1 `outcome::result<T>`). The two documentation lines are corrected in the same, separable commit.
3. **Pass scope: added and modified code in the diff.** A violation already present at the base revision is inherited debt: listed separately, never blocking.
4. **Findings: never Info.** A violation of a rule or a checklist item is not a style preference. `Warning`, or `Critical` when it also causes or risks a bug. An unaccepted finding withholds `gate_verdict: APPROVED`. Acceptance is a fix, or a recorded reason (team-lead approval for a Required rule, a compelling reason for a Recommended rule, a stated reason for an owner checklist item).
5. **One pass inside the existing review call, at every depth** (quick, standard, deep). No added review round, no added engine invocation.
6. **Not applicable is stated, never implied.** A diff with no covered-language source records the reason; the engine result is still required.
7. **Generated and vendored files are skipped.** Generated files by handbook rule; vendored trees as a reviewer convention.
8. **The gate requires the pass section, not only the field** (review rounds 1 and 2, CR-01 and R2-WR-01). This goes beyond the request's wording, "add a coding_standards field", to meet its stated purpose. It began in commit `8f8e82d` and was rewritten in `90246c1`, `fef287f` and `b368eb3`. It cannot be dropped alone. Removing the two lines that call the check in `gsd_evidence` fails `test_coding_standards_reference_without_pass_section_fails` and `test_quoted_pass_heading_does_not_pass_the_gate`, strands `has_markdown_section`, `strip_code_and_comments` and the Markdown constants with their tests, and leaves false the README sentence on line 208 and the codex-review sentence on what the gate verifies. Removing the heading constant as well also breaks assertions in both test files. Commit `8f8e82d` additionally carries the tuple wrap and the `write_record` annotations.
9. **The pass is exactly the nine checks.** Test frameworks, layout and tooling stay with each project's own instructions and tools.
10. **The rule line mandates the pass, not the whole handbook page.**
11. **The pass depends on the calling reviewer** (review round 1, CR-01). The reviewer re-rates standards findings the engine reports as Info, keeps findings in test files, and still invokes the engine when no covered-language source remains. Adoption must demonstrate that with two fixtures, as the `codex-review` Adoption section now requires. The reviewer agent's own rules file (style under Info, test files skipped, early exit when no source files remain) lives in the GSD toolkit, which this repository does not control.
12. **Three permitted outcomes.** A pass section holds findings, an explicit no-violations line naming the languages reviewed, or an explicit not-applicable line naming the reason.
13. **Dead code is an owner checklist item, not a handbook rule.** It is cited as a checklist row, and a deliberately unused interface parameter is excluded when a comment says so.
14. **Open owner question, not implemented.** The handbook Python page marks pytest tests and a mypy pass as Required; this repository mandates `unittest` and the standard library only. The pass does not check those rules. Whether to adopt that tooling or record a deviation is undecided.
15. **Migration notice for open PRs.** Once a consumer's trusted checker moves to the new policy revision, an open PR needs fresh review evidence that carries the pass. There is no legacy exemption.

Details: CONTEXT, "Corrections from independent review round 1" and "Corrections from independent review round 2".

## Scope extension (owner authorization of 2026-12-23)

**The owner extended the task from one review check to a version-controlled standards package, with the tool, the policy and the tests that make it work in every adopting repository.** The instructions are in `261223-fyc-OWNER-EXTENSION.md`, verbatim. The owner's decisions are in `261223-fyc-CONTEXT.md` under `<owner_decisions>`, and the design is there under `<design>`, parts 1 to 11.

### What the extension delivers

| Deliverable | Where | Plan and commits |
| --- | --- | --- |
| Eight standards documents with 314 rules, a manifest and the snapshots of the five handbook pages, package version 1.0.0 | `standards/` | Plan 03: `61647d8`; frozen in `97e17af`; `a03e10f`, `9fa2438`, `64dcc35` |
| The standards tool: offline loading, validation, the rule index, the upstream comparison, snapshots and the freeze | `standards_tool.py` | Plan 02: `069b862`; plan 08: `check` in two modes |
| Installation of the tool and the package beside the skill in both skill folders, and the package check in `gda.py check` | `gda.py` | Plan 02: `22383c9` |
| One owner-authorized extension per gate in the review launcher | `skills/codex-review/review_budget.py` | Plan 02: `112b1f7` |
| A structured evidence block that `gda.py gsd evidence` validates | `gda.py` | Plan 02: `d4877f8` |
| The skill as a loader and a procedure with no rule text of its own | `skills/coding-standards-review/SKILL.md` | Plan 04: `d330469`, aligned in `03a4822` |
| The standards, the cleanup requirements and the tool evidence in the engine prompt | `skills/codex-review/SKILL.md` | Plan 04: `e9b96c4` |
| Review wording that no longer drops a mandatory violation | `skills/architecture-review/SKILL.md`, the playbook | Plan 04: `e9b96c4` |
| The managed rules reference the standards by rule ID instead of restating them | `rules/core.md`, `rules/cpp.md` | Plan 04: `b4121a7` |
| README, the tool documents and this repository's pytest, mypy and tooling exceptions | `README.md`, `docs/`, `standards-exceptions.json` | Plan 04: `06cb168` |
| Tests pinning the contract in the skills, the rules and the documents | `tests/` | Plan 04: `cd726c7` |
| Adoption tests on fixture projects of each kind | `tests/test_adoption.py` | Plan 05: `f83d296` |
| The engine prompt and the registration, pinned by a test | `tests/test_skill_text.py` | `74e629d` |
| The whole-file cleanup of the production modules | `gda.py`, `standards_tool.py`, `skills/codex-review/review_budget.py` | Plans 06 and 07: `95d12eb`, `b660083`, `2d213a8`, `0bb3eb9`, `bd6b3cc`, `22feee4`, `acccd9c`, `e7df896`, `172b7ee`; `307c00d`, `db10ca2` |
| The cleanup of the test modules | `tests/` | Plan 09: `76dd450`, `c5a94e1`, `e0d06c3`, merged in `656d102`; `93fe337` |
| The corrections from the review of the complete diff | Policy text, the launcher, the gate, the standards documents, the documentation | `403a3d5`, `bc4414c`, `14803a9`, `f4a5cb3`, `a03e10f`, `8773466`, `782bd53` |

### Rule identifiers

A rule is `### ID · Title`, followed by one metadata line and the requirement text. The namespaces are `CORE` (26), `ARCH` (9), `CPP` (65), `DART` (18), `PY` (33), `TS` (60), `REV` (35), `CLEAN` (45) and `AUTO` (23). `TEST` and `DOC` are reserved and hold no rule: each cross-cutting testing or documentation requirement already has one home in `REV`, `CLEAN` or `AUTO`. The index is not stored: `standards_tool.py index` parses it from the Markdown, so no second copy of a rule can drift. `manifest.json` records the version, each source's URL, revision, retrieval date and hash, each document's hash, the namespaces, and the superseded and retired IDs. The full counts are re-read from the index in the final verification below.

### Decisions the orchestrator made

Each is routine under the decision order of `AUTO-002` and is listed so the owner can reverse it. The reasoning is in `261223-fyc-CONTEXT.md`, `<design>`.

- The package lives at the repository root, and the tool beside it, installed into each skill folder. One default path serves the checkout and both installed layouts.
- The snapshots of the handbook pages are not installed. They are the maintainer's copies.
- A principle the handbook states without a label is Recommended. An unlabelled imperative sentence is Required.
- An exception counts only when the project's exceptions file held it at the base revision.
- The gate checks the shape and the bindings of the evidence. It does not read its meaning.
- Upstream reviewer restrictions are not relied on and are not claimed to be overridden. The enforcement this repository controls is the deterministic gate, demonstrated by tests.
- The Python files this change touches are cleaned up as a whole: column limit 120, verb-noun function names, explicit conditions everywhere, and the evidence gate's nested functions lifted to module level. Part 10 of the design record has the measurements and the reasoning.
- `standards_tool.py check` has two modes: plain, for an installed copy, and `--full`, which `gda.py check` always passes. Part 11.
- A rule a record cites, in a finding or in `manual_rules`, must be a rule of the approved package. An automated check must list the files it covered. An owner's review extension is admitted only once the gate's routine attempts are used.

### Corrections made along the way

- **The snapshots glued words together.** The first extraction joined inline elements without a space, so the C++ page read "5.5constCorrectness" and 111 lines lost the space after a colon. A reference extractor was written, the tool's snapshots are byte-identical to its output, and four coverage rows that the bad text had lost were restored.
- **"Eight hard invariants" was wrong.** There are nine: PR #29 added the ninth. `ARCH-009` was added and all nine headings in `rules/cpp.md` labelled.
- **The skill's evidence example used `"languages": ["Python"]`,** which the gate rejects. Corrected to `["python"]` and pinned by a test. The same example in the design record is corrected.
- **Five rule IDs in the first draft of plan 06 were wrong,** for example `PY-004` cited for type hints where it is line length. Caught against `standards/python.md` before any executor saw the plan.
- **The installed package check could never pass.** The adoption tests found that `standards_tool.py check --repo <project>` exits 1 with 175 lines from every installed copy. Fixed in plan 08 at the source. The test that found it is `test_check_repo_accepts_an_adopting_project`.
- **Records that said Python 3.9 was not installed here were false.** `/usr/bin/python3` is 3.9.6, and the suite runs on it.
- **A record that said commit `8f8e82d` could be dropped alone was false.** Corrected in round 2.
- **A design record said this pull request would not clean up `gda.py`.** Withdrawn: the owner's sections 7 and 9 require it.
- **Thirteen findings from the review of the complete diff against the trusted base,** each confirmed by a second reader before it was acted on, are corrected in four commits. The acceptance sentence names who must approve. `REV-026` points at the bullet that holds the pass rule. The skill's evidence example is a placeholder that cannot pass the gate as written. The `GDA-PY-TOOLING` entry is removed, because an entry excepts its whole rule and the owner had excepted pytest and mypy only. The launcher refuses an extension before a gate is exhausted. The gate requires rules of the package and the files a tool covered. The managed block names JavaScript. The test fixtures no longer depend on the machine's signing configuration. The table is in the design record, part 12.
- **Both cleanup executors were stopped by the five-hour usage limit** before they could commit, and the temporary folder that held their per-task patches was cleared afterwards. Their per-task states survived in git's object store. Nine commits were rebuilt from those exact trees, each checked against the tree it came from. The two tasks that were mid-verification were finished and verified. The design record, part 13, has the account.
- **Thirteen more findings from the second pass of that review,** each confirmed by a second reader: seven where the documentation misstated a command or the gate, and five fidelity gaps in the standards documents. All are corrected in `a03e10f`, `8773466` and `782bd53`. The table is in the design record, part 12. The package check rejected one of the corrections in its first form, a rule's source list, before it could be committed.
- **The mypy exception silenced the type hints too.** `PY-014` held two Required sentences of the handbook page, and an exceptions entry covers a whole rule. This repository's mypy exception therefore also excused missing type hints, which the owner wanted kept. The mypy pass is now `PY-033` and the exception names it. Type hints stay required under `PY-014`. Fixed in `64dcc35`, from a point the third review's calling reviewer raised on its own account.
- **An approved exception could accept a finding about any rule.** The gate checked only that an exception was in the project's file at the base revision. It now requires the exception to name the finding's rule, and an entry that names no rule approves nothing. Fixed in `a213645`.
- **CI on Windows failed two tests on line endings.** Both compared bytes that differed only by CRLF. The cause was a second copy of the fixture writer, in `tests/test_standards.py`, which wrote in text mode: Windows turns every LF into CRLF there, so the fixture package no longer matched the LF that the installer and the tool write. The product was right. One writer remains, with the newline pinned, and `tests/test_check.py` imports it. Fixed in `d75c3b2`. The account is under "CI on the pull request".

### The cleanup of this change's Python files: commits and verification

The nine commits, in the order they stand on the branch, each built from the state an executor saved at its task boundary:

| Commit | Subject | Suite at that commit |
| --- | --- | --- |
| `95d12eb` | gda: document every function and hint every signature | 209 tests, OK |
| `b660083` | gda: lift the evidence checks out of gsd_evidence | 209 tests, OK |
| `2d213a8` | gda: name functions for what they do | 209 tests, OK |
| `0bb3eb9` | gda: state conditions explicitly and finish the layout | 209 tests, OK |
| `bd6b3cc` | standards tool: document the parser, keep its state private and name functions for what they do | 209 tests, OK |
| `22feee4` | standards tool: state conditions explicitly and finish the layout | 209 tests, OK |
| `acccd9c` | standards tool: use f-strings and pathlib | 209 tests, OK |
| `e7df896` | gda: use f-strings and pathlib | 209 tests, OK |
| `172b7ee` | review budget: document, name and tidy to the Python standard | 209 tests, OK |

Each was run by the orchestrator on Python 3.14.7 with the exit code captured directly, and `gda.py check` exited 0 at each. The last of the nine also ran on `/usr/bin/python3` 3.9.6: `Ran 209 tests in 83.705s`, `OK`. Signing was switched off for those test processes only, through the environment, because the fixture fix had not landed yet.

The cleanup changed no output. Nine read-only commands, among them `gda.py --help`, `gda.py check`, `gda.py standards index`, `standards_tool.py check` and the launcher's help, gave byte-identical output and exit codes at `fa9cf8c` and at `172b7ee`. `standards_tool.py resolve` differed only in the absolute path of the two worktrees it was run from.

Five commits follow on the same day, 2026-12-29:

| Commit | Subject |
| --- | --- |
| `403a3d5` | policy: name the approver for an accepted finding and narrow the tooling exception |
| `bc4414c` | tests: fixture commits are unsigned, whatever the machine's git configuration asks |
| `14803a9` | review budget: refuse an extension before a gate is exhausted |
| `f4a5cb3` | gsd evidence: require rules of the package and the files a tool covered |
| `307c00d` | gda: drop what the file no longer uses |

At `f4a5cb3`, the tree with the first four of them, the orchestrator ran the full suite three times, each exit code captured directly:

| Run | Result |
| --- | --- |
| As the machine is configured, `python3` 3.14.7 | `Ran 212 tests in 118.939s`, `OK`, exit 0 |
| As the machine is configured, `/usr/bin/python3` 3.9.6 | `Ran 212 tests in 94.119s`, `OK`, exit 0 |
| With a signer that always fails, `python3` 3.14.7 | `Ran 212 tests`, `FAILED (failures=25)`, exit 1 |

The 25 failures of the third run are every test of `tests/test_fleet_update.py`, which this change does not touch. No other module depends on the machine's signing configuration any more. `gda.py check` exited 0.

The commits that follow, through 2026-12-30:

| Commit | Subject |
| --- | --- |
| `307c00d` | gda: drop what the file no longer uses |
| `db10ca2` | gda: correct five docstrings |
| `a03e10f` | standards: carry two handbook guidelines and four TypeScript examples, and state the reading of unlabelled sentences |
| `8773466` | docs: state what the gate and each command really check |
| `76dd450` | tests: document every test module, class, test and helper |
| `c5a94e1` | tests: name helpers for what they do |
| `e0d06c3` | tests: state conditions explicitly and finish the layout |
| `656d102` | the merge of plan 09 |
| `782bd53` | gsd evidence: name the omission when a changed file is missing from the reviewed files |
| `93fe337` | tests: order the launcher's imports as the standard requires |
| `6776132` | the records of the cleanup, the corrections and the final verification |
| `9fa2438` | review checklist: give the two rules the skill stated an identifier |
| `72775dd` | tests: prove an exception the change adds approves nothing, and read the gate's keys from the gate |
| `0fd1160` | the independent architecture review and the review record of rounds 1 and 2 |
| `2352c98` | architecture-review: name the rule behind its never-Info sentence |
| `86c9bc6` | the records of the architecture gate and the final verification; the revision the third review attempted |
| `64dcc35` | standards: separate the mypy pass from the type hints so the exception covers only what was excepted |
| `a213645` | gsd evidence: an exception excuses a finding only on the rule it names |
| `160592d` | the blocked third review attempt |
| `2fb925d` | the records of the blocked gate, the two exception corrections and the final verification |
| `d75c3b2` | tests: keep one fixture writer, and pin its line endings |

Plan 09 changed no assertion, fixture value or test name. After its last task the executor ran the suite on both interpreters: `Ran 212 tests`, `OK` each, and `gda.py check` exited 0. Its own record is `261223-fyc-09-SUMMARY.md`. It renamed twenty-one helpers to verb-noun names and recorded the rules the test modules still do not meet, each with its reason: `TemporaryDirectory` with `addCleanup` in place of a `with` block, which is `unittest`'s own idiom and does not rely on `__del__`; three lambdas, which cannot carry a docstring or hints; class constants in upper case; and 137 lines between 101 and 120 columns that the plan did not write.

### The equivalence check of the cleanup

The conditions were rewritten by hand, so a read-only pass compared each one with what it replaced, together with every converted string and every rename: 153 changes in `gda.py` and 116 in `standards_tool.py` and the launcher. It found no difference in behavior. It then read each new docstring against its function, 94 of them, and reported five that misstate it. A second agent confirmed each by running the function. Three of the five were wrong before the cleanup, written earlier in this branch and carried onto the renamed functions; two were written by the cleanup. All five are corrected in `db10ca2`, which changes no code. This is a same-model check that prepares the independent review. It is not that review.

### What stays open for the owner

Revised in the completion pass. Items the pass completed are gone from this list: the formatter and linter, the enums, and the fleet updater tests' dependence on the machine's signing configuration.

1. **An independent review of everything after `c245be5`.** The last verdict an engine gave is round 2's. The routine budget was exhausted, and the one attempt authorized on 2026-12-23 ended without a verdict. On 2026-12-31 the owner authorized one more attempt, provided the trusted base policy permits it and without resetting counters, bypassing the launcher or weakening the policy. That condition is open: the base policy permits an owner-authorized extension, but the launcher on this branch, the only approved path, is capped at one extension per gate and that one is spent. Disposition: the owner approves amending rule 5 and the launcher so that one further attempt is admitted per recorded owner authorization, or reviews the change in the pull request. The decision record holds the detail.
2. **Whether this repository adopts its own GSD configuration and evidence gate.** Investigated on 2026-12-31 as the owner directed; nothing was changed. It cannot work yet. `main` has no `.planning/config.json`, so `gda.py gsd configure .` exits 1, and the gate reads the reviewer configuration from the base revision and refuses every record, this pull request's included. Adopting it is a policy change with a cost on every later pull request, a GSD task folder and an independent review, and it takes three steps after this pull request and PRs #32 and #34 merge: a pull request that adds the configuration and is itself exempt from the gate, a check that runs the gate from the approved revision of `main` and not from the candidate's own files, and the owner making that check required. PRs #34, #32, #26 and #25 carry no GSD records and would all be refused the day the check becomes required. Disposition: the owner decides. The record of the separate pull request that fixes how this repository reads its own rules holds the detail.
3. **A repository-wide reformat of the five untouched Python files.** They are the debt baseline the ruff configuration excludes; the table under "Existing untouched-file debt" lists what each lacks. `CLEAN-035` reserves a reformat of files a change did not touch for the owner's approval. Until then a change that touches one of them brings the whole file into compliance, and `tests/test_tooling.py` fails until it does.
4. **The mypy pass stays excepted** (`GDA-PY-MYPY`, `PY-033`), by the owner's decision of 2026-12-23. ruff formats and lints and does not type-check.
5. **The TypeScript page contradicts itself** on camelCase for variables and parameters: its summary table says Required, its body says Recommended. Both are reproduced as printed. The correction belongs on the page.
6. **The handbook's Smart Contract Projects page has no document in the package.** It was not in the four pages the owner named.
7. **Four cleanup safety rules are Critical:** `CLEAN-019`, `CLEAN-020`, `CLEAN-022` and `CLEAN-023`, each when the change it names is introduced silently.
8. **PR #34, the module split, overlaps this branch** on `gda.py`, `README.md` and every test module. Whichever lands second re-applies its changes on top of the other.
9. **The reviewer agent's own rules live in the GSD toolkit,** which this repository does not control: style under Info, test files skipped, an early exit when no covered-language source remains. The deterministic gate is the enforcement this repository controls.
10. **Factory functions named `build_` or `make_` rather than `create_`.** `PY-008` prefers `create_` for factory functions, which it marks Recommended. Each such name here meets the verb-noun rule that is Required. If the owner wants `create_` on every constructor-like function, it is one mechanical rename.

### Known limits

- The gate validates the shape and the bindings of the evidence. It does not read its meaning: whether a finding is truthful, an approval real or a cleanup done.
- The Markdown parser reads headings, fences and comments only. It does not parse blockquotes, setext headings, inline code spans or list structure beyond a fence opened on a list-item line.
- The `ARCH` invariants are stated in full only in the managed block for repositories that adopt the `core` and `cpp` sections. A repository that adopts Dart, Python or TypeScript alone does not receive them.
- `standards_tool.py` is one module of about thirteen hundred lines. It stays one file so that a skill folder is complete on its own.
- No production repository is changed from this branch. Adoption is exercised with temporary fixture repositories and one temporary clone of a real repository, from which nothing was pushed.
- Five Python files that no change had touched are outside the formatter and the linter until a change touches them. They are pinned by content, listed under "Existing untouched-file debt".
- The ruff configuration, the lint job and the debt baseline were added in a change whose independent review is blocked. They have had the same-model architecture review recorded below and no engine's review.

### Regression coverage: the owner's section 17 list against the tests

"Policy only" means the requirement is stated as a rule and no executable check exists, because the behavior is a reviewer's or an agent's and not a program's.

| The owner's list | Tests |
| --- | --- |
| Offline standards resolution | `test_resolve_lists_ordered_files_offline`, `test_resolve_fails_on_a_missing_or_corrupted_file`, `test_fresh_adoption_of_both_paths` |
| Stable rule ID uniqueness | `test_check_reports_rule_problems` |
| Retired rule ID protection | `test_check_reports_rule_problems` |
| Source mapping and mandatory rule coverage | `test_check_reports_coverage_problems`, `test_snapshot_sections_keys_and_counts` |
| Manifest consistency | `test_check_reports_a_missing_manifest`, `test_freeze_rewrites_document_hashes`, `test_check_passes_on_a_good_package` |
| Missing and corrupted references | `test_resolve_fails_on_a_missing_or_corrupted_file`, `test_edited_standards_document_is_reported_like_a_skill_file` |
| Language-specific selective loading | `test_resolve_lists_ordered_files_offline`, `test_index_output_shape_and_filters`, `test_fresh_adoption_of_both_paths` |
| Approved project exceptions | `test_check_reports_exceptions_problems`, `test_exceptions_must_be_approved_at_the_base_revision` |
| Cleanup beyond changed lines | `test_cleanup_cross_check_against_changed_source_files`. The commits of plans 06, 07 and 09 show it applied. |
| Correction of existing formatting drift | `test_cleanup_and_autonomy_rules_reach_the_agent` pins `CLEAN-003` where agents read it. The formatter is real for this repository: `ruff format` in the CI `lint` job, and `test_excluded_files_are_the_untouched_ones` ends an exclusion when its file changes. A tool run's evidence is `test_automated_checks`. |
| Full-file static analysis | `test_cleanup_and_autonomy_rules_reach_the_agent` pins `CLEAN-010`. `ruff check` runs in the CI `lint` job over every Python file outside the debt baseline. |
| Detection of remaining mandatory violations | `test_findings`, `test_an_accepted_finding_names_an_exception_or_an_approval`, `test_the_cleanup_is_bound_to_the_findings`, `test_every_required_key_is_checked_with_its_type` |
| Preservation of unrelated untouched files | `test_update_twice_leaves_the_block_and_never_touches_project_files`, `test_edited_file_left_alone`, `test_foreign_skill_skipped_and_reported` |
| Generated and vendored file handling | `test_evidence_gate_demands_generated_source_and_never_the_submodule`, `test_an_excluded_file_names_a_category_or_an_approved_exception` |
| Submodule ownership | `test_evidence_gate_demands_generated_source_and_never_the_submodule` |
| Separation of mechanical and behavioral changes | `test_cleanup_and_autonomy_rules_reach_the_agent` pins `CLEAN-032`. This pull request's commits are the example: `07d5923` and `275d31e` are mechanical, each followed by its own commit for what it found. |
| Standards reaching the actual engine prompt | `test_the_engine_prompt_carries_the_standards_and_the_evidence`, `test_coding_standards_pass_is_registered_routed_and_recorded` |
| Formatter evidence reaching the reviewer | `test_automated_checks`, which proves the gate requires a run's version, command, exit status, result and files; `test_coding_standards_skill_records_the_evidence_block`, which proves the skill's example passes the gate's own check; `test_the_engine_prompt_carries_the_standards_and_the_evidence` |
| Mandatory violations surviving cosmetic suppression | `test_mandatory_standards_findings_stay_reportable` |
| Test files being included | `REV-011`, and `test_cleanup_cross_check_against_changed_source_files` places a test module in the cross-check |
| Empty or unsupported evidence rejected | `test_record_without_evidence_block_fails`, `test_evidence_that_is_not_json_or_not_an_object_fails`, `test_block_outside_the_pass_section_is_not_evidence`, `test_quoted_pass_heading_does_not_pass_the_gate`, `test_placeholder_evidence_is_rejected`, `test_disposition_must_be_a_pass` |
| Stable rule IDs in findings | `test_findings`, `test_cited_rules_must_be_rules_of_the_package`, `test_rule_ids_come_from_the_package_through_its_tool`, `test_every_rule_id_outside_the_package_names_a_rule` |
| Missing tools reported honestly | `test_a_failed_check_needs_findings_and_a_missing_check_its_entry`, `test_missing_verification_entries_need_check_impact_and_exception`, `test_automated_checks` |
| Full-file cleanup evidence validated | `test_cleanup_cross_check_against_changed_source_files`, `test_build_files_are_source_too`, `test_the_cleanup_is_bound_to_the_findings` |
| Routine decisions without unnecessary clarification | `test_cleanup_and_autonomy_rules_reach_the_agent` pins `AUTO-002` to `AUTO-018` and the sentence of the managed rules block that sends routine decisions to them. The behavior is an agent's and not a program's. |
| Genuine owner decisions still escalated | The same test pins `AUTO-013`. The behavior is an agent's and not a program's. |
| Repository identity and ownership checks | `test_repo_path_with_another_spelling`, `test_evidence_gate_demands_generated_source_and_never_the_submodule` |
| Review budget and attempt history preserved | `test_extension_keeps_earlier_rows_in_order`, `test_database_from_the_previous_version_still_works`, `test_extension_does_not_lift_the_task_cap`, `test_extension_before_exhaustion_is_refused_and_reserves_nothing`, `test_launcher_records_the_reference_and_refuses_an_empty_one` |
| Fresh installation | `test_install_copies_the_tool_and_standards_into_both_skill_folders`, `test_fresh_adoption_of_both_paths` |
| Existing installation upgrades | `test_upgrade_from_a_state_without_the_standards_writes_them`, `test_install_twice_changes_nothing` |
| Existing project rule updates | `test_update_refreshes_content_and_commit_keeps_sections`, `test_update_twice_leaves_the_block_and_never_touches_project_files` |
| Idempotent updates | `test_install_twice_changes_nothing`, `test_fill_missing_and_idempotence`, `test_update_twice_leaves_the_block_and_never_touches_project_files` |
| Preservation of project-owned instructions | `test_add_appends_block_and_keeps_text`, `test_update_twice_leaves_the_block_and_never_touches_project_files` |
| Uninstall and installation ownership | `test_uninstall_removes_the_tool_and_standards`, `test_uninstall_removes_only_unchanged_files_and_state`, `test_edited_file_left_alone` |
| Existing skill-text constraints kept | `test_codex_review_effort_and_failure_policy`, `test_convergence_rules_have_one_home`, `test_rules_block_carries_workflow_cost`, `test_skills_do_not_demand_hash_checks` |
| Routine low effort and medium-effort risk categories kept | `test_high_effort_rejected_before_launch`, `test_failed_launch_consumes_attempt_and_default_is_low`, `test_third_attempt_is_blocked_even_with_new_finding` |
| Python compatibility | `test_module_is_python_39_syntax_with_hints_and_docstrings` checks syntax only. The runtime check is the suite run on Python 3.9.6 and 3.11.6, in the final verifications below. `pyproject.toml` sets `target-version` to `py39` for the formatter and the linter. |

## Independent architecture review

A fresh read-only agent applied the installed `architecture-review` skill to the complete diff and wrote `261223-fyc-ARCHITECTURE-REVIEW.md`. It reviewed base `720f1bb` against head `6776132` on 2026-12-30, under the trusted authority: it confirmed first that the installed review skills are byte-identical to the base.

**Verdict: APPROVED. No blocker.** It confirmed:

- The base gate's 24 checks all survived the restructuring of the evidence gate.
- The launcher's routine path is unchanged, and the extension is exactly one attempt, only after the gate's routine attempts are used, with the task cap intact.
- The 22 implementation bullets removed from `rules/cpp.md` are each present as a Required `CPP` rule.
- Every wording change in the skills and the playbook narrows an exemption or names a mechanism the base permits.
- `gda.py` holds no second parser of the rule format.

| Finding | Disposition | Commit |
| --- | --- | --- |
| Warning: every exceptions fixture existed at both revisions, so the tests did not prove that the gate reads the base | Fixed: one case places the file only at the head. Checked by mutation: with the gate changed to read the head, the test fails. | `72775dd` |
| Warning: the skill stated two rules without an identifier while saying it holds no rule text | Fixed: they are `REV-034` and `REV-035`, and the skill points at them. | `9fa2438` |
| Info: the review record of rounds 1 and 2 was untracked, and the extension reference has to name it | Fixed: committed. | `0fd1160` |
| Info: a test kept a hand copy of the gate's key list | Fixed: the test reads the keys from the gate. | `72775dd` |
| Info: the reference given with `--extension` is bound by policy and not verified by code | Recorded for the owner. It is the trust model the base already has for `--reason`. | none |

It judged every open item in the list above acceptable as recorded. It stated what it could not verify: the evidence for the owner's decisions is the implementer-side verbatim record of the owner's message, and no independent artifact exists. The final approval of a policy change is the owner's approval of the pull request. It did not rerun the full suite, check each rule against its snapshot, or run a formatter.

**Re-review.** The same reviewer confirmed the four fixes at `0fd1160` and gave the same verdict for that head: APPROVED, with no blocker and no warning open. It reproduced the mutation in memory, without touching a file, and saw the test fail against a gate that reads the head. Its record carries a re-review section for that head. It left one item of Info: the architecture-review skill states the never-Info rule for its own scale without naming `REV-034`. That is fixed in `2352c98`.

## Final verification

At `d75c3b2`, the last commit that changes code, every exit code captured directly by the orchestrator:

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests`, Python 3.14.7 | `Ran 212 tests in 129.107s`, `OK`, exit 0 |
| The same on `/usr/bin/python3`, 3.9.6 | `Ran 212 tests in 105.771s`, `OK`, exit 0 |
| The same on `python3.11`, 3.11.6 | `Ran 212 tests in 112.759s`, `OK`, exit 0 |
| The same on Python 3.14.7, with a signer that always fails | `Ran 212 tests in 66.240s`, `FAILED (failures=25)`, exit 1. The 25 are every test of `tests/test_fleet_update.py` and no others. |
| `python3 gda.py check` | exit 0, no output |
| `python3 gda.py standards check` | `standards: ok`, exit 0 |
| `standards_tool.py check --full --repo .` | `standards: ok`, exit 0 |
| `standards_tool.py check` | exit 0, and the line naming what it did not check |
| `standards_tool.py index` | 314 rules: CORE 26, ARCH 9, CPP 65, DART 18, PY 33, TS 60, REV 35, CLEAN 45, AUTO 23 |

The same runs were made at `93fe337`, with 311 rules; at `0fd1160`, with 313; and at `160592d`, with 314. Each gave the same verdicts. The three interpreters on this machine are macOS. The other operating systems are covered only by the pull request's CI, under "CI on the pull request", and by the simulation of Windows text writes described there.

The suite held 142 tests at the base and holds 212 now.

**Syntax against runtime.** `test_module_is_python_39_syntax_with_hints_and_docstrings` checks syntax only. The runtime check of Python 3.9 is the suite run on 3.9.6 in the table. Python 3.14 defers evaluating annotations, so only the 3.9 and 3.11 runs prove that a name used only in an annotation is imported.

The inventory after the cleanup, taken with `ast`:

| File | Functions | Without docstring | Public without hints | Functions over 100 lines | Lines over 120 | Backslash continuations |
| --- | --- | --- | --- | --- | --- | --- |
| `gda.py` | 77 | 0 | 0 | 0 | 0 | 0 |
| `standards_tool.py` | 37 | 0 | 0 | 0 | 0 | 0 |
| `skills/codex-review/review_budget.py` | 4 | 0 | 0 | 0 | 0 | 0 |
| Nine test modules | 220 | 0 | 0 | 0 | 0 | 0 |

No formatter or linter was run at `d75c3b2`: none was configured then. The completion pass adopts ruff, and its verification is recorded in that section.

## CI on the pull request

The repository's workflow runs the suite and `gda.py check` on Linux with Python 3.9 and 3.13, on Windows and on macOS with Python 3.9, and a secret scan. The Windows job sets `core.autocrlf` to match a Windows developer's git configuration.

**The first run, on `2fb925d`.** The run completed with the conclusion `failure`.

| Job | Result |
| --- | --- |
| Linux, Python 3.9 | pass |
| Linux, Python 3.13 | pass |
| macOS, Python 3.9 | pass |
| Secret scan | pass |
| Windows, Python 3.9 | `Ran 212 tests`, `FAILED (failures=2)` |

**The diagnosis, from the failed job's log and not from a rerun.** `test_install_copies_the_tool_and_standards_into_both_skill_folders` and `test_snapshot_rewrites_snapshots_and_hashes` failed on byte comparisons that differed only by CRLF. `tests/test_standards.py` held a second copy of the fixture writer, and it wrote in text mode. On Windows that turns every LF into CRLF. `make_tree` builds the fixture clone through that module's `build_package`, so the fixture package was written with CRLF, while the installer and the tool correctly wrote LF. No product code was at fault.

**The reproduction, without Windows.** The orchestrator ran the suite with `Path.write_text` patched to translate LF to CRLF as Windows text mode does. Before the fix, the two tests failed with the same assertion messages as the CI log. After it, they pass, and the whole suite passes on Python 3.9 and 3.14 under that simulation.

**Why a CRLF checkout is not a second case.** The repository's `.gitattributes` holds `* text=auto eol=lf`, so a working tree has LF on every platform whatever `core.autocrlf` says. The orchestrator confirmed that a checkout made with `core.autocrlf=true` still has LF. A text-mode write in a test is the only Windows mechanism that can act here.

**The push.** The fix is commit `d75c3b2`. The push starts a fresh run on that head. Nothing was rerun.

**The result of the run on `d75c3b2` is on the pull request, #37.** This record does not predict it. It was written before the push, so that one push carries the fix and the records together and CI runs once more for this change and not twice.

## Independent review

**The gate is blocked.** The last verdict an engine gave is round 2's, CHANGES REQUIRED at `c245be5`. Nothing after it has been reviewed by an independent engine.

Rounds 1 and 2 ran on 2026-12-23, by Codex `gpt-6.3-astra` at effort `low`. Their findings and dispositions are in the two tables above.

**Round 3, the attempt the owner authorized, was spent without a verdict.** It ran on 2026-12-30 at `86c9bc6`, through the branch's launcher by path, as attempt 3 of 3, with the owner's reference stored beside the attempt.

- Before launching, the reviewer confirmed that the installed launcher is the trusted base version and has no `--extension`, and that the branch's launcher changes only the extension option: the routine limits, the effort choices, the engine command, the sandbox, the timeout and the size limits are the base's.
- It chose effort `medium` on the `architecture` trigger, and recorded the reason.
- Its prompt was 56,827 bytes: the criteria, all 23 earlier findings with their dispositions, and the rule text as a labelled demonstration.
- The engine reached the launcher's limit of 300 seconds and returned an empty result. A timed-out attempt is the spent attempt. It was not repeated, no counter was reset, and no raw engine call was made. The launcher's database holds three rows for the gate.
- The record is `261223-fyc-REVIEW.md`, with `gate_verdict: BLOCKED`. It is committed in `160592d`. It holds no evidence block for round 3, because the engine produced none and a record must not contain one that was written by hand.

What the preparation covers, and what it does not replace:

| Check | Covers | Does not replace |
| --- | --- | --- |
| The independent architecture review | The design and the diff against the base, at `0fd1160` and `6776132` | An engine's review of the code |
| The same-model passes | Enforcement, the owner's requirements, documentation against the tool, handbook fidelity | Independence |
| The equivalence check | The cleanup's 269 rewritten conditions, strings and names | A review of the logic that was not rewritten |
| The suite and the repository checks | The behavior the tests state | A review |
| The consumer pilot | The adoption on a real consumer, the rules loaded and applied, the gate's refusals and its one acceptance | Independence; a review of this change's own code |

When this was written, two commits changed code after the revision that attempt reviewed, `64dcc35` and `a213645`. The completion pass below adds thirteen more, and the pilot's fix and what followed it four more, `cb2ae84`, `afa1651`, `24cc65e` and `2cc1d12`. Each has its tests and the same-model checks that section names, and none has an engine's review.

On its own account, and not as engine findings, the calling reviewer judged that the items recorded for the owner are the owner's to decide in the pull request and not defects in this change, with one exception it called a real tension: the closed vocabularies are tuples of strings while the change's own `PY-010` is Required. It raised the exception gap that `64dcc35` and `a213645` close. It recorded a lesson for any future attempt: a prompt of 56.8 KiB carrying 23 findings to re-verify did not finish in 300 seconds.

## Issues Encountered

- **Commit signing became unavailable.** The user's global git configuration signs every commit through 1Password, and the agent refused. No commit was made unsigned until the owner authorized it on 2026-12-29. No configuration file was changed.
- **The model's five-hour usage limit stopped both cleanup executors** before they could commit, and the temporary folder with their patches was cleared. Nine commits were rebuilt from the task trees that remained in git's object store.
- **Two rate limits turned away two reviewers** in the review of the complete diff. They were run again to completion.
- **The adoption tests found a product defect.** The installed package check could never pass. Fixed at the source in plan 08.
- **The external review budget for gate `pr` was exhausted** after two attempts on 2026-12-23. The owner authorized one further attempt. It ran on 2026-12-30 and timed out at the launcher's limit without a result, so the gate is blocked.
- **The first CI run on the completion pass failed one test on Windows.** A fixture wrote a path into a git configuration the way `str()` writes it on Windows, and git refuses a backslash it cannot read as an escape. Diagnosed from the job's log, reproduced without Windows, fixed in `7a61b53`.
- **One second reader of the completion pass's audit stalled** inside one tool call for more than forty minutes and was stopped. The four others had finished, and the stalled one's auditor had. Its findings were checked by the orchestrator against the code; one of them was refuted by an experiment, which the completion pass records.
- **The consumer pilot found a defect in this change's own tool.** The index, filtered by a language, listed no C++ rule. Fixed at its source in `cb2ae84`.
- **The pilot's second review did not reach the gate's acceptance after a fix.** The engine raised three new true findings, a correct outcome, and the fixture's budget was spent. The consumer pilot section states what ran and what did not.

## Completion pass (owner directive of 2026-12-30)

**The directive.** The owner asked that the change be reviewed against the original requirements, the approved architecture and the engineering standards; that every incomplete requirement, defect and missing verification be completed rather than documented; that routine decisions be made autonomously; and that tests, standards, review requirements and evidence checks not be weakened, no review gate be added and no review budget be reset. It forbade merging the pull request and claiming completion.

**The audit.** Five read-only auditors read the owner's sections 1 and 14 to 19 against the code at `1167ede`, and a second reader tried to refute each finding with the code. Four second readers finished: twenty of their verdicts confirmed a gap, some of them the same gap found twice; four found the requirement already satisfied; six found no requirement; one classified the tooling decision as the owner's. The fifth stalled and was stopped. Its auditor's findings were checked by the orchestrator, one by one, against the code and the records. The audit is a same-model check that prepares the independent review. It is not that review.

**What the pass changed.** The design record holds the reasoning, in its parts 17 to 20.

| The confirmed finding | What was done | Commits |
| --- | --- | --- |
| The fixture repositories of the tests inherited the machine's git configuration. Under a configuration that signs commits, all 25 tests of the fleet updater failed. | `isolate_git`, one helper, replaces the environment of the test process for the rest of the test, in the four modules that run git. The three `-c commit.gpgsign=false` are gone. | `87a62c4` |
| `tests/test_fleet_update.py` became a modified file and was not up to the standard: no module docstring, no docstring on most of its functions, no type hints. | The whole file brought into the standard: same 25 tests, same assertions, one added. | `275d31e` |
| No formatter and no linter, against `PY-003`, `PY-008`, `PY-024` and `PY-032`, which are Required and not excepted. | ruff 0.17.8 adopted: `pyproject.toml`, the thirteen touched files formatted, a `lint` job in CI, a debt baseline for the five untouched files, pinned by content. | `07d5923`, `2660ea1` |
| One `.format()` in new code, two imports nothing used, one variable nothing read, one import block out of order, one assigned lambda, thirty-five lines over 100 columns. | Each fixed. The strings were split into pieces that concatenate to the same text. | `95dcf7b`, `bb6849f` |
| `PY-010`: the closed vocabularies were tuples of strings. `PY-011`: two conditions relied on truthiness. | Each vocabulary an `enum.Enum`, its constant derived from it; the two conditions explicit. Twenty-nine command-line outputs byte-identical. | `1900cc8`, `fffcab0`, `b9df655`, `9f69142` |
| The gate accepted a record that says almost anything: any disposition, a check that ran with no version, command or exit status, a failed check with no finding, a missing check with no entry, an accepted finding with no approval, cleanup counts that disagree with the findings, an excluded file for any reason, a reviewed file in a language not listed, a placeholder value. A CMake file was not demanded. | The contract bound to what it claims: fifteen bindings, each with its reason in the design record. The skill states the contract; a test proves its example passes the gate's own check. | `bd16c8f` |
| The skill sent the reviewer to the topic index for all seventeen manual rules; the index covers nine checks. | One sentence corrected. | `bd16c8f` |
| Four bullets of the owner's section 17 had no executable check, and the sentence of the managed rules block that carries the autonomy policy was pinned by no test. | `test_cleanup_and_autonomy_rules_reach_the_agent`. | `bd16c8f` |
| `test_real_repo_checks_clean` accepted a deleted standards package, a condition written for a state that had passed. | The condition is gone. | `87a62c4` |
| The pull request's description of the routine decisions named items that are not among them. | Rewritten from `AUTO-003` to `AUTO-009`. | pull request #37 |

**The architecture re-review of the pass.** A fresh read-only agent then applied the installed `architecture-review` skill to the complete diff at `9f69142`. It approved the change with no blocker and four warnings, each reproduced against the real package, and found one defect in the new tests. All are closed:

| The warning | What was done | Commit |
| --- | --- | --- |
| A check could be recorded as passed with an exit status other than 0. | A passed check exits 0. | `117fc8a` |
| An approval was bound to nothing but its being non-empty. | An approval is an object with a kind and a reference; the kind is one the finding's rule names. | `117fc8a` |
| A record could pass with no automated check and no missing verification. | One of the two is required unless the outcome is `not_applicable`. | `117fc8a` |
| Two tests of the git isolation put a changed environment back into the process for the tests that followed. | The environment is held through a cleanup released last, and a cleanup of the class proves it was restored. | `4e241df` |

The same review proposed that a finding cite a file of the record and that the skill say how a tool which could not finish is recorded. Both are done in `117fc8a`. It judged the ruff adoption authorized under the owner's section 14 and the exclusion of the five untouched files the correct reading of `CLEAN-035`. It found no assertion weakened between `0fd1160` and `9f69142`.

**One auditor finding refuted.** It held that the updater under test never commits in a fixture, so that one option on the fleet updater tests' own helper would be the whole fix. With only that helper isolated, `test_enumeration_failure_fails_closed` still failed under the signing home: it calls `publish()` in the test process, and the updater commits through `commit_rules`. The records' account stands, and the fix isolates the process.

**Decisions made without asking (`AUTO-011`).** The ruff adoption and its configuration, the debt baseline, the form of the evidence contract's new fields and bindings, the form of the git isolation, and the enums. Each is recorded with its reasoning in the design record, parts 17 to 20. The ruff adoption rests on the owner's section 14, which lists formatting configuration, CI placement, tool version pinning and incremental enforcement as routine decisions; on the standards, which make the format and lint duties Required; and on the fact that the standard library has no formatter and no linter, so the duty could not be met without the tool or without an exception a change cannot write for itself.

**The owner's decisions of 2026-12-31.** The ruff adoption, the git signing isolation and the enum conversion are approved. The fix of this repository's own rule consumption goes into a separate pull request, a live consumer pilot precedes the fleet rollout, and PR #37 is to be coordinated with PR #34 before merging and not expanded further. One additional independent review attempt is authorized under a condition that is still open. The decision record holds all of it, under "Owner decisions after the completion pass".

### Consumer pilot (2026-12-31)

**The directive.** Before the fleet rollout, a live consumer pilot: one task with a known standards violation and one with no covered-language source. It is to confirm that the agents load the correct rules, apply them and produce valid review evidence.

**The fixture.** A temporary shallow clone of the local checkout of the Super Contract Store (C++ and Dart, at `071c5aa`), with its remote removed so that nothing could be pushed. The change at `bc303f3` was installed into a temporary home folder, and the clone adopted it with the README's commands, `gda.py rules add --sections core,cpp` and `gda.py gsd configure`. The README's three verification commands exited 0 on the clone. Its managed block is pinned at `bc303f3`, and its own configuration names `codex` as its reviewer. Nothing was installed into the real home folder: no file under the folders its installer writes to there is newer than the install's log, and it holds no copy of the new skill.

**How it ran.** A fresh agent acted as the calling reviewer from the two skills in the temporary home. It wrote a prompt of about 3 KB that held paths and commands, launched the engine through the launcher installed in the temporary home, checked the result against the source, wrote the review record and ran the real gate. A second agent, independent of the first, then ran the gate commands again, read the artifacts and tried to refute each claim. Three engine runs in all, each under a minute, each through the launcher with its row in the clone's own attempts database. The database was read afterwards: one row per run and no other.

| Pilot | What the engine returned | What proves it read the rules | The gate |
| --- | --- | --- | --- |
| A. A new C++ file with a planted violation: unnamed constants, an `if` without braces, a misnamed parameter and no documentation | `CHANGES_REQUESTED` for the exact head. Ten findings, each checked true and none Info: `CPP-020` (critical, and it also gives the wrong result the file returns), `CPP-007`, `CPP-018`, `CPP-003`, `CPP-004`, `CPP-006`, `CPP-008`, `CPP-021`, `CPP-028`, `CPP-029` | Those IDs are defined only in `cpp.md`, which `resolve` lists. The prompt's own index output held no C++ rule, so they could not come from it. In both rounds the engine also cited `CLEAN-039`, and in the second `CLEAN-011`. Both are defined only in `cleanup.md`, which `resolve` does not list and no prompt named | Refused the honest record, exit 1: the review gate is not approved. Refused a copy with `gate_verdict` changed to `APPROVED`, exit 1, naming the block's disposition. Called directly on that copy's block with its disposition changed to `pass`, the gate's check refuses by finding ID, `F1` |
| A, after a fix | `CHANGES_REQUESTED` again: three new true findings, `CLEAN-011`, `CORE-021` and `CPP-065`, and the ten corrections confirmed | Same | Refused, exit 1. The gate's acceptance after a fix was not reached, because the fixture's budget of two attempts was spent |
| B. A change to documentation only: one sentence in a README and the task's own two records | `APPROVED` | Outcome `not_applicable`, with a reason that is true of the diff; no standard reviewed | **Accepted, exit 0**, on the record as committed |

Each record holds one evidence block in the contract's shape, and the gate's message names the reason each time.

**What the pilot does not show.**
- That the gate accepts a record after a fix on a C++ change. The second review raised three new true findings and the fixture's budget was spent. On pilot A's second block the acceptance path ran in memory only: with the findings recorded as fixed and the disposition `pass`, the gate's check of the block returns no problem. Whether the whole gate then accepts such a record on a C++ change was not run.
- Whether the engine executed the `resolve` and `index` commands. The launcher keeps no transcript. What it read is proven by what it cited.
- The judgement behind pilot B's outcome. Its prompt named the outcome word for a change with no covered language. What holds that outcome to the diff is the gate: given the same block with a source file added to the change, it refuses, because the file was changed and is not among the reviewed files.
- A session that loads the skill through this machine's own GSD configuration. The pilot's reviewer was told to apply the skills from the temporary home by their path. Registering the skill in the real configuration would have adopted unapproved policy there.

**A defect the pilot found, fixed in `cb2ae84`.** `standards_tool.py index --languages cpp`, the command that lists the rule IDs of one language, exited 0 and listed 99 rules with no C++ rule: none of the 65 `CPP` and none of the 9 `ARCH`. The C++ rules name their language as the handbook page does, `C++`. The filter lowercased that to `c++` and compared it with `cpp`, and the alias that maps one to the other was applied to the command line alone. No other language was affected, and the gate was not either, because it reads the index without the filter. The index now lists 186 rules for `cpp`. Both sides of the comparison go through one function, `canonical_language`. Two tests cover it: the fixture package filtered by `cpp` and by `C++`, and the real package filtered by each of its four languages. Checked by mutation: with the old filter both fail. The pilot's result did not depend on the fix, because its reviewer read `cpp.md` directly.

**Two corrections the re-review of that fix named, made in `afa1651` and `24cc65e`.** A fresh read-only agent applied the installed `architecture-review` skill to the two code commits after `4e241df` and approved the complete diff at `cb2ae84`, with no blocker and no warning. It left three infos. Two were corrections to code this change adds, so they are made here and not left for a later pull request:
- `--languages ""` printed no rule and exited 0, where `resolve` with the same value loads every language. The parser returned an empty list where its own contract says `None`. Both commands now see no filter, and one test pins the empty value for both.
- The languages the gate accepts and the languages the tool knows are two vocabularies, and nothing tied them. One test now fails when they differ.

Their own re-review left one more info, closed in `2cc1d12`, a commit that changes tests only: every language the gate accepts has a file suffix in its map, and one hand-written copy of the four names, in the test of the skill's example, is gone.

The design record holds the reasoning, in parts 21 and 22.

**Two observations, neither a defect of this change.**
- The Codex CLI wrote its own session records under the real `.codex` folder during the three runs, as it does for any review. The launcher passes the environment through and does not isolate that folder.
- `gda.py rules check --latest` on the clone exits 1, because the checkout it was installed from has moved past the block's commit by one commit that changes no rule. The block names a commit, and a commit is always behind the source. This is the design. It was known and is recorded because the pilot is the first time it was watched live, and because it bears on how this repository should read its own rules.

### Existing untouched-file debt

Five Python files were touched by no change when the standard was adopted. They are excluded from ruff and pinned by content in `tests/test_tooling.py`. This is the record `CLEAN-041` asks for, measured with `ast` on these files. The recommended action is the same for each: the change that touches the file brings the whole file into compliance and removes its exclusion.

| File | What it lacks |
| --- | --- |
| `gda_fleet_update.py` (327 lines) | `PY-001`: 9 of 13 functions without a docstring (`run`, `git`, `gda`, `repos_under`, `managed`, `commit_rules`, `update_target`, `update_repo`, `main`). `PY-014`: 13 public signatures without hints. `PY-015`: 14 `.format()` calls. `PY-006`: one backslash continuation (line 302). `PY-011`: truthiness of return codes and of `str.strip()` (lines 31, 82, 89, 119). `PY-010`: `SUCCESS_STATES` and `PUSHABLE_FILES` as string sets. `PY-008`: names that are not verb-noun. |
| `skills/pending-reviews/pending.py` (209 lines) | `PY-001`: 8 of 11 functions without a docstring (`gh`, `search`, `_reviewer`, `_requested_at`, `line`, `render`, `ref`, `main`). `PY-014`: 9 public signatures without hints. `PY-015`: 9 `.format()` calls. `PY-004`: three lines over 120 columns (15, 20, 102). `PY-011`: truthiness of `dict.get()` and of `str.strip()`. |
| `tests/test_agents.py` (124 lines) | `PY-001`: no module docstring, no class docstring, 13 of 13 functions without one. `PY-014`: 13 signatures without hints. |
| `tests/test_pending_reviews.py` (89 lines) | `PY-001`: no module docstring, no class docstring, 9 of 9 functions without one. `PY-014`: 9 signatures without hints. `PY-015`: 3 `.format()` calls. `PY-008`: names that are not verbs (`at`, `pr`, `row`). One assigned lambda (line 18). |
| `tests/test_standup_examples.py` (265 lines) | `PY-001`: no module docstring, no class docstring, 14 of 16 functions without one. `PY-014`: 16 signatures without hints. |

### Final verification of the completion pass

At `4e241df`, at the time the last commit that changes product code, every exit code captured directly by the orchestrator on macOS. The commits after it that change code, `7a61b53`, `cb2ae84`, `afa1651`, `24cc65e` and `2cc1d12`, have their own rows at the end of the table.

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests`, Python 3.14.7 | `Ran 228 tests in 143.769s`, `OK`, exit 0 |
| The same on `/usr/bin/python3`, 3.9.6 | `Ran 228 tests in 120.834s`, `OK`, exit 0 |
| The same on `python3.11`, 3.11.6 | `Ran 228 tests in 138.428s`, `OK`, exit 0 |
| Python 3.14.7, with a home folder that signs commits through a program that always fails | `Ran 228 tests in 143.738s`, `OK`, exit 0. Before the pass: 25 failures. |
| Python 3.14.7, with the signing passed through `GIT_CONFIG_*` environment pairs | `Ran 228 tests in 143.878s`, `OK`, exit 0 |
| Python 3.9.6, with every text-mode write turned LF into CRLF as Windows does | `Ran 228 tests in 121.043s`, `OK`, exit 0 |
| `ruff format --check` and `ruff check`, ruff 0.17.8 | 14 files already formatted; all checks passed; exit 0 each |
| `python3 gda.py check` | exit 0, no output |
| `python3 gda.py rules check .` | `rules check: ok`, exit 0 |
| `python3 gda.py standards check` and `standards_tool.py check --full --repo .` | `standards: ok`, exit 0 each |
| `standards_tool.py check`, a plain check | exit 0, and the line naming what it did not check |
| `standards_tool.py index` | 314 rules: CORE 26, ARCH 9, CPP 65, DART 18, PY 33, TS 60, REV 35, CLEAN 45, AUTO 23 |
| Twenty-nine command-line texts and standard outputs against the tree before the enums | Byte-identical, except the one output that prints the hash of `standards-exceptions.json`, whose reason the pass corrected |
| At `7a61b53`: Python 3.14.7 | `Ran 228 tests in 143.747s`, `OK`, exit 0 |
| At `7a61b53`: Python 3.9.6 | `Ran 228 tests in 121.257s`, `OK`, exit 0 |
| At `7a61b53`: Python 3.9.6, with every text-mode write turned LF into CRLF as Windows does | `Ran 228 tests in 120.460s`, `OK`, exit 0 |
| At `cb2ae84`, the index fix, its two files as committed: Python 3.14.7 | `Ran 229 tests in 139.240s`, `OK`, exit 0 |
| At `cb2ae84`: Python 3.9.6 | `Ran 229 tests in 117.520s`, `OK`, exit 0 |
| At `cb2ae84`: `ruff format --check` and `ruff check` | exit 0 each |
| At `cb2ae84`: `python3 gda.py check` and `python3 gda.py rules check .` | exit 0 each; `rules check: ok` |
| At `cb2ae84`: `python3 gda.py standards check` | `standards: ok`, exit 0 |
| `standards_tool.py index --languages cpp` | Before the fix, 99 rules and no C++ rule. At `cb2ae84`, 186 rules: CORE 18, ARCH 9, CPP 61, REV 34, CLEAN 42, AUTO 22 |
| At `24cc65e`, the two corrections, the three files as committed: Python 3.14.7 | `Ran 230 tests in 209.705s`, `OK`, exit 0 |
| At `24cc65e`: Python 3.9.6 | `Ran 230 tests in 118.507s`, `OK`, exit 0 |
| At `24cc65e`: `ruff format --check` and `ruff check` | exit 0 each |
| At `24cc65e`: `python3 gda.py check` and `python3 gda.py standards check` | exit 0 each; `standards: ok` |
| `standards_tool.py index --languages ""` | Before the fix, no rule, exit 0. At `afa1651`, 314 rules, the same as with no filter |
| At `2cc1d12`, a commit that changes tests only: Python 3.14.7 | `Ran 230 tests in 142.981s`, `OK`, exit 0 |
| At `2cc1d12`: Python 3.9.6 | `Ran 230 tests in 120.460s`, `OK`, exit 0 |
| At `2cc1d12`: `ruff format --check`, `ruff check`, `python3 gda.py check` and `python3 gda.py standards check` | exit 0 each; `standards: ok` |

The suite held 212 tests before the pass and holds 230 now: three for the git isolation, one for the debt baseline, ten for the evidence contract, one for the policy rules, one for the install state, one for the index filter and one for the languages of the gate. The signing home and the Windows text simulation were not run again after `7a61b53`; the fixes since run no git and write no file. The Windows job of CI runs on the pushed head, and this record does not predict its result.

**The behavior-preserving commits.** `07d5923` (the formatter), `275d31e` (the fleet updater tests) and the three enum commits were each verified against what they replaced. The formatted files parse to the same syntax trees, with no string constant changed. The fleet updater tests keep their 25 names and their assertion calls. The enum commits kept every string constant, and their command-line output is byte-identical. Each commit that changes behavior was checked by a test that fails without it; the install-state test and the class cleanup of the isolation tests were checked by mutation.

**One claim of the pass was wrong and is corrected.** The first enum commit, `1900cc8`, says behavior is unchanged. For a state file holding `null` it was not: its condition raised where the truthiness test had said that nothing is installed. `9f69142` replaced it two commits later with a test that the state is a record, which refuses every malformed file, and added the test the suite lacked. The architecture re-review found it. The commits were not yet pushed, so the message could have been rewritten. It was left as it is and is corrected here, so that the commits and the record of the review that examined them keep their identifiers.

**CI on the completion pass.** The `lint` job is new. The first run on the pass, at `fd0c4a0`, failed one job: `test (windows-latest, 3.9)`, with one error. The `lint` job and the other four test jobs passed.

**The diagnosis, from the failed job's log and not from a rerun.** `test_home_folder_never_reaches_a_fixture_repository` exited 128 at its commit. Its fixture writes a home folder whose `.gitconfig` asks git to sign with a program that does not exist, and the path of that program went into the file as `str(path)` writes it, unquoted. On Windows that is `C:\Users\...\not-a-program`, and a backslash is an escape in a configuration value, so git refuses the file with `fatal: bad config line`. The `git init` and `git add` the test ran before isolating therefore failed, nothing checked their exit codes, and the commit after the isolation found no repository. No product code was at fault.

**The reproduction, without Windows.** A configuration that holds a drive-letter path with backslashes makes every git command fail with `fatal: bad config line 2` on this machine too, and `git init` under it creates no repository. Written quoted and with forward slashes, the same path is read and `git init` succeeds. The orchestrator then ran the test with the path rewritten the way Windows wrote it: the fixture fails at `git init`, at its cause.

**The fix.** `7a61b53` writes the path quoted and with forward slashes, which git accepts on every platform, and makes the fixture check the exit codes of its two commands. The suite passes at that commit on Python 3.9.6 and 3.14.7 and with Windows text writes simulated.

**The push.** One push starts a fresh run on that head. Nothing was rerun. The result is on the pull request, #37. This record was written before the push and does not predict it.

### Architecture review of the completion pass

**The architecture gate ran again.** A fresh read-only agent applied the installed `architecture-review` skill, after confirming that it is byte-identical to the base, to the complete diff at `9f69142` and then at `4e241df`. Its verdict is `APPROVED` at both heads: no blocker, four warnings at the first and none open at the second. Each warning is closed in `117fc8a` and `4e241df`. It judged the ruff adoption authorized under the owner's section 14 and the exclusion of the five untouched files the correct reading of `CLEAN-035`, and it found no assertion weakened. Its record is the re-review section of `261223-fyc-ARCHITECTURE-REVIEW.md`. It is the same-model gate the repository's instructions require before a phase. It is not the independent engine review.

**The gate ran on the pilot's fix and on what followed it.** A fresh read-only agent applied the installed skill, which the orchestrator had compared with the base file by file, to the two code commits after `4e241df`, `7a61b53` and `cb2ae84`. Its verdict for the complete diff at `cb2ae84` is `APPROVED`: no blocker, no warning, three infos. Two became the corrections in `afa1651` and `24cc65e`. The same skill, in a fresh agent each time, reviewed those two and approved the complete diff at `24cc65e` with one info, and then reviewed the test-only commit that closes it and approved at `2cc1d12`. One info is left standing there: a third hand copy of the four language names in a fixture of the evidence tests, which fails loudly if it drifts. It is left as it is. The records are the last three sections of `261223-fyc-ARCHITECTURE-REVIEW.md`. Same-model gate. Not the independent review.


## User Setup Required

Nothing has to be installed for the tools, which stay standard-library-only. A contributor runs the repository's formatter and linter before a commit: ruff at the version `.github/workflows/ci.yml` installs. The owner's decisions that remain are listed above under "What stays open for the owner". The first decides the rest: an independent review of the code, by one more authorized attempt or by the owner's own review in the pull request.

Consumers adopt through the existing workflow after the pull request merges. Section 11 of the pull request body and the README hold the commands.

## Next Phase Readiness

- The implementation and the local verification are complete through the completion pass and the consumer pilot, and no known defect is left open. One requirement is not satisfied: the independent review of the code after `c245be5`. Its budget is exhausted, its one authorized attempt ended without a verdict, and the further attempt the owner authorized on 2026-12-31 waits on the condition recorded under "What stays open for the owner". The owner's instruction for that state is to keep the draft pull request and report the blocked gate accurately. That is the state. No merge and no self-approval.
- Open PR #34, the module split, overlaps this branch on `gda.py`, `README.md` and every test module. Whichever lands second re-applies its changes on top of the other.

## Self-Check

The orchestrator's own checks pass. Every deliverable the owner's sections 3 to 18 name is on the branch, and each gap the audit confirmed is closed in a commit the table names. `gda.py check` exits 0, the package validates with 314 rules, ruff's two checks pass, and the suite passes on Python 3.9.6, 3.11.6 and 3.14.7, under a signing home, with signing through the environment, and with Windows text writes simulated. At `cb2ae84` and at the commits after it the suite passes on Python 3.9.6 and 3.14.7. The consumer pilot ran live on a consumer and confirmed the adoption. It found one defect, which is fixed, with two corrections that the re-review of that fix named. Every test result in this record comes from a run whose exit code was captured directly. The same-model checks that prepared the independent review are named as such wherever they are cited.

One requirement is not met. The independent review is blocked, because the one authorized attempt ended without a verdict and the condition on the further attempt is open. The pull request stays a draft and says so. Nothing after `c245be5` has been reviewed by an independent engine.

---
*Phase: 261223-fyc*
*Status: incomplete at `2cc1d12`: the independent review gate is blocked.*
