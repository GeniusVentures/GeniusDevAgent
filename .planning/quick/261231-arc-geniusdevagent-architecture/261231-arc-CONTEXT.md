# Quick Task 261231-arc: GeniusDevAgent architecture design - Context

**Gathered:** 2026-12-31
**Status:** Composed and corrected after the first attempt of the `plan` gate; the `pr` gate is the review of record

<domain>
## Task boundary

Owner request, verbatim. It is the message of 2026-12-31 that begins "You are authorized to amend the review budget policy":

```
<DATA_START>
You are authorized to amend the review budget policy and launcher in PR #37 to permit one additional review attempt per explicit, recorded owner authorization. This must not bypass independent review or reset the default review budget.

However, the primary objective remains **completing the GeniusDevAgent architecture design**, not adding more governance mechanisms.

Use the existing `/architecture-review`, GSD commands and Codex CLI capabilities wherever applicable.

Review the architecture as a complete system, including PRs #32, #34, #37 and #38, and establish:
- Canonical ownership of rules, skills, commands, scripts and configuration.
- Standalone GeniusDevAgent operation without unnecessary GeniusNetwork dependencies.
- Current rule delivery to Claude Code and Codex.
- Independent discussion, planning, architecture and implementation review workflows.
- Review budgets, owner authorization and termination conditions.
- Token-efficient execution and file editing.
- Task completion requirements and handling of unresolved defects.
- Review evidence, revision binding and approval requirements.
- Repository adoption, migration and backwards compatibility.
- PR dependencies and merge order.

Audit the existing implementation against the intended architecture. Identify missing functionality, duplication, contradictions and unnecessary complexity.

Produce one consolidated architecture design using the existing project documentation structure. Do not create redundant documents, commands, review systems or gates.

Use independent Codex review to validate the architecture. Resolve confirmed findings at their root cause.

Do not treat green CI, committed evidence, or individual PR approval as proof that the architecture is complete.

Do not expand the scope into adopting GeniusDevAgent's own evidence gate until the architecture is complete and approved.

Report remaining decisions that genuinely require owner input, rather than stopping for decisions already covered by existing authorization.
<DATA_END>
```

The same message, earlier in the session, set four conditions: finish PR #37; fix how GeniusDevAgent gives its own agents its rules in a separate pull request (PR #38); run a live consumer pilot; and keep engineering discipline. That work is recorded in the two tasks `261223-fyc` and `261231-read-rules-from-source`. This task is the architecture design that message calls the primary objective.

</domain>

<project_facts>
- Five revisions were read. `main` is 720f1bb. PR #37 is 8241dbb on GitHub, 101 commits over `main`; its local head 0fbe352 holds one record file more and is not pushed. PR #38 is d6d8807. PR #32 is 56f52f9, by another author. PR #34 is a310e19, stacked on the branch of PR #32. PRs #25 and #26 edit the standup skill only.
- The owner froze the scope of PR #37 on 2026-12-31 (`261223-fyc-CONTEXT.md:233 @p37`), then authorized one addition, the budget amendment.
- The amendment is designed and not implemented. Its design was reviewed twice by Codex `gpt-6.3-astra` at the `plan` gate of task `261223-fyc`: REVIEW INCOMPLETE, then CHANGES REQUIRED. Every finding is closed in the design. Three corrections in it have not been confirmed by an engine, because that gate's two attempts are spent. They are: reconcile the native review record with the launcher's history before an authorization is held unused; a fallback engine is another attempt and needs its own authorization at an exhausted gate; and the count of tests that keep their assertions. They are decisions B9, B12 and B21 of this design.
- The launcher on `main` has no extension. The launcher on the branch of PR #37 admits one extension per gate. Neither admits a second recorded authorization.
- The attempts database of this repository holds, for task `261223-fyc`, three rows at gate `pr` and two at gate `plan`; for task `261231-read-rules-from-source`, two rows at gate `pr`. This task has none.
- The installed skills under `~/.claude/skills` equal `main` 720f1bb: seven files of seven compared with `cmp` on 2026-12-31. The launcher is among them.
- No revision of `main` holds a `.planning/config.json`. `gda.py gsd evidence` therefore refuses every record of this repository, and the gate is enabled nowhere.
- The ruleset `protect-main-develop` requires one approving review from a code owner who did not make the last push. The only code owner is the owner (`.github/CODEOWNERS:3 @main`), who authored PRs #37 and #38. It requires no status check.
- GSD runtime 1.42.3, Claude Code 2.1.247 and Codex CLI 0.177.3 are the versions read.
- The live `main` of GeniusNetwork is 734aa76, read through the GitHub API on 2026-12-31. The local checkout is at `develop` 633d4ab and holds two commits that were never pushed.
- `skills/architecture-review/SKILL.md` carries no `model` key at any revision. A skill cannot fix the model of the agent that loads it. The launcher takes the model from its caller.
</project_facts>

