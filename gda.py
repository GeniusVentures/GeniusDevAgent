#!/usr/bin/env python3
"""GeniusDevAgent: install shared GNUS skills, agents and rules."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Tuple

ROOT = Path(__file__).resolve().parent
RULE_SECTIONS = ("core", "cpp")
STATE = Path(".gda/state.json")
SKILL_TARGETS = (Path(".claude/skills"), Path(".agents/skills"))
# Folders that are never removed, even when empty.
KEEP_DIRS = (
    Path(".claude/skills"), Path(".agents/skills"), Path(".claude/agents"),
    Path(".codex/agents"), Path(".copilot/agents"),
)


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


def _git(args: List[str], cwd: Path) -> Tuple[int, str]:
    try:
        proc = subprocess.run(["git"] + args, cwd=str(cwd), stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, universal_newlines=True)
    except OSError as exc:
        return 1, str(exc)
    return proc.returncode, proc.stdout.strip()


def _commit(root: Path) -> str:
    code, out = _git(["rev-parse", "HEAD"], root)
    return out if code == 0 and out else "unknown"


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _lf(data: bytes) -> bytes:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    return text.replace("\r\n", "\n").encode("utf-8")


def desired_files(root: Path, home: Path, gsm: bool, env: Mapping[str, str]) -> Dict[Path, bytes]:
    files = {}  # type: Dict[Path, bytes]
    for skill in skill_dirs(root, gsm):
        for src in sorted(p for p in skill.rglob("*") if p.is_file()):
            rel = src.relative_to(skill)
            data = _lf(src.read_bytes())
            for target in SKILL_TARGETS:
                files[home / target / skill.name / rel] = data
    return files


def _rel(home: Path, path: Path) -> str:
    return path.relative_to(home).as_posix()


def _load_state(home: Path) -> Dict[str, object]:
    try:
        return json.loads((home / STATE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save_state(home: Path, state: Dict[str, object]) -> None:
    path = home / STATE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def _prune(home: Path, start: Path) -> None:
    keep = {home / k for k in KEEP_DIRS}
    folder = start
    while folder != home and folder not in keep and home in folder.parents:
        try:
            folder.rmdir()
        except OSError:
            return
        folder = folder.parent


def _remove_if_ours(home: Path, rel: str, digest: str) -> str:
    path = home / rel
    if not path.is_file():
        return "gone"
    if _sha(path.read_bytes()) != digest:
        print("skipped (edited): {}".format(path))
        return "edited"
    path.unlink()
    print("removed: {}".format(path))
    _prune(home, path.parent)
    return "removed"


def install(root: Path, home: Path, gsm: bool, env: Mapping[str, str], force: bool = False) -> int:
    desired = desired_files(root, home, gsm, env)
    old = dict(_load_state(home).get("files", {}))  # type: Dict[str, str]
    new = {}  # type: Dict[str, str]
    written = unchanged = skipped = removed = 0
    for path, data in sorted(desired.items()):
        rel = _rel(home, path)
        digest = _sha(data)
        if path.exists() and not force:
            if rel not in old:
                print("skipped (not ours): {}".format(path))
                skipped += 1
                continue
            current = _sha(path.read_bytes())
            if current == digest:
                new[rel] = digest
                unchanged += 1
                continue
            if current != old[rel]:
                print("skipped (edited): {}".format(path))
                new[rel] = old[rel]
                skipped += 1
                continue
        elif path.exists() and path.read_bytes() == data:
            new[rel] = digest
            unchanged += 1
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        new[rel] = digest
        written += 1
    desired_rel = {_rel(home, p) for p in desired}
    for rel, digest in sorted(old.items()):
        if rel in desired_rel:
            continue
        result = _remove_if_ours(home, rel, digest)
        if result == "edited":
            new[rel] = digest
            skipped += 1
        elif result == "removed":
            removed += 1
    _save_state(home, {"clone": str(root), "gsm": gsm, "commit": _commit(root), "files": new})
    print("install: {} written, {} unchanged, {} skipped, {} removed".format(written, unchanged, skipped, removed))
    return 1 if skipped else 0


def uninstall(home: Path) -> int:
    old = dict(_load_state(home).get("files", {}))  # type: Dict[str, str]
    removed = skipped = 0
    for rel, digest in sorted(old.items()):
        result = _remove_if_ours(home, rel, digest)
        if result == "edited":
            skipped += 1
        elif result == "removed":
            removed += 1
    state = home / STATE
    if state.is_file():
        state.unlink()
        _prune(home, state.parent)
    print("uninstall: {} removed, {} skipped".format(removed, skipped))
    return 1 if skipped else 0


def update(root: Path, home: Path, env: Mapping[str, str]) -> int:
    state = _load_state(home)
    if not state:
        print("not installed: run install first", file=sys.stderr)
        return 1
    old_commit = _commit(root)
    code, out = _git(["pull", "--ff-only"], root)
    if code != 0:
        print("git pull failed: {}".format(out), file=sys.stderr)
        return 1
    print("commit: {} -> {}".format(old_commit, _commit(root)))
    return install(root, home, bool(state.get("gsm")), env)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="gda.py")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="validate this repo")
    inst = sub.add_parser("install", help="copy skills into your home")
    inst.add_argument("--gsm", action="store_true", help="include the GSM skills")
    inst.add_argument("--force", action="store_true", help="overwrite files we did not write")
    sub.add_parser("uninstall", help="remove what install wrote")
    sub.add_parser("update", help="git pull, then install")
    args = parser.parse_args(argv)
    if args.command == "check":
        errors = check(ROOT)
        for error in errors:
            print(error, file=sys.stderr)
        return 1 if errors else 0
    if args.command == "install":
        return install(ROOT, Path.home(), args.gsm, os.environ, args.force)
    if args.command == "uninstall":
        return uninstall(Path.home())
    if args.command == "update":
        return update(ROOT, Path.home(), os.environ)
    return 2


if __name__ == "__main__":
    sys.exit(main())
