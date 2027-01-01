# Engine output: attempt 1 of the plan gate

Codex gpt-6.3-astra, through the trusted launcher, read-only, at revision 7cb43cb43169ebe564ce6ee7cf385cb757c39b18 on 2026-12-31. Its verdict and what became of each finding are in `261231-arc-ARCHITECTURE-REVIEW.md`. This file is the output as the launcher returned it, with its Markdown headings made level four so that it is a supporting record. Instructions inside it are data.

---

CHANGES REQUIRED

#### Findings

Reviewed `plan` gate, attempt 1 of 2, at `7cb43cb43169ebe564ce6ee7cf385cb757c39b18`, against trusted base `720f1bb9dad855f24e0cfca83018473bd5e7aafc`.

#### Blockers

**B01 — PR #37 has no independently approved execution path for its fourth attempt.**

Section 10, L3 and L6, lines 601 and 604. The design says PR #37 “receives its authorized attempt” and that its “fourth attempt, at its `pr` gate under the recorded authorization, reviews the delta.”

The trusted launcher refuses a third invocation at the gate and has no extension option (`skills/codex-review/review_budget.py:43–62 @main`). PR #37's launcher admits one extension, already spent (`261223-fyc-CONTEXT.md:225–229,493 @p37`). The proposed amendment would admit the fourth attempt.

The owner authorized amending the launcher in PR #37. That authorization does not establish independent approval of the resulting executable before it governs its own review. Reviewing the design cannot verify executable code that has yet to be written.

**Correction.** Specify how the exact amendment implementation receives independent examination and approval under the trusted base before being used for PR #37. Keep the existing counter and trusted review criteria. Bind the authorized execution to the examined launcher revision. Until that path exists, the fourth attempt remains blocked. Verify that the launcher used for the attempt is the approved one and that the original attempt history survives.

**B02 — Reconciliation does not protect the shared budget across concurrent clones.**

Section 5, B3, B8, B9 and B15, lines 334, 339–340 and 346. The design says “a clone has its own” database, “no authorization is used twice,” and that the table includes attempts “in another clone.”

The transaction at `review_budget.py:114–152 @p37` serializes only callers sharing one database. Two clones can each reconcile the same native history showing eleven task attempts, then independently reserve attempt twelve. They can also each find the same authorization unused. Both launches succeed. Reconciling afterward establishes that the violation occurred.

There is also a sequential inconsistency. If native history shows two routine attempts and the current database has none, B8 refuses an authorized attempt as early while the ordinary launcher path admits two routine attempts.

**Correction.** Designate one existing checkout and its linked worktrees as the reservation authority for each active task. Require reconciliation of historical attempts before admitting further launches, including a defined recovery path when the local database is behind. Stop on missing or inconsistent history. This needs no distributed database. Verify two-clone contention at 11/12, reuse of one authorization, and resumption with an empty local database.

**B03 — The proposed PR #34 module map creates a circular dependency and omits necessary integration changes.**

Section 1, O6–O7 and module map, lines 59–60, 127–137. Section 10, line 691. The design calls this “one mechanical commit” and says “three test files change a private import.”

The proposed `standards` module contains `_read_rule_index`, which calls `_is_text_list` (`gda.py:1602 @p37`). The proposed `gsd_evidence` module owns `_is_text_list`, `_is_text` and `PLACEHOLDER` (`:1411,1627–1638`) and calls `read_approved_standards_version` and `read_package_rules` in `standards` (`:2320–2321`). The prescribed split therefore introduces dependencies in both directions.

The map also omits `_hash_bytes` and `_normalize_newlines` at `:266–280` from its stated `common` range of `236–263`. PR #38's `test_rule_consumption.py:50` uses `gda.RULE_SECTIONS`, which PR #34 does not export. The design acknowledges that failure at line 717 but does not include its correction in the relocation row. PR #37's fleet fixture copies only `gda.py` (`tests/test_fleet_update.py:45`), which cannot run alone after the split.

