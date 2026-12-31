# Owner instructions for the scope extension of task 261223-fyc

**Date received:** 2026-12-23
**Source:** the owner's message in the session that ran this task. Copied verbatim below, without the trailing attachment reference to `skills/architecture-review/SKILL.md`.
**Status:** in force. Decisions settled here are not reopened. See `261223-fyc-CONTEXT.md`, section "Owner decisions for the scope extension".

<DATA_START>
Continue the existing task 261223-fyc on branch
policy/coding-standards-review-pass.

Last reported HEAD: ab54206
Last reported validation: 148 passing tests.

This is an authorized extension of the existing task.
Do not initiate a new GSD task or restart completed work.

Preserve existing commits, findings, decision records,
verification evidence and independent review history.

Allow the currently running verification to complete before
modifying the branch. Reconcile the actual repository state
before proceeding.

============================================================
1. OWNER DECISIONS AND AUTHORIZATION
============================================================

The following decisions are approved:

- Keep the shared coding standards requirement in rules/core.md.
- Keep the C++ Revision 2.0 handbook reference.
- Keep the strengthened review section validation, including
  the Markdown predicate and regression tests.
- Require the coding standards pass without automatically
  imposing every handbook tooling requirement.
- Retain Python 3.9+, unittest and standard-library-only
  requirements for GeniusDevAgent.
- Document the applicable pytest and mypy exceptions for
  GeniusDevAgent specifically.
- Preserve the existing review effort and budget policies.

I authorize ONE additional targeted independent Codex review
attempt for the exhausted gate after completing the changes
described below.

Use the approved extension mechanism. Preserve all previous
attempt counts, findings and dispositions.

Do not reset counters, bypass the launcher, manufacture new
review stages or weaken independent review requirements.

If the approved mechanism cannot accommodate the extension,
preserve the blocked gate and proceed with a draft PR.

You are authorized to commit, push the existing branch and
open a PR against main.

Do not merge or self-approve.

============================================================
2. OBJECTIVE
============================================================

Establish GeniusDevAgent as the central, version-controlled
distribution source for Genius Ventures engineering standards,
development practices and review requirements across all
adopting repositories.

The implementation must provide:

- Locally available engineering standards.
- Stable rule identifiers.
- Consistent coding standards enforcement.
- Automatic cleanup of existing files being modified.
- Evidence-based independent reviews.
- Autonomous routine engineering decisions.
- Correct repository and dependency ownership.
- Reproducible standards versions.
- Consistent adoption across supported coding agents.

Implement these requirements in GeniusDevAgent's shared
source, skills, rules, agents, templates, validators,
distribution mechanisms and regression tests.

Do not directly modify upstream GSD toolkit files.

============================================================
3. CENTRALIZED LOCAL ENGINEERING STANDARDS
============================================================

Create a version-controlled standards directory containing:

standards/coding-standards.md
standards/cpp.md
standards/dart.md
standards/python.md
standards/typescript.md
standards/review-checklist.md
standards/manifest.json

Use additional supporting files where justified.

coding-standards.md is the common entry point containing
shared engineering requirements, the language index,
precedence rules and references to specialized standards.

Extract and summarize the current approved engineering
handbook into concise, actionable requirements.

Preserve:

- Original standard and guideline identifiers.
- Mandatory and recommended classifications.
- Language-specific requirements.
- Applicable exceptions.
- Automated verification requirements.
- Manual review requirements.
- Source references.
- Source revisions.

Do not silently omit, weaken or reinterpret mandatory rules.

Clearly distinguish handbook requirements from additional
Genius Ventures engineering policies.

Maintain a coverage mapping demonstrating that mandatory
source requirements have been captured.

Avoid duplicating the same rule across multiple documents.
Maintain one authoritative definition per rule.

============================================================
4. STABLE RULE IDENTIFIERS
============================================================

Assign every engineering requirement a stable, unique,
machine-readable identifier.

Use consistent prefixes, including:

CORE-001         Shared engineering standards
CPP-001          C++ standards
DART-001         Dart and Flutter standards
PY-001           Python standards
TS-001           TypeScript standards
REV-001          Review requirements
TEST-001         Testing requirements
DOC-001          Documentation requirements
ARCH-001         Architecture requirements
CLEAN-001        Existing-code cleanup requirements
AUTO-001         Autonomous decision requirements

Extend the namespace when necessary.

Preserve existing handbook numbering where practical and
maintain explicit source mappings where numbering differs.

