# Coding standards

This document is part of the GeniusDevAgent standards package; `coding-standards.md` is the entry point and holds the loading and precedence rules. Its source is the Software Engineering Handbook landing page of the GNUS.AI team at https://docs.gnus.ai/technical-information/software-engineering-handbook/, which states the handbook's shared principles and links its language pages. The page carries no revision number or date; this document reflects the page as read on 2026-12-24, the UTC date that `manifest.json` records. The page governs where this document and the page differ. The architecture rules at the end are the one exception: they are Genius Ventures policy whose source is the managed C++ rules block of this repository, `rules/cpp.md`, and they carry `origin=policy`.

The handbook classifies every rule one of two ways, in the words of its language pages. **Required** is mandatory: a deviation must be approved by the team lead. **Recommended** should be followed unless there is a compelling reason to deviate. The landing page labels little: it marks its Cross-Platform Source Isolation section Required, and labels one line of that section and four lines of its Code Generation Principle section Required; everything else it states without a label. A statement the page leaves unlabelled is recorded here as Recommended, so the package does not make mandatory what the page leaves unlabelled, with one exception: a sentence the page writes as a plain order in the words always, never, must not or do not is recorded as Required and says so in its text. Each rule's `classification` key carries the result and its `exceptions` key names the approval a deviation needs.

## Introduction

The standards package is a version-controlled directory of this repository, `standards/`, that restates the approved engineering standards as rules with stable identifiers, so that every adopting repository plans, implements, tests and reviews from the same local text. Its documents are `coding-standards.md` (this document; namespaces CORE and ARCH), `cpp.md` (CPP), `dart.md` (DART), `python.md` (PY), `typescript.md` (TS, for TypeScript and JavaScript), `review-checklist.md` (REV), `cleanup.md` (CLEAN), `autonomy.md` (AUTO) and `manifest.json`, which records the package version, the sources and their revisions, and the hash of each document. The TEST and DOC namespaces are reserved; see "Testing and documentation requirements" below.

The installer, `gda.py`, copies the package into the `coding-standards-review` skill folder as `standards/`, beside the skill's `SKILL.md`, for each agent the installer supports, so an installed skill locates its standards through a local path and no consuming project needs a checkout of this repository.

An agent loads the package in this order, and only what the task needs:

1. `coding-standards.md`, always. It holds the shared requirements, the precedence rules and the two indexes below.
2. One language file per language in the task: `cpp.md`, `dart.md`, `python.md` or `typescript.md`. A C++ task does not load the Dart, Python and TypeScript files unless those languages are also affected, and no task receives the whole package in its prompt.
3. `review-checklist.md`, when the task reviews a change.
4. The project's `standards-exceptions.json`, when the project has one. It records the approved project-specific exceptions (AUTO namespace, section 16 of the owner's instructions) and is the only way a mandatory rule is set aside for that project.

The package's tool, `standards_tool.py`, resolves this list offline (`resolve`) and prints each file with its hash. A missing, changed or unreadable file is reported explicitly, and an agent that cannot load a standard reports that and claims no compliance. Nothing in the package needs the online handbook: planning, implementation, testing and review run from these local files. The handbook remains the source; the tool's `upstream` command compares it with the package's snapshots and reports a difference for review, and an upstream change never replaces the approved standards silently during development, installation or review.

## Precedence

When instructions conflict, the higher of these governs:

1. Explicit owner instructions.
2. The approved project architecture and its decision records.
3. The project's approved exceptions (`standards-exceptions.json`).
4. These standards.
5. Project conventions.
6. The smallest maintainable implementation consistent with the preceding.

