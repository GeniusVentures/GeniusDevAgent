# Quick Task 261209-p8r: Fleet updater auto-push — Research

**Researched:** 2026-12-10
**Domain:** git plumbing (fetch/classify/push safety), gda.py rules contract, unittest fixtures
**Confidence:** HIGH (all git semantics verified by experiment on git 2.50.1 Apple Git-155, in throwaway repos under /tmp; repo facts cited file:line)

<user_constraints>
## User Constraints (locked)

- **Push-safety predicate:** a branch is publishable only when it is a fast-forward of its origin counterpart AND every unpushed commit (`origin/<branch>..<branch>`) touches only `AGENTS.md`.
- **No new dependencies; Python 3.9+ standard library only** (`subprocess`/git CLI).
- Never push branches other than `main`/`develop`; no force-push; fetch-first remote state; separate reporting of local commits / pushes / already-current / divergent / failures; never publish unrelated commits.
</user_constraints>

## Summary

`gda_fleet_update.py` already owns the hard parts: managed-repo discovery, dirty/refusal checks, gda.py drives, worktree-based propagation to `main`/`develop`, and per-branch error capture. What is missing is a fetch/classify/push stage after the local commits exist. Verified git semantics support a clean design: plain `git fetch origin <branch>` updates the tracking ref (and force-updates on remote rewind), `git ls-remote --exit-code --heads` distinguishes "branch absent" (exit 2) from offline (exit 128), and the two `merge-base --is-ancestor` directions plus `rev-parse` equality classify equal/ahead/behind/diverged. Critically, the AGENTS.md-only predicate needs BOTH `git log -z --format= --name-only origin/B..B` (per-commit; catches reverted "secret" commits the aggregate diff hides) AND `git diff --name-only origin/B..B` (aggregate; catches merge-resolution-introduced files that no enumerated commit lists). A new `tests/test_fleet_update.py` can run everything offline against a bare file-path origin with a pre-receive hook for rejection tests, following the `test_gsd_evidence.py` git-fixture pattern; CI runs the suite on Windows py3.9 with `core.autocrlf=true`.

**Primary recommendation:** after `update_repo` succeeds, for each of `main`/`develop` (including the current branch when it is one of them): probe with `ls-remote`, `git fetch origin <branch>`, classify via rev-parse + is-ancestor pair, check both file lists ⊆ `{AGENTS.md}`, then `git push origin refs/heads/B:refs/heads/B` with `check=False` and report exit-1 pushes as failures (never retry).

## 1. gda.py rules contract (repo evidence)

| Command | Behavior | Exit codes |
|---|---|---|
| `gda.py rules check <repo>` | Verifies `AGENTS.md` block: markers parse, inner-text sha256 matches marker attr. Writes nothing. | 0 ok; 1 no/malformed block (gda.py:583-589), 1 hand-edit (gda.py:591-593) |
| `gda.py rules check --latest <repo>` | All of the above, plus marker's `commit=` attr must equal `_commit(root)` = `git rev-parse HEAD` in the GeniusDevAgent checkout (gda.py:103-105, 594-597) | adds 1 when block older than the clone |
| `gda.py rules update <repo>` | Re-renders ONLY the marker-fenced block from the checkout's `rules/*.md`, keeping the sections list from the existing marker; atomic write (tempfile + `os.replace`, gda.py:482-498, 564-580) | 0 ok; 1 broken markers (writes nothing) |

Notes: `rules` refuses the home folder and non-dirs (gda.py:806-811). "Latest" compares marker commit vs root HEAD — content is pinned by sha256 at render time; there is no direct content diff against `rules/`. `check` does not consider root git state (works on a non-git root with `commit=unknown`). This matters for test fixtures: the fixture root must be a real git repo whose HEAD matches the marker commit, or `check --latest` fails.

`gda_fleet_update.py` invokes these via `gda()` = `subprocess.run([sys.executable, root/gda.py, rules, action, repo, ...], cwd=root)` (gda_fleet_update.py:25-27), with `check=False` only for the `--latest` probes (lines 75, 106) and `check=True` (raises RuntimeError) for post-update verification (lines 83-84, 88-89, 108).

## 2. Git mechanics — verified by experiment (git 2.50.1, Apple Git-155)

All verified in throwaway bare-origin + clone repos under /tmp; real repo refs untouched.

