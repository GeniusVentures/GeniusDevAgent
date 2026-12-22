import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, NamedTuple, Optional, Set

from .common import unique_pairs
from .sources import parse_frontmatter


def _git_out(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=str(repo),
                                   stderr=subprocess.PIPE).decode("utf-8")


def _revision(repo: Path, value: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", value):
        raise ValueError("expected full commit SHA: " + value)
    return _git_out(repo, "rev-parse", "--verify", value + "^{commit}").strip()


def _git_paths(repo: Path, *args: str) -> Set[str]:
    return set(_git_out(repo, *args).rstrip("\0").split("\0")) - {""}


def _git_read(repo: Path, rev: str, path: str) -> str:
    return _git_out(repo, "show", rev + ":" + path)


def _task_folder(path: str) -> Optional[str]:
    parts = path.split("/")
    if len(parts) >= 4 and parts[0] == ".planning" and parts[1] in ("quick", "phases"):
        return "/".join(parts[:3])
    return None


def _is_final_review(path: str) -> bool:
    parts = path.split("/")
    if len(parts) != 4 or _task_folder(path) is None:
        return False
    _, kind, directory, name = parts
    if name == "REVIEW.md":
        return True
    # Match the task's native ID, not supporting *-REVIEW.md records.
    if kind == "quick":
        quick_id = re.match(r"([0-9]{6}-[0-9a-z]{3}|[0-9]+)(?:-|$)", directory)
        return bool(quick_id and name == quick_id[1] + "-REVIEW.md")
    phase_id = re.match(r"([0-9]+(?:\.[0-9]+)?)(?:-|$)", directory)
    if phase_id is None:
        return False
    major, dot, minor = phase_id[1].partition(".")
    return name in (phase_id[1] + "-REVIEW.md", major.zfill(2) + dot + minor + "-REVIEW.md")


def _engine(value: str, field: str) -> str:
    parts = [part.strip() for part in value.split("/")]
    if len(parts) != 2 or not all(parts):
        raise ValueError(field + " must be <engine>/<model>")
    return parts[0].lower()


def _base_reviewers(repo: Path, rev: str) -> Set[str]:
    # Independence is granted by the trusted base config, never by the head under review.
    proc = subprocess.run(["git", "show", rev + ":.planning/config.json"],
                          cwd=str(repo), capture_output=True)
    if proc.returncode != 0:
        return set()
    try:
        config = json.loads(proc.stdout.decode("utf-8"), object_pairs_hook=unique_pairs)
        listed = config["review"]["default_reviewers"]
    except ValueError:
        # Includes duplicate JSON keys: a malformed base config must not authorize.
        raise ValueError("malformed base reviewer configuration")
    except KeyError:
        return set()
    except TypeError:
        raise ValueError("malformed base reviewer configuration")
    # Validate the whole list: one malformed member authorizes nothing.
    if not isinstance(listed, list) or \
            any(not isinstance(x, str) or not x.strip() for x in listed):
        raise ValueError("malformed base reviewer configuration")
    return {x.strip().lower() for x in listed}


class _EvidenceContext(NamedTuple):
    repo: Path
    base: str
    head: str
    policy: str
    allowed: Set[str]
    reviews: Set[str]


def _validate_review_record(ctx: _EvidenceContext, record: str,
                            meta: Dict[str, str], body: str) -> None:
    reviewer = _engine(meta.get("reviewer", ""), record + ": reviewer")
    implementer = _engine(meta.get("implementer", ""), record + ": implementer")
    if reviewer not in ctx.allowed:
        raise ValueError(record + ": reviewer engine not in base review.default_reviewers")
    if reviewer == implementer:
        raise ValueError(record + ": reviewer engine equals implementer engine")
    if meta.get("gate_verdict") != "APPROVED" or meta.get("status") in ("blocked", "issues_found"):
        raise ValueError(record + ": review gate not approved")
    if meta.get("reviewed_base") != ctx.base or meta.get("policy_revision") != ctx.policy:
        raise ValueError(record + ": stale base or policy")
    if meta.get("reasoning_effort") not in ("low", "medium", "high", "xhigh"):
        raise ValueError(record + ": missing/invalid reasoning effort")
    for field in ("architecture_memory", "architecture_review", "consistency_review",
                  "invocation_evidence"):
        if not meta.get(field, "").strip():
            raise ValueError(record + ": missing " + field + " evidence reference")
    if not body.strip():
        raise ValueError(record + ": empty review body")
    reviewed = _revision(ctx.repo, meta.get("reviewed_revision", ""))
    if subprocess.call(["git", "merge-base", "--is-ancestor", reviewed, ctx.head],
                       cwd=str(ctx.repo), stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL) != 0:
        raise ValueError(record + ": reviewed revision not an ancestor of head")
    after = _git_paths(ctx.repo, "diff", "--no-renames", "--name-only", "-z", reviewed, ctx.head)
    if after - ctx.reviews:
        raise ValueError(record + ": reviewed content changed after approval")


def gsd_evidence(repo: Path, base: str, head: str, policy: str) -> int:
    """Check committed PR evidence from Git objects, without executing candidate code."""
    try:
        base, head = _revision(repo, base), _revision(repo, head)
        allowed = _base_reviewers(repo, base)
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", policy):
            raise ValueError("expected full approved policy SHA")
        changed = _git_paths(repo, "diff", "--no-renames", "--name-only", "-z", base + "..." + head)
        if not changed:
            raise ValueError("empty PR diff")
        dirs = {_task_folder(p) for p in changed if _task_folder(p)}
        reviews = {p for p in changed if _is_final_review(p)}
        if not dirs or not reviews:
            raise ValueError("no committed GSD task review evidence in PR")
        ctx = _EvidenceContext(repo, base, head, policy, allowed, reviews)
        for directory in sorted(dirs):
            tracked = _git_paths(repo, "ls-tree", "-r", "--name-only", "-z", head, "--", directory)
            plan = {p for p in tracked if p.endswith("-PLAN.md") or p.endswith("/PLAN.md")}
            summary = {p for p in tracked if p.endswith("-SUMMARY.md") or p.endswith("/SUMMARY.md")}
            candidates = sorted(p for p in reviews & tracked if _task_folder(p) == directory)
            if not plan or not summary or not candidates:
                raise ValueError(directory + ": missing PLAN, SUMMARY or changed REVIEW")
            if not all(_git_read(repo, head, p).strip() for p in plan | summary):
                raise ValueError(directory + ": empty PLAN or SUMMARY")
            for record in candidates:
                meta, body = parse_frontmatter(_git_read(repo, head, record))
                _validate_review_record(ctx, record, meta, body)
        print("gsd evidence: committed review records present and revision-bound; semantic/independent review still required")
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print("gsd evidence: {}".format(exc), file=sys.stderr)
        return 1