The AUTO namespace makes this the order for deciding without asking the owner (`autonomy.md`, section 14 of the owner's instructions). Within these standards, where a language page conflicts with the landing page, the language page governs; the three rules below whose landing-page line differs from the language pages say so (CORE-001, CORE-002 and CORE-006, on naming case, constants and function length). Where this package and a handbook page differ, the handbook page governs, and the difference is a defect of the package to correct through its maintenance command, not a licence to follow the package.

## Coding Standards

The landing page's general lines, each under its own title. Where a line's specifics differ by language, the rule names the language page that governs.

### CORE-001 · Descriptive names; case follows the language page

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Read every new identifier for a name that says what it names, and for the case the language page prescribes` `source=handbook:Coding Standards` `exceptions=compelling-reason`

Use descriptive, meaningful names. The landing page prefers camelCase for variables and functions in TypeScript and Java, and snake_case for C++ where idiomatic. The language page governs on case, and it differs: the C++ page (section 4) prescribes PascalCase functions and camelCase variables, the Dart page (section 2.2) camelCase functions and variables, the Python page (section 3) snake_case functions and variables, and the TypeScript page (section 4) camelCase functions and variables. The page states this line without a label, so it is Recommended here.

### CORE-002 · Constants and their case follow the language page

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Read every constant declaration for a meaningful name and for the case the language page prescribes` `source=handbook:Coding Standards` `exceptions=compelling-reason`

Constants carry meaningful names, in UPPER_CASE_WITH_UNDERSCORES as the landing page says. The language page governs on case, and it differs: the C++ page (section 4.5) prescribes the `k` prefix with PascalCase and forbids UPPER_CASE, the Dart page (section 2.2) plain camelCase with no `k` prefix, the Python page (section 3) and the TypeScript page (section 4.4) UPPER_CASE. Replacing magic numbers with named constants is the language pages' rule (C++ section 4.5, Python section 3, TypeScript section 4.4). The page states this line without a label, so it is Recommended here.

### CORE-003 · Indentation, column limit and the formatter

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Confirm the formatter the language page names ran on the whole file; read for tabs and for lines past the column limit` `source=handbook:Coding Standards` `exceptions=compelling-reason`

Use 4-space indentation, no tabs. Limit lines to 80-100 characters. Use the language's formatter: Prettier for TypeScript and JavaScript, clang-format for C++, or the equivalent, which is `dart format` on the Dart page (sections 2.1 and 4) and the project-approved formatter on the Python page (sections 2 and 10). The language page governs its figures and its tool: C++ sections 3.2, 3.3 and 12.1; Dart sections 2.1 and 4; Python section 2, which allows the C++ limit of 120 where the team prefers consistency with C++; TypeScript sections 3.2, 3.3 and 12.1. The page states this line without a label, so it is Recommended here.

### CORE-004 · Comments explain why; public APIs are documented

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Read the comments in the changed code for the reason behind the code rather than a restatement of it, and every public API for the documentation form the language page prescribes` `source=handbook:Coding Standards` `exceptions=compelling-reason`

Write comments explaining why, not what. Document public APIs in the language's documentation form: JSDoc for TypeScript, Javadoc for Java, Doxygen for C++; document Solidity contracts clearly. The Dart page (section 2.5) also standardizes on Doxygen. The language pages make the file-header and public-API documentation Required and set its form (C++ sections 2.1 and 2.2, Dart section 2.5, Python sections 1 and 5, TypeScript sections 2.1 and 2.2), and the TypeScript page (section 2.2) states the why-rule for workarounds and non-obvious decisions. The page states this line without a label, so it is Recommended here.

### CORE-005 · Handle errors explicitly; no silent failures

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Read each failure path for explicit handling, and for an error converted to success, an empty value or a log line` `source=handbook:Coding Standards` `exceptions=compelling-reason`

Handle errors explicitly with try-catch or equivalent. Avoid silent failures. In Solidity, use require or revert for preconditions. The language page governs the error contract and makes it Required (C++ section 7, Dart section 2.4, Python section 6, TypeScript section 7). The page states this line without a label, so it is Recommended here.

### CORE-006 · Small, reusable functions; length follows the language page

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Measure each new or modified function against the limit the language page sets; read for an existing helper before a new one is written` `source=handbook:Coding Standards` `exceptions=compelling-reason`

Write small, reusable functions and modules; the landing page aims for fewer than 20-30 lines per function. The language page governs on length, and it differs: the C++ page (section 8.4) sets approximately 100 lines, the Python page (section 7) and the TypeScript page (section 8.1) adopt that figure unchanged, and the Dart page (section 2.6) asks for a new widget before a build method exceeds a screen of code. The page states this line without a label, so it is Recommended here.

### CORE-007 · Optimize on profiling evidence; security first in blockchain code

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Read each optimization for the profiling that showed the need; read blockchain code for security considered ahead of speed` `source=handbook:Coding Standards` `exceptions=compelling-reason`

Optimize only when profiling indicates the need, especially in performance-critical C++ such as cryptography. Prioritize security in blockchain code. The page states this line without a label, so it is Recommended here.

### CORE-008 · Descriptive commits and a branch per change

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Read the change's commits for descriptive messages, and its branch and pull request against the project's branch convention` `source=handbook:Preferred contributor guidelines,handbook:Coding Standards` `exceptions=compelling-reason`

Commit frequently with descriptive messages. Use feature and bug branches, following Git Flow or similar. The branch model is the project's convention to choose: the AUTO namespace settles branch and pull request organization as a routine decision (`autonomy.md`, section 14 of the owner's instructions), so this rule asks for a branch per change and descriptive messages, not for one named model. The page's Preferred contributor guidelines add two lines to the same effect: work on the develop branch unless a major change or a major feature calls for a feature branch with a pull request to develop, and use `git rebase` instead of merge. The page states all of this without a label, so it is Recommended here.

