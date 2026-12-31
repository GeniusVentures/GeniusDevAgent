# Quick Task 261223-fyc: Coding-standards review pass (policy) - Context

**Gathered:** 2026-12-23
**Status:** Ready for planning

<domain>
## Task Boundary

Owner request, verbatim (passed to `/gsd-quick` on 2026-12-23):

```
<DATA_START>
conversation to be be able to make sure coding standards are being met, which they aren't currently.

Why standards get through today
The code review pass has three layers, and none of them reviews coding standards:
• The reviewer agent (~/.claude/agents/gsd-code-reviewer.md, from the GSD toolkit) lists naming and magic numbers under "code quality", but its hard rules say "DO NOT flag style preferences as warnings" and file style issues under Info.
• The architecture review (skills/architecture-review/SKILL.md in GeniusDevAgent) treats the GNUS C++ Coding Standards as authoritative context, then says of its lowest level: "omit trivial style nits". It has no standards checklist.
• The external engine (Codex, via skills/codex-review/SKILL.md) is the one that actually writes the review. It is given "criteria from CLAUDE.md and AGENTS.md" and run at low effort, and nothing asks it for a standards pass.
Separately, nothing in CI or a hook runs clang-format, clang-tidy or dart format, which is why 71 of 93 C++ files drifted and why nothing cleaned up those braces.

GeniusDevAgent, for what needs judgment. These live there, so the fix belongs there and every repo gets it:
• A shared coding-standards-review skill with the checklist a reviewer has to think about: naming that says intent, comments that say why, Doxygen headers, magic numbers, function size and cohesion, dead code, C++17 only, the error contract, ownership.
• Register it for the code reviewer. That is one entry in the agent-skills table in gda.py (line 609).
• Require the standards pass in the engine prompt, and add a coding_standards field to the PR evidence check (gda.py line 794), so a review without that pass fails the gate instead of being trusted.
• One rule line in the C++ rules block making it policy.
That is a policy change, so it goes here as its own PR for approval; an implementation PR can't change the policy that reviews it. For reference, PR #29 has been rebased and merged.
<DATA_END>
```

Readings of the boundary:

- In scope: the judgment half that lives in GeniusDevAgent, so that every repo gets it. That is the shared checklist skill, its registration for the code reviewer, the engine-prompt requirement plus the `coding_standards` PR evidence field, and one rule line making it policy. It includes the mirrors that keep this repository truthful: the README skill names and review roles, the tests, and the documentation lines that name the C++ standards link.
- Out of scope: the formatter and linter half (running `clang-format`, `clang-tidy` or `dart format` in CI or a hook). The request names it as a separate gap.
- Delivery: one policy PR for independent owner approval, separate from any implementation PR (README: "Submit review-policy changes separately for independent owner approval"). Branch `policy/coding-standards-review-pass`, created from `origin/main` 720f1bb. PR #29 is merged on that base, so `rules/cpp.md` there already carries invariant 9.
- This repository has no `.planning/STATE.md` and no `.planning/ROADMAP.md`. Neither is created.
- Open PR #34 ("Split gda.py into one module per job") will conflict with any `gda.py` edit once it is rebased. Keep the two `gda.py` edits as small as possible.

</domain>

<decisions>
## Implementation Decisions

### Standards the pass enforces (owner decision)

- **Decision:** the coding-standards pass enforces the GNUS.AI Software Engineering Handbook page for each language. This widens the pass from C++ only to four languages.
  - C++: `https://docs.gnus.ai/technical-information/software-engineering-handbook/c%2B%2B-coding-standards/`
  - Dart: `https://docs.gnus.ai/technical-information/software-engineering-handbook/dart-coding-standards/`
  - Python: `https://docs.gnus.ai/technical-information/software-engineering-handbook/python-coding-standards/`
  - TypeScript: `https://docs.gnus.ai/technical-information/software-engineering-handbook/typescript-coding-standards/`
- **Date:** 2026-12-23.
- **Source:** the owner's free-text answer, in this session, to the pre-flight question "Which C++ standard should the new coding-standards pass enforce?".
- **Scope:** which standard is the authority, per language. For C++ that is Revision 2.0 (June 2026), which states that it supersedes Revision 1.0 (last revised March 2020), the `Coding Standards.md` file that `rules/cpp.md` line 5 links today.

### What happens after the local commits (owner decision)

- **Decision:** run the code review on the branch and resolve its findings, then push and open the draft PR.
- **Date:** 2026-12-23.
- **Source:** the owner's answer "Code review, then draft PR (Recommended)" to the pre-flight question "Once the change is committed on a local branch, what should happen next?".
- **Scope:** the sequence after the quick task's commits. Pushing is authorized only after that review.

### Orchestrator defaults (proposed, not owner-confirmed)

These follow from the two owner decisions and from the repository's own structure. The PR body must list them so the owner can reverse any of them in review.

- **Rule line location: `rules/core.md`, not the C++ rules block the request named.** The request was written for a C++-only pass. `core.md` is the section every repository adopts and `cpp.md` reaches only C++ repositories (README line 12), so a four-language rule reaches Dart, Python and TypeScript repositories only from `core.md`. It is still one rule line.
- **C++ authority link: `rules/cpp.md` line 5 is repointed to the handbook C++ page.** The owner named that page as the C++ standard. Leaving the link on the superseded 2020 file would make the same rules block name two different authorities, and they conflict on real rules (Revision 1.0 Standard 102 says "Use exceptions rather than returning a failure status"; Revision 2.0 section 7.1 requires `outcome::result<T>`). The two documentation lines that name the old link are corrected in the same commit, which is separable from the rest.
- **Pass scope: added and modified code in the diff.** A violation already present at the base revision is inherited debt: listed separately, never blocking. Grounding: C++ section 12.2 and TypeScript section 12.2 ("Required checks should pass clean on new and modified code"), and the architecture-review rule "distinguish new defects from inherited debt".
- **Findings: never Info.** A violation is a rule violation, not a style preference. It is a `Warning`, or `Critical` when it also causes or risks a bug. An unaccepted finding withholds `gate_verdict: APPROVED`. Acceptance means a fix, or a recorded reason: team-lead approval for a Required rule, a compelling reason for a Recommended rule.
- **One pass inside the existing review call, at every depth** (quick, standard, deep). No added review round and no added engine invocation (Workflow cost rule 1 in `rules/core.md`).
- **Not applicable is stated, never implied.** A diff with no covered-language source records the reason explicitly; the engine result is still required.
- **Generated and vendored files are skipped.** Dart section 3 forbids hand-editing generated files; C++ section 10.2 says the same.

### Claude's Discretion

- Wording and section order of the new skill, commit subjects and test names.
- How the checklist is laid out (table or list), as long as every cell stays grounded in the verified content below.

</decisions>

<specifics>
## Verified touchpoints (origin/main 720f1bb)

- `gda.py` line 609: `"gsd-code-reviewer": ("architecture-memory", "architecture-review", "gsd-consistency-review", "codex-review"),` in `GSD_SKILLS`. Add `"coding-standards-review"` to this tuple only.
- `gda.py` lines 794-797, in `gsd_evidence`: `for field in ("architecture_memory", "architecture_review", "consistency_review", "invocation_evidence"):` raising `record + ": missing " + field + " evidence reference"`. Add `"coding_standards"`.
- `gda.py` line 654: `gsd_configure` adds missing registrations as `global:<name>`, so existing consumer repositories pick the new skill up with `gda.py gsd configure .`.
- `gda.py` lines 65-74: the skill frontmatter check needs a single-line `name` equal to the folder and a non-empty single-line `description`.
- `skills/codex-review/SKILL.md`:
  - line 16, step 3: "Write the prompt file (stage, diff base, affected files, criteria from CLAUDE.md and AGENTS.md, required output; ...)".
  - line 26: "output without an explicit verdict for the exact reviewed revision and the required scope (a refusal or truncated response is not a review)".
  - line 28, step 5: "Write REVIEW.md in the native format: frontmatter `reviewer: <engine>/<model>` ... footer ...".
  - line 50: "`architecture_memory`, `architecture_review`, `consistency_review`, `invocation_evidence`: references to actual evidence in the review body or committed supporting planning records."
- `rules/core.md`: the "## File editing" list is lines 31-34; "## Workflow cost" is lines 36-48 and is the single home of the convergence rules.
- `rules/cpp.md` line 5: the authority link to `https://github.com/GeniusVentures/GeniusNetwork/blob/main/Coding%20Standards.md`.
- `README.md` line 79: "- Skills: `architecture-memory`, `architecture-review`, `gsd-consistency-review`, `codex-review`, `gnus-standup`, `pending-reviews`, `history-export` (opt-in)."
- `README.md` line 178 ("GSD review roles"): one sentence per review skill.
- `docs/tool-checks.md` lines 24-25: question 2 and its expected answer, "the GeniusNetwork `Coding%20Standards.md` link".
- `docs/rules-differences.md` line 5: "The C++ standards document itself is `Coding Standards.md` in GeniusNetwork (...), linked from `cpp.md`."
- `tests/test_gsd_evidence.py` lines 54-66: the `write_record` fixture builds the frontmatter field list.
- `tests/test_skill_text.py` lines 11-17: `POINTER_SKILLS`; the one-home test requires "Workflow cost" and "rules/core.md" in each pointer skill and forbids the phrases listed at lines 65-74; another test forbids "also read" in each pointer skill.
- `tests/test_gsd.py` lines 41-43 already loop over `gda.GSD_SKILLS`, so the registration is covered for configure behaviour.
- Reviewer agent (GSD toolkit, not editable here) `~/.claude/agents/gsd-code-reviewer.md`: line 359 "DO NOT flag style preferences as warnings. Only flag issues that cause or risk bugs."; lines 243-248 file naming and magic numbers under Info; line 361 skips issues in test files; line 165 exits early when no source files remain.
- Installed copies of `architecture-review`, `codex-review`, `gsd-consistency-review` and `architecture-memory` under the home folder are byte-identical to this repository's sources on 2026-12-23.

## Why standards get through today (verified)

