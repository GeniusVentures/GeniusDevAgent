import json
import sys
from pathlib import Path
from typing import AbstractSet, Dict, List, Mapping, Optional, Tuple

from .agents import AGENT_HOSTS, codex_home_rel
from .common import atomic_write, head_commit, run_git, to_lf, sha256_hex
from .sources import agent_files, parse_frontmatter, skill_dirs

STATE = Path(".gda/state.json")
SKILL_TARGETS = (Path(".claude/skills"), Path(".agents/skills"))
# Folders that are never removed, even when empty.
KEEP_DIRS = (
    Path(".claude/skills"), Path(".agents/skills"), Path(".claude/agents"),
    Path(".codex/agents"), Path(".copilot/agents"),
)


def desired_files(root: Path, home: Path, gsm: bool, env: Mapping[str, str]) -> Dict[Path, bytes]:
    files = {}  # type: Dict[Path, bytes]
    codex_rel = codex_home_rel(home, env)
    if codex_rel is None:
        print("warning: CODEX_HOME is outside the home folder; Codex agents not installed", file=sys.stderr)
    codex_folder = None if codex_rel is None else codex_rel + "/agents"
    for agent in agent_files(root):
        source = to_lf(agent.read_bytes())
        meta, body = parse_frontmatter(source.decode("utf-8"))
        name = meta.get("name", "")
        if not name or Path(name).name != name or name in (".", ".."):
            print("warning: skipping agent with unusable name: {}".format(agent), file=sys.stderr)
            continue
        for host in AGENT_HOSTS:
            folder = host.folder if host.folder is not None else codex_folder
            if folder is None:
                continue
            files[home / folder / (name + host.suffix)] = host.render(source, meta, body)
    for skill in skill_dirs(root, gsm):
        for src in sorted(p for p in skill.rglob("*") if p.is_file()):
            rel = src.relative_to(skill)
            data = to_lf(src.read_bytes())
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


def _save_state(home: Path, state: Dict[str, object]) -> None:
    path = home / STATE
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write(path, (json.dumps(state, indent=2, sort_keys=True) + "\n").encode("utf-8"), "state-")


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
    if not force and sha256_hex(path.read_bytes()) != digest:
        return "edited"
    path.unlink()
    print("removed: {}".format(path))
    _prune(home, path.parent, codex_homes)
    return "removed"


def _remove_stale(home: Path, tracked: Dict[str, str], counts: Dict[str, int],
                  homes: Tuple[Optional[str], ...], edited: str,
                  skip: AbstractSet[str] = frozenset(), force: bool = False) -> None:
    # Drops entries from the passed dict as it goes, because install saves
    # that dict as the state in a finally block.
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
    digest = sha256_hex(data)
    if path.exists():
        current = sha256_hex(path.read_bytes())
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
    codex_rel = codex_home_rel(home, env)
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
        state = {"clone": str(root), "gsm": gsm, "commit": head_commit(root), "files": new}  # type: Dict[str, object]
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
    old_commit = head_commit(root)
    code, out = run_git(["pull", "--ff-only"], root)
    if code != 0:
        print("git pull failed: {}".format(out), file=sys.stderr)
        return 1
    print("commit: {} -> {}".format(old_commit, head_commit(root)))
    return install(root, home, bool(state.get("gsm")), env)