## SOLID Principles

### CORE-009 · Apply the five SOLID principles

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Read the design of the change against each principle: a class with two reasons to change, a dependency on a concrete type, a subtype that breaks its base contract, an interface wider than its clients need, or a policy that reaches into another component each names one` `source=handbook:SOLID Principles` `exceptions=compelling-reason`

Adhere to SOLID for flexible, maintainable object-oriented design. Single Responsibility Principle: a class has one reason to change; separate data access, business logic and UI in React or Solidity contracts. Open-Closed Principle: classes are open for extension and closed for modification; use interfaces, abstract classes or TypeScript types. Liskov Substitution Principle: subtypes are substitutable for base types without breaking correctness; derived classes honor their contracts. Interface Segregation Principle: prefer small, specific interfaces over large ones; in Solidity, design focused contract interfaces. Dependency Inversion Principle: depend on abstractions, not concretions; program to interfaces, using design patterns or data-driven approaches to decouple dependencies. Senior Engineers mentor on SOLID in architectural decisions; Junior Engineers apply them daily. The page states the principles without labels, so this rule is Recommended.

## Data-Driven Design Principle

### CORE-010 · Program to interfaces

`origin=handbook` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read what each new dependency names: the interface or abstract type, not the concrete type` `source=handbook:Data-Driven Design Principle` `exceptions=team-lead`

Always code to interfaces or abstract types: an interface in TypeScript or Java, a pure virtual class in C++, `abc.ABC` in Python (Python page, section 5). This supports loose coupling and aligns with the Dependency Inversion Principle. The page writes this as an always-rule without a label, so it is Required here; the language pages state their own form (C++ section 6.1, Python section 5, TypeScript section 6.1) and govern for their languages.

### CORE-011 · Data-driven design: loosely coupled, self-contained classes

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Read a new class for dependencies it could do without, and for type information hardcoded where data could carry it` `source=handbook:Data-Driven Design Principle` `exceptions=compelling-reason`

Prefer data-driven design over code-driven approaches to enhance flexibility and maintainability. Design classes to minimize dependencies: each class manages its own data and behavior, interacting through well-defined interfaces. Create objects hierarchically through serialization: use data formats such as XML or JSON to instantiate objects by ID or type, avoiding hardcoded type information, with classes serializing and deserializing their own data so child classes do the same hierarchically. Example: a C++ cryptography module could load a JSON config naming an algorithm ID (such as AES), instantiate the corresponding class, and let it handle its own data serialization; in TypeScript or React, a component might load its state from JSON. Benefits: reduces tight coupling, supports dynamic object creation, and simplifies cross-language integration in blockchain systems. Apply the approach where possible, especially for systems requiring flexibility, such as plugin architectures and API-driven components. The page states this without a label, so it is Recommended.

## Cross-Platform Source Isolation (Required)

The page marks this section Required. Its C++ and CMake form is stated in full by the C++ page (sections 10, 10.1 and 10.2), which governs for C++; the Python page (section 8) and the TypeScript page (section 10) state their language's form.

### CORE-012 · Select the platform implementation in the build target

`origin=handbook` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read shared source for OS or environment checks that select a platform, and each build target for the one platform include directory and source set it adds` `source=handbook:Cross-Platform Source Isolation (Required)` `exceptions=team-lead`

Select platform implementations in the build target, not with OS checks scattered through shared code. This is compile-time dependency injection: shared source names one stable interface, and the build supplies exactly one implementation. One logical include: in C++, shared code may use `#include <platform.h>` while target-specific include directories supply include/ios/platform.h, include/osx/platform.h and equivalents; each variant honors the same public contract, and a project using a stable platform/Platform.hpp include keeps that name under the same rule. One implementation per target: keep OS-specific code under directories such as src/ios/, src/osx/, src/linux/ and src/windows/; CMake or an IDE project selects the include directory and source files; ordinary source files must not contain nested `#ifdef` trees to select OS APIs. Target-scoped selection: add only one platform header directory to each target, not a global collection of competing header paths; platform-dependent files must not leak into other targets; fail the configuration for unsupported targets. Keep vendor-specific conditional code inside the platform boundary when unavoidable. Test the common contract on every supported target.

### CORE-013 · Shared cmaketemplate, separate build trees, no source rewriting

