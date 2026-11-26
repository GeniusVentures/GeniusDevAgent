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

- Skills go to `~/.claude/skills` (target `claudecode`) and `~/.agents/skills` (target `codexcli`). Nothing is written to `~/.cursor/skills` or `~/.copilot/skills`.
- Coverage: Claude reads `.claude`; Codex and Copilot read `.agents`; Cursor reads both.
- Cursor lists each skill twice if it does not de-duplicate by name, because it reads `.claude/skills` and `.agents/skills`. The only fix would drop Claude or Codex, so we accept it. Not verified in Cursor.
- Agents are written per tool: `.claude/agents/*.md`, `.codex/agents/*.toml`, `.copilot/agents/*.agent.md`, `.cursor/agents/*.md`. Cursor also reads `~/.claude/agents`, so it may list an agent twice. Not verified.
- `generate:gsm` reads the same `rulesync.jsonc`, so `history-export` lands in the same two skill folders only.

## A skill of the user's with the same name as ours

rulesync has no overwrite guard. If `~/.claude/skills/architecture-review/SKILL.md` already exists, `generate` replaces it with ours, with no warning or backup. Other files in that skill folder, and skills with other names, are left alone. Pinned in `tests/generate.test.mjs`. Rename your own skill if it clashes with a shared one. `delete` stays `false`, so we never sweep skills we did not write.
