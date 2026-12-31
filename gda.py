#!/usr/bin/env python3
"""GeniusDevAgent: install shared GNUS skills, agents and rules."""

import argparse
import enum
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Mapping, NamedTuple, Optional, Set, Tuple

ROOT = Path(__file__).resolve().parent


class RuleSection(enum.Enum):
    """A section of the shared rules that a rules file lists."""

    CORE = "core"
    CPP = "cpp"


RULE_SECTIONS = tuple(section.value for section in RuleSection)
STATE = Path(".gda/state.json")
SKILL_TARGETS = (Path(".claude/skills"), Path(".agents/skills"))
STANDARDS_DIR = Path("standards")
STANDARDS_TOOL = Path("standards_tool.py")
STANDARDS_EXCEPTIONS = Path("standards-exceptions.json")
CODING_STANDARDS_SKILL = Path("coding-standards-review")


class StandardsCommand(enum.Enum):
    """A command the standards package tool runs."""

    CHECK = "check"
    INDEX = "index"
    RESOLVE = "resolve"
    UPSTREAM = "upstream"
    SNAPSHOT = "snapshot"
    FREEZE = "freeze"


STANDARDS_COMMANDS = tuple(command.value for command in StandardsCommand)
# Folders that are never removed, even when empty.
KEEP_DIRS = (
    Path(".claude/skills"),
    Path(".agents/skills"),
    Path(".claude/agents"),
    Path(".codex/agents"),
    Path(".copilot/agents"),
)


def parse_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    """Split a document's front matter from its body.

    Args:
        text: The document, which must open with a ``---`` block of ``key: value`` lines.

    Returns:
        The front matter's keys and values, with surrounding quotes stripped, and the text
        after the closing ``---`` line. Indented lines and lines without a colon are skipped.

    Raises:
        ValueError: When the front matter is missing or never closed.
    """
    lines = text.splitlines(keepends=True)
    if len(lines) == 0 or lines[0].strip() != "---":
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
    return meta, "".join(lines[end + 1 :])


def _list_skill_folders(base: Path) -> List[Path]:
    """Return the skill folders directly under a base folder, sorted; none when it is absent."""
    if not base.is_dir():
        return []
    return sorted(p for p in base.iterdir() if p.is_dir())


def list_skill_dirs(root: Path, gsm: bool) -> List[Path]:
    """List the skill folders a clone installs: skills/, plus gsm/skills/ when gsm is set."""
    dirs = _list_skill_folders(root / "skills")
    if gsm:
        dirs += _list_skill_folders(root / "gsm" / "skills")
    return dirs


def list_agent_files(root: Path) -> List[Path]:
    """Return the clone's agent definitions, the Markdown files in agents/, sorted."""
    base = root / "agents"
    return sorted(base.glob("*.md")) if base.is_dir() else []


def _check_meta(path: Path, root: Path, required: List[str], folder: Optional[str]) -> List[str]:
    """Check one Markdown file's front matter and return its problems.

    Args:
        path: The file, such as a SKILL.md or an agent definition.
        root: The clone, which decides the label each message starts with.
        required: The keys that must be present and non-empty.
        folder: The folder a skill's name must equal, or None for a file without that rule.

    Returns:
        One "label: problem" line per problem: a file that cannot be read or parsed, a
        missing key, or a name that differs from its folder. Empty when the file passes.
    """
    label = path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)
    try:
        meta, _ = parse_frontmatter(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"{label}: {exc}"]
    errors = [
        f"{label}: missing {key}"
        for key in required
        if meta.get(key) is None or meta.get(key) == ""
    ]
    if (
        folder is not None
        and meta.get("name") is not None
        and meta["name"] != ""
        and meta["name"] != folder
    ):
        errors.append(f"{label}: name '{meta['name']}' must equal folder '{folder}'")
    return errors


def check(root: Path) -> List[str]:
    """Validate a clone and return one line per problem; empty when it is valid.

    Args:
        root: The clone to check.

    Returns:
        Problems with skills (a missing SKILL.md or bad front matter), agents (bad front
        matter), rule sections (missing or empty) and the standards package, in that order.
    """
    errors = []  # type: List[str]
    for skill in list_skill_dirs(root, True):
        md = skill / "SKILL.md"
        if not md.is_file():
            errors.append(f"{skill.relative_to(root).as_posix()}: missing SKILL.md")
            continue
        errors += _check_meta(md, root, ["name", "description"], skill.name)
    for agent in list_agent_files(root):
        errors += _check_meta(agent, root, ["name", "description"], None)
    for section in RULE_SECTIONS:
        rule = root / "rules" / (section + ".md")
        if not rule.is_file() or rule.read_text(encoding="utf-8").strip() == "":
            errors.append(f"rules/{section}.md: missing or empty rule section '{section}'")
    errors += find_standards_errors(root)
    return errors


