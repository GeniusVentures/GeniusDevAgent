# D10 verification — PR dependencies and merge order (PRs #32, #34, #37, #38, and #25, #26)

Second reader. Every finding of `D10-pr-order.md` was checked against the evidence it cites and re-run where it
could be. Evidence is `path:line @snapshot`; snapshots under `/Users/khurley/Library/Caches/gda-arch/snap/`.
Git facts are read-only commands on the repository (`rev-parse`, `merge-base`, `rev-list`, `diff`, `log`,
`grep`, `show`) and `gh pr view`, `gh pr checks`, `gh api`. Trial merges are `git merge-tree --write-tree` in a
temporary `--shared` clone (deleted); the real repository's object store was checked afterwards and holds none
of my trial trees. Three test modules were executed on `git archive` extractions of merged trees under a
temporary HOME; they only read files (no commit). One scratch install and update ran under a temporary HOME with
signing disabled through `GIT_CONFIG_*`. No suite was run, nothing was installed, ruff was not run.

## What exists

### Heads, bases, distance, files (all re-verified; the first reader's table stands)

| PR | head | base on GitHub | merge-base with main | behind / ahead | own files beyond the merge-base |
|---|---|---|---|---|---|
| 32 | 56f52f9 | main | edd3c87 | 1 / 2 | 3: `gda_fleet_update.py`, `tests/test_fleet_update.py`, `README.md` |
| 34 | a310e19 | **fix/28-fleet-diverged-remote** (56f52f9 is an ancestor) | edd3c87 | 1 / 6 | 20: `gda.py` 119 lines, `gdalib/` 8 files, 10 test modules, `README.md`; `docs/` untouched |
| 37 | 8241dbb | main | 720f1bb | 0 / 101 (6 `chore: merge executor worktree` merges) | 61: 42 source/doc + 19 `.planning/` records |
| 38 | d6d8807 | main | 720f1bb | 0 / 11 | 9: `AGENTS.md`, `CLAUDE.md`, `README.md`, `tests/test_rule_consumption.py`, 5 records |
| 25 | d9d4e61 | main | faabce9 | 10 / 1 | 2: `skills/gnus-standup/{claude,copilot}.md` (author braianxde) |
| 26 | 5e04d96 | main | edd3c87 | 1 / 4 | 2: `skills/gnus-standup/{SKILL,copilot}.md` (author itsafuu) |

PR 37's three `docs/` changes are `docs/rules-differences.md`, `docs/tool-checks.md`, `docs/tool-paths.md`; the
design spec is byte-identical at main and p37. Test counts by `def test_`: main 142, p32 151, p34 152, p37 230,
p38 144 (not executed).

### Trial merges (re-run at the origin heads; identical to the first reader's)

| Pair | Result |
|---|---|
| 32 × 34 | clean |
| 37 × 34 | 9 files conflict: `README.md` 1 hunk, `gda.py` 3, `test_check` 4, `test_fleet_update` 6, `test_gsd` 10, `test_gsd_evidence` 2, `test_install` 6, `test_rules` 4, `test_skill_text` 2 |
| 37 × 38 | clean |
| 34 × 38 | clean (but red; see D10-4) |
| 32 × 37 | `tests/test_fleet_update.py` only, 4 hunks |
| main × each of 32, 34, 37, 38 | clean |
| 25 × {main, 32, 37, 38, 26}; 26 × {main, 32, 37, 38} | all clean |

- 37 × 34, `gda.py`: one hunk spans lines 14–2381 (p37's whole body) against 2381–2447 (p34's launcher imports
  and `_cmd_*` handlers); `README.md:13-16` is the `standards/` bullet against the `gdalib/` bullet; main's
  `README.md:3` already says "One script", so line 3 does not conflict.
