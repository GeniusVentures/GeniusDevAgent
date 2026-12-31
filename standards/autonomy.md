# Autonomous engineering decisions

This document is part of the GeniusDevAgent standards package; `coding-standards.md` is the entry point and holds the loading and precedence rules. Its source is the owner's instructions for the scope extension of task 261223-fyc, a message received on 2026-12-23; that date is the source's revision. The source is a session message and has no URL; its verbatim copy is held in the task's records of the GeniusDevAgent repository.

This document is policy only. Every rule is Genius Ventures engineering policy: `origin=policy`, `classification=Required`, `source=policy:owner-extension-2026-12-23/<section>`, where the section number is the one in the owner's instructions and the level-2 headings carry those numbers. Where the managed rules block in `rules/core.md` already carries a rule, the rule here cites that location and states only the part the owner adds.

## 1. Owner decisions and authorization

### AUTO-001 · Exhausted review budgets

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the native review record's attempts table shows every prior attempt and any extension with the owner decision that authorized it` `source=policy:owner-extension-2026-12-23/1,policy:owner-extension-2026-12-23/14` `exceptions=owner-approval`

An exhausted review budget is an escalation, never a problem to solve alone; only the owner can extend one. Workflow cost rule 5 in `rules/core.md` holds the limits and already states that only explicit owner authorization may extend them and that a new session or finding never does; this rule adds the conduct an extension requires. An extension goes through the approved extension mechanism and preserves all previous attempt counts, findings and dispositions. Do not reset counters, bypass the launcher, manufacture new review stages or weaken independent review requirements to obtain another attempt. If the approved mechanism cannot accommodate an authorized extension, preserve the blocked gate and proceed with a draft pull request.

## 14. Autonomous engineering decisions

The decision policy below reaches planning, quick tasks, implementation, review and verification workflows.

### AUTO-002 · Decision order

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each question raised to the owner was first run through the six steps in order and none settled it` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

Before asking the owner a question, resolve it using, in this order: (1) explicit owner instructions; (2) approved architecture and decision records; (3) applicable project requirements and approved exceptions; (4) approved shared engineering standards; (5) established repository conventions; (6) the smallest maintainable implementation consistent with the preceding requirements. The "When to ask the owner" section of `rules/core.md` already says to check the request, approved decisions, repository state and available evidence before presenting a menu or pausing; this rule fixes the order and adds the exceptions, the standards and the smallest implementation.

### AUTO-003 · Routine decisions: standards enforcement and cleanup

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm no owner question was raised over enforcing a mandatory rule, cleaning a file or sequencing debt` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

Automatically resolve routine engineering decisions involving mandatory standards enforcement, existing-file cleanup (under `cleanup.md`) and incremental enforcement of existing technical debt.

### AUTO-004 · Routine decisions: tooling configuration

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the formatter configuration and pinned versions used are the project's approved ones` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

Automatically resolve routine engineering decisions involving formatting configuration and tool version pinning under existing project policy.

### AUTO-005 · Routine decisions: tests

`origin=policy` `classification=Required` `applies=tests` `severity=Warning` `check=none` `manual=Confirm test organization and any test-file split followed the project's test rules` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

Automatically resolve routine engineering decisions involving test organization and splitting oversized test files.

### AUTO-006 · Routine decisions: placement and sequencing

`origin=policy` `classification=Required` `applies=all,build` `severity=Warning` `check=none` `manual=Confirm CI placement, cleanup sequencing and documentation placement followed repository convention` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

Automatically resolve routine engineering decisions involving CI check placement, mechanical cleanup sequencing and documentation placement.

### AUTO-007 · Routine decisions: submodule and generator ownership

`origin=policy` `classification=Required` `applies=all,generated` `severity=Warning` `check=none` `manual=Confirm ownership was established under section 15 before it was decided` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

Automatically resolve routine engineering decisions involving submodule ownership and generator ownership, after the ownership checks in section 15.

### AUTO-008 · Routine decisions: dependency order and separate pull requests

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm independently owned repositories received separate pull requests in dependency order` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

Automatically resolve routine engineering decisions involving dependency ordering and separate PRs for independently owned repositories.

### AUTO-009 · Routine decisions: branch and pull request organization

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm branch and pull request organization followed the project's workflow` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

Automatically resolve routine engineering decisions involving routine branch and PR organization.

### AUTO-010 · No confirmation of ordinary choices

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm no owner question was raised only because several reasonable implementations existed` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

Do not ask the owner to confirm ordinary engineering choices merely because multiple reasonable implementations exist. Workflow cost rule 7 in `rules/core.md` already tells the agent to make routine implementation choices itself; this rule closes the remaining path, where several reasonable options are presented as an open question.

### AUTO-011 · Record material decisions

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each material decision made autonomously is in the task documentation with its rationale` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