**Fetch / remote state**
- `git fetch origin <branch>` DOES update `refs/remotes/origin/<branch>`: observed `bf067a1..c466ecd main -> origin/main` (FF) and `+ fd1b64e...bf067a1 main -> origin/main (forced update)` on remote rewind — plain fetch force-updates the tracking ref (configured refspec has leading `+`). The explicit form WITHOUT `+` (`refs/heads/B:refs/remotes/origin/B`) is REJECTED on rewind: `! [rejected] main -> origin/main (non-fast-forward)`, exit 1, ref unchanged. **Use plain `git fetch origin <branch>`** — remote state is authoritative.
- Remote branch absent: `git fetch origin B` → `fatal: couldn't find remote ref B`, exit 128. A stale `refs/remotes/origin/B` (branch deleted on remote) is NOT pruned by plain fetch, nor by `fetch --prune origin B`. **Existence probe: `git ls-remote --exit-code --heads origin B`** → exit 0 + `<sha>\trefs/heads/B` if present, **exit 2** if absent, exit 128 offline/bad path.
- Offline fetch: exit 128, `fatal: ... does not appear to be a git repository / Could not read from remote repository`.

**Classification of local B vs origin/B** (after a successful fetch)
```
local  = git rev-parse refs/heads/B          # guard with show-ref --verify --quiet first
remote = git rev-parse refs/remotes/origin/B
equal    : local == remote
ahead-FF : git merge-base --is-ancestor refs/remotes/origin/B refs/heads/B  -> exit 0
behind   : git merge-base --is-ancestor refs/heads/B refs/remotes/origin/B  -> exit 0
diverged : both exit 1                       # verified: both directions nonzero
```
`--is-ancestor` exits 1 for false (not 128). Equal implies both directions 0 — test equality first.

**Unpushed-commit file lists (the predicate)**
- Per-commit: `git log -z --format= --name-only refs/remotes/origin/B..refs/heads/B` → NUL-separated paths (`app.py\0AGENTS.md\0` observed). Commits touching AGENTS.md AND other files list both paths — predicate fails on any non-AGENTS.md path.
- Aggregate: `git diff --name-only refs/remotes/origin/B..refs/heads/B` → net paths.
- **Merge commits contribute NOTHING to `log --name-only` and to `diff-tree -r`** (verified: a merge with hand-resolved conflict listed no files per-commit; `diff-tree -m -r` on the merge lists per-parent diffs). The aggregate diff caught everything in the merge scenario.
- **Revert case (verified):** commits "update AGENTS.md" + "secret change to app.py" + "revert app.py" → aggregate diff shows ONLY `[AGENTS.md]` (looks safe) while per-commit log shows `[app.py]`. Pushing on aggregate alone would publish the unrelated commit's history — forbidden.
- **Conclusion (design rule): predicate = (per-commit log paths ∪ aggregate diff paths) ⊆ {AGENTS.md}.** Per-commit is required (reverted commits); aggregate is required (merge-resolution content).

**Push**
- `git push origin refs/heads/B:refs/heads/B` — no force possible (no flags). Up-to-date: exit 0, stdout `Everything up-to-date`.
- Non-FF rejection (behind or diverged): exit 1, stderr ` ! [rejected] B -> B (non-fast-forward)` (or `(fetch first)` when tracking is stale) + `error: failed to push some refs to '<url>'` + hints (`tip of your current branch is behind` / `remote contains work that you do not have locally`). Both shapes observed.
- Hook rejection (branch protection simulation): exit 1, `remote: <hook stderr>` lines + ` ! [remote rejected] B -> B (pre-receive hook declined)`. **Verified offline** with a `pre-receive` hook (exit 1, echo to stderr) in a bare file-path origin. GitHub's protected-branch wording is `(protected branch hook declined)` [ASSUMED — training; tests must use the pre-receive form].
- Pre-classify before pushing so "already current" never needs push-output parsing; an exit-1 push after a fresh fetch means concurrent remote movement → report, never retry.

**Worktrees (interaction with `update_target`, gda_fleet_update.py:69-93)**
- `git worktree add <path> B` where B is checked out anywhere (main worktree or another linked worktree): `fatal: 'B' is already used by worktree at '<resolved path>'`, exit 128 → already surfaces as the documented "branches checked out in other worktrees" failure (README.md:129). Note the message prints the RESOLVED path (`/private/tmp` on macOS) — don't string-match unresolved paths in tests.
- After `worktree remove`, pushing B is unimpeded. Pushing a branch that is checked out in a linked worktree is fine (destination is the bare origin; `receive.denyCurrentBranch` does not apply).
- Bare repo as `origin` for file-path remotes: fully functional for fetch/push/hooks with no network (entire experiment harness ran this way). Cloning an EMPTY bare repo warns and starts with zero commits — make the first commit in the initial clone and `git branch -M main` (works on any git; `git init -b main` needs git ≥ 2.28).