def find_standards_errors(root: Path) -> List[str]:
    """Run the full standards package check through this clone's tool and return its lines.

    Args:
        root: The repository whose package is checked, with its snapshots and rules file.

    Returns:
        One error when it has no package, when this clone's tool is missing, when the check
        cannot run, or when it fails with no output; otherwise the tool's "path: message"
        lines, which are empty when the package passes.
    """
    base = root / STANDARDS_DIR
    if not base.is_dir():
        return ["standards: package missing"]
    tool = ROOT / STANDARDS_TOOL
    if not tool.is_file():
        return ["standards_tool.py: missing"]
    try:
        proc = subprocess.run(
            [
                sys.executable,
                str(tool),
                "check",
                "--standards",
                str(base),
                "--repo",
                str(root),
                "--full",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
        )
    except OSError as exc:
        return [f"standards: package check could not run: {exc}"]
    lines = [line for line in proc.stdout.splitlines() if line.strip() != ""]
    if proc.returncode == 0:
        return []
    return lines if len(lines) > 0 else ["standards: package check failed"]


def run_standards_tool(command: str, extra: List[str]) -> int:
    """Run this clone's standards tool on this clone's package and return its exit code.

    Args:
        command: One of the tool's commands. ``check`` runs in full, against this clone's
            snapshots and rules file.
        extra: The remaining arguments, passed through after the repository's own.

    Returns:
        The tool's exit code; 1 when the tool is missing.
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


def _capture_git(args: List[str], cwd: Path) -> Tuple[int, str]:
    """Run git in a folder and return its exit code and output.

    Args:
        args: The arguments after ``git``.
        cwd: The folder git runs in.

    Returns:
        (exit code, output with stdout and stderr joined and stripped), or (1, the error)
        when git cannot be started.
    """
    try:
        proc = subprocess.run(
            ["git"] + args,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
        )
    except OSError as exc:
        return 1, str(exc)
    return proc.returncode, proc.stdout.strip()


def _commit(root: Path) -> str:
    """Return the clone's HEAD commit, or "unknown" when git cannot tell."""
    code, out = _capture_git(["rev-parse", "HEAD"], root)
    return out if code == 0 and out != "" else "unknown"


def _hash_bytes(data: bytes) -> str:
    """Return the SHA-256 hex digest of bytes."""
    return hashlib.sha256(data).hexdigest()


def _normalize_newlines(data: bytes) -> bytes:
    """Return the bytes with CRLF line endings made LF.

    Bytes that do not decode as UTF-8 are returned unchanged.
    """
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data
    return text.replace("\r\n", "\n").encode("utf-8")


_TOML_ESC = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t"}


def _quote_toml(value: str) -> str:
    """Return value as a quoted TOML basic string, with its special characters escaped."""
    out = []
    for ch in value:
        if ch in _TOML_ESC:
            out.append(_TOML_ESC[ch])
        elif ord(ch) < 0x20 or ord(ch) == 0x7F:
            out.append(f"\\u{ord(ch):04x}")
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def render_codex_agent(meta: Dict[str, str], body: str) -> str:
    """Return a Codex agent definition in TOML: name, description and instructions.

    Args:
        meta: The agent's front matter; its name and description are used.
        body: The text after the front matter, which becomes developer_instructions.
    """
    return (
        f"name = {_quote_toml(meta['name'])}\n"
        f"description = {_quote_toml(meta['description'])}\n"
        f"developer_instructions = {_quote_toml(body)}\n"
    )


_YAML_RISKY = re.compile(r"^[\s\-?:,\[\]{}#&*!|>'\"%@`]|: | #|\s$|[\r\n]")


def _quote_yaml(value: str) -> str:
    """Return value as YAML text: as a JSON string when a character of it could read as YAML."""
    return json.dumps(value) if _YAML_RISKY.search(value) is not None else value


def render_copilot_agent(meta: Dict[str, str], body: str) -> str:
    """Return a Copilot agent definition: YAML front matter, then the body.

    Args:
        meta: The agent's front matter; its name and description are used.
        body: The text after the front matter.
    """
    return (
        f"---\nname: {_quote_yaml(meta['name'])}\n"
        f"description: {_quote_yaml(meta['description'])}\n---\n{body}"
    )


def _resolve_codex_home_rel(home: Path, env: Mapping[str, str]) -> Optional[str]:
    """Return Codex's home folder relative to the user's home, as posix text.

    Args:
        home: The user's home folder.
        env: The environment CODEX_HOME is read from; ".codex" when it is unset or empty.

    Returns:
        None when CODEX_HOME resolves outside the home folder; nothing is installed for
        Codex then.
    """
    value = env.get("CODEX_HOME")
    if value is None or value == "":
        return ".codex"
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = home / path
    resolved, base = path.resolve(), home.resolve()
    if resolved != base and base not in resolved.parents:
        return None
    return resolved.relative_to(base).as_posix()


def _build_agent_targets(home: Path, name: str, codex_rel: Optional[str]) -> List[Tuple[Path, str]]:
    """List where an agent is installed, as (path, target) pairs.

    Args:
        home: The user's home folder.
        name: The agent's name, already checked to be a plain file name.
        codex_rel: Codex's home relative to the home folder, or None to leave Codex out.
    """
    targets = [
        (home / ".claude/agents" / (name + ".md"), "claude"),
        (home / ".copilot/agents" / (name + ".agent.md"), "copilot"),
    ]
    if codex_rel is not None:
        targets.append((home / codex_rel / "agents" / (name + ".toml"), "codex"))
    return targets


def _list_standards_files(root: Path) -> List[Tuple[Path, bytes]]:
    """Return the standards package to install beside its skill.

    The package is the tool, the documents and the manifest.

    Args:
        root: The clone being installed from.

    Returns:
        (path under the skill folder, bytes) pairs. The tool is present when the clone has
        one; otherwise a warning is printed and it is left out. The documents and manifest
        come from standards/ when it exists; snapshots never install.
    """
    entries = []  # type: List[Tuple[Path, bytes]]
    tool = root / STANDARDS_TOOL
    if tool.is_file():
        entries.append(
            (CODING_STANDARDS_SKILL / STANDARDS_TOOL, _normalize_newlines(tool.read_bytes()))
        )
    else:
        print(
            f"warning: {STANDARDS_TOOL} is missing; the standards tool is not installed",
            file=sys.stderr,
        )
    base = root / STANDARDS_DIR
    if not base.is_dir():
        print(
            f"warning: {STANDARDS_DIR}: package missing; no standards documents are installed",
            file=sys.stderr,
        )
        return entries
    for src in sorted(base.glob("*.md")) + [base / "manifest.json"]:
        if src.is_file():
            entries.append(
                (
                    CODING_STANDARDS_SKILL / STANDARDS_DIR / src.name,
                    _normalize_newlines(src.read_bytes()),
                )
            )
    return entries


def build_desired_files(
    root: Path, home: Path, gsm: bool, env: Mapping[str, str]
) -> Dict[Path, bytes]:
    """Build everything an install writes: each file's path and the bytes for it.

    Args:
        root: The clone installed from.
        home: The user's home folder.
        gsm: Whether the GSM skills are included.
        env: The environment CODEX_HOME is read from.

    Returns:
        Agents in each target's format, skills under both skill targets, and the standards
        package beside its skill. An agent whose name is not a plain file name is skipped
        with a warning.
    """
    files = {}  # type: Dict[Path, bytes]
    codex_rel = _resolve_codex_home_rel(home, env)
    if codex_rel is None:
        print(
            "warning: CODEX_HOME is outside the home folder; Codex agents not installed",
            file=sys.stderr,
        )
    for agent in list_agent_files(root):
        source = _normalize_newlines(agent.read_bytes())
        meta, body = parse_frontmatter(source.decode("utf-8"))
        name = meta.get("name", "")
        if name == "" or Path(name).name != name or name in (".", ".."):
            print(f"warning: skipping agent with unusable name: {agent}", file=sys.stderr)
            continue
        for path, kind in _build_agent_targets(home, name, codex_rel):
            if kind == "claude":
                files[path] = source
            elif kind == "codex":
                files[path] = render_codex_agent(meta, body).encode("utf-8")
            else:
                files[path] = render_copilot_agent(meta, body).encode("utf-8")
    for skill in list_skill_dirs(root, gsm):
        for src in sorted(p for p in skill.rglob("*") if p.is_file()):
            rel = src.relative_to(skill)
            data = _normalize_newlines(src.read_bytes())
            for target in SKILL_TARGETS:
                files[home / target / skill.name / rel] = data
    for rel, data in _list_standards_files(root):
        for target in SKILL_TARGETS:
            files[home / target / rel] = data
    return files


def _format_rel_path(home: Path, path: Path) -> str:
    """Return path relative to home, with forward slashes."""
    return path.relative_to(home).as_posix()


def _load_state(home: Path) -> Dict[str, object]:
    """Return the install state recorded under home; empty when it is missing or unreadable."""
    try:
        return json.loads((home / STATE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _tracked_files(state: Dict[str, object]) -> Dict[str, str]:
    """Return the files the state records, by relative path and digest.

    An entry whose path is absolute, climbs with ".." or holds a colon is ignored with a
    warning.
    """
    files = {}  # type: Dict[str, str]
    for rel, digest in dict(state.get("files", {})).items():
        parts = rel.replace("\\", "/").split("/")
        if Path(rel).is_absolute() or rel.startswith("/") or ".." in parts or ":" in rel:
            print(f"warning: ignoring unsafe state entry: {rel}", file=sys.stderr)
            continue
        files[rel] = digest
    return files


def _save_state(home: Path, state: Dict[str, object]) -> None:
    """Write the install state under home, replacing the old file atomically.

    Args:
        home: The user's home folder.
        state: The state to record, as JSON.
    """
    path = home / STATE
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix="state-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(state, indent=2, sort_keys=True) + "\n")
        os.replace(tmp, str(path))
    except BaseException:
        if Path(tmp).exists():
            os.unlink(tmp)
        raise


def _prune(home: Path, start: Path, codex_homes: Tuple[Optional[str], ...] = ()) -> None:
    """Remove the folders an uninstall left empty, from start up to home.

    Args:
        home: The user's home folder, which is never removed.
        start: The folder to start from.
        codex_homes: Codex homes whose agents folders are kept, like those in KEEP_DIRS.
    """
    keep = {home / k for k in KEEP_DIRS}
    keep.update(home / c / "agents" for c in codex_homes if c is not None and c != "")
    folder = start
    while folder != home and folder not in keep and home in folder.parents:
        try:
            folder.rmdir()
        except OSError:
            return
        folder = folder.parent


def _read_state_codex_home(state: Dict[str, object]) -> Optional[str]:
    """Return the Codex home the state records, or None when it is missing or unsafe."""
    value = state.get("codex_home")
    if not isinstance(value, str):
        return None
    if (
        Path(value).is_absolute()
        or value.startswith("/")
        or ".." in value.replace("\\", "/").split("/")
    ):
        return None
    return value


def _remove_if_ours(
    home: Path,
    rel: str,
    digest: str,
    codex_homes: Tuple[Optional[str], ...] = (),
    force: bool = False,
) -> str:
    """Remove one installed file when it is still what install wrote, and prune its folders.

    Args:
        home: The user's home folder.
        rel: The file's path relative to home.
        digest: The digest install recorded for the file.
        codex_homes: Codex homes whose agents folders are kept when pruning.
        force: Remove the file even when its content differs from the recorded digest.

    Returns:
        "gone" when the file is already absent, "edited" when it was kept because it
        differs, otherwise "removed".

    Raises:
        OSError: When the file cannot be read or removed.
    """
    path = home / rel
    if not path.is_file():
        return "gone"
    if not force and _hash_bytes(path.read_bytes()) != digest:
        return "edited"
    path.unlink()
    print(f"removed: {path}")
    _prune(home, path.parent, codex_homes)
    return "removed"


def _find_skill_folder(home: Path, path: Path) -> Path:
    """Return the skill folder an installed file sits in: the first three parts under home."""
    return home.joinpath(*path.relative_to(home).parts[:3])


def _find_foreign_skill_folders(
    desired: Dict[Path, bytes], home: Path, old: Dict[str, str]
) -> List[Path]:
    """Find skills whose SKILL.md is installed but was not written by this tool.

    Args:
        desired: What an install would write.
        home: The user's home folder.
        old: The files the state records, by relative path and digest.

    Returns:
        The skill folders that hold a SKILL.md which is not in the state and differs from
        what would be installed.
    """
    folders = []  # type: List[Path]
    for path, data in sorted(desired.items()):
        if path.name != "SKILL.md" or _find_skill_folder(home, path) != path.parent:
            continue
        if _format_rel_path(home, path) in old or not path.exists():
            continue
        try:
            same = path.read_bytes() == data
        except OSError:
            same = False
        if not same:
            folders.append(path.parent)
    return folders


def _install_file(
    path: Path, data: bytes, rel: str, old: Dict[str, str], force: bool
) -> Tuple[str, str]:
    """Write one file unless an existing one must be kept, and return what happened.

    Args:
        path: The file to write.
        data: The bytes to write.
        rel: The file's path relative to home, as the state records it.
        old: The files the state records, by relative path and digest.
        force: Replace a file even when this tool did not write it or it was edited since.

    Returns:
        (outcome, digest of the data): "unchanged" when the file already holds the data,
        "foreign" when an unrecorded file differs, "edited" when a recorded file no longer
        holds its recorded content, otherwise "written".

    Raises:
        OSError: When the file cannot be read or written.
    """
    digest = _hash_bytes(data)
    if path.exists():
        current = _hash_bytes(path.read_bytes())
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
    """Install or refresh the clone's files under home, and record what was written.

    Args:
        root: The clone installed from.
        home: The user's home folder.
        gsm: Whether the GSM skills are included.
        env: The environment CODEX_HOME is read from.
        force: Overwrite files this tool did not write, or that were edited since.

    Returns:
        1 when any file was skipped, otherwise 0. The state is saved even when a file
        cannot be written.
    """
    desired = build_desired_files(root, home, gsm, env)
    old_state = _load_state(home)
    old = _tracked_files(old_state)
    new = dict(old)  # type: Dict[str, str]
    codex_rel = _resolve_codex_home_rel(home, env)
    homes = (_read_state_codex_home(old_state), codex_rel)
    counts = {"written": 0, "unchanged": 0, "skipped": 0, "removed": 0}
    try:
        blocked = [] if force else _find_foreign_skill_folders(desired, home, old)
        for folder in blocked:
            print(f"skipped (not ours): {folder}")
            counts["skipped"] += 1
        for path, data in sorted(desired.items()):
            if any(b in path.parents for b in blocked):
                continue
            rel = _format_rel_path(home, path)
            try:
                outcome, digest = _install_file(path, data, rel, old, force)
            except OSError as exc:
                print(f"skipped (error): {path}: {exc}")
                counts["skipped"] += 1
                continue
            if outcome in ("written", "unchanged"):
                new[rel] = digest
                counts[outcome] += 1
            else:
                print(f"skipped ({'not ours' if outcome == 'foreign' else outcome}): {path}")
                counts["skipped"] += 1
        desired_rel = {_format_rel_path(home, p) for p in desired}
        for rel, digest in sorted(old.items()):
            if rel in desired_rel:
                continue
            try:
                result = _remove_if_ours(home, rel, digest, homes, force)
            except OSError as exc:
                print(f"skipped (error): {home / rel}: {exc}")
                counts["skipped"] += 1
                continue
            new.pop(rel, None)
            if result == "edited":
                print(f"kept (edited, no longer ours): {home / rel}")
                counts["skipped"] += 1
            elif result == "removed":
                counts["removed"] += 1
    finally:
        state = {"clone": str(root), "gsm": gsm, "commit": _commit(root), "files": new}  # type: Dict[str, object]
        if codex_rel is not None:
            state["codex_home"] = codex_rel
        _save_state(home, state)
    print(
        f"install: {counts['written']} written, {counts['unchanged']} unchanged, "
        f"{counts['skipped']} skipped, {counts['removed']} removed"
    )
    return 1 if counts["skipped"] != 0 else 0


def uninstall(home: Path) -> int:
    """Remove what install recorded under home.

    Args:
        home: The user's home folder.

    Returns:
        1 when a recorded file was kept because it was edited or could not be removed,
        otherwise 0.
    """
    loaded = _load_state(home)
    old = _tracked_files(loaded)
    homes = (_read_state_codex_home(loaded),)
    removed = skipped = 0
    for rel, digest in sorted(old.items()):
        try:
            result = _remove_if_ours(home, rel, digest, homes)
        except OSError as exc:
            print(f"skipped (error): {home / rel}: {exc}")
            skipped += 1
            continue
        if result == "edited":
            print(f"skipped (edited): {home / rel}")
            skipped += 1
        elif result == "removed":
            removed += 1
    state = home / STATE
    if state.is_file():
        state.unlink()
        _prune(home, state.parent, homes)
    print(f"uninstall: {removed} removed, {skipped} skipped")
    return 1 if skipped != 0 else 0


def update(root: Path, home: Path, env: Mapping[str, str]) -> int:
    """Pull the clone, then install from it.

    Args:
        root: The clone, which must be the one already installed from.
        home: The user's home folder.
        env: The environment CODEX_HOME is read from.

    Returns:
        1 when nothing is installed or the pull fails; otherwise install's exit code.
    """
    state = _load_state(home)
    if not isinstance(state, dict) or len(state) == 0:
        print("not installed: run install first", file=sys.stderr)
        return 1
    clone = state.get("clone")
    # clone is written only as str(root); the type guard covers a hand-edited state file.
    if isinstance(clone, str) and clone != "" and Path(clone).exists() and Path(clone) != root:
        print(f"warning: installed from {clone} but updating {root}", file=sys.stderr)
    old_commit = _commit(root)
    code, out = _capture_git(["pull", "--ff-only"], root)
    if code != 0:
        print(f"git pull failed: {out}", file=sys.stderr)
        return 1
    print(f"commit: {old_commit} -> {_commit(root)}")
    return install(root, home, bool(state.get("gsm")), env)


START_RE = re.compile(r"^<!-- gda:rules:start (.*) -->$")
END_MARK = "<!-- gda:rules:end -->"
ATTR_RE = re.compile(r"(\w+)=(\S+)")
IMPORT_LINE = "@AGENTS.md"
CODEX_LIMIT = 32768


def _read_section_text(root: Path, sections: List[str]) -> str:
    """Return the text of the rule sections, in RULE_SECTIONS order, joined by a blank line."""
    chunks = []
    for name in RULE_SECTIONS:
        if name in sections:
            text = (root / "rules" / (name + ".md")).read_bytes().decode("utf-8")
            chunks.append(text.replace("\r\n", "\n").rstrip("\n"))
    return "\n\n".join(chunks) + "\n"


def render_block(root: Path, sections: List[str], commit: str, newline: str) -> str:
    """Return the gda:rules block: its start marker, the sections' rules and its end marker.

    Args:
        root: The clone whose rules/ folder is read.
        sections: The sections to include; each must be in RULE_SECTIONS, at least one.
        commit: The clone's commit, recorded in the start marker.
        newline: The line ending to write the block with.

    Raises:
        ValueError: When a section is unknown or none is given.
    """
    unknown = [s for s in sections if s not in RULE_SECTIONS]
    if len(unknown) > 0 or len(sections) == 0:
        listed = ", ".join(unknown)
        raise ValueError(f"unknown rule section: {listed if listed != '' else 'none given'}")
    body = _read_section_text(root, sections)
    listed = ",".join(s for s in RULE_SECTIONS if s in sections)
    start = (
        f"<!-- gda:rules:start sections={listed} commit={commit} "
        f"sha256={_hash_bytes(body.encode('utf-8'))} -->"
    )
    return start + newline + body.replace("\n", newline) + END_MARK


def _split_lines_with_spans(text: str) -> List[Tuple[int, int, str]]:
    """Return each line of text with its span: (start, end, the line including its newline)."""
    return [(m.start(), m.end(), m.group(0)) for m in re.finditer(r"[^\n]*\n|[^\n]+", text)]


def find_block(text: str) -> Optional[Tuple[int, int, Dict[str, str]]]:
    """Find the gda:rules block in a document.

    Args:
        text: The document, such as an AGENTS.md.

    Returns:
        (start of the start marker, end of the end marker, the start marker's attributes)
        when the document holds a block, otherwise None.

    Raises:
        ValueError: When a marker is malformed, a start marker is repeated, an end marker
            has no start, or a start marker has no end.
    """
    start = None  # type: Optional[Tuple[int, Dict[str, str]]]
    found = None  # type: Optional[Tuple[int, int, Dict[str, str]]]
    for begin, _, line in _split_lines_with_spans(text):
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


def _extract_block_body(text: str, span: Tuple[int, int]) -> str:
    """Return the lines between a block's two markers, with CRLF made LF."""
    lines = _split_lines_with_spans(text[span[0] : span[1]])
    return "".join(line for _, _, line in lines[1:-1]).replace("\r\n", "\n")


def _detect_newline(data: bytes) -> str:
    """Return the line ending bytes use: "\\r\\n" when the first line ends so, else "\\n"."""
    pos = data.find(b"\n")
    return "\r\n" if pos > 0 and data[pos - 1 : pos] == b"\r" else "\n"


def _read_text(path: Path) -> Optional[str]:
    """Return a file's text as UTF-8, or None when it is not a regular file."""
    if not path.is_file():
        return None
    return path.read_bytes().decode("utf-8")


def _warn_size(path: Path) -> None:
    """Warn on stderr when a file is over the size at which Codex stops reading project docs."""
    if path.is_file() and path.stat().st_size > CODEX_LIMIT:
        print(
            f"warning: {path} is over 32 KiB; Codex stops reading project docs at that size",
            file=sys.stderr,
        )


def _write_bytes(path: Path, data: bytes) -> None:
    """Write bytes to a file atomically, through a temporary file beside it.

    An existing file's mode is kept.

    Args:
        path: The file to write, resolved through symbolic links.
        data: The bytes to write.
    """
    target = path.resolve()
    fd, tmp = tempfile.mkstemp(dir=str(target.parent), prefix=".gda-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        if target.exists():
            shutil.copymode(str(target), tmp)
        os.replace(tmp, str(target))
    except BaseException:
        if Path(tmp).exists():
            os.unlink(tmp)
        raise


def _write(path: Path, text: str) -> None:
    """Write text to a file as UTF-8, atomically."""
    _write_bytes(path, text.encode("utf-8"))


def _build_claude_import(existing: Optional[str]) -> Optional[str]:
    """Return the CLAUDE.md text that imports AGENTS.md, or None when it already does.

    Args:
        existing: The file's text, or None when there is no file.

    Returns:
        The text with "@AGENTS.md" added at the top, followed by a blank line in the file's
        own line ending; just "@AGENTS.md" and a newline when there is no file; None when
        the import line is already there.
    """
    if existing is None:
        return IMPORT_LINE + "\n"
    if any(line.strip().lstrip("\ufeff") == IMPORT_LINE for line in existing.split("\n")):
        return None
    newline = _detect_newline(existing.encode("utf-8"))
    return IMPORT_LINE + newline + newline + existing


def _load_block(agents: Path) -> Tuple[str, Tuple[int, int, Dict[str, str]]]:
    """Read an AGENTS.md and locate its gda:rules block.

    Args:
        agents: The AGENTS.md file.

    Returns:
        The file's text, and what find_block returns for it.

    Raises:
        ValueError: When the file is missing or holds no block, and whatever find_block
            raises.
    """
    text = _read_text(agents)
    if text is None:
        raise ValueError(f"{agents} not found")
    block = find_block(text)
    if block is None:
        raise ValueError(f"no gda:rules block in {agents}")
    return text, block


def add_rules(root: Path, repo: Path, sections: List[str]) -> int:
    """Add the gda:rules block to a project's AGENTS.md, and the import of it to CLAUDE.md.

    Args:
        root: The clone whose rules/ folder is read.
        repo: The project folder.
        sections: The rule sections to add.

    Returns:
        0 when written; 1 when AGENTS.md already has a block, CLAUDE.md is not a regular
        file, or a file cannot be read or written. AGENTS.md is restored when CLAUDE.md
        cannot be written.
    """
    agents, claude = repo / "AGENTS.md", repo / "CLAUDE.md"
    try:
        if claude.exists() and not claude.is_file():
            raise ValueError(f"{claude} is not a regular file")
        text = _read_text(agents)
        if text is None:
            text = ""
        if find_block(text) is not None:
            print(f"{agents} already has a gda:rules block; use rules update", file=sys.stderr)
            return 1
        newline = _detect_newline(text.encode("utf-8"))
        block = render_block(root, sections, _commit(root), newline)
        if agents.exists() and claude.exists() and agents.samefile(claude):
            print(f"{claude} is the same file as AGENTS.md; skipping the import")
            claude_text = None
        else:
            claude_text = _build_claude_import(_read_text(claude))
    except (OSError, ValueError) as exc:
        print(f"rules add: {exc}", file=sys.stderr)
        return 1
    if text != "":
        if not text.endswith("\n"):
            text += newline
        if text.split("\n")[-2].strip() != "":
            text += newline
    original = agents.read_bytes() if agents.is_file() else None
    try:
        _write(agents, text + block + newline)
        if claude_text is not None:
            _write(claude, claude_text)
    except OSError as exc:
        print(f"rules add: {exc}", file=sys.stderr)
        try:
            if original is None:
                agents.unlink()
            else:
                _write_bytes(agents, original)
        except OSError:
            pass
        return 1
    print(f"rules add: wrote {agents}")
    _warn_size(agents)
    return 0


def update_rules(root: Path, repo: Path) -> int:
    """Replace a project's gda:rules block with the clone's current rules.

    Args:
        root: The clone whose rules/ folder is read.
        repo: The project folder.

    Returns:
        0 when written; 1 when the block cannot be found or rendered, or the file cannot
        be written.
    """
    agents = repo / "AGENTS.md"
    try:
        text, (start, end, attrs) = _load_block(agents)
        sections = [s for s in attrs["sections"].split(",") if s != ""]
        block = render_block(root, sections, _commit(root), _detect_newline(text.encode("utf-8")))
    except (OSError, ValueError) as exc:
        print(f"rules update: {exc}", file=sys.stderr)
        return 1
    try:
        _write(agents, text[:start] + block + text[end:])
    except OSError as exc:
        print(f"rules update: {exc}", file=sys.stderr)
        return 1
    print(f"rules update: {attrs['sections']} at commit {_commit(root)}")
    _warn_size(agents)
    return 0


def check_rules(root: Path, repo: Path, latest: bool) -> int:
    """Check that a project's gda:rules block is intact and, when asked, current.

    Args:
        root: The clone whose commit the block's commit is compared with.
        repo: The project folder.
        latest: Also fail when the block was written at another commit than the clone's.

    Returns:
        0 when the block passes; 1 when it cannot be read, was edited by hand, or is
        behind the clone.
    """
    agents = repo / "AGENTS.md"
    try:
        text, (start, end, attrs) = _load_block(agents)
    except (OSError, ValueError) as exc:
        print(f"rules check: {exc}", file=sys.stderr)
        return 1
    _warn_size(agents)
    if _hash_bytes(_extract_block_body(text, (start, end)).encode("utf-8")) != attrs["sha256"]:
        print("rules check: block was edited by hand; run rules update", file=sys.stderr)
        return 1
    if latest and attrs["commit"] != _commit(root):
        print(
            f"rules check: block is at {attrs['commit']}, clone is at {_commit(root)}; "
            f"run rules update",
            file=sys.stderr,
        )
        return 1
    print("rules check: ok")
    return 0


# Native GSD agent_skills registrations; keep project-specific settings intact.
GSD_SKILLS = {
    "gsd-planner": (
        "architecture-memory",
        "architecture-review",
        "gsd-consistency-review",
        "coding-standards-review",
    ),
    "gsd-plan-checker": (
        "architecture-memory",
        "architecture-review",
        "gsd-consistency-review",
        "coding-standards-review",
    ),
    # The executor builds and cleans up to the coding standards; it does not review.
    "gsd-executor": ("architecture-memory", "coding-standards-review"),
    "gsd-verifier": (
        "architecture-memory",
        "architecture-review",
        "gsd-consistency-review",
        "coding-standards-review",
    ),
    "gsd-code-reviewer": (
        "architecture-memory",
        "architecture-review",
        "gsd-consistency-review",
        "codex-review",
        "coding-standards-review",
    ),
}

_SKILL_PREFIXES = (
    "global:",
    ".claude/skills/",
    "./.claude/skills/",
    ".agents/skills/",
    "./.agents/skills/",
)


def _build_skill_aliases(names: Tuple[str, ...]) -> Set[str]:
    """Return each skill name under every prefix it may be registered with."""
    return {prefix + name for name in names for prefix in _SKILL_PREFIXES}


class ReviewDepth(enum.Enum):
    """A code review depth, as GSD's workflow.code_review_depth reads it."""

    QUICK = "quick"
    STANDARD = "standard"
    DEEP = "deep"


GSD_REVIEW_DEPTHS = tuple(depth.value for depth in ReviewDepth)


def _reject_duplicate_keys(pairs: List[Tuple[str, object]]) -> Dict[str, object]:
    """Build a JSON object from its key-value pairs, refusing a repeated key.

    Args:
        pairs: The pairs the JSON decoder hands to an object_pairs_hook.

    Returns:
        The object's keys and values, in order.

    Raises:
        ValueError: When a key appears more than once.
    """
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + key)
        result[key] = value
    return result


def configure_gsd(
    repo: Path, check_only: bool = False, migrate: bool = False, review_depth: Optional[str] = None
) -> int:
    """Register the shared skills in a project's GSD configuration.

    Args:
        repo: The project folder, which must hold its own .planning/config.json.
        check_only: Report a difference without writing.
        migrate: Also undo what the old configure forced: the executor's review skills and,
            unless a depth is given, a deep review depth.
        review_depth: The code review depth to set, one of GSD_REVIEW_DEPTHS; None keeps
            the project's depth unless that is invalid.

    Returns:
        0 when the configuration is current or was written; 1 when it differs in check_only
        mode, or the file is missing, outside the project or malformed.
    """
    path = repo / ".planning" / "config.json"
    try:
        if not path.is_file() or not path.resolve().is_relative_to(repo.resolve()):
            raise ValueError("expected an existing project-local .planning/config.json")
        original = path.read_text(encoding="utf-8")
        config = json.loads(original, object_pairs_hook=_reject_duplicate_keys)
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
                existing = [
                    x
                    for x in existing
                    if x
                    not in _build_skill_aliases(("architecture-review", "gsd-consistency-review"))
                ]
            # Normalize known project-local aliases to global:; keep unrelated custom skills.
            kept = [x for x in existing if x not in _build_skill_aliases(names)]
            registrations[agent] = kept + [
                "global:" + name for name in names if "global:" + name not in kept
            ]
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
            print(
                "gsd: configuration differs; run gsd configure" + (" --migrate" if migrate else ""),
                file=sys.stderr,
            )
            return 1
        _write(path, json.dumps(config, indent=2, ensure_ascii=False) + "\n")
        print(f"gsd: configured {path}")
        print("gsd: verify actual skill resolution and invocation in your installed GSD runtime")
        return 0
    except (OSError, ValueError) as exc:
        print(f"gsd: {exc}", file=sys.stderr)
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


def split_markdown_blocks(body: str) -> List[Tuple[str, str]]:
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
            closes = (
                code is not None
                and code[1] is None
                and code[2][0] == fence[0]
                and len(code[2]) >= len(fence)
                and code[3].strip() == ""
                and (indent >= item_column if item_column > 0 else indent <= MARKDOWN_INDENT)
            )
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
        if (
            code is not None
            and indent <= MARKDOWN_INDENT
            and not (code[2][0] == "`" and "`" in code[3])
        ):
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
    return [CODE_BLOCK if kind == "code" else text for kind, text in split_markdown_blocks(body)]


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
        for following in lines[index + 1 :]:
            if (
                THEMATIC_BREAK.match(following) is not None
                or LINK_REFERENCE.match(following) is not None
            ):
                continue
            boundary = ATX_HEADING.match(following)
            if boundary is None or len(boundary[1]) > level:
                return True
            break
    return False


def find_standards_evidence(body: str, heading: str) -> Optional[str]:
    """Return the first json code block inside a Markdown section, or None.

    Args:
        body: Markdown text, such as the body of a review record.
        heading: The ATX heading of the section, in lower case.

    Returns:
        The text of the first fenced block whose info string's first word is ``json`` that
        sits after the heading, found as has_markdown_section finds it, and before the
        next heading of the same or higher level. None when there is no such section or
        no such block.
    """
    words = [re.escape(word) for word in heading.split()]
    title = re.compile(r"[ \t]+".join(words) + r"\b.*", re.IGNORECASE)
    level = len(heading) - len(heading.lstrip("#"))
    blocks = split_markdown_blocks(body)
    for index, (kind, text) in enumerate(blocks):
        if kind != "line" or title.fullmatch(text.rstrip()) is None:
            continue
        for following_kind, following in blocks[index + 1 :]:
            if following_kind == "code":
                info = following.split("\n", 1)[0].split()
                if len(info) > 0 and info[0] == JSON_INFO:
                    return following.partition("\n")[2]
                continue
            if (
                THEMATIC_BREAK.match(following) is not None
                or LINK_REFERENCE.match(following) is not None
            ):
                continue
            boundary = ATX_HEADING.match(following)
            if boundary is not None and len(boundary[1]) <= level:
                break
    return None


# What the gate requires of the evidence block inside the pass section. It checks shape
# and bindings, not meaning.
RULE_ID = re.compile(r"[A-Z][A-Z0-9]*-[0-9]{3}")
# A value that is nothing but an angle-bracketed token, the form of the skill's example.
PLACEHOLDER = re.compile(r"<[^<>]*>")


class EvidenceOutcome(enum.Enum):
    """The outcome a coding standards pass records for the change."""

    NO_VIOLATIONS = "no_violations"
    FINDINGS = "findings"
    NOT_APPLICABLE = "not_applicable"
    GENERATED_ONLY = "generated_only"


EVIDENCE_OUTCOMES = tuple(outcome.value for outcome in EvidenceOutcome)
# The outcomes of a change that has no reviewed source: both leave reviewed_in_full empty.
OUTCOMES_WITHOUT_REVIEWED_SOURCE = tuple(
    outcome.value for outcome in (EvidenceOutcome.NOT_APPLICABLE, EvidenceOutcome.GENERATED_ONLY)
)
# The only disposition with which a record passes the gate.
PASS_DISPOSITION = "pass"


class EvidenceLanguage(enum.Enum):
    """A language the standards package covers, as the evidence block names it."""

    CPP = "cpp"
    DART = "dart"
    PYTHON = "python"
    TYPESCRIPT = "typescript"


EVIDENCE_LANGUAGES = tuple(language.value for language in EvidenceLanguage)
EVIDENCE_TEXT_KEYS = ("standards_version", "outcome", "disposition")
EVIDENCE_LIST_KEYS = (
    "languages",
    "files",
    "automated_checks",
    "manual_rules",
    "findings",
    "missing_verification",
    "exceptions",
)
EVIDENCE_TEXT_LIST_KEYS = ("languages", "files", "manual_rules", "exceptions")


class CheckStatus(enum.Enum):
    """The state of an automated check in the evidence block."""

    PASSED = "passed"
    FAILED = "failed"
    NOT_RUN = "not_run"
    UNAVAILABLE = "unavailable"


CHECK_STATUSES = tuple(status.value for status in CheckStatus)
CHECK_TEXT_KEYS = ("tool", "status", "result")
CHECK_RAN_STATUSES = tuple(status.value for status in (CheckStatus.PASSED, CheckStatus.FAILED))
# What a check reports beside its files when it ran, and reports as null when it did not.
CHECK_RUN_KEYS = ("version", "command", "exit_status")
FINDING_TEXT_KEYS = (
    "id",
    "rule",
    "severity",
    "path",
    "description",
    "evidence",
    "correction",
    "disposition",
    "origin",
)


class FindingSeverity(enum.Enum):
    """The severity a coding standards finding carries."""

    WARNING = "warning"
    CRITICAL = "critical"


FINDING_SEVERITIES = tuple(severity.value for severity in FindingSeverity)


class FindingDisposition(enum.Enum):
    """What the change did about a finding."""

    FIXED = "fixed"
    ACCEPTED = "accepted"
    OPEN = "open"


FINDING_DISPOSITIONS = tuple(disposition.value for disposition in FindingDisposition)


class FindingOrigin(enum.Enum):
    """Whether a finding was introduced by the change or already existed."""

    INTRODUCED = "introduced"
    EXISTING = "existing"


FINDING_ORIGINS = tuple(origin.value for origin in FindingOrigin)
# Two entries a rule's `exceptions` list can hold that the gate reads for itself: a rule that is
# accepted by a fix alone, and a project exception, which is an approved ID and so stands in the
# finding's `exception` and not in its approval (REV-035).
FIX_ONLY_ENTRY = ("none",)
PROJECT_EXCEPTION = "project-exception"
CLEANUP_LIST_KEYS = ("reviewed_in_full", "remaining", "excluded")


class ExclusionReason(enum.Enum):
    """Why a file may stand outside the cleanup without an approved exception (CLEAN-036)."""

    GENERATED = "generated"
    VENDORED = "vendored"
    THIRD_PARTY = "third_party"


EXCLUSION_REASONS = tuple(reason.value for reason in ExclusionReason)
# The covered language each source suffix belongs to.
SOURCE_LANGUAGES = {
    ".py": "python",
    ".dart": "dart",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".js": "typescript",
    ".jsx": "typescript",
    ".mjs": "typescript",
    ".cjs": "typescript",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".hpp": "cpp",
    ".hh": "cpp",
    ".h": "cpp",
    ".c": "cpp",
}
# The build files of the C++ rules (coding-standards.md; CPP-058 to CPP-060).
CMAKE_SUFFIX = ".cmake"
CMAKE_LISTS = "CMakeLists.txt"
PLANNING_PREFIX = ".planning/"


def read_approved_standards_version() -> str:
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
    if not isinstance(version, str) or version == "":
        raise ValueError("standards: manifest.json has no version")
    return version


def _read_rule_index() -> List[Dict[str, object]]:
    """Return the rule index of the approved standards package in this clone, read through its tool.

    The tool owns the parsing of the documents, so no second reader of the rule format exists.

    Returns:
        Every rule the tool's index finds in the package, with its ID and its exceptions entry.

    Raises:
        ValueError: When the tool cannot run, or its output is not an index of rules.
    """
    try:
        output = subprocess.check_output(
            [
                sys.executable,
                str(ROOT / STANDARDS_TOOL),
                "index",
                "--standards",
                str(ROOT / STANDARDS_DIR),
            ],
            stderr=subprocess.STDOUT,
            universal_newlines=True,
        )
        entries = json.loads(output)["rules"]
        if not isinstance(entries, list):
            raise ValueError("not an index of rules")
        identifiers = [entry.get("id") if isinstance(entry, dict) else None for entry in entries]
        kinds = [entry.get("exceptions") if isinstance(entry, dict) else None for entry in entries]
        if not _is_text_list(identifiers) or not all(isinstance(item, list) for item in kinds):
            raise ValueError("not an index of rules")
        return entries
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        raise ValueError(f"standards: rule index unavailable: {exc}")


def read_package_rules() -> Tuple[Set[str], Dict[str, Tuple[str, ...]]]:
    """Return the rule IDs of the approved package and, for each, the approvals its entry names.

    Returns:
        Every rule ID the tool's index finds in the package, and for each the kinds of approval
        its `exceptions` entry lists. A rule whose entry is `none` is accepted by a fix alone
        (REV-035).

    Raises:
        ValueError: When the tool cannot run, or its output is not an index of rules.
    """
    entries = _read_rule_index()
    kinds = {
        str(entry["id"]): tuple(str(kind) for kind in entry["exceptions"]) for entry in entries
    }
    return set(kinds), kinds


def _is_text(value: object) -> bool:
    """Report whether a value is non-empty text and not a placeholder."""
    if not isinstance(value, str):
        return False
    stripped = value.strip()
    return stripped != "" and PLACEHOLDER.fullmatch(stripped) is None


def _is_text_list(value: object) -> bool:
    """Report whether a value is a list of non-empty text."""
    return isinstance(value, list) and all(_is_text(item) for item in value)


def _is_number(value: object) -> bool:
    """Report whether a value is an integer; a bool is not one."""
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number_or_none(value: object) -> bool:
    """Report whether a value is an integer or None."""
    return value is None or _is_number(value)


def _is_text_or_none(value: object) -> bool:
    """Report whether a value is non-empty text or None."""
    return value is None or _is_text(value)


def _is_approval_or_none(value: object) -> bool:
    """Report whether a value is an approval, an object with a kind and a reference, or None."""
    return value is None or (
        isinstance(value, dict) and _is_text(value.get("kind")) and _is_text(value.get("reference"))
    )


def _describe_finding_problem(
    finding: object, index: int, rule_ids: Set[str], rule_exceptions: Dict[str, Tuple[str, ...]]
) -> Optional[str]:
    """Return the first reason a finding does not support a pass, or None.

    Args:
        finding: One entry of the evidence block's findings.
        index: Its position, for the message.
        rule_ids: The rule IDs of the approved package, which the finding's rule must be one of.
        rule_exceptions: For each rule of the package, the kinds of approval its entry names.

    Returns:
        The message a finding is rejected with, or None when it supports a pass.
    """
    where = f"coding standards evidence: findings[{index}]"
    if not isinstance(finding, dict):
        return where + " is not an object"
    for key in FINDING_TEXT_KEYS:
        if not _is_text(finding.get(key)):
            return f"{where}.{key} is missing or has the wrong type"
    if not _is_number_or_none(finding.get("line")):
        return where + ".line is missing or has the wrong type"
    if not _is_text_or_none(finding.get("exception")):
        return where + ".exception is missing or has the wrong type"
    approval = finding.get("approval")
    if not _is_approval_or_none(approval):
        return where + ".approval is missing or has the wrong type"
    if RULE_ID.fullmatch(finding["rule"]) is None:
        return where + ".rule is not a rule identifier"
    if finding["rule"] not in rule_ids:
        return f"{where}.rule {finding['rule']} is not a rule of the approved package"
    if finding["origin"] not in FINDING_ORIGINS:
        return f"{where}.origin is missing or has the wrong type"
    if finding["severity"] not in FINDING_SEVERITIES:
        return f"{where}.severity must be warning or critical"
    if finding["disposition"] not in FINDING_DISPOSITIONS:
        return f"{where}.disposition must be fixed, accepted or open"
    if finding["disposition"] == "open":
        return f"unaccepted coding standards finding {finding['id']}"
    if finding["disposition"] != "accepted":
        return None
    kinds = rule_exceptions.get(finding["rule"], ())
    # A rule that is accepted by a fix alone has no approval that could accept a violation.
    if kinds == FIX_ONLY_ENTRY:
        return (
            f"coding standards finding {finding['id']} is accepted on rule {finding['rule']}, "
            "which is accepted by a fix alone"
        )
    if finding["exception"] is None and approval is None:
        return (
            f"accepted coding standards finding {finding['id']} names neither an approved "
            "exception nor an approval"
        )
    if approval is None:
        return None
    # The approval is of a kind the rule's exceptions entry names (REV-035). A project exception
    # is an approved ID, which stands in `exception`.
    if approval["kind"] == PROJECT_EXCEPTION and finding["exception"] is None:
        return (
            f"accepted coding standards finding {finding['id']} is approved as a project "
            "exception and names no exception ID"
        )
    if approval["kind"] not in kinds:
        return (
            f"accepted coding standards finding {finding['id']} is approved as "
            f"{approval['kind']}, which rule {finding['rule']} does not name"
        )
    return None


def _describe_cleanup_problem(
    cleanup: object, files: Set[str], code_paths: Set[str]
) -> Optional[str]:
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
            return f"{where}.{key} is missing or has the wrong type"
    if not _is_number_or_none(cleanup.get("corrected")) or cleanup.get("corrected") is None:
        return where + ".corrected is missing or has the wrong type"
    if cleanup["corrected"] < 0:
        return where + ".corrected is negative"
    if not _is_text_list(cleanup["reviewed_in_full"]) or not _is_text_list(cleanup["remaining"]):
        return where + ".reviewed_in_full and .remaining must be lists of text"
    reviewed = set(cleanup["reviewed_in_full"])
    excluded = set()  # type: Set[str]
    for index, entry in enumerate(cleanup["excluded"]):
        if (
            not isinstance(entry, dict)
            or not _is_text(entry.get("path"))
            or not _is_text(entry.get("reason"))
        ):
            return f"{where}.excluded[{index}] must have path and reason"
        if not _is_text_or_none(entry.get("exception")) or not _is_text_or_none(entry.get("rule")):
            return (
                f"{where}.excluded[{index}].exception and .rule are missing or have the wrong type"
            )
        # A file stands outside the cleanup as generated, vendored or third-party output, or
        # under an approved exception. No other reason leaves a changed file unreviewed.
        if entry["reason"] not in EXCLUSION_REASONS and entry.get("exception") is None:
            return (
                f"{where}.excluded[{index}] must name generated, vendored or third_party as its "
                "reason, or an approved exception"
            )
        excluded.add(entry["path"])
    for path in sorted(code_paths):
        # Two different omissions, named separately: a reviewer who listed a file as reviewed in
        # full but left it out of `files` is told that, not that it was not reviewed.
        if path not in files:
            return f"{path} was changed but is not in the reviewed files"
        if path not in reviewed and path not in excluded:
            return f"{path} was changed but is not reviewed in full or excluded"
    return None


def describe_evidence_problem(
    block: object,
    version: str,
    rule_ids: Set[str],
    rule_exceptions: Dict[str, Tuple[str, ...]],
    code_paths: Set[str],
    approved: Dict[str, str],
) -> Optional[str]:
    """Return the first reason an evidence block does not support a coding-standards pass, or None.

    Args:
        block: The parsed evidence block from the pass section.
        version: The approved package's version, which standards_version must equal.
        rule_ids: The rule IDs of the approved package, which every cited rule must be one of.
        rule_exceptions: For each rule of the package, the kinds of approval its entry names.
        code_paths: The pull request's changed source files that still exist at the head.
        approved: The exception IDs approved at the base revision, each with the rule it covers.

    Returns:
        The message a record is rejected with, after the record's path; None when the block passes.
    """
    where = "coding standards evidence"
    if not isinstance(block, dict):
        return where + " is not a JSON object"
    for key in EVIDENCE_TEXT_KEYS:
        if not isinstance(block.get(key), str):
            return f"{where}: {key} is missing or has the wrong type"
    for key in EVIDENCE_LIST_KEYS:
        if not isinstance(block.get(key), list):
            return f"{where}: {key} is missing or has the wrong type"
    for key in EVIDENCE_TEXT_LIST_KEYS:
        if not _is_text_list(block[key]):
            return f"{where}: {key} must be a list of text"
    if block["standards_version"] != version:
        return where + ": standards version differs from the approved package"
    outcome = block["outcome"]
    if outcome not in EVIDENCE_OUTCOMES:
        return where + ": outcome is missing or has the wrong type"
    if block["disposition"] != PASS_DISPOSITION:
        return where + ": disposition is not a pass"
    if outcome == "not_applicable":
        if not _is_text(block.get("reason")):
            return where + ": not_applicable needs a reason"
    else:
        for key in ("languages", "manual_rules"):
            if block[key] == []:
                return f"{where}: {outcome} needs a non-empty {key}"
    for language in block["languages"]:
        if language not in EVIDENCE_LANGUAGES:
            return f"{where}: unknown language {language}"
    for rule_id in block["manual_rules"]:
        if rule_id not in rule_ids:
            return (
                f"{where}: manual_rules names {rule_id}, "
                "which is not a rule of the approved package"
            )
    checks = block["automated_checks"]
    for index, entry in enumerate(checks):
        at = f"{where}: automated_checks[{index}]"
        if (
            not isinstance(entry, dict)
            or not _is_text(entry.get("tool"))
            or not isinstance(entry.get("status"), str)
            or not isinstance(entry.get("result"), str)
            or not _is_text_list(entry.get("files"))
            or entry["status"] not in CHECK_STATUSES
        ):
            return at + " must name a tool, a status, a result and its files"
        # A passed check carries what it printed, a failed one its diagnostics, and a check
        # that did not run the reason (REV-005, REV-008).
        if not _is_text(entry["result"]):
            return "a check must carry its result"
        if entry["status"] in CHECK_RAN_STATUSES:
            # REV-005: a tool run carries its version, its command and its exit status.
            if not _is_text(entry.get("version")):
                return f"{at}.version is missing or has the wrong type"
            if not _is_text(entry.get("command")):
                return f"{at}.command is missing or has the wrong type"
            if not _is_number(entry.get("exit_status")):
                return f"{at}.exit_status is missing or has the wrong type"
            # A run that did not exit 0 did not pass.
            if entry["status"] == "passed" and entry["exit_status"] != 0:
                return "a check that passed exited with a status other than 0"
            if entry["files"] == []:
                return "a check that ran must list the files it covered"
        else:
            for key in CHECK_RUN_KEYS:
                if entry.get(key) is not None:
                    return f"{at}.{key} is not null for a check that did not run"
    if (outcome == "findings") != (block["findings"] != []):
        return "outcome does not match the findings"
    # A tool-reported violation of a mandatory rule is at least a finding (REV-006).
    failed = any(entry["status"] == "failed" for entry in checks)
    if outcome != "findings" and failed:
        return "a failed check must have its violations recorded as findings"
    findings = block["findings"]
    for index, finding in enumerate(findings):
        problem = _describe_finding_problem(finding, index, rule_ids, rule_exceptions)
        if problem is not None:
            return problem
    identifiers = [finding["id"] for finding in findings]
    if len(set(identifiers)) != len(identifiers):
        return "two findings share an id"
    files = set(block["files"])
    for index, finding in enumerate(findings):
        # A finding cites a file the record lists among the files it reviewed.
        if finding["path"] not in files:
            return (
                f"{where}: findings[{index}] cites {finding['path']}, "
                "which is not in the reviewed files"
            )
        problem = _describe_language_problem(finding["path"], block["languages"])
        if problem is not None:
            return problem
    missing = block["missing_verification"]
    for index, entry in enumerate(missing):
        if (
            not isinstance(entry, dict)
            or not _is_text(entry.get("check"))
            or not _is_text(entry.get("impact"))
            or not _is_text_or_none(entry.get("exception"))
            or not _is_text_or_none(entry.get("rule"))
        ):
            return f"{where}: missing_verification[{index}] must have check, impact and exception"
        if entry["exception"] is not None and entry["rule"] is None:
            return f"{where}: missing_verification[{index}] names an exception and no rule"
    # A check that did not run is recorded as missing verification, with its impact.
    recorded = {entry["check"] for entry in missing}
    for entry in checks:
        if entry["status"] not in CHECK_RAN_STATUSES and entry["tool"] not in recorded:
            return f"{entry['tool']} did not run and has no missing_verification entry"
    # Silence is no evidence: a record says which checks ran, or which did not and why.
    if outcome != "not_applicable" and checks == [] and missing == []:
        return f"{where}: {outcome} needs an automated check or a missing verification"
    problem = _describe_cleanup_problem(block.get("cleanup"), set(block["files"]), code_paths)
    if problem is not None:
        return problem
    cleanup = block["cleanup"]
    excluded = cleanup["excluded"]
    # A violation the cleanup found and corrected is a finding recorded as existing and fixed.
    corrected = [
        finding
        for finding in findings
        if finding["origin"] == "existing" and finding["disposition"] == "fixed"
    ]
    if cleanup["corrected"] < len(corrected):
        return (
            "cleanup.corrected is fewer than the existing violations the findings record as fixed"
        )
    # What remains is what the findings record as accepted, and nothing else.
    accepted = {finding["id"] for finding in findings if finding["disposition"] == "accepted"}
    if set(cleanup["remaining"]) != accepted:
        return "cleanup.remaining must name the findings recorded as accepted, and nothing else"
    for index, finding in enumerate(findings):
        # A violation the cleanup found is in a file the cleanup reviewed in full.
        if finding["origin"] == "existing" and finding["path"] not in cleanup["reviewed_in_full"]:
            return (
                f"{where}: findings[{index}] is existing and cites {finding['path']}, "
                "which is not reviewed in full"
            )
    if outcome in OUTCOMES_WITHOUT_REVIEWED_SOURCE and cleanup["reviewed_in_full"] != []:
        return f"{where}: {outcome} records files reviewed in full"
    for path in cleanup["reviewed_in_full"]:
        problem = _describe_language_problem(path, block["languages"])
        if problem is not None:
            return problem
    excused = [(entry["exception"], entry["rule"], "") for entry in findings]
    excused += [
        (entry.get("exception"), entry.get("rule"), " on an excluded file") for entry in excluded
    ]
    excused += [(entry["exception"], entry["rule"], " on a missing check") for entry in missing]
    for name in block["exceptions"] + [item[0] for item in excused if item[0] is not None]:
        if name not in approved:
            return f"exception {name} is not approved at the base revision"
    # An exception covers the one rule it names, so it excuses a finding, an excluded file or a
    # missing check only on that rule.
    for name, rule, place in excused:
        if name is not None and approved.get(name) != rule:
            return f"exception {name}{place} does not cover rule {rule}"
    return None


def _language_of(path: str) -> Optional[str]:
    """Return the covered language a path belongs to, or None when it belongs to none."""
    name = Path(path)
    if name.suffix.lower() == CMAKE_SUFFIX or name.name == CMAKE_LISTS:
        return "cpp"
    return SOURCE_LANGUAGES.get(name.suffix.lower())


def _describe_language_problem(path: object, languages: List[object]) -> Optional[str]:
    """Return the reason a reviewed or cited file's language is missing from languages, or None."""
    if not isinstance(path, str):
        return None
    language = _language_of(path)
    if language is not None and language not in languages:
        return f"coding standards evidence: {path} is {language}, which is not in languages"
    return None


def _run_git(repo: Path, *args: str) -> str:
    """Return git's output for the arguments, run in the repo; raise when git fails."""
    return subprocess.check_output(["git", *args], cwd=str(repo), stderr=subprocess.PIPE).decode(
        "utf-8"
    )


def _resolve_revision(repo: Path, value: str) -> str:
    """Return the full commit SHA a value names.

    Args:
        repo: The repository the commit belongs to.
        value: A full SHA-1 or SHA-256 commit hash.

    Returns:
        The commit the repository resolves it to.

    Raises:
        ValueError: When the value is not a full commit hash.
    """
    if re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", value) is None:
        raise ValueError("expected full commit SHA: " + value)
    return _run_git(repo, "rev-parse", "--verify", value + "^{commit}").strip()


def _list_git_paths(repo: Path, *args: str) -> Set[str]:
    """Return the NUL-separated paths git lists for the arguments, as a set."""
    return set(_run_git(repo, *args).rstrip("\0").split("\0")) - {""}


def _read_git_file(repo: Path, rev: str, path: str) -> str:
    """Return the text of a path as committed at a revision."""
    return _run_git(repo, "show", rev + ":" + path)


class TaskFolderKind(enum.Enum):
    """The folder under .planning that holds a task: a quick task or a phase."""

    QUICK = "quick"
    PHASES = "phases"


TASK_FOLDER_KINDS = tuple(kind.value for kind in TaskFolderKind)


def _find_task_folder(path: str) -> Optional[str]:
    """Return the task folder a path lies in, or None.

    A task folder is .planning/quick/<task> or .planning/phases/<phase folder>: the first three
    parts of the path, since a phase's review records sit directly in the phase folder.
    """
    parts = path.split("/")
    if len(parts) >= 4 and parts[0] == ".planning" and parts[1] in TASK_FOLDER_KINDS:
        return "/".join(parts[:3])
    return None


def _is_final_review(path: str) -> bool:
    """Report whether a path is a task's final review record.

    A final record is the task folder's REVIEW.md, or the file named after the task's
    own ID with -REVIEW.md; supporting records with other names do not count.
    """
    parts = path.split("/")
    if len(parts) != 4 or _find_task_folder(path) is None:
        return False
    _, kind, directory, name = parts
    if name == "REVIEW.md":
        return True
    # Match the task's native ID, not supporting *-REVIEW.md records.
    if kind == "quick":
        quick_id = re.match(r"([0-9]{6}-[0-9a-z]{3}|[0-9]+)(?:-|$)", directory)
        return quick_id is not None and name == quick_id[1] + "-REVIEW.md"
    phase_id = re.match(r"([0-9]+(?:\.[0-9]+)?)(?:-|$)", directory)
    if phase_id is None:
        return False
    major, dot, minor = phase_id[1].partition(".")
    return name in (phase_id[1] + "-REVIEW.md", major.zfill(2) + dot + minor + "-REVIEW.md")


def _parse_engine(value: str, field: str) -> str:
    """Return the engine of an "<engine>/<model>" value, in lower case.

    Args:
        value: The value, such as a review record's reviewer.
        field: Its name, for the message.

    Returns:
        The part before the slash.

    Raises:
        ValueError: When the value is not of that form.
    """
    parts = [part.strip() for part in value.split("/")]
    if len(parts) != 2 or not all(part != "" for part in parts):
        raise ValueError(field + " must be <engine>/<model>")
    return parts[0].lower()


def _read_base_reviewers(repo: Path, rev: str) -> Set[str]:
    """Return the reviewer engines the base revision's GSD config allows, in lower case.

    Args:
        repo: The repository the revision belongs to.
        rev: The revision whose .planning/config.json is read; a record's independence
            is never granted by the revision under review.

    Returns:
        The default_reviewers engines, stripped; empty when the file or the key is
        absent.

    Raises:
        ValueError: When the file is not valid JSON, holds a duplicate key, or does not
            list default_reviewers as non-empty strings.
    """
    # Independence is granted by the trusted base config, never by the head under review.
    proc = subprocess.run(
        ["git", "show", rev + ":.planning/config.json"], cwd=str(repo), capture_output=True
    )
    if proc.returncode != 0:
        return set()
    try:
        config = json.loads(proc.stdout.decode("utf-8"), object_pairs_hook=_reject_duplicate_keys)
        listed = config["review"]["default_reviewers"]
    except ValueError:
        # Includes duplicate JSON keys: a malformed base config must not authorize.
        raise ValueError("malformed base reviewer configuration")
    except KeyError:
        return set()
    except TypeError:
        raise ValueError("malformed base reviewer configuration")
    # Validate the whole list: one malformed member authorizes nothing.
    if not isinstance(listed, list) or any(
        not isinstance(x, str) or x.strip() == "" for x in listed
    ):
        raise ValueError("malformed base reviewer configuration")
    return {x.strip().lower() for x in listed}


def _read_approved_exceptions(repo: Path, rev: str) -> Dict[str, str]:
    """Return the standards exceptions approved at a revision, each with the rule it covers.

    Args:
        repo: The repository the revision belongs to.
        rev: The revision whose standards-exceptions.json is read; the head under
            review never grants its own exceptions.

    Returns:
        Each exception's ID with the rule it names; empty when the file is absent, malformed or
        holds no list, and without an entry whose ID or rule is not text.
    """
    # Exceptions are granted by the base revision, never by the head under review; a
    # file that is absent or malformed there approves nothing.
    proc = subprocess.run(
        ["git", "show", rev + ":" + STANDARDS_EXCEPTIONS.as_posix()],
        cwd=str(repo),
        capture_output=True,
    )
    if proc.returncode != 0:
        return {}
    try:
        entries = json.loads(proc.stdout.decode("utf-8"))["exceptions"]
    except (ValueError, KeyError, TypeError):
        return {}
    if not isinstance(entries, list):
        return {}
    return {
        entry["id"]: entry["rule"]
        for entry in entries
        if isinstance(entry, dict) and _is_text(entry.get("id")) and _is_text(entry.get("rule"))
    }


def _is_source_path(path: str) -> bool:
    """Report whether a path is a source or build file of a covered language, outside .planning/."""
    return _language_of(path) is not None and not path.startswith(PLANNING_PREFIX)


class _EvidenceContext(NamedTuple):
    """What every review-record check shares, built once by the evidence check.

    Fields:
        repo: The repository the revisions belong to.
        base: The resolved target commit.
        head: The resolved head commit.
        policy: The approved policy commit.
        allowed: The reviewer engines the base configuration allows.
        reviews: The changed paths that are final review records.
        standards_version: The approved standards package's version.
        rule_ids: The approved package's rule IDs, which every rule a record cites must be one of.
        rule_exceptions: For each rule of the package, the kinds of approval its entry names.
        approved: The exception IDs approved at the base, each with the rule it covers.
        code_paths: The changed source files that still exist at the head.
    """

    repo: Path
    base: str
    head: str
    policy: str
    allowed: Set[str]
    reviews: Set[str]
    standards_version: str
    rule_ids: Set[str]
    rule_exceptions: Dict[str, Tuple[str, ...]]
    approved: Dict[str, str]
    code_paths: Set[str]


class ReasoningEffort(enum.Enum):
    """A reasoning effort a review record's reasoning_effort names."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    XHIGH = "xhigh"


REASONING_EFFORTS = tuple(effort.value for effort in ReasoningEffort)


class UnapprovedStatus(enum.Enum):
    """The status of a review record whose gate did not approve."""

    BLOCKED = "blocked"
    ISSUES_FOUND = "issues_found"


UNAPPROVED_STATUSES = tuple(status.value for status in UnapprovedStatus)


def _validate_review_record(
    context: _EvidenceContext, record: str, meta: Dict[str, str], body: str
) -> None:
    """Check one final review record; raise the first reason it does not support a pass.

    Args:
        context: What every record shares; check_gsd_evidence builds it.
        record: The record's path, for the messages.
        meta: The record's front matter.
        body: The record's text after the front matter.

    Raises:
        ValueError: When the record's reviewers, gate, bindings, evidence or reviewed
            revision fails a check.
    """
    reviewer = _parse_engine(meta.get("reviewer", ""), record + ": reviewer")
    implementer = _parse_engine(meta.get("implementer", ""), record + ": implementer")
    if reviewer not in context.allowed:
        raise ValueError(record + ": reviewer engine not in base review.default_reviewers")
    if reviewer == implementer:
        raise ValueError(record + ": reviewer engine equals implementer engine")
    if meta.get("gate_verdict") != "APPROVED" or meta.get("status") in UNAPPROVED_STATUSES:
        raise ValueError(record + ": review gate not approved")
    if meta.get("reviewed_base") != context.base or meta.get("policy_revision") != context.policy:
        raise ValueError(record + ": stale base or policy")
    if meta.get("reasoning_effort") not in REASONING_EFFORTS:
        raise ValueError(record + ": missing/invalid reasoning effort")
    for field in (
        "architecture_memory",
        "architecture_review",
        "consistency_review",
        "invocation_evidence",
        "coding_standards",
    ):
        if meta.get(field, "").strip() == "":
            raise ValueError(record + ": missing " + field + " evidence reference")
    if body.strip() == "":
        raise ValueError(record + ": empty review body")
    if not has_markdown_section(body, CODING_STANDARDS_PASS_HEADING):
        raise ValueError(record + ": missing coding standards pass section")
    block = find_standards_evidence(body, CODING_STANDARDS_PASS_HEADING)
    if block is None:
        raise ValueError(record + ": missing coding standards evidence block")
    try:
        evidence = json.loads(block, object_pairs_hook=_reject_duplicate_keys)
    except ValueError:
        raise ValueError(record + ": coding standards evidence is not valid JSON")
    problem = describe_evidence_problem(
        evidence,
        context.standards_version,
        context.rule_ids,
        context.rule_exceptions,
        context.code_paths,
        context.approved,
    )
    if problem is not None:
        raise ValueError(record + ": " + problem)
    reviewed = _resolve_revision(context.repo, meta.get("reviewed_revision", ""))
    if (
        subprocess.call(
            ["git", "merge-base", "--is-ancestor", reviewed, context.head],
            cwd=str(context.repo),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        != 0
    ):
        raise ValueError(record + ": reviewed revision not an ancestor of head")
    after = _list_git_paths(
        context.repo, "diff", "--no-renames", "--name-only", "-z", reviewed, context.head
    )
    if len(after - context.reviews) > 0:
        raise ValueError(record + ": reviewed content changed after approval")


def check_gsd_evidence(repo: Path, base: str, head: str, policy: str) -> int:
    """Check committed PR evidence from Git objects, without executing candidate code.

    Args:
        repo: The repository the revisions belong to.
        base: The pull request's full target commit SHA.
        head: The pull request's full head commit SHA.
        policy: The full approved GeniusDevAgent policy commit SHA.

    Returns:
        0 when every changed task's review records pass; 1 otherwise, with the first
        reason on stderr.
    """
    try:
        base, head = _resolve_revision(repo, base), _resolve_revision(repo, head)
        allowed = _read_base_reviewers(repo, base)
        if re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", policy) is None:
            raise ValueError("expected full approved policy SHA")
        changed = _list_git_paths(
            repo, "diff", "--no-renames", "--name-only", "-z", base + "..." + head
        )
        if len(changed) == 0:
            raise ValueError("empty PR diff")
        dirs = {_find_task_folder(p) for p in changed if _find_task_folder(p) is not None}
        reviews = {p for p in changed if _is_final_review(p)}
        if len(dirs) == 0 or len(reviews) == 0:
            raise ValueError("no committed GSD task review evidence in PR")
        standards_version = read_approved_standards_version()
        rule_ids, rule_exceptions = read_package_rules()
        approved = _read_approved_exceptions(repo, base)
        # Files the cleanup cross-check covers: changed source that still exists at the head.
        existing = _list_git_paths(
            repo,
            "diff",
            "--no-renames",
            "--name-only",
            "--diff-filter=d",
            "-z",
            base + "..." + head,
        )
        code_paths = {p for p in existing if _is_source_path(p)}
        context = _EvidenceContext(
            repo,
            base,
            head,
            policy,
            allowed,
            reviews,
            standards_version,
            rule_ids,
            rule_exceptions,
            approved,
            code_paths,
        )
        for directory in sorted(dirs):
            tracked = _list_git_paths(
                repo, "ls-tree", "-r", "--name-only", "-z", head, "--", directory
            )
            plan = {p for p in tracked if p.endswith("-PLAN.md") or p.endswith("/PLAN.md")}
            summary = {p for p in tracked if p.endswith("-SUMMARY.md") or p.endswith("/SUMMARY.md")}
            candidates = sorted(p for p in reviews & tracked if _find_task_folder(p) == directory)
            if len(plan) == 0 or len(summary) == 0 or len(candidates) == 0:
                raise ValueError(directory + ": missing PLAN, SUMMARY or changed REVIEW")
            if not all(_read_git_file(repo, head, p).strip() != "" for p in plan | summary):
                raise ValueError(directory + ": empty PLAN or SUMMARY")
            for record in candidates:
                raw = _read_git_file(repo, head, record)
                meta, body = parse_frontmatter(raw)
                _validate_review_record(context, record, meta, body)
        print(
            "gsd evidence: committed review records present and revision-bound; "
            "semantic/independent review still required"
        )
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"gsd evidence: {exc}", file=sys.stderr)
        return 1


def main(argv: Optional[List[str]] = None) -> int:
    """Run one command of the tool and return its exit code.

    Args:
        argv: The arguments; sys.argv[1:] when None.

    Returns:
        The command's exit code, or 2 when no command matches.
    """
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
            cmd.add_argument(
                "--latest", action="store_true", help="also fail when behind this clone"
            )
    gsd = sub.add_parser("gsd", help="configure native GSD project skill registrations")
    gsd.add_argument("action", choices=("configure", "check", "evidence"))
    gsd.add_argument("repo", nargs="?", default=".")
    gsd.add_argument(
        "--migrate",
        action="store_true",
        help="also undo forced settings from the old configure (deep depth, executor review "
        "skills)",
    )
    gsd.add_argument(
        "--review-depth",
        choices=GSD_REVIEW_DEPTHS,
        help="set workflow.code_review_depth explicitly (configure only; overrides --migrate)",
    )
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
            if not all(
                value is not None and value != "" for value in (args.base, args.head, args.policy)
            ):
                parser.error("gsd evidence requires --base, --head and --policy")
            return check_gsd_evidence(repo, args.base, args.head, args.policy)
        return configure_gsd(repo, args.action == "check", args.migrate, args.review_depth)
    if args.command == "check":
        errors = check(ROOT)
        for error in errors:
            print(error, file=sys.stderr)
        return 1 if len(errors) > 0 else 0
    if args.command == "standards":
        return run_standards_tool(args.tool_command, args.tool_args)
    if args.command == "rules":
        repo = Path(args.repo).resolve()
        if not repo.is_dir():
            print(f"not a folder: {repo}", file=sys.stderr)
            return 1
        if repo == Path.home().resolve():
            print(f"refusing to put rules in the home folder: {repo}", file=sys.stderr)
            return 1
        if args.rules_command == "add":
            sections = [s.strip() for s in args.sections.split(",") if s.strip() != ""]
            return add_rules(ROOT, repo, sections)
        if args.rules_command == "update":
            return update_rules(ROOT, repo)
        return check_rules(ROOT, repo, args.latest)
    if args.command == "install":
        return install(ROOT, Path.home(), args.gsm, os.environ, args.force)
    if args.command == "uninstall":
        return uninstall(Path.home())
    if args.command == "update":
        return update(ROOT, Path.home(), os.environ)
    return 2


if __name__ == "__main__":
    sys.exit(main())
