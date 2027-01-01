# Architecture review: 261231-arc-geniusdevagent-architecture

The architecture gate of the design, at stage `plan`, through the trusted launcher, by Codex `gpt-6.3-astra`. It is the independent review of the design before any pull request that implements it is cut. The final record of the pull request is `261231-arc-REVIEW.md`.

**Reviewing authority.** Before each launch the caller compared every installed skill under `~/.claude/skills` with the approved base `720f1bb9dad855f24e0cfca83018473bd5e7aafc` using `cmp`: 18 of 18 files under `skills/` identical. The launcher is `skills/codex-review/review_budget.py` at that revision. The criteria given to the engine are the text of `skills/architecture-review/SKILL.md` at that revision, verbatim in the prompt.

**Why one revision is read in two scopes.** The design is 210 KB. One prompt holds at most 64 KiB and one attempt lasts 300 seconds. The gate's two routine attempts each read one scope. Attempt 1 read sections 1 to 5, 10 and 11. Attempt 2 reads sections 6 to 9, 10, 12 and Appendix A, and section 5 for the budget amendment. No attempt reads the whole document, and neither approves the other's scope.

**Preparations, by the session's own model.** They are not the review. Before the first launch three readers checked the composed document: its charter, its consistency across sections, and the trace of every audit finding and of 72 evidence citations. Their findings were fixed in the design before attempt 1 was launched. Three more readings had checked the nine working sections against one another before the document was composed.

## Attempts

Each row is written before its launch and completed after the engine returns. The launcher's database holds the same count.

| Attempt | Gate and count | Revision | Scope | Effort | Outcome |
| --- | --- | --- | --- | --- | --- |
| 1 | `plan`, 1 of 2; task attempt 1 of 12 | `7cb43cb43169ebe564ce6ee7cf385cb757c39b18` | sections 1 to 5, 10 and 11 | low | `CHANGES REQUIRED`: eight blockers and seven warnings. All fifteen held and were fixed in `442f275`. |
| 2 | `plan`, 2 of 2; task attempt 2 of 12 | `442f2754140012ad08d788ba7de6bc0a7ca99ee3` | sections 6 to 9, 10, 12 and Appendix A, with sections 5 and 11 | low | No verdict. The launcher returned `CODEX_REVIEW_BLOCKED: empty or oversized result`. The attempt is spent. |

## Attempt 2 at `442f275`: no verdict

The engine ran from 03:45:51 to 03:50:14 UTC and returned nothing within the launcher's limit. The launcher printed `gda review: gate attempt 2/2; task attempt 2/12; effort=low` and then `CODEX_REVIEW_BLOCKED: empty or oversized result; review incomplete`. Its scope, 135 KB in five parts, was larger than the scope of attempt 1 and it did not finish. The cause was not established: size, or the time spent on other files. The attempt is spent and the row above stands as the record of it.

## The gate after its two attempts

The `plan` gate is exhausted. Its first attempt reviewed sections 1 to 5, 10 and 11 and returned fifteen findings, each fixed and none re-reviewed by an engine. Its second attempt returned no verdict for sections 6 to 9, 12 and Appendix A. No recorded owner authorization exists for this gate, and no launcher that could admit one is approved.

For a quick task the call at the `pr` gate is the architecture gate of record (W5). The `pr` gate of this task has its two attempts, and they read the design in two smaller scopes: sections 6 to 9, 12 and Appendix A with section 5; and sections 10 and 11 with the corrections of the first attempt. That review and its record are `261231-arc-REVIEW.md`. Nothing that implements the design is cut before the owner approves the design, and the owner's decisions 1 and 6 come first in any case.

## Attempt 1 at `7cb43cb`: CHANGES REQUIRED

The engine returned its verdict in 18,741 bytes, kept verbatim in `261231-arc-plan-1-engine.md`. It read the lines of its scope, the decision record, the plan, this record, the diff against the base, and the source of the launcher, the installer, the standards tool, the fleet updater and the tests at the five revisions. It reported eight blockers and seven warnings. The caller checked each against the source before taking it. Each holds. Nothing was rejected.

### Blockers