- No file in this repository contains a coding-standards checklist. A search for magic number, Doxygen, Allman, naming and clang-format finds only the rule bullets in `rules/cpp.md` and generic mentions, so the new skill duplicates nothing.
- `skills/architecture-review/SKILL.md` line 104: "**Info:** optional improvement; omit trivial style nits."
- The formatter and linter gap the owner describes (no CI or hook runs `clang-format`, `clang-tidy` or `dart format`) is taken as the owner's finding. It was not re-verified here and is out of scope.

## Verified standards content for the checklist

All four pages and the handbook landing page were read on 2026-12-23. Every rule the skill states must come from this section.

**Classifications.** Required is mandatory; deviations must be approved by the team lead. Recommended should be followed unless there is a compelling reason to deviate. C++ section 1 and TypeScript section 1 state both sentences; Dart ("Rules keep the same classifications as the C++ standard") and Python ("The classifications are identical") reuse them.

**How the pages relate.** The Dart page is a delta document: "Everything not restated here applies unchanged ... Where Dart idiom conflicts with the C++ rule, this document wins for Dart code." The Python page "extends the SuperGenius C++ Coding Standards to Python source files". The TypeScript page is a self-contained adaptation for "TypeScript 5.x / ECMAScript 2022+ codebases" and covers "TypeScript and JavaScript source files".

**Handbook landing page, "Coding Standards" (language-agnostic).** "Follow these standards to ensure consistency, readability, and maintainability across all languages". Relevant lines: "Naming Conventions: Use descriptive, meaningful names." and "Comments and Documentation: Write comments explaining "why," not "what."" Its other bullets (snake_case for C++, UPPERCASE constants, functions under 20-30 lines) conflict with the language pages and are not used; the language page governs.

**The nine checks, per language.** Section numbers refer to that language's page.

| Check | C++ (Revision 2.0, June 2026) | Dart (Revision 1.0, July 2026) | Python (undated) | TypeScript (Revision 1.0, July 2026) |
| --- | --- | --- | --- | --- |
| Naming that says intent | Types PascalCase (Required, 4.2). Functions and methods PascalCase verb-noun, locals and parameters camelCase, members `m_`, constants `k` + PascalCase (Recommended, 4.1: "New code shall follow this table"). Correct English spelling, no abbreviations except well-known domain terms, identifiers unique within a function (Required, 4.7). | Types PascalCase; functions, methods, variables and fields camelCase with no prefix; private names start with `_`; constants camelCase with no `k` prefix; files and packages snake_case (all Required, 2.2). | Modules, functions, methods and variables snake_case (functions verb-noun); classes and exceptions PascalCase; constants UPPER_CASE; non-public names start with `_`; no Hungarian notation (all Required, 3). | Types PascalCase with no `I` prefix on interfaces and no Hungarian notation (Required, 4.2). Functions and methods camelCase verb-noun, constants UPPER_CASE, correct English spelling (Required, 4.4-4.6). |
| Comments that say why | Handbook line above. `//` for inline comments; block comments preferred over trailing comments (Required and Recommended, 2.3). | Handbook line above; inherits C++ comment discipline. Doxygen-style comments, not `///` dartdoc (Required, 2.5). | Handbook line above. `#` comments; block comments on their own line at the same indentation (Required, 1). | Handbook line above. `//` for inline comments, block comments over trailing comments (Required and Recommended, 2.2). Document workarounds and non-obvious decisions with a linked issue or spec reference (Recommended, 2.2). |
| File and API documentation (Doxygen headers) | Doxygen top-of-file comment on every source and header file; header comments for all public functions and interfaces in the `.hpp` (Required, 2.1 and 2.2). | Doxygen `/** ... */` top-of-file comment on every file and on public APIs (Required, 2.5). | Module docstring; docstrings on all public classes, functions and modules, Google style (Required, 1). | TSDoc top-of-file comment; TSDoc on all exported functions, classes, interfaces and type aliases (Required, 2.1 and 2.2). |
| Magic numbers | No magic numbers: `cppcoreguidelines-avoid-magic-numbers` is Required, with `0, 1, -1, 2` allowed in trivial contexts. No `#define` value constants (Required, 4.5 and 5.16). | Not restated; the page defers to the C++ standard where Dart idiom does not conflict. Constants are camelCase (2.2). | Wire-format and protocol magic numbers are named exactly once in a dedicated constants module (Required, 3). | No magic numbers; wire-format and protocol constants are named exactly once in a dedicated constants module (Required, 4.4). |
| Function size and cohesion | About 100 lines per function, 10-15 pages per module file (Recommended, 8.4). Interfaces minimal and complete (Required, 6.1). | Extract a widget before its build method exceeds a screen of code (Recommended, 2.6). | About 100 lines per function; extract helpers rather than nesting logic (Recommended, 7). | About 100 lines per function, about 400 lines per file (Recommended, 8.1). |
| Dead code | Owner checklist item. No page states it as a rule: unused functions, variables, imports, parameters and commented-out code are findings in every language. | Same. | Same. | Same. |
| Language level (C++17 only) | C++17 only; no C++20 or later features (Required, 5.1). | No version rule stated. Sound null safety everywhere, no `// @dart=2.x` opt-outs, no `!` unless the alternative is measurably worse (Required, 2.3). | No version rule stated. Type hints on all public function signatures; mypy passes on new code (Required, 4). | TypeScript 5.x / ECMAScript 2022+ (scope). `strict: true`; no `any` in new code (Required, 5.1). |
| The error contract | `outcome::result<T>` for fallible operations instead of exceptions in hot paths, declared `noexcept` unless there is a reason to throw; destructors never throw; failed construction through factory functions that return a result (Required, 7.1 and 7.3). | Typed exception classes, never bare strings or generic `Exception()`; FFI errors are converted at the repository or facade layer and never reach widgets (Required, 2.4). | Specific exception types; never bare `except:`; never `except Exception` without re-raising or wrapping; `assert` documents invariants only (Required, 6). | Throw `Error` subclasses; assertions document invariants only; cleanup paths never throw; a failed constructor leaves no partially usable object (Required, 7.1-7.3). A `Result<T, E>` return in hot paths and at API boundaries, one style per module (Recommended, 7.1). |
| Ownership | Prefer the stack; heap through `std::unique_ptr` or `std::shared_ptr`; never raw `new`/`delete` in application code (Required, 5.17). | No ownership rule stated. View models and event/command structs crossing the FFI boundary are immutable value types (Required, 2.3). | Resources are acquired with context managers; files, sockets and locks never rely on `__del__` (Required, 4). | Resource-owning classes implement explicit cleanup and document the ownership contract (Recommended, 6.2). |

**Test code.** The Python page names "test harnesses" in its scope, so the pass covers test files too.

**Table versus skill.** The table above keeps the handbook pages' wording. Three cells were changed in the skill during review, not here: Dead code is cited as a checklist row and excludes a deliberately unused interface parameter when a comment says so; the Dart language-level cell reads "No Dart release stated"; the Python language-level cell stops at type hints because the mypy clause is tooling. See the corrections below.

**Corrections from independent review round 1 (2026-12-23).** The external review of revision `5d68b49` returned CHANGES REQUIRED (`.planning/quick/261223-fyc-coding-standards-review-pass-policy/261223-fyc-REVIEW.md`). The orchestrator applied these corrections. They are proposals until the owner approves the PR.

- **The pass is exactly the nine checks.** Rules on the handbook pages outside them, including layout, test frameworks and tooling such as mypy, pytest or formatters, belong to each project's own instructions and tools. Reason: the request defines the pass as the nine-item checklist "for what needs judgment", and names the formatter and linter half as separate. The Python "Language level" cell therefore stops at type hints and no longer demands a mypy run.
- **The rule line mandates the pass, not the whole handbook page.** Round 1 made the whole page mandatory for every adopting repository, which collided with this repository's own `unittest` and standard-library-only instructions. The line now says only that every code review applies the nine checks in the same reviewer call and that a review without that pass does not approve the change. It keeps the handbook link with the precedence the reviewer asked for (the language page governs over the landing page).
- **The gate requires the section, not only the field.** The reviewer showed that a record with `coding_standards: body` and no pass in its body passed `gda.py gsd evidence`. `gsd_evidence` now also requires a `## Coding standards pass` heading in each final record. This goes beyond the request's wording ("add a coding_standards field") to meet its stated purpose ("so a review without that pass fails the gate instead of being trusted"). It cannot be reverted alone, and an earlier revision of this record wrongly said it could. Removing the two lines that call the check in `gsd_evidence` fails `test_coding_standards_reference_without_pass_section_fails` and `test_quoted_pass_heading_does_not_pass_the_gate`, strands `has_markdown_section`, `strip_code_and_comments` and the Markdown constants with their tests, and leaves false the README sentence on line 208 and the codex-review sentence on what the gate verifies. Removing the heading constant as well also breaks assertions in `tests/test_skill_text.py` and `tests/test_gsd_evidence.py`. Commit `8f8e82d` additionally carries the tuple wrap and the `write_record` annotations.
- **The skill states its dependency on the reviewer instead of asserting precedence.** The reviewer agent's own rules file style issues under Info and skip test files, and this repository does not control that file. The skill now says the calling reviewer re-rates engine-reported Info findings and keeps test-file findings, and the Adoption section of `codex-review` requires a demonstration of that with a known-defective fixture.
- **Three permitted outcomes.** A pass section holds findings, an explicit no-violations line naming the languages reviewed, or an explicit not-applicable line naming the reason.
- **Citation correction.** Dart section 2.3 covers "view models and event/command structs crossing the FFI boundary"; the table above first dropped "event/command".
- **Still open for the owner, not enforced by this pass.** The handbook Python page marks pytest tests and a mypy pass as Required, while this repository mandates `unittest` and the standard library only. Whether this repository adopts that tooling or records a deviation is an owner decision, listed in the PR body.

**Corrections from independent review round 2 (2026-12-23).** The targeted recheck of revision `c245be5` returned CHANGES REQUIRED with eight new findings (0 Critical, 5 Warning, 3 Info) and used the last external review attempt this gate allows. The orchestrator fixed them afterwards. **These fixes have not been re-verified by the external engine.** They are proposals until the owner approves the PR or authorizes another review attempt.

