---
phase: quick-261231-arc-geniusdevagent-architecture
plan: 01
subsystem: architecture
tags: [design, ownership, rules, standards, review, budget, evidence, adoption, pull-request-order]
---

# Quick Task 261231-arc-geniusdevagent-architecture: Summary

**Status:** complete, apart from the independent review at the `pr` gate, which is in `261231-arc-REVIEW.md`. **Branch:** `architecture/geniusdevagent-design`, over `main` at `720f1bb`.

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

The owner's message directs that decisions already covered by an authorization not be stopped for. Each is recorded with its reasoning in the context, as A1 to A18. In one line each:

- **A1** one design document. **A2** `gda.py` is the command line and one module per job sits under `gdalib/`. **A3** rules reach a project as a managed block and an import line. **A4** GeniusDevAgent is the authority of the standards. **A5** every independent review runs on the external engine. **A6** the budget amendment is fixed input.
- **A7** the order of the pull requests. **A8** GeniusNetwork becomes a consumer. **A9** PR #37 takes the amendment and corrections of its own making only. **A10** one home for an owner decision, one for the count.
- **A11** how the nine working sections were reconciled. **A12** two policy pull requests follow PR #37, and one of tool corrections. **A13** the list of policy files. **A14** the merge commit.
- **A15** one checkout launches the attempts of a task, and its database is made whole first. **A16** the review procedure lands before the rules and standards. **A17** an amended launcher is approved before it is used. **A18** no path merges a change whose gate is not approved. The last four come from the independent reviews.

## Verification

Verified results:

| Check | Result |
| --- | --- |
| `python -m unittest discover -s tests`, Python 3.9.6 | 142 tests, OK, exit 0 |
| The same, Python 3.14.7 | 142 tests, OK, exit 0 |
| `python3 gda.py check` | exit 0 |
| Trial merges of the branch with PR #37 (`8241dbb`), PR #38 (`d6d8807`) and PR #32 (`56f52f9`), by `git merge-tree` in a temporary object directory | all three clean, at `7cb43cb` and again at `4f56692` after the last edit to the README |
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
- Attempt 2 is recorded in `261231-arc-REVIEW.md`, with what each attempt read and returned.

Three attempts of the engine have now returned a verdict on one scope each, and every finding is fixed at its source. No attempt has yet approved a corrected text.

## Preparations, by the session's own model

They are not the review. Three readings checked the nine working sections against one another, and three checked the composed document: its charter, its consistency and its trace. Their findings, two blockers and twenty warnings among them, were fixed before the first launch. Seventy-two evidence citations were opened at their revisions; none failed.

Owner-approved exceptions: none.

## What stays open

Genuine blockers, each with what depends on it:

- **The independent review is not complete.** The `plan` gate is exhausted and its second attempt returned nothing. At the `pr` gate one attempt remains after the first returned seventeen findings, all fixed. No engine has yet approved a corrected text. The final record says what the last attempt covered and returned. Nothing that implements the design is cut before the design is approved.
- **The owner's decisions.** Six are in section 11 of the design. Decision 1 comes before the merge of PRs #37 and #38. Decision 6 comes before the authorized attempt of PR #37. Until then PR #37's gate stays exhausted and its amendment stays unimplemented.
- **The budget amendment.** Two of its three unconfirmed corrections are confirmed by an engine: B12 and B21. The third, B9, was not sufficient as written, and neither was a first correction of it. B3, B8, B9 and B15 are rewritten a second time and await the last attempt of the `pr` gate.

## Issues encountered

- The second attempt of the `plan` gate returned nothing within the limit. Its scope was 135 KB. The two attempts of the `pr` gate read smaller scopes.
- The first attempt of the `pr` gate found that a rule written after the `plan` gate, the larger of two counts, still let two callers take the one attempt left. The rule is now that the database is made whole before it is used.
- A trial merge found that a note placed beside a line PR #37 changes would conflict. The note was moved under the title before the first commit.
- A reader found that a README sentence on `install --force` was too narrow. It names the state file now.
- The working sections had placed one change in two pull requests under two names, the registration of the code reviewer. It lands whole in the review procedure pull request.