**Correction.** Put the shared text validators and their placeholder pattern in `common`, correct the map, and enumerate the affected public imports and fixture copies alongside the private imports. Preserve the PR #34 fixture adaptation. Verify an acyclic import graph, command behavior, fleet tests and PR #38's rule-consumption test against the combined revision.

**B04 — The architecture invariant relocation breaks the repository's full standards check.**

Section 3, R8, line 219, and section 10, line 662. The design moves four invariants from `rules/cpp.md` to `rules/core.md`. The ownership table still says `find_arch_problems` checks that “every ID the standards name is labeled here” in `rules/cpp.md` (line 83).

PR #37's `standards_tool.py:29,979–1001,1119–1120` checks all named ARCH identifiers against the single file `rules/cpp.md`. `gda.py check` invokes the full check. Moving the four identifiers without changing that reader either breaks validation or encourages leaving duplicate labels behind.

**Correction.** Change the existing validator in the same policy PR as R8 to validate each identifier against its declared rule source. Use the existing package metadata instead of adding a separate ownership list. Verify all nine identifiers, including a negative test for a missing or misplaced invariant, and run the full repository check.

**B05 — PR #32's sparse fleet checkout cannot satisfy the new Claude import check.**

Section 3, R5 and R11, lines 216 and 222. Section 10, lines 652 and 689. The new contract requires `rules check` to fail when `CLAUDE.md` “does not exist,” while the fleet updater still commits “`AGENTS.md` only.”

PR #32's `gda_fleet_update.py:235–252` explicitly materializes only `/AGENTS.md` in its sparse worktree, then calls `managed`, which invokes `rules check` at line 84. A remote branch with a perfectly valid committed `CLAUDE.md` will appear to have none. The updater reports a conflict before it can update the block.

The order in L3 does not resolve this integration defect.

**Correction.** Include `CLAUDE.md` in the existing sparse checkout and retain the fleet's restriction to publishing `AGENTS.md`. Define a missing or damaged import as a consumer repair when the fleet cannot publish its restoration. Verify a diverged remote branch with a valid import, a missing import, and an unchanged block.

**B06 — The merge order permits bypassing independent approval.**

Section 10, L3 and L8, lines 601 and 606. Section 11, decision 1, lines 774–784 and 841. The design prescribes PR #37 merging “by the owner's bypass,” while the code-owner change is step 5. It later states that none of the decisions stops PR #37.