- **The gate requires a real section.** Round 1's check was a line-prefix match, which a quoted template, an indented line, a longer heading or an empty section satisfied. Round 2's first replacement still rejected a section that opens with a `###` sub-heading. `has_markdown_section` in `gda.py` now requires a `## Coding standards pass` heading at column 0 outside code fences and HTML comments, followed by a line that is neither blank nor a rule before the next heading of the same or higher level. A suffix after the heading, such as ` (round 2)`, is accepted; a longer word such as `passed` is not. Tests cover fifteen real sections, nineteen look-alikes and one quoted heading sent through `gsd_evidence`. Later fixes in `fef287f` and `b368eb3` made the check follow Markdown structure; see the next two bullets.
- **Checked again by same-model agents.** Nine read-only agents then tried to refute the fixes and to break the heading check (run `wf_67fd0501-a31`), and five more checked the rewrite and the records (run `wf_844f1e5b-2c5`). That is not the independent gate, and it used no external engine. The first pass found that the round 2 heading check rejected a real section that opens with a `###` sub-heading, and accepted a template inside a wider fence, a rule or an HTML comment; both are fixed in `fef287f`. The second found that a `<!--` mentioned in prose hid the real heading, that a list item's fence closed at column 0 let a heading through, and that a link definition counted as content; all are fixed in `b368eb3`. The owner then directed that no further verification cycles be run. Known limits that stay: the check does not parse blockquotes, raw HTML blocks other than comments, setext headings, inline code spans, or list structure beyond a fence opened on a list-item line; a tab counts as one column; and it does not read the section's meaning.
- **Python 3.9 is available locally.** `/usr/bin/python3` is Python 3.9.6 and runs the full suite. Earlier revisions of these records said no 3.9 interpreter existed on this machine; that was wrong.
- **Adoption demonstrates both reviewer behaviours.** The `codex-review` Adoption section now names two fixtures: a known-defective one and one with no covered-language source, whose review must still record an engine result with the explicit not-applicable outcome.
- **Eight checks from the handbook, plus the owner's dead-code check.** The skill, its description, `rules/core.md` and README no longer call all nine handbook-derived. Findings cite a handbook section or a checklist row, and an owner checklist item is accepted by a fix or a stated reason.
- **Record corrections.** The false "can be dropped alone" claim is corrected above; the SUMMARY's PR-body list now carries every proposal, including the reviewer dependency, the three outcomes, the dead-code exception, the open tooling question and the migration notice for open PRs; stale inventories are updated.

## Change set

Inventory as planned. Review rounds 1 and 2 changed more; the counts below describe the final tree.

1. `skills/coding-standards-review/SKILL.md` (new). Frontmatter `name: coding-standards-review` and a single-line `description` that says when to use it. Body: purpose; the standards table (language, handbook page, revision, and how the page relates to the C++ standard); the nine-check table above; scope and findings rules (the orchestrator defaults above); how to record the pass (`## Coding standards pass` section in REVIEW.md, the explicit not-applicable line, the `coding_standards` frontmatter reference); a `## Convergence` section pointing to `rules/core.md` in the same words the sibling skills use; a `## PR evidence handoff` section pointing to `../codex-review/SKILL.md` in the same words the sibling skills use. It must also say that a standards finding is a rule violation and not the "style preference" the reviewer agent's hard rule excludes.
2. `skills/codex-review/SKILL.md`. Six edits: step 3 (line 16) requires the checklist in the engine prompt for each language in the diff, or the explicit not-applicable statement; line 26 treats a result without the pass as not a review; step 5 (line 28) keeps the validated pass section and references it as `coding_standards`; line 50 adds `coding_standards` to the field list; line 52 names the field and the section as things the gate verifies; the Adoption section names the two fixtures for the pass.
3. `gda.py`. Four edits: the reviewer tuple at line 609, the evidence field tuple (lines 794-795 of the base revision), `strip_code_and_comments` and `has_markdown_section` with the heading constant, and the section check in `gsd_evidence` that uses them.
4. `rules/core.md`. One rule line in "## File editing": every code review applies the shared `coding-standards-review` checklist in the same reviewer call, and a review without that pass does not approve the change. (Narrowed in review round 1; see "Corrections from independent review round 1" above.)
5. `rules/cpp.md` line 5. The link goes to the handbook C++ page. `docs/tool-checks.md` line 25 and `docs/rules-differences.md` line 5 are corrected in the same commit.
6. `README.md`. Line 79 adds the skill name; line 178 adds one sentence for its role; line 208 states that each final record carries a `## Coding standards pass` section.
7. Tests. Six new tests: `tests/test_gsd_evidence.py` shows a record without the field exits 1, a record whose body has no pass section exits 1, a quoted heading exits 1, and that `has_markdown_section` accepts eleven real sections and rejects sixteen look-alikes; `tests/test_skill_text.py` has the new skill join `POINTER_SKILLS` and one test pin the contract (the reviewer registration, the names and section heading in `codex-review` and the new skill, the four handbook pages, the eight-plus-one split, and that a standards finding is never Info).

## Constraints

- Policy change only. No refactors, no renames, no new dependencies, standard library only, Python 3.9-compatible (CI runs 3.9 and 3.13).
- The new skill must not contain "also read" or any phrase in the forbidden-phrase list in `tests/test_skill_text.py`.
- Never edit installed files under the home folder.
- New and modified Python in this change must itself satisfy the Python standard: docstrings on new functions, UPPER_CASE constants, explicit comparisons.
- Verification commands capture the exit code directly (`python3 -m unittest discover -s tests > FILE 2>&1; echo "exit=$?"`), never through a pipe.
- Consumers adopt through the existing workflow: `python3 gda.py update`, then `gda.py gsd configure .` (new registration) and `gda.py rules update <project>` (rules block) in each project.

</specifics>

<canonical_refs>
## Canonical References

- C++ Coding Standards, Revision 2.0: `https://docs.gnus.ai/technical-information/software-engineering-handbook/c%2B%2B-coding-standards/`
- Dart / Flutter Coding Standards, Revision 1.0: `https://docs.gnus.ai/technical-information/software-engineering-handbook/dart-coding-standards/`
- Python Coding Standards: `https://docs.gnus.ai/technical-information/software-engineering-handbook/python-coding-standards/`
- TypeScript Coding Standards, Revision 1.0: `https://docs.gnus.ai/technical-information/software-engineering-handbook/typescript-coding-standards/`
- Software Engineering Handbook (landing page): `https://docs.gnus.ai/technical-information/software-engineering-handbook/`
- Superseded C++ Revision 1.0: `https://github.com/GeniusVentures/GeniusNetwork/blob/main/Coding%20Standards.md`
- `skills/codex-review/SKILL.md` (engine prompt and PR evidence contract), `rules/core.md` (Workflow cost), `rules/cpp.md` (C++ authority and invariants), `README.md` (policy authority, GSD review roles).

</canonical_refs>

<owner_decisions>
## Owner decisions for the scope extension (2026-12-23)

**Date:** 2026-12-23. **Source:** the owner's message in this session that begins "Continue the existing task 261223-fyc on branch policy/coding-standards-review-pass". **Scope:** this task from that point on. These decisions are settled and are not to be reopened.

### Approved

- Keep the shared coding standards requirement in `rules/core.md`. This settles orchestrator default 1.
- Keep the C++ Revision 2.0 handbook reference. This settles orchestrator default 2.
- Keep the strengthened review section validation, including the Markdown predicate and regression tests. This settles orchestrator default 8.
- Require the coding standards pass without automatically imposing every handbook tooling requirement. This settles defaults 9 and 10.
- Retain Python 3.9+, `unittest` and standard-library-only requirements for GeniusDevAgent.
- Document the applicable pytest and mypy exceptions for GeniusDevAgent specifically.
- Preserve the existing review effort and budget policies: default limits, effort categories and attempt counting stay as they are.

### Authorized

- One additional targeted independent Codex review attempt for the exhausted gate, after the extension's changes and local verification are complete. It must go through the approved extension mechanism and preserve all previous attempt counts, findings and dispositions. No counter resets, no launcher bypass, no manufactured review stages, no weakened independence. If the mechanism cannot accommodate it, keep the gate blocked and open a draft PR.
- Commit, push the existing branch and open a PR against `main`. No merge and no self-approval.
- Unsigned commits on this branch, authorized on 2026-12-29 after commit signing through 1Password had blocked every commit: "You don't need to sign the commits". Commits are made through a one-off `commit.gpgsign=false` option and the global configuration is not changed.

## Owner decisions after the completion pass (2026-12-30 and 2026-12-31)

**Date:** 2026-12-30 and 2026-12-31. **Source:** the owner's messages in this session, the directive that begins "Do not merge PR #37 or claim completion" and the message that begins "Go, with the following conditions". **Scope:** this pull request and the work that follows it.

### Approved

- The completion pass of 2026-12-30: review the change against the original requirements, complete every incomplete item, fix defects at their root, decide routine matters autonomously, weaken no test, standard, review requirement or evidence check, add no review gate, reset no review budget, keep the pull request in draft and do not claim completion. The pass is recorded in the summary.
- The ruff adoption, the git signing isolation and the enum conversion (2026-12-31). They were decided without asking under the owner's section 14 and are now approved.
- The fix of this repository's own rule consumption goes into a separate pull request, where `AGENTS.md` requires agents to read the rules from `rules/` directly and managed blocks stay for consuming repositories (2026-12-31).

### Authorized, and the condition found open

- One additional independent review attempt, "provided the trusted base policy permits it. Do not reset counters, bypass the launcher, or weaken the review policy" (2026-12-31). The prompt must be concise, with file paths and commit references, and must ask for an explicit assessment of unnecessary complexity, duplicated rules, excessive token consumption, unresolved TODOs, incomplete implementations, and whether the evidence gate enforces the intended policy.
- The condition was examined on 2026-12-31 and the attempt was not launched. The trusted base policy permits the extension: its rule 5 ends "Only explicit owner authorization may extend the budget". No approved execution path exists for a second one at this gate. The installed launcher is the trusted base version and has no extension option. The launcher on this branch, the path approved on 2026-12-23, is capped at one extension per gate by its code and by the rule 5 text of this branch, and that one was spent on 2026-12-30. Launching the engine without the launcher would bypass it, and raising the cap would change the review policy inside this pull request, which the owner directed not to be expanded or weakened.
- It needs an owner decision: approve amending rule 5 and the launcher so that one further attempt is admitted per recorded owner authorization, or review in the pull request instead. Until then the gate stays blocked.

