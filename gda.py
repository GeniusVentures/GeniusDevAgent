#!/usr/bin/env python3
"""GeniusDevAgent: install shared GNUS skills, agents and rules."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Mapping, Optional, Set, Tuple

ROOT = Path(__file__).resolve().parent
RULE_SECTIONS = ("core", "cpp")
STATE = Path(".gda/state.json")
SKILL_TARGETS = (Path(".claude/skills"), Path(".agents/skills"))
STANDARDS_DIR = Path("standards")
STANDARDS_TOOL = Path("standards_tool.py")
STANDARDS_EXCEPTIONS = Path("standards-exceptions.json")
CODING_STANDARDS_SKILL = Path("coding-standards-review")
STANDARDS_COMMANDS = ("check", "index", "resolve", "upstream", "snapshot", "freeze")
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
    errors += _standards_errors(root)
    return errors


def _standards_errors(root: Path) -> List[str]:
    """Run the full standards package check through this clone's tool and return its lines.

    Args:
        root: The repository whose package is checked, with its snapshots and rules file.

    Returns:
        One error when it has no package; otherwise the tool's "path: message" lines,
        which are empty when the package passes.
    """
    base = root / STANDARDS_DIR
    if not base.is_dir():
        return ["standards: package missing"]
    tool = ROOT / STANDARDS_TOOL
    if not tool.is_file():
        return ["standards_tool.py: missing"]
    try:
        proc = subprocess.run([sys.executable, str(tool), "check", "--standards", str(base), "--repo", str(root),
                               "--full"],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    except OSError as exc:
        return ["standards: package check could not run: {}".format(exc)]
    lines = [line for line in proc.stdout.splitlines() if line.strip()]
    if proc.returncode == 0:
        return []
    return lines or ["standards: package check failed"]


def run_standards_tool(command: str, extra: List[str]) -> int:
    """Run this clone's standards tool on this clone's package and return its exit code.

    Args:
        command: One of the tool's commands. ``check`` runs in full, against this clone's
            snapshots and rules file.
        extra: The remaining arguments, passed through after the repository's own.
    """
    tool = ROOT / STANDARDS_TOOL
    if not tool.is_file():
        print("standards_tool.py: missing", file=sys.stderr)
        return 1
    own = ["--standards", str(ROOT / STANDARDS_DIR)]
    if command in ("check", "resolve"):
        own += ["--repo", str(ROOT)]
    if command == "check":
        own += ["--full"]
    return subprocess.call([sys.executable, str(tool), command] + own + extra)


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


def _standards_files(root: Path) -> List[Tuple[Path, bytes]]:
    """Return the standards package to install beside its skill: the tool, the documents and the manifest.

    Args:
        root: The clone being installed from.

    Returns:
        (path under the skill folder, bytes) pairs. The tool is always present. The
        documents and manifest come from standards/ when it exists; snapshots never install.
    """
    entries = []  # type: List[Tuple[Path, bytes]]
    tool = root / STANDARDS_TOOL
    if tool.is_file():
        entries.append((CODING_STANDARDS_SKILL / STANDARDS_TOOL, _lf(tool.read_bytes())))
    else:
        print("warning: {} is missing; the standards tool is not installed".format(STANDARDS_TOOL), file=sys.stderr)
    base = root / STANDARDS_DIR
    if not base.is_dir():
        print("warning: {}: package missing; no standards documents are installed".format(STANDARDS_DIR),
              file=sys.stderr)
        return entries
    for src in sorted(base.glob("*.md")) + [base / "manifest.json"]:
        if src.is_file():
            entries.append((CODING_STANDARDS_SKILL / STANDARDS_DIR / src.name, _lf(src.read_bytes())))
    return entries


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
    for rel, data in _standards_files(root):
        for target in SKILL_TARGETS:
            files[home / target / rel] = data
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
        if Path(rel).is_absolute() or rel.startswith("/") or ".." in parts or ":" in rel:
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


def _remove_if_ours(home: Path, rel: str, digest: str, codex_homes: Tuple[Optional[str], ...] = (),
                    force: bool = False) -> str:
    path = home / rel
    if not path.is_file():
        return "gone"
    if not force and _sha(path.read_bytes()) != digest:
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
                result = _remove_if_ours(home, rel, digest, homes, force)
            except OSError as exc:
                print("skipped (error): {}: {}".format(home / rel, exc))
                counts["skipped"] += 1
                continue
            new.pop(rel, None)
            if result == "edited":
                print("kept (edited, no longer ours): {}".format(home / rel))
                counts["skipped"] += 1
            elif result == "removed":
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
            print("skipped (edited): {}".format(home / rel))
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


START_RE = re.compile(r"^<!-- gda:rules:start (.*) -->$")
END_MARK = "<!-- gda:rules:end -->"
ATTR_RE = re.compile(r"(\w+)=(\S+)")
IMPORT_LINE = "@AGENTS.md"
CODEX_LIMIT = 32768


def _section_text(root: Path, sections: List[str]) -> str:
    chunks = []
    for name in RULE_SECTIONS:
        if name in sections:
            text = (root / "rules" / (name + ".md")).read_bytes().decode("utf-8")
            chunks.append(text.replace("\r\n", "\n").rstrip("\n"))
    return "\n\n".join(chunks) + "\n"


def render_block(root: Path, sections: List[str], commit: str, newline: str) -> str:
    unknown = [s for s in sections if s not in RULE_SECTIONS]
    if unknown or not sections:
        raise ValueError("unknown rule section: {}".format(", ".join(unknown) or "none given"))
    body = _section_text(root, sections)
    start = "<!-- gda:rules:start sections={} commit={} sha256={} -->".format(
        ",".join(s for s in RULE_SECTIONS if s in sections), commit, _sha(body.encode("utf-8")))
    return start + newline + body.replace("\n", newline) + END_MARK


def _lines(text: str) -> List[Tuple[int, int, str]]:
    return [(m.start(), m.end(), m.group(0)) for m in re.finditer(r"[^\n]*\n|[^\n]+", text)]


def find_block(text: str) -> Optional[Tuple[int, int, Dict[str, str]]]:
    start = None  # type: Optional[Tuple[int, Dict[str, str]]]
    found = None  # type: Optional[Tuple[int, int, Dict[str, str]]]
    for begin, end, line in _lines(text):
        stripped = line.strip().lstrip("\ufeff")
        if line.startswith("\ufeff"):
            begin += 1
        match = START_RE.match(stripped)
        if stripped.startswith("<!-- gda:rules:start"):
            if match is None:
                raise ValueError("malformed gda:rules start marker")
            if start is not None or found is not None:
                raise ValueError("more than one gda:rules block")
            attrs = dict(ATTR_RE.findall(match.group(1)))
            if not all(k in attrs for k in ("sections", "commit", "sha256")):
                raise ValueError("gda:rules start marker lacks sections, commit or sha256")
            start = (begin, attrs)
        elif stripped == END_MARK:
            if start is None:
                raise ValueError("gda:rules end marker without a start")
            found = (start[0], begin + len(line.rstrip("\r\n")), start[1])
            start = None
    if start is not None:
        raise ValueError("gda:rules start marker without an end")
    return found


def _inner(text: str, span: Tuple[int, int]) -> str:
    lines = _lines(text[span[0]:span[1]])
    return "".join(line for _, _, line in lines[1:-1]).replace("\r\n", "\n")


def _newline_of(data: bytes) -> str:
    pos = data.find(b"\n")
    return "\r\n" if pos > 0 and data[pos - 1:pos] == b"\r" else "\n"


def _read_text(path: Path) -> Optional[str]:
    if not path.is_file():
        return None
    return path.read_bytes().decode("utf-8")


def _warn_size(path: Path) -> None:
    if path.is_file() and path.stat().st_size > CODEX_LIMIT:
        print("warning: {} is over 32 KiB; Codex stops reading project docs at that size".format(path),
              file=sys.stderr)


def _write_bytes(path: Path, data: bytes) -> None:
    target = path.resolve()
    fd, tmp = tempfile.mkstemp(dir=str(target.parent), prefix=".gda-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        if target.exists():
            shutil.copymode(str(target), tmp)
        os.replace(tmp, str(target))
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def _write(path: Path, text: str) -> None:
    _write_bytes(path, text.encode("utf-8"))


def _claude_with_import(existing: Optional[str]) -> Optional[str]:
    if existing is None:
        return IMPORT_LINE + "\n"
    if any(line.strip().lstrip("\ufeff") == IMPORT_LINE for line in existing.split("\n")):
        return None
    newline = _newline_of(existing.encode("utf-8"))
    return IMPORT_LINE + newline + newline + existing


def _load_block(agents: Path) -> Tuple[str, Tuple[int, int, Dict[str, str]]]:
    text = _read_text(agents)
    if text is None:
        raise ValueError("{} not found".format(agents))
    block = find_block(text)
    if block is None:
        raise ValueError("no gda:rules block in {}".format(agents))
    return text, block


def rules_add(root: Path, repo: Path, sections: List[str]) -> int:
    agents, claude = repo / "AGENTS.md", repo / "CLAUDE.md"
    try:
        if claude.exists() and not claude.is_file():
            raise ValueError("{} is not a regular file".format(claude))
        text = _read_text(agents) or ""
        if find_block(text) is not None:
            print("{} already has a gda:rules block; use rules update".format(agents), file=sys.stderr)
            return 1
        newline = _newline_of(text.encode("utf-8"))
        block = render_block(root, sections, _commit(root), newline)
        if agents.exists() and claude.exists() and os.path.samefile(str(agents), str(claude)):
            print("{} is the same file as AGENTS.md; skipping the import".format(claude))
            claude_text = None
        else:
            claude_text = _claude_with_import(_read_text(claude))
    except (OSError, ValueError) as exc:
        print("rules add: {}".format(exc), file=sys.stderr)
        return 1
    if text:
        if not text.endswith("\n"):
            text += newline
        if text.split("\n")[-2].strip():
            text += newline
    original = agents.read_bytes() if agents.is_file() else None
    try:
        _write(agents, text + block + newline)
        if claude_text is not None:
            _write(claude, claude_text)
    except OSError as exc:
        print("rules add: {}".format(exc), file=sys.stderr)
        try:
            if original is None:
                agents.unlink()
            else:
                _write_bytes(agents, original)
        except OSError:
            pass
        return 1
    print("rules add: wrote {}".format(agents))
    _warn_size(agents)
    return 0


def rules_update(root: Path, repo: Path) -> int:
    agents = repo / "AGENTS.md"
    try:
        text, (start, end, attrs) = _load_block(agents)
        sections = [s for s in attrs["sections"].split(",") if s]
        block = render_block(root, sections, _commit(root), _newline_of(text.encode("utf-8")))
    except (OSError, ValueError) as exc:
        print("rules update: {}".format(exc), file=sys.stderr)
        return 1
    try:
        _write(agents, text[:start] + block + text[end:])
    except OSError as exc:
        print("rules update: {}".format(exc), file=sys.stderr)
        return 1
    print("rules update: {} at commit {}".format(attrs["sections"], _commit(root)))
    _warn_size(agents)
    return 0


def rules_check(root: Path, repo: Path, latest: bool) -> int:
    agents = repo / "AGENTS.md"
    try:
        text, (start, end, attrs) = _load_block(agents)
    except (OSError, ValueError) as exc:
        print("rules check: {}".format(exc), file=sys.stderr)
        return 1
    _warn_size(agents)
    if _sha(_inner(text, (start, end)).encode("utf-8")) != attrs["sha256"]:
        print("rules check: block was edited by hand; run rules update", file=sys.stderr)
        return 1
    if latest and attrs["commit"] != _commit(root):
        print("rules check: block is at {}, clone is at {}; run rules update".format(
            attrs["commit"], _commit(root)), file=sys.stderr)
        return 1
    print("rules check: ok")
    return 0


# Native GSD agent_skills registrations; keep project-specific settings intact.
GSD_SKILLS = {
    "gsd-planner": ("architecture-memory", "architecture-review", "gsd-consistency-review",
                    "coding-standards-review"),
    "gsd-plan-checker": ("architecture-memory", "architecture-review", "gsd-consistency-review",
                         "coding-standards-review"),
    # The executor builds and cleans up to the coding standards; it does not review.
    "gsd-executor": ("architecture-memory", "coding-standards-review"),
    "gsd-verifier": ("architecture-memory", "architecture-review", "gsd-consistency-review",
                     "coding-standards-review"),
    "gsd-code-reviewer": ("architecture-memory", "architecture-review", "gsd-consistency-review",
                          "codex-review", "coding-standards-review"),
}

_SKILL_PREFIXES = ("global:", ".claude/skills/", "./.claude/skills/", ".agents/skills/", "./.agents/skills/")


def _skill_aliases(names: Tuple[str, ...]) -> Set[str]:
    return {prefix + name for name in names for prefix in _SKILL_PREFIXES}


GSD_REVIEW_DEPTHS = ("quick", "standard", "deep")


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + key)
        result[key] = value
    return result


def gsd_configure(repo: Path, check_only: bool = False, migrate: bool = False,
                  review_depth: Optional[str] = None) -> int:
    path = repo / ".planning" / "config.json"
    try:
        if not path.is_file() or not path.resolve().is_relative_to(repo.resolve()):
            raise ValueError("expected an existing project-local .planning/config.json")
        original = path.read_text(encoding="utf-8")
        config = json.loads(original, object_pairs_hook=_unique_pairs)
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
        _write(path, json.dumps(config, indent=2, ensure_ascii=False) + "\n")
        print("gsd: configured {}".format(path))
        print("gsd: verify actual skill resolution and invocation in your installed GSD runtime")
        return 0
    except (OSError, ValueError) as exc:
        print("gsd: {}".format(exc), file=sys.stderr)
        return 1


# The Markdown pieces the pass-section check needs; this is not a Markdown parser.
MARKDOWN_LINE = re.compile(r"\r\n|\r|\n")
ATX_HEADING = re.compile(r" {0,3}(#{1,6})(?:[ \t]+|$)")
FENCED_CODE = re.compile(r"[ \t]*((?:[-*+]|\d{1,9}[.)])[ \t]+)?(`{3,}|~{3,})(.*)$")
THEMATIC_BREAK = re.compile(r" {0,3}([-*_])(?:[ \t]*\1){2,}[ \t]*$")
LINK_REFERENCE = re.compile(r" {0,3}\[[^\]]*\]:")
MARKDOWN_INDENT = 3  # spaces a block may be indented by and still be that block
CODE_BLOCK = "```"  # stands for a fenced block once its lines are removed

# Heading every final review record must carry: the coding-standards pass.
CODING_STANDARDS_PASS_HEADING = "## coding standards pass"
JSON_INFO = "json"


def markdown_blocks(body: str) -> List[Tuple[str, str]]:
    """Return a Markdown body's blocks in order: the lines that render and the fenced blocks.

    Args:
        body: Markdown text, such as the body of a review record.

    Returns:
        ("line", text) for each line outside HTML comments that renders, and ("code", text)
        for each fenced code block, where text is the fence's info string, a newline, then
        the block's lines each followed by a newline. This is not a Markdown parser.
    """
    blocks = []  # type: List[Tuple[str, str]]
    fence = ""
    item_column = 0  # column a list item's fenced content starts at; 0 outside a list item
    in_comment = False
    code_lines = []  # type: List[str]
    open_block = -1  # index in blocks of the fence being collected
    for line in MARKDOWN_LINE.split(body):
        if in_comment:
            in_comment = "-->" not in line
            continue
        code = FENCED_CODE.match(line)
        indent = len(line) - len(line.lstrip(" \t"))
        if fence != "":
            # A list item's fence also ends where the item does, at a line indented less.
            ends_item = item_column > 0 and line.strip() != "" and indent < item_column
            closes = (code is not None and code[1] is None and code[2][0] == fence[0]
                      and len(code[2]) >= len(fence) and code[3].strip() == ""
                      and (indent >= item_column if item_column > 0
                           else indent <= MARKDOWN_INDENT))
            if not ends_item:
                if closes:
                    blocks[open_block] = ("code", "".join(code_lines))
                    fence = ""
                    item_column = 0
                else:
                    code_lines.append(line + "\n")
                continue
            blocks[open_block] = ("code", "".join(code_lines))
            fence = ""
            item_column = 0
        if line.strip().startswith("<!--"):
            # Only a line that begins with a comment opens one; a mention in prose does not.
            in_comment = "-->" not in line
            continue
        if code is not None and indent <= MARKDOWN_INDENT \
                and not (code[2][0] == "`" and "`" in code[3]):
            fence = code[2]
            item_column = indent + len(code[1]) if code[1] is not None else 0
            code_lines = [code[3].strip() + "\n"]
            blocks.append(("", ""))
            open_block = len(blocks) - 1
            continue
        if line.strip() != "":
            blocks.append(("line", line))
    if fence != "":
        blocks[open_block] = ("code", "".join(code_lines))
    return blocks


def strip_code_and_comments(body: str) -> List[str]:
    """Return the lines of a Markdown body that render, with fenced blocks reduced.

    Args:
        body: Markdown text, such as the body of a review record.

    Returns:
        The lines outside HTML comments. A fenced code block becomes one line that
        stands for it, so a section made only of code still has content.
    """
    return [CODE_BLOCK if kind == "code" else text for kind, text in markdown_blocks(body)]


def has_markdown_section(body: str, heading: str) -> bool:
    """Report whether a Markdown body carries an ATX heading as a section with content.

    Args:
        body: Markdown text, such as the body of a review record.
        heading: The ATX heading to find, in lower case.

    Returns:
        True when the heading stands at column 0 outside code and comments, with that
        wording and then a word boundary, and its section holds at least one line that
        is neither a rule nor a link definition before the next heading of the same or
        higher level.
    """
    words = [re.escape(word) for word in heading.split()]
    title = re.compile(r"[ \t]+".join(words) + r"\b.*", re.IGNORECASE)
    level = len(heading) - len(heading.lstrip("#"))
    lines = strip_code_and_comments(body)
    for index, line in enumerate(lines):
        if title.fullmatch(line.rstrip()) is None:
            continue
        for following in lines[index + 1:]:
            if THEMATIC_BREAK.match(following) is not None \
                    or LINK_REFERENCE.match(following) is not None:
                continue
            boundary = ATX_HEADING.match(following)
            if boundary is None or len(boundary[1]) > level:
                return True
            break
    return False


def standards_evidence(body: str, heading: str) -> Optional[str]:
    """Return the first json code block inside a Markdown section, or None.

    Args:
        body: Markdown text, such as the body of a review record.
        heading: The ATX heading of the section, in lower case.

    Returns:
        The text of the first fenced block whose info string begins with ``json`` that
        sits after the heading, found as has_markdown_section finds it, and before the
        next heading of the same or higher level. None when there is no such section or
        no such block.
    """
    words = [re.escape(word) for word in heading.split()]
    title = re.compile(r"[ \t]+".join(words) + r"\b.*", re.IGNORECASE)
    level = len(heading) - len(heading.lstrip("#"))
    blocks = markdown_blocks(body)
    for index, (kind, text) in enumerate(blocks):
        if kind != "line" or title.fullmatch(text.rstrip()) is None:
            continue
        for following_kind, following in blocks[index + 1:]:
            if following_kind == "code":
                info = following.split("\n", 1)[0].split()
                if info and info[0] == JSON_INFO:
                    return following.partition("\n")[2]
                continue
            if THEMATIC_BREAK.match(following) is not None \
                    or LINK_REFERENCE.match(following) is not None:
                continue
            boundary = ATX_HEADING.match(following)
            if boundary is not None and len(boundary[1]) <= level:
                break
    return None


# What the gate requires of the evidence block inside the pass section. It checks shape
# and bindings, not meaning.
RULE_ID = re.compile(r"[A-Z][A-Z0-9]*-[0-9]{3}")
EVIDENCE_OUTCOMES = ("no_violations", "findings", "not_applicable", "generated_only")
EVIDENCE_LANGUAGES = ("cpp", "dart", "python", "typescript")
EVIDENCE_TEXT_KEYS = ("standards_version", "outcome", "disposition")
EVIDENCE_LIST_KEYS = ("languages", "files", "automated_checks", "manual_rules", "findings",
                      "missing_verification", "exceptions")
EVIDENCE_TEXT_LIST_KEYS = ("languages", "files", "manual_rules", "exceptions")
CHECK_STATUSES = ("passed", "failed", "not_run", "unavailable")
FINDING_TEXT_KEYS = ("id", "rule", "severity", "path", "description", "evidence", "correction",
                     "disposition", "origin")
FINDING_SEVERITIES = ("warning", "critical")
FINDING_DISPOSITIONS = ("fixed", "accepted", "open")
FINDING_ORIGINS = ("introduced", "existing")
MISSING_VERIFICATION_KEYS = ("check", "impact", "exception")
CLEANUP_LIST_KEYS = ("reviewed_in_full", "remaining", "excluded")
SOURCE_SUFFIXES = (".py", ".dart", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".cpp", ".cc", ".cxx",
                   ".hpp", ".hh", ".h", ".c")
PLANNING_PREFIX = ".planning/"


def approved_standards_version() -> str:
    """Return the version of the approved standards package in this clone.

    Returns:
        The manifest's version.

    Raises:
        ValueError: When the clone has no package, or its manifest is unparsable or has no version.
    """
    path = ROOT / STANDARDS_DIR / "manifest.json"
    if not path.is_file():
        raise ValueError("standards: package missing")
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        raise ValueError("standards: manifest.json is not valid JSON")
    version = manifest.get("version") if isinstance(manifest, dict) else None
    if not isinstance(version, str) or not version:
        raise ValueError("standards: manifest.json has no version")
    return version


def _is_text(value: object) -> bool:
    """Report whether a value is non-empty text."""
    return isinstance(value, str) and value.strip() != ""


def _is_text_list(value: object) -> bool:
    """Report whether a value is a list of non-empty text."""
    return isinstance(value, list) and all(_is_text(item) for item in value)


def _is_number_or_none(value: object) -> bool:
    """Report whether a value is an integer or None; a bool is not a line number."""
    return value is None or (isinstance(value, int) and not isinstance(value, bool))


def _is_text_or_none(value: object) -> bool:
    """Report whether a value is non-empty text or None."""
    return value is None or _is_text(value)


def _finding_problem(finding: object, index: int) -> Optional[str]:
    """Return the first reason a finding does not support a pass, or None.

    Args:
        finding: One entry of the evidence block's findings.
        index: Its position, for the message.
    """
    where = "coding standards evidence: findings[{}]".format(index)
    if not isinstance(finding, dict):
        return where + " is not an object"
    for key in FINDING_TEXT_KEYS:
        if not _is_text(finding.get(key)):
            return "{}.{} is missing or has the wrong type".format(where, key)
    if not _is_number_or_none(finding.get("line")):
        return where + ".line is missing or has the wrong type"
    if not _is_text_or_none(finding.get("exception")):
        return where + ".exception is missing or has the wrong type"
    if RULE_ID.fullmatch(finding["rule"]) is None:
        return where + ".rule is not a rule identifier"
    if finding["origin"] not in FINDING_ORIGINS:
        return "{}.origin is missing or has the wrong type".format(where)
    if finding["severity"] not in FINDING_SEVERITIES:
        return where + ".severity must be warning or critical"
    if finding["disposition"] not in FINDING_DISPOSITIONS:
        return where + ".disposition must be fixed, accepted or open"
    if finding["disposition"] == "open":
        return "unaccepted coding standards finding {}".format(finding["id"])
    return None


def _cleanup_problem(cleanup: object, files: Set[str], code_paths: Set[str]) -> Optional[str]:
    """Check the cleanup cross-check: every changed source file is reviewed in full or excluded.

    Args:
        cleanup: The evidence block's cleanup object.
        files: The block's list of files.
        code_paths: The pull request's changed source files that still exist at the head.

    Returns:
        The first problem, or None.
    """
    where = "coding standards evidence: cleanup"
    if not isinstance(cleanup, dict):
        return where + " is missing or has the wrong type"
    for key in CLEANUP_LIST_KEYS:
        if not isinstance(cleanup.get(key), list):
            return "{}.{} is missing or has the wrong type".format(where, key)
    if not _is_number_or_none(cleanup.get("corrected")) or cleanup.get("corrected") is None:
        return where + ".corrected is missing or has the wrong type"
    if not _is_text_list(cleanup["reviewed_in_full"]) or not _is_text_list(cleanup["remaining"]):
        return where + ".reviewed_in_full and .remaining must be lists of text"
    reviewed = set(cleanup["reviewed_in_full"])
    excluded = set()  # type: Set[str]
    for index, entry in enumerate(cleanup["excluded"]):
        if not isinstance(entry, dict) or not _is_text(entry.get("path")) or not _is_text(entry.get("reason")) \
                or not _is_text_or_none(entry.get("exception")):
            return "{}.excluded[{}] must have path and reason".format(where, index)
        excluded.add(entry["path"])
    for path in sorted(code_paths):
        if path not in files or (path not in reviewed and path not in excluded):
            return "{} was changed but is not reviewed in full or excluded".format(path)
    return None


def evidence_problem(block: object, version: str, code_paths: Set[str], approved: Set[str]) -> Optional[str]:
    """Return the first reason an evidence block does not support a coding-standards pass, or None.

    Args:
        block: The parsed evidence block from the pass section.
        version: The approved package's version, which standards_version must equal.
        code_paths: The pull request's changed source files that still exist at the head.
        approved: The exception IDs approved at the base revision.

    Returns:
        The message a record is rejected with, after the record's path; None when the block passes.
    """
    where = "coding standards evidence"
    if not isinstance(block, dict):
        return where + " is not a JSON object"
    for key in EVIDENCE_TEXT_KEYS:
        if not isinstance(block.get(key), str):
            return "{}: {} is missing or has the wrong type".format(where, key)
    for key in EVIDENCE_LIST_KEYS:
        if not isinstance(block.get(key), list):
            return "{}: {} is missing or has the wrong type".format(where, key)
    for key in EVIDENCE_TEXT_LIST_KEYS:
        if not _is_text_list(block[key]):
            return "{}: {} must be a list of text".format(where, key)
    if block["standards_version"] != version:
        return where + ": standards version differs from the approved package"
    outcome = block["outcome"]
    if outcome not in EVIDENCE_OUTCOMES:
        return "{}: outcome is missing or has the wrong type".format(where)
    if outcome == "not_applicable":
        if not _is_text(block.get("reason")):
            return where + ": not_applicable needs a reason"
    else:
        for key in ("languages", "manual_rules"):
            if block[key] == []:
                return "{}: {} needs a non-empty {}".format(where, outcome, key)
    for language in block["languages"]:
        if language not in EVIDENCE_LANGUAGES:
            return "{}: unknown language {}".format(where, language)
    for index, entry in enumerate(block["automated_checks"]):
        if not isinstance(entry, dict) or not _is_text(entry.get("tool")) \
                or not isinstance(entry.get("result"), str) or entry.get("status") not in CHECK_STATUSES:
            return "{}: automated_checks[{}] must name a tool, a status and a result".format(where, index)
        if entry["status"] == "passed" and not entry["result"].strip():
            return "a check that passed must carry its result"
    if (outcome == "findings") != (block["findings"] != []):
        return "outcome does not match the findings"
    for index, finding in enumerate(block["findings"]):
        problem = _finding_problem(finding, index)
        if problem is not None:
            return problem
    for index, entry in enumerate(block["missing_verification"]):
        if not isinstance(entry, dict) or not _is_text(entry.get("check")) or not _is_text(entry.get("impact")) \
                or not _is_text_or_none(entry.get("exception")):
            return "{}: missing_verification[{}] must have check, impact and exception".format(where, index)
    problem = _cleanup_problem(block.get("cleanup"), set(block["files"]), code_paths)
    if problem is not None:
        return problem
    named = list(block["exceptions"])
    named += [entry["exception"] for entry in block["findings"] if entry["exception"] is not None]
    named += [entry["exception"] for entry in block["missing_verification"] if entry["exception"] is not None]
    named += [entry["exception"] for entry in block["cleanup"]["excluded"] if entry.get("exception") is not None]
    for name in named:
        if name not in approved:
            return "exception {} is not approved at the base revision".format(name)
    return None


def gsd_evidence(repo: Path, base: str, head: str, policy: str) -> int:
    """Check committed PR evidence from Git objects, without executing candidate code."""
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=str(repo),
                                       stderr=subprocess.PIPE).decode("utf-8")

    def revision(value):
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", value):
            raise ValueError("expected full commit SHA: " + value)
        return git("rev-parse", "--verify", value + "^{commit}").strip()

    def paths(*args):
        return set(git(*args).rstrip("\0").split("\0")) - {""}

    def read(rev, path):
        return git("show", rev + ":" + path)

    def task(path):
        parts = path.split("/")
        if len(parts) >= 4 and parts[0] == ".planning" and parts[1] in ("quick", "phases"):
            return "/".join(parts[:3])
        return None

    def is_final_review(path):
        parts = path.split("/")
        if len(parts) != 4 or task(path) is None:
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

    def engine(value, field):
        parts = [part.strip() for part in value.split("/")]
        if len(parts) != 2 or not all(parts):
            raise ValueError(field + " must be <engine>/<model>")
        return parts[0].lower()

    def base_reviewers(rev):
        # Independence is granted by the trusted base config, never by the head under review.
        proc = subprocess.run(["git", "show", rev + ":.planning/config.json"],
                              cwd=str(repo), capture_output=True)
        if proc.returncode != 0:
            return set()
        try:
            config = json.loads(proc.stdout.decode("utf-8"), object_pairs_hook=_unique_pairs)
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

    def approved_exceptions(rev):
        # Exceptions are granted by the base revision, never by the head under review; a
        # file that is absent or malformed there approves nothing.
        proc = subprocess.run(["git", "show", rev + ":" + STANDARDS_EXCEPTIONS.as_posix()],
                              cwd=str(repo), capture_output=True)
        if proc.returncode != 0:
            return set()
        try:
            entries = json.loads(proc.stdout.decode("utf-8"))["exceptions"]
        except (ValueError, KeyError, TypeError):
            return set()
        if not isinstance(entries, list):
            return set()
        return {entry["id"] for entry in entries
                if isinstance(entry, dict) and _is_text(entry.get("id"))}

    def is_source_path(path):
        return Path(path).suffix.lower() in SOURCE_SUFFIXES and not path.startswith(PLANNING_PREFIX)

    try:
        base, head = revision(base), revision(head)
        allowed = base_reviewers(base)
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", policy):
            raise ValueError("expected full approved policy SHA")
        changed = paths("diff", "--no-renames", "--name-only", "-z", base + "..." + head)
        if not changed:
            raise ValueError("empty PR diff")
        dirs = {task(p) for p in changed if task(p)}
        reviews = {p for p in changed if is_final_review(p)}
        if not dirs or not reviews:
            raise ValueError("no committed GSD task review evidence in PR")
        standards_version = approved_standards_version()
        approved = approved_exceptions(base)
        # Files the cleanup cross-check covers: changed source that still exists at the head.
        existing = paths("diff", "--no-renames", "--name-only", "--diff-filter=d", "-z", base + "..." + head)
        code_paths = {p for p in existing if is_source_path(p)}
        for directory in sorted(dirs):
            tracked = paths("ls-tree", "-r", "--name-only", "-z", head, "--", directory)
            plan = {p for p in tracked if p.endswith("-PLAN.md") or p.endswith("/PLAN.md")}
            summary = {p for p in tracked if p.endswith("-SUMMARY.md") or p.endswith("/SUMMARY.md")}
            candidates = sorted(p for p in reviews & tracked if task(p) == directory)
            if not plan or not summary or not candidates:
                raise ValueError(directory + ": missing PLAN, SUMMARY or changed REVIEW")
            if not all(read(head, p).strip() for p in plan | summary):
                raise ValueError(directory + ": empty PLAN or SUMMARY")
            for record in candidates:
                raw = read(head, record)
                meta, body = parse_frontmatter(raw)
                reviewer = engine(meta.get("reviewer", ""), record + ": reviewer")
                implementer = engine(meta.get("implementer", ""), record + ": implementer")
                if reviewer not in allowed:
                    raise ValueError(record + ": reviewer engine not in base review.default_reviewers")
                if reviewer == implementer:
                    raise ValueError(record + ": reviewer engine equals implementer engine")
                if meta.get("gate_verdict") != "APPROVED" or meta.get("status") in ("blocked", "issues_found"):
                    raise ValueError(record + ": review gate not approved")
                if meta.get("reviewed_base") != base or meta.get("policy_revision") != policy:
                    raise ValueError(record + ": stale base or policy")
                if meta.get("reasoning_effort") not in ("low", "medium", "high", "xhigh"):
                    raise ValueError(record + ": missing/invalid reasoning effort")
                for field in ("architecture_memory", "architecture_review", "consistency_review",
                              "invocation_evidence", "coding_standards"):
                    if not meta.get(field, "").strip():
                        raise ValueError(record + ": missing " + field + " evidence reference")
                if not body.strip():
                    raise ValueError(record + ": empty review body")
                if not has_markdown_section(body, CODING_STANDARDS_PASS_HEADING):
                    raise ValueError(record + ": missing coding standards pass section")
                block = standards_evidence(body, CODING_STANDARDS_PASS_HEADING)
                if block is None:
                    raise ValueError(record + ": missing coding standards evidence block")
                try:
                    evidence = json.loads(block, object_pairs_hook=_unique_pairs)
                except ValueError:
                    raise ValueError(record + ": coding standards evidence is not valid JSON")
                problem = evidence_problem(evidence, standards_version, code_paths, approved)
                if problem is not None:
                    raise ValueError(record + ": " + problem)
                reviewed = revision(meta.get("reviewed_revision", ""))
                if subprocess.call(["git", "merge-base", "--is-ancestor", reviewed, head],
                                   cwd=str(repo), stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL) != 0:
                    raise ValueError(record + ": reviewed revision not an ancestor of head")
                after = paths("diff", "--no-renames", "--name-only", "-z", reviewed, head)
                if after - reviews:
                    raise ValueError(record + ": reviewed content changed after approval")
        print("gsd evidence: committed review records present and revision-bound; semantic/independent review still required")
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print("gsd evidence: {}".format(exc), file=sys.stderr)
        return 1


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="gda.py")
    sub = parser.add_subparsers(dest="command", required=True)
    rules = sub.add_parser("rules", help="manage the shared rules block in a project's AGENTS.md")
    rules_sub = rules.add_subparsers(dest="rules_command", required=True)
    for name in ("add", "update", "check"):
        cmd = rules_sub.add_parser(name)
        cmd.add_argument("repo", help="project folder")
        if name == "add":
            cmd.add_argument("--sections", required=True, help="comma list, e.g. core,cpp")
        if name == "check":
            cmd.add_argument("--latest", action="store_true", help="also fail when behind this clone")
    gsd = sub.add_parser("gsd", help="configure native GSD project skill registrations")
    gsd.add_argument("action", choices=("configure", "check", "evidence"))
    gsd.add_argument("repo", nargs="?", default=".")
    gsd.add_argument("--migrate", action="store_true",
                     help="also undo forced settings from the old configure (deep depth, executor review skills)")
    gsd.add_argument("--review-depth", choices=GSD_REVIEW_DEPTHS,
                     help="set workflow.code_review_depth explicitly (configure only; overrides --migrate)")
    gsd.add_argument("--base", help="full target commit SHA for evidence check")
    gsd.add_argument("--head", help="full PR head SHA for evidence check")
    gsd.add_argument("--policy", help="full approved GeniusDevAgent policy SHA")
    sub.add_parser("check", help="validate this repo")
    std = sub.add_parser("standards", help="run the standards tool on this repository's package")
    std.add_argument("tool_command", choices=STANDARDS_COMMANDS)
    std.add_argument("tool_args", nargs=argparse.REMAINDER)
    inst = sub.add_parser("install", help="copy skills into your home")
    inst.add_argument("--gsm", action="store_true", help="include the GSM skills")
    inst.add_argument("--force", action="store_true", help="overwrite files we did not write")
    sub.add_parser("uninstall", help="remove what install wrote")
    sub.add_parser("update", help="git pull, then install")
    args = parser.parse_args(argv)
    if args.command == "gsd":
        repo = Path(args.repo).resolve()
        if repo == Path.home().resolve():
            print("refusing to configure the home folder", file=sys.stderr)
            return 1
        if args.review_depth is not None and args.action != "configure":
            parser.error("--review-depth applies only to gsd configure")
        if args.action == "evidence":
            if args.migrate:
                parser.error("--migrate applies only to gsd configure and gsd check")
            if not all((args.base, args.head, args.policy)):
                parser.error("gsd evidence requires --base, --head and --policy")
            return gsd_evidence(repo, args.base, args.head, args.policy)
        return gsd_configure(repo, args.action == "check", args.migrate, args.review_depth)
    if args.command == "check":
        errors = check(ROOT)
        for error in errors:
            print(error, file=sys.stderr)
        return 1 if errors else 0
    if args.command == "standards":
        return run_standards_tool(args.tool_command, args.tool_args)
    if args.command == "rules":
        repo = Path(args.repo).resolve()
        if not repo.is_dir():
            print("not a folder: {}".format(repo), file=sys.stderr)
            return 1
        if repo == Path.home().resolve():
            print("refusing to put rules in the home folder: {}".format(repo), file=sys.stderr)
            return 1
        if args.rules_command == "add":
            sections = [s.strip() for s in args.sections.split(",") if s.strip()]
            return rules_add(ROOT, repo, sections)
        if args.rules_command == "update":
            return rules_update(ROOT, repo)
        return rules_check(ROOT, repo, args.latest)
    if args.command == "install":
        return install(ROOT, Path.home(), args.gsm, os.environ, args.force)
    if args.command == "uninstall":
        return uninstall(Path.home())
    if args.command == "update":
        return update(ROOT, Path.home(), os.environ)
    return 2


if __name__ == "__main__":
    sys.exit(main())