## 3. Test conventions (repo evidence)

- Command: `python -m unittest discover -s tests -v` (AGENTS.md; ci.yml:31). CI matrix: ubuntu-24.04/win-latest/macos-latest on py3.9 + ubuntu py3.13; Windows sets `core.autocrlf true` globally (ci.yml:18-26) — keep byte-level assertions newline-explicit (model: test_rules.py:106-123 CRLF tests).
- Structure: `tempfile.TemporaryDirectory` + `addCleanup` (test_rules.py:22-24); `sys.path.insert(0, parent)` + `import gda` (test_rules.py:9-10); shared `make_tree`/`write` helpers from test_check.py:10-21 (builds `skills/`, `gsm/skills/`, `agents/`, `rules/core.md`, `rules/cpp.md`); `run()` captures stdout+stderr into StringIO and returns `(code, output)` (test_rules.py:14-18); `mock.patch.object` for `_commit`, `_git`, `_write`, `os.replace` (test_rules.py:30, test_install.py:236,244,209,221).
- **Only existing git-repo fixture precedent: test_gsd_evidence.py:26-35** — `git init`, `git config user.name/user.email`, `git add . && git commit`, via `subprocess.check_output`. No existing test creates bare origins, worktrees, or second clones — `tests/test_fleet_update.py` is new ground but follows this pattern.
- Importing `gda_fleet_update` is safe (module level imports only; `main()` guarded, lines 1-9, 148-149). `gda()` shells out to `sys.executable <root>/gda.py` with `cwd=root` — the fixture root must contain a real `gda.py` (copy the repo's) AND be a git repo with committed `rules/` so `_commit(root)` and the `main()` guards (gda_fleet_update.py:131-134) behave. New revision-equality check must also hold: root HEAD == origin/main of the fixture root's own remote.
- No test file for the fleet updater exists today (verified: no `test_fleet*` under tests/).

## 4. Pitfalls / failure modes (each needs a distinct report or refusal)

1. **Remote branch absent** (repo/branch never pushed): pushing would publish the ENTIRE history. Detect via `ls-remote` exit 2 → report "remote branch absent", never push. (Predicate would also block — range = all commits — but classify first for honest reporting.)
2. **Offline/unreachable origin:** fetch/ls-remote exit 128 → per-repo failure, continue the fleet run (existing catch-and-count pattern, gda_fleet_update.py:139-143). Final line `"... No pushes performed."` (line 144) must be replaced with push-aware reporting.
3. **Stale tracking ref after remote deletion:** plain fetch does not prune — never trust `refs/remotes/origin/B` without a fresh successful fetch of that branch.
4. **Concurrent remote movement between fetch and push:** push exit 1 `! [rejected]` → report failure, never retry (locked; matches CI no-blind-rerun policy).
5. **Previously committed but unpushed rule updates + other unpushed commits:** predicate blocks publish when any unpushed commit touches files besides AGENTS.md → category "divergent/unpublishable, not pushed", local commits remain for the user's PR flow.
6. **Current branch is main (or develop):** `update_repo` commits directly on the checked-out branch (gda_fleet_update.py:106-109) and only propagates to the OTHER branch via worktree — that branch's push must go through the identical predicate.
7. **Branch checked out in another worktree:** `worktree add` fatal 128 (verified) → already a per-target error; must also suppress the push for that branch. Only push branches whose update reached a success state.
8. **gda.py check failure mid-run** (hand-edited block on a target branch): raises via `check=True` (lines 83-84, 88-89) → per-target failure already; no push.
9. **Root GeniusDevAgent revision check (new):** root must satisfy existing guards (on main, clean `gda.py`/`rules`, lines 131-134) AND, after fetching its origin, `git rev-parse HEAD == git rev-parse refs/remotes/origin/main` — otherwise blocks reference an unapproved commit; refuse the whole run before scanning the fleet.
10. **Exit-code hygiene:** `--is-ancestor` false = 1; push/fetch rejection = 1; fatal (offline, bad ref) = 128. `run()` in the script raises on any nonzero (lines 14-18) — push/fetch/classify calls must pass `check=False` and branch on returncode.

## 5. Code example — classify + predicate + push (verified commands)

```python
# After update_repo's local commits; only for branches main/develop.
def publishable(repo, branch):
    """Return (state, detail). Fetches first; never raises on git outcomes."""
    if git(repo, "ls-remote", "--exit-code", "--heads", "origin", branch,
           check=False).returncode == 2:
        return "remote-absent", None
    fetch = git(repo, "fetch", "origin", branch, check=False)
    if fetch.returncode:
        return "fetch-failed", (fetch.stderr or fetch.stdout).strip()
    remote = "refs/remotes/origin/" + branch
    if git(repo, "show-ref", "--verify", "--quiet", "refs/heads/" + branch,
           check=False).returncode or git(repo, "rev-parse", "--verify", "--quiet",
                                          remote, check=False).returncode:
        return "absent", None
    local = git(repo, "rev-parse", "refs/heads/" + branch).stdout.strip()
    tip = git(repo, "rev-parse", remote).stdout.strip()
    ahead = not git(repo, "merge-base", "--is-ancestor", remote,
                   "refs/heads/" + branch, check=False).returncode
    behind = not git(repo, "merge-base", "--is-ancestor", "refs/heads/" + branch,
                     remote, check=False).returncode
    if local == tip:
        return "current", None
    if ahead and not behind:
        range_ = remote + "..refs/heads/" + branch
        touched = set(git(repo, "log", "-z", "--format=", "--name-only",
                          range_).stdout.split("\0"))
        touched |= set(git(repo, "diff", "--name-only", range_).stdout.splitlines())
        return ("ahead", sorted(touched - {""}))  # push only if == ["AGENTS.md"]
    return "behind" if behind else "diverged", None

# Push (never forces): reject/absent refs handled by check=False + returncode.
pushed = git(repo, "push", "origin", "refs/heads/" + branch + ":refs/heads/" + branch,
             check=False)
# exit 0 -> pushed (or Everything up-to-date); exit 1 -> "! [rejected]"/"[remote rejected]"
# -> report failure, never retry. exit 128 -> fatal (offline).
```

## Package Legitimacy Audit

None — standard library only (`subprocess`, `argparse`, `pathlib`), per locked decision. No installs.

## Validation Architecture

- Framework: stdlib `unittest`; command `python -m unittest discover -s tests -v` (ci.yml:31). New file: `tests/test_fleet_update.py` (Wave 0 — none exists).
- Fixture sketch (imitate test_gsd_evidence.py:26-35 + make_tree): temp dir → bare origin (`git init --bare`, first clone, `git config user.*`, commit, `git branch -M main`, push) → fixture GeniusDevAgent root (copy repo `gda.py` + `make_tree` rules, git repo, own bare origin, HEAD == origin/main) → fleet repo (clone, AGENTS.md with marker via `gda.rules_add`, plus `main`/`develop`/`feature` branches) → invoke `gda_fleet_update` functions or `main()` with argv patched; simulate rejection with a `pre-receive` hook in the bare origin (verified offline).
- Coverage map: predicate pass → push happens (assert bare-origin ref advanced); mixed unpushed commit → no push; reverted secret commit → no push (aggregate-only diff would wrongly pass); merge-resolution file → no push; behind/diverged → reported; remote-absent → reported, no publish-all; hook rejection → failure reported; current-branch-on-main path pushes main through predicate; root != origin/main → run refused; offline remote → failure, fleet run continues.

## Assumptions Log

| # | Claim | Section | Risk if wrong |
|---|---|---|---|
| A1 | GitHub protected-branch push rejection prints `(protected branch hook declined)` | §2 Push | Cosmetic only; tests use verified pre-receive form |
| A2 | `git push` to unreachable remote exits 128 (fetch verified 128; push assumed same) | §2 | Misclassification of offline push vs rejection — mitigate by also checking stderr shape |
| A3 | `git init -b main` availability on all dev machines (git ≥ 2.28); `git branch -M main` is the safe fallback | §2/§3 | Test fixture flake on ancient git |

## Sources

- Repo: gda_fleet_update.py (full read), gda.py:94-105, 403-478, 564-599, 764-824; tests/test_rules.py:1-32; tests/test_install.py:1-36; tests/test_check.py:10-21; tests/test_gsd_evidence.py:23-35; README.md:104-139; ci.yml; AGENTS.md.
- Git semantics: local experiments on git 2.50.1 (Apple Git-155), scripts and raw transcripts at /tmp/gsd-quick-261209-p8r/gsx1_setup.sh, gsx2_redo.sh, gsx3_revert.sh (scratch repos deleted).