### Directed

- Keep PR #37 in draft until the independent review requirement is satisfied. Coordinate with PR #34 before merging; material changes caused by conflict resolution require review. Do not expand the scope of PR #37 further.
- In the separate pull request: verify rule loading in fresh Claude Code and Codex sessions and after context compaction; preserve the trusted-base review requirements for policy changes; investigate self-adoption of the existing GSD configuration and evidence checks; prefer existing mechanisms over new scripts, tools, gates or duplicated documentation; add the minimum regression tests.
- Before the fleet rollout, run a live consumer pilot with a known standards violation and a task with no covered-language source, and confirm that the agents load the correct rules, apply them and produce valid review evidence.
  - Done on 2026-12-31, on a temporary clone of a real repository from which nothing was pushed. Both pilots confirmed the adoption: the engine loaded the installed package, reported every planted violation under a C++ rule of the package and recorded a block the gate could check, and a documentation-only change recorded `not_applicable`, which the gate accepted. The gate refused a record that was not approved and a copy with its approval forged. The pilot's second review raised three new true findings, so the gate's acceptance after a fix on a C++ change was not reached. The pilot found one defect in the index's language filter, fixed in `cb2ae84` (part 21). The summary holds the detail.
- Use native editing tools. No generated scripts to edit source files. No unfinished implementations, placeholder logic or unauthorized TODOs.

### Directed (2026-12-23)

- Let the running verification finish before modifying the branch. Done: run `wf_844f1e5b-2c5` completed and its demonstrated defects are fixed in `b368eb3` and `0a7bd2f`.
- Do not start a new GSD task. Update this task's plan, summary and decision records.
- Do not directly modify upstream GSD toolkit files.
- Do not run repetitive adversarial verification cycles. Resolve demonstrated defects and proceed to delivery.
- Do not distribute unapproved policy from this branch into production repositories.
- Continue autonomously.

### Still proposals

Orchestrator defaults 3 to 7 and 11 to 13 and 15 of the first round were not addressed. They stay proposals for the PR. Default 3, which limits the pass to added and modified lines, is replaced by the full-file cleanup policy below.

</owner_decisions>

<design>
## Extension design (orchestrator, 2026-12-23)

Implements the owner's sections 2 to 19. Each part names the requirement it serves.

### 1. Standards package: `standards/` at the repository root (sections 3, 4, 6)

| File | Namespace | Content |
| --- | --- | --- |
| `coding-standards.md` | `CORE`, `ARCH` | Common entry point: handbook landing-page requirements, the language index, precedence and loading rules, the topic index, architecture index. `TEST` and `DOC` are reserved and hold no rule in this version: each cross-cutting testing and documentation requirement already has one home in `REV`, `CLEAN` or `AUTO` |
| `cpp.md` | `CPP` | Handbook C++ Revision 2.0 |
| `dart.md` | `DART` | Handbook Dart Revision 1.0 |
| `python.md` | `PY` | Handbook Python page |
| `typescript.md` | `TS` | Handbook TypeScript Revision 1.0 |
| `review-checklist.md` | `REV` | Manual review requirements, tool evidence, findings and record requirements (sections 10, 11, 13) |
| `cleanup.md` | `CLEAN` | Full-file cleanup policy, safety, debt model (sections 7, 8, 9) |
| `autonomy.md` | `AUTO` | Autonomous decisions, ownership checks, exceptions mechanism (sections 14, 15, 16) |
| `manifest.json` | | Version, sources, document hashes, namespaces, superseded and retired mappings |
| `sources/*.txt` | | Normalized text of the five handbook pages, produced by the tool |

**One authoritative definition per rule.** Handbook rules live only in the language and common files. The nine-check table in `skills/coding-standards-review/SKILL.md` becomes a list of rule groups that name rule IDs. The "C++ implementation rules" list in `rules/cpp.md`, which restates handbook rules, becomes a reference to the `CPP` rules. Policy that the managed rules block already carries, such as the C++ hard invariants and the Workflow cost rules, stays where it is: the standards reference it by ID and location and do not restate it. The nine hard invariants get `ARCH-001` to `ARCH-009` labels in their headings in `rules/cpp.md`.

**Rule format.** One source of truth: the Markdown. Every rule is a level-3 heading, one metadata line of backticked `key=value` tokens, then the requirement text.

```
### CPP-020 · Compile-time constants and magic numbers

`origin=handbook` `classification=Required+Recommended` `applies=C++` `severity=Warning` `check=clang-tidy:cppcoreguidelines-avoid-magic-numbers` `manual=Confirm the check ran clean on the whole file` `source=cpp:4.5` `exceptions=team-lead,compelling-reason`

Requirement text.
```

Keys: `origin` is `handbook` or `policy`. `classification` is `Required`, `Recommended` or `Required+Recommended`, and the text says which part is which. `applies` is a comma list without spaces such as `C++`, `Dart`, `Python`, `TypeScript`, `TypeScript,JavaScript`, `all`, `tests`, `build`, `generated`. `severity` is `Warning` or `Critical`. `check` is `tool:rule`, `tool:config-file` or `tool:all` for a whole-tool run, or `none`. `manual` says what a reviewer verifies by reading, or `none`. `source` is `document:section`, with the document ID as the manifest names the page (`cpp`, `dart`, `python`, `typescript`, `handbook`), comma-separated when several, or `policy:reference`. `exceptions` is one or more of `team-lead`, `compelling-reason`, `owner-approval`, `project-exception`, or `none`.

A principle the page states without a label is Recommended, never Required, so the package does not make mandatory what the page leaves unlabelled. An unlabelled sentence in the page's own imperative words, such as shall, always, never or do not, is Required. A rule of Genius Ventures policy is not tied to a page and lives in the document of its namespace; a rule about one repository, such as this repository's own tooling exceptions, lives in that repository's exceptions file and not in the shared package.

Identifiers match `[A-Z][A-Z0-9]*-[0-9]{3}`. Numbers are never reused. `manifest.json` lists `retired` IDs, and the validator rejects a document that defines one.

**Coverage mapping.** Each standards document that comes from a handbook page ends with a section `## Source coverage` holding a table `| Source section | Requirement lines | Rules |`, one row for every heading of its source page that starts with a number, keyed by that number, and for every unnumbered heading of the landing page, keyed by its title. The middle column counts the page's own labelled lines, written as `2 required, 1 recommended`, or `none`. The last column is a comma list of rule IDs, or `no requirement` for a section that holds examples, tooling or a link only. The validator counts the labelled lines in the snapshot itself and fails when a row's counts differ, when a section has no row, or when a section with a required line cites no rule that is Required.

Each document's entry in `manifest.json` names the source pages it covers, so the validator knows which snapshot to compare it with. Documents that are Genius Ventures policy only name none and need no coverage table.

**Fidelity.** One rule per source statement, or per small group of statements on one point. Every `Required:` and `Recommended:` line of a source page maps to a rule that names the same classification. Unlabelled normative sentences in a source section are captured by that section's rule. Nothing mandatory is omitted, weakened or reinterpreted. Handbook rules and Genius Ventures policy are distinguished by `origin`.

**Rule groups by topic.** Documents refer to each other by namespace and source section, never by another document's rule numbers, so the documents can be written and revised independently. The topic index in `coding-standards.md` names, for each of the nine review checks, the source sections of each language page that hold its rules.

### 2. Tool: `standards_tool.py` at the repository root (sections 4, 5, 6, 16)

Standard library only, Python 3.9+. The installer copies it into the skill folder beside the standards, so it needs no checkout of this repository. The default standards directory is `standards/` beside the tool, which is right in the repository and in both installed layouts. Commands:

- `resolve [--standards DIR] [--languages a,b] [--review] [--repo PROJECT]`: prints JSON with the package version and the ordered local files to load: `coding-standards.md`, one file per language, `review-checklist.md` when `--review` is given, and the project's exceptions file when it has one. Each entry carries its path and SHA-256. Exit 1 when a file is missing or its hash differs from the manifest. This is the offline, selective, deterministic resolution.
- `check [--standards DIR] [--repo PROJECT]`: validates the package, and the project's exceptions file when present. Exit 1 on any error.
- `index [--standards DIR] [--namespace X] [--languages a,b]`: prints the rule index as JSON, parsed from the Markdown. No stored index exists.
- `upstream [--standards DIR]`: fetches each source, extracts its text, and reports a hash mismatch and a unified diff against the snapshot. Writes nothing. Exit 0 unchanged, 1 different, 2 fetch failed.
- `snapshot [--standards DIR]`: rewrites the snapshots and the source hashes in the manifest. Network. A maintenance step whose result is reviewed in a pull request.
- `freeze [--standards DIR]`: rewrites the document hashes in the manifest. Run after editing a document, together with a version bump by hand.

`check` enforces: the manifest parses and has a version, sources, documents and namespaces; every document exists with a matching hash; every rule has a valid, unique, unretired ID in a registered namespace, a title, and all eight keys with valid values; every coverage table matches its snapshot's sections; every `ARCH` ID named in the standards appears in `rules/cpp.md`; an exceptions file has, for each entry, an `id`, a `rule` that exists, a `scope`, a `reason`, an `alternative`, an `approval` and a `review` condition.

**Exceptions file:** `standards-exceptions.json` at the root of an adopting repository, with `repository` and `exceptions` entries of those eight fields. This repository's own file records its pytest and mypy exceptions. An implementation agent cannot exempt its own change: an exception exists only with an approval reference.

### 3. Distribution and version management (section 6)