<owner_decisions>

## Owner decision of 2026-12-31: the budget amendment and the architecture design

**Date:** 2026-12-31. **Source:** the owner's message in this session that begins "You are authorized to amend the review budget policy and launcher in PR #37", quoted in full above. **Scope:** the review budget of PR #37, and the architecture design of this repository.

- [DIRECTED] PR #37 may take an amendment of the review budget policy and launcher: one additional review attempt per explicit, recorded owner authorization. It must not bypass independent review and must not reset the default budget.
- [DIRECTED] The primary objective is the architecture design, not more governance mechanisms.
- [DIRECTED] Use the existing `/architecture-review`, the GSD commands and the Codex CLI wherever they apply.
- [DIRECTED] Review the architecture as one system, PRs #32, #34, #37 and #38 included, and establish the ten aspects the message lists.
- [DIRECTED] Audit the existing implementation against the intended architecture. Identify missing functionality, duplication, contradictions and unnecessary complexity.
- [DIRECTED] Produce one consolidated design in the existing documentation structure. Create no redundant documents, commands, review systems or gates.
- [DIRECTED] Validate the architecture by independent Codex review. Resolve confirmed findings at their root cause.
- [DIRECTED] Green CI, committed evidence and one pull request's approval are not proof that the architecture is complete.
- [DIRECTED] Do not adopt this repository's own evidence gate until the architecture is complete and approved.
- [DIRECTED] Report only the decisions that genuinely need the owner. Do not stop for what an existing authorization covers.

## Owner statement of 2026-12-31: the model of an independent review

**Date:** 2026-12-31. **Source:** the owner's message in this session: "I thought our /architecture-reviews skills.md was supposed to have setting to force the model to something and we default to gpt-6.3-astra using codex cli command". **Scope:** every independent review.

- [DIRECTED] Every independent review, the architecture review included, runs through the Codex launcher. The default model is `gpt-6.3-astra`.

## Owner statement of 2026-12-31: the code review calls Codex with the model chosen

**Date:** 2026-12-31. **Source:** the owner's message in this session: "Ok, well we should use the same codex cli type of calls that allow the model to be chosen for /gsd-code-review". **Scope:** the command `/gsd-code-review`, which is the code review of every task.

- [DIRECTED] The code review runs on the Codex CLI with the model chosen, through the same launcher call as the architecture review, `gpt-6.3-astra` by default.

## Earlier decisions this design rests on

- Issue #36, 2026-12-29. GeniusDevAgent is the canonical source of shared engineering standards, architecture rules, AI skills and development and review workflows. GeniusNetwork owns ecosystem composition and integration. An individual repository owns its product architecture. No repository should need another solely for shared guidance. No new approval gates, adoption prerequisites or parallel installer. Preserve the GSD review and evidence-gate semantics and the trusted policy authority. Separate a behavior-preserving relocation from a substantive policy change. The pilot repository is Super-Genius/GQHSM-CPP, public under MIT; nothing private is committed to it without the owner's clearance.
- 2026-12-31, task `261223-fyc`. PR #37 is not expanded further. The block of this repository's own `AGENTS.md` is not refreshed: its agents read `rules/` from the source (PR #38).
- 2026-12-23 and 2026-12-30, task `261223-fyc`. Revision 2.0 of the C++ standard is the revision the owner fixed. The four categories of a report: completed work, verified results, owner-approved exceptions, genuine blockers.

