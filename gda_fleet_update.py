#!/usr/bin/env python3
"""Update managed GDA rules in local repos and propagate to main/develop."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

MESSAGE = "chore: update shared GeniusDevAgent rules"
MARKER = b"<!-- gda:rules:start"


def run(args, cwd, check=True):
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if check and result.returncode:
        raise RuntimeError((result.stderr or result.stdout).strip() or str(args))
    return result


def git(repo, *args, check=True):
    return run(["git", *args], repo, check=check)


def gda(root, repo, action, *args, check=True):
    return run([sys.executable, str(root / "gda.py"), "rules", action,
                str(repo), *args], root, check=check)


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


def update_repo(root, repo):
    if not managed(root, repo):
        return
    branch = git(repo, "symbolic-ref", "--quiet", "--short", "HEAD").stdout.strip()
    for state in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge",
                  "rebase-apply", "sequencer"):
        if (repo / git(repo, "rev-parse", "--git-path", state).stdout.strip()).exists():
            raise RuntimeError("Git operation in progress: " + state)
    print("\n{} [{}]".format(repo, branch), flush=True)
    source = None
    if gda(root, repo, "check", "--latest", check=False).returncode:
        gda(root, repo, "update")
        gda(root, repo, "check", "--latest")
        source = commit_rules(repo)
    print("  {}: {}".format(branch, source[:12] if source else "current"), flush=True)
    errors = []
    for target in ("develop", "main"):
        if target != branch:
            try:
                print("  {}: {}".format(target, update_target(root, repo, target, source)), flush=True)
            except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
                errors.append("{}: {}".format(target, exc))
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
    if git(root, "status", "--porcelain", "--", "gda.py", "rules").stdout.strip():
        parser.error("GeniusDevAgent gda.py or rules/ has uncommitted changes")
    failures = 0
    for repo in repos_under(fleet):
        if repo.resolve() == root:
            continue
        try:
            update_repo(root, repo)
        except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
            print("SKIPPED/FAILED {}: {}".format(repo, exc), file=sys.stderr, flush=True)
            failures += 1
    print("\nFinished. {} repo(s) skipped/failed. No pushes performed.".format(failures))
    return int(failures != 0)


if __name__ == "__main__":
    sys.exit(main())