Distinguish standards and guidelines when their original
numbering overlaps.

Each rule should identify:

- Stable rule ID.
- Short title.
- Requirement.
- Mandatory or recommended classification.
- Applicable languages or file types.
- Default enforcement severity.
- Automated verification method, where available.
- Manual verification requirements.
- Source and original rule identifier.
- Applicable exceptions or exception mechanism.

Identifiers must remain stable when documents are reordered
or wording is clarified.

Never reuse retired identifiers.

Record deprecated and superseded rules with replacement
references where applicable.

Ensure identifiers can be consumed programmatically without
requiring an LLM to interpret the entire document.

Avoid maintaining duplicate sources of truth between
Markdown and machine-readable representations.

============================================================
5. LOCAL-FIRST STANDARDS RESOLUTION
============================================================

Normal planning, implementation, testing and review must
operate without accessing online engineering handbook pages.

Agents must load:

1. Common engineering standards.
2. Applicable language-specific standards.
3. Relevant review requirements.
4. Approved project-specific exceptions.

Load only the standards relevant to the current task.

A C++ task should not consume the complete Dart, Python and
TypeScript standards unless those languages are also affected.

Do not inject the entire handbook into every prompt.

Use concise references and selective loading to minimize
context consumption and repeated token usage.

Provide deterministic local reference resolution across
supported agent environments.

Missing, corrupted or incompatible standards must be
reported explicitly.

Do not fabricate compliance when standards are unavailable.

============================================================
6. STANDARDS DISTRIBUTION AND VERSION MANAGEMENT
============================================================

Extend the existing GeniusDevAgent installation and update
mechanisms to distribute the approved local standards.

Support all currently supported integrations, including:

- Claude Code.
- Codex.
- GitHub Copilot.
- Cursor.

Ensure installed skills can locate their associated standards
through supported local paths without requiring a checkout
of GeniusDevAgent inside every consumer repository.

Managed project rules should reference installed standards
without duplicating their complete contents in AGENTS.md.

Preserve existing installation ownership, conflict detection,
update and uninstall behavior.

Respect existing project-specific instructions and managed
block boundaries.

Maintain standards/manifest.json with:

- Standards package version.
- Source URLs.
- Source revisions.
- Retrieval dates.
- Source content hashes where available.
- Local document hashes.
- Applicable rule namespaces.
- Deprecated and superseded rule mappings.

Provide a maintenance command or equivalent supported workflow
to check upstream handbook revisions and report differences.

An upstream change must produce a reviewable difference.
Never silently replace approved standards during development,
installation or review.

Standards updates must be version-controlled, independently
reviewed and approved before distribution through the normal
trusted update mechanism.

Record the standards package version used for each review.

============================================================
7. MANDATORY FILE-LEVEL CLEANUP POLICY
============================================================

Adopt the following shared engineering policy across all
adopting repositories.

WHEN AN EXISTING SOURCE FILE IS MODIFIED, THE AGENT MUST
REVIEW AND BRING THE ENTIRE FILE INTO COMPLIANCE WITH THE
APPLICABLE APPROVED ENGINEERING STANDARDS.

This policy applies to the complete file, including existing
code outside the lines required for the requested change.

Do not limit standards enforcement to newly added or
modified lines.

Normal feature development and bug fixes should progressively
eliminate existing technical debt.

Assign stable CLEAN rule identifiers to these requirements.

For every modified, project-owned source file:

- Apply the approved formatter to the entire file.
- Correct existing formatting violations.
- Correct indentation, spacing and brace placement.
- Add required control-flow braces where safe.
- Correct applicable naming violations.
- Replace inappropriate magic numbers with meaningful
  named constants.
- Remove demonstrably unused includes, imports and variables.
- Remove demonstrably dead or obsolete code.
- Remove obsolete commented-out implementations.
- Correct misleading and stale comments.
- Add or correct required Doxygen and API documentation.
- Improve comments that should explain important decisions.
- Correct applicable static analysis violations.
- Simplify unnecessarily complicated code where behavior
  can be preserved and verified.
- Apply established error-handling contracts.
- Correct clear resource ownership and lifetime defects
  where safe and independently verifiable.
- Improve test readability and maintainability.
- Apply other mandatory language-specific standards.

Include corresponding test, header and implementation files
when they are changed as part of the task.

The agent must inspect the entire affected file and actively
perform the cleanup. Merely reporting existing violations
does not satisfy this requirement.

Do not leave a correctable violation in a modified file
solely because it existed before the current task.

