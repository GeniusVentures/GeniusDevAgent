# Review checklist

This document is part of the GeniusDevAgent standards package; `coding-standards.md` is the entry point and holds the loading and precedence rules. Its source is the owner's instructions for the scope extension of task 261223-fyc, a message received on 2026-12-23; that date is the source's revision. The source is a session message and has no URL; its verbatim copy is held in the task's records of the GeniusDevAgent repository.

This document is policy only. Every rule is Genius Ventures engineering policy: `origin=policy`, `classification=Required`, `source=policy:owner-extension-2026-12-23/<section>`, where the section number is the one in the owner's instructions and the level-2 headings carry those numbers. Where a rule sends the reviewer to the language rules, those rules keep their own classifications and exceptions, and this document names them by namespace and source section, never by rule number.

## 10. Formatter and static analysis enforcement

### REV-001 · Implementer applies the formatter and safe corrections

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the evidence shows the approved formatter and the safe corrections were applied to every changed file before review was requested` `source=policy:owner-extension-2026-12-23/10` `exceptions=none`

Implementation agents must apply the appropriate formatter and safe corrections before requesting review. Which formatter is the project's is the question REV-003 settles; the whole-file scope of the run is in `cleanup.md`, section 7.

### REV-002 · Reviewers use non-modifying checks

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm every reviewer tool run was a check and not a fix, and left the reviewed files as the implementer wrote them` `source=policy:owner-extension-2026-12-23/10` `exceptions=none`

Independent reviewers must use non-modifying checks. A reviewer who finds a violation records it as a finding under section 13; the correction belongs to the implementer.

### REV-003 · Discover the approved configuration and toolchain

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript` `severity=Warning` `check=none` `manual=Confirm the evidence names the project's configuration files and the tool versions they pin` `source=policy:owner-extension-2026-12-23/10` `exceptions=none`

Discover the project's approved configuration and toolchain; do not assume one. The owner's examples: C++ uses clang-format and clang-tidy; Dart uses dart format and dart analyze; Python uses the project-approved formatter, static analysis and type checking; TypeScript uses Prettier where applicable, ESLint and the TypeScript compiler checks. Use approved pinned versions where available.

### REV-004 · Never change tooling to obtain a pass

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the tool versions in the evidence match the project's pins and no dependency was installed for the run` `source=policy:owner-extension-2026-12-23/10` `exceptions=none`

Never silently install dependencies, change tool versions or replace approved tooling to obtain a successful result.

### REV-005 · Evidence of a tool run

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each tool run in the evidence carries all nine items, or names the item that is unavailable` `source=policy:owner-extension-2026-12-23/10` `exceptions=none`

Capture actual evidence, including: tool and version; command executed; files checked; exit status; relevant diagnostics; corrections applied; remaining violations; approved exclusions; missing or unavailable checks.

### REV-006 · A tool-reported violation of a mandatory rule is at least a Warning

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm no tool-reported violation of a mandatory rule was recorded below Warning or filed as style` `source=policy:owner-extension-2026-12-23/10` `exceptions=project-exception`

A tool-reported violation of an applicable mandatory engineering requirement is at least a Warning, subject to the established severity policy and approved exceptions.

### REV-007 · Subjective preferences are not findings

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read each finding for the rule it cites; a finding with no rule behind it is a preference and is removed` `source=policy:owner-extension-2026-12-23/10` `exceptions=none`

Subjective preferences are not findings. A finding names the mandatory rule it violates; a tool-reported violation of a mandatory rule is a finding under REV-006 whatever a reviewer instruction calls style.

### REV-008 · A missing check is never shown as passed

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm every check marked passed carries a result, and every check not run is recorded as not run or unavailable` `source=policy:owner-extension-2026-12-23/10` `exceptions=none`

A missing required check must not appear as a passing check.

## 11. Manual engineering review

