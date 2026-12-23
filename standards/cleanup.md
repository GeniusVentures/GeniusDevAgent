# Mandatory file-level cleanup policy

This document is part of the GeniusDevAgent standards package; `coding-standards.md` is the entry point and holds the loading and precedence rules. Its source is the owner's instructions for the scope extension of task 261223-fyc, a message received on 2026-12-23; that date is the source's revision. The source is a session message and has no URL; its verbatim copy is held in the task's records of the GeniusDevAgent repository.

This document is policy only. Every rule is Genius Ventures engineering policy: `origin=policy`, `classification=Required`, `source=policy:owner-extension-2026-12-23/<section>`, where the section number is the one in the owner's instructions and the level-2 headings carry those numbers. A rule's `exceptions` names the project's `standards-exceptions.json` (`autonomy.md`, section 16) as project-exception and the owner's approval as owner-approval. Where a rule names the language standards, it means the CPP, DART, PY and TS rules in `cpp.md`, `dart.md`, `python.md` and `typescript.md`.

## 7. Mandatory file-level cleanup policy

Adopt the following shared engineering policy across all adopting repositories. The owner's policy, in the owner's words:

> WHEN AN EXISTING SOURCE FILE IS MODIFIED, THE AGENT MUST REVIEW AND BRING THE ENTIRE FILE INTO COMPLIANCE WITH THE APPLICABLE APPROVED ENGINEERING STANDARDS.

### CLEAN-001 · Whole-file scope

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the evidence names every changed project-owned file as reviewed in full, not only its changed lines` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

This policy applies to the complete file, including existing code outside the lines required for the requested change. Do not limit standards enforcement to newly added or modified lines. Normal feature development and bug fixes should progressively eliminate existing technical debt. Every rule in this section applies to every modified, project-owned source file.

### CLEAN-002 · Perform the cleanup, do not only report it

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the evidence records corrections made, not only violations found` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

The agent must inspect the entire affected file and actively perform the cleanup. Merely reporting existing violations does not satisfy this requirement. Do not leave a correctable violation in a modified file solely because it existed before the current task.

### CLEAN-003 · Formatting of the entire file

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the approved formatter ran on the whole file and no formatting violation remains` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Apply the approved formatter to the entire file. Correct existing formatting violations. Correct indentation, spacing and brace placement.

### CLEAN-004 · Control-flow braces

`origin=policy` `classification=Required` `applies=C++,Dart,TypeScript` `severity=Warning` `check=none` `manual=Read every control statement in the file for missing braces` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Add required control-flow braces where safe.

### CLEAN-005 · Naming violations

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read identifiers in the whole file against the language naming rules` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Correct applicable naming violations.

### CLEAN-006 · Magic numbers and named constants

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read numeric and wire-format literals in the whole file for unnamed magic numbers` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Replace inappropriate magic numbers with meaningful named constants.

### CLEAN-007 · Dead and obsolete code

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read the whole file for unused includes, imports, variables, dead code and commented-out implementations` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Remove demonstrably unused includes, imports and variables. Remove demonstrably dead or obsolete code. Remove obsolete commented-out implementations.

### CLEAN-008 · Comments

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read every comment in the file against the code it describes` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Correct misleading and stale comments. Improve comments that should explain important decisions.

### CLEAN-009 · Doxygen and API documentation

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read file headers and public declarations in the whole file for required documentation` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Add or correct required Doxygen and API documentation.

### CLEAN-010 · Static analysis violations

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the static analysis run covered the whole file and its diagnostics were corrected or recorded` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Correct applicable static analysis violations.

### CLEAN-011 · Simplification

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read complicated code in the file and confirm any simplification preserved behavior and was verified` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Simplify unnecessarily complicated code where behavior can be preserved and verified.

### CLEAN-012 · Error-handling contracts

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read error paths in the whole file against the established error contract` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Apply established error-handling contracts.

### CLEAN-013 · Ownership and lifetime defects

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read allocation, resource acquisition and destruction in the file for clear ownership and lifetime defects` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Correct clear resource ownership and lifetime defects where safe and independently verifiable.

### CLEAN-014 · Test readability and maintainability

`origin=policy` `classification=Required` `applies=tests` `severity=Warning` `check=none` `manual=Read changed test files for readability and maintainability, not only for passing` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Improve test readability and maintainability.

### CLEAN-015 · Other mandatory language-specific standards

