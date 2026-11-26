# GeniusDevAgent

Private repo of shared engineering skills, agents and rules for the GNUS team. It is a rulesync source with two uses:

- Developers clone it and run one command. Skills and agents land in their home folder, in the folders Claude Code, Codex, Copilot and Cursor read. Rules are never written at user level.
- Project repos pull the shared rules (`.rulesync/rules/`) through a rulesync remote `source`.

What lives here:

- `.rulesync/skills/` and `.rulesync/subagents/`: the shared skills and agents.
- `.rulesync/rules/`: `core.md` for every repo, `cpp.md` for C++ repos.
- `.rulesync-gsm/skills/`: opt-in GSM skills (`history-export`).
- `templates/project/rulesync.jsonc`: the file a project repo copies to adopt the rules.
- `docs/tool-paths.md`: which folder each tool reads. `docs/rules-differences.md`: how existing repo rules differ from `core.md`.

rulesync is pinned to an exact version in `package.json`. Do not float it.

## Install

Needs Node 24.15.0 or newer (`engines` in `package.json`) and git.

```
git clone https://github.com/GeniusVentures/GeniusDevAgent.git
cd GeniusDevAgent
npm ci
npm run generate
```

To also install the opt-in GSM skills, run `npm run generate:gsm` instead of `npm run generate`. It does everything `generate` does, plus the skills in `.rulesync-gsm/`.

## Update

```
npm run update
```

This runs `git pull --ff-only && npm ci && rulesync generate`. `main` only moves through PRs with green CI, so it is safe to pull.

If you opted into GSM, plain `update` leaves `history-export` at its old version. Run:

```
npm run update && npm run generate:gsm
```

To leave GSM, delete the skill folder by hand (see "Removing a retired skill"). `delete` is `false`, so going back to plain `generate` does not remove it.

## What lands where

Full detail and the reasons are in [docs/tool-paths.md](docs/tool-paths.md). In short:

| Output | Folder |
|---|---|
| Skills for Claude Code | `~/.claude/skills` |
| Skills for Codex, Copilot (and Cursor) | `~/.agents/skills` |
| Agents for Claude Code (and Cursor) | `~/.claude/agents/*.md` |
| Agents for Codex | `~/.codex/agents/*.toml` |
| Agents for Copilot | `~/.copilot/agents/*.agent.md` |

Cursor is not a generate target and nothing is written for it. It reads skills from `~/.claude/skills` and `~/.agents/skills`, and agents from `~/.claude/agents`. Cursor CLI and Cloud Agents do not read home-folder agents; they need agents committed to a project's `.cursor/agents/`.

### Not yet verified in the real tools

The real check could not log in to Claude Code under a fake config, and Codex and Copilot were not installed. So these are unverified:

- Cursor reads `~/.claude/agents`.
- Copilot reads `~/.agents/skills` and `~/.copilot/agents`.
- Claude Code lists the generated skills.

No `CLAUDE.md`, `AGENTS.md` or `copilot-instructions.md` is written under your home folder.

### Name clashes overwrite your own skills and agents

rulesync has no overwrite guard. If you already have a skill or agent with the same name as one of ours in one of these folders, `generate` replaces it with ours. There is no warning and no backup:

- `~/.claude/skills`, `~/.agents/skills`
- `~/.claude/agents`, `~/.codex/agents`, `~/.copilot/agents`

Other files in your folders, and items with other names, are left alone. Names we use today:

- Skills: `architecture-review`, `gnus-standup`, `history-export` (opt-in).
- Agents: none yet. The list will grow, so check `.rulesync/subagents/` before you run `generate`.

Rename your own item if it clashes. The behaviour is pinned in `tests/generate.test.mjs`.

## Removing a retired skill

`delete` is `false`, so generate never removes anything. When a release note names a retired skill, delete it by hand, once per tool folder:

```
rm -rf ~/.claude/skills/<name> ~/.agents/skills/<name>
```

For a retired agent:

```
rm ~/.claude/agents/<name>.md ~/.codex/agents/<name>.toml ~/.copilot/agents/<name>.agent.md
```

On Windows PowerShell, use `Remove-Item -Recurse -Force "$HOME\.claude\skills\<name>", "$HOME\.agents\skills\<name>"`.

## Adopting the shared rules in a project repo

Run these in the project repo. It needs Node 24.15.0 or newer.

1. Copy `templates/project/rulesync.jsonc` to the repo root. It pulls `core`, plus `cpp` for C++ repos; edit the `rules` list to match.
2. Import the repo's existing rules text. `rulesync import` reads only the file of the target you pass:
   - A repo with a hand-written `AGENTS.md`: `npx rulesync import --targets codexcli --features rules`. It writes `.rulesync/rules/overview.md`.
   - A repo with only `CLAUDE.md`: `npx rulesync import --targets claudecode --features rules`. It writes `.rulesync/rules/CLAUDE.md`.
3. Rename whichever file was written so the project's own text comes before the shared rules, for example `mv .rulesync/rules/overview.md .rulesync/rules/00-project.md` (or `mv .rulesync/rules/CLAUDE.md .rulesync/rules/00-project.md`).

   `generate` overwrites `CLAUDE.md`, `AGENTS.md` and `.github/copilot-instructions.md`. Text that exists only in a file you did not import is lost, so run `git diff` and check it before you commit.
4. Fetch and generate:

   ```
   npx rulesync install && npx rulesync generate
   ```

   The template uses the `git` transport with an HTTPS URL, so rulesync fetches the private repo with your existing git credentials. Verified 2026-11-26 with the git transport and Git Credential Manager; no token was needed. If git cannot reach the private repo, run `gh auth setup-git` and try again. Do not set `GITHUB_TOKEN` for your whole PowerShell session.
5. Add `.rulesync/**/.curated/` to the project's `.gitignore`. Commit `rulesync.lock` and the generated files.

After adoption, `AGENTS.md` and `CLAUDE.md` are generated. Never hand-edit them or anything else generated. Edit `.rulesync/rules/00-project.md` for the project's own text, then run `npx rulesync generate`. To pull new shared rules, run `npx rulesync install --update` then `npx rulesync generate`, and commit the result. Plain `install` keeps the locked SHA.

## Adding a skill or agent

Add a skill as `.rulesync/skills/<name>/SKILL.md`. The frontmatter needs `name` (the same as the folder) and `description`. Say in the description when to use it.

Add an agent as `.rulesync/subagents/<name>.md`. The frontmatter needs `name` and `description`. Put the model and tools in a `claudecode:` section:

```
---
name: reviewer
description: Reviews a change for correctness and design.
claudecode:
  model: opus
  tools: ["Read", "Grep", "Glob"]
---
```

Never put `tools` or `model` at the top level; rulesync drops them.

Skills must not reimplement GSM logic, and nothing in the repo may hold credentials, telemetry or exports. An opt-in GSM skill goes in `.rulesync-gsm/skills/`, not `.rulesync/skills/`.

Then run `npm test`. Tests generate into a temp home and never touch yours. Never hand-edit generated files under your home folder; change the source and run `npm run generate`.