- `gda.py`: `desired_files` installs the tool as `coding-standards-review/standards_tool.py` and every `*.md` file and the `manifest.json` of `standards/` under `coding-standards-review/standards/`, in both skill folders. Snapshots are not installed. Fresh install, upgrade, the ownership guard, update and uninstall follow from the existing mechanism. `check()` runs the package check. `gda.py standards <command>` delegates to the tool with this repository's `standards/`. `GSD_SKILLS` registers `coding-standards-review` for the planner, plan checker, executor and verifier as well as the code reviewer, so the standards reach planning, implementation and verification.
- `rules/core.md` gains a short "Engineering standards" section: where the installed standards are, how to load only what a task needs, the cleanup requirement, and the exceptions file. The managed block references standards and does not restate them.
- Every review record names the standards package version it used.

### 4. Full-file cleanup (sections 7, 8, 9)

`CLEAN` rules in `standards/cleanup.md` carry the policy in the owner's words. `rules/core.md` states the requirement and points to them. The skill tells planners and executors to apply it. The evidence block records what was reviewed in full and what was corrected, and the gate cross-checks it against the pull request's changed files.

### 5. Formatter and static analysis (section 10)

`REV` rules require the implementer to apply the project's approved formatter and safe corrections and to capture tool, version, command, files, exit status, diagnostics and what is missing. Reviewers run non-modifying checks. A tool-reported violation of a mandatory rule is at least a Warning. A check that was not run is recorded as such and never as passed. No tool is installed, upgraded or replaced to obtain a pass.

### 6. Review integration (sections 11, 12, 13)

- `skills/coding-standards-review/SKILL.md`: roles for planner, executor and reviewer, local loading through the tool, rule groups by ID, the evidence format, exceptions.
- `skills/codex-review/SKILL.md`: the engine prompt carries the standards references, the relevant rule IDs, the changed-file inventory, the cleanup requirements, the tool evidence, the manual review requirements and the approved exceptions. The evidence contract adds `standards_version` and the evidence block.
- `skills/architecture-review/SKILL.md` and the playbook: wording that drops findings is narrowed so that mandatory violations and incomplete cleanup stay reportable, while subjective noise is still left out.
- Upstream reviewer limits are not relied on and are not claimed to be overridden. The enforcement this repository controls is the deterministic gate: `gda.py gsd evidence` rejects a record whose evidence is absent or unsupported. Tests demonstrate it.

**Evidence block.** Inside the real `## Coding standards pass` section, one fenced `json` block:

```
{
  "standards_version": "1.0.0",
  "outcome": "no_violations",
  "languages": ["python"],
  "files": ["gda.py"],
  "automated_checks": [{"tool": "python -m unittest discover -s tests", "status": "passed",
                        "result": "Ran 150 tests, OK, exit 0", "files": ["tests"]}],
  "manual_rules": ["CORE-004", "PY-012", "CLEAN-001"],
  "cleanup": {"reviewed_in_full": ["gda.py"], "corrected": 0, "remaining": [], "excluded": []},
  "findings": [],
  "missing_verification": [],
  "exceptions": [],
  "disposition": "pass"
}
```

`outcome` is `no_violations`, `findings`, `not_applicable` or `generated_only`. `not_applicable` needs a `reason` and may leave `languages` empty. Each finding has `id`, `rule`, `severity` (`warning` or `critical`), `origin` (`introduced` for a violation new in the change, `existing` for one the full-file cleanup found in a modified file), `path`, `line`, `description`, `evidence`, `correction`, `disposition` (`fixed`, `accepted` or `open`) and `exception`. Each `missing_verification` entry has `check`, `impact` and `exception`. `exceptions` lists the IDs of the project's approved exceptions the review applies.

The gate requires: a real section, as today; the block to parse and to carry every key with the right type; `standards_version` to equal the approved package's version, read through one function in `gda.py`; every finding's `rule` to be a well-formed ID and no finding to be `open`; check statuses to be `passed`, `failed`, `not_run` or `unavailable`, with a result for `passed`; `manual_rules` to be non-empty unless the outcome is `not_applicable`; every exception named, in `exceptions` or in a finding, to exist in the project's exceptions file at the base revision; and every changed file in a covered language that still exists at the head to be either in `cleanup.reviewed_in_full` or in `cleanup.excluded` with a reason. The Markdown parser gains no features: its fence tracking is refactored to expose the blocks it already finds.

### 7. Autonomous decisions, ownership, exceptions (sections 14, 15, 16)

`AUTO` rules in `standards/autonomy.md` state the decision order, the routine decisions to make without asking, the escalation list, the rule to continue independent work when blocked, the ownership checks to make before planning or modifying code, and the exceptions mechanism. `rules/core.md` points to them. The skill repeats none of it.

### 8. Review budget extension (section 1)

The policy already lets the owner extend the budget, but nothing implements it. `skills/codex-review/review_budget.py` gains `--extension REFERENCE`: one further attempt at most per task and gate, admitted only with a non-empty reference, recorded in the same attempts table, with the task total unchanged. `rules/core.md` and the codex-review skill state that the reference must be the owner decision recorded in the native review record.

### 9. Known limits, recorded not hidden

- The architecture invariants stay in the managed block. Dart-only, Python-only and TypeScript-only repositories do not receive them.
- The gate checks the shape and the bindings of the evidence. It does not read its meaning.
- The Python files this change touches are cleaned up as a whole, in plans 06, 07 and 09. Part 10 records what that covers and what stays open for the owner's decision.
- No production repository is changed from this branch. Adoption is exercised with temporary fixture repositories, and the rollout commands are documented.

### 10. Whole-file cleanup of this change's Python files (plans 06, 07, 09)

The limit this part first recorded, that this pull request leaves `gda.py` as it is because the cleanup collides with PR #34, is withdrawn. The owner's sections 7 and 9 require the cleanup of every modified file and forbid dismissing a violation because it predates the task. The collision with PR #34 is a cost of sequencing, not a reason to keep the violations.

An `ast` inventory of the ten Python files, taken on 2026-12-23 at `74e629d`:

| File | Functions | Without docstring | Public without hints | Truthiness conditions | Backslash continuations | Names not verb-noun |
| --- | --- | --- | --- | --- | --- | --- |
| `gda.py` | 75 | 59 | 10 | about 70 | 7 | 20 public, 18 private |
| `standards_tool.py` | 36 | 4 | 0 | about 44 | 3 | about 18 public |
| `skills/codex-review/review_budget.py` | 4 | 3 | 3 | about 10 | 1 | 2 public |
| Seven test modules | 156 | 135 | 19 | a few | 7 | 16 helpers |

Ten of the public functions without hints are the evidence helpers this change added, and `standards_tool.py` and two test modules are new files, so part of the debt was introduced here.

Decisions, each routine under the decision order of `AUTO-002`:

- **D10.1 Order and commits.** Documentation and hints, then the hoisting of the evidence checks, then names, then conditions and layout, then f-strings, then removals. One commit for each, and each leaves the suite green.
- **D10.2 Column limit.** 120, which `PY-004` accepts for consistency with C++. The base revision's `gda.py` already had 19 lines between 101 and 120 columns and one over 120. Lines that exist stay; lines that are written or changed stay within 100 columns where wrapping is enough.
- **D10.3 Names.** Every function in the touched production modules and test modules is verb-noun, with `PY-008` rated above the repository's naming convention by the decision order. That includes `rules_add`, `rules_update`, `rules_check`, `gsd_configure` and `gsd_evidence`, which become `add_rules`, `update_rules`, `check_rules`, `configure_gsd` and `check_gsd_evidence`. The command names do not change, and `main` keeps its name. A search of all of `GeniusVentures` for Python that imports `gda`, `gda_fleet_update` or `standards_tool`, on 2026-12-23, found only this repository's own test suite, so no rename crosses a consumer.
- **D10.4 The evidence gate.** The ten functions nested in `gsd_evidence` become module-level private helpers that take `repo` as their first argument, and the checks made on one review record become `_validate_review_record`. PR #34's `gdalib/gsd_evidence.py` makes the same cuts; its helper names are not reused because they are not verb-noun.
- **D10.5 Conditions.** `PY-011` is applied as written. Every condition that is not already a boolean becomes an explicit comparison, in a commit of its own because a wrong comparison changes behavior.
- **D10.6 Strings and paths.** `.format()` calls become f-strings and `os.path` calls become `pathlib` calls where a method does exactly the same thing.

Recorded, not done. Each of these needs an owner decision or a design change, so it is not ordinary cleanup:

- **`PY-010`, Required.** The closed vocabularies are tuples of strings checked by membership: in `gda.py` `RULE_SECTIONS`, `SKILL_TARGETS`, `STANDARDS_COMMANDS`, `EVIDENCE_OUTCOMES`, `EVIDENCE_LANGUAGES`, `CHECK_STATUSES`, `FINDING_SEVERITIES`, `FINDING_DISPOSITIONS` and `FINDING_ORIGINS`; in `standards_tool.py` `COMMANDS`. Converting them to `enum.Enum` changes how values cross the JSON, Git and command-line boundaries. Recommended action: the owner either approves a project exception or asks for the conversion in a change of its own.
- **`PY-017`, Recommended.** 23 `break` or `continue` statements in `gda.py` and 25 in `standards_tool.py`, most of them the `for` and `else` search idiom. Removing them rewrites the control flow of loops for no change in behavior.
- **`PY-003`, `PY-008`, `PY-024` and `PY-032`, Required.** The repository has no formatter or linter configuration and no `pyproject.toml`, `setup.cfg` or `.flake8`, and `ruff` and `mypy` are not installed. `black 25.1.0` is on the machine already: run in check mode only, at 120 columns, it would reformat all 15 Python files. No formatter or linter is adopted here, because adopting one is a toolchain decision. Until the owner decides, a review of this repository records the formatter and the linter as missing verification.
- **`PY-030`.** Covered by the approved exception `GDA-PY-TESTS`.

PR #34 moves every function of `gda.py` into `gdalib/` and rewrites every test import. Whichever of the two lands second re-applies its `gda.py` and test changes on top of the other.

Architecture review of plans 06, 07 and 09 before execution, with the checks of the `architecture-review` skill:

