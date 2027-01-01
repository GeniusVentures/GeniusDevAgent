---
phase: quick-261231-arc-geniusdevagent-architecture
review_gate: pr
status: in progress
---

# Quick Task 261231-arc-geniusdevagent-architecture: Code Review Report

**Status:** in progress. The second attempt of the gate has not returned. This record is not a result until its frontmatter carries a verdict.

**Files in the change:** `docs/superpowers/specs/2026-11-26-geniusdevagent-design.md`, `README.md`, `docs/brief.md`, `docs/rules-differences.md`, `docs/tool-checks.md`, `docs/tool-paths.md`, `docs/superpowers/plans/2026-11-26-geniusdevagent-plan.md`, and the records of this task with the audit. No source file changed.

Review engine: Codex `gpt-6.3-astra` (codex-cli 0.177.3), reasoning effort `low`. It was invoked through the installed launcher, which is the base version, in a read-only sandbox, from the root of the worktree that holds the branch. Before each launch the caller compared the 18 installed files under `skills/` with `720f1bb9dad855f24e0cfca83018473bd5e7aafc` using `cmp`: all identical. The criteria given to the engine were the text of `architecture-review/SKILL.md` at that revision.

The calling reviewer does not review the design itself. It checked each finding of the engine against the source, kept those that hold, and wrote this record.

## Invocation evidence

One attempt lasts 300 seconds and the design is 226 KB, so no attempt read the whole document. Each row is written before its launch and completed after the engine returns. The launcher's database holds the same count.

| Attempt | Gate and count | Revision | Scope | Effort | Verdict |
| --- | --- | --- | --- | --- | --- |
| 1 | `pr`, 1 of 2; task attempt 3 of 12 | `1dc172d82bddd66fb2f2f7e60b4576d990e1661d` | sections 5 to 9, 12 and Appendix A | low | `CHANGES REQUIRED`: eight blockers, six warnings, three information items. All seventeen held and were fixed in `4f56692`. |
| 2 | `pr`, 2 of 2; task attempt 4 of 12 | the revision this record is committed in | every correction made after the three attempts, and sections 10 and 11 | low | launched 2026-12-31; the outcome is written below |

The two attempts of the `plan` gate are in `261231-arc-ARCHITECTURE-REVIEW.md`: the first, at `7cb43cb`, on sections 1 to 5, 10 and 11, returned fifteen findings, all fixed in `442f275`; the second, at `442f275`, returned no verdict and is spent.

The engine's outputs are kept as supporting records: `261231-arc-plan-1-engine.md` and `261231-arc-pr-1-engine.md`. Each is the output as the launcher returned it.

## Attempt 1 of the `pr` gate at `1dc172d`: CHANGES REQUIRED

The engine returned 30,516 bytes in 197 seconds. It read lines 1 to 49, 328 to 596 and 866 to 1024, the records of the task, the trusted criteria, and the source of the launcher, the evidence gate, the installer, the standards tool and the fleet updater. The caller checked each finding against the source. Each holds. Nothing was rejected.

### Blockers

| # | The finding | Checked against | What was done |
| --- | --- | --- | --- |
| B01 | A comparison of two totals still admits a thirteenth attempt: two worktrees that each find one attempt left can both take it, and a total loses a reservation whose caller died. | `review_budget.py:114-152 @p37` | Held. B3: the database of the task's checkout is made whole, row by row, before it is used. B9 and B15 follow. The agent contract and section 12 say so. CONTEXT A15. |
| B02 | An authorization had no stable identity: two wordings of one decision both passed the database, and a move of the task did not carry the references spent. | B8 of the design | Held. B6: the reference is one fixed line, the path of the decision record and the date of its entry. B8: a reference stored elsewhere is not seen. B3: a move carries the database file. |
| B03 | A workflow on `pull_request_target` runs in the context of the default branch, so it could not supply a status bound to the candidate's head. | The documentation of GitHub, as the engine cited it. Not tested. | Held. E9 states the context and the `GITHUB_SHA`. E12: the result is a commit status on the head it reviewed, with `statuses: write`. E13: the pilot shows that the ruleset consumes it. Section 12. |
| B04 | An old merge-base kept granting a reviewer or an exception that the target had withdrawn. | `gda.py:736-760 @main`; `gda.py:2307-2322 @p37` | Held. E2, E11 and E19: the check compares the two authority files of the project at the base and at the target's tip. |
| B05 | Completion was allowed with a required check that never ran and no approved exception. | `gda.py:1902-1917 @p37` | Held. C1 and C11: a required check that cannot run blocks completion until an exception is approved. The row of REV-008. |
| B06 | An approval was bound to a file that exists at the base, not to a decision: a candidate could add its own approval to an existing record. | `gda.py:1695-1729 @p37` | Held. C12 and its row: the base version of the artifact and the quoted words. |
| B07 | The ruleset's bypass was kept as a route out of an exhausted gate, which the trusted base disables. | `skills/codex-review/SKILL.md:52 @main` | Held. B10, E18 and C9: the owner has two acts at exhaustion and no other path merges. CONTEXT A18. |
| B08 | The rollback in the README removed skills of the project's own and lost the `--gsm` choice. | `gda.py:652-654`, `:673-678`, `:336-356 @main` | Held. M6 and the "Rolling back" section of the README, which is in this pull request. |

### Warnings

| # | The finding | What was done |
| --- | --- | --- |
| W01 | Sections 6 stated as fact that registered skill bodies enter every agent's context, which section 12 lists as not verified. | Held. T1 and T2 separate what is delivered, what is delivered by the runtime, and what is loaded on demand. The sixth of the ten lines. T5 fails on an empty output. |
| W02 | An equal hash made `rules update` write nothing, so a lost import line was never restored. | Held. R4, its contracts row and the adoption table: no block is rewritten, the import line is still repaired. |
| W03 | M5 said three keys are filled when invalid, where two are filled only when missing, and the migration applied `--migrate` to every project, which resets a chosen depth. | Held. `gda.py:664-672 @main`. M5, the migration list and the adoption table. |
| W04 | The record had two writers, and the status after an adverse verdict was ambiguous. | Held. The launcher writes no record. C9 and B20: the status of the last verdict stays, whatever the owner accepts later. |
| W05 | The inventory of the submodules named no revision. | Held. A.2 names the checked-out commit, the recorded pointer and the blob of each file. A.5 and section 12. |
| W06 | Section 12 held three statements that the records had already answered. | Held. Three bullets corrected. B13 says its facts were read in GSD's text and not observed. |

### Information

- I01: `update` passes the remembered `--gsm` choice and returns the child's exit code. Taken into M2 and its row.
- I02: The isolation of the package is sound, and the policy revision of a consumer comes from its own trusted state. E10 says so; no change.
- I03: Filing a defect cannot stand in for resolving an acceptance failure. Taken into C7.

### The budget amendment

| Decision | The engine | What was done |
| --- | --- | --- |
| B3 | Not confirmed | Rewritten: one checkout, and its database made whole before use |
| B8 | Not confirmed in full | Rewritten with B3 |
| B9 | Not confirmed | Rewritten: the table and the database are read together, row by row |
| B12 | Confirmed | No change |
| B15 | Not confirmed in full | Rewritten: one row per attempt, matched to its database row |
| B21 | Confirmed | No change |

The engine's own summary of the smallest sound design: one checkout, one existing counter, one native review record and one canonical reference per authorization; designation, a reconciliation of distinct attempts before further reservations, serialized spending and a fail-closed transfer; no free-text approval parser and no distributed service. The design now states each of these.
