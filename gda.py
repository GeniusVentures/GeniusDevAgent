#!/usr/bin/env python3
"""GeniusDevAgent: install shared GNUS skills, agents and rules."""
import argparse
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent
RULE_SECTIONS = ("core", "cpp")


def parse_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing frontmatter")
    for end in range(1, len(lines)):
        if lines[end].strip() == "---":
            break
    else:
        raise ValueError("unclosed frontmatter")
    meta = {}  # type: Dict[str, str]
    for line in lines[1:end]:
        if line[:1] in (" ", "\t") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key.strip()] = value
    return meta, "".join(lines[end + 1:])


def _skills_in(base: Path) -> List[Path]:
    if not base.is_dir():
        return []
    return sorted(p for p in base.iterdir() if p.is_dir())


def skill_dirs(root: Path, gsm: bool) -> List[Path]:
    dirs = _skills_in(root / "skills")
    if gsm:
        dirs += _skills_in(root / "gsm" / "skills")
    return dirs


def agent_files(root: Path) -> List[Path]:
    base = root / "agents"
    return sorted(base.glob("*.md")) if base.is_dir() else []


def _check_meta(path: Path, root: Path, required: List[str], folder: Optional[str]) -> List[str]:
    label = path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)
    try:
        meta, _ = parse_frontmatter(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return ["{}: {}".format(label, exc)]
    errors = ["{}: missing {}".format(label, key) for key in required if not meta.get(key)]
    if folder is not None and meta.get("name") and meta["name"] != folder:
        errors.append("{}: name '{}' must equal folder '{}'".format(label, meta["name"], folder))
    return errors


def check(root: Path) -> List[str]:
    errors = []  # type: List[str]
    for skill in skill_dirs(root, True):
        md = skill / "SKILL.md"
        if not md.is_file():
            errors.append("{}: missing SKILL.md".format(skill.relative_to(root).as_posix()))
            continue
        errors += _check_meta(md, root, ["name", "description"], skill.name)
    for agent in agent_files(root):
        errors += _check_meta(agent, root, ["name", "description"], None)
    for section in RULE_SECTIONS:
        rule = root / "rules" / (section + ".md")
        if not rule.is_file() or not rule.read_text(encoding="utf-8").strip():
            errors.append("rules/{}.md: missing or empty rule section '{}'".format(section, section))
    return errors


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="gda.py")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="validate this repo")
    args = parser.parse_args(argv)
    if args.command == "check":
        errors = check(ROOT)
        for error in errors:
            print(error, file=sys.stderr)
        return 1 if errors else 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