============================================================
8. CLEANUP SAFETY AND SCOPE
============================================================

File-level cleanup is mandatory, but must preserve intended
behavior and established contracts.

Do not silently introduce:

- Public API or ABI changes.
- Serialization or storage format changes.
- Database schema changes.
- Protocol changes.
- Changes to financial calculations.
- Changes to security or authorization semantics.
- Changes to externally observable behavior.
- Unrelated architectural redesigns.
- Breaking renames across external consumers.
- Changes to intentionally retained compatibility behavior.

When a required correction has wider consequences, determine
whether the existing task authorizes those consequences.

Perform safe cleanup immediately.

For changes that require separate authorization or wider
architectural work, record the exact outstanding violation,
rule ID, affected location, rationale and recommended action.

Do not use speculative risk as a blanket justification for
skipping ordinary cleanup.

Do not apply an arbitrary line-count or diff-size limit to
file-level standards compliance.

For large existing files:

- Separate mechanical formatting from functional changes
  into distinct commits when practical.
- Keep behavior-preserving refactoring independently reviewable.
- Split oversized files when justified by existing engineering
  standards and clear responsibility boundaries.
- Preserve test coverage, test discovery and execution.
- Verify behavior before and after significant cleanup.

A modified file does not automatically authorize a repository-
wide reformat or unrelated dependency migration.

Exclude third-party, vendored and generated output from direct
cleanup unless the repository explicitly owns those outputs.

Correct noncompliant generated code in the owning generator
or template and regenerate through the supported process.

Respect Git submodule boundaries.

============================================================
9. EXISTING TECHNICAL DEBT
============================================================

Apply the following enforcement model:

New files:
Full compliance with applicable mandatory standards.

Existing modified files:
Full-file review and cleanup under the policy above.

Existing untouched files:
Record relevant defects discovered during the task without
automatically expanding into repository-wide cleanup.

Generated files:
Correct the owning source, template or generator.

Third-party and vendored files:
Respect ownership and upstream maintenance policies.

Existing violations in a modified file must not be dismissed
as pre-existing technical debt.

Document legitimate exceptions explicitly.

Support baseline comparisons where useful to distinguish
newly introduced violations from existing violations and
measure debt reduction.

============================================================
10. ACTUAL FORMATTER AND STATIC ANALYSIS ENFORCEMENT
============================================================

Require implementation agents to apply the appropriate
formatter and safe corrections before requesting review.

Require independent reviewers to use non-modifying checks.

Discover the project's approved configuration and toolchain.

Examples include:

C++:
- clang-format
- clang-tidy

Dart:
- dart format
- dart analyze

Python:
- Project-approved formatter.
- Project-approved static analysis.
- Project-approved type checking.

TypeScript:
- Prettier where applicable.
- ESLint.
- TypeScript compiler checks.

Use approved pinned versions where available.

Never silently install dependencies, change tool versions
or replace approved tooling to obtain a successful result.

Capture actual evidence, including:

- Tool and version.
- Command executed.
- Files checked.
- Exit status.
- Relevant diagnostics.
- Corrections applied.
- Remaining violations.
- Approved exclusions.
- Missing or unavailable checks.

A tool-reported violation of an applicable mandatory
engineering requirement is at least a Warning, subject to
the established severity policy and approved exceptions.

Subjective preferences are not findings.

A missing required check must not appear as a passing check.

============================================================
11. MANUAL ENGINEERING REVIEW
============================================================

Maintain explicit review requirements for engineering
standards that automated tools cannot reliably verify.

For C++, include applicable requirements covering:

- Allman braces.
- Mandatory control-flow braces.
- Magic numbers and meaningful named constants.
- Appropriate naming.
- Doxygen documentation.
- Comments explaining non-obvious decisions.
- Error handling and established error contracts.
- Resource ownership and lifetime.
- Existing architecture and responsibility boundaries.
- Appropriate abstraction and reuse.
- Dead and obsolete code.
- Test quality and maintainability.
- Generator and generated-code consistency.
- Full-file cleanup compliance.

Derive equivalent language-specific requirements from the
approved Dart, Python and TypeScript standards.

Review production code, test code, build scripts, generators
and templates under their applicable standards.

Test files are not exempt from engineering requirements.

============================================================
12. REVIEW ENGINE INTEGRATION
============================================================

Registration of a skill alone is insufficient.

Trace and verify the actual execution path through the
supported review workflows.

Update applicable integration points, including:

