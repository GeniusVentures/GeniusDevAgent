import json
import sys
from pathlib import Path
from typing import Optional, Set, Tuple

from .common import unique_pairs, write_text

# Native GSD agent_skills registrations; keep project-specific settings intact.
GSD_SKILLS = {
    "gsd-planner": ("architecture-memory", "architecture-review", "gsd-consistency-review"),
    "gsd-plan-checker": ("architecture-memory", "architecture-review", "gsd-consistency-review"),
    # The executor builds; it does not review.
    "gsd-executor": ("architecture-memory",),
    "gsd-verifier": ("architecture-memory", "architecture-review", "gsd-consistency-review"),
    "gsd-code-reviewer": ("architecture-memory", "architecture-review", "gsd-consistency-review", "codex-review"),
}

_SKILL_PREFIXES = ("global:", ".claude/skills/", "./.claude/skills/", ".agents/skills/", "./.agents/skills/")


def _skill_aliases(names: Tuple[str, ...]) -> Set[str]:
    return {prefix + name for name in names for prefix in _SKILL_PREFIXES}


GSD_REVIEW_DEPTHS = ("quick", "standard", "deep")


def gsd_configure(repo: Path, check_only: bool = False, migrate: bool = False,
                  review_depth: Optional[str] = None) -> int:
    path = repo / ".planning" / "config.json"
    try:
        if not path.is_file() or not path.resolve().is_relative_to(repo.resolve()):
            raise ValueError("expected an existing project-local .planning/config.json")
        original = path.read_text(encoding="utf-8")
        config = json.loads(original, object_pairs_hook=unique_pairs)
        if not isinstance(config, dict):
            raise ValueError("GSD config must be an object")
        registrations = config.setdefault("agent_skills", {})
        if not isinstance(registrations, dict):
            raise ValueError("agent_skills must be an object")
        for agent, names in GSD_SKILLS.items():
            existing = registrations.setdefault(agent, [])
            if not isinstance(existing, list) or any(not isinstance(x, str) for x in existing):
                raise ValueError(agent + " skills must be a list of strings")
            if migrate and agent == "gsd-executor":
                # Undo what the old forced configure added; the executor does not review.
                existing = [x for x in existing
                            if x not in _skill_aliases(("architecture-review", "gsd-consistency-review"))]
            # Normalize known project-local aliases to global:; keep unrelated custom skills.
            kept = [x for x in existing if x not in _skill_aliases(names)]
            registrations[agent] = kept + ["global:" + name for name in names if "global:" + name not in kept]
        workflow = config.setdefault("workflow", {})
        review = config.setdefault("review", {})
        if not isinstance(workflow, dict) or not isinstance(review, dict):
            raise ValueError("workflow and review must be objects")
        models = review.setdefault("models", {})
        if not isinstance(models, dict):
            raise ValueError("review.models must be an object")
        # Fill missing keys only; explicit project settings win. GSD reads
        # workflow.code_review_depth as quick|standard|deep (default standard).
        models.setdefault("codex", "gpt-6.3-astra")
        review.setdefault("default_reviewers", ["codex"])
        depth = workflow.get("code_review_depth")
        if review_depth is not None:
            if review_depth not in GSD_REVIEW_DEPTHS:
                raise ValueError("invalid review depth: " + str(review_depth))
            workflow["code_review_depth"] = review_depth
        elif depth not in GSD_REVIEW_DEPTHS or (migrate and depth == "deep"):
            workflow["code_review_depth"] = "standard"
        if config == json.loads(original):
            print("gsd: configuration already current")
            return 0
        if check_only:
            print("gsd: configuration differs; run gsd configure" +
                  (" --migrate" if migrate else ""), file=sys.stderr)
            return 1
        write_text(path, json.dumps(config, indent=2, ensure_ascii=False) + "\n")
        print("gsd: configured {}".format(path))
        print("gsd: verify actual skill resolution and invocation in your installed GSD runtime")
        return 0
    except (OSError, ValueError) as exc:
        print("gsd: {}".format(exc), file=sys.stderr)
        return 1
