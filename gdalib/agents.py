import json
import re
from pathlib import Path
from typing import Callable, Dict, Mapping, NamedTuple, Optional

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


def codex_home_rel(home: Path, env: Mapping[str, str]) -> Optional[str]:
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


AGENT_HOSTS = (
    _AgentHost(".claude/agents", ".md", _agent_verbatim),
    _AgentHost(".copilot/agents", ".agent.md", _agent_copilot),
    _AgentHost(None, ".toml", _agent_codex),
)