`origin=policy` `classification=Required` `applies=C++,Dart,Python,TypeScript` `severity=Warning` `check=none` `manual=Confirm the applicable language rules were applied to the whole file` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Apply other mandatory language-specific standards. A rule of the language standards that is mandatory is a cleanup duty here.

### CLEAN-016 · Test, header and implementation files

`origin=policy` `classification=Required` `applies=all,tests` `severity=Warning` `check=none` `manual=Confirm changed test, header and implementation files are each in the evidence as reviewed in full` `source=policy:owner-extension-2026-12-23/7` `exceptions=project-exception`

Include corresponding test, header and implementation files when they are changed as part of the task.

## 8. Cleanup safety and scope

### CLEAN-017 · Preserve behavior and contracts

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Compare the cleanup diff for any change to intended behavior or an established contract` `source=policy:owner-extension-2026-12-23/8` `exceptions=none`

File-level cleanup is mandatory, but must preserve intended behavior and established contracts.

### CLEAN-018 · No silent public API or ABI changes

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Compare public declarations and ABI-visible definitions before and after the cleanup` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval,project-exception`

Do not silently introduce public API or ABI changes.

### CLEAN-019 · No silent serialization or storage format changes

`origin=policy` `classification=Required` `applies=all` `severity=Critical` `check=none` `manual=Read serialization and storage code in the diff for any change to a written format` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval,project-exception`

Do not silently introduce serialization or storage format changes.

### CLEAN-020 · No silent database schema changes

`origin=policy` `classification=Required` `applies=all` `severity=Critical` `check=none` `manual=Read schema definitions and migrations in the diff for any change the task did not request` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval,project-exception`

Do not silently introduce database schema changes.

### CLEAN-021 · No silent protocol changes

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read message, wire and interface definitions in the diff for any change to the protocol` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval,project-exception`

Do not silently introduce protocol changes.

### CLEAN-022 · No silent changes to financial calculations

`origin=policy` `classification=Required` `applies=all` `severity=Critical` `check=none` `manual=Compare every arithmetic expression over monetary or token values before and after the cleanup` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval,project-exception`

Do not silently introduce changes to financial calculations.

### CLEAN-023 · No silent changes to security or authorization semantics

`origin=policy` `classification=Required` `applies=all` `severity=Critical` `check=none` `manual=Read authentication, authorization and validation code in the diff for any change to what it permits` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval,project-exception`

Do not silently introduce changes to security or authorization semantics.

### CLEAN-024 · No silent changes to externally observable behavior

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Compare outputs, logs, exit codes and user-visible behavior before and after the cleanup` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval,project-exception`

Do not silently introduce changes to externally observable behavior.

### CLEAN-025 · No unrelated architectural redesigns

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read the cleanup diff for restructuring beyond the cleanup actions in section 7` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval,project-exception`

Do not silently introduce unrelated architectural redesigns.

### CLEAN-026 · No breaking renames across external consumers

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Check every renamed public symbol for consumers outside the repository` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval,project-exception`

Do not silently introduce breaking renames across external consumers.

### CLEAN-027 · No changes to intentionally retained compatibility behavior

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read compatibility paths and their comments in the file before simplifying or removing them` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval,project-exception`

Do not silently introduce changes to intentionally retained compatibility behavior.

### CLEAN-028 · Corrections with wider consequences

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each correction with wider consequences was either authorized by the task or left and recorded` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval,project-exception`

When a required correction has wider consequences, determine whether the existing task authorizes those consequences. Perform safe cleanup immediately.

### CLEAN-029 · Record what remains

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm every remaining violation is recorded with its rule ID, location, rationale and recommended action` `source=policy:owner-extension-2026-12-23/8` `exceptions=none`

For changes that require separate authorization or wider architectural work, record the exact outstanding violation, rule ID, affected location, rationale and recommended action.

### CLEAN-030 · No speculative-risk exemption

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read each skipped cleanup action for a concrete risk rather than a general one` `source=policy:owner-extension-2026-12-23/8` `exceptions=none`

Do not use speculative risk as a blanket justification for skipping ordinary cleanup.

### CLEAN-031 · No arbitrary size limit

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm no violation was left because the file or diff was large` `source=policy:owner-extension-2026-12-23/8` `exceptions=none`

Do not apply an arbitrary line-count or diff-size limit to file-level standards compliance.