</owner_decisions>

<decisions>

## Architect's decisions

Each was taken without asking, on the evidence of the audit, as the owner's message directs. The design states each one where it belongs.

### A1. One design document

The design replaces revision 3 at the same path. The README stays the operating guide and points to the design for structure, ownership and policy. The audit reports are committed with this task's records as the evidence the design rests on. The working papers, the nine drafted sections and the readings that checked them, are not committed: their content is in the design.

### A2. The canonical layout of the code

`gda.py` is the command line and nothing else. One module per job under `gdalib/`, which is the layout of PR #34. `standards_tool.py` stays one file, installed beside its skill. The fleet updater stays its own script. PR #34 is regenerated from the `gda.py` that PR #37 leaves, with the function names PR #37 wrote.

### A3. How rules reach a project

A consumer receives the rules as a managed block in its `AGENTS.md` and an import line in its `CLAUDE.md`. This repository is the exception PR #38 makes: it reads `rules/` from its working tree. The four language-neutral architecture invariants move into `rules/core.md`, so that a project of any language receives them through the block. That is a policy change.

### A4. Authority of the standards

This repository is the canonical source of the standards, as issue #36 decides. The handbook publishes from it or refers to it. Reversing what PR #37 states is a policy change the owner approves.

### A5. Every independent review runs on the external engine

A review is one launch through the launcher, on the engine's model. A skill applied by the session's own model is a preparation. This is how the independent review of this design is made.

### A6. The budget amendment is fixed input

One further attempt per recorded owner authorization. Each reference is spent once. The task ceiling of twelve stays for every attempt. The native review record is reconciled with the launcher's history before an authorization is held unused. A fallback engine is another attempt.

### A7. The order of the pull requests

The design first. Then the owner's decision 1, with the independent approval it arranges in place. Then PR #37, which takes the amendment and its closed list and whose authorized attempt is made once the amended launcher is approved for use (A17). Then PR #38, the design's own pull request, PR #32, the tool corrections pull request, the review procedure pull request, the rules and standards pull request, and PR #34 regenerated from `main`, in that order. GeniusNetwork and the other consumers migrate after PR #37, PR #38 and the gate bullet have landed. The owner decides on the gate's adoption last. The design's pull request merges before any pull request that implements the design is cut, so that each of them is reviewed against an approved design on `main`. The first attempt of the `plan` gate changed this order in three places, each recorded under A15 to A17.

### A8. GeniusNetwork becomes a consumer

It keeps its ecosystem-specific instructions and adopts the shared rules and skills like any other repository. Its copies go in pull requests of that repository, cut from its live `main`.

### A9. PR #37 takes almost nothing more

It takes the amendment and corrections of its own making only, where a correction is a few lines and changes no rule's meaning. Section 10 of the design holds the closed list. Everything else lands in the pull requests that follow. Three things a section first placed in PR #37 are not of its making and move: the skill's promise of an extension outside the launcher, its promise of a merge-time bypass, and the registration of the code reviewer, which goes whole to the review procedure pull request. Two paragraphs of its own README that restate review rules move there too, because they hold obligations and not only explanations.

### A10. One home for an owner decision, one for the count

An owner decision, an authorization included, is recorded with date, source and scope in this file. The count of attempts and the reference of each authorized attempt are written to the task's review record before the launch. The two agree before a launch is made.

### A11. How the sections were reconciled

