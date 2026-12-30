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
  added: none (standard library only; Python 3.9-compatible)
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
  modified:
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
completed: 2026-12-30
---

# Quick Task 261223-fyc: Coding-standards review pass (policy) Summary

**A shared `coding-standards-review` checklist (nine checks: eight from the four handbook language pages, plus dead code) now runs inside every code review, is registered for `gsd-code-reviewer`, is required in the codex-review engine contract, and is enforced by a `coding_standards` field and a `## Coding standards pass` section that `gda.py gsd evidence` rejects without, with exit 1 — plus one rule bullet in `rules/core.md` and the C++ authority link repointed to the handbook page.**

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

Each of these needs a decision or a toolchain the owner controls, so it is recorded rather than done.

1. **Formatter and linter for this repository (`PY-003`, `PY-008`, `PY-024`, `PY-032`).** The repository has no formatter or linter configuration, and `ruff` and `mypy` are not installed. `black 25.1.0` is on this machine: in check mode only, at 120 columns, it would reformat all 15 Python files. No formatter was adopted here. Until the owner approves an exception or a toolchain, a review of this repository records the formatter and the linter as missing verification.
2. **Enums for closed sets of values (`PY-010`, Required).** The closed vocabularies in `gda.py` and `standards_tool.py` are tuples of strings checked by membership. Converting them to `enum.Enum` changes how values cross the JSON, Git and command-line boundaries. The owner can approve a project exception or ask for the conversion in a change of its own.
3. **The TypeScript page contradicts itself** on camelCase for variables and parameters: its summary table says Required, its body says Recommended. Both are reproduced as printed.
4. **The handbook's Smart Contract Projects page has no document in the package.** It was not in the four pages the owner named.
5. **Four cleanup safety rules are Critical:** `CLEAN-019` (a serialization or storage format change), `CLEAN-020` (a database schema change), `CLEAN-022` (a change to financial calculations) and `CLEAN-023` (a change to security or authorization semantics), each when introduced silently.
6. **This repository's own pull requests cannot pass `gda.py gsd evidence` structurally.** `.planning/config.json` does not exist at the base revision, so the gate has no reviewer configuration to check against. Opting GeniusDevAgent into its own evidence gate is a separate owner decision.
7. **PR #34, the module split, overlaps this branch** on `gda.py`, `README.md` and every test module. Whichever lands second re-applies its changes on top of the other.
8. **The reviewer agent's own rules live in the GSD toolkit,** which this repository does not control: style under Info, test files skipped, an early exit when no covered-language source remains.
9. **`tests/test_fleet_update.py` still depends on the machine's signing configuration.** On a machine that signs commits through an agent, its 25 tests fail or wait unless signing is off for the test process. This change does not touch that file. Its helper is one line, but the updater under test commits in the fixture repository itself, so a correct fix also isolates that subprocess from the global configuration.
10. **Factory functions named `build_` or `make_` rather than `create_`.** `PY-008` prefers `create_` for factory functions. This change names its constructors of values with verbs that say what they build: `build_desired_files` in `gda.py`, `build_parser` in the tool, and test helpers such as `build_evidence_with` and `make_fresh_repo`. Each meets the verb-noun rule that is Required. The preference is read as applying to object factories. If the owner wants `create_` on every constructor-like function, it is one mechanical rename.

### Known limits