### REV-009 · Maintain explicit manual review requirements

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the review record lists the manual rules it applied` `source=policy:owner-extension-2026-12-23/11` `exceptions=none`

Maintain explicit review requirements for engineering standards that automated tools cannot reliably verify. The rules that follow in this section are those requirements. Each names, for every language, the rules to apply by namespace and source section: the CPP rules in `cpp.md` (C++ page, Revision 2.0), the DART rules in `dart.md` (Revision 1.0), the PY rules in `python.md` and the TS rules in `typescript.md` (Revision 1.0). The Dart page is a delta document: where it restates nothing, the C++ rule applies unchanged, as the page's preamble states.

### REV-010 · Production, test, build, generator and template code are reviewed

`origin=policy` `classification=Required` `applies=all,tests,build,generated` `severity=Warning` `check=none` `manual=Confirm test files, build scripts, generators and templates in the diff are in the evidence as reviewed` `source=policy:owner-extension-2026-12-23/11` `exceptions=none`

Review production code, test code, build scripts, generators and templates under their applicable standards.

### REV-011 · Test files are not exempt

`origin=policy` `classification=Required` `applies=tests` `severity=Warning` `check=none` `manual=Confirm test files in the diff are in the evidence as reviewed and their findings are kept` `source=policy:owner-extension-2026-12-23/11` `exceptions=none`

Test files are not exempt from engineering requirements.

### REV-012 · Brace style

`origin=policy` `classification=Required` `applies=C++,Dart,TypeScript` `severity=Warning` `check=none` `manual=Read brace placement in every changed file against the language's brace rule` `source=policy:owner-extension-2026-12-23/11` `exceptions=team-lead,compelling-reason,project-exception`

The reviewer confirms brace placement against the language's brace rule. C++: the CPP rules from cpp:3.1, Allman / Ullman style, braces always on their own line at the indentation of the statement. Dart: the DART rules from dart:2.1, K&R same-line braces as dartfmt lays them out; Allman does not apply, and nobody hand-formats around dartfmt. TypeScript: the TS rules from typescript:3.1, opening braces on the same line; Allman is not used. Python has no brace rule.

### REV-013 · Control-flow braces

`origin=policy` `classification=Required` `applies=C++,Dart,TypeScript,Python` `severity=Warning` `check=none` `manual=Read every if, for, while and do/while in the changed files for its braces` `source=policy:owner-extension-2026-12-23/11` `exceptions=team-lead,compelling-reason,project-exception`

The reviewer confirms mandatory control-flow braces. C++: the CPP rules from cpp:3.1, braces always on if, for, while and do/while even for a single statement, and the while of a do/while on the same line as the closing brace. Dart: the Dart page restates nothing that conflicts, so cpp:3.1 applies unchanged under the page's preamble, and dart format, which dart:4 lists, has been run. TypeScript: the TS rules from typescript:3.1, braces always on if, for, while and do/while, and an arrow body longer than one expression in a block. Python has no braces; in their place the reviewer applies the PY rules from python:2, one statement per line, and python:4, explicit conditional expressions.

### REV-014 · Magic numbers and named constants

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript` `severity=Warning` `check=none` `manual=Read numeric, size, mask and protocol literals in the changed files for unnamed values and for constants defined more than once` `source=policy:owner-extension-2026-12-23/11` `exceptions=team-lead,compelling-reason,project-exception`

The reviewer confirms magic numbers are meaningful named constants. C++: the CPP rules from cpp:4.5, compile-time constants with the k prefix and PascalCase, cppcoreguidelines-avoid-magic-numbers with 0, 1, -1 and 2 allowed in trivial contexts, and no #define value constants; and from cpp:5.16, macros only for include guards and unavoidable platform integration. Dart: the DART rules from dart:2.2, constants in camelCase with no k prefix; the avoidance of magic numbers is not restated and applies unchanged from cpp:4.5 under the page's preamble. Python: the PY rules from python:3, wire-format and protocol magic numbers named exactly once in a dedicated constants module and imported by every producer and consumer, no duplicated literal masks, shifts or sizes, constants UPPER_CASE. TypeScript: the TS rules from typescript:4.4, no magic numbers, UPPER_CASE constants, wire-format and protocol constants named exactly once in a dedicated constants module.

### REV-015 · Naming

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript` `severity=Warning` `check=none` `manual=Read every new or changed identifier against the language naming table, including whether it says what it names` `source=policy:owner-extension-2026-12-23/11` `exceptions=team-lead,compelling-reason,project-exception`