- **Ownership.** No rule, helper or constant is created outside the module that owns it.
- **Reuse.** The hoisted helpers are moved, not copied. No second Markdown parser, evidence validator or inventory script enters the repository.
- **Dependencies.** None added. Python 3.9 and the standard library only.
- **Boundaries.** The three plans touch disjoint files. Plan 08 lands first because it changes what two of the same files do.
- **Verification.** The suite runs on both interpreters after every commit, and the output of `gda.py check`, `standards_tool.py check`, `index` and `resolve` captured before the cleanup is compared with the output after.
- **Risk.** The condition rewrites can change behavior. They sit in a commit of their own and receive a read-only equivalence review of every changed condition after the merge.

Verdict: no blocker.

### 11. The installed package check (plan 08)

The adoption tests found that `standards_tool.py check --repo <project>` exits 1 with 175 lines from every installed copy, so the verification the README tells a project to run could never pass. The installer does not distribute the handbook snapshots, `check` validated the coverage mapping against them, and it demanded `rules/cpp.md` of the adopting project, which receives the `ARCH` invariants in its `AGENTS.md` block.

`check` now has two modes. Plain `check` validates what an installed copy has and the project's exceptions file, and prints a second line that names what it did not check, so a pass is never read as the full check. `--full` adds the snapshot hashes, the coverage rows and the `ARCH` labels of the repository that owns the package, and needs `--repo`. `gda.py check` and `gda.py standards check` always pass `--full`, so nothing in this repository is skipped because a file happens to be absent. The snapshots stay undistributed. The command an adopting project runs does not change.

- This repository has no formatter, linter or type checker and adopts none in this change, so a review of it records the formatter and the linter as missing verification. `standards-exceptions.json` holds only the two exceptions the owner named, pytest and mypy. An entry excepts its whole rule, so no entry may claim to except one step of a rule.
- Section 17's Implementation items, the correction of existing formatting drift, full-file static analysis, the separation of mechanical and behavioral changes, and its Autonomy items, routine decisions and escalation, are covered by rule text and by the gate's record checks only. They are behaviors of an agent in a consuming project, and this repository has no formatter or static analyzer to drive. The Summary's coverage map says so row by row.

### 12. Corrections from the review of the complete diff against the trusted base

The owner's section 19 requires the complete diff to be reviewed against the trusted base policy before the independent review. On 2026-12-24 a read-only pass compared the head `fa9cf8c` with `720f1bb` from four angles, and a second agent tried to refute each finding. The enforcement and owner-coverage angles completed: thirteen findings, all confirmed. The documentation and handbook-fidelity angles were turned away by an API rate limit and are run again. This is a same-model check that prepares the independent review. It is not that review and changes no verdict.

| Finding | Disposition | Where |
| --- | --- | --- |
| `REV-026` pointed at a File editing bullet that no longer holds the pass rule | Fixed: it names the first bullet of `## Engineering standards`. | `standards/review-checklist.md` |
| The skill's acceptance sentence, "a fix or a recorded reason", named no approver and was looser than the base's accepted owner exception | Fixed: acceptance is a fix, or a reason recorded with the approval the rule's `exceptions` entry names. | `skills/coding-standards-review/SKILL.md` |
| The skill's example evidence block passed the gate verbatim for a change that touches only `gda.py` | Fixed: its version is a placeholder, so a copy as written never passes. Pinned by a test. | the skill, `tests/test_skill_text.py` |
| `GDA-PY-TOOLING` claimed to except one step of `PY-032`; an entry excepts its whole rule, so it excepted formatting, linting and the test run too, wider than the owner authorized | Fixed: the entry is removed. Two exceptions remain, pytest and mypy. | `standards-exceptions.json`, `README.md` |
| The gate accepted a finding whose rule ID was well formed but named no rule, and any text in `manual_rules` | Fixed: both must name a rule of the approved package, read through the tool's index. | `f4a5cb3` |
| The gate did not require the list of files on an automated check, though the skill and `REV-005` said it did | Fixed: the list is required and may be empty only for a check that did not run. | `f4a5cb3` |
| The launcher admitted `--extension` before a gate was exhausted, and the authorization was then spent on an attempt the gate already had | Fixed: the launcher refuses the option while routine attempts remain. The rules and the skill say so. | `14803a9` |
| The rules made the Codex launcher the only path for every owner extension | Fixed: for another engine the authorization is recorded in the native review record, as at the base. | `rules/core.md` |
| The `ARCH` rules carry `severity=Warning` while an architecture review calls the same breach a Blocker | Fixed by one sentence: the two scales differ, and each is stated. | `standards/coding-standards.md` |
| The managed block omitted JavaScript, which the gate and the package cover | Fixed. | `rules/core.md` |
| No test placed a test module in the cleanup cross-check | Fixed: one case added. | `f4a5cb3` |
| The retrieval dates in the manifest are UTC and the documents say 2026-12-23 | Fixed: the README says the dates are UTC. | `403a3d5` |
| Test fixtures did not turn commit signing off, so every test that commits failed on a machine whose global configuration signs commits | Fixed for the three modules this change touches: their fixture commands pass `-c commit.gpgsign=false`. `tests/test_fleet_update.py` has the same exposure and is untouched by this change. Part 13 records it with the recommended fix. | `bc4414c` |

Every row is fixed. The text corrections are commit `403a3d5`, and the four that change Python are `bc4414c`, `14803a9`, `f4a5cb3` and `307c00d`. They were made after plans 06 and 07 and before plan 09, which then cleans the test modules.

**The second pass, 2026-12-29.** The two angles that the rate limit had turned away were run again against `307c00d`, and each finding was confirmed by a second reader before it was acted on. The documentation angle compared 140 statements with the tool and confirmed seven. The fidelity angle compared 490 statements of the language documents with their snapshots and confirmed five. Thirteen in all.

| Finding | Disposition | Commit |
| --- | --- | --- |
| The README said `resolve` fails on an installed copy that was not updated. Such a copy agrees with its own manifest and passes; the gate's `standards_version` check is what catches it | Fixed. | `8773466` |
| The exceptions file needs a `repository` key and a list-shaped `scope`, and the tool requires `review` on every entry; no document said so | Fixed in the README and in `AUTO-019`, `AUTO-020`. | `8773466`, `a03e10f` |
| The gate rejects an outcome that does not match the findings list, and a changed file that is missing from `files`; the skill's list named neither, and the gate's message for the second named the wrong cause | Fixed in the skill and the README. Each omission now has its own message, changed together with the test that pins it after plan 09. | `8773466`, `782bd53` |
| An unapproved exception on a missing check or on an excluded file is rejected too; the skill named only two of the four places | Fixed. | `8773466` |
| The engine-prompt skill credited `resolve` with rule IDs, which come from `index` | Fixed. | `8773466` |
| `resolve` never lists `cleanup.md` or `autonomy.md`, and the skill did not say how to load them | Fixed: the skill says to read them by path. | `8773466` |
| The landing page's contributor guidelines state two lines the package carried nowhere, while the coverage row said the section holds no requirement | Fixed: both are in `CORE-008` as Recommended, and the row names it. | `a03e10f` |
| Three documents stated unlabelled mandatory sentences as Required without saying where Required comes from | Fixed: each states the reading once. | `a03e10f` |
| The TypeScript document had dropped four code examples the page gives under Required rules | Fixed: restored as the page prints them. | `a03e10f` |
| The documents gave the read date as 2026-12-23 and the manifest as 2026-12-24 | Fixed: the documents name the UTC date the manifest records. | `a03e10f` |
| The topic index said the Dart page states nothing on ownership, while `REV-019` points at its section 2.3 | Fixed: the cell names 2.3. | `a03e10f` |

The package check earned its place in this pass. The first form of the `CORE-008` source list was rejected, because a source entry must be written as `document:section` for each of its sections, and the commit holds the corrected form.

Two document hashes changed with the text. `python3 gda.py standards freeze` rewrote them in the manifest, and `gda.py check` and `gda.py standards check` pass. The package version stays 1.0.0: no revision of it has reached `main`.

### 13. Commit signing, the usage limit and the recovery

After commit `fa9cf8c` no commit could be created: the user's global git configuration signs every commit through 1Password, and the signing agent refused. No commit was made unsigned until the owner said so, and no configuration file was changed.

On 2026-12-29 the owner authorized unsigned commits on this branch. They are made through a one-off `commit.gpgsign=false` option on each commit.

What happened to the cleanup in between:

- Both cleanup executors were stopped by the model's five-hour usage limit on 2026-12-24 UTC: plan 06 while it verified task 6.5 and plan 07 while it verified task 7.4. Neither wrote its summary. The temporary folder that held their per-task patches was cleared afterwards.
- The task trees they had written with `git write-tree` remained in the object store. On 2026-12-29 the orchestrator identified each by its content and rebuilt one commit per task from the exact tree: plan 06 tasks 6.1 to 6.4 and plan 07 tasks 7.1 to 7.3, with each commit's tree compared with the tree it was built from. Tasks 6.5 and 7.4 were finished but unverified when the executors stopped. Their changes, still in the executors' working trees, were applied as the next commits and verified afterwards. Task 6.6 had not started; the orchestrator did it.
- The suite's result at each rebuilt commit is in the Summary.

The review of the complete diff also found that the test fixtures did not turn commit signing off, so every test that creates a commit failed or waited on a machine configured to sign. The three modules this change touches now pass `commit.gpgsign=false` for their temporary repositories. `tests/test_fleet_update.py` has the same exposure and is not touched by this change. Its helper is one line, but the updater under test commits in the fixture repository itself, so a correct fix also isolates that subprocess from the global configuration. It is recorded here with that as the recommended fix.

### 14. The architecture gate

Before the independent review, a fresh read-only agent applied the installed `architecture-review` skill to the complete diff and wrote `261223-fyc-ARCHITECTURE-REVIEW.md`. It reviewed base `720f1bb` against head `6776132` and approved: no blocker. It confirmed that the base gate's 24 checks survived the restructuring, that the launcher's routine path is unchanged and its extension is exactly one attempt only after the gate's routine attempts, that every wording change in the skills narrows an exemption or names a mechanism the base permits, and that `gda.py` holds no second parser of the rule format.

