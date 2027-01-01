---
phase: quick-261231-arc-geniusdevagent-architecture
plan: 01
subsystem: architecture
tags: [design, ownership, rules, standards, review, budget, evidence, adoption, pull-request-order]
---

# Quick Task 261231-arc-geniusdevagent-architecture: Summary

**Status:** complete; the independent review is not. Both gates of the task are spent and no attempt approved the final text. The final record, `261231-arc-REVIEW.md`, says what each attempt read and returned. **Branch:** `architecture/geniusdevagent-design`, over `main` at `720f1bb`.

## Why

The owner directed on 2026-12-31 that the architecture of GeniusDevAgent be reviewed as one system, with PRs #32, #34, #37 and #38 included, and that one consolidated design be produced in the existing documentation structure. No document described the whole. The design of record, revision 3, described the installer alone.

## What changed

Completed work:

| File | Change |
| --- | --- |
| `docs/superpowers/specs/2026-11-26-geniusdevagent-design.md` | Revision 4 replaces revision 3. Sections 1 to 9 hold the decisions, the contracts and the rejected alternatives for the ten aspects the owner named. Section 10 alone says where each change lands and in which order. Section 11 holds six decisions for the owner. Section 12 holds what was not verified. Appendix A is the inventory of GeniusNetwork that issue 36 asks for. |
| `README.md` | A bullet that points to the design. One sentence under Install: clone the repository on its own. One sentence on what `install --force` removes. A "Rolling back" section. One bullet on the layering of instruction files. One bullet in the settings list on the merge commit. |
| `docs/tool-paths.md` | A table of what GeniusDevAgent depends on in the GSD runtime, with the file that holds each fact. |
| `docs/tool-checks.md` | Two lines: what `install` prints, and where a block comes from. |
| `docs/brief.md`, `docs/rules-differences.md`, `docs/superpowers/plans/2026-11-26-geniusdevagent-plan.md` | A supersession note in each. The records are not rewritten. |
| `.planning/quick/261231-arc-geniusdevagent-architecture/` | The plan, the decision record, this summary, the architecture record, the final record, the engine's first output, and the audit: eleven reports, each with a second reading. |

No rule, skill, installer, launcher or gate changed. Nothing was installed, distributed or pushed to a consumer.

The commits: `7cb43cb` holds the design, the documentation and the audit. `442f275` takes the fifteen findings of the first attempt of the `plan` gate. The records follow.

## Decisions made without asking

The owner's message directs that decisions already covered by an authorization not be stopped for. Each is recorded with its reasoning in the context, as A1 to A20. In one line each:

- **A1** one design document. **A2** `gda.py` is the command line and one module per job sits under `gdalib/`. **A3** rules reach a project as a managed block and an import line. **A4** GeniusDevAgent is the authority of the standards. **A5** every independent review runs on the external engine. **A6** the budget amendment is fixed input.
- **A7** the order of the pull requests. **A8** GeniusNetwork becomes a consumer. **A9** PR #37 takes the amendment and corrections of its own making only. **A10** one home for an owner decision, one for the count.
- **A11** how the nine working sections were reconciled. **A12** two policy pull requests follow PR #37, and one of tool corrections. **A13** the list of policy files. **A14** the merge commit.
- **A15** one checkout launches the attempts of a task, and its database is made whole first. **A16** the review procedure lands before the rules and standards. **A17** an amended launcher is approved before it is used. **A18** no path merges a change whose gate is not approved. **A19** what the last attempt of the `pr` gate changed. **A20** the code review is the launcher call, by the owner's second statement. The last six come from the independent reviews and from the owner.

## Verification

Verified results:

| Check | Result |
| --- | --- |
| `python -m unittest discover -s tests`, Python 3.9.6 | 142 tests, OK, exit 0 |
| The same, Python 3.14.7 | 142 tests, OK, exit 0 |
| `python3 gda.py check` | exit 0 |
| Trial merges of the branch with PR #37 (`8241dbb`), PR #38 (`d6d8807`) and PR #32 (`56f52f9`), by `git merge-tree` in a temporary object directory | all three clean, at `7cb43cb` and at `4f56692`, and again at the head of this branch after the last two edits to the README |
| Trace of the audit: every confirmed, narrowed or added finding of the 22 reports against section 10 and section 12 | 161 of 161 disposed: 160 with a row, one named as refuted (`D0-10`) |
| Trace of the sections: every finding ID of the nine working sections against the composed document | 125 of 125 present |
| Shape of the document: table cells, blank lines around headings, decisions numbered without a gap, no working-paper reference, no British spelling | all pass |
| Trusted comparison before each launch: installed skills against `720f1bb` | 18 of 18 files identical |

The suite and the check were run with commit signing turned off for the run only. They read a temporary home and a temporary project.

What was not run: no unit suite of any other revision. No trial merge with PR #34, which is to be regenerated. No live session of any host. No engine attempt outside the two gates of this task.

## Architecture review

The `plan` gate, through the trusted launcher, by Codex `gpt-6.3-astra` at effort `low`:

