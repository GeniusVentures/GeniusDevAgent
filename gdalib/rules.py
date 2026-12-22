import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .common import RULE_SECTIONS, head_commit, newline_of, sha256_hex, write_text, write_bytes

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
        ",".join(s for s in RULE_SECTIONS if s in sections), commit, sha256_hex(body.encode("utf-8")))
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


def _read_text(path: Path) -> Optional[str]:
    if not path.is_file():
        return None
    return path.read_bytes().decode("utf-8")


def _warn_size(path: Path) -> None:
    if path.is_file() and path.stat().st_size > CODEX_LIMIT:
        print("warning: {} is over 32 KiB; Codex stops reading project docs at that size".format(path),
              file=sys.stderr)


def _claude_with_import(existing: Optional[str]) -> Optional[str]:
    if existing is None:
        return IMPORT_LINE + "\n"
    if any(line.strip().lstrip("\ufeff") == IMPORT_LINE for line in existing.split("\n")):
        return None
    newline = newline_of(existing.encode("utf-8"))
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
        newline = newline_of(text.encode("utf-8"))
        block = render_block(root, sections, head_commit(root), newline)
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
        write_text(agents, text + block + newline)
        if claude_text is not None:
            write_text(claude, claude_text)
    except OSError as exc:
        print("rules add: {}".format(exc), file=sys.stderr)
        try:
            if original is None:
                agents.unlink()
            else:
                write_bytes(agents, original)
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
        block = render_block(root, sections, head_commit(root), newline_of(text.encode("utf-8")))
    except (OSError, ValueError) as exc:
        print("rules update: {}".format(exc), file=sys.stderr)
        return 1
    try:
        write_text(agents, text[:start] + block + text[end:])
    except OSError as exc:
        print("rules update: {}".format(exc), file=sys.stderr)
        return 1
    print("rules update: {} at commit {}".format(attrs["sections"], head_commit(root)))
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
    if sha256_hex(_inner(text, (start, end)).encode("utf-8")) != attrs["sha256"]:
        print("rules check: block was edited by hand; run rules update", file=sys.stderr)
        return 1
    if latest and attrs["commit"] != head_commit(root):
        print("rules check: block is at {}, clone is at {}; run rules update".format(
            attrs["commit"], head_commit(root)), file=sys.stderr)
        return 1
    print("rules check: ok")
    return 0