Its two warnings and two of its three infos are fixed in `9fa2438`, `72775dd`, `0fd1160` and `2352c98`. The first warning was a real gap in the proof: every exceptions fixture existed at both revisions, so the tests would have passed against a gate that read the head. One case now places the file only at the head, and the test fails against a gate changed to read the head. The second warning was two rules the skill stated without an identifier; they are `REV-034` and `REV-035`. The reviewer confirmed the fixes at `0fd1160` with the same verdict. The third info is recorded for the owner: the reference given with `--extension` is bound by policy and not verified by code, which is the trust model the base already has for `--reason`.

It judged every open item in the Summary acceptable as recorded. It stated what it could not verify: the evidence for the owner's decisions is the implementer-side verbatim record of the owner's message, and no independent artifact exists. The final approval of a policy change is the owner's approval of the pull request.

### 15. The authorized attempt, and two gaps it exposed

The one attempt the owner authorized ran on 2026-12-30 at `86c9bc6`. The calling reviewer confirmed first that the installed launcher is the trusted base version, that it has no `--extension`, and that the branch's launcher changes only that option. It ran the branch's launcher by path, as attempt 3 of 3, with the owner's reference stored beside the attempt, at effort `medium` on the `architecture` trigger. The engine reached the launcher's limit of 300 seconds and returned an empty result. The attempt is spent. It was not repeated, no counter was reset and no raw engine call was made. The record, `261223-fyc-REVIEW.md`, is blocked, and the Summary states what stands and what does not.

On its own account the calling reviewer raised a gap in this repository's exceptions. Two decisions follow, each made by the orchestrator as a correction of a demonstrated defect:

- **D15.1 The mypy pass has its own rule.** `PY-014` held two Required sentences of the page, type hints and a clean mypy pass. An exceptions entry covers a whole rule, so the mypy exception also excused missing type hints, which the owner wanted kept. The mypy pass is `PY-033`, with both of the page's statements as its source, and the exception names it. `PY-014` keeps the type hints. Commit `64dcc35`.
- **D15.2 An exception excuses a finding only on the rule it names.** The gate checked that an exception was in the project's file at the base revision, and nothing more. One approved exception could accept a finding about any rule. The base file is now read as each exception's ID with its rule. An entry that names no rule approves nothing. An exception on a finding must name that finding's rule. Commit `a213645`.

Both commits change code after the revision the attempt reviewed. Their tests pass. Neither has had an independent review, and the Summary says so.

The calling reviewer recorded a lesson for any future attempt: a prompt of 56.8 KiB that carried 23 findings to re-verify did not finish in the launcher's 300 seconds. A future prompt points to the disposition table by path and carries fewer findings verbatim.

### 16. CI on Windows

The first CI run on the pull request, at `2fb925d`, failed two tests on Windows and passed its other jobs. Both tests compared bytes that differed only by CRLF. The cause was a second copy of the fixture writer, in `tests/test_standards.py`, which wrote in text mode: Windows turns every LF into CRLF there, and the fixture package is built through that module. The product was right. The installer and the tool pin LF on every platform.

The diagnosis came from the failed job's log, and nothing was rerun. The orchestrator reproduced the mechanism on this machine by patching `Path.write_text` to translate LF to CRLF as Windows text mode does. The two tests failed with the CI's own messages before the fix and passed after it, and the whole suite passed under that simulation on Python 3.9 and 3.14. Commit `d75c3b2` keeps one writer, with the newline pinned, and makes `tests/test_check.py` import it. This change had introduced the duplicate, and its tests had never run on Windows before the pull request did.

A second Windows condition was ruled out and not assumed away. The repository's `.gitattributes` holds `* text=auto eol=lf`, so a working tree has LF on every platform whatever `core.autocrlf` says. The orchestrator confirmed it on a checkout made with `core.autocrlf=true`.

The records and the fix went to the remote in one push, so that CI ran once more for this change and not twice. The result of that run is on the pull request.

### 17. Git fixture isolation (completion pass of 2026-12-30)

**The defect.** Every fixture repository of the tests inherited the global and the system git configuration of the machine. Under a configuration that signs commits, all 25 tests of `tests/test_fleet_update.py` failed. Three modules had each carried `-c commit.gpgsign=false` on their own commits since `bc4414c`, which covers one setting on one path. The updater under test commits in the fixture itself (`commit_rules` in `gda_fleet_update.py`), and it runs inside the test process, building each git environment from `os.environ`. Three tests call `gda_fleet_update.main()` or `publish()` directly, so isolating only the module's own helper left one test failing: `test_enumeration_failure_fails_closed`, which calls `publish()` in-process.

**The decision.** One helper, `isolate_git(test)` in `tests/test_check.py`, called once in the `setUp` of each module that runs git. It replaces the global and the system configuration with an empty file (`GIT_CONFIG_GLOBAL`, `GIT_CONFIG_NOSYSTEM`), drops every `GIT_CONFIG_*` variable of the environment, because configuration passed that way overrides the files, and replaces the environment of the test process until the test ends, so every git a test starts and every tool that runs in the process inherits it. The test's cleanup restores the environment and removes the file. When git would still read the machine's configuration, which a Git older than 2.32 does because it does not know `GIT_CONFIG_GLOBAL`, the helper stops the test with a message that says so.

**Why that and not the option on every command.** An option on each command leaves hooks, identity, every other setting and the in-process updater exposed, and each new call site has to remember it.

**The verification.** With a home folder that signs commits through a program that always fails: 25 failures of 212 tests before the change, at `1167ede`, and 226 of 226 passing after it. The same with the signing passed through `GIT_CONFIG_COUNT` environment pairs. Three tests pin the helper: a changed file does not inherit what the environment passes, a home folder that asks for a signature does not reach a fixture commit, and a git that reads the machine's configuration is refused.

**The file it touched.** `tests/test_fleet_update.py` became a modified file, so the whole file was brought into the standard in a commit of its own (`275d31e`): a docstring and type hints on every function and test, names that say what they do, no backslash continuation, the exit statuses and the hook mode as named constants, and two helpers for what several tests repeated. The comparison of the two versions found the same 25 tests and the same assertion calls in each, and one assertion added.

**A defect in the new tests, found by the architecture re-review.** Two of the three tests of the helper changed the environment inside a `with` block and then called the helper, whose cleanup restores the environment it found. The cleanup ran after the block had ended, so it put the changed environment back into the process for every test that followed: a stale `HOME` and the control's `GIT_CONFIG_*` variables. No later test read them, so nothing failed. The tests now hold the environment through a cleanup that is registered before the isolation and is released last, and a cleanup of the class compares the environment with the one it found and names what changed (`4e241df`). Checked by mutation: a hold that is never released makes the class report the eight variables the leak left behind. The digest the tooling test uses moved in the same commit to `tests/test_check.py`, the module that holds the helpers the test modules share.

**The first CI run on the pass failed one of these tests on Windows (`7a61b53`).** The fixture's `.gitconfig` named a signing program by a path written as `str(path)` writes it, unquoted. On Windows that path holds backslashes, and a backslash is an escape in a configuration value, so git refused the file. The fixture ran `git init` and `git add` under that file before isolating; both failed, nothing checked their exit codes, and the commit after the isolation found no repository. The path is now written quoted and with forward slashes, and the fixture checks the exit codes of its two commands. The mechanism was reproduced on this machine with a drive-letter path, before the fix and after it.

### 18. Ruff: the formatter and linter, the debt baseline and CI (completion pass of 2026-12-30)

**The requirement.** `PY-003` (ruff format), `PY-024` (ruff check: isort), `PY-032` (format, lint, type-check and test before committing) and the ruff half of `PY-008` are Required. The owner excepted pytest and mypy for this repository and nothing else. `REV-003` asks for the project's approved configuration and toolchain, and the repository had none.

**The decision, through the order `AUTO-002` fixes.**

1. The owner's section 14 lists formatting configuration, mandatory standards enforcement, CI check placement, tool version pinning and incremental enforcement of existing technical debt as routine decisions to make without asking, and forbids asking the owner to confirm ordinary choices. The directive of 2026-12-30 forbids substituting a known-limitations entry for implementation.
2. The approved decisions keep the tools standard-library-only. Ruff is a development tool: neither `gda.py` nor `standards_tool.py` imports it, and both run without it.
3. The standards make the format and lint duties Required, and the owner wrote exceptions for two other duties only.
4. The repository's convention is no new dependency that can be avoided. The standard library has no formatter and no linter, so the duty cannot be met without the tool unless the owner excepts it, and a change cannot write its own exception (`AUTO-022`). CI already pins its one tool by tag, so ruff is pinned by version.
5. The smallest implementation is one tool for formatting, linting and import order.

Section 10 forbids a silent install. This one is recorded: the version is written in `.github/workflows/ci.yml`, and `pyproject.toml`, `README.md` and `AGENTS.md` point at it.

**The configuration** (`pyproject.toml`). A line length of 100, which is the value `PY-004` recommends; its allowance of 120 is for a team that prefers consistency with C++, and this repository has no C++. Target Python 3.9. The lint rules `E4`, `E7`, `E9`, `E501`, `F`, `I` and `N`: the default set, line length, imports and naming, which are what the Python page checks with a tool. Only Python files are included, because ruff also formats Python code inside Markdown, and the planning records are history. `src = [".", "tests"]`, so that the repository's own modules sort as first-party.

**The scope.** `CLEAN-035`: a modified file does not authorize a repository-wide reformat. The formatter ran on the thirteen Python files this change had modified (`07d5923`). Each parses to the same syntax tree as before: no string constant and no other constant changed, and no docstring lost a word. What ruff reported was then fixed (`95dcf7b`): two imports nothing used, one variable nothing read, one import block out of order, one assigned lambda that had silenced `E731` by hand, and thirty-five lines over 100 columns, which are docstrings split into a summary and its detail and strings split into pieces that concatenate to exactly the text they held.