- 32 × 37, `tests/test_fleet_update.py`: hunk 1 `import os` against `import shutil`; hunk 2 p32's two fixture
  lines (`sub/AGENTS.md`, `sub/src.py`) inside the block p37 renamed (`self.git` → `self.run_git`,
  `self.gda_rules` → `self.run_gda_rules`); hunk 3 p32's `advance_bare(..., note=)` and `local_diverge` against
  p37's rewrite with hints, `give_identity`, `add_sibling_branch`; hunk 4 `publish(self.gda_root, …)` against
  p37's reformat. Outside the hunks the merged file holds 34 `self.git(` calls to a name p37 no longer defines
  (p32's file: 163 `self.git(`, 0 `run_git(`; p37's: 0 and 119). The first reader's "30" is a count of the
  new tests' sites; the module-wide figure is 34. Semantic: resolving markers alone leaves a failing module.

### Executed checks (new in this pass)

| Check | Result |
|---|---|
| `tests/test_rule_consumption.py` on the 34 × 38 merged tree (Python 3.9, discover `-s tests`) | **ERROR** at `:50`: `AttributeError: module 'gda' has no attribute 'RULE_SECTIONS'`; control on p38 alone: 2 tests OK |
| `tests/test_tooling.py` on the 32 × 37 merged tree | **FAIL**: `gda_fleet_update.py changed since the baseline` (`f92aeebd…` ≠ `39516f1b…`); control on p37 alone: OK |
| `tests/test_rule_consumption.py` on the 37 × 38 merged tree | 2 tests OK; merged `AGENTS.md:5` holds p38's bullet, `:8` p37's ruff bullet, no `gda:rules` marker; `CLAUDE.md` is `@AGENTS.md\n@rules/core.md\n` |
| Scratch: `install` from a clone at main's tree (temp HOME), origin advanced to p37's tree, **one** `update` from the pre-37 process | `commit: … -> …`, `install: 10 written`; the installed `coding-standards-review/` holds **`SKILL.md` only** |
| The same clone, **second** `update` (now p37's code) | `install: 20 written`; `standards_tool.py` and `standards/` (8 documents + `manifest.json`) present |
| `rules add/update/check` output texts and exit paths, main vs p37 | byte-identical strings (f-strings aside); `gda_fleet_update.py:41 @p32` runs `gda.py rules` as a subprocess and imports nothing from `gda`, so the intermediate state "37 landed, 32 not" is safe for the fleet updater |

### Protection, merge practice, consumers

- Ruleset `protect-main-develop` (the only one; no classic branch protection): `allowed_merge_methods`
  merge, rebase; 1 approval; code-owner, last-push approval and `dismiss_stale_reviews_on_push` true;
  **`required_status_checks: []`**; `delete_branch_on_merge` false. `.github/CODEOWNERS:3 @main`: `* @Super-Genius`.
- `README.md:156 @main` (= `:203 @p37`): "Require the existing CI matrix test checks and secrets check to
  pass; select their actual check names from a successful run." Nothing in force requires any check; p37's
  sentence does not name its new `lint` job either.
- PR 34's base branch `fix/28-fleet-diverged-remote` has **0 rules**; PR 34 is `mergeStateStatus: CLEAN`.
- Merge practice: for PRs 21, 22, 27, 29, 30, 31 the merge commit on main differs from the PR head and has one
  parent: rebase merges. Main holds one merge commit (PR 13). p37 carries 6 merge commits; p38 none.
- GeniusNetwork at 633d4ab: no `.gitmodules` entry for GDA and no tracked reference to `gda.py` outside it.
- The block marker is byte-identical at main (`gda.py:403-404`), p34 (`gdalib/rules.py:9-10`) and p37
  (`gda.py:782-783`): no order leaves an installed tool unable to check a block.

### What the records say (corrected)

- The coordination note (PR 34 comment, 2026-12-31T20:35:11Z) **does name PR 32**: "PR #32 (`56f52f9`)
  conflicts with PR #37 in `tests/test_fleet_update.py` only." It names neither the 34 call sites outside the
  hunks nor PR 32's lint and baseline effect, and it does not mention that PR 34 is stacked (PR 34's body does:
  "Merge PR 32 first. This branch is built on it").
