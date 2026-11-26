# Cross-agent skills/subagents/rules installers, 2026-11-26

Goal: one existing package that takes one source repo (private GeniusVentures/GeniusDevAgent: SKILL.md folders, Claude-style subagents, shared rules) and installs/generates for Claude Code, Cursor, Codex CLI, GitHub Copilot (VS Code + CLI). Nothing was installed. Facts below come from official READMEs/docs and GitHub/npm APIs read on 2026-11-26. Anything not in those is marked UNVERIFIED.

## Summary table

| | rulesync | ruler | vercel-labs/skills | openskills |
|---|---|---|---|---|
| Skills | yes, all 4 targets | yes (experimental) | yes (only thing it does) | yes (only thing it does) |
| Subagents | yes, all 4 | experimental, off by default (`--subagents`) | no | no |
| Rules | yes | yes (core feature) | no | no (writes a skills table into AGENTS.md) |
| Commands | yes except Codex project, Copilot global, Copilot CLI | not documented | no | no |
| MCP | yes (not installable from remote sources) | yes | no | no |
| Remote GitHub source, private | yes: `sources` in rulesync.jsonc + `rulesync install`; uses GITHUB_TOKEN/GH_TOKEN, or git transport with SSH/credential helper | no (local `.ruler/` or global config dir only) | yes: git credentials, then `gh repo clone`, then SSH; any git URL | yes: `git@github.com:org/repo.git`; auth method undocumented |
| User-level install | yes (`generate --global`), with gaps (below) | own config in `~/.config/ruler` only; not documented as writing `~/.claude` etc. (UNVERIFIED) | yes, `-g` | `--global` writes `~/.claude/skills` only |
| Update | `rulesync install --update` then `generate`; lockfile `rulesync.lock` | edit source, `ruler apply` (no update command) | `npx skills check` / `update` | `npx openskills update` |
| Latest | 43.16.0, 2026-11-26 | 0.3.46, 2026-10-22 | 1.9.0, 2026-11-16 | 1.5.0, 2026-01-17 |
| Stars / last push | 1,655 / 2026-11-26 | 3,001 / 2026-11-22 | 41,014 / 2026-11-17 | 10,838 / 2026-01-18 |
| License | MIT | MIT | MIT | Apache-2.0 |
| Windows | npm works; x64 .exe binary; no Homebrew; no explicit support statement | not mentioned | not mentioned | not mentioned (needs Node 20.6+, Git) |
| Clobbers CLAUDE.md/AGENTS.md | root file treated as generated output; merge with hand-written content not documented | `.bak` backups by default; "manual edits to Ruler-managed files will be overwritten" | n/a (no rule files) | writes only between `<!-- SKILLS_TABLE_START/END -->`; content outside markers UNVERIFIED |

## 1. rulesync (dyoshikawa/rulesync)

Source: https://github.com/dyoshikawa/rulesync, README and docs/ folder (raw URLs under https://raw.githubusercontent.com/dyoshikawa/rulesync/main/).

Support matrix (docs/reference/supported-tools.md). P = project, G = global:

| Target | Rules | Skills | Subagents | Commands | MCP |
|---|---|---|---|---|---|
| Claude Code (`claudecode`) | P,G | P,G | P,G | P,G | P,G |
| Cursor (`cursor`) | P only | P,G | P,G | P,G | P,G |
| Codex CLI (`codexcli`) | P,G | P,G | P,G | G only | P,G |
| GitHub Copilot (`copilot`, VS Code) | P,G | P,G | P,G | P only | P only |
| GitHub Copilot CLI (`copilotcli`) | P,G | P,G | P,G | none | P,G |

