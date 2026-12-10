# Addendum — Quick Task 261209-p8r: Fix Round 1 (post-execution adversarial findings)

**Date:** 2026-12-10
**Supplements:** 261209-p8r-PLAN.md (rev 2, sha256 `c2aea59d…`, unchanged and still hash-verifiable)
**Trigger:** Deep code review + adversarial panel (4 lenses, refutation-tested, 11 agents) run after execution found five confirmed defects in the predicate design specified by the plan's Task 1 step 1f/step 2. The executor implemented the plan faithfully; the gaps were design gaps in the plan, not implementation errors.

## Confirmed findings → fixes (commits 236916b fix, 2122084 tests)

| ID | Severity (dedup) | Finding | Root-cause fix | Pinning test(s) |
|---|---|---|---|---|
| F1 (panel ×2 + reviewer CR-01) | Critical | Default rename detection hides the source path of `git mv <file> AGENTS.md` in both enumeration commands → arbitrary deletion published as AGENTS.md-only | `--no-renames` on both `git log` and `git diff` enumeration | T1 rename fixture |
| F2 (panel) | Critical | Enumeration ran `check=False`; rc≠0 (damaged/partial object store) made partial stdout the file set → unreviewed range pushed, exit 0 | Fail closed: nonzero enumeration rc → "enumerate-failed" → failed category, never pushed | T2 monkeypatched enumeration |
| F3 (panel ×2) | Critical | Merge commits enumerate no paths; add-in-M1/remove-in-M2 nets to zero in the aggregate diff → smuggled content ships in pushed history | `--diff-merges=first-parent` on the log half (git ≥ 2.31 floor noted in code) so each merge lists its diff vs first parent | T3 paired-merge fixture |
| F4 (panel) | Warning | No lease between classify's fetch and the push: a concurrent remote rewind re-publishes never-analyzed commits as a fast-forward | classify returns the fetched tip; publish pushes `--force-with-lease=refs/heads/<branch>:<tip>` — compare-and-swap, never a force push; refusal → failed, never retried | T4 deterministic interposition at the fetch call |
| F5 (panel + reviewer IN-01/02/04) | Info | Summary conflated repo and branch failures; commits count omitted working-branch commits; root gate could traceback; fetch-failed print mismatch; `text=True` decode risk on cp1252 with `-z` parsing | Separate repo/branch failure numbers; count all commits; `check=False` + clean `parser.error` at the gate; shared failure reason string; `errors="replace"` in `run()` (required by the new NUL-split parsing) | T7 summary assertions + de-vacuated per-branch asserts |

Reviewer test-gap warnings WR-01 (fetch-failure → non-zero exit untested) and WR-02 (CLAUDE.md-only commit blocking untested) → T6 and T5 respectively.

## Executor deviations (accepted)

1. T7 hook-rejection scenario pins 0 repo failures + 2 failed branches (the honest separate-numbers contract; counting it as a repo failure would recreate the conflation F5 removes). The 1-repo-failure number is pinned by the worktree-conflict test.
2. Lease-test interposition initially compared unresolved paths (`/var` vs `/private/var` on macOS); fixed test-side. Production lease refusal independently verified against a scratch bare origin.

## Independent verification (orchestrator, 2026-12-10)

- Full suite `&&`-chained with `gda.py check` and wrapper diff gate: exit 0 (executor: 91/91 OK).
- Newline-filename probe (scratch repo): a file named `"AGENTS.md\n"` does **not** collide with the allowed name — the non-`-z` diff half emits git's C-quoted form (`"AGENTS.md\n"` with quote characters) and the `-z` log half carries raw bytes; both block in the safe direction. Class verified not exploitable; no fix required.
- Round-2 adversarial panel (2 lenses + refuters, 5 agents): **one root cause confirmed end-to-end with two consequences** — see "Fix round 2" below.

## Fix round 2 — replace-ref neutrality (commits pending in executor round)

**Root cause (both lenses found it independently; both refuters confirmed with end-to-end PoCs against the real script):** `run()` spawns git with inherited environment, so `refs/replace/*` is honored. classify() analyzes *replaced* (sanitized) objects while publish() pushes the ref that stores the *real* SHA — git sends real unreviewed objects as an ordinary fast-forward (PoC: exit 0, `main: pushed`, origin tree gained `evil.py`). Consequence 2: because `--force-with-lease` authorizes non-FF updates, a faked "ahead" ancestry under replace refs turns the push into an authorized **rewind** of origin/main, silently deleting reviewed work on any origin that accepts forced updates.

**Fix:** `GIT_NO_REPLACE_OBJECTS=1` in run()'s env — one spawn point, total coverage (enumeration, ancestry, worktree checkouts, status/ls-files, and gda.py's child git calls via env inheritance). Restored invariant: **the updater analyzes exactly the objects it publishes**; with real-object ancestry a lease-satisfied push is always a genuine fast-forward (local is a verified descendant of the leased tip — the lease can only reject, never authorize a rewind). Pinned by a replace-ref fixture test that fails if the env var is removed.

**Threat-model boundary (recorded deliberately):** the updater's contract defends the *content* contract (unreviewed content never published) against content-level manipulation — renames, merge resolutions, netting, replace refs. It does NOT defend against a hostile checkout *configuration* (`.git/config` aliases, hooks, `insteadOf` redirections): any client-side git invocation in a repo whose `.git` an adversary controls can be subverted, and no flag set closes that class. Operating the updater requires the same trust in the fleet checkouts as running any git command there. Deliberate replace-ref *planting* falls on this boundary too; the env fix is justified primarily by the accidental case — a leftover debugging `git replace` silently decoupling analysis from publication.

## Contract deltas introduced by this round

- classify() return: `(state, detail, tip)` (tip = fetched `refs/remotes/origin/<branch>` sha; state adds `enumerate-failed`).
- publish(): lease-guarded push; refusal is a failure, never retried.
- Summary line reports repo failures and branch failures as separate numbers; commits count includes working-branch commits.
- These enforce the existing locked decision D-01 (files-based predicate) against evasions; no decision change.