- `261223-fyc-CONTEXT.md:376 @p37`: "The collision with PR #34 is a cost of sequencing, not a reason to keep
  the violations." The first reader did not cite it.
- `261223-fyc-SUMMARY.md:420 @p37` (not 419) holds the CLEAN-040 sentence; `:419` is the gate-adoption item.
- PR 37 body §10.3 and PR 38 body name PRs #32, #34, #26 and #25 as carrying no GSD records; no record orders
  25 or 26 against anything.

## What is intended

- Issue #36 (owner, 2026-12-29): "Publish reviewed GDA changes before removing old copies; coordinate consumer
  updates"; "Preserve existing branch protection, review requirements and approved revisions"; "Separate
  behavior-preserving relocation from substantive policy changes"; "No new approval gates, adoption
  prerequisites, parallel installer"; "Reuse gda.py install, rules add/update and the existing fleet update
  mechanism to distribute the approved standards".
- `README.md:34 @main`: "Use only an owner-approved revision of protected main". `README.md:147 @main`: "An
  implementation PR must not change the policy used to review itself". `README.md:156 @main`: require the CI
  checks to pass. `README.md:158 @main`: "GitHub does not allow an author to approve their own PR."
- Owner 2026-12-31 (`261223-fyc-SUMMARY.md:640 @p37`): "PR #37 is to be coordinated with PR #34 before merging
  and not expanded further." `261223-fyc-CONTEXT.md:233 @p37`: "Do not expand the scope of PR #37 further."
  `:376 @p37`: the collision with PR 34 "is a cost of sequencing, not a reason to keep the violations" — the
  owner let 37's whole-file cleanup of `gda.py` stand knowing it collides with 34.
- Owner, this audit: "Do not expand the scope into adopting GDA's own evidence gate until the architecture is
  complete and approved"; "Produce one consolidated architecture design using the existing project
  documentation structure. Do not create redundant documents."
- Design spec rev 3 (`docs/superpowers/specs/2026-11-26-geniusdevagent-design.md:41-50 @main`):
  `gda.py # the whole tool`.
- PR 34 body: the 19-scenario old/new equivalence run is the standard a regenerated split must meet again.
- Project rule (global CLAUDE.md, "Architecture Quality Gate"): review the architecture before executing a
  phase; "Revise plans until all blocking findings are resolved."

## Findings

### Verdicts on the first reader's findings

