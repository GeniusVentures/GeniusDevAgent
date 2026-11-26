# Tool paths

What `npm run generate` writes under the home folder, and why.

## Folders each tool reads for skills

Source: `docs/research/agent-hosts-packaging-2026-11-26.md`.

| Tool | Reads (user level) |
|---|---|
| Claude Code | `~/.claude/skills` only. Whether it reads `~/.agents/skills` is UNVERIFIED, so we assume it does not. |
| Codex | `~/.agents/skills` only |
| Cursor | `~/.agents/skills`, `~/.cursor/skills`, `~/.claude/skills`, `~/.codex/skills` |
| Copilot | `~/.copilot/skills`, `~/.agents/skills` (`~/.claude/skills` not listed) |

## What we write

`rulesync generate` supports per-target features (`rulesync docs guide/configuration`, "Per-Target Features"), so `rulesync.jsonc` uses the object form of `targets`:

- Skills go to `~/.claude/skills` (target `claudecode`) and `~/.agents/skills` (target `codexcli`). Nothing is written to `~/.cursor`, `~/.copilot/skills` or `~/.codex/skills`.
- Coverage: Claude reads `.claude`; Codex and Copilot read `.agents`; Cursor reads both.
- Cursor is not a target. It gets skills from `~/.claude/skills` and `~/.agents/skills`, and agents from `~/.claude/agents`. Whether Cursor IDE de-duplicates a skill it finds in both skill folders is unverified until the real-tool check.
- Agents are written to `.claude/agents/*.md`, `.codex/agents/*.toml` and `.copilot/agents/*.agent.md`. Writing `.cursor/agents` too would list each agent twice, since Cursor reads `~/.claude/agents`.
- Cursor CLI and Cloud Agents do not read home-folder agents; they need agents committed to a project `.cursor/agents/`.
- `generate:gsm` reads the same `rulesync.jsonc`, so `history-export` lands in the same two skill folders only.

## A skill of the user's with the same name as ours

rulesync has no overwrite guard. If `~/.claude/skills/architecture-review/SKILL.md` already exists, `generate` replaces it with ours, with no warning or backup. Other files in that skill folder, and skills with other names, are left alone. Pinned in `tests/generate.test.mjs`. Rename your own skill if it clashes with a shared one. `delete` stays `false`, so we never sweep skills we did not write.

## Not yet verified in the real tools

The real check (2026-11-26) generated into a fake home, but Claude Code could not log in under a fake config, and Codex and Copilot were not installed. Unverified:

- Cursor reads `~/.claude/agents`.
- Copilot reads `~/.agents/skills` and `~/.copilot/agents`.
- Claude Code lists the generated skills.