`origin=handbook` `classification=Required` `applies=C++,build` `severity=Warning` `check=none` `manual=Read the build entry points and the project's cmake directory for the separation the page describes, the build directories for one tree per platform, toolchain, architecture and configuration, and the CMake configuration for files it writes into the checkout` `source=handbook:Cross-Platform Source Isolation (Required)` `exceptions=team-lead`

Keep GeniusVentures/cmaketemplate as a Git submodule at the project's build/ directory, as in Genius AI Boss; the page labels this line Required. The submodule owns the platform entry points (build/OSX/, build/iOS/, build/Linux/, build/Android/ and build/Windows/), the toolchain setup and the common build helpers; the project's own dependencies, target sources, platform selection, flags and rules stay in the project's cmake/ and src/CMakeLists.txt, and build scripts preserve this separation. build/CommonBuildParameters.cmake calls `include(../../cmake/CommonBuildParameters.cmake)` from a build/<Platform>/CMakeLists.txt entry point; CMake resolves that relative include against the entry point's build/<Platform>/ source directory, not against the helper file, so it loads the project's cmake/CommonBuildParameters.cmake, and the helper must not be reused from a different source directory without adjusting the path. Do not generate or overwrite headers or source files in the checkout merely to switch OS, toolchain or architecture: platform selection works by choosing an existing source or include tree. Keep separate build trees, as in build/OSX/Debug/, build/iOS/Debug/, build/Linux/x86_64/Debug/ and build/Android/arm64-v8a/Debug/, so that binary directories are separate by platform, toolchain, architecture and configuration and switching targets never requires deleting or rewriting the source tree; a precompiled header can speed compilation but is not required for platform selection. The C++ page (sections 10.1 and 10.2) states the CMake form in full and governs for C++.

## Design Pattern Standards

### CORE-014 · Apply design patterns where they fit

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Read the design for a pattern applied where the problem does not call for it, and for a rigid implementation where one of the page's patterns would decouple it` `source=handbook:Design Pattern Standards` `exceptions=compelling-reason`

Design patterns from the Gang of Four book complement SOLID, providing reusable solutions for loosely coupled, maintainable code. Use patterns judiciously to support project needs and SOLID goals. Factory Method and Abstract Factory support the Open-Closed Principle by creating objects without naming concrete classes, useful for families of related objects such as cryptographic algorithms in C++. Strategy aligns with SRP and DIP by encapsulating interchangeable algorithms, such as switching encryption strategies through an interface. Observer loosens coupling in event-driven systems, such as React state updates and Solidity event listeners. Adapter bridges incompatible interfaces, supporting ISP and DIP, such as adapting legacy C++ code to a new TypeScript API. Data-driven patterns combine a Factory with data-driven design, instantiating objects from XML or JSON configs so classes stay self-contained and serialize their own data. Apply the patterns that naturally fit the problem domain, prioritizing interface-driven, loosely coupled designs over rigid implementations. The page states this without a label, so it is Recommended.

## Code Generation Principle

### CORE-015 · Generate code from schemas, with versioned templates

`origin=handbook` `classification=Recommended` `applies=generated` `severity=Warning` `check=none` `manual=Read a generated interface for the schema it came from, the templates for version control, and the generated code for evidence it was verified` `source=handbook:Code Generation Principle` `exceptions=compelling-reason`

Use code generation tools to accelerate development and ensure consistency across languages. Define API schemas with OpenAPI or similar to generate client and server code for TypeScript, Java, C++, Solidity and others; this ensures consistent interfaces and reduces manual coding errors, and generating a TypeScript client for a REST API or Solidity contract bindings from an OpenAPI spec can speed up development significantly (up to 10x for cross-language projects). Benefits: promotes standardization, reduces boilerplate, and supports rapid iteration in multi-language environments such as blockchain systems. Best practices: write clear, comprehensive schemas; keep templates under version control; verify generated code; and use CI/CD to enforce the Required rules below. The page states this without a label, so it is Recommended.

### CORE-016 · Generator ownership: never hand-edit generated output

`origin=handbook` `classification=Required` `applies=generated` `severity=Warning` `check=none` `manual=Read every changed generated file for a hand patch and its source schema, generator, template and configuration for the matching change; confirm checked-in generated files match their source and ignored files regenerate on a clean checkout` `source=handbook:Code Generation Principle` `exceptions=team-lead`

