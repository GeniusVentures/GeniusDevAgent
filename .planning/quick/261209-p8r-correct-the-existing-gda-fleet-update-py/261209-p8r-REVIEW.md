---
phase: quick-261209-p8r
reviewed: 2026-12-10T00:00:00Z
depth: deep
files_reviewed: 3
files_reviewed_list:
  - gda_fleet_update.py
  - tests/test_fleet_update.py
  - README.md
findings:
  critical: 1
  warning: 2
  info: 5
  total: 8
status: issues_found
---

# Phase quick-261209-p8r: Code Review Report

**Reviewed:** 2026-12-10
**Depth:** deep (per-file + cross-file trace of classify/publish/update_repo/main, plus empirical git-behavior probes in scratch repos)
**Files Reviewed:** 3 (gda_fleet_update.py, tests/test_fleet_update.py, README.md)
**Status:** issues_found

## Summary

The auto-push pipeline is well-built: non-forced plain-refspec push as the final atomic guard, per-branch fetch immediately before classification, union predicate covering both the changed-then-reverted and merge-smuggle holes, root revision gate before scanning, and the states gate that suppresses pushes for branches whose update errored. All 10 tests pass offline, wrappers are byte-identical, and the implementation matches the plan with no material deviations.

One Critical defect remains: both listing commands in `classify()` follow rename detection, so a single unpushed commit that renames a non-AGENTS.md file **to** `AGENTS.md` produces a touched set of `["AGENTS.md"]` only — the deletion of the other file is invisible to both halves of the union predicate and gets published to origin. Verified empirically (probe below). The remaining findings are test gaps on contract exit-code/push-set lines and minor robustness/reporting issues.

## Critical Issues

### CR-01: Rename detection bypasses the AGENTS.md-only predicate (both halves)

**File:** `gda_fleet_update.py:129-131`
**Issue:** `git log --name-only` and `git diff --name-only` both perform rename detection by default (`diff.renames` defaults to true since git 2.9) and report only the **new** path of a rename. A single unpushed commit that does `git mv big.txt AGENTS.md` therefore shows up as touching only `AGENTS.md` in the per-commit log **and** in the aggregate range diff, so `classify()` returns `("ahead", ["AGENTS.md"])`, the predicate `set(detail) - PUSHABLE_FILES` is empty, and the commit is pushed.

Verified empirically (git 2.50.1, scratch repo, origin tip without AGENTS.md, one unpushed `git mv big.txt AGENTS.md` commit):

```
git log -z --format= --name-only origin/main..main   -> AGENTS.md          (big.txt hidden)
git diff --name-only origin/main..main               -> AGENTS.md          (big.txt hidden)
git diff --no-renames --name-only origin/main..main  -> AGENTS.md, big.txt
git log --no-renames -z --format= --name-only ...    -> AGENTS.md, big.txt
```

