---
name: coding-standards-review
description: Apply the nine-check coding-standards checklist, eight checks drawn from the GNUS.AI handbook page for each language in a diff (C++, Dart, Python, TypeScript) plus the dead-code check, as a pass inside every code review, at every depth. Use when writing or validating a code review, preparing the review-engine prompt, or recording the `coding_standards` evidence.
---

# Coding standards review

## Purpose

The three review layers (the reviewer agent, architecture-review, the external engine prompt) review none of the coding standards, so violations merge. This skill is the checklist every code review applies: the nine checks below, eight drawn from the GNUS.AI Software Engineering Handbook page for the language in the diff and one, dead code, named by the owner. The nine checks are the whole pass. Rules on those pages outside them, including layout, test frameworks and tooling, are enforced by each project's own instructions and tools. It is one pass inside the existing review, not a new gate.

## Standards

| Language | Handbook page | Revision | How the page relates to the C++ standard |
| --- | --- | --- | --- |
| C++ | https://docs.gnus.ai/technical-information/software-engineering-handbook/c%2B%2B-coding-standards/ | Revision 2.0 (June 2026) | Is the C++ standard the other three pages extend or adapt. Revision 2.0 supersedes Revision 1.0 (last revised March 2020), the `Coding Standards.md` file in GeniusNetwork. |
| Dart | https://docs.gnus.ai/technical-information/software-engineering-handbook/dart-coding-standards/ | Revision 1.0 (July 2026) | A delta document: "Everything not restated here applies unchanged ... Where Dart idiom conflicts with the C++ rule, this document wins for Dart code." |
| Python | https://docs.gnus.ai/technical-information/software-engineering-handbook/python-coding-standards/ | Undated | "extends the SuperGenius C++ Coding Standards to Python source files" |
| TypeScript | https://docs.gnus.ai/technical-information/software-engineering-handbook/typescript-coding-standards/ | Revision 1.0 (July 2026) | A self-contained adaptation for "TypeScript 5.x / ECMAScript 2022+ codebases", covering "TypeScript and JavaScript source files". |

Required is mandatory; deviations must be approved by the team lead. Recommended should be followed unless there is a compelling reason to deviate. C++ section 1 and TypeScript section 1 state both sentences; Dart ("Rules keep the same classifications as the C++ standard") and Python ("The classifications are identical") reuse them.

## The nine checks

Section numbers refer to that language's page. The handbook landing page supplies the language-agnostic lines the table cites as the handbook line: "Naming Conventions: Use descriptive, meaningful names." and "Comments and Documentation: Write comments explaining "why," not "what."" The language page governs where the landing page conflicts, and where a row cites a page the handbook page governs when this table and the page differ, so a stale cell can never become the rule. The owner governs the dead-code row.

