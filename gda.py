#!/usr/bin/env python3
"""GeniusDevAgent: install shared GNUS skills, agents and rules."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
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


_TOML_ESC = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t"}


def _toml_str(value: str) -> str:
    out = []
    for ch in value:
        if ch in _TOML_ESC:
            out.append(_TOML_ESC[ch])
        elif ord(ch) < 0x20 or ord(ch) == 0x7F:
            out.append("\\u{:04x}".format(ord(ch)))
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def render_codex_agent(meta: Dict[str, str], body: str) -> str:
    return "name = {}\ndescription = {}\ndeveloper_instructions = {}\n".format(
        _toml_str(meta["name"]), _toml_str(meta["description"]), _toml_str(body))


_YAML_RISKY = re.compile(r"^[\s\-?:,\[\]{}#&*!|>'\"%@`]|: | #|\s$|[\r\n]")


def _yaml_str(value: str) -> str:
    return json.dumps(value) if _YAML_RISKY.search(value) else value


def render_copilot_agent(meta: Dict[str, str], body: str) -> str:
    return "---\nname: {}\ndescription: {}\n---\n{}".format(
        _yaml_str(meta["name"]), _yaml_str(meta["description"]), body)


def _codex_home_rel(home: Path, env: Mapping[str, str]) -> Optional[str]:
    value = env.get("CODEX_HOME")
    if not value:
        return ".codex"
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = home / path
    resolved, base = path.resolve(), home.resolve()
    if resolved != base and base not in resolved.parents:
        return None
    return resolved.relative_to(base).as_posix()


def _agent_targets(home: Path, name: str, codex_rel: Optional[str]) -> List[Tuple[Path, str]]:
    targets = [(home / ".claude/agents" / (name + ".md"), "claude"),
               (home / ".copilot/agents" / (name + ".agent.md"), "copilot")]
    if codex_rel is not None:
        targets.append((home / codex_rel / "agents" / (name + ".toml"), "codex"))
    return targets


def desired_files(root: Path, home: Path, gsm: bool, env: Mapping[str, str]) -> Dict[Path, bytes]:
    files = {}  # type: Dict[Path, bytes]
    codex_rel = _codex_home_rel(home, env)
    if codex_rel is None:
        print("warning: CODEX_HOME is outside the home folder; Codex agents not installed", file=sys.stderr)
    for agent in agent_files(root):
        source = _lf(agent.read_bytes())
        meta, body = parse_frontmatter(source.decode("utf-8"))
        name = meta.get("name", "")
        if not name or Path(name).name != name or name in (".", ".."):
            print("warning: skipping agent with unusable name: {}".format(agent), file=sys.stderr)
            continue
        for path, kind in _agent_targets(home, name, codex_rel):
            if kind == "claude":
                files[path] = source
            elif kind == "codex":
                files[path] = render_codex_agent(meta, body).encode("utf-8")
            else:
                files[path] = render_copilot_agent(meta, body).encode("utf-8")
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


def _tracked_files(state: Dict[str, object]) -> Dict[str, str]:
    files = {}  # type: Dict[str, str]
    for rel, digest in dict(state.get("files", {})).items():
        parts = rel.replace("\\", "/").split("/")
        if Path(rel).is_absolute() or rel.startswith("/") or ".." in parts:
            print("warning: ignoring unsafe state entry: {}".format(rel), file=sys.stderr)
            continue
        files[rel] = digest
    return files


def _save_state(home: Path, state: Dict[str, object]) -> None:
    path = home / STATE
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix="state-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(state, indent=2, sort_keys=True) + "\n")
        os.replace(tmp, str(path))
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def _prune(home: Path, start: Path, codex_homes: Tuple[Optional[str], ...] = ()) -> None:
    keep = {home / k for k in KEEP_DIRS}
    keep.update(home / c / "agents" for c in codex_homes if c)
    folder = start
    while folder != home and folder not in keep and home in folder.parents:
        try:
            folder.rmdir()
        except OSError:
            return
        folder = folder.parent


def _state_codex_home(state: Dict[str, object]) -> Optional[str]:
    value = state.get("codex_home")
    if not isinstance(value, str):
        return None
    if Path(value).is_absolute() or value.startswith("/") or ".." in value.replace("\\", "/").split("/"):
        return None
    return value


def _remove_if_ours(home: Path, rel: str, digest: str, codex_homes: Tuple[Optional[str], ...] = ()) -> str:
    path = home / rel
    if not path.is_file():
        return "gone"
    if _sha(path.read_bytes()) != digest:
        print("skipped (edited): {}".format(path))
        return "edited"
    path.unlink()
    print("removed: {}".format(path))
    _prune(home, path.parent, codex_homes)
    return "removed"


def _skill_folder(home: Path, path: Path) -> Path:
    return home.joinpath(*path.relative_to(home).parts[:3])


def _foreign_skill_folders(desired: Dict[Path, bytes], home: Path, old: Dict[str, str]) -> List[Path]:
    folders = []  # type: List[Path]
    for path, data in sorted(desired.items()):
        if path.name != "SKILL.md" or _skill_folder(home, path) != path.parent:
            continue
        if _rel(home, path) in old or not path.exists():
            continue
        try:
            same = path.read_bytes() == data
        except OSError:
            same = False
        if not same:
            folders.append(path.parent)
    return folders


def _install_file(path: Path, data: bytes, rel: str, old: Dict[str, str], force: bool) -> Tuple[str, str]:
    digest = _sha(data)
    if path.exists():
        current = _sha(path.read_bytes())
        if current == digest:
            return "unchanged", digest
        if not force:
            if rel not in old:
                return "foreign", digest
            if current != old[rel]:
                return "edited", digest
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return "written", digest


def install(root: Path, home: Path, gsm: bool, env: Mapping[str, str], force: bool = False) -> int:
    desired = desired_files(root, home, gsm, env)
    old_state = _load_state(home)
    old = _tracked_files(old_state)
    new = dict(old)  # type: Dict[str, str]
    codex_rel = _codex_home_rel(home, env)
    homes = (_state_codex_home(old_state), codex_rel)
    counts = {"written": 0, "unchanged": 0, "skipped": 0, "removed": 0}
    try:
        blocked = [] if force else _foreign_skill_folders(desired, home, old)
        for folder in blocked:
            print("skipped (not ours): {}".format(folder))
            counts["skipped"] += 1
        for path, data in sorted(desired.items()):
            if any(b in path.parents for b in blocked):
                continue
            rel = _rel(home, path)
            try:
                outcome, digest = _install_file(path, data, rel, old, force)
            except OSError as exc:
                print("skipped (error): {}: {}".format(path, exc))
                counts["skipped"] += 1
                continue
            if outcome in ("written", "unchanged"):
                new[rel] = digest
                counts[outcome] += 1
            else:
                print("skipped ({}): {}".format("not ours" if outcome == "foreign" else outcome, path))
                counts["skipped"] += 1
        desired_rel = {_rel(home, p) for p in desired}
        for rel, digest in sorted(old.items()):
            if rel in desired_rel:
                continue
            try:
                result = _remove_if_ours(home, rel, digest, homes)
            except OSError as exc:
                print("skipped (error): {}: {}".format(home / rel, exc))
                counts["skipped"] += 1
                continue
            if result == "edited":
                counts["skipped"] += 1
            else:
                new.pop(rel, None)
                if result == "removed":
                    counts["removed"] += 1
    finally:
        state = {"clone": str(root), "gsm": gsm, "commit": _commit(root), "files": new}  # type: Dict[str, object]
        if codex_rel is not None:
            state["codex_home"] = codex_rel
        _save_state(home, state)
    print("install: {written} written, {unchanged} unchanged, {skipped} skipped, {removed} removed".format(**counts))
    return 1 if counts["skipped"] else 0


def uninstall(home: Path) -> int:
    loaded = _load_state(home)
    old = _tracked_files(loaded)
    homes = (_state_codex_home(loaded),)
    removed = skipped = 0
    for rel, digest in sorted(old.items()):
        try:
            result = _remove_if_ours(home, rel, digest, homes)
        except OSError as exc:
            print("skipped (error): {}: {}".format(home / rel, exc))
            skipped += 1
            continue
        if result == "edited":
            skipped += 1
        elif result == "removed":
            removed += 1
    state = home / STATE
    if state.is_file():
        state.unlink()
        _prune(home, state.parent, homes)
    print("uninstall: {} removed, {} skipped".format(removed, skipped))
    return 1 if skipped else 0


def update(root: Path, home: Path, env: Mapping[str, str]) -> int:
    state = _load_state(home)
    if not state:
        print("not installed: run install first", file=sys.stderr)
        return 1
    clone = state.get("clone")
    if clone and Path(str(clone)).exists() and Path(str(clone)) != root:
        print("warning: installed from {} but updating {}".format(clone, root), file=sys.stderr)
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
