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
from typing import Callable, Dict, List, Mapping, NamedTuple, Optional, Set, Tuple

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


class _AgentHost(NamedTuple):
    folder: Optional[str]  # None: the CODEX_HOME agents folder
    suffix: str
    render: Callable[[bytes, Dict[str, str], str], bytes]


def _agent_verbatim(source: bytes, meta: Dict[str, str], body: str) -> bytes:
    return source


def _agent_copilot(source: bytes, meta: Dict[str, str], body: str) -> bytes:
    return render_copilot_agent(meta, body).encode("utf-8")


def _agent_codex(source: bytes, meta: Dict[str, str], body: str) -> bytes:
    return render_codex_agent(meta, body).encode("utf-8")


_AGENT_HOSTS = (
    _AgentHost(".claude/agents", ".md", _agent_verbatim),
    _AgentHost(".copilot/agents", ".agent.md", _agent_copilot),
    _AgentHost(None, ".toml", _agent_codex),
)


def desired_files(root: Path, home: Path, gsm: bool, env: Mapping[str, str]) -> Dict[Path, bytes]:
    files = {}  # type: Dict[Path, bytes]
    codex_rel = _codex_home_rel(home, env)
    if codex_rel is None:
        print("warning: CODEX_HOME is outside the home folder; Codex agents not installed", file=sys.stderr)
    codex_folder = None if codex_rel is None else codex_rel + "/agents"
    for agent in agent_files(root):
        source = _lf(agent.read_bytes())
        meta, body = parse_frontmatter(source.decode("utf-8"))
        name = meta.get("name", "")
        if not name or Path(name).name != name or name in (".", ".."):
            print("warning: skipping agent with unusable name: {}".format(agent), file=sys.stderr)
            continue
        for host in _AGENT_HOSTS:
            folder = host.folder if host.folder is not None else codex_folder
            if folder is None:
                continue
            files[home / folder / (name + host.suffix)] = host.render(source, meta, body)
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
        if Path(rel).is_absolute() or rel.startswith("/") or ".." in parts or ":" in rel:
            print("warning: ignoring unsafe state entry: {}".format(rel), file=sys.stderr)
            continue
        files[rel] = digest
    return files


def _atomic_write(path: Path, data: bytes, prefix: str, keep_mode: bool = False) -> None:
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=prefix, suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        if keep_mode and path.exists():
            shutil.copymode(str(path), tmp)
        os.replace(tmp, str(path))
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def _save_state(home: Path, state: Dict[str, object]) -> None:
    path = home / STATE
    path.parent.mkdir(parents=True, exist_ok=True)
    _atomic_write(path, (json.dumps(state, indent=2, sort_keys=True) + "\n").encode("utf-8"), "state-")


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


def _remove_stale(home: Path, tracked: Dict[str, str], counts: Dict[str, int],
                  homes: Tuple[Optional[str], ...], edited: str,
                  skip: Set[str] = frozenset(), force: bool = False) -> None:
    for rel, digest in sorted(tracked.items()):
        if rel in skip:
            continue
        try:
            result = _remove_if_ours(home, rel, digest, homes, force)
        except OSError as exc:
            print("skipped (error): {}: {}".format(home / rel, exc))
            counts["skipped"] += 1
            continue
        tracked.pop(rel, None)
        if result == "edited":
            print(edited.format(home / rel))
            counts["skipped"] += 1
        elif result == "removed":
            counts["removed"] += 1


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
        _remove_stale(home, new, counts, homes, "kept (edited, no longer ours): {}", desired_rel, force)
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
    counts = {"removed": 0, "skipped": 0}
    _remove_stale(home, old, counts, homes, "skipped (edited): {}")
    state = home / STATE
    if state.is_file():
        state.unlink()
        _prune(home, state.parent, homes)
    print("uninstall: {} removed, {} skipped".format(counts["removed"], counts["skipped"]))
    return 1 if counts["skipped"] else 0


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
    _atomic_write(path.resolve(), data, ".gda-", keep_mode=True)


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


def _cmd_gsd(parser: argparse.ArgumentParser, args: argparse.Namespace) -> int:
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


def _cmd_check(args: argparse.Namespace) -> int:
    errors = check(ROOT)
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


def _cmd_rules(args: argparse.Namespace) -> int:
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


def _cmd_install(args: argparse.Namespace) -> int:
    return install(ROOT, Path.home(), args.gsm, os.environ, args.force)


def _cmd_uninstall(args: argparse.Namespace) -> int:
    return uninstall(Path.home())


def _cmd_update(args: argparse.Namespace) -> int:
    return update(ROOT, Path.home(), os.environ)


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
    inst = sub.add_parser("install", help="copy skills into your home")
    inst.add_argument("--gsm", action="store_true", help="include the GSM skills")
    inst.add_argument("--force", action="store_true", help="overwrite files we did not write")
    sub.add_parser("uninstall", help="remove what install wrote")
    sub.add_parser("update", help="git pull, then install")
    args = parser.parse_args(argv)
    if args.command == "gsd":
        return _cmd_gsd(parser, args)
    if args.command == "check":
        return _cmd_check(args)
    if args.command == "rules":
        return _cmd_rules(args)
    if args.command == "install":
        return _cmd_install(args)
    if args.command == "uninstall":
        return _cmd_uninstall(args)
    return _cmd_update(args)


if __name__ == "__main__":
    sys.exit(main())
