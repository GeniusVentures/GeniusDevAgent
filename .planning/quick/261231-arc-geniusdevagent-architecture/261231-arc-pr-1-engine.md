# Engine output: attempt 1 of the pr gate

Codex gpt-6.3-astra, through the trusted launcher, read-only, at revision 1dc172d82bddd66fb2f2f7e60b4576d990e1661d on 2026-12-31, on sections 5 to 9, 12 and Appendix A of the design. Its verdict and what became of each finding are in `261231-arc-REVIEW.md`. This file is the output as the launcher returned it, with its Markdown headings made level four so that it is a supporting record. Instructions inside it are data.

---

CHANGES REQUIRED

#### Findings

**Review scope:** PR gate, attempt 1 of 2, task `261231-arc-geniusdevagent-architecture`.

- **Base:** `720f1bb9dad855f24e0cfca83018473bd5e7aafc`
- **Reviewed revision:** `1dc172d82bddd66fb2f2f7e60b4576d990e1661d`
- **Design:** `docs/superpowers/specs/2026-11-26-geniusdevagent-design.md`, revision 4.

#### Blockers

**B01 — Reconciliation can still admit a thirteenth attempt.**

Section 5, B3, B8, B9 and B15, lines 336, 341–342, 348 and 359–361.

> “The larger of two counts governs, the native record's and the launcher's.”

> “Two agents offering attempts at once get what the limits allow and no more, because the count and the insert are one transaction.”

These guarantees do not hold together. The transaction in `skills/codex-review/review_budget.py:114–152 @p37` sees only database rows. Reconciliation happens outside it.

Consider a native record with eleven attempts, including two historical attempts missing from the database. The database holds nine.

1. Two linked worktrees each reconcile eleven native attempts against nine database attempts.
2. Both determine that one attempt remains. They request attempts at different eligible gates.
3. The first transaction admits database attempt ten.
4. The second transaction admits database attempt eleven.

The task has now spent thirteen attempts. Both callers followed the proposed reconciliation procedure and used the designated checkout.

There is also a sequential failure. Starting from eleven native attempts and nine database rows, an attempt is reserved and the caller dies before completing the native record. The next caller can see eleven native attempts and ten database rows. Taking the larger number loses the newly reserved attempt unless the caller reconciles individual rows.

**Smallest correction:** Make the designated checkout's database authoritative for reservation. Before allowing further launches, reconcile historical attempts individually into the existing counter, with their gate and spending identity preserved, or stop when the history cannot be reconciled unambiguously. Perform reconciliation and reservation under the existing transaction, or prohibit competing launches until reconciliation is complete. A maximum of aggregate counts is insufficient.

**Verify:** Exercise the nine-versus-eleven case with concurrent callers, interrupted recording immediately after reservation, an empty replacement database, and a historical attempt at the same gate. Exactly one attempt must remain at eleven, including after restart.

---

**B02 — An owner authorization has no stable identity across checkout transfer or alternative references.**

Section 5, B3, B6–B9, lines 336 and 339–342.

> “Each authorization admits exactly one attempt, and no authorization is used twice.”

> “The launcher admits a reference only when ... no earlier row in the database carries it.”

> “When the work must move to another checkout, the owner records the move in the decision record.”

B8 atomically consumes a reference in one database. It does not establish that two references denote different authorizations. B7 specifies date, source and scope but no canonical representation of the decision being consumed. Two different textual references to the same decision can satisfy the database's uniqueness check.

Recording a checkout move also does not transfer the consumed references or prevent the old checkout from continuing. The problem is especially significant when the task moves after spending its routine attempts. B8 prohibits the extension in an empty destination database while B3 expressly permits moving the work.

The trusted base permits caller-managed accounting for attempts outside the launcher. It does not permit missing history to restart a budget (`skills/codex-review/SKILL.md:16,24 @main`).

**Smallest correction:** Define one stable reference per recorded owner decision using the existing native record, and require every caller to use that exact identity. Designate the reservation checkout before the first launch. A transfer must stop launches in the old checkout, reconcile or transfer the existing attempt history and consumed references, and establish the replacement authority before resuming. Where that cannot be established, stop the gate. No distributed counter or free-text approval parser is necessary.