Never hand-edit generated output as the lasting fix. Change its source schema, generator or template, and configuration first; regenerate and verify. Generated files that a project checks into Git must match that source exactly. Files that a project ignores must be reproducible on a clean checkout. The page labels this line Required. The language pages restate it for their generated code (C++ section 10.2, Dart section 3); the review checklist makes generator consistency a review check (REV namespace, section 11 of the owner's instructions) and the cleanup standards make the generator the place to correct generated code (CLEAN namespace, section 8).

### CORE-017 · LLM-authored source is not a generated artifact

`origin=handbook` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read a documentation or code change for the file it belongs in: an LLM-drafted input is reviewed source and is edited as source, a derived catalog is never edited by hand` `source=handbook:Code Generation Principle` `exceptions=team-lead`

Treat code or documentation written by an LLM as reviewed source, not automatically as a regenerable artifact. Distinguish the tool that drafted an input from the build tool that derives an output. In the documentation system, gendoc-template/scripts/build-llms.py scaffolds content hashes and document entries in llms-meta.json; the /update-catalogs Claude Code command can then edit descriptions, categories and review flags as editorial source. Those approved edits belong in llms-meta.json; the script subsequently generates site/llms.txt, site/llms-technical.txt, site/llms-full.txt and other audience catalogs. Never hand-edit the published files. When a metadata field is generated by an LLM, keep its source document, review status and available provenance clear. The page labels this line Required.

### CORE-018 · Build isolation of generated code

`origin=handbook` `classification=Required` `applies=build,generated` `severity=Warning` `check=none` `manual=Read the CMake configuration for generated output written into the shared source tree, and the generated targets for outputs under the binary directory, separated by platform, architecture and configuration` `source=handbook:Code Generation Principle` `exceptions=team-lead`

Prefer build-time generation of API bindings, FFI wrappers and other necessary derived code. Write outputs under the target's binary or build directory, separated by platform, architecture and configuration where relevant. Do not write platform-dependent generated headers or sources to the shared source tree during cmake configure. A small configure_file() header is acceptable only when truly needed at configuration time, and placed in the binary directory. The page labels this line Required. The C++ page (section 10.2) states the CMake form and governs for C++.

### CORE-019 · Regeneration tests

`origin=handbook` `classification=Required` `applies=build,generated,tests` `severity=Warning` `check=none` `manual=Read CI for the regeneration check and its second-run comparison; read a change to a generator's output for the generator or template change in the same change` `source=handbook:Code Generation Principle` `exceptions=team-lead`

CI must verify that the canonical generator can recreate its outputs and that a second run leaves them unchanged. Test generated interfaces, success and failure paths, and relevant platform builds. A source patch without its generator or template change is not complete. The page labels this line Required.

### CORE-020 · Generated code holds no business rules

`origin=handbook` `classification=Required` `applies=generated` `severity=Warning` `check=none` `manual=Read generated transport and model code for domain rules, and the domain services for where those rules live` `source=handbook:Code Generation Principle` `exceptions=team-lead`

Generated transport and model code must not become the home for business rules. Put those rules in separately owned domain services and expose them through stable interfaces. The page states this without a label but as a must-not rule, so it is Required here; the Dart page (section 3) states it for generated clients.

## Unit Testing

### CORE-021 · Unit test coverage, frameworks and practice

`origin=handbook` `classification=Recommended` `applies=tests` `severity=Warning` `check=none` `manual=Read new logic for tests that cover its edge cases, happy path and failures, run in isolation with dependencies mocked, and use the framework the language names` `source=handbook:Unit Testing` `exceptions=compelling-reason`

Unit tests ensure code reliability and prevent regressions. Coverage: target 80% or more for critical paths, including edge cases, happy paths and failures. Frameworks: Jest for TypeScript and React, JUnit for Java, Google Test for C++, Hardhat or Truffle for Solidity. Best practices: prefer Test-Driven Development where feasible; keep tests isolated, fast and deterministic; mock dependencies. The language pages set their own test rules (Python section 9, TypeScript section 11). The page states this without a label, so it is Recommended.

### CORE-022 · Review AI-generated tests manually

`origin=handbook` `classification=Required` `applies=tests` `severity=Warning` `check=none` `manual=Read tests drafted with an AI tool as unreviewed until the author's review is on record; read them for the edge cases and context an AI can miss` `source=handbook:Unit Testing` `exceptions=team-lead`

Use Grok, Claude.ai or ChatGPT to generate test skeletons or ideas, but always review them manually: AI can miss edge cases or context, and human intervention is critical. The page writes this as an always-rule without a label, so it is Required here.

### CORE-023 · Run tests in CI; fail the build on test failures

`origin=handbook` `classification=Recommended` `applies=build,tests` `severity=Warning` `check=none` `manual=Read the CI configuration for the test step and for a failed test failing the build` `source=handbook:Unit Testing` `exceptions=compelling-reason`

Run tests in CI/CD pipelines. Fail builds on test failures. The page states this without a label, so it is Recommended.

## Leveraging AI Tools

### CORE-024 · Always verify AI output

`origin=handbook` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read a change produced with AI assistance as unverified until the author's verification is on record, especially its unit tests, cryptography and complex logic` `source=handbook:Leveraging AI Tools` `exceptions=team-lead`

Always verify AI outputs, especially for unit tests, cryptography or complex logic, as AI may produce errors or hallucinations. The page writes this as an always-rule without a label, so it is Required here.

### CORE-025 · Specify requirements in prompts

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Read the task's prompts, when they are part of the change, for requirements, constraints and expected outputs stated clearly` `source=handbook:Leveraging AI Tools` `exceptions=compelling-reason`

Use AI for code generation, debugging suggestions or crafting project prompts. Follow the prompt engineering guidelines: specify requirements, constraints and expected outputs clearly. Write detailed prompts, as per past project examples, to ensure accurate outputs. The page states this without a label, so it is Recommended.

## General Software Development Principles

### CORE-026 · Problem-solving, collaboration, learning, maintainability

`origin=handbook` `classification=Recommended` `applies=all` `severity=Warning` `check=none` `manual=Weigh a design choice and each review comment against these principles; read a fix for modularity sacrificed to speed` `source=handbook:General Software Development Principles` `exceptions=compelling-reason`

From engineer job descriptions and project expectations: anticipate issues and propose solutions independently; engage in code reviews, providing constructive feedback; stay current with the technologies in use (React, Solidity, C++ cryptography); prioritize clean, modular code over quick fixes. The page states these without labels, so this rule is Recommended.

## Language index

| Language | File types | Document | Namespace |
| --- | --- | --- | --- |
| C++ | `.hpp`, `.cpp` (`.h`, `.c` for C-style files only); CMake sources for the build rules | `cpp.md` | CPP |
| Dart | `.dart`: Flutter apps, reusable packages and the templates that emit Dart | `dart.md` | DART |
| Python | `.py`: applications, tooling and test harnesses | `python.md` | PY |
| TypeScript | `.ts`, with tests as `*.test.ts` | `typescript.md` | TS |
| JavaScript | `.js` | `typescript.md` | TS |

Each language document ends with its own coverage table for its page. The landing page also links a Smart Contract Projects page; this version of the package has no document for it, so a Solidity task has no local language standard until one is added. The Introduction gives the loading order; the topic index below picks the sections.

## Topic index

The nine checks of the coding-standards review and the sections of each language page that hold their rules. Section numbers are the page's own; in a language document they are the `source` of its rules. The Dart page is a delta against the C++ page and restates only its differences, so where it names a C++ section as applying unchanged, that section is read in `cpp.md`.

| Check | C++ (`cpp.md`) | Dart (`dart.md`) | Python (`python.md`) | TypeScript (`typescript.md`) |
| --- | --- | --- | --- | --- |
| Naming that says intent | 4.6, 4.7 | 2.2 | 3 | 4.5, 4.6 |
| Comments that say why | 2.3 (form and placement) | 2.5 (C++ 2 unchanged) | 1 | 2.2 |
| File and API documentation | 2.1, 2.2 | 2.5 (C++ 2 unchanged) | 1, 5 | 2.1, 2.2 |
| Magic numbers | 4.5, 5.16 | 2.2 (constant style only) | 3 | 4.4 |
| Function size and cohesion | 8.4, 8.2, 6.1 | 2.6 | 7 | 8.1, 6.1 |
| Dead code | none stated | none stated | none stated | none stated |
| Language level | 5.1 (C++17) | 2.3 (sound null safety, Dart 3) | none stated | 1, 5.1 (TypeScript 5.x, strict mode) |
| The error contract | 7.1, 7.2, 7.3, 5.6 | 2.4 (C++ 7 unchanged) | 6 | 7.1, 7.2, 7.3 |
| Ownership and lifetime | 5.17, 6.2, 7.3 | 2.3 (immutable value types; no lifetime rule) | 4 | 6.2, 7.3 |

No language page states dead code. That requirement is Genius Ventures policy and lives in the review checklist (REV namespace, section 11 of the owner's instructions) and the cleanup standards (CLEAN namespace, section 7). The landing page's own rule for a check is in this document and is already loaded: naming CORE-001 and CORE-002; comments CORE-004; documentation CORE-004; magic numbers CORE-002; function size CORE-006; the error contract CORE-005. Dead code and language level have no landing-page rule, and ownership and lifetime has one for C++ only, ARCH-004.

## Architecture invariants (C++)

The nine hard invariants of the managed C++ rules block are Genius Ventures policy, not handbook rules. Their one home is the block itself, `rules/cpp.md` in this repository, which the installer writes into a project's agent instructions; this section gives each invariant a stable ARCH identifier and one sentence, so that a finding can name it, and does not restate the text. The block reaches only the projects that adopt its C++ section: a repository that does not adopt it does not receive these invariants, and they bind C++ work in a repository that does. Each is Required, verified by reading, and set aside only with the owner's approval. `severity=Warning` is the coding-standards pass's default for them, on the scale of the skill that runs the pass; in an architecture review the same breach is a Blocker under the architecture-review skill's scale.

### ARCH-001 · One owning module per domain rule

`origin=policy` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read a new or moved domain rule for the one module that owns it, extended rather than copied; a local include, helper, callback, global or inversion used only to dodge a dependency cycle is a finding` `source=policy:rules/cpp.md#hard-invariants` `exceptions=owner-approval`

Every domain rule has one owning module: a new rule extends the existing owner, scattered logic is consolidated before it is extended, and a new module needs a reason the existing owner cannot hold the rule. Full text: the managed rules block, `rules/cpp.md`, Hard invariant 1.

### ARCH-002 · Never duplicate domain knowledge

`origin=policy` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Search the repository for the formula, constant, enum, validation, serialization, format string, state transition, retry rule, error mapping or protocol field before a second use; read that the move kept every caller's results and that any behaviour change is a separate change` `source=policy:rules/cpp.md#hard-invariants` `exceptions=owner-approval`

Before new business or protocol logic, search for the existing rule, and on its second real use move it to its proper owner, switch the callers, verify the behaviour is unchanged and only then add the new caller, never leaving old copies behind. Full text: the managed rules block, `rules/cpp.md`, Hard invariant 2.

### ARCH-003 · No domain logic in adapters or presentation layers

`origin=policy` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read API handlers, RPC adapters, CLI code, UI and view code, serializers and transport handlers for domain rules they compute instead of delegate` `source=policy:rules/cpp.md#hard-invariants` `exceptions=owner-approval`

API handlers, RPC adapters, CLI code, UI and view code, serializers and transport handlers translate data and delegate work, and never implement pricing, validation, classification, consensus, ownership or protocol policy, which the owning module computes. Full text: the managed rules block, `rules/cpp.md`, Hard invariant 3.

### ARCH-004 · Ownership and lifetime must be explicit

`origin=policy` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read new types and functions for RAII, stack allocation first, unique_ptr for exclusive ownership, shared_ptr only where ownership is shared, no raw new or delete, no handles to mutable internals, and a lifetime clear from the interface` `source=policy:rules/cpp.md#hard-invariants` `exceptions=owner-approval`

Ownership and lifetime are explicit: RAII, stack allocation first, `std::unique_ptr` for exclusive heap ownership and `std::shared_ptr` only for genuinely shared ownership, raw pointers as non-owning access, no raw `new` or `delete` in application code, no handles to private mutable internals, and a lifetime clear from the interface. Full text: the managed rules block, `rules/cpp.md`, Hard invariant 4.

### ARCH-005 · Prefer the smallest C++ abstraction that fits

`origin=policy` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read a new class or interface for the state, invariants, ownership or encapsulation that requires it, and an interface for the architectural, test or platform boundary it represents; a class holding unrelated helpers, or an interface for one implementation without such a boundary, is a finding` `source=policy:rules/cpp.md#hard-invariants` `exceptions=owner-approval`

Stateless operations are non-member, non-friend functions, a class is used only where state, invariants, ownership or encapsulation require one, and an abstract interface only where callers must depend on a contract or a real boundary exists. Full text: the managed rules block, `rules/cpp.md`, Hard invariant 5.

### ARCH-006 · Keep public contracts small and stable

`origin=policy` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read public headers for internal containers, synchronization primitives, storage layouts, implementation-only types and third-party details exposed without need, and for what could be forward-declared; give a header change more scrutiny than an equivalent source change` `source=policy:rules/cpp.md#hard-invariants` `exceptions=owner-approval`

Public headers are contracts that expose no internals, minimize their dependencies, forward-declare where the standards allow and need no implementation knowledge to use, and a change to one gets more scrutiny than an equivalent `.cpp` change. Full text: the managed rules block, `rules/cpp.md`, Hard invariant 6.

### ARCH-007 · Errors are part of the contract

`origin=policy` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read fallible operations for outcome::result, for exceptions used as an alternate channel where the surrounding code uses outcome, for errors converted to success, empty values or logs, for assertions on expected runtime failures, and for a throwing destructor` `source=policy:rules/cpp.md#hard-invariants` `exceptions=owner-approval`

Fallible operations return the project's `outcome::result<T>` pattern, exceptions are no informal alternate channel, errors are never converted into success or swallowed unless the contract requires it, assertions are for programmer errors and invariants, and destructors never throw. Full text: the managed rules block, `rules/cpp.md`, Hard invariant 7.

### ARCH-008 · Preserve portability

`origin=policy` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read source for OS-specific #ifdef branches and compiler-specific behaviour outside the platform abstraction, its platform implementations and the CMake source and include selection` `source=policy:rules/cpp.md#hard-invariants` `exceptions=owner-approval`

Platform-specific behavior stays behind the project's platform abstraction, with no OS-specific `#ifdef` branches in normal source files and no compiler-specific behavior outside the same boundary. Full text: the managed rules block, `rules/cpp.md`, Hard invariant 8.

### ARCH-009 · Transport-independent application results

`origin=policy` `classification=Required` `applies=C++` `severity=Warning` `check=none` `manual=Read domain modules, transport adapters and clients for who owns each error definition and status mapping; a response body parsed to recover metadata the producing code already knows, a new business error that needs a change to shared transport infrastructure, or a client that drops a structured application error is a finding` `source=policy:rules/cpp.md#hard-invariants` `exceptions=owner-approval`

Domain modules own business error definitions and semantic result categories, transport adapters own protocol-specific status mapping, a serialized response body is never parsed to recover result metadata the producing code already knows, a new business error in an existing category needs no change to shared transport infrastructure, and clients keep structured application errors independently of the transport status. Full text: the managed rules block, `rules/cpp.md`, Hard invariant 9.

## Testing and documentation requirements

The TEST and DOC namespaces are reserved and hold no rule in this version. The cross-cutting testing and documentation requirements of the owner's instructions already have one home each, in the policy documents:

| Requirement | Rule |
| --- | --- |
| Test files are not exempt from engineering requirements | REV-011, Test files are not exempt (`review-checklist.md`) |
| Test quality and maintainability in review | REV-023, Test quality and maintainability (`review-checklist.md`) |
| Test readability and maintainability in cleanup | CLEAN-014, Test readability and maintainability (`cleanup.md`) |
| Preserving test coverage, discovery and execution through cleanup | CLEAN-034, Preserve and verify tests (`cleanup.md`) |
| Recording material implementation decisions | AUTO-011, Record material decisions (`autonomy.md`) |
| Doxygen and API documentation in review | REV-016, Doxygen and API documentation (`review-checklist.md`) |
| Doxygen and API documentation in cleanup | CLEAN-009, Doxygen and API documentation (`cleanup.md`) |
| Comments that explain decisions in review | REV-017, Comments explaining decisions (`review-checklist.md`) |

The language rules for comments and documentation, by namespace and source section: CPP, sections 2.1 (file headers), 2.2 (function and interface comments) and 2.3 (inline comments); DART, section 2.5; PY, sections 1 (module and public docstrings, comment placement) and 5 (documented public surface); TS, sections 2.1 (file comments) and 2.2 (function and interface comments). The landing page's own line is CORE-004 above. The handbook's unit testing requirements are CORE-021 to CORE-023 above and the language pages' test sections (PY section 9; TS section 11).

## Source coverage

| Source section | Requirement lines | Rules |
| --- | --- | --- |
| Preferred contributor guidelines | none | CORE-008 |
| Git Rebase Workflows | none | no requirement |
| Coding Standards | none | CORE-001, CORE-002, CORE-003, CORE-004, CORE-005, CORE-006, CORE-007, CORE-008 |
| SOLID Principles | none | CORE-009 |
| Data-Driven Design Principle | none | CORE-010, CORE-011 |
| Cross-Platform Source Isolation (Required) | none | CORE-012, CORE-013 |
| Design Pattern Standards | none | CORE-014 |
| Code Generation Principle | none | CORE-015, CORE-016, CORE-017, CORE-018, CORE-019, CORE-020 |
| Unit Testing | none | CORE-021, CORE-022, CORE-023 |
| Leveraging AI Tools | none | CORE-024, CORE-025 |
| General Software Development Principles | none | CORE-026 |
| Language-Specific Standards | none | no requirement |
| C++ Coding Standards | none | no requirement |
| Python Coding Standards | none | no requirement |
| Typescript Coding Standards | none | no requirement |
| Dart Coding Standards | none | no requirement |
| Smart Contract Projects | none | no requirement |

The landing page writes no label at the start of a line: it marks Cross-Platform Source Isolation Required in its heading, writes Required in the title of one line of that section and of four lines of Code Generation Principle, and states everything else without a label. The count is therefore none in every row. The classification of each rule records the page's own mark, and a rule that is Required by the page's wording alone says so in its text.