- Remote source (docs/guide/declarative-sources.md): `sources` array in `rulesync.jsonc`, e.g. `{ "source": "acme/ai-standards", "rules": ["*"], "skills": ["*"], "subagents": ["*"] }`. Then `rulesync install && rulesync generate`. If only `source` is given, only skills are fetched; rules, commands and subagents must be selected explicitly. MCP, hooks and permissions cannot come from `sources`. Fetched commands/subagents keep only canonical frontmatter; tool-specific sections are dropped with a warning.
- Private repos: GitHub transport uses `GITHUB_TOKEN`/`GH_TOKEN` or `--token`; doc example `GITHUB_TOKEN=$(gh auth token) npx rulesync install`. Git transport uses local git credentials (SSH keys, credential helpers). So existing gh/git auth works, via env var or git transport.
- Global (docs/guide/global-mode.md): run `rulesync generate` from a global dir (e.g. `~/.aiglobal`) with `"global": true` or pass `--global`; writes under the home dir (examples `~/.claude/CLAUDE.md`, `~/.claude/skills/`, `~/.codex/AGENTS.md`, `~/.agents/skills/`). Unsupported target/feature combos are skipped with a warning. Default `delete: false` leaves other installers' skills alone. UNVERIFIED: whether `rulesync install` (remote sources) runs in global mode; the docs do not say. Likely workaround is to install in a project-style checkout and generate with `--global`, but that is untested. Exact paths for `~/.cursor` and `~/.copilot` are not listed in the docs I read (UNVERIFIED).
- Update (docs/reference/cli-commands.md): `rulesync install --update` re-resolves refs; plain `install` reuses the commit pinned in `rulesync.lock` (commit the lockfile). `--outdated` reports stale sources; `--frozen` for CI. `rulesync update` self-updates only the single-binary install; for npm use `npm i -g rulesync@latest` (or npx).
- Version/activity: npm 43.16.0, GitHub release v43.16.0 published 2026-11-26T11:59Z; last push same day; 1,655 stars; MIT (npm entry for 43.16.0 license not directly read; GitHub says MIT).
- Windows: docs/getting-started/installation.md says Homebrew unsupported, use npm or `rulesync-windows-x64.exe`; cli-commands.md has Windows path-safety rules (reserved names, backslashes) and a note that the executable bit may not carry over. No explicit "Windows supported" statement, but it is clearly handled.
- AGENTS.md/CLAUDE.md: docs do not state merge vs overwrite for root rules. They describe generated root files as owned output ("each target regenerates the file per its own semantics"; last target wins on shared `AGENTS.md`; Codex folds non-root rules into `AGENTS.md`). Treat hand-written content in a generated CLAUDE.md/AGENTS.md as at risk. Mitigation: keep project-specific content as a rulesync rule file too, or use `import` first. `--check` and `--dry-run` exist to preview.
- Other: `rulesync convert`, `import`, `gitignore`, `--delete`, programmatic API.

## 2. ruler (intellectronica/ruler)

Source: https://github.com/intellectronica/ruler README.

- Handles rules (concatenated `.ruler/*.md` into CLAUDE.md for Claude, AGENTS.md for Cursor/Codex/Copilot), MCP (`ruler.toml`), skills (experimental, from `.ruler/skills/`), subagents (experimental, off by default, from `.ruler/agents/`; Codex gets TOML). Output paths per README: skills `.claude/skills`, `.cursor/skills`, `.agents/skills`, `.github/skills`; agents `.claude/agents`, `.cursor/agents`, `.codex/agents`, `.github/agents`. Commands not covered.
- Remote source: not described. Source must be local `.ruler/` or global config dir.
- Global: `ruler init --global`, config in `$XDG_CONFIG_HOME/ruler` (default `~/.config/ruler`), used when no local `.ruler/` exists. Whether `apply` then writes `~/.claude`, `~/.codex` etc. is not stated (UNVERIFIED).
- Update: no update command; edit source and `ruler apply`; `ruler revert` undoes.
- Version: npm `@intellectronica/ruler` 0.3.46, GitHub release 2026-10-22; 3,001 stars; last push 2026-11-22; MIT.
- Windows: not mentioned.
- Clobbering: `.bak` backups of non-generated files by default (`--no-backup` to disable); source-marker comments; gitignore block preserved outside markers; subagent ownership tracked in `.ruler-managed.json` so user-made native files are kept; README says regenerated files lose manual edits.

## 3. vercel-labs/skills (`npx skills`)

Source: https://github.com/vercel-labs/skills README, docs/commands.md, docs/agents.md (raw.githubusercontent.com/vercel-labs/skills/main/...).