### CLEAN-032 · Separate mechanical from functional commits

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read the commit list for a large file: formatting and refactoring commits are distinct from functional ones` `source=policy:owner-extension-2026-12-23/8` `exceptions=project-exception`

For large existing files, separate mechanical formatting from functional changes into distinct commits when practical. Keep behavior-preserving refactoring independently reviewable.

### CLEAN-033 · Splitting oversized files

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm a split follows a responsibility boundary the engineering standards name` `source=policy:owner-extension-2026-12-23/8` `exceptions=project-exception`

For large existing files, split oversized files when justified by existing engineering standards and clear responsibility boundaries.

### CLEAN-034 · Preserve and verify tests

`origin=policy` `classification=Required` `applies=all,tests` `severity=Warning` `check=none` `manual=Confirm the evidence shows behavior verified before and after significant cleanup and tests still discovered and run` `source=policy:owner-extension-2026-12-23/8` `exceptions=none`

For large existing files, preserve test coverage, test discovery and execution. Verify behavior before and after significant cleanup.

### CLEAN-035 · What a modified file does not authorize

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read the diff for repository-wide formatting or dependency changes beyond the modified files` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval`

A modified file does not automatically authorize a repository-wide reformat or unrelated dependency migration.

### CLEAN-036 · Third-party, vendored and generated output

`origin=policy` `classification=Required` `applies=all,generated` `severity=Warning` `check=none` `manual=Confirm third-party, vendored and generated files are not in the cleanup set unless the repository owns them` `source=policy:owner-extension-2026-12-23/8` `exceptions=none`

Exclude third-party, vendored and generated output from direct cleanup unless the repository explicitly owns those outputs.

### CLEAN-037 · Correct generated code in its generator

`origin=policy` `classification=Required` `applies=generated` `severity=Warning` `check=none` `manual=Confirm a noncompliant generated file was corrected through its generator or template and regenerated, not hand-edited` `source=policy:owner-extension-2026-12-23/8` `exceptions=none`

Correct noncompliant generated code in the owning generator or template and regenerate through the supported process.

### CLEAN-038 · Git submodule boundaries

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm no cleanup change lands inside a submodule` `source=policy:owner-extension-2026-12-23/8` `exceptions=owner-approval`

Respect Git submodule boundaries. The ownership checks and the prohibition on silently modifying submodule contents are in `autonomy.md`, section 15.

## 9. Existing technical debt

Apply the following enforcement model.

### CLEAN-039 · New files

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Read every new file in full against the applicable mandatory standards` `source=policy:owner-extension-2026-12-23/9` `exceptions=project-exception`

New files: full compliance with applicable mandatory standards.

### CLEAN-040 · Existing modified files

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each modified file is recorded as reviewed in full and its existing violations were corrected, not excused` `source=policy:owner-extension-2026-12-23/9` `exceptions=project-exception`

Existing modified files: full-file review and cleanup under the policy in section 7. Existing violations in a modified file must not be dismissed as pre-existing technical debt.

### CLEAN-041 · Existing untouched files

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm defects found in untouched files are listed and no untouched file was cleaned up` `source=policy:owner-extension-2026-12-23/9` `exceptions=none`

Existing untouched files: record relevant defects discovered during the task without automatically expanding into repository-wide cleanup.

### CLEAN-042 · Generated files

`origin=policy` `classification=Required` `applies=generated` `severity=Warning` `check=none` `manual=Confirm a noncompliant generated file was corrected through its generator or template and regenerated, not hand-edited` `source=policy:owner-extension-2026-12-23/9` `exceptions=none`

Generated files: correct the owning source, template or generator.

### CLEAN-043 · Third-party and vendored files

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm third-party and vendored files were left to their upstream maintenance policy` `source=policy:owner-extension-2026-12-23/9` `exceptions=none`

Third-party and vendored files: respect ownership and upstream maintenance policies.

### CLEAN-044 · Document legitimate exceptions explicitly

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each violation left under an exception names the recorded exception` `source=policy:owner-extension-2026-12-23/9` `exceptions=none`

Document legitimate exceptions explicitly. The mechanism is the project's `standards-exceptions.json`, described in `autonomy.md`, section 16.

### CLEAN-045 · Baseline comparisons

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Where a baseline comparison exists, confirm newly introduced violations are reported separately from existing ones` `source=policy:owner-extension-2026-12-23/9` `exceptions=none`

Support baseline comparisons where useful to distinguish newly introduced violations from existing violations and measure debt reduction.
