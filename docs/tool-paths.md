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
- Every file is written with LF line endings and recorded in `~/.gda/state.json`.

## A skill of the user's with the same name as ours

Install writes only paths it recorded in the state file. If `~/.claude/skills/architecture-review/SKILL.md` already exists and is not ours, install skips that skill folder, reports the path and exits 1. `--force` overwrites it. A file we wrote that the user later edited is left alone by install, update and uninstall, and reported. Rename your own skill if it clashes with a shared one.

## What the GSD runtime gives us

`gda.py gsd configure` and `gda.py gsd evidence` depend on facts of the GSD toolkit (get-shit-done). GeniusDevAgent controls none of them, and a GSD release may change any of them. Each was read in version 1.42.3. Check the table again before you rely on it with another version.

| What GeniusDevAgent depends on | Where GSD holds it | What GeniusDevAgent does with it |
|---|---|---|
| The keys of a project's `.planning/config.json`: `agent_skills`, `review.default_reviewers`, `review.models.<cli>` and `workflow.code_review_depth` | `bin/lib/config-schema.cjs` | `gsd configure` rewrites `agent_skills` for the GSD agents and fills the other three only when missing or invalid. `gsd evidence` reads `review.default_reviewers` from the base revision. |
| The names of its agents: planner, plan checker, executor, verifier and code reviewer | Its agent files, `~/.claude/agents/gsd-<agent>.md`, one per agent | `agent_skills` is keyed by them. A renamed agent leaves a registration that nothing reads. |
| The `global:` skill prefix | `bin/lib/init.cjs` (`buildAgentSkillsBlock`) and `bin/lib/runtime-homes.cjs` | Under the Claude runtime it resolves to `~/.claude/skills/<name>/SKILL.md`, a folder GeniusDevAgent writes. Under another runtime it resolves to that runtime's own skills folder, where GeniusDevAgent writes nothing. |
| The folder of a quick task and the name of a final review record: `.planning/quick/<six digits>-<three characters>-<slug>/` and `<id>-REVIEW.md`; for a phase `.planning/phases/<NN-slug>/<NN>-REVIEW.md` | Its workflows, under `workflows/` | `gsd evidence` reads the record there and treats every other `*-REVIEW.md` as a supporting record. |

## Not yet verified in the real tools

Unit tests cover the files we write, not what the tools do with them. Unverified:

- Claude Code lists the installed skills.
- Cursor reads `~/.claude/agents` and shows each skill once.
- Copilot reads `~/.agents/skills` and `~/.copilot/agents`.
- Codex CLI lists the installed skills and agents.
- The Codex TOML exact-text path on Python 3.9 and 3.10. Only CI exercises it.