The reviewer confirms appropriate naming. In every language the CORE rules from handbook:Coding Standards apply first: descriptive, meaningful names. C++: the CPP rules from cpp:4.1 to cpp:4.7, types PascalCase, functions and methods PascalCase verb-noun, locals and parameters camelCase, members with the m_ prefix, constants with the k prefix, the Get, Set, Is, Has, Create and Destroy verb conventions, correct English spelling, identifiers unique within a function. Dart: the DART rules from dart:2.2, types PascalCase, functions, methods, variables, parameters and fields camelCase with no prefix, private names with a leading underscore, constants camelCase, files, directories and packages snake_case. Python: the PY rules from python:3, modules, functions, methods and variables snake_case with verb-noun functions, classes and exceptions PascalCase, constants UPPER_CASE, non-public names with a single leading underscore, no Hungarian notation. TypeScript: the TS rules from typescript:4.1 to typescript:4.6, types PascalCase with no I prefix on interfaces, functions and methods camelCase verb-noun, variables and parameters camelCase, constants UPPER_CASE, is, has and can for booleans, correct English spelling.

### REV-016 · Doxygen and API documentation

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript` `severity=Warning` `check=none` `manual=Read the top of each changed file and every new or changed public declaration for its documentation comment` `source=policy:owner-extension-2026-12-23/11` `exceptions=team-lead,compelling-reason,project-exception`

The reviewer confirms required file and API documentation. C++: the CPP rules from cpp:2.1, a Doxygen top-of-file comment on every source and header file, and cpp:2.2, header comments for all public functions and interfaces in the .hpp file. Dart: the DART rules from dart:2.5, Doxygen-style block comments rather than dartdoc, a top-of-file Doxygen comment on every file and Doxygen block comments on public APIs in the declaring file. Python: the PY rules from python:1, a module docstring and Google-style docstrings on all public classes, functions and modules, and python:5, a class's public surface documented in its docstring and `__all__` defined in package `__init__.py` files that re-export. TypeScript: the TS rules from typescript:2.1, a top-of-file TSDoc comment, and typescript:2.2, TSDoc on all exported functions, classes, interfaces and type aliases.

### REV-017 · Comments explaining decisions

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript` `severity=Warning` `check=none` `manual=Read the comments around every non-obvious decision in the diff for the reason, and every other comment for staleness` `source=policy:owner-extension-2026-12-23/11` `exceptions=team-lead,compelling-reason,project-exception`

The reviewer confirms comments explain non-obvious decisions. In every language the CORE rules from handbook:Coding Standards apply first: comments explain why, not what. C++: the CPP rules from cpp:2.3, `//` for inline comments, block comments on their own line preferred over trailing comments, trailing comments at a closing brace indented one level, block comments at the indentation of the code they describe. Dart: the DART rules from dart:2.5, the same discipline as cpp:2 with Dart syntax, and `//` for inline comments. Python: the PY rules from python:1, `#` single-line comments and block comments on their own line at the indentation of the code they describe. TypeScript: the TS rules from typescript:2.2, `//` for inline comments, block comments over trailing comments, and workarounds and non-obvious decisions documented with a linked issue or spec reference rather than folklore.

### REV-018 · Error handling and error contracts

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript` `severity=Warning` `check=none` `manual=Read every failure path in the diff against the project's error contract, including what escapes a destructor or cleanup path` `source=policy:owner-extension-2026-12-23/11` `exceptions=team-lead,compelling-reason,project-exception`