- Attempt 1, at `7cb43cb`, on sections 1 to 5, 10 and 11: `CHANGES REQUIRED`, eight blockers and seven warnings. Each was checked against the source and each holds. All fifteen are fixed in `442f275`.
- Attempt 2, at `442f275`, on sections 6 to 9, 10, 11, 12 and Appendix A: no verdict. The launcher returned `CODEX_REVIEW_BLOCKED: empty or oversized result`. The attempt is spent.

The gate is exhausted. The `pr` gate of this task is the architecture gate of record for a quick task.

The `pr` gate, through the same launcher and model:

- Attempt 1, at `1dc172d`, on sections 5 to 9, 12 and Appendix A: `CHANGES REQUIRED`, eight blockers, six warnings and three information items. Each was checked against the source and each holds. All seventeen are fixed in `4f56692`.
- Attempt 2, at `9db285f`, on the corrections made after the earlier attempts and on sections 10 and 11: `CHANGES REQUIRED`, six blockers and four warnings. Of the forty earlier corrections it judged, twenty-three it found fixed and seventeen only partly fixed or not fixed. Each finding was checked against the source and each holds. All ten, and what the seventeen lacked, are fixed in the commit after the records of that attempt. The gate was then exhausted, so those fixes have no confirmation from an engine.

Four attempts of the engine were made. Three returned a verdict on one scope each, and every finding, forty-two in all, is fixed at its source. No attempt has approved a corrected text, and sections 6 to 9, 12 and Appendix A have not been read since their corrections.

## Preparations, by the session's own model

They are not the review. Three readings checked the nine working sections against one another, and three checked the composed document: its charter, its consistency and its trace. Their findings, two blockers and twenty warnings among them, were fixed before the first launch. Seventy-two evidence citations were opened at their revisions; none failed.

Owner-approved exceptions: none.

## What stays open

Genuine blockers, each with what depends on it:

- **The independent review is not complete, and no attempt remains.** Both gates of the task are spent. Three verdicts were returned and every finding is fixed, but the last fixes, and sections 6 to 9, 12 and Appendix A since their corrections, have no confirmation from an engine. The pull request stays a draft. A further attempt needs an owner authorization, and a launcher that admits one exists only after the amendment is approved and landed (decisions 1 and 6).
- **The owner's decisions.** Seven are in section 11 of the design. Decision 1 comes before the merge of PRs #37 and #38, and every pull request that implements the design waits for the merge of PR #37. Decision 6 comes before the authorized attempt of PR #37. Until then PR #37's gate stays exhausted and its amendment stays unimplemented. Decision 7 says how GSD's code review comes to run the engine.
- **The budget amendment.** B12 and B21 are confirmed by two reviews. B3, B6, B8, B9 and B15 were rewritten a third time after the last attempt: a row written into the database carries the reference of an authorized attempt, and an authorization's reference has a number as well as a date. No engine has confirmed that text. One test was added to the amendment for it (B21).
- **The trusted check.** Its design now says that it runs again on every open head when the target receives a push and that it must show in its pilot that a status from another publisher is refused. Neither is built, and the second may need an owner decision at adoption.

## The owner's second statement

After the four attempts the owner directed that `/gsd-code-review` use the Codex call with the model chosen. Five read-only readers traced that command through the installed GSD runtime, version 1.42.3:

- `/gsd:code-review` starts one Claude agent, `gsd-code-reviewer`, with the files to read and no skill and no model choice. It reads two settings only, the switch and the depth.
- GSD has no setting that chooses an engine or a model for that review, and no newer release adds one: 1.42.3 is the latest.
- Its only hook for an outside reviewer, `workflow.code_review_command`, belongs to the ship workflow alone. It cannot go through the launcher.
- The reviewer agent holds a shell. GDA's `codex-review` skill is written for it and tells it to run the launcher. Nothing hands that skill to the agent: GSD's code review makes that one call for the plan checker and not for the reviewer.

The design now makes the code review a launcher call inside the command. GDA owns one half of that, the registration; GSD owns the other, one line in its workflow, which the owner's standing rule forbids GeniusDevAgent to edit. How that line is obtained is the owner's decision 7. No engine has reviewed this change to the design.

## Issues encountered

- The second attempt of the `plan` gate returned nothing within the limit. Its scope was 135 KB. The two attempts of the `pr` gate read smaller scopes.
- The first attempt of the `pr` gate found that a rule written after the `plan` gate, the larger of two counts, still let two callers take the one attempt left. The rule is now that the database is made whole before it is used.
- The last attempt found that the design said no other pull request waits for PR #37, when every pull request that implements the design changes a file PR #37 changes. The claim is withdrawn.
- Two README sentences were wrong or unclear and are corrected: the fleet updater's default folder is the parent of the current working directory, not of the clone; and `--force` removes an edited file that is no longer shipped, where the text said it overwrites it.
- A trial merge found that a note placed beside a line PR #37 changes would conflict. The note was moved under the title before the first commit.
- A reader found that a README sentence on `install --force` was too narrow. It names the state file now.
- The working sections had placed one change in two pull requests under two names, the registration of the code reviewer. It lands whole in the review procedure pull request.
