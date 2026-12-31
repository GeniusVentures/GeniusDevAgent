# Tool paths

What `python gda.py install` writes under the home folder, and why.

## Folders each tool reads for skills

Source: `docs/research/agent-hosts-packaging-2026-11-26.md`.

| Tool | Reads (user level) |
|---|---|
| Claude Code | `~/.claude/skills` only. Whether it reads `~/.agents/skills` is UNVERIFIED, so we assume it does not. |
| Codex | `~/.agents/skills` only |
| Cursor | `~/.agents/skills`, `~/.cursor/skills`, `~/.claude/skills`, `~/.codex/skills` |
| Copilot | `~/.copilot/skills`, `~/.agents/skills` (`~/.claude/skills` not listed) |

## What we write

- Skills go to `~/.claude/skills` and `~/.agents/skills`. Nothing is written to `~/.cursor`, `~/.copilot/skills` or `~/.codex/skills`.
- Coverage: Claude reads `.claude`; Codex and Copilot read `.agents`; Cursor reads both.
- Cursor is not a target. It gets skills from `~/.claude/skills` and `~/.agents/skills`, and agents from `~/.claude/agents`. Whether Cursor IDE shows a skill once when it finds it in both skill folders is unverified.
- Agents are written to `~/.claude/agents/<name>.md`, `~/.codex/agents/<name>.toml` and `~/.copilot/agents/<name>.agent.md`. Writing `.cursor/agents` too would list each agent twice, since Cursor reads `~/.claude/agents`.
- The Codex folder follows `CODEX_HOME` when it is inside the home folder. When it is outside, Codex agents are skipped with a warning.
- Cursor CLI and Cloud Agents do not read home-folder agents; they need agents committed to a project `.cursor/agents/`.
- `--gsm` adds `gsm/skills/` (`history-export`) to the same two skill folders only.
- The `coding-standards-review` skill folder also receives `standards_tool.py` and, under `standards/`, the eight standards documents and `manifest.json`, in both skill folders, so the skill loads the standards from a local path and no consuming project needs a checkout of this repository. The `standards/sources/` snapshots are not installed: they serve the `upstream` comparison and the full package check (`standards_tool.py check --full`), both of which run from a checkout of this repository.
- Every file is written with LF line endings and recorded in `~/.gda/state.json`.

## A skill of the user's with the same name as ours

Install writes only paths it recorded in the state file. If `~/.claude/skills/architecture-review/SKILL.md` already exists and is not ours, install skips that skill folder, reports the path and exits 1. `--force` overwrites it. A file we wrote that the user later edited is left alone by install, update and uninstall, and reported. Rename your own skill if it clashes with a shared one.

## Not yet verified in the real tools

Unit tests cover the files we write, not what the tools do with them. Unverified:

- Claude Code lists the installed skills.
- Cursor reads `~/.claude/agents` and shows each skill once.
- Copilot reads `~/.agents/skills` and `~/.copilot/agents`.
- Codex CLI lists the installed skills and agents.
- The Codex TOML exact-text path on Python 3.9 and 3.10. Only CI exercises it.