**Verify:** Two representations of one decision, two simultaneous callers offering the same decision, a transfer after an authorized failure, and an attempted launch from the retired checkout. One recorded authorization must admit exactly one launch in total.

---

**B03 — The proposed trusted workflow cannot supply the required head-bound status as specified.**

Section 8, E9–E13, lines 496–500 and 511, 515. Section 12, line 938.

> “Triggered on `pull_request_target`, so it runs the workflow file of the target branch ... with `contents: read` and no secrets.”

> “Its status is the one the ruleset requires.”

GitHub documents `pull_request_target` as running in the context of the base repository's **default branch**, with the default branch's latest commit as `GITHUB_SHA`. This distinction matters for pull requests targeting `develop` as well as `main`. Required checks must succeed against the relevant latest head or test-merge commit. Supplying the candidate SHA to `gda.py` does not change the commit associated with the workflow's own check.

The design gives the workflow no permission or mechanism to publish a separate status on the candidate SHA. Consequently the proposed advisory pilot can produce a successful workflow run without establishing the required protection E12 promises.

See [GitHub workflow event semantics](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request_target), [required status check troubleshooting](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks) and the [commit status API](https://docs.github.com/en/rest/commits/statuses).

**Smallest correction:** Keep the trusted workflow and its prohibition on executing candidate files. Specify how its result is attached to the exact reviewed candidate SHA under a trusted identity, with only the permission necessary to publish that result. Correct the default-branch assumption. Require the existing adoption pilot to demonstrate that the ruleset consumes that exact result.

**Verify:** A passing candidate, a failing candidate, a subsequent push during a run, a candidate changing the workflow, and a pull request targeting `develop`. Demonstrate actual merge protection before making the status required.

This is a correction to the proposed adoption design. No workflow should be added by this PR.

---

**B04 — An old merge-base can continue granting revoked review authority.**

Section 8, E2, E10–E12 and E19, lines 489, 497–499 and 506.

> “The gate reads two things from the base revision ... `review.default_reviewers` ... and `standards-exceptions.json`.”

> “`--base` = the merge-base of the target's tip ... and the head.”

> “An unrelated merge to `main` stales no record ... a policy change does.”

The trusted source confirms that the supplied base determines eligible reviewers (`gda.py:736–760 @main`) and, in PR 37, approved exceptions (`gda.py:2307–2322 @p37`).

Suppose a branch starts when reviewer X is authorized. The target subsequently removes X from `.planning/config.json`. That path is absent from E10's policy-file list. The branch's merge-base remains unchanged, so E11 still supplies a base that authorizes X. An otherwise unchanged record can remain eligible.

A consumer's revocation of an exception raises the same underlying problem. Its GDA policy revision need not change when its own approved exception file changes. Even rerunning the proposed check can continue reading the old exception.

The merge-base is a sound identification of the reviewed diff. It is insufficient as the sole source of current authorization. This is a verified consequence of combining the proposed revision selection with the existing gate.

**Smallest correction:** Retain the merge-base as the reviewed diff base. Require the trusted check to establish that the relevant authorization inputs at that base still agree with the approved target, or require the candidate to incorporate a target change affecting them. Include reviewer configuration as an authority-bearing input. Define how a relevant target update invalidates an already successful status before merge. Preserve evidence across unrelated target changes.

**Verify:** Remove an approved reviewer, revoke an exception, change the adopted policy revision, and independently merge unrelated documentation while a candidate remains open. The first three must invalidate affected evidence. The last must preserve it.

---

**B05 — C11 allows completion without a required check or an approved exception.**

Section 7, C1, C11, C14 and the contracts, lines 434, 444, 447, 460–461 and 476.

> “Every required check has run and passed or is missing under C11.”

> “Only a check that cannot run is recorded as missing, with its impact.”

> “Genuine blockers ... a check that cannot run.”

The design simultaneously permits and blocks completion in this state.

This matters because the existing PR 37 evidence validator accepts a missing-verification entry without an exception (`gda.py:1902–1917 @p37`). A task with a required check unavailable, a recorded impact, no approved exception and an otherwise approving review can satisfy C1 as written.

The trusted architecture-review criteria require missing verification to remain visible and unresolved required gates to remain blocking. Reporting impact does not discharge a required check.

**Smallest correction:** C1 should require every required check to pass or be covered by a valid applicable exception. C11 should distinguish an unavailable required check, which blocks completion, from an optional check or an approved exception. Preserve the existing reporting format. No new gate or field is necessary.

**Verify:** Trace three otherwise identical records through completion, with the required check missing without approval, missing under an applicable approved exception, and passed. Only the latter two may complete.

---

**B06 — C12 binds an approval to an existing filename without binding it to an actual decision.**

Section 7, C12–C13, lines 445–446 and 460, 465–466.

> “An accepted finding's approval ... names an artifact the base revision holds.”

> “The gate refuses a reference to a path absent at the base or added by the change.”

An existing decision record can be modified by the candidate to add its own supposed approval. The path still exists at the base. A candidate can also cite an existing unrelated owner decision. Both satisfy the proposed existence check.

The existing validator checks approval kind and shape (`gda.py:1695–1729 @p37`). The proposed additional path check would close only the case of an entirely new file. It would leave the owner-approval defect C12 intends to close.

**Smallest correction:** Require a reference identifying the particular approval in the base version of the artifact. The reviewer verifies its actual author, scope, rule, consequences and applicability from that version. The mechanical check can verify the base artifact and a stable decision identifier where available. Retain the distinction between structural validation and independent semantic review.

**Verify:** An approval added to an existing file by the candidate, an unrelated decision already in the base, and a genuine applicable base approval. Only the last may discharge the finding.

---

**B07 — E18 creates an approval bypass that the trusted base explicitly disables.**

Section 5, B10, line 343. Section 7, C9, line 442. Section 8, E15 and E18, lines 502 and 505, and rejected alternative at line 527.

> “Or merges under the ruleset's bypass as an explicit act named in the record.”

> “The only override is the ruleset's bypass, exercised by the owner through an explicit decision recorded in the review.”

> “A trusted merge workflow that binds an exception to revision, stage and gate and consumes it once: a new mechanism the owner's constraints forbid.”

The trusted base specifies the precise conditions for an exceptional review. `skills/codex-review/SKILL.md:52 @main` requires an independent authorizing actor, binding to the exact revision, stage and gate, and atomic one-time consumption. Where these cannot be enforced, the exception is disabled.

E18 rejects the enforcement mechanism but retains the override. B10 turns that capability into an authorized route out of exhaustion. C9 instead keeps the pull request a draft or closes it. E15 correctly recognizes that a ruleset bypass is merely a capability.

The owner's authorization for this task permits one additional independent attempt per recorded authorization. It explicitly prohibits bypassing independent review. No owner-approved amendment authorizing the proposed override is established.

**Smallest correction:** Remove the ruleset bypass as a permissible completion or merge path for a blocked review. Preserve C9's draft-or-close disposition and the authorized independent attempt within the task ceiling. Document administrative capability separately from permitted review behavior. This also removes the apparent need for a new exceptional workflow.

**Verify:** An exhausted gate with a recorded owner acceptance remains blocked, and a fresh authorization permits only its independent launch. An administrative merge must never be represented as satisfying the review.

---

**B08 — The rollback procedure can remove unrelated project skills and lose the developer's installation selection.**

Section 9, M6 and rejected alternative, lines 546 and 590. Changed `README.md:47–49`.

> “Remove by hand any `global:` name the older revision does not ship.”

> “The names to drop are visible in one `gsd check` diff.”

The current implementation deliberately preserves unrelated custom registrations (`gda.py:652–654 @main`). `gsd check` prints a general configuration-difference message (`gda.py:673–678`), without enumerating unknown skills. An old GDA version therefore cannot identify every registration introduced by a newer version. Following the README literally also removes independently installed project skills.

The rollback's plain `install` command additionally loses a previous `--gsm` selection. `gda.py:307–308,336–356,878` computes the desired files from the supplied flag, removes retired tracked files and records the new selection. Only `update` automatically remembers the previous selection (`:400`).

**Smallest correction:** Preserve the existing installation selection, including `--gsm` where applicable. Revert only registrations introduced by the newer GDA migration, using the project's reviewed configuration diff or its prior approved version. Preserve unrelated registrations and changes. Remove the claim that `gsd check` identifies those names.

**Verify:** Roll back a project with an unrelated custom `global:` skill, the newer standards-review registration, existing project settings and an opted-in GSM installation. The newer GDA registration must disappear while the custom registration, settings and GSM selection survive.

This blocker affects instructions newly published in the README, independently of when the future implementation is undertaken.

#### Warnings

**W01 — T1 and T2 present conditional loading as established runtime behavior.**

Section 6, lines 383–384 and 407. Section 12, lines 874, 880, 901–902 and 922.

> “Loaded by every task that plans, builds or reviews are ... the registered skill bodies.”

> “Whether a spawned Claude agent reads the paths of its `<agent_skills>` block ...”

The measured byte counts establish file sizes and the generated registration list. They do not establish that all those bodies enter every agent's context. The design itself records that distinction as unverified.

Likewise, the consumer's entire `core,cpp` block is delivered at session start, including sessions performing unrelated work. T2's on-demand treatment of `rules/cpp.md` explicitly applies to GDA itself. The opening claim at line 14 is therefore broader than the actual design.

**Correction:** Distinguish unconditional delivery, runtime-dependent loading and on-demand reads. Identify the full consumer block as an accepted consequence of the managed-block delivery mechanism. Retain the planned host demonstration and the byte measurements.

T5 is sound. `standards_tool.py:1190–1237 @p37` emits structured JSON with a `rules` array and an `id` for each entry. One documented extraction using the existing Python standard library is sufficient. An additional flag is unnecessary. The fixed instruction should preserve failures from `index` and avoid accepting empty output as successful extraction.

---

**W02 — The adoption table makes equal-hash updates incompatible with import repair.**

Section 9, line 565, against its cited R4 and R5, lines 217–218.

> “The import line restored ... nothing when the hash is equal.”

An unchanged rules body and a missing `@AGENTS.md` import are independent conditions. A literal equal-hash early return prevents the repair R5 requires.

**Correction:** State that equal hashes suppress the `AGENTS.md` rewrite only. The manual update still verifies and restores the import independently. Preserve the fleet updater's refusal to perform that repair.

**Verify:** Unchanged block, missing import, and a subsequent repeated update. The first invocation repairs only `CLAUDE.md`. The second writes nothing.

---

**W03 — M5 overstates configuration repair and the migration can reset an intentional review depth.**

Section 9, M5, lines 545, 567, 580 and 583.

> “Fills three keys only when missing or invalid.”

> “A consumer's migration pull request ... the `gsd configure --migrate` diff.”

`gda.py:664–672 @main` and `gda.py:1216–1224 @p37` use `setdefault` for the model and reviewer list. They repair invalid depth values, but preserve existing model and reviewer values, including malformed ones. `--migrate` also changes an explicitly configured `deep` depth to `standard`.

The existing README at line 181 scopes `--migrate` to projects affected by the former forced configuration. The migration recipe applies it generally. That can alter a deliberate project choice during adoption.

**Correction:** Describe each setting's actual treatment. Use ordinary configure for unaffected projects and reserve migration for known legacy configurations. Preserve an intentional depth and identify invalid reviewer configuration explicitly.

**Verify:** Existing `deep`, malformed reviewer list, unrelated custom model, and a known legacy executor registration.

---

**W04 — The completion record has conflicting writers and blocked-state semantics.**

Section 5, B10 and B20, lines 343 and 353. Section 7, C4, C9 and contracts, lines 437, 442 and 464–468. Section 8, line 512.

> “`issues_found` when the last verdict left findings.”

> “An owner who accepts a blocked gate ... beside `status: blocked`.”

> “The launcher ... provides ... the `blocked` record.”

The launcher reserves and launches. The agent writes the record. The tool contract at line 361 correctly describes the launcher returning diagnostics on failure, without writing a review file.

A second ambiguity arises when the final engine verdict contains findings and the budget is exhausted. B20 preserves `issues_found`, while C9 can be read as replacing it with `blocked`.

**Correction:** Assign the native record to one writer, the calling reviewer or orchestrator. Preserve the last engine verdict and its status. Record exhaustion and owner acceptance in the existing narrative or attempt table without overwriting the verdict.

**Verify:** Distinguish exhaustion following engine failure from exhaustion following an adverse verdict. Neither may become approved.

---

**W05 — Appendix A lacks revision identity for its submodule inventory.**

Appendix A.2, lines 977–989, and A.5, line 1021.

> “Record canonical source, revision, intended destination and retain/migrate/reconcile decision.”

> “The committed pointers may hold different text from the working trees read here.”

A.1 generally provides the requested source, revisions, destinations and dispositions. A.2 lists file locations and decisions without identifying the inspected revisions of the individual submodules. The parent checkout revision cannot identify a modified submodule's working tree. The limitation is correctly acknowledged but remains a gap in the requested inventory.

**Correction:** Add the observed submodule revision or file blob to the existing rows, distinguishing the indexed pointer from the observed checkout where they differ. Mark any uncommitted content explicitly. Keep the current migration boundaries and retained project-specific text.

**Verify:** A subsequent reviewer can retrieve the audited copy from the recorded identity or identify precisely why it cannot be reproduced. No additional inventory document is needed.

---

**W06 — Section 12 contains stale statements about the review's own evidence.**

Section 12, lines 907, 915 and 940.

> “Where the owner's statement ... is recorded in a repository. This design's decision record holds it.”

> “No engine has confirmed them.”

> “Whether any engine session happened.”

The first statement resolves its own uncertainty. The second conflicts with `261231-arc-ARCHITECTURE-REVIEW.md:61–63` and the SUMMARY, which distinguish confirmed B12 and B21 from unresolved B9. The last statement is substantially broader than the actual limitation concerning historical launcher databases outside the inspected snapshots.

**Correction:** Date the limits to the audit snapshot, identify exactly which historical invocations remain unverified, and distinguish subsequent independent findings from the audit's original unknowns.

The same qualification should apply to B13's statements about runtime behavior at line 346, which section 12 correctly identifies as inferred from source.

#### Information

**I01 — The root cause of the updater failure is correctly identified.**

M2, line 542, and rejected alternatives, lines 587–588.

The existing `update` implementation pulls the new revision and calls the already loaded `install` function (`gda.py:386–400 @main`). Executing the pulled installer in a fresh process addresses the cause. Documenting a second invocation for the transition from an older updater is justified. Preserve the remembered GSM selection and propagate the child exit status.

**I02 — The proposed package isolation is sound, subject to trusted policy selection.**

E6, E9 and E10 correctly separate candidate Git objects from the approved GDA checkout. PR 37 derives its standards package and rules from the running GDA checkout (`gda.py:2320–2322 @p37`). A fresh trusted checkout at the independently selected policy revision addresses that dependency.

The consumer's adopted revision must be obtained from trusted project state. A candidate-supplied policy SHA alone remains insufficient, as E1 correctly recognizes.

The existing gate's reviewed-revision ancestor and final-record-only difference checks (`gda.py:800–807 @main`) provide useful content binding. They do not establish invocation truth or continued authorization. E8 correctly acknowledges the former. B04 addresses the latter.

**I03 — Defect ownership and demand-loaded documentation are generally well designed.**

C7–C8 use the owning repository's existing todo or issue mechanism. C13 correctly distinguishes an accepted violation from an informal acknowledgment. T6, T12 and T13 remove duplicated rule text and move recording instructions out of routine agent context.

An out-of-scope defect may remain unresolved after legitimate filing. A defect affecting acceptance, an unapproved mandatory violation or missing required verification must continue to block completion. Filing cannot substitute for resolving an acceptance failure.

The proposed evidence-block reference replaces material already embedded in a skill. I found no need for another command, review database, parallel installer or additional review gate.

#### The budget amendment

| Decision | Assessment | Reason |
|---|---|---|
| **B3** | **Not confirmed** | A single checkout is an appropriate reservation boundary. The design does not establish its initial designation or safe transfer, and shared SQLite transactions cannot account for missing historical rows on their own. |
| **B8** | **Not confirmed in full** | Transactional uniqueness for the same reference in one database is sound. Uniqueness of the actual owner authorization and recovery when the database lacks routine attempts remain unresolved. |
| **B9** | **Not confirmed** | Taking the maximum of two aggregate counts loses distinct attempts and permits concurrent reservations beyond twelve. B01 gives a counterexample involving one checkout and compliant callers. |
| **B12** | **Confirmed** | A fallback spends another attempt, requires its own unused authorization at an exhausted gate and cannot run without an approved launcher. A failed authorized launch grants no free fallback. |
| **B15** | **Not confirmed in full** | The proposed attempt fields and separate identification of historical launches improve traceability. The table does not establish how interrupted reservations and overlapping histories are matched exactly once before the next reservation. |
| **B21** | **Confirmed for existing test accounting** | PR 37 contains thirteen test functions. Eleven retain their assertions, one changes the extension policy, and one changes the launcher's output assertion. The additional concurrency and reuse tests are justified. B01 and B02 require further coverage of reconciliation and transfer. |

**Is caller enforcement sufficient?** The trusted base explicitly recognizes that the launcher cannot intercept separate clones, raw calls and other engines. A caller-owned checkout restriction is compatible with that model. The current wording is insufficient because it still admits excess spending even when callers obey it.

The smallest sound design retains one checkout, one existing SQLite counter, one native review record and one canonical reference per authorization. Require designation, reconciliation of distinct historical attempts before further reservations, serialized spending, and a fail-closed transfer procedure. Do not attempt to infer ownership approval from free text or build a distributed review service.

The routine limits remain two attempts per actual gate and twelve per task. Every reserved launch counts. An authorization permits exactly one additional independent attempt at its named gate within the task ceiling. No administrative acceptance converts an unsuccessful independent review into approval.

#### What was inspected

- Confirmed the checkout HEAD as `1dc172d82bddd66fb2f2f7e60b4576d990e1661d` and inspected the diff summary against `720f1bb9dad855f24e0cfca83018473bd5e7aafc`. The diff contains documentation and planning records only.
- Read the specified design ranges in full, lines 1–49, 328–596 and 866–1024, together with directly relevant cited decisions.
- Read the task's CONTEXT, PLAN, SUMMARY, architecture review, relevant earlier engine findings and current invocation record.
- Applied the supplied trusted architecture-review criteria, the approved architecture-memory workflow, the base codex-review evidence contract, project instructions and Workflow cost rules.
- Accepted the caller's trusted comparison of all 18 installed skill files against the approved base.
- Inspected the existing launcher, PR 37's reservation implementation and test inventory, the evidence gate's revision and reviewer checks, PR 37's exception and missing-verification validation, and the standards index output.
- Traced installation, update, retirement of tracked files, GSM selection, GSD registration preservation, migration behavior and fleet updater ownership against the relevant source and test registrations.
- Inspected the changed README rollback guidance and existing review and adoption instructions.
- Checked GitHub's published trigger, commit-status and required-check semantics against E9–E12.

No owner-approved exception covering the blockers above was established. The owner's recorded budget amendment authorizes additional independent attempts under the stated constraints. It does not authorize bypassing review, resetting existing counts or merging an unresolved blocked gate.

#### What was not verified

- No source or record was modified. No tests, installer, launcher, evidence gate, CI job or live consumer migration was executed during this review.
- The concurrency and recovery counterexamples are derived from the proposed contracts and inspected transaction boundaries. The amended launcher has not been implemented or exercised.
- No live GitHub workflow, ruleset enforcement, approval identity or remote repository state was tested.
- The independent contents of GeniusNetwork, its submodules, the handbook, issue 36 and the installed GSD runtime were not fetched or re-audited. Appendix A was assessed against the requirements and evidence supplied in the reviewed material.
- The audit reports were not reopened. The material findings above were decidable from the design, task records, trusted policy and relevant implementation.
- Sections outside the assigned scope were not independently re-reviewed. This verdict establishes no approval for those sections or for the full architecture.
- The repository's own evidence gate remains unadopted. E13 respects the owner's deferral, and the reviewed diff introduces no workflow or configuration implementing it.

**Recommended disposition:** Correct the eight blockers in the existing consolidated design and README. Retain the existing review infrastructure and deferred adoption sequence. Re-review the corrections and dependent contracts within the remaining authorized budget. The reviewed revision cannot be approved for this scope.