- The gate validates the shape and the bindings of the evidence. It does not read its meaning.
- The Markdown parser reads headings, fences and comments only. It does not parse blockquotes, setext headings, inline code spans or list structure beyond a fence opened on a list-item line.
- The `ARCH` invariants are stated in full only in the managed block for repositories that adopt the `core` and `cpp` sections. A repository that adopts Dart, Python or TypeScript alone does not receive them.
- `standards_tool.py` is one module of about eleven hundred lines. It stays one file so that a skill folder is complete on its own.
- No production repository is changed from this branch. Adoption is exercised with temporary fixture repositories only.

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
| Correction of existing formatting drift | Policy only: `CLEAN-003`, `REV-005`, `REV-008`. The evidence statuses are tested by `test_automated_checks`. |
| Full-file static analysis | Policy only: `CLEAN-010`, with the same evidence test |
| Detection of remaining mandatory violations | `test_findings`, `test_every_required_key_is_checked_with_its_type` |
| Preservation of unrelated untouched files | `test_update_twice_leaves_the_block_and_never_touches_project_files`, `test_edited_file_left_alone`, `test_foreign_skill_skipped_and_reported` |
| Generated and vendored file handling | `test_evidence_gate_demands_generated_source_and_never_the_submodule`. Vendored trees: `CLEAN-036`, policy only. |
| Submodule ownership | `test_evidence_gate_demands_generated_source_and_never_the_submodule` |
| Separation of mechanical and behavioral changes | Policy only: `CLEAN-032`. This pull request's commits are the example. |
| Standards reaching the actual engine prompt | `test_the_engine_prompt_carries_the_standards_and_the_evidence`, `test_coding_standards_pass_is_registered_routed_and_recorded` |
| Formatter evidence reaching the reviewer | `test_automated_checks`, which also proves the gate requires the files a tool covered; `test_the_engine_prompt_carries_the_standards_and_the_evidence` |
| Mandatory violations surviving cosmetic suppression | `test_mandatory_standards_findings_stay_reportable` |
| Test files being included | `REV-011`, and `test_cleanup_cross_check_against_changed_source_files` places a test module in the cross-check |
| Empty or unsupported evidence rejected | `test_record_without_evidence_block_fails`, `test_evidence_that_is_not_json_or_not_an_object_fails`, `test_block_outside_the_pass_section_is_not_evidence`, `test_quoted_pass_heading_does_not_pass_the_gate` |
| Stable rule IDs in findings | `test_findings`, `test_cited_rules_must_be_rules_of_the_package`, `test_rule_ids_come_from_the_package_through_its_tool`, `test_every_rule_id_outside_the_package_names_a_rule` |
| Missing tools reported honestly | `test_automated_checks`, `test_missing_verification_entries_need_check_impact_and_exception` |
| Full-file cleanup evidence validated | `test_cleanup_cross_check_against_changed_source_files` |
| Routine decisions without unnecessary clarification | Policy only: `AUTO-010`, `AUTO-012` |
| Genuine owner decisions still escalated | Policy only: `AUTO-013` |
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
| Python compatibility | `test_module_is_python_39_syntax_with_hints_and_docstrings` checks syntax only. The runtime check is the suite run on Python 3.9.6, in the final verification below. |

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

No formatter or linter was run. None is configured or installed, and the repository takes no new dependency. That is the first open item above.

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

Two commits change code after the revision that attempt reviewed, `64dcc35` and `a213645`. Their tests pass. They have had no review beyond the orchestrator's.

On its own account, and not as engine findings, the calling reviewer judged that the items recorded for the owner are the owner's to decide in the pull request and not defects in this change, with one exception it called a real tension: the closed vocabularies are tuples of strings while the change's own `PY-010` is Required. It raised the exception gap that `64dcc35` and `a213645` close. It recorded a lesson for any future attempt: a prompt of 56.8 KiB carrying 23 findings to re-verify did not finish in 300 seconds.

## Issues Encountered

- **Commit signing became unavailable.** The user's global git configuration signs every commit through 1Password, and the agent refused. No commit was made unsigned until the owner authorized it on 2026-12-29. No configuration file was changed.
- **The model's five-hour usage limit stopped both cleanup executors** before they could commit, and the temporary folder with their patches was cleared. Nine commits were rebuilt from the task trees that remained in git's object store.
- **Two rate limits turned away two reviewers** in the review of the complete diff. They were run again to completion.
- **The adoption tests found a product defect.** The installed package check could never pass. Fixed at the source in plan 08.
- **The external review budget for gate `pr` was exhausted** after two attempts on 2026-12-23. The owner authorized one further attempt. It ran on 2026-12-30 and timed out at the launcher's limit without a result, so the gate is blocked.

## User Setup Required

Nothing has to be installed. The owner's decisions that remain are listed above under "What stays open for the owner". The first three decide the rest: a formatter and linter for this repository, whether this repository adopts its own evidence gate, and whether `create_` is wanted on every constructor-like function.

Consumers adopt through the existing workflow after the pull request merges. Section 11 of the pull request body and the README hold the commands.

## Next Phase Readiness

- Implementation and local verification are complete, and the independent architecture review approved the diff with no blocker. The independent review gate is blocked: the one attempt the owner authorized ended without a verdict. The owner's instruction for that outcome is to open the draft pull request and report the blocked gate accurately. That is the next step. No merge and no self-approval.
- Open PR #34, the module split, overlaps this branch on `gda.py`, `README.md` and every test module. Whichever lands second re-applies its changes on top of the other.

## Self-Check

The orchestrator's own checks pass. Every deliverable in the table above is on the branch. `gda.py check` exits 0, the package validates with 314 rules, and the suite passes on Python 3.9.6, 3.11.6 and 3.14.7. Each cleanup commit was shown green on its own. Every test result in this record comes from a run whose exit code was captured directly. The same-model checks that prepared the independent review are named as such wherever they are cited.

One gate does not pass. The independent review is blocked, because the one authorized attempt ended without a verdict. The pull request is opened as a draft and says so. Two facts belong next to any claim of completeness: nothing after `c245be5` has been reviewed by an independent engine, and two commits that change code came after the revision the authorized attempt reviewed.

---
*Phase: 261223-fyc*
*Completed: 2026-12-30*