The reviewer confirms error handling and the established error contracts. C++: the CPP rules from cpp:7.1, outcome::result<T> for fallible operations instead of exceptions in hot paths, and noexcept on every function that returns one unless it has a reason to throw; cpp:7.2, assertions document invariants; cpp:7.3, destructors never throw and failed construction goes through factory functions that return a result; and cpp:5.6, noexcept where a function cannot throw. Dart: the DART rules from dart:2.4, errors crossing the FFI boundary arrive as values and are converted to typed results or thrown typed exceptions at the repository or facade layer so that widgets never see raw FFI error structs, typed exception classes and never bare strings or generic Exception(), and no hand-maintained Dart copy of the core's error taxonomy; the C++ error-handling philosophy of cpp:7 applies unchanged under the page's preamble. Python: the PY rules from python:6, specific exception types, never bare except:, never except Exception without re-raising or wrapping, a small custom exception hierarchy per package, and assert documenting invariants only. TypeScript: the TS rules from typescript:7.1, Error subclasses and never string or object literals, one style, throwing or Result<T, E>, per module; typescript:7.2, assertions document invariants only and input validation at trust boundaries uses explicit checks with typed errors; and typescript:7.3, cleanup paths never throw and a failed constructor leaves no partially usable object.

### REV-019 · Ownership and lifetime

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript` `severity=Warning` `check=none` `manual=Read every allocation, acquisition, transfer and release in the diff for its owner and lifetime` `source=policy:owner-extension-2026-12-23/11` `exceptions=team-lead,compelling-reason,project-exception`

The reviewer confirms resource ownership and lifetime. C++: the CPP rules from cpp:5.17, prefer the stack, std::unique_ptr or std::shared_ptr on the heap, never raw new or delete in application code; cpp:6.2, Rule of Zero or Five and virtual destructors in polymorphic bases; and cpp:7.3, failed construction through factory functions. Dart: the DART rules from dart:2.3, final fields and const constructors for immutable objects, and view models and event or command structs crossing the FFI boundary as immutable value types; the Dart page states no further ownership rule. Python: the PY rules from python:4, resources acquired with context managers, and files, sockets and locks never relying on `__del__`. TypeScript: the TS rules from typescript:6.2, Rule of Zero, explicit cleanup in resource-owning classes with the ownership contract documented, and using declarations where the runtime supports them.

### REV-020 · Architecture and responsibility boundaries

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript` `severity=Warning` `check=none` `manual=Read the diff for logic placed outside its owning module, a new dependency across a boundary, or a second implementation of an owned rule` `source=policy:owner-extension-2026-12-23/11` `exceptions=team-lead,compelling-reason,project-exception`

The reviewer confirms the change respects the existing architecture and responsibility boundaries. In every language the project's approved architecture and decision records govern: the reviewer loads them through the architecture-memory skill, as the first bullet of `rules/core.md` requires, and applies the architecture invariants in `rules/cpp.md` where that block is adopted. C++: the CPP rules from cpp:6.1, program to an interface, interfaces minimal and complete, no public data members; cpp:6.3 and cpp:6.4, is-a inheritance and composition over implementation inheritance; cpp:6.5, encapsulation and named temporaries; cpp:8.2 and cpp:8.3, one class per header and minimized header interdependence; and cpp:10, the platform implementation selected through the build target behind one interface. Dart: the DART rules from dart:2.6, widgets contain no protocol, ledger, DRM or CRDT logic and only read a view model, render it and dispatch a typed command; the workstream's approved state-management pattern used consistently with no new framework; and repository interfaces for data access. Python: the PY rules from python:5, non-public data members and composition and abc.ABC for interfaces; python:7, no circular imports and shared constants and types in a leaf module; and python:8, platform differences isolated in one module. TypeScript: the TS rules from typescript:6.1, typescript:6.3 and typescript:6.4, interfaces at module boundaries, is-a inheritance, encapsulation and named temporaries; typescript:8, one primary class per file, no circular imports, an explicit public surface and no side effects on import; and typescript:10, platform and environment differences behind a single module with environment variables read once in a typed config module.