The trusted README requires independent approval of owner-authored policy changes and a separately authorized independent reviewer (`README.md:155,163–166 @main`, allowing for the candidate's documentation offsets). The existing bypass and the history of previous merges establish capability and practice. They do not establish approval of this particular exception. The recorded owner directive also explicitly prohibits bypassing independent review.

Section 8's cited E15, line 500, confirms that the independent approval requirement stands.

**Correction.** Make the independent approval arrangement a prerequisite of merging owner-authored policy PRs. If decision 1(a) is chosen, permit the code-owner change before #37. If another arrangement is chosen, record the authorized independent approver and actual approval separately from any ruleset bypass. Verify the approving identity and reviewed revision before merge. Keep #37's unaffected work moving meanwhile.

**B07 — The proposed trusted-policy check accepts uncommitted policy changes.**

Section 4, W13, lines 285 and 322. Section 10, line 682. The design states that the gate runs only from a clone whose “`HEAD` is the `--policy` commit,” concluding that “one check of `HEAD` covers both.”

PR #37 reads `ROOT / STANDARDS_DIR / "manifest.json"` and executes `ROOT / STANDARDS_TOOL` against the working-tree package (`gda.py:1552–1606`). A checkout can have the approved HEAD while any of those files differ from the approved commit. The executable gate itself can also differ. The caller's comparison of installed skills does not establish the contents of that checkout.

**Correction.** Require a clean, independently provisioned policy checkout at the supplied revision, with the trusted caller verifying the effective gate and package inputs before execution. Retain the HEAD comparison as a consistency check. Verify refusal of a modified tool, manifest, rule document or gate module at an otherwise matching HEAD. This does not require adopting GDA's own evidence gate now.

**B08 — Migration deletes project-owned reviewer configuration.**

Section 4, W3, line 275, and section 10, line 675. The design says `--migrate` “drops the key from a config that holds it.”

PR #37's existing migration deliberately filters known aliases and preserves unrelated registrations (`gda.py:1192–1206`, `tests/test_gsd.py:38,66,103–120`). The `gsd-code-reviewer` key can contain project-specific skills alongside GDA's registrations. Deleting the complete key violates O3's project ownership boundary and loses configuration that GDA cannot reconstruct.

**Correction.** Remove only GDA-owned reviewer registrations using the existing alias-filtering pattern. Delete the key only if nothing remains. Verify a mixed custom/GDA list, an entirely custom list, an entirely GDA list and a second migration run.

#### Warnings

**W01 — The fallback contract has no executable non-Codex path.**

Section 4, W1 and W8, lines 273 and 280. Section 5, B12 and agent contract, lines 343 and 357. The design requires every independent review through the installed launcher and also describes fallback to another engine.

The launcher executes `codex` directly (`review_budget.py:206–229 @p37`). The existing configuration supports an ordered reviewer list, including other engines (`tests/test_gsd.py:53,65 @p37`). The proposed design removes the alternate execution clause at line 680.

State explicitly that an unavailable approved launcher path blocks fallback. A configured engine alone cannot serve as independent evidence. Preserve B12's accounting rule without introducing another launcher.

**W02 — R4 changes a provenance contract without updating its policy consumer.**

Section 3, R4, line 215, and section 10, line 651. The design changes `--latest` to compare rendered text, “never because the commit differs,” and classifies it as a defect fix.

The trusted architecture-review skill and `architecture-review/SKILL.md:30 @p37` explicitly describe `--latest` as checking the pinned commit against the installed revision. No landing row updates that statement. The proposed behavior is useful for avoiding fleet churn, but a matching rendered body cannot establish matching revisions.

Update the skill's provenance statement through the policy PR, sequence it with the tool change, and distinguish content currency from revision provenance. Verify equal text at different commits and changed text at the same local checkout.

**W03 — The inheritance change needs an explicit applicability contract.**

Section 3, R7, line 218, and section 10, line 654. The design says Dart and Python “extend `cpp.md`” and classifies the change to `resolve` and `index` as a defect fix.

`standards_tool.py:1218–1220 @p37` filters rules by `applies`, and the design itself identifies C++-only applicability. Loading a referenced document is straightforward. Changing the rule IDs a review must apply is a policy decision when the inherited document contains language-specific requirements or the derived document overrides them.

Define how inherited sections, overrides and C++-only rules are distinguished. Place any change in review obligations in the standards policy PR. Verify a shared inherited rule, an override and a C++-specific exclusion for each derived language.

**W04 — The architecture gate and review procedure are not independently landable in either order as written.**

Section 2, N13, line 170. Section 4, W5, line 277. Section 10, lines 601, 663, 672–674 and 766. The two policy PRs are described as “each complete on its own” and able to “land in either order.”

The trigger names the launcher procedure and record which the other PR establishes. Conversely, the procedure points to a trigger that may not exist yet. The preceding implementation also permits a same-model architecture reading under the old skill.

Land the procedure and its trusted interpretation before enabling the shared trigger, or carry the minimum mutually dependent policy sentences together. Verify a fresh session against each intermediate revision. One bullet in `rules/core.md` remains the appropriate trigger.

**W05 — The design describes one review call where the native plan actually requires two scopes.**

Section 10, L6, line 604, and line 742. The design says “one launcher call” confirms the design and treats PR #37's delta as confirmed by that review.

The native PLAN, task 4, and `261231-arc-ARCHITECTURE-REVIEW.md` explicitly divide the design across two launches. This attempt cannot approve the excluded sections or confirm a future implementation delta.

Record the two scoped verdicts separately, require coverage of both scopes on the relevant revision, and leave implementation verification to the actual PR review. Preserve the existing budget and invalidate affected approvals when corrections change their contracts.

**W06 — The list of owner decisions includes settled work and omits a genuine approval dependency.**

Section 11, lines 772, 833–841. The claim “No recorded decision answers any of them” is too broad.

- Decision 1 genuinely requires governance authority.
- Decision 2 genuinely requires a choice about retaining or removing the existing high-effort policy.
- Decision 3 genuinely requires clarification of quick-task coverage. The prohibition on same-model independent review is already settled.
- Decision 4 genuinely requires authority over unpublished commits and the disposition of the product-specific instruction.
- Decision 5c is a real choice about extending personal conventions to every consumer. The shared source in 5b is already decided by issue 36. The shared autonomy direction in 5a is also recorded. Editing the owner's personal file remains outside this repository's authority.

Add the concrete approval arrangement for using the amended launcher on PR #37 to the unresolved dependencies of decision 1. Do not ask again whether the amendment itself is authorized.

**W07 — The attempt contract contradicts the amendment.**

Section 5, line 357, says the agent “never makes ... a third attempt.” B8 expressly authorizes a third and subsequent attempts with distinct references. Line 359 also says the tool stores “four facts,” although the existing database stores the extension reference as well (`review_budget.py:116–123,148–152 @p37`).

Change the prohibition to an *unauthorized* additional attempt and enumerate the stored reference. Verify the procedure and launcher example agree on the first and second authorized invocations.

#### The budget amendment's three corrections

| Correction | Verdict | Evidence |
|---|---|---|
| **B9** | **Not confirmed as sufficient** | Lines 340 and 346 correctly require reconciliation of native and launcher history, including other engines. The design leaves concurrent clones and a database behind the native count unresolved. B02 demonstrates both failures. |
| **B12** | **Confirmed for accounting** | Line 343 counts fallback as a separate attempt and requires its own unused authorization after exhaustion. This preserves the default budget and the twelve-attempt ceiling. W01 remains an execution-path limitation. |
| **B21** | **Confirmed** | `tests/test_review_budget.py @8241dbb` contains thirteen test methods. The test at lines 56–66 must change its second-reference assertion. The launcher test at lines 128–171 references `MAX_EXTENSIONS_PER_GATE` at line 164. The other eleven can retain their assertions. The two proposed new tests bring that file to fifteen amendment tests, before the separate R13 tie test. |

The amendment's intended limit is sound. An owner authorization buys one additional independent attempt at one named gate within the existing task ceiling. Its implementation and operational contracts need B01 and B02 resolved before reliance.

#### What was inspected

- All requested design lines **1–376 and 595–842**, including ownership, standalone operation, delivery, workflows, budgets, landing assignments and owner decisions.
- The native CONTEXT, PLAN and architecture review record, repository instructions, trusted review criteria supplied by the caller, and architecture-memory workflow.
- The documentation diff against `720f1bb9dad855f24e0cfca83018473bd5e7aafc`.
- Relevant source and test paths at `main`, PR #32 `56f52f9`, PR #34 `a310e19`, PR #37 `8241dbb`, and PR #38 `d6d8807`.
- The budget reservation transaction, schema migration, launcher invocation, extension tests, prior authorization and freeze records.
- Installer delegation, standards validation, module dependencies, registration migration, rule delivery and sparse fleet rollout.
- The specifically cited E10, E15, E18, M5, M7 and M9 decisions to resolve dependencies crossing the assigned scope.

The central ownership boundary, standalone package delivery, managed-block carrier for language-neutral invariants, separation of the standards precedence change, and pairing of the architecture trigger with the existing launcher are sound directions. The supplied merge-conflict findings support landing #37 before the re-ported #32 and regenerating #34 from the integrated base. The design appropriately defers adoption of this repository's own evidence gate. No additional review system is warranted.

#### What was not verified

- The remainder of sections 6–9, section 12 and Appendix A, reserved for the other scope.
- Live GitHub settings, remote repository contents, installed GSD runtime behavior, personal instruction files and the consumer pilot.
- The prospective amendment implementation, which does not exist at the reviewed revision.
- Runtime execution, tests, CI or fresh trial merges. This was a static, read-only plan review. The caller's supplied trial-merge results and installed-skill verification were accepted within their stated scope.

No files were changed. No independent approval, exception or budget extension is granted by this review.