- skills/coding-standards-review/SKILL.md
- skills/codex-review/SKILL.md
- skills/architecture-review/SKILL.md
- Architecture review playbook.
- Shared review prompt construction.
- PR evidence generation and validation.
- Applicable agent definitions.
- Shared rules and workflow integrations.

Ensure reviewing engines receive:

- Applicable local standards references.
- Relevant rule identifiers.
- Changed-file inventory.
- Full-file cleanup requirements.
- Formatter and static analysis evidence.
- Manual review requirements.
- Approved exceptions.

Do not depend on undocumented GSD skill injection behavior.

Audit existing instructions that suppress legitimate
engineering findings, including wording equivalent to:

- Omit trivial style nits.
- Omit cosmetic nits.
- Do not classify existing code as defective.
- Skip test files.
- No speculative style commentary.

Preserve their intended protection against subjective noise.

Mandatory standards violations and incomplete file-level
cleanup must remain reportable.

Where upstream reviewer restrictions prevent enforcement,
implement the standards pass through an integration that
GeniusDevAgent controls.

Do not claim that a skill overrides upstream instructions
when it cannot actually do so.

Demonstrate enforcement through executable tests or captured
workflow evidence.

============================================================
13. REVIEW FINDINGS AND EVIDENCE
============================================================

Preserve the existing coding_standards evidence field and
mandatory Coding standards pass section.

Require structured findings containing:

- Stable rule ID.
- Severity.
- Repository-relative path.
- Line or location where available.
- Description.
- Supporting evidence.
- Recommended correction.
- Disposition.
- Applicable exception, if any.

Require the standards review record to identify:

- Standards package version.
- Languages reviewed.
- Files reviewed.
- Automated checks performed.
- Manual checks performed.
- Full-file cleanup performed.
- Existing violations corrected.
- Newly introduced violations.
- Remaining violations.
- Approved exceptions.
- Missing verification and its impact.
- Overall standards disposition.

Support legitimate clean, generated-only and non-applicable
review outcomes.

Prevent empty, placeholder, quoted, fenced or otherwise
unsupported evidence from satisfying the review gate.

Preserve the existing Markdown validation improvements.

Avoid expanding the Markdown parser beyond demonstrated
requirements.

Keep the evidence suitable for future programmatic consumption
by GeniusSoftwareManager and engineering dashboards.

Do not introduce a new external service dependency.

============================================================
14. AUTONOMOUS ENGINEERING DECISIONS
============================================================

Strengthen the existing autonomous decision policy and ensure
it reaches planning, quick tasks, implementation, review and
verification workflows.

Before asking the owner a question, resolve it using:

1. Explicit owner instructions.
2. Approved architecture and decision records.
3. Applicable project requirements and approved exceptions.
4. Approved shared engineering standards.
5. Established repository conventions.
6. The smallest maintainable implementation consistent
   with the preceding requirements.

Automatically resolve routine engineering decisions involving:

- Formatting configuration.
- Mandatory standards enforcement.
- Existing-file cleanup.
- Test organization.
- Splitting oversized test files.
- CI check placement.
- Tool version pinning under existing project policy.
- Mechanical cleanup sequencing.
- Documentation placement.
- Submodule ownership.
- Generator ownership.
- Dependency ordering.
- Separate PRs for independently owned repositories.
- Incremental enforcement of existing technical debt.
- Routine branch and PR organization.

Do not ask the owner to confirm ordinary engineering choices
merely because multiple reasonable implementations exist.

Record material implementation decisions and rationale in
existing task documentation.

Do not present clarification menus when the available
instructions and evidence already resolve the decision.

Escalate only when genuinely necessary, including:

- Conflicting approved architectural decisions.
- Material changes to approved architecture.
- Unresolved product requirements.
- Destructive or irreversible operations requiring approval.
- Changes to governing policy outside authorized scope.
- Explicit authorization gates.
- Exhausted review budgets.

When blocked, continue all independent authorized work.

============================================================
15. REPOSITORY AND SUBMODULE OWNERSHIP
============================================================

Before planning or modifying code, establish:

- Repository identity and root directory.
- Current branch.
- Intended integration branch.
- Relevant governing instructions.
- Applicable local standards version.
- Approved project-specific exceptions.
- File ownership.
- Submodule boundaries.
- Generated versus handwritten code.
- Existing worktree changes.

Keep repository-specific findings scoped to their source.

When a defect originates in a shared dependency, generator
or submodule, identify its owning repository and establish
the appropriate dependency order.