### REV-021 · Abstraction and reuse

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript` `severity=Warning` `check=none` `manual=Read every new class, interface, helper or dependency in the diff for a request that needs it and an existing one it duplicates` `source=policy:owner-extension-2026-12-23/11` `exceptions=team-lead,compelling-reason,project-exception`

The reviewer confirms appropriate abstraction and reuse. In every language the ladder in `rules/core.md` governs first: an abstraction that was not explicitly requested, a new dependency that could be avoided, or a re-implementation of a helper that already exists is a finding. C++: the CPP rules from cpp:6.1, non-member non-friend free functions over member functions when private access is not needed; cpp:6.4, composition over inheritance; and cpp:5.8, standard algorithms over hand-written loops. Dart: the DART rules from dart:2.3, Dart 3 records and sealed classes for the typed command and event envelopes, and dart:2.6, repository interfaces for data access and no additional state framework in a Cubit-only module. Python: the PY rules from python:4, pathlib, f-strings and dataclasses for simple data carriers, and python:5, composition and abc.ABC for interfaces. TypeScript: the TS rules from typescript:6.1, interfaces at module boundaries; typescript:9.1, interface or type alias by shape; and typescript:9.4, built-in utility types over hand-rolled mapped types.

### REV-022 · Dead and obsolete code

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript` `severity=Warning` `check=none` `manual=Read the whole changed file for unused functions, variables, imports, parameters and commented-out code` `source=policy:owner-extension-2026-12-23/11` `exceptions=project-exception`

The reviewer confirms dead and obsolete code is removed. Dead code is an owner checklist item: no handbook page states it as a rule, so a finding cites this rule. Unused functions, variables, imports, parameters and commented-out code are findings in every language. The pages supply the rules the reviewer applies with it: C++ cpp:9.2, a header includes only what it directly needs, and cpp:8.3, forward declarations over includes; Dart restates nothing, so cpp:9.2 and cpp:8.3 apply unchanged under the page's preamble; Python python:7, import order enforced by ruff isort rules; TypeScript typescript:8.2, import order enforced by eslint, and typescript:8.3, an explicit public surface with no export * except in deliberate barrel files.

### REV-023 · Test quality and maintainability

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript,tests` `severity=Warning` `check=none` `manual=Read the tests in the diff for what they prove, their determinism and their names, and confirm new logic ships with tests` `source=policy:owner-extension-2026-12-23/11` `exceptions=team-lead,compelling-reason,project-exception`

The reviewer confirms test quality and maintainability; test files are not exempt (REV-011). C++: the CPP rules from cpp:12.3, tests run before committing. Dart: the DART tooling in dart:4, flutter test for unit and widget tests. Python: the PY rules from python:9, new logic ships with tests in the same change (the page names pytest; an approved project exception under `autonomy.md`, section 16 governs where a project tests otherwise), seeded RNGs for determinism and hand-constructed golden vectors for binary-format code. TypeScript: the TS rules from typescript:11, tests in the same change, colocated as *.test.ts or in a tests/ tree matching the source layout, deterministic tests with seeded RNGs, fake timers and no network, and tests named as behavior statements. The project's own testing rules apply with them.

### REV-024 · Generator and generated-code consistency

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript,generated` `severity=Warning` `check=none` `manual=Compare every change to generated output with the change to its generator, schema or template, and the reverse` `source=policy:owner-extension-2026-12-23/11` `exceptions=team-lead,compelling-reason,project-exception`

The reviewer confirms generator and generated code are consistent: a change to generated output is matched by the change to its generator, schema or template, and a change to a generator is followed by regeneration through the supported process. C++: the CPP rules from cpp:10.2, generated output written under the build directory and declared in CMake, generated output never manually patched as the final fix, and generated code checked in only where the project requires it and verifies regeneration. Dart: the DART rules from dart:3, generated files never hand-edited, the schema, template, generator or configuration changed and the output regenerated, committed output proven by CI to match the generator and sources, generated files carrying source-schema and generator-version information where the generator supports it, and domain behavior never in generated clients; and dart:4, ffigen regeneration driven by CMake stamp targets. The Python and TypeScript pages state no generated-code rule; for those languages the reviewer applies the project's rules: the CLEAN rules for generated files in `cleanup.md`, sections 8 and 9, and the AUTO rules for generator ownership in `autonomy.md`, sections 14 and 15.

### REV-025 · Full-file cleanup compliance

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm every changed project-owned file is recorded as reviewed in full, with its corrections made and each remaining violation recorded or excepted` `source=policy:owner-extension-2026-12-23/11` `exceptions=owner-approval,project-exception`

The reviewer confirms full-file cleanup compliance for every modified, project-owned source file, under the policy in `cleanup.md`, sections 7 to 9: the whole file was inspected, the cleanup actions were performed, and each violation left standing is recorded with its rule ID, affected location, rationale and recommended action or covered by an approved exception. A violation is not dismissed because it existed before the change.

## 13. Review findings and evidence

### REV-026 · Preserve the evidence field and the pass section

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the review record carries the coding_standards field and a real Coding standards pass section` `source=policy:owner-extension-2026-12-23/13` `exceptions=none`