| Check | C++ (Revision 2.0, June 2026) | Dart (Revision 1.0, July 2026) | Python (undated) | TypeScript (Revision 1.0, July 2026) |
| --- | --- | --- | --- | --- |
| Naming that says intent | Types PascalCase (Required, 4.2). Functions and methods PascalCase verb-noun, locals and parameters camelCase, members `m_`, constants `k` + PascalCase (Recommended, 4.1: "New code shall follow this table"). Correct English spelling, no abbreviations except well-known domain terms, identifiers unique within a function (Required, 4.7). | Types PascalCase; functions, methods, variables and fields camelCase with no prefix; private names start with `_`; constants camelCase with no `k` prefix; files and packages snake_case (all Required, 2.2). | Modules, functions, methods and variables snake_case (functions verb-noun); classes and exceptions PascalCase; constants UPPER_CASE; non-public names start with `_`; no Hungarian notation (all Required, 3). | Types PascalCase with no `I` prefix on interfaces and no Hungarian notation (Required, 4.2). Functions and methods camelCase verb-noun, constants UPPER_CASE, correct English spelling (Required, 4.4-4.6). |
| Comments that say why | Handbook line above. `//` for inline comments; block comments preferred over trailing comments (Required and Recommended, 2.3). | Handbook line above; inherits C++ comment discipline. Doxygen-style comments, not `///` dartdoc (Required, 2.5). | Handbook line above. `#` comments; block comments on their own line at the same indentation (Required, 1). | Handbook line above. `//` for inline comments, block comments over trailing comments (Required and Recommended, 2.2). Document workarounds and non-obvious decisions with a linked issue or spec reference (Recommended, 2.2). |
| File and API documentation (Doxygen headers) | Doxygen top-of-file comment on every source and header file; header comments for all public functions and interfaces in the `.hpp` (Required, 2.1 and 2.2). | Doxygen `/** ... */` top-of-file comment on every file and on public APIs (Required, 2.5). | Module docstring; docstrings on all public classes, functions and modules, Google style (Required, 1). | TSDoc top-of-file comment; TSDoc on all exported functions, classes, interfaces and type aliases (Required, 2.1 and 2.2). |
| Magic numbers | No magic numbers: `cppcoreguidelines-avoid-magic-numbers` is Required, with `0, 1, -1, 2` allowed in trivial contexts. No `#define` value constants (Required, 4.5 and 5.16). | Not restated; the page defers to the C++ standard where Dart idiom does not conflict. Constants are camelCase (2.2). | Wire-format and protocol magic numbers are named exactly once in a dedicated constants module (Required, 3). | No magic numbers; wire-format and protocol constants are named exactly once in a dedicated constants module (Required, 4.4). |
| Function size and cohesion | About 100 lines per function, 10-15 pages per module file (Recommended, 8.4). Interfaces minimal and complete (Required, 6.1). | Extract a widget before its build method exceeds a screen of code (Recommended, 2.6). | About 100 lines per function; extract helpers rather than nesting logic (Recommended, 7). | About 100 lines per function, about 400 lines per file (Recommended, 8.1). |
| Dead code | Owner checklist item, not a handbook rule: cite this row, not a section. Unused functions, variables, imports, parameters and commented-out code are findings in every language; a deliberately unused interface parameter is excluded when a comment says so. | Same. | Same. | Same. |
| Language level (C++17 only) | C++17 only; no C++20 or later features (Required, 5.1). | No Dart release stated. Sound null safety everywhere, no `// @dart=2.x` opt-outs, no `!` unless the alternative is measurably worse (Required, 2.3). | No version rule stated. Type hints on all public function signatures (Required, 4). | TypeScript 5.x / ECMAScript 2022+ (scope). `strict: true`; no `any` in new code (Required, 5.1). |
| The error contract | `outcome::result<T>` for fallible operations instead of exceptions in hot paths, declared `noexcept` unless there is a reason to throw; destructors never throw; failed construction through factory functions that return a result (Required, 7.1 and 7.3). | Typed exception classes, never bare strings or generic `Exception()`; FFI errors are converted at the repository or facade layer and never reach widgets (Required, 2.4). | Specific exception types; never bare `except:`; never `except Exception` without re-raising or wrapping; `assert` documents invariants only (Required, 6). | Throw `Error` subclasses; assertions document invariants only; cleanup paths never throw; a failed constructor leaves no partially usable object (Required, 7.1-7.3). A `Result<T, E>` return in hot paths and at API boundaries, one style per module (Recommended, 7.1). |
| Ownership | Prefer the stack; heap through `std::unique_ptr` or `std::shared_ptr`; never raw `new`/`delete` in application code (Required, 5.17). | No ownership rule stated. View models and event/command structs crossing the FFI boundary are immutable value types (Required, 2.3). | Resources are acquired with context managers; files, sockets and locks never rely on `__del__` (Required, 4). | Resource-owning classes implement explicit cleanup and document the ownership contract (Recommended, 6.2). |

## Scope and findings

- Added and modified code in the diff is in scope. A violation already present at the base revision is inherited debt: listed separately, never blocking.
- Test files are covered: the Python page names test harnesses in its scope.
- Generated files are skipped (Dart section 3 forbids hand-editing generated files; C++ section 10.2 says the same). Vendored third-party trees are skipped as a reviewer convention, not a handbook rule.
- One pass inside the existing review call at every depth (quick, standard, deep): no added review round and no added engine invocation.
- Not applicable is stated explicitly, never implied: when no covered-language source remains after the exclusions above, the pass records that reason, and the engine result is still required.
- A standards finding is a violation of a rule or a checklist item, not a style preference, and is never `Info`: it is a `Warning`, or `Critical` when it also causes or risks a bug, and the calling reviewer re-rates any the engine reports as `Info`. An unaccepted finding withholds `gate_verdict: APPROVED`. Acceptance is a fix or a recorded reason: team-lead approval for a Required rule, a compelling reason for a Recommended rule, a stated reason for an owner checklist item.
- The pass depends on the calling reviewer. The reviewer keeps standards findings, including those in test files, even when its own defaults would file them as style or skip test files, and it still invokes the engine when no covered-language source remains. The trusted review workflow verifies that behaviour at adoption with two fixtures, as the Adoption section of `codex-review` requires: a known-defective one and one with no covered-language source.

## Recording the pass

- The calling reviewer puts the nine checks for the languages in the diff into the engine prompt.
- The engine result carries a `## Coding standards pass` section with one of three outcomes: findings, each with its handbook section or checklist row; an explicit no-violations line naming the languages reviewed; or an explicit not-applicable line naming the reason.
- The validated section is kept in REVIEW.md and referenced from its frontmatter as `coding_standards`.
- `gda.py gsd evidence` requires that field and that section.

## Convergence

Follow the shared convergence rules in the Workflow cost section of the AGENTS.md rules block (`rules/core.md` in GeniusDevAgent); that section is the single full copy.

## PR evidence handoff

At the PR gate, including quick tasks, follow the committed PR review evidence contract in [codex-review](../codex-review/SKILL.md). Do not create another review database.