Do not silently modify submodule contents, change pinned
commits or introduce cross-repository changes outside the
authorized scope.

============================================================
16. PROJECT-SPECIFIC EXCEPTIONS
============================================================

Provide a consistent mechanism for recording approved
project-specific exceptions.

Each exception should identify:

- Applicable rule ID.
- Repository or file scope.
- Reason.
- Approved alternative.
- Approval reference.
- Expiration or review condition, when applicable.

Reuse existing project decision mechanisms where practical.

Existing configuration differences do not automatically
constitute approved exceptions.

Do not allow an implementation agent to silently exempt
its own changes from mandatory requirements.

Document GeniusDevAgent's approved Python tooling exceptions
using this mechanism.

============================================================
17. REGRESSION TESTS
============================================================

Add executable regression coverage for:

Local standards:
- Offline standards resolution.
- Stable rule ID uniqueness.
- Retired rule ID protection.
- Source mapping and mandatory rule coverage.
- Manifest consistency.
- Missing and corrupted references.
- Language-specific selective loading.
- Approved project exceptions.

Implementation:
- Existing-file cleanup beyond changed lines.
- Automatic correction of pre-existing formatting drift.
- Full-file static analysis coverage.
- Detection of remaining mandatory violations.
- Preservation of unrelated untouched files.
- Generated and vendored file handling.
- Submodule ownership.
- Separation of mechanical and behavioral changes.

Review:
- Standards reaching the actual engine prompt.
- Formatter evidence reaching the reviewer.
- Mandatory violations surviving cosmetic suppression.
- Test files being included.
- Empty or unsupported evidence being rejected.
- Stable rule IDs appearing in findings.
- Missing tools being reported honestly.
- Full-file cleanup evidence being validated.

Autonomy:
- Routine decisions avoiding unnecessary clarification.
- Genuine owner decisions still requiring escalation.
- Repository identity and ownership checks.
- Review budget and attempt history preservation.

Distribution:
- Fresh installation.
- Existing installation upgrades.
- Existing project rule updates.
- Idempotent updates.
- Preservation of project-owned instructions.
- Uninstall and installation ownership behavior.

Preserve existing skill-text constraints, convergence
requirements, routine low-effort policy, medium-effort risk
categories and Python compatibility.

Do not increase default review budgets or introduce a new
standards effort trigger.

============================================================
18. CROSS-PROJECT ADOPTION
============================================================

Verify both supported distribution paths:

- Installed skills, agents and standards.
- Managed project rules.

Test fresh adoption and existing-project upgrades using
temporary fixture repositories covering:

- C++ only.
- Dart only.
- Python only.
- TypeScript only.
- Mixed languages.
- Git submodules.
- Generated source.
- Existing project-specific exceptions.
- Existing files containing legacy standards violations.

Use GAIB and GCS as representative adoption scenarios.

Document the exact rollout commands for existing projects
after the approved changes reach main.

Include installation, standards updates, managed rules
updates and adoption verification.

Do not distribute unapproved policy from this feature branch
into production repositories.

============================================================
19. COMPLETION AND DELIVERY
============================================================

Update the existing task's plan, summary and decision records
to reflect this authorized scope extension.

Run:

python3 gda.py check
python3 -m unittest discover -s tests -v

Run all additional applicable checks and validate the
standards package itself.

Verify Python 3.9 compatibility using an actual interpreter
or CI where available.

Clearly distinguish syntax compatibility checks from
runtime verification.

Review the complete diff against the trusted base policy.

Complete all implementation and local verification before
using the additional authorized independent review attempt.

Include previous findings, their dispositions and the
additional implementation in that review.

Do not initiate repetitive adversarial verification cycles.

Resolve demonstrated defects and proceed toward delivery.

Commit the changes in logically reviewable commits, push
the existing branch and open the PR against main.

Include in the PR:

- Summary of changes.
- Standards directory and distribution design.
- Stable rule identifier scheme.
- Mandatory file-level cleanup policy.
- Autonomous decision policy.
- Documented project exceptions.
- Previous independent review findings and dispositions.
- Actual test and validation results.
- Independent review status and reviewed commit.
- Remaining verification requirements.
- Cross-project installation and rollout instructions.
- Known limitations.

If independent approval remains unavailable, open the draft
PR and accurately report the blocked gate.

Do not merge or self-approve.

Do not reopen decisions settled above.
Continue autonomously.
<DATA_END>