Preserve the existing coding_standards evidence field and mandatory Coding standards pass section. The first bullet of `## Engineering standards` in `rules/core.md` already makes the pass part of every code review and says a review without it does not approve the change; this rule keeps the two artifacts the gate checks for that pass.

### REV-027 · Structured findings

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm every finding in the pass section carries all nine fields, or names the location as unavailable` `source=policy:owner-extension-2026-12-23/13` `exceptions=none`

Require structured findings, each containing: stable rule ID; severity; repository-relative path; line or location where available; description; supporting evidence; recommended correction; disposition; applicable exception, if any.

### REV-028 · The standards review record

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the record identifies all twelve items` `source=policy:owner-extension-2026-12-23/13` `exceptions=none`

Require the standards review record to identify: standards package version; languages reviewed; files reviewed; automated checks performed; manual checks performed; full-file cleanup performed; existing violations corrected; newly introduced violations; remaining violations; approved exceptions; missing verification and its impact; overall standards disposition.

### REV-029 · Evidence in the form the gate validates

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the evidence block is the one the gate validates, inside the real pass section` `source=policy:owner-extension-2026-12-23/13` `exceptions=none`

The reviewer records the evidence in the form the gate validates. This document does not define the JSON shape of the evidence block; the gate does. The shape, and what the gate requires of it, are stated by the evidence contract in `skills/coding-standards-review/SKILL.md` and `skills/codex-review/SKILL.md` and enforced by `gda.py gsd evidence`, which rejects a record whose evidence is absent or unsupported.

### REV-030 · Legitimate outcomes

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm a clean, generated-only or not-applicable outcome is stated with its reason` `source=policy:owner-extension-2026-12-23/13` `exceptions=none`

Support legitimate clean, generated-only and non-applicable review outcomes. Each is stated explicitly with its reason; none is implied by silence.

### REV-031 · Unsupported evidence satisfies nothing

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the evidence is the reviewer's own result and not a template, quotation or placeholder` `source=policy:owner-extension-2026-12-23/13` `exceptions=none`

Prevent empty, placeholder, quoted, fenced or otherwise unsupported evidence from satisfying the review gate.

### REV-032 · Evidence stays machine-consumable

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the record can be read without a new external service` `source=policy:owner-extension-2026-12-23/13` `exceptions=none`

Keep the evidence suitable for future programmatic consumption by GeniusSoftwareManager and engineering dashboards. Do not introduce a new external service dependency.

### REV-033 · Markdown validation limits

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the Markdown validation in the diff preserves the existing improvements and adds no parser feature without a demonstrated requirement` `source=policy:owner-extension-2026-12-23/13` `exceptions=none`

Preserve the existing Markdown validation improvements. Avoid expanding the Markdown parser beyond demonstrated requirements.

### REV-034 · A standards finding is never Info

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm every standards finding in the record is rated Warning or Critical, whether the reviewer found it by reading or an engine reported it as Info` `source=policy:owner-extension-2026-12-23/12` `exceptions=none`

A violation of a rule or of a checklist item is a standards finding, not a style preference, and is never rated Info. It is a Warning, or Critical when it also causes or risks a bug. A finding an engine reports as Info is re-rated by the calling reviewer. A subjective preference is not a finding (`REV-007`).

### REV-035 · Acceptance of a finding

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each finding the record marks accepted names a fix or an approval that the rule's exceptions entry allows` `source=policy:owner-extension-2026-12-23/13` `exceptions=none`

An unaccepted finding withholds `gate_verdict: APPROVED`. Acceptance is a fix, or a reason recorded with the approval the rule's `exceptions` entry names: the team lead or the owner for a Required rule, a compelling reason for a Recommended one, an approved ID in the project's `standards-exceptions.json` for a project exception. A rule whose entry is `none` is accepted by a fix alone.