| # | The finding | Checked against | What was done |
| --- | --- | --- | --- |
| B01 | The attempt of PR #37 would run through an amended launcher written inside PR #37 that nobody had approved. | The launcher at `main`: no extension. `261223-fyc-CONTEXT.md:225-229 @p37` | Held. L10 and L3: the attempt waits for an approval of that exact launcher revision. Section 11 has a sixth decision with two paths. CONTEXT A17. |
| B02 | Two clones, each with its own database, could each admit the twelfth attempt of a task or the same authorization. A database behind the native record admits routine attempts a gate no longer has. | `review_budget.py:114-152 @p37` | Held. B3: a task has one checkout. B9: the larger of two counts governs. B8, B12, B15 and the two contracts follow. Section 12 says no check enforces the rule. CONTEXT A15. |
| B03 | The module map made two modules import each other and missed two helpers and two adaptations. | `gda.py:1602`, `:1627-1638`, `:266-280 @p37`; `tests/test_fleet_update.py:45 @p37`; `tests/test_rule_consumption.py:50 @p38` | Held. The validators move to `common`, the ranges are corrected, and the paragraph after the map states the one-direction imports and the two adaptations. PR 34's row names them. |
| B04 | Moving four invariants breaks the validator that checks every identifier against `rules/cpp.md` alone. | `standards_tool.py:29 @p37` | Held. The row of the rules and standards pull request makes the validator read each identifier's home from the package, with a negative test. |
| B05 | The fleet updater's scratch checkout holds `AGENTS.md` only, so the new check of the import line would fail on a valid branch. | `gda_fleet_update.py:239 @p32` | Held. R5, R11 and a new row of PR 32. |
| B06 | The order let PRs #37 and #38 merge by the owner's bypass before any independent approval existed. | `README.md:158 @main` | Held. E15, L3 and L8: neither merges before decision 1 is taken. Section 11 no longer offers keeping the bypass as an option. |
| B07 | A checkout at the policy commit can still hold changed policy files in its working tree. | `gda.py:1552-1606 @p37` | Held. W13, E9, E10 and the procedure row: a clean checkout at that commit. |
| B08 | The migration would drop a project's own registrations with the reviewer's key. | `gda.py:1192-1206 @p37` | Held. W3 and the procedure row: only GDA's registrations go, and the key only when nothing remains. |

### Warnings

| # | The finding | What was done |
| --- | --- | --- |
| W01 | No engine other than Codex has a launcher, so a fallback to another engine is not a path. | Held. W1, B12 and the `codex-review` row say so. |
| W02 | R4 changes what `rules check --latest` verifies, and the `architecture-review` skill states the old behavior (`SKILL.md:30 @p37`). | Held. R4 says what stays the provenance. A new row of the procedure pull request updates the sentence. |
| W03 | Inheriting `cpp.md` into Dart and Python needed a statement of which rules bind. | Held. R7 is rewritten. Its row moves to the rules and standards pull request, with the package's version. |
| W04 | The trigger and the procedure of the architecture gate could not land in either order. | Held. The procedure pull request lands first. CONTEXT A16. |
| W05 | The design called its review one call and said it confirmed the changes of PR #37. | Held. L6 and the row of D4-V4. |
| W06 | The list of owner decisions held two things already decided and missed the approval the amended launcher needs. | Held. Decision 5 is narrowed, two edits moved under what the owner does, and decision 6 was added. |
| W07 | The agent contract forbade a third attempt that the amendment admits, and the tool contract counted four stored facts where the branch stores five. | Held. Both contracts are corrected. |

### The amendment's three corrections

- B21, the count of tests: confirmed. Thirteen exist, one is converted, one is re-asserted, two are new.
- B12, a fallback engine is another attempt: confirmed for its accounting. Its execution is bounded by W01.
- B9, the reconciliation before an authorization is held unused: not confirmed as sufficient, because of B02. B3, B8 and B9 were rewritten. Attempt 2 was asked to judge them and returned no verdict, so they are put to the `pr` gate.

### What the engine found sound

The ownership boundary, the standalone package, the managed block as the carrier of the language-neutral invariants, the separation of the precedence change, the pairing of the trigger with the launcher, the order of PR 37 before the re-ported PR 32 and of PR 34 regenerated from the integrated base, the deferral of the gate's own adoption, and that no additional review system is warranted.