| ID | Verdict | Note |
|---|---|---|
| D10-1 | NARROWED | The "what" column is wrong in its first clause and the first reader's own "What the records say" contradicts it: the coordination note names PR 32's one-file conflict. What it omits, and what stands: the 34 `self.git(` sites outside the hunks and PR 32's `test_tooling` and `lint` effect (digests and `pyproject.toml:5,16-22 @p37` verified; `test_tooling` executed red on the 32 × 37 tree). Two corrections of statement: GitHub does not re-run an open PR's checks when main advances, so PR 32 turns CONFLICTING the moment 37 merges but stays green on GitHub until its next push; and because `required_status_checks` is empty, "red" would not block a merge anyway (D10-9). The correction (add PR 32's full cost to the note and PR 37 §12) stands. |
| D10-2 | CONFIRMED (executed) | Digests verified: `gda_fleet_update.py` `39516f1b` at main/p37/p38, `f92aeebd` at p32, `66ebc399` at p34; `tests/test_agents.py` `015bec04` vs `516ca49a` at p34; `tests/test_standup_examples.py` `64be1057` vs `0f60f7b3` at p34. Executed: on the 32 × 37 merged tree `test_tooling` fails on `gda_fleet_update.py`; p37 alone passes. For 34 the break is by digest only (34 × 37 does not merge). The CLEAN-040 sentence is `SUMMARY.md:420 @p37`. |
| D10-3 | CONFIRMED | Inventories by `^def\|^class`: main 50, p34 72 (launcher + `gdalib`), p37 96. Renamed helpers verified: p34 `run_git`, `_git_out`, `_git_paths`, `_git_read`, `sha256_hex`, `to_lf` (`gdalib/common.py`, `gdalib/gsd_evidence.py`) against p37 `_capture_git`, `_run_git`, `_list_git_paths`, `_read_git_file`, `_hash_bytes`, `_normalize_newlines` (`gda.py`); main's `gsd_evidence` held ten nested functions (`gda.py:690-815 @main`). Merge 37 × 34: `gda.py` is whole body against launcher. `06-PLAN.md:60 @p37` verified. Docstring counts: p37 87 of 96 by a line-after-def count ("all documented" is slightly overstated); p34 1 of 62 in `gdalib`, 0 of 8 in the launcher. Lines over 100 columns: p32 11 (10 + 1), p34 21 across launcher and `gdalib`. The D1 verifier reports ruff 0.17.8 on p34: 55 errors, 17 of 18 files to reformat. |
| D10-4 | CONFIRMED (executed) | `tests/test_rule_consumption.py:50 @p38` reads `gda.RULE_SECTIONS`; p34's launcher imports `ROOT` and seven functions (`gda.py:12-17 @p34`); `RULE_SECTIONS` lives at `gdalib/common.py:10 @p34`. The 34 × 38 merge is clean and the test errors with AttributeError on the merged tree. Ruleset `dismiss_stale_reviews_on_push` true; PR 38 body: one record-only commit after the approved `97da2d1`. |
| D10-5 | CONFIRMED | `design.md:44 @main`: `gda.py # the whole tool` (block `:41-50`); byte-identical at p37; `docs/` untouched by p32, p34, p38; p37's three `docs/` files are not the spec. `README.md:3,13 @p34` ("its code is in the `gdalib/` package"); `README.md:13 @p37` (`standards/`). |
| D10-6 | CONFIRMED (now executed) | `gda.py:754-779 @p37`: `pull --ff-only`, then the in-memory `install()`; main's `desired_files` (`gda.py:173-199 @main`) copies only what is under `skills/`; p37's `_list_standards_files` (`gda.py:374-413 @p37`) is the only code that puts the tool and package beside the skill, and `skills/coding-standards-review/` holds `SKILL.md` alone. Reproduced: one `update` from a pre-37 clone installs `SKILL.md` only; a second installs the package. `README.md:170-178 @p37` prescribes `python3 gda.py update` as step 1. Order-independent, triggered by 37. |
| D10-7 | NARROWED | The facts hold: base `fix/28-fleet-diverged-remote` (`gh pr view 34`), rebase-merge practice, 32 × 34 clean. Two narrowings: nothing hides the stack — PR 34's body states it ("Merge PR 32 first. This branch is built on it"); and the note's "both branch from `main` within one commit of each other" is accurate as to merge-base (edd3c87 against 720f1bb). The consequence "diff re-includes 32's commits after 32 lands" is a plausible, unobserved risk of the rebase method (how GitHub's rebase-and-merge treats commits already upstream was not observed). Kind is better "unverified claim" than "unnecessary complexity". |
| D10-8 | CONFIRMED | `allowed_merge_methods` merge and rebase; PRs 21–31 landed by rebase (merge commit ≠ head, single parent); 6 merge commits on p37 (`git log --merges`); no record or body on either branch names a merge method (grep over `.planning`, README and both PR bodies). |

No finding is a blocker: main is green and consistent today, and no recorded requirement is broken by the
present state of the four PRs. Under one order each major becomes a break on main (below, "Orders that leave
main or a consumer broken").

### What the first reader missed

| ID | kind | severity | what | evidence | why it matters | smallest sound correction | where |
|---|---|---|---|---|---|---|---|
| D10-9 | contradiction | major (inherited; blocker arguable) | The README tells the administrator to require the CI checks to pass; the only ruleset requires none, and there is no classic protection. The `test_tooling` and `lint` failures that D10-1 and D10-2 predict for PRs 32 and 34 after 37 lands would therefore not block their merge; the approving reviewer is the only guard. p37 keeps the sentence and does not name its own `lint` job. | `README.md:156 @main`, `README.md:203 @p37`; `gh api …/rules/branches/main`: `required_status_checks: []`; `gh api …/branches/main/protection`: 404 "Branch not protected" | A recorded requirement ("Require the existing CI matrix test checks … to pass") is not in force, so the order's safety rests on reviewers running the suite by hand; D10-2's "hidden CI break on main" is in fact an unguarded one. Issue #36 forbids new approval gates, but this is the README's existing instruction, not a new gate. | Owner: select the test, secrets and `lint` checks in the ruleset as `README.md:156` already directs, or record why they stay optional. PR 37's README line 203: add the `lint` job to the list. Until then, the reviewer of 32 and 34 runs the suite and `ruff` before approving. | GeniusNetwork repository settings (owner); PR 37 (README) |
| D10-10 | unverified claim → plausible risk | minor | PR 34's base branch carries no rules and the PR is CLEAN: anyone with write access can merge 34 into PR 32's branch with no review, which moves the nine-file conflict into PR 32 and makes the stack one PR. | `gh api …/rules/branches/fix%2F28-fleet-diverged-remote` → 0; `gh pr view 34`: `mergeStateStatus: CLEAN`, `reviewDecision: ""` | The recommended order assumes PR 34 stays open and unmerged until regenerated; nothing on GitHub prevents the opposite. | Do not merge 34 into 32's branch; when work on the regenerated split starts, retarget 34 to `main` and mark it draft, or close it with a pointer. | PR 34 |
| D10-11 | missing functionality | minor | Six PRs are open, not four. PRs 25 and 26 (`skills/gnus-standup/` adapters) are named in PR 37 §10.3 and sequenced by no record. Verified: both merge clean with main, 32, 37, 38 and each other at their true merge-bases; CI green on both; Markdown only, so the `lint` job does not reach them; `tests/test_standup_examples.py` (baseline) reads `SKILL.md`, which 26 changes, and 26's CI passes. 25 is 10 behind main, 26 is 1 behind. | `gh pr list --state open`; merge-trees above; `gh pr checks 25/26`; PR 37 body §10.3 | The D1 verifier reported "stale-base artifacts" for 25 against 37 by merging from edd3c87; 25's merge-base is faabce9, and with it the merge is clean. The order record should say they are order-independent and need only a rebase; after 37 lands they are reviewed under the policy on main (Q2). | One line in the order record and PR 37 §12. | PR 37 (record); design document |
| D10-12 | missing functionality (documentation) | minor | The layout bullet of `AGENTS.md` lists `skills/`, `gsm/skills/`, `agents/`, `rules/`, `tests/`; p37 adds `standards/` and documents it only in `README.md:13 @p37`; p34 adds `gdalib/` likewise only in `README.md:13 @p34`. p37 is frozen, so the gap outlives it. | `AGENTS.md:5 @main`, `@p37`, `@p38`; `README.md:13 @p37`, `README.md:3,13 @p34` | The instruction file every agent reads names a layout the code does not have — the inverse of the state the owner asked about — and the regenerated 34 and the design document are the next touches. | The regenerated 34 and rev 4 update the one bullet to the final layout (`standards/`, `gdalib/`). | PR 34 (regenerated); design document |
| D10-13 | unverified claim | minor | The first reader fixed the design document's place (after the regenerated 34) as a step, not a question, and had Q4's module map "fixed" in an unapproved draft before 34 is built. | Report step 5 and Q4; project rule "review the architecture before executing a phase"; `README.md:34 @main` (approved main is the authority) | The regenerated split is the largest, least-reviewed change in the sequence; if the design review changes the map after 34 is built, 34 is redone a second time. Conversely a design on main that describes `gdalib/` before it exists must say so. | Design question 5 below. | design document |

### Orders that leave main or a consumer broken

- **32 before 37**: when 37 lands, `test_tooling` is red on main (executed) unless 37 brings
  `gda_fleet_update.py` into compliance or re-pins it — a scope expansion the owner ruled out. Nothing blocks the
  merge (D10-9).
- **34 before 38** (with or without 32 first): when 38 lands, `test_rule_consumption` is red on main (executed)
  unless 38 is pushed after its approval, which the ruleset and its own record treat as voiding it.
- **34 before 37**: nine-file conflict; the only resolution is B, which the owner excluded by record
  (`CONTEXT.md:233,376 @p37`).
- **Any order**: the rollout's first documented command, `python3 gda.py update`, run from a pre-37 clone,
  installs `coding-standards-review/` without its tool and package (executed); the skill's first instruction
  fails until a second `update` (D10-6).
- **After 34 lands in any order**: the approved design says `gda.py # the whole tool` (D10-5) and the
  `AGENTS.md` layout bullet omits `gdalib/` and `standards/` (D10-12) until a documentation PR follows.
- **No order** leaves a managed block the installed tool cannot check (marker identical; verified) or breaks
  the fleet updater against the new `gda.py` (`rules` texts identical; verified).

### Candidate orders, cost, holder, risk (confirming the first reader, with additions)

- **A. 37 first, 34 regenerated.** 38 merges as is (clean; its test passes on the merged tree). PR 32
  (braianxde): re-port `tests/test_fleet_update.py` to p37's helpers across 4 hunks and 34 call sites; bring
  `gda_fleet_update.py` to the standard and drop it from `pyproject.toml` and `BASELINE`; ruff clean; reviewed
  under the policy on main. PR 34 (author): new branch from main; move 37's 96 functions into modules; re-apply
  1101170 and a310e19 (including `gdalib` in the updater's uncommitted-changes check, `gda_fleet_update.py:455
  @p34`); re-point 230+ tests and the four new modules; the 19-scenario run; the spec's layout block; the
  `AGENTS.md` bullet. Risks: a large but behavior-preserving diff; one review on a new PR. No approval voided.
- **B. 34 first, 37 re-applied module by module.** 32 and 34 land under the base policy. Then 37's author
  redistributes 96 functions, re-points 14 test modules, re-pins three baseline files; every `file:line` in
  its records is wrong; 38 needs the one-line fix and loses its approval (executed red). Risks: "do not expand
  37" breached; the one authorized attempt reviews a far larger delta. Excluded by record.
- **C. 32 first on its own.** 32 lands as is; 37's author then resolves 4 hunks and 34 call sites and the
  baseline (executed red) before the authorized attempt; the amendment push goes red until done. 34 needs a
  rebase or regeneration either way. The only gain is an earlier fix for #28, which 37's documented rollout
  does not use (it runs `rules update` per project, `README.md:172-176 @p37`), although #36 names the fleet
  mechanism as a distribution path.

### Recommended order and exact steps

**37 → 38 → 32 (re-ported) → 34 (regenerated from main) → the design document (see Q5 for its place relative
to 34) → later, the gate adoption; PRs 25 and 26 at any point after a rebase.** Reasons as the first reader
gives, plus: the owner has already accepted the 37/34 collision as "a cost of sequencing" (`CONTEXT.md:376
@p37`), so B is excluded by record and not only by argument; and the two executed red states (32-first, 34
before 38) are both avoided while no approval is voided.

1. **PR 37.** Author: the amendment (rule 5, `review_budget.py`), then the authorized attempt through the
   launcher. Owner: the independent reviewer (author is the code owner), the merge method (Q3), and the
   decision on D10-9 (require the checks the README names). Absorb nothing from 32 or 34.
2. **PR 38.** No branch change; clean after 37 and its test passes on the merged tree (executed). Owner:
   approval. A reviewer need only confirm `AGENTS.md` as merged (done here at 8241dbb × d6d8807).
3. **PR 32.** Author: the re-port and cleanup under A; drop `gda_fleet_update.py` from the baseline. Reviewer
   (owner): run the suite, `ruff` and `gda.py check` before approving, since no check is required; Q2 decides
   whether a record accompanies the standards pass.
4. **PR 34, regenerated.** Author: from main after step 3, against the module map the design document fixes
   (Q4) and the 19-scenario standard; update the spec's layout block and `AGENTS.md:5`. Owner: approval after
   the design's; close the old 34 with a pointer; until then do not merge it into 32's branch (D10-10).
5. **The design document.** Documentation only, in the existing structure (rev 4 of the spec or a dated
   successor), with an as-built table naming the main commit each element landed in. Its place: Q5.
6. **PRs 25 and 26.** Rebase onto main before merge; after step 1 they are reviewed under the policy on main.

## Design questions

1. **Which of 37 and 34 lands first?** Largely answered by record: the owner let 37's cleanup stand against 34
   (`CONTEXT.md:376 @p37`) and barred expanding 37 (`:233`), which excludes B. What remains open is only
   whether 32 goes before or after 37; after is cheaper (C's gain is nil for 37's rollout). Recommendation: A.
2. **By which policy are 32, 34, 25 and 26 reviewed once 37 is on main?** Unchanged from the first reader:
   standards pass required, record voluntary until the owner adopts the gate.
3. **Merge method for 37 and 38?** Unchanged: merge commit for 37 (the reviewed ancestry and the six worktree
   merges land as reviewed); rebase for 38. The owner decides; the design document records it.
4. **Where does the standards code live in the regenerated package?** Unchanged: one new module; the map is
   fixed in the design document before step 4 (Q5).
5. **When does the design document merge relative to the regenerated 34?** No recorded decision answers it.
   Options: (a) after 34, as the first reader fixed — every statement is true of main at merge time, but 34 is
   built and reviewed against an unapproved module map, and a change at the design's review means a second
   regeneration; (b) after 37, 38 and 32 and **before** 34, with an as-built table whose rows cite the commit
   each element landed in and name the pending PR for `gdalib/` — 34 then implements an approved design and its
   review checks it against one, at the cost of one documentation-only follow-up row when 34 lands. The other
   nine aspects will also describe targets not yet landed, so the as-built/target distinction is needed either
   way. Recommendation: (b). It follows the project's architecture-before-execution rule and the owner's
   "complete and approved" sequencing for the gate, which waits for 34 regardless.

## Not verified

- ruff was not run (not installed; the limits forbid installing). The lint effect on PRs 32 and 34 is inferred
  from `pyproject.toml:5,24-25 @p37` and line lengths; the D1 verifier's run on p34 (55 errors) is a sibling's
  result, not reproduced here.
- The unit suites were not run; test counts are `def test_` counts. Only three single modules were executed,
  each on an extracted tree and each reading files only.
- GitHub's retargeting of PR 34 after 32 merges, and its rebase-and-merge of a PR whose earlier commits are
  already upstream, were not observed (D10-7's consequence stays a plausible risk).
- `require_extra_approval_for_unattributed_changes: true` in the ruleset: its effect on PRs 32 and 34, whose
  bodies carry a `claude-projects-attribution` marker, was not established.
- The scratch install used a bare origin holding main's and p37's trees as two commits, not GitHub; it shows
  the in-memory `install()` path, not a real network `pull`.
- The real repository's object store gained loose objects during this session (16:39–17:07) from concurrent
  sessions; my 32 × 37 tree is absent from it, and my trials ran in a `--shared` clone, deleted. The 37 × 38
  tree present there is the deterministic result of another reader's earlier trial.