- Skills only. Subagents/rules not mentioned in docs. Requires Node 22.20+.
- Paths (docs/agents.md): Claude Code `.claude/skills/` and `~/.claude/skills/`; Cursor project `.agents/skills/`, global `~/.cursor/skills/`; Codex project `.agents/skills/`, global `~/.agents/skills/`; GitHub Copilot project `.agents/skills/`, global `~/.copilot/skills/`. README lists "75 more" agents.
- Private repos (docs/commands.md): "uses the authentication already configured for the repository URL": SSH URLs, git credential helper, for GitHub shorthand falls back to `gh repo clone` then SSH. Supports tags/commits (`owner/repo@v1.2.3`), any git URL, GitLab, Azure, archives. Best private-repo story of the four, and uses existing gh/git auth with no token env var.
- Global: `-g`. Project default. `-a claude-code -a codex ...` or `'*'`; `-y` non-interactive. Symlink (default recommended) or `--copy`.
- Update: `npx skills check`, `npx skills update`; lock file `skills-lock.json` (computedHash per skill, commit-recorded for git sources).
- Version: 1.9.0, released 2026-11-16; 41,014 stars; last push 2026-11-17; MIT.
- Windows: not mentioned. Symlink mode on Windows needs privileges or Developer Mode (my inference, UNVERIFIED); `--copy` avoids it.
- No AGENTS.md/CLAUDE.md writing (apart from the experimental npm-bundled-instructions sync). Does not touch rule files.

## 4. openskills (numman-ali/openskills)

Source: https://github.com/numman-ali/openskills README.

- Skills only (SKILL.md), emits an `<available_skills>` block into AGENTS.md via `openskills sync` between `<!-- SKILLS_TABLE_START/END -->`. Meant for agents that read AGENTS.md; a different model from native skill dirs (Claude/Cursor/Codex/Copilot native skill loading is not used). Targets listed: Claude Code, Cursor, Windsurf, Aider, Codex, anything reading AGENTS.md. Copilot not named.
- Sources: GitHub shorthand, local paths, private git via `git@github.com:org/repo.git`; auth not documented.
- Global: `--global` installs to `~/.claude/skills`; `--universal` uses `.agent/skills`.
- Update: `npx openskills update [names]`. Latest 1.5.0, 2026-01-17 (about 10 months old); 10,838 stars; last push 2026-01-18; Apache-2.0 (GitHub API reports NOASSERTION, npm says Apache-2.0).
- Windows: not mentioned. Effectively superseded by vercel-labs/skills for this purpose; stale.

## 5. Other tools found (not evaluated in depth, from GitHub API + search snippets)

| Tool | Notes | Stars | Last push | License |
|---|---|---|---|---|
| yelmuratoff/agent_sync (Exuno) | single source `.ai/src/` to 13 tools incl. subagents; overwrites generated dirs | 19 | 2026-11-24 | GPL-3.0 |
| agentsync (Rust crate, x0c/agentsync) | symlink-based from `.agents/` | not read | not read | not read |
| yiftahb/agsync | repo-native skills + MCP for Claude/Codex/Cursor; no subagents mentioned | 11 | 2026-09-27 | MIT |
| dhvcc/code-agnostic | home-dir hub `~/.config/code-agnostic/` for MCP, skills, rules, agents | 3 | 2026-08-14 | GPL-3.0 |

None is a credible alternative: tiny adoption, and GPL for two. (No deeper verification of their READMEs was done.)

## Fit for GeniusDevAgent

Only rulesync covers all three content types (skills, subagents, rules) for all four targets, pulls from a private GitHub repo, supports user-level output, and has a lockfile update flow. The vercel skills CLI is the best skills-only option and has the cleanest private-repo auth.

Gaps with rulesync for our case:
1. Source repo must be in rulesync layout (`rules/`, `skills/`, `subagents/`, `commands/`), or have `.rulesync/` content. Our Claude-style subagent frontmatter may need adapting; tool-specific frontmatter is dropped on fetch (warning). UNVERIFIED how Codex TOML conversion works.
2. Rules into an existing CLAUDE.md/AGENTS.md: documented as generated output, not merged. Hand-written project content needs to be kept as a rulesync rule or protected with `--check`/`--dry-run`.
3. Global: Cursor rules not supported globally; Copilot VS Code MCP/commands project-only; Codex commands global-only. Whether `install` from a remote source works with `--global` is not documented (UNVERIFIED) and needs a quick local test.
4. Private auth: needs `GITHUB_TOKEN=$(gh auth token)` or git transport (SSH/credential helper) set in config. Windows support is implied by docs, not stated.
5. Update is two steps (`rulesync install --update && rulesync generate`), wrap in one script.
6. Version churn is very fast (major 43); pin the version.