Three readers checked the nine drafted sections against one another, against the brief and for completeness. Their findings are settled in the design as follows. The invariants reach a project through the block, not through the package. `update` runs the pulled code as a new process. The trigger of the architecture gate is one bullet of `rules/core.md`; its procedure is the README's table of review stages and the `codex-review` skill. No skill names a model. `gsd configure` warns, and does not refuse, on a runtime it cannot fully serve: a refusal would be a new adoption prerequisite. `standards_tool.py` gains no `--ids` flag; one fixed line in the skill suffices. The skill's recording section moves to a reference file beside it.

### A12. How many pull requests follow PR #37

Two policy pull requests, in this order: one for the review procedure, then one for the rules and the standards (A16). One pull request of tool corrections that change no rule's meaning, landed before PR #34 is regenerated. An author who finds a policy pull request too large for one review splits it by artifact. The audit proposed seven destinations under seven names; nothing depends on the finer split, and each pull request costs one review and one approval.

### A13. The list of policy files

The policy revision of a review is the last commit on `main` that changed `AGENTS.md`, `rules/`, `skills/`, `agents/`, `standards/`, `standards_tool.py`, `standards-exceptions.json`, the gate's code or the workflows. The design document and the README are not in the list. They bind no review's criteria, and a later edit of the design must not stale every open record.

### A14. The merge method

Every pull request that carries a final review record merges with a merge commit. A rebase merge rewrites every SHA and lands none of the revisions a record cites. The ruleset allows both. The owner merges so.

### A15. One checkout launches the attempts of a task, and its database is made whole first

The launcher counts in one database per checkout, and a clone has its own. Two clones could each admit the twelfth attempt of a task or the same authorization. So a task has one checkout, the one its records are committed from, and a session in any other clone launches nothing at that task. A first correction took the larger of two totals, the native record's and the launcher's. A second review showed that two callers who each find one attempt left can both take it, and that a total loses a reservation whose caller died. The rule is now that the database is complete before it is used: an attempt that the attempt table shows and the database lacks is written into it first, row by row. The reference of an authorization is one fixed line, the path of the decision record and the date of its entry. A move of the task carries the database file. This is a rule for the caller, and no check enforces it. Both reviews found the earlier form at the `plan` gate and at the `pr` gate.

### A16. The review procedure lands before the rules and standards

The trigger of the architecture gate is one bullet of `rules/core.md`, and it names the procedure and the record that the review procedure pull request establishes. The procedure pull request therefore lands first. The two were first written as landing in either order; a warning of the first attempt of the `plan` gate showed that neither is complete on its own in the other order.

### A17. An amended launcher is approved before it is used

The amendment is written inside PR #37, and its own attempt needs it. A pull request must not review its own changes with a tool of its own that no one has approved. The amended launcher is approved for use before that attempt, by the path the owner's decision 6 of the design names. Until the owner's decision 1 is taken, PRs #37 and #38 are not merged: the bypass of the ruleset is capability, not an approval. Both were blockers of the first attempt of the `plan` gate.

### A18. No path merges a change whose gate is not approved

The design first kept the bypass of the ruleset as the owner's route out of an exhausted gate, named in the record. The trusted base disables an exception wherever its binding cannot be enforced, and the owner's authorization of 2026-12-31 prohibits bypassing the independent review. The design no longer offers that route. An exhausted gate leaves the owner two acts, a further authorized attempt or the acceptance of the blocker, and the record keeps the status of its last verdict. This was a blocker of the first attempt of the `pr` gate. The same review asked that a required check which cannot run block completion, that an approval be bound to a decision and not to a file, that the trusted check compare the authority the base grants with the authority the target grants, and that its result be published on the head of the candidate. The design first says each now.

### A19. What the last attempt of the `pr` gate changed

That attempt found six blockers and four warnings in the corrected text and in sections 10 and 11. Each was checked against the source and holds. The gate was then exhausted, so the fixes have no confirmation from an engine. A row written into the launcher's database now carries all five fields, the reference among them, and an authorization's reference has a number as well as a date. A tool change and the skill sentence that describes it land in one pull request: what `rules check --latest` verifies is a policy change. PR 32 lands before the tool corrections pull request, because its scratch checkout is what the fleet needs for the new check of the import line. The trusted check runs again on every open head when the target receives a push, publishes no success when the target moved during a run, and must show in its pilot that a status from another publisher is refused; if it cannot, the owner decides what authority the check needs. Decision 6 became a narrowly scoped exception for one file at one commit, with everything else taken from the trusted base. The claim that no other pull request waits for PR #37 was wrong and is withdrawn.