Record material implementation decisions and rationale in existing task documentation. Workflow cost rule 6 in `rules/core.md` names those records (decisions, CONTEXT, PLAN, SUMMARY, REVIEW) and forbids separate directives and ledgers.

### AUTO-012 · No clarification menus when the evidence resolves the decision

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm no menu was presented for a question the instructions and evidence already resolved` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

Do not present clarification menus when the available instructions and evidence already resolve the decision. The "When to ask the owner" section of `rules/core.md` already says to skip optional prompts when those sources settle the question; this rule makes the menu itself the thing not to present.

### AUTO-013 · Escalate only when genuinely necessary

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each escalation matches an item on the list and states what depends on the answer` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

Escalate only when genuinely necessary, including: conflicting approved architectural decisions; material changes to approved architecture; unresolved product requirements; destructive or irreversible operations requiring approval; changes to governing policy outside authorized scope; explicit authorization gates; exhausted review budgets, which AUTO-001 governs. Workflow cost rule 7 in `rules/core.md` names the first two for the implementation stage; this rule is the full list for every stage.

### AUTO-014 · Continue independent work when blocked

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the blocker is reported with its impact and the independent work continued` `source=policy:owner-extension-2026-12-23/14` `exceptions=none`

When blocked, continue all independent authorized work. The "When to ask the owner" section of `rules/core.md` says this for a missing tool and Workflow cost rule 5 for an exhausted budget; this rule states it for every blocker.

## 15. Repository and submodule ownership

### AUTO-015 · Ownership checks before planning or modifying code

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the ten items were established and recorded before the plan or the first edit` `source=policy:owner-extension-2026-12-23/15` `exceptions=none`

Before planning or modifying code, establish: repository identity and root directory; current branch; intended integration branch; relevant governing instructions; applicable local standards version; approved project-specific exceptions; file ownership; submodule boundaries; generated versus handwritten code; existing worktree changes.

### AUTO-016 · Keep findings scoped to their source

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each repository-specific finding names the repository it belongs to` `source=policy:owner-extension-2026-12-23/15` `exceptions=none`

Keep repository-specific findings scoped to their source.

### AUTO-017 · Trace a defect to its owning repository

`origin=policy` `classification=Required` `applies=all,generated` `severity=Warning` `check=none` `manual=Confirm a defect in a shared dependency, generator or submodule names its owning repository and the dependency order` `source=policy:owner-extension-2026-12-23/15` `exceptions=none`

When a defect originates in a shared dependency, generator or submodule, identify its owning repository and establish the appropriate dependency order.

### AUTO-018 · No silent cross-repository changes

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm the diff contains no submodule content change, pinned-commit change or cross-repository change outside the authorized scope` `source=policy:owner-extension-2026-12-23/15` `exceptions=owner-approval`

Do not silently modify submodule contents, change pinned commits or introduce cross-repository changes outside the authorized scope.

## 16. Project-specific exceptions

### AUTO-019 · The exceptions file

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each exception applied is in the project's standards-exceptions.json at the repository root` `source=policy:owner-extension-2026-12-23/16` `exceptions=none`

Provide a consistent mechanism for recording approved project-specific exceptions: the file `standards-exceptions.json` at the root of an adopting repository, a JSON object with `repository`, the adopting repository's name, and `exceptions`, the list of entries. Reuse existing project decision mechanisms where practical: an approval reference in the file may point at a decision record the project already keeps.

### AUTO-020 · Exception fields

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each exception carries all seven fields` `source=policy:owner-extension-2026-12-23/16` `exceptions=none`

Each exception identifies: `id`, the exception's own identifier; `rule`, the applicable rule ID; `scope`, a non-empty list of the file or path patterns the exception covers; `reason`; `alternative`, the approved alternative; `approval`, the approval reference; and `review`, the expiration or review condition.

### AUTO-021 · Existing configuration differences are not exceptions

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each exception applied has an approval reference, not only a configuration that differs` `source=policy:owner-extension-2026-12-23/16` `exceptions=none`

Existing configuration differences do not automatically constitute approved exceptions.

### AUTO-022 · An implementation agent cannot exempt its own change

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm no exception relied on was written by the change that relies on it` `source=policy:owner-extension-2026-12-23/16` `exceptions=owner-approval`

Do not allow an implementation agent to silently exempt its own changes from mandatory requirements. An exception exists only with an approval reference; the change that relies on an exception does not write it.

### AUTO-023 · The gate accepts only exceptions on the base revision

`origin=policy` `classification=Required` `applies=all` `severity=Warning` `check=none` `manual=Confirm each exception applied was present in the project's file at the base revision` `source=policy:owner-extension-2026-12-23/16` `exceptions=none`

The gate accepts an exception only when the project's file already held it at the base revision. An exception added in the same change it would excuse does not satisfy the gate.