Concrete failure scenario: a fleet repo adopts managed rules locally (AGENTS.md exists only in unpushed commits — e.g., the adoption was never pushed, exactly the rollout state this tool targets) and one of those unpushed commits renames an unrelated tracked file (notes, config, anything ≥50% similar) to `AGENTS.md`. `managed()` passes at the tip (marker + `gda check` intact after the run's block rewrite), the run commits its chore commit (AGENTS.md-only), `classify()` sees `{AGENTS.md}`, and the push publishes the unrelated file's **deletion** on origin plus its content relocated into AGENTS.md. That violates safety contract #1 ("every unpushed commit touches only AGENTS.md"): under `--no-renames` the commit's touched set is `{AGENTS.md, big.txt}`.

Scope note (why probes matter): when AGENTS.md **already exists** at the origin tip, a rename onto it is reported as a same-path modify and the old file's deletion stays listed (caught, divergent). The bypass requires the origin tip to lack AGENTS.md — narrow but a real state in this tool's workflow.

**Fix:** disable rename following in both listing commands (both flags required — fixing only one half re-opens the hole through the other):

```python
        touched = set(git(repo, "log", "-z", "--no-renames", "--format=", "--name-only", span,
                          check=False).stdout.split("\0"))
        touched |= set(git(repo, "diff", "--no-renames", "--name-only", span,
                           check=False).stdout.splitlines())
```

Also add a pinning test next to `test_merge_resolution_smuggle_blocks_push` (tests/test_fleet_update.py:219): base without AGENTS.md on origin, one unpushed `git mv big.txt AGENTS.md` commit plus a valid managed block, assert divergent + `big.txt` in output + origin ref unchanged.

_Resolution (fix round 1): `--no-renames` added to both enumeration commands in 236916b; pinned by `test_rename_evasion_blocks_push` in 2122084._

## Warnings

### WR-01: Fetch-failure exit-code contract has no test

**File:** `tests/test_fleet_update.py:164-176` (missing sibling scenario)
**Issue:** The contract states "fetch errors ... are reported as failures and the process exits non-zero" (README.md:131, plan R7/T-fleet-04). No test exercises the `fetch-failed` path (`classify()` gda_fleet_update.py:109-113). The `ls-remote` exit-code handling is subtle (`returncode == 2` → remote-absent vs any other nonzero → fetch-failed); a regression such as `if probe.returncode:` (collapsing transport errors into remote-absent) or mapping fetch failures to divergent would flip real network/auth failures into exit-0 "divergent" runs while the entire suite stays green. Every keyword assertion in the suite is also satisfied vacuously by the always-printed summary line (see IN-05), so nothing else would catch it.
**Fix:** Add one offline test: point the fleet repo's `origin` at a nonexistent local path (`git remote set-url origin <tmp>/missing.git`), run the updater with a stale block, assert exit code 1, `"failed"` in stderr output, and origin refs of other repos untouched. `ls-remote` exits 128 for an unreachable remote, so this exercises the non-2 nonzero branch fully offline.

_Resolution (fix round 1): `test_unreachable_origin_reports_failure` added in 2122084 (exit 1, `main: failed`, never `main: divergent`)._

### WR-02: No test pins that non-AGENTS.md managed-file commits (CLAUDE.md) block pushes

**File:** `tests/test_fleet_update.py:101-130` (missing scenario)
**Issue:** `PUSHABLE_FILES = {"AGENTS.md"}` (gda_fleet_update.py:13) is the core strictness of the safety predicate, and `gda rules add` writes both AGENTS.md and CLAUDE.md (the plan's fixture rules call this out explicitly). No test creates an unpushed commit touching only CLAUDE.md and asserts divergent + origin unchanged. A future widening of `PUSHABLE_FILES` to include CLAUDE.md (plausible "fix" since rules add touches both) would pass the whole suite while publishing CLAUDE.md changes — a contract #1 break.
**Fix:** Add one test: unpushed commit modifying only CLAUDE.md (block otherwise current), assert exit 0, "divergent" reason listing CLAUDE.md, and `remote_sha("main")` unchanged.

_Resolution (fix round 1): `test_claude_md_only_commit_blocks_push` added in 2122084._

## Info

### IN-01: Root gate can crash with a raw traceback instead of parser.error

**File:** `gda_fleet_update.py:229-233`
**Issue:** If `git fetch origin main` in the root succeeds but produces no `refs/remotes/origin/main` (root remote configured with a fetch refspec that doesn't map `main`, e.g. a single-branch/mirror variant), the second `rev-parse` runs with `check=True` and raises an uncaught `RuntimeError` — a traceback and exit 1 instead of the intended clean `parser.error` (exit 2). It still refuses before scanning, so it is safe-loud, just not the designed refusal path.
**Fix:** Give both root-gate `rev-parse` calls `check=False` and route nonzero into the same `parser.error`.

_Resolution (fix round 1): 236916b made the gate read the tracking ref with check=False. Superseded in fix round 3 (520e0be): the gate no longer reads refs/remotes/* at all — it compares rev-parse HEAD against the ls-remote sha, closing the same hole for stale tracking refs._

### IN-02: fetch-failed print can show an empty reason while the report stores a real one

**File:** `gda_fleet_update.py:163-166`
**Issue:** When git writes its error to an empty stderr/stdout pair, `detail` is `""`; the report entry gets `"fetch failed"` (via `detail or "fetch failed"`) but the print formats `detail` directly, producing `main: failed ()`.
**Fix:** Print `detail or "fetch failed"` in line 165 to match line 164.

_Resolution (fix round 1): 236916b — publish() computes one `reason` value used for both the report entry and the printed line._

### IN-03: UnicodeDecodeError escapes the per-repo exception isolation on Windows

**File:** `gda_fleet_update.py:17,129`
**Issue:** `run()` uses `text=True`, which decodes with the locale encoding (cp1252 on the CI Windows py3.9 runner). `git log -z --name-only` emits raw, unquoted paths (`-z` disables `core.quotePath` quoting), so an unpushed commit touching a non-ASCII path whose UTF-8 bytes include 0x81/0x8D/0x8F/0x90/0x9D raises `UnicodeDecodeError` — a `ValueError`, not in the `(OSError, RuntimeError, subprocess.SubprocessError)` tuples of `update_repo`/`main`. The whole fleet run aborts with a traceback mid-scan instead of skipping one repo. It fails safe (crash occurs before any push decision completes), and mojibake paths merely classify as divergent.
**Fix:** Decode the two listing outputs defensively (run them with `text=False` and `.decode(..., errors="replace")` locally in `classify`), or add `UnicodeDecodeError` to the caught exceptions in `update_repo` and `main`.

_Resolution (fix round 1): 236916b took the first shape — `errors="replace"` on the single `subprocess.run` call in run(), documented as required by the NUL-split parsing._

### IN-04: Summary conflates repo failures with push failures and undercounts feature-branch commits

**File:** `gda_fleet_update.py:193-196,244-248`
**Issue:** (a) `failures` sums per-repo exceptions and `len(report["failed"])` but the summary labels the total "N repo(s) skipped/failed" — a repo that both raised and had a rejected push is counted twice and described as two repos. (b) Commits created on the current working/feature branch are never appended to `report["committed"]` (only main/develop branches are), so "commits: N" undercounts local commits created — README says the report counts "local commits created". Both are reporting-accuracy only; exit-code semantics are correct.
**Fix:** Track repo failures and push failures as separate summary numbers, and append feature-branch `source` commits to `report["committed"]` (or reword the README/summary to "main/develop commits created").

_Resolution (fix round 1): 236916b reports "N repo(s) skipped/failed" and "failed branches: N" separately and counts working-branch commits; pinned by `test_summary_separates_repo_and_branch_failures` and the worktree test in 2122084._

### IN-05: Keyword assertions are vacuously satisfied by the summary line

**File:** `tests/test_fleet_update.py:107,127,138,161,174,192,200,247,262`
**Issue:** The end-of-run summary (gda_fleet_update.py:245-248) always contains the literal words `pushed`, `current`, `divergent` and `failed`, so every `assertIn("<word>", out)` passes regardless of behavior. The tests are saved by their strong assertions (`remote_sha`/`remote_refs`/exit-code equality), so nothing is currently masked, but the keyword asserts give false confidence and would not catch a regression that the strong asserts don't already cover (see WR-01).
**Fix:** Assert on the per-branch line form, e.g. `assertIn("main: pushed", out)` / `assertIn("develop: divergent (", out)`, or drop the keyword asserts in favor of the ref assertions.

_Resolution (fix round 1): 2122084 converted the keyword asserts to per-branch line asserts across the suite._

---

## Verification performed

- `python3 -m unittest discover -s tests -p test_fleet_update.py -v` — 10/10 pass (68.6s).
- `python3 -m py_compile gda_fleet_update.py` — OK; wrappers byte-identical over `fd16076..HEAD` (`git diff --quiet`).
- Scratch-repo probes: `ls-remote` exit codes (2 missing branch / 128 unreachable), rename-following behavior of `log`/`diff` with and without `--no-renames` (CR-01 evidence), same-path modify pairing (confirms the narrow precondition).
- Plan-vs-code check: `classify`/`publish`/`update_repo`/`main` match the plan's action items 1-5 (states, messages, refspec, report keys, gate message, SUCCESS_STATES) — no material deviations found. README fleet section accurately documents the implemented behavior.

_Out of scope per v1 rules: performance; the deliberate locked decisions (D-01 path-based predicate publishing outside-block AGENTS.md content, plain-fetch force-update of tracking refs on remote rewind) are documented design, not findings._

_Reviewed: 2026-12-10_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: deep_

## Independent re-review of PR #14 @ 9e18dd2 (owner-forwarded, 2026-12-10)

Five findings from the independent review of the PR head, recorded verbatim-in-substance with executor dispositions. Fix round 2 (replace-ref blindness, b56267c + 73e3582) predates this review round and is covered by its own SUMMARY section.

**D1 — test fixtures depend on the runner's default branch (CI, all four platforms).** The bare-origin fixtures relied on `init.defaultBranch` (and a clone's default checkout of the bare's HEAD): on CI gits defaulting to `master`, the divergent test's second clone had no `main` to push and failed at tests/test_fleet_update.py:157. Local runs passed only because Apple's system-level gitconfig sets `init.defaultBranch=main`. **Disposition: fixed in d31340f** — every bare origin runs `git symbolic-ref HEAD refs/heads/main` after `init --bare`, and origin-advancing clones use an explicit `checkout -B <branch> origin/<branch>`. Verified by running the fleet suite with `init.defaultBranch=master` forced through `GIT_CONFIG_COUNT` env overrides: 18/18 green.

**D2 — mutable-ref TOCTOU between validation and publication.** classify() validated whatever `refs/heads/<branch>` and `refs/remotes/origin/<branch>` resolved to, but publish() pushed the ref name, so a branch that moved between classify and push published commits that were never enumerated. **Disposition: fixed in 520e0be** — classify() works from shas (4-tuple: state, detail, remote_sha, local_sha; local_sha captured once) and publish() pushes `local_sha:refs/heads/<branch>`, publishing exactly the validated object; later commits stay local. Pinned by `test_push_publishes_validated_sha_not_moved_ref` (demonstrated to fail on the old ref-name refspec).

**D3 — stale tracking refs under a restricted `remote.origin.fetch` refspec.** classify() and the root revision gate read `refs/remotes/origin/*`, which a restricted refspec leaves stale even after a command-line `git fetch origin <branch>` (verified: fetch exit 0, tracking ref unchanged, ls-remote showing the moved tip) — misreporting moved branches as current and letting a stale root tracking ref approve an unapproved revision. **Disposition: fixed in 520e0be** — ls-remote is the sole source of remote state (classify and the root gate compare against the ls-remote sha); refs/remotes is never read. Pinned by `test_restricted_refspec_stale_tracking_ref` and `test_root_gate_ignores_stale_tracking_ref`.

**D4 — rule commits manufactured divergence on behind branches.** The updater created rule commits without first fetching the consuming repo's branch state, so a strictly-behind local branch gained a commit on a stale base and became unpublishable for no reason. **Disposition: fixed in 579ce6c** — `catch_up()` (ls-remote sha + fetch + `merge --ff-only` when strictly behind) runs in update_target's worktree and on the current-branch path before any rule commit; ff failure lands in the existing error path; ahead/diverged proceed unchanged; all push-safety restrictions untouched. Pinned by `test_behind_origin_ff_then_pushed`.

**D5 — review evidence reconciliation.** The committed review record predated fix rounds 1-3 and carried no dispositions. **Disposition: this commit** — earlier findings (CR-01, WR-01/02, IN-01..05) annotated with their resolution commits above; this section records the round-3 findings.

**Round-3 verification (executor):** fleet suite `python3 -m unittest discover -s tests -p test_fleet_update.py -v` 22/22; full suite `python3 -m unittest discover -s tests` green; `python3 gda.py check` OK; `git diff --quiet -- gda_fleet_update.sh gda_fleet_update.bat` clean. See the "Fix round 3" section of 261209-p8r-SUMMARY.md for per-commit detail.

### Owner-directed round 4 (verified defect)

**Pattern-matched ls-remote adopted a sibling branch's sha.** `git ls-remote --exit-code --heads origin <branch>` pattern-matches and also returns `refs/heads/feature/<branch>` — verified: with both refs present it returns two lines, `feature/main` first, so the first-field parse at all three probe sites (classify(), catch_up(), main()'s root gate — all new code from this PR) adopted `feature/main`'s sha, producing wrong classification, wrong lease expectations, wrong ff targets, and wrong root-gate approval/refusal. — _Owner-forwarded independent verification, 2026-12-10._

**Disposition: fixed in 9ea2dfb** — one `remote_head(repo, branch)` helper (DRY, one home per rule) queries the fully qualified `refs/heads/<branch>` and takes the sha only from the line whose reference name matches exactly; line order is never trusted. Pinned in 5981019 by three `feature/main`-present scenarios (classification/push, root gate pass, catch_up ff target); all three fail on the pre-fix code. The test helper `remote_sha()` carried the same blind spot and was fixed with it.

## Final status

All recorded findings are resolved: CR-01, WR-01/02, IN-01..05 (rounds 1-2: 236916b, 2122084, b56267c, 73e3582), the replace-ref root cause (round 2), D1-D5 of the PR #14 re-review (round 3: d31340f, 520e0be, 579ce6c, cac6f5f), and the round-4 exact-ref defect (9ea2dfb, 5981019). Verified locally by the executor on the fixed revision: fleet suite `python3 -m unittest discover -s tests -p test_fleet_update.py -v` 25/25; full suite `python3 -m unittest discover -s tests` Ran 99 tests, OK; `python3 gda.py check` OK; `git diff --quiet -- gda_fleet_update.sh gda_fleet_update.bat` clean; wrappers byte-identical. CI on the corrected revision is expected to pass but has not been run by the executor — no CI results are claimed here; the orchestrator pushes after independent verification.