### A20. The code review is the launcher call

The design first made the session the only caller of the launcher and left the code review of GSD, the command `/gsd:code-review`, as an advisory step of the same model. It even removed the reviewer's registration from `gsd configure`, because GSD never delivers a skill to that agent. The owner then directed that the command use the Codex call with the model chosen. The design now makes the code review of a task a launcher call inside that command.

Two halves are needed. GeniusDevAgent owns one: its `gsd configure` registers `codex-review` for the reviewer agent, that skill's text already tells the agent to run the launcher, and the agent holds a shell. GSD owns the other: its code review workflow must hand the reviewer the skills registered for it, which it does for the plan checker and not for the reviewer. GSD 1.42.3 is the latest release of its project and has no setting for this. Its only hook for an outside reviewer, `workflow.code_review_command`, belongs to the ship workflow alone, takes a prompt on standard input, wants a JSON verdict, writes no record and cannot go through the launcher. The owner's standing rule forbids modifying GSD's files. How GSD's one line is obtained is the owner's decision 7. Until the two halves meet, the session keeps making the call.

The facts were read in the installed runtime on 2026-12-31 by five readers, each with the lines quoted: `code-review.md:77-93,441-460`, `plan-phase.md:1221`, `gsd-code-reviewer.md:4`, `ship.md:216-271`, `update.md:415`, and the releases of the GSD project.

</decisions>

## How the design was made

1. The audit. Eleven aspects were read by eleven agents, and each report got a second reading that tried to refute, narrow or confirm every finding. The reports and the second readings are in `audit/` beside this file. A finding the second reading refuted is not carried. One it narrowed is carried in its narrowed form.
2. The brief. Ten decisions fixed the constraints and the shape of every section.
3. The sections. Nine were drafted, one per aspect, with the inventory of GeniusNetwork as an appendix.
4. The readings. Three readers checked the sections against one another, against the brief and for completeness. Every finding they made is settled in the design by A11 to A14.
5. The composition. One document was composed from the sections under those rulings. Sections 1 to 9 hold decisions, contracts and rejected alternatives. Section 10 alone says where each change lands. Sections 11 and 12 hold the owner's decisions and what was not verified.
6. The independent review. The document is 210 KB and one attempt lasts 300 seconds, so the `plan` gate reads it in two scopes, each through the trusted launcher. Each attempt's findings were checked against the source before any was taken into the design. They are recorded in `261231-arc-ARCHITECTURE-REVIEW.md`.
7. The second statement of the owner. After the four attempts the owner directed that the code review call Codex with the model chosen. Five read-only readers traced the command `/gsd-code-review` through the installed GSD runtime, its settings, its update behavior and the releases of its project. The design was changed by A20. No engine has reviewed that change.

## Constraints

- Standard library only, Python 3.9 or newer. No Node and no install step for a consumer.
- The trusted base governs every review. Nothing in the design lets a candidate review itself.
- No new gate, command, script, configuration key or document unless a confirmed defect demands it. Where something existing is redundant, the design removes or merges it.
- Policy stays separate from implementation. A change to a rule text, a skill, the review budget, the evidence contract or what a review must do is a policy change. It lands in its own pull request and the owner approves it.
- Relocation is not change. A move keeps its behavior, its outputs and its exit codes.
- This repository's own evidence gate is not adopted here. The design defines the three steps and adds nothing for them now.
- Nothing unapproved is distributed to a production repository or to the real home folder. No merge and no self-approval.

## Attempts of the review engine

They are recorded in `261231-arc-ARCHITECTURE-REVIEW.md` and `261231-arc-REVIEW.md`, each before its launch.
