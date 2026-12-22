#!/usr/bin/env python3
"""Update managed GDA rules in local repos and propagate to main/develop."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import NamedTuple, Optional

MESSAGE = "chore: update shared GeniusDevAgent rules"
MARKER = b"<!-- gda:rules:start"
SUCCESS_STATES = {"current", "committed", "cherry-picked", "updated directly"}
PUSHABLE_FILES = {"AGENTS.md"}


def run(args, cwd, check=True):
    # Invariant: the updater must analyze exactly the objects it publishes.
    # refs/replace/* would decouple them — log/diff/merge-base would judge
    # sanitized commits while the push sends the real ones — so every git
    # process (and every child, including worktree checkouts and gda.py)
    # runs with replace refs inert. With real-object ancestry a
    # lease-satisfied push is always a genuine fast-forward: local is a
    # verified descendant of the leased tip, so the lease can only reject
    # a moved remote, never authorize a rewind. errors="replace" is
    # required by the NUL-split -z parsing in classify(): undecodable
    # bytes would raise UnicodeDecodeError (a ValueError), which main()
    # does not catch.
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True,
                            errors="replace",
                            env=dict(os.environ, GIT_NO_REPLACE_OBJECTS="1"))
    if check and result.returncode:
        raise RuntimeError((result.stderr or result.stdout).strip() or str(args))
    return result


def git(repo, *args, check=True):
    return run(["git", *args], repo, check=check)


def gda(root, repo, action, *args, check=True):
    return run([sys.executable, str(root / "gda.py"), "rules", action,
                str(repo), *args], root, check=check)


def remote_head(repo, branch):
    """Return (probe, sha) for origin's refs/heads/<branch>, exactly.

    A bare <branch> pattern would also match siblings such as
    refs/heads/feature/<branch> and list them first, so the probe uses
    the fully qualified ref and the sha is taken only from the line
    whose reference name equals refs/heads/<branch> exactly; line order
    is never trusted. sha is None when no such line was listed.
    """
    probe = git(repo, "ls-remote", "--exit-code", "origin", "refs/heads/" + branch, check=False)
    sha = None
    for line in probe.stdout.splitlines():
        fields = line.split()
        if len(fields) == 2 and fields[1] == "refs/heads/" + branch:
            sha = fields[0]
    return probe, sha


def repos_under(root):
    for path, dirs, files in os.walk(root):
        repo = Path(path)
        found = ".git" in dirs or ".git" in files
        dirs[:] = sorted(d for d in dirs if d not in {".git", ".venv", "node_modules"}
                         and not (repo / d).is_symlink())
        if found:
            superproject = git(repo, "rev-parse", "--show-superproject-working-tree", check=False)
            if superproject.returncode == 0 and superproject.stdout.strip():
                dirs[:] = []
            elif superproject.returncode == 0:
                yield repo


def managed(root, repo):
    agents = repo / "AGENTS.md"
    if not agents.is_file() or agents.is_symlink() or MARKER not in agents.read_bytes():
        return False
    git(repo, "ls-files", "--error-unmatch", "--", "AGENTS.md")
    if git(repo, "status", "--porcelain", "--", "AGENTS.md").stdout.strip():
        raise RuntimeError("AGENTS.md has uncommitted changes")
    gda(root, repo, "check")
    return True


def commit_rules(repo, source=None):
    if git(repo, "diff", "--quiet", "HEAD", "--", "AGENTS.md", check=False).returncode == 0:
        return None
    args = ["commit", "--only", "-m", MESSAGE]
    if source:
        args += ["-m", "(cherry picked from commit {})".format(source)]
    git(repo, *args, "--", "AGENTS.md")
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def catch_up(repo, branch):
    """Fast-forward branch to origin's tip when it is strictly behind.

    Runs in a checkout of branch, before any rule commit is created, so
    the commit lands on the current remote base instead of manufacturing
    divergence. The remote tip comes from ls-remote by sha (never the
    tracking ref); an unreachable or absent remote is left to publish().
    An ff that cannot complete raises and lands in the existing error
    path; ahead or diverged branches proceed unchanged.
    """
    probe, remote_sha = remote_head(repo, branch)
    if probe.returncode or not remote_sha or git(repo, "fetch", "origin", branch,
                                                 check=False).returncode:
        return
    local_sha = git(repo, "rev-parse", "HEAD").stdout.strip()
    if local_sha != remote_sha and not git(repo, "merge-base", "--is-ancestor", local_sha,
                                           remote_sha, check=False).returncode:
        git(repo, "merge", "--ff-only", remote_sha)


def update_target(root, repo, branch, source):
    if git(repo, "show-ref", "--verify", "--quiet", "refs/heads/" + branch,
           check=False).returncode:
        return "absent"
    with tempfile.TemporaryDirectory(prefix="gda-fleet-") as folder:
        wt = Path(folder) / "checkout"
        git(repo, "worktree", "add", "--quiet", str(wt), branch)
        try:
            if not managed(root, wt):
                return "no managed rules"
            catch_up(wt, branch)
            if gda(root, wt, "check", "--latest", check=False).returncode == 0:
                return "current"
            gda(root, wt, "update")
            expected = (wt / "AGENTS.md").read_bytes()
            git(wt, "restore", "--source=HEAD", "--", "AGENTS.md")
            if source:
                picked = git(wt, "cherry-pick", "--no-commit", source, check=False)
                if picked.returncode == 0 and (wt / "AGENTS.md").read_bytes() == expected:
                    gda(root, wt, "check", "--latest")
                    commit_rules(wt, source)
                    return "cherry-picked"
                git(wt, "cherry-pick", "--quit", check=False)
                git(wt, "reset", "--hard", "HEAD")
            gda(root, wt, "update")
            gda(root, wt, "check", "--latest")
            commit_rules(wt)
            return "updated directly"
        finally:
            git(repo, "worktree", "remove", "--force", str(wt))


class Classification(NamedTuple):
    state: str
    detail: object
    remote_sha: Optional[str]
    local_sha: Optional[str]


def classify(repo, branch):
    """Return a Classification (state, detail, remote_sha, local_sha) for branch vs origin.

    state is one of "remote-absent", "fetch-failed", "enumerate-failed",
    "current", "ahead", "behind" or "diverged". detail is the sorted list
    of files touched by unpushed commits for "ahead", the git error text
    for "fetch-failed" and "enumerate-failed", and None otherwise.
    remote_sha is the authoritative origin sha from ls-remote — never the
    refs/remotes/* tracking ref, which a restricted remote.origin.fetch
    refspec leaves stale — and local_sha the validated local commit;
    either is None when unknown.
    """
    probe, remote_sha = remote_head(repo, branch)
    if probe.returncode == 2:
        return Classification("remote-absent", None, None, None)
    if probe.returncode:
        return Classification("fetch-failed", probe.stderr.strip(), None, None)
    if remote_sha is None:
        return Classification("fetch-failed",
                              probe.stderr.strip() or "ls-remote listed no exact ref",
                              None, None)
    fetch = git(repo, "fetch", "origin", branch, check=False)
    if fetch.returncode:
        return Classification("fetch-failed", (fetch.stderr or fetch.stdout).strip(),
                              remote_sha, None)
    if git(repo, "show-ref", "--verify", "--quiet", "refs/heads/" + branch,
           check=False).returncode:
        return Classification("diverged", None, remote_sha, None)
    local_sha = git(repo, "rev-parse", "refs/heads/" + branch).stdout.strip()
    if local_sha == remote_sha:
        return Classification("current", None, remote_sha, local_sha)
    ahead = not git(repo, "merge-base", "--is-ancestor", remote_sha, local_sha,
                   check=False).returncode
    behind = not git(repo, "merge-base", "--is-ancestor", local_sha, remote_sha,
                     check=False).returncode
    if ahead and not behind:
        span = remote_sha + ".." + local_sha
        # --no-renames: rename detection would hide the source path of a
        # git mv into AGENTS.md. --diff-merges=first-parent (git >= 2.31):
        # list each merge's diff against its first parent so paired merges
        # that add and remove a file cannot net out of the per-commit half.
        names = git(repo, "log", "-z", "--format=", "--name-only", "--no-renames",
                    "--diff-merges=first-parent", span, check=False)
        aggregate = git(repo, "diff", "--name-only", "--no-renames", span, check=False)
        if names.returncode or aggregate.returncode:
            reason = (names.stderr or aggregate.stderr).strip() or "enumeration failed"
            return Classification("enumerate-failed", reason, remote_sha, local_sha)
        touched = set(names.stdout.split("\0"))
        touched |= set(aggregate.stdout.splitlines())
        return Classification("ahead", sorted(path for path in touched if path),
                              remote_sha, local_sha)
    if behind and not ahead:
        return Classification("behind", None, remote_sha, local_sha)
    return Classification("diverged", None, remote_sha, local_sha)


def lease_push(cwd, branch, sha, tip):
    """Publish exactly the validated object, or nothing.

    The src refspec is the sha classify analyzed, not the mutable branch
    ref, so commits added after validation stay local. The lease is a
    compare-and-swap on the analyzed remote tip, not a force push: it
    refuses when origin moved after ls-remote, so never-analyzed commits
    cannot be published over a rewind.
    """
    return git(cwd, "push", "--force-with-lease=refs/heads/" + branch + ":" + tip,
               "origin", sha + ":refs/heads/" + branch, check=False)


def rejection_reason(push):
    """First line of a rejected push's stderr or stdout, else a fallback."""
    lines = (push.stderr or push.stdout).strip().splitlines()
    return lines[0] if lines else "push rejected"


def sparse_rules_checkout(wt):
    """Configure wt's worktree-local sparse checkout and populate /AGENTS.md only."""
    git(wt, "config", "--worktree", "core.sparseCheckout", "true")
    git(wt, "config", "--worktree", "core.sparseCheckoutCone", "false")
    patterns = Path(git(wt, "rev-parse", "--git-path", "info/sparse-checkout").stdout.strip())
    if not patterns.is_absolute():
        patterns = wt / patterns
    patterns.parent.mkdir(parents=True, exist_ok=True)
    patterns.write_bytes(b"/AGENTS.md\n")
    git(wt, "read-tree", "-mu", "HEAD")


def restore_worktree_config(repo, prior):
    """Restore extensions.worktreeConfig to its previous value, or unset it."""
    if prior.returncode == 0:
        git(repo, "config", "extensions.worktreeConfig", prior.stdout.strip())
    else:
        git(repo, "config", "--unset", "extensions.worktreeConfig", check=False)


def remote_update(root, repo, branch, tip):
    """Rebuild the rules-only update on origin's tip and lease-push it.

    A diverged branch still owes origin the rules update, but publishing
    the local history is never allowed, so the update is regenerated on
    the exact sha classify() analyzed — inside a throwaway detached
    worktree whose worktree-local non-cone sparse checkout populates only
    the root AGENTS.md, never a full checkout. extensions.worktreeConfig
    lives in the shared config file, so its previous value is restored
    afterwards and the developer's own sparse settings are never touched.

    Returns one of "pushed" (with the new short sha), "current" (remote
    rules already up to date), "unmanaged", "conflict" (hand-edited or
    dirty remote rules), or "rejected" (remote moved after the fetch).
    """
    prior = git(repo, "config", "--get", "extensions.worktreeConfig", check=False)
    with tempfile.TemporaryDirectory(prefix="gda-fleet-remote-") as folder:
        wt = Path(folder) / "remote"
        git(repo, "worktree", "add", "--quiet", "--detach", "--no-checkout", str(wt), tip)
        try:
            git(repo, "config", "extensions.worktreeConfig", "true")
            sparse_rules_checkout(wt)
            try:
                if not managed(root, wt):
                    return "unmanaged", None
            except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
                return "conflict", str(exc)
            if gda(root, wt, "check", "--latest", check=False).returncode == 0:
                return "current", None
            gda(root, wt, "update")
            gda(root, wt, "check", "--latest")
            new = commit_rules(wt)
            if new is None:
                return "current", None
            # Publish only a direct rules-only child of the analyzed tip:
            # anything else means the checkout or the commit strayed.
            if git(wt, "rev-list", "--parents", "-n", "1", new).stdout.split() != [new, tip]:
                raise RuntimeError("remote update is not a direct child of the fetched tip")
            files = git(wt, "diff", "--name-only", "--no-renames", tip, new).stdout.split()
            if files != ["AGENTS.md"]:
                raise RuntimeError("remote update touches: " + ", ".join(files))
            push = lease_push(wt, branch, new, tip)
            if push.returncode:
                return "rejected", rejection_reason(push)
            return "pushed", new[:12]
        finally:
            git(repo, "worktree", "remove", "--force", str(wt), check=False)
            restore_worktree_config(repo, prior)


REMOTE_LABELS = {"current": "already current", "unmanaged": "no managed rules"}


class Plan(NamedTuple):
    action: str  # "current", "push", "failed", "divergent" or "remote"
    reason: Optional[str]  # text for the failed/divergent lines; None otherwise


def decide(status):
    """Map a classification onto the publishing action and reason text.

    Pure lookup: no git call, no output. "remote" publishes by rebuilding
    the rules update on origin's tip, because the local history is not
    allowed to be published.
    """
    if status.state == "current":
        return Plan("current", None)
    if status.state == "ahead":
        others = sorted(set(status.detail) - PUSHABLE_FILES)
        if not others:
            return Plan("push", None)
        return Plan("remote", "unpushed commits touch: {}".format(", ".join(others)))
    if status.state in ("fetch-failed", "enumerate-failed"):
        return Plan("failed", status.detail or status.state.replace("-", " "))
    if status.state == "remote-absent":
        return Plan("divergent", "origin has no such branch; not publishing full history")
    if status.state == "behind":
        return Plan("divergent", "behind origin")
    return Plan("remote", "diverged from origin")


def act(root, repo, branch, status, plan):
    """Carry out the plan's git work: the lease push or the remote rebuild.

    Returns the push result for "push", the (outcome, note) pair from
    remote_update for "remote", and None when there is nothing to do.
    """
    if plan.action == "push":
        return lease_push(repo, branch, status.local_sha, status.remote_sha)
    if plan.action == "remote":
        # The divergent local history stays local, but origin still owes
        # the rules update: rebuild it on the fetched remote tip — never
        # from local commits.
        try:
            return remote_update(root, repo, branch, status.remote_sha)
        except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
            return "failed", str(exc)
    return None


def report_outcome(repo, branch, plan, done, report):
    """Print the outcome and record it in report: the only step of
    publish() that prints or appends to the report."""
    if plan.action == "current":
        report["current"].append((repo, branch))
        print("  {}: current (nothing to push)".format(branch), flush=True)
        return
    if plan.action == "push":
        if done.returncode:
            reason = rejection_reason(done)
            report["failed"].append((repo, branch, reason))
            print("  {}: failed ({})".format(branch, reason), file=sys.stderr, flush=True)
        else:
            report["pushed"].append((repo, branch))
            print("  {}: pushed".format(branch), flush=True)
        return
    if plan.action == "failed":
        report["failed"].append((repo, branch, plan.reason))
        print("  {}: failed ({})".format(branch, plan.reason), file=sys.stderr, flush=True)
        return
    if plan.action == "divergent":
        report["divergent"].append((repo, branch))
        print("  {}: divergent ({})".format(branch, plan.reason), flush=True)
        return
    # The divergence and the remote result are reported separately: the
    # branch is always counted divergent, and the remote outcome also
    # lands in pushed/current/failed ("no managed rules" adds only the
    # divergence).
    report["divergent"].append((repo, branch))
    outcome, note = done
    label = REMOTE_LABELS.get(outcome, outcome)
    if note:
        label += " ({})".format(note.splitlines()[0])
    if outcome == "pushed":
        report["pushed"].append((repo, branch))
    elif outcome == "current":
        report["current"].append((repo, branch))
    elif outcome != "unmanaged":
        report["failed"].append((repo, branch, label))
    print("  {}: divergent ({}); origin {}: {}".format(branch, plan.reason, branch, label),
          flush=True)


def publish(root, repo, branch, report):
    """Push branch to origin when it is provably safe to publish."""
    status = classify(repo, branch)
    plan = decide(status)
    done = act(root, repo, branch, status, plan)
    report_outcome(repo, branch, plan, done, report)


def update_repo(root, repo, report):
    if not managed(root, repo):
        return
    branch = git(repo, "symbolic-ref", "--quiet", "--short", "HEAD").stdout.strip()
    for state in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge",
                  "rebase-apply", "sequencer"):
        if (repo / git(repo, "rev-parse", "--git-path", state).stdout.strip()).exists():
            raise RuntimeError("Git operation in progress: " + state)
    print("\n{} [{}]".format(repo, branch), flush=True)
    catch_up(repo, branch)
    source = None
    if gda(root, repo, "check", "--latest", check=False).returncode:
        gda(root, repo, "update")
        gda(root, repo, "check", "--latest")
        source = commit_rules(repo)
    print("  {}: {}".format(branch, source[:12] if source else "current"), flush=True)
    states = {}
    if source:
        report["committed"].append((repo, branch, source[:12]))
    if branch in ("main", "develop"):
        states[branch] = "committed" if source else "current"
    errors = []
    for target in ("develop", "main"):
        if target != branch:
            try:
                state = update_target(root, repo, target, source)
                states[target] = state
                print("  {}: {}".format(target, state), flush=True)
                if state in ("cherry-picked", "updated directly"):
                    sha = git(repo, "rev-parse", target).stdout.strip()
                    report["committed"].append((repo, target, sha[:12]))
            except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
                errors.append("{}: {}".format(target, exc))
    for target in ("main", "develop"):
        if states.get(target) in SUCCESS_STATES:
            publish(root, repo, target, report)
    if errors:
        raise RuntimeError("; ".join(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path, default=Path(".."))
    parser.add_argument("--gda", type=Path, default=Path(__file__).resolve().parent,
                        help="GeniusDevAgent checkout")
    args = parser.parse_args()
    root, fleet = args.gda.resolve(), args.folder.resolve()
    if not (root / "gda.py").is_file() or not fleet.is_dir():
        parser.error("provide a GeniusDevAgent checkout and a valid scan folder")
    if git(root, "symbolic-ref", "--short", "HEAD").stdout.strip() != "main":
        parser.error("use the approved GeniusDevAgent main checkout")
    if git(root, "status", "--porcelain", "--", "gda.py", "gdalib", "rules").stdout.strip():
        parser.error("GeniusDevAgent gda.py, gdalib/ or rules/ has uncommitted changes")
    root_tip, root_sha = remote_head(root, "main")
    if root_tip.returncode or not root_sha or \
            git(root, "rev-parse", "HEAD").stdout.strip() != root_sha:
        parser.error("GeniusDevAgent main is not at origin/main; "
                     "update the approved checkout first")
    report = {"committed": [], "pushed": [], "current": [], "divergent": [], "failed": []}
    repo_failures = 0
    for repo in repos_under(fleet):
        if repo.resolve() == root:
            continue
        try:
            update_repo(root, repo, report)
        except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
            print("SKIPPED/FAILED {}: {}".format(repo, exc), file=sys.stderr, flush=True)
            repo_failures += 1
    print("\nFinished. {} repo(s) skipped/failed; commits: {}, pushed: {}, current: {}, "
          "divergent: {}, failed branches: {}.".format(
              repo_failures, len(report["committed"]), len(report["pushed"]),
              len(report["current"]), len(report["divergent"]), len(report["failed"])))
    for repo, branch, reason in report["failed"]:
        print("failed push {}: {}: {}".format(repo, branch, reason), file=sys.stderr, flush=True)
    return int(repo_failures + len(report["failed"]) != 0)


if __name__ == "__main__":
    sys.exit(main())