**The debt baseline.** Five Python files had been touched by no change when the standard was adopted: `gda_fleet_update.py`, `skills/pending-reviews/pending.py`, `tests/test_agents.py`, `tests/test_pending_reviews.py` and `tests/test_standup_examples.py`. They are excluded in `pyproject.toml` and pinned by content in `tests/test_tooling.py`, with the digest the installer itself uses. A change to one of them fails that test until the file is brought into compliance and its exclusion and its baseline entry are removed. This is incremental enforcement (`CLEAN-041`, `CLEAN-045`), not an allowance: the gate, not a promise, ends each exclusion. Formatting those five files here would be the repository-wide reformat `CLEAN-035` reserves for the owner's approval.

**CI.** A `lint` job on `ubuntu-latest` installs `ruff==0.17.8` and runs `ruff format --check` and `ruff check` on every push and pull request. It is a check and not a review gate: it adds no approval and no review round, and it changes no review budget.

**mypy.** The mypy pass stays excepted by the owner's decision (`GDA-PY-MYPY`, rule `PY-033`). The entry's reason said the repository takes no new dependency, which ruff made inaccurate, so the reason now says what is excepted and why it still holds (`bb6849f`). The rule, the scope and the approval are unchanged.

### 19. The evidence contract, bound to what it claims (completion pass of 2026-12-30)

The gate checked the shape of the evidence block and little of what it says. A read-only audit probed `describe_evidence_problem` at `1167ede` with blocks a record should never have carried, and each passed. The gate now refuses them (`bd16c8f`). The contract is written once, in the skill, and the table says why each binding has the form it has.

| The gate accepted | It now requires | Why |
| --- | --- | --- |
| Any text as `disposition`, empty text included | `pass` | The record states one overall result (`REV-028`), and only a pass passes the gate. |
| A check that ran with no version, no command and no exit status | `version`, `command` and `exit_status` on every check that ran | The nine items `REV-005` names for a tool run, in fields a program can read (`REV-032`). |
| A failed check with an empty result | A non-empty `result` on every check | A passed check carries what it printed, a failed one its diagnostics, one that did not run the reason. |
| A failed check with no finding | `outcome` `findings` | A tool-reported violation is at least a finding (`REV-006`). |
| A check that did not run and no missing verification | A `missing_verification` entry whose `check` is the tool | A missing check is recorded with its impact (`REV-008`, `REV-028`). |
| A finding marked accepted with neither exception nor approval | One of the two | Acceptance is an approved exception or a recorded approval (`REV-035`). |
| A finding marked accepted on a rule whose exceptions entry is `none` | A fix for such a rule | `REV-035`: such a rule is accepted by a fix alone. `read_package_rules` reads the entry from the tool's rule index. |
| Two findings with one id | Distinct ids | `cleanup.remaining` refers to findings by id. |
| A negative `corrected`, or one below the violations fixed | Not negative, and at least the findings recorded `existing` and `fixed` | The count may include corrections that are no finding of their own, so it is bound from below only. |
| Any text in `cleanup.remaining` | Exactly the ids of the accepted findings | What remains is what the findings record as accepted, and nothing else (`CLEAN-029`). |
| An excluded file with any reason | `generated`, `vendored` or `third_party`, or an approved exception that covers the file's `rule` | `CLEAN-036` names the categories; anything else needs an approval (`AUTO-022`). |
| A reviewed or cited file whose language is not in `languages` | Each one's language in `languages` | Section 5: the languages of the diff are the ones loaded and reviewed. |
| `not_applicable` or `generated_only` with a file reviewed in full | None reviewed | Both outcomes mean there is no reviewed source. |
| An exception on an excluded file or a missing check that covers another rule | The entry's `rule` | The rule a213645 applied to findings, on the two places it skipped. |
| A value that is only an angle-bracketed token | Text that says something | The form of the skill's example is a placeholder, and a placeholder is no evidence (`REV-031`). |
| A CMake file outside the cross-check | `CMakeLists.txt` and `*.cmake` demanded like source | The package lists CMake as a C++ file type (`CPP-058` to `CPP-060`). |

**The architecture re-review of the pass** approved it with four warnings, each reproduced against the real package, and closed in `117fc8a`:

| The gate still accepted | It now requires | Why |
| --- | --- | --- |
| A check recorded as passed with an exit status other than 0 | `passed` exits 0 | A run that did not exit 0 did not pass. A failed check may exit 0, because clang-tidy and other tools report violations and still exit 0; it is bound to its findings instead. |
| An approval that was any non-empty text | An object with `kind` and `reference`; the kind is one the finding's rule names, and a project exception stands in `exception` | `REV-035` names the approval a rule's `exceptions` entry allows. `read_package_rules` returns each rule's entry, read from the tool's index. |
| A record with neither an automated check nor a missing verification | One of the two, unless the outcome is `not_applicable` | Silence is no evidence. |
| A finding that cited a file outside the reviewed files | A path in `files`; for an `existing` finding, one in `cleanup.reviewed_in_full` | A finding is about a file the record reviewed; the cleanup found an existing violation in a file it reviewed in full. |

The skill also says now that a tool which could not finish is `not_run` or `unavailable`, with what happened as its result.

**The skill's example.** It gains the new fields. A test proves that with the approved version the example passes the gate's own check for a change that touches `gda.py` alone, and that as written it is refused. So the one place the shape is written stays the shape the gate validates.

**One sentence of the skill.** It sent the reviewer to the topic index for every manual rule; the index covers nine checks and the manual rules are seventeen. It now says that each manual rule names its own language sections.

**Section 17, the bullets that had no executable check.** `test_cleanup_and_autonomy_rules_reach_the_agent` pins the rules the owner named for implementation and for autonomy, and the sentences of the managed rules block that carry them.

### 20. Enums for the closed vocabularies, and two explicit conditions (completion pass of 2026-12-30)

Part 10 recorded `PY-010` as needing an owner decision, because the conversion "changes how values cross the JSON, Git and command-line boundaries". A second reader refuted that reason: a member's value is the same string, so every boundary sees the same bytes. The decision is made under `AUTO-003`.

Each closed vocabulary is now defined once as an `enum.Enum`, and the module constant is the tuple derived from it, in the same order with the same strings (`1900cc8`, `fffcab0`, `b9df655`). The constants stay tuples: a membership test in a tuple is safe for a value that cannot be hashed, such as a list arriving in JSON, and argparse receives plain strings, so its help text is the same. The three exit codes of the standards tool are an `enum.IntEnum`. The vocabulary tuples this change added in part 19 are converted too.

Verified: the suite on Python 3.9 and 3.14, twenty-nine command-line texts and standard outputs byte-identical to the tree before the conversion, and no string constant dropped or reworded.

One commit message of that conversion overstates. `1900cc8` says behavior is unchanged, and for a state file holding `null` it was not: the condition it wrote, `len(state) == 0`, raised where the truthiness test had said that nothing is installed. Two commits later `9f69142` replaced it with a test that the state is a record, which refuses every malformed file. The suite had no case for a malformed state file, which is why the commit's checks were green. It has one now.

Two conditions in `gda.update` relied on truthiness (`PY-011`). The first now tests that the state read from disk is a record and not only that it is empty (`9f69142`): a hand-edited state file holding `null`, a number or a list made the command fail on its first access to the record, and it now refuses with the message of a missing one. One new test covers a missing file and four malformed ones; with the earlier condition, the list case fails it.

### 21. The language filter of the index (consumer pilot, 2026-12-31)

The pilot ran `standards_tool.py index --languages cpp` and received 99 rules with no C++ rule. The C++ page names its language in each rule's `applies` as the handbook page does, `C++`. The filter lowercased each value and compared it with the language's own name, `cpp`. The alias that maps one to the other, `LANGUAGE_ALIASES`, existed, and it was applied to the name given on the command line alone. No test filtered the index by `cpp`.

The fix, `cb2ae84`, applies that alias to both sides. One function, `canonical_language`, holds the step: strip, lowercase and map through the alias. The command line's lookup calls it and the filter calls it, so a language name is normalized in one place. No page, manifest or snapshot changes. The gate is not affected either way: it reads the index without the filter.

Rewriting the pages so that each C++ rule says `cpp` was the alternative. It is rejected. The pages reproduce the handbook as printed, and a filter should know the language's own name for it.

Two tests cover it. The fixture package filtered by `cpp` and by `C++` proves the alias in both directions. The real package filtered by each of its four languages proves that no other language has the same defect. For C++ the expected set leaves out the four rules of the page that apply to build files and to generated files only, `CPP-058` to `CPP-061`, and includes the architecture invariants, which apply to C++ although they live in the entry point. With the old filter both tests fail.

### 22. Two corrections the re-review of that fix named (2026-12-31)

A fresh read-only agent applied the installed `architecture-review` skill to the two code commits after `4e241df` and approved the complete diff at `cb2ae84`, with no blocker and no warning. It left three infos. Two were corrections to code this change adds, so they are made here.

**An empty language list.** `split_languages` returned an empty list for a value that names no language, although its contract says `None` when none was given. The two commands then disagreed. `resolve` treats an empty list as no filter and loads every language. `index` filtered by an empty set, printed no rule and exited 0. A caller that builds the list from a diff could read "no rule applies" from an empty change, which is the same misleading answer the pilot met. The parser now returns `None` when no name remains, so both commands see no filter. A command line that names a language nobody knows is still refused by name. One test pins the empty value for both commands. With the old parser it fails.

**The languages of the gate and of the package.** The gate accepts the language of an evidence block by membership in `EVIDENCE_LANGUAGES`, its own vocabulary. The tool holds the same four names in `LANGUAGES`, and nothing tied the two. A language added to the package and not to the gate would be refused in every record that names it, and the refusal names the language, so the gap is loud when it is met. One test now fails when the two differ. The two stay separate vocabularies: the gate runs the tool as a command and reads the package through what it prints, and does not import it. Making them one is a change to that boundary and not a correction.

The re-review of the two corrections found the same names in two more places. The gate maps each file suffix to a language, and a language the gate accepts and no suffix maps to would never be required in a record, with nothing to say so. The same test now holds the suffix map to the vocabulary (`2cc1d12`). The test of the skill's example read the example's languages against a hand-written tuple of the four names. It reads them against the gate's vocabulary now, as an earlier finding had the gate's key list read against its own.

The third info was that the summary still named `4e241df` as the last commit that changes product code. The summary names the current head.

</design>
