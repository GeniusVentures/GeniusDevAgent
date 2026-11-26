# Distributing shared skills, agents, personas and rules from one private GitHub repo

Date: 2026-11-26. Sources are official docs fetched on that date. Anything not confirmed on a fetched page is marked UNVERIFIED. Nothing was installed or changed.

Note: OpenAI moved the Codex docs. developers.openai.com/codex/* now 308-redirects to learn.chatgpt.com/docs/*.

## Summary table

| Host | Agent Skills paths | Plugin / marketplace manifest | Agents format | Private repo OK |
|---|---|---|---|---|
| Claude Code | user `~/.claude/skills/`, project `.claude/skills/`, plugin `skills/` | `.claude-plugin/marketplace.json` (name, owner, plugins[]); optional `.claude-plugin/plugin.json` (name only required) | `.md` + YAML (name, description) in `agents/`, `.claude/agents/`, `~/.claude/agents/` | Yes, via the user's git credentials (SSH or credential helper) |
| Codex CLI/IDE | user `~/.agents/skills`, repo `.agents/skills` (cwd up to root), admin `/etc/codex/skills` | `.agents/plugins/marketplace.json`; also reads `.claude-plugin/marketplace.json`; `plugin.json` at plugin root or `.codex-plugin/plugin.json` | `.toml` in `~/.codex/agents/` or `.codex/agents/` (name, description, developer_instructions) | Admin import: yes. CLI `marketplace add`: UNVERIFIED |
| Cursor | `.agents/skills`, `.cursor/skills`, `~/.agents/skills`, `~/.cursor/skills`; also `.claude/skills`, `.codex/skills` and the `~/` equivalents | `.cursor-plugin/marketplace.json` (name, owner, plugins[]), `.cursor-plugin/plugin.json` (name only) | `.md` + YAML in `.cursor/agents/`, `~/.cursor/agents/`; also reads `.claude/agents/`, `~/.claude/agents/` | Team marketplace (Teams/Enterprise) import from repo; yes |
| GitHub Copilot | project `.github/skills`, `.claude/skills`, `.agents/skills`; user `~/.copilot/skills`, `~/.agents/skills` | `marketplace.json` checked at root, `.plugin/`, `.github/plugin/`, `.claude-plugin/`; plugin.json at `.claude-plugin/` also read | `*.agent.md` in `.github/agents/`, `~/.copilot/agents/` | Yes, with GitHub sign-in; CLI retries with the signed-in token |
| ChatGPT | Upload only (Skills > Create > Upload from your computer) | Admin import of GitHub marketplace (Codex/Claude format) | None for skills; Custom GPTs or Projects as fallback | Admin import supports private repos |

Cross-host installer: `npx skills` (vercel-labs/skills). Details at the end.

## 1. Claude Code

1. Skills. Follows the Agent Skills open standard with extensions.
   - Paths: personal `~/.claude/skills/<name>/SKILL.md`, project `.claude/skills/<name>/SKILL.md`, nested `<subdir>/.claude/skills/`, plugin `<plugin>/skills/<name>/SKILL.md`. Enterprise via managed settings dir.
   - No field is strictly required; `description` is recommended; `name` defaults to the folder name.
   - Reading `.agents/skills`: UNVERIFIED (not listed on the page; page text was truncated at 100k chars).
   - Source: https://code.claude.com/docs/en/skills.md
2. Plugin and marketplace.
   - Marketplace file: `.claude-plugin/marketplace.json` at repo root. Required: `name`, `owner` (object with `name`), `plugins` array. Each entry needs `name` and `source`. Source types: relative path (`./plugins/x`), `github`, `git-subdir`, `url`, `archive`, `npm`, `command`.
   - Plugin manifest: `.claude-plugin/plugin.json` is optional; `name` is the only required field. Without it, components load from the standard layout (`skills/`, `agents/`, `commands/`, `hooks/hooks.json`, `.mcp.json`).
   - Keep entry `name` equal to manifest `name`.
   - Sources: https://code.claude.com/docs/en/plugin-marketplaces, https://code.claude.com/docs/en/plugins/manifest-reference
   - Private repo: works. Claude Code runs `git` non-interactively with the machine's credentials. It has no token of its own and `marketplace.json` has no token field.
     - GitHub `owner/repo` probes SSH first, then falls back to HTTPS. `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1` forces HTTPS.
     - HTTPS needs a stored credential; `gh auth login` then `gh auth setup-git` works.
     - `GITHUB_TOKEN` alone does not authenticate background updates; it must reach git through a credential helper.
     - Team/Enterprise alternative: sync the repo via Organization settings > Plugins & skills (uses the org's GitHub connection, repo must be private or internal).
     - Source: https://code.claude.com/docs/en/plugins/host-marketplace.md
3. Agents. Markdown with YAML frontmatter. Required: `name`, `description`. Optional: `tools`, `model`, `permissionMode`, `skills`, `mcpServers`, `hooks`, and others. Paths: `.claude/agents/`, `~/.claude/agents/`, plugin `agents/` (namespaced `<plugin>:<name>`). Plugin agents ignore `hooks`, `mcpServers`, `permissionMode`. Source: https://code.claude.com/docs/en/sub-agents.md
4. Always-on rules.
   - `CLAUDE.md` (`./CLAUDE.md`, `./.claude/CLAUDE.md`, `~/.claude/CLAUDE.md`), plus `.claude/rules/*.md` (supports `paths` scoping) and `~/.claude/rules/`.
   - `AGENTS.md` is read directly when no `CLAUDE.md` exists (v2.1.277+). If a `CLAUDE.md` exists, only it is read, so import with `@AGENTS.md`.
   - A `CLAUDE.md` at a plugin root is NOT loaded; `claude plugin validate` warns. A plugin cannot ship always-on rules; put them in a skill, or distribute a rules file separately.
   - Source: https://code.claude.com/docs/en/memory.md and https://code.claude.com/docs/en/plugins/manifest-reference
5. Install and update.
   - `claude plugin marketplace add OWNER/REPO` (or `/plugin marketplace add OWNER/REPO`; pin with `#ref`).
   - `claude plugin install NAME@MARKETPLACE` (default scope user; project scope writes `.claude/settings.json`).
   - Update: `claude plugin marketplace update NAME`, `claude plugin update NAME@MARKETPLACE`, or enable auto-update per marketplace in `/plugin` (off by default).
   - A new version reaches users only when `version` changes. Omit `version` to track commits.
   - Source: https://code.claude.com/docs/en/plugins/host-marketplace.md

## 2. OpenAI Codex CLI / IDE

1. Skills. Folder with `SKILL.md`; `name` and `description` required. Optional `agents/openai.yaml`, `scripts/`, `references/`, `assets/`.
   - Paths: repo `$CWD/.agents/skills` up to `$REPO_ROOT/.agents/skills`; user `$HOME/.agents/skills`; admin `/etc/codex/skills`; system bundled. Symlinked skill folders supported.
   - The page does NOT list `~/.codex/skills`.
   - Installer: `$skill-installer <name>` (bundled), can pull from other repos; private auth not described.
   - Source: https://learn.chatgpt.com/docs/build-skills (was developers.openai.com/codex/skills)
2. Plugins.
   - Marketplace file locations: repo `$REPO_ROOT/.agents/plugins/marketplace.json`, personal `~/.agents/plugins/marketplace.json`, legacy-compatible `$REPO_ROOT/.claude-plugin/marketplace.json`.
   - Schema: top-level `name`, `plugins[]`; each entry needs `name`, `source`, `policy` (`installation`, `authentication`), `category`. Sources: `local` (`path` starting `./`), `url`, `git-subdir` (url, path, ref), `npm`.
   - Manifest: portable `plugin.json` at plugin root (examples use `$schema`, `name`, `version`, `description`), fallback `.codex-plugin/plugin.json`. Full required-field list UNVERIFIED (lives on the submission page, not fetched).
   - CLI: `codex plugin marketplace add owner/repo [--ref main] [--sparse PATH]`, also `list`, `upgrade [name]`, `remove <name>`. Then install in `/plugins` (CLI) or the Plugins directory (desktop app).
   - Source: https://developers.openai.com/plugins/build/plugins
   - Enterprise/ChatGPT workspace import from GitHub: admin only, GitHub only. Reads `.agents/plugins/marketplace.json`, `.claude-plugin/marketplace.json`, or a standalone `.claude-plugin/plugin.json`. Public and private repos supported, using the importing admin's GitHub connection. Syncs daily or "Sync now".
   - Source: https://learn.chatgpt.com/docs/enterprise/plugin-management
   - Private repo for the local CLI `marketplace add`: UNVERIFIED. The page lists SSH Git URLs as a source form but documents no auth.
3. Custom agents. Standalone TOML, one file per agent. Required: `name`, `description`, `developer_instructions`. Paths: `~/.codex/agents/` (personal), `.codex/agents/` (project). Source: https://learn.chatgpt.com/docs/agent-configuration/subagents
   - Whether plugins can ship agents: UNVERIFIED.
4. Rules. `AGENTS.md`. Global: `~/.codex/AGENTS.override.md` else `~/.codex/AGENTS.md` (`CODEX_HOME` overrides). Project: root to cwd, per directory `AGENTS.override.md`, `AGENTS.md`, then `project_doc_fallback_filenames`; at most one file per directory; combined cap `project_doc_max_bytes` (32 KiB default). Source: https://learn.chatgpt.com/docs/agent-configuration/agents-md
5. Install/update: `codex plugin marketplace add OWNER/REPO`, then install via `/plugins`; update `codex plugin marketplace upgrade [name]`. Skills: `$skill-installer`.

## 3. Cursor

1. Skills. `SKILL.md` with `name` and `description` required. Optional `paths`, `disable-model-invocation`, `icon`, `color`, `metadata`. Paths: project `.agents/skills/`, `.cursor/skills/`; user `~/.agents/skills/`, `~/.cursor/skills/`. Also loads `.claude/skills/`, `.codex/skills/`, `~/.claude/skills/`, `~/.codex/skills/` for compatibility. Recursive scan. Source: https://cursor.com/docs/skills
   - Individual import from GitHub is not supported; package as a plugin.
2. Plugins.
   - `.cursor-plugin/plugin.json` requires only `name` (kebab-case). `.cursor-plugin/marketplace.json` requires `name`, `owner.name`, `plugins[]`; entries need `name` and `source`; 10 MB cap.
   - Components by directory: `skills/`, `rules/`, `agents/`, `commands/`, `hooks/hooks.json`, `mcp.json`.
   - Also an "Agent Plugin" format: root `plugin.json` with `$schema`, supports only skills and MCP servers.
   - Reading `.claude-plugin/`: UNVERIFIED (not mentioned). Cursor expands `${CLAUDE_PLUGIN_ROOT}` in MCP configs only.
   - Install: Dashboard > Plugins & MCPs > Team Marketplaces > Add Marketplace > Import from Repo (GitHub, GitLab, Bitbucket, Azure DevOps). Teams plan allows one imported team marketplace, Enterprise unlimited. Per plugin: Default Off, Default On, or Required. Also "From GitHub Repository" in Customize for repos with `.cursor-plugin/marketplace.json`.
   - Private: team marketplace import connects the provider. For GitHub, "Serve marketplace from Cursor" lets members use it without repo access. Auto Refresh (GitHub only) needs the Cursor GitHub App, runs at most every 10 min; otherwise manual Refresh.
   - Sources: https://cursor.com/docs/plugins, https://cursor.com/docs/reference/plugins
3. Subagents. Markdown with YAML; all fields optional (`name`, `description`, `model`, `readonly`, `is_background`). Project `.cursor/agents/`, `.claude/agents/`; user `~/.cursor/agents/`, `~/.claude/agents/`. CLI and Cloud Agents do not read home-folder agents; commit them to `.cursor/agents/`. Source: https://cursor.com/docs/subagents
4. Rules. `.cursor/rules/*.mdc` (frontmatter `description`, `globs`, `alwaysApply`; plain `.md` there is ignored). `AGENTS.md` at root or subfolders. User rules (UI only), Team rules (dashboard, Teams/Enterprise). No direct GitHub rule import; ship via plugin `rules/`. Source: https://cursor.com/docs/rules
5. Install/update: UI only (no CLI found). Team marketplace Auto Refresh or manual Refresh. Running Cloud Agents keep old versions.

## 4. GitHub Copilot (VS Code, CLI, coding agent)

1. Skills.
   - Project: `.github/skills`, `.claude/skills`, `.agents/skills`. Personal: `~/.copilot/skills`, `~/.agents/skills`. `~/.claude/skills` is not listed.
   - Surfaces: Copilot CLI, Copilot cloud agent and code review on GitHub.com, agent mode in VS Code, Visual Studio, JetBrains (support varies by version), GitHub Copilot app. Cloud sessions pick up personal skills only from `.copilot/skills` in a dotfiles repo.
   - Source: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills
2. Plugins.
   - Copilot CLI plugin reference: marketplace manifest checked in order `marketplace.json`, `.plugin/marketplace.json`, `.github/plugin/marketplace.json`, `.claude-plugin/marketplace.json` (so it DOES read the Claude path). Plugin manifest checked: `.plugin/plugin.json`, `plugin.json`, `.github/plugin/plugin.json`, `.claude-plugin/plugin.json`. Agent Plugins `plugin.json` needs `$schema` + `name`; legacy needs `name` only. `marketplace.json` needs `name`, `owner`, `plugins`; entry needs `name`, `source`. GitHub recommends `.github/plugin/`.
   - Legacy plugin layout: `agents/` (`.agent.md`), `skills/`, `hooks.json`, `.mcp.json`, `lsp.json`.
   - Sources: https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference, https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-marketplace
   - Install: `copilot plugin marketplace add OWNER/REPO`, `copilot plugin install NAME@MARKETPLACE` (or `/plugin ...` in session). Direct forms: `OWNER/REPO`, `OWNER/REPO:PATH`, Git URL, local path. Update: `copilot plugin update NAME`. Source: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-finding-installing
   - VS Code: agent plugins (experimental setting `chat.plugins.marketplaces`; Configure Marketplaces, or "Chat: Install Plugin from Source"). VS Code "supports existing Copilot, Claude, and legacy OpenPlugin formats", but does not name the `.claude-plugin` files. Update via "Chat: Update Plugins". Source: https://code.visualstudio.com/docs/copilot/customization/agent-plugins
   - Copilot coding agent (cloud) plugin support: UNVERIFIED.
   - Private repos: users need read access and must be signed in to GitHub; on HTTPS failure the CLI retries once with the signed-in token, else run `/login`. VS Code private-repo auth: UNVERIFIED.
3. Custom agents. `*.agent.md` (CLI also accepts `.md`). Frontmatter `name`, `description`, `tools`, `model`; full required list UNVERIFIED. Paths: `.github/agents/` (project), `~/.copilot/agents/` (CLI user). Subfolders get a `--` prefix in the ID. VS Code user-level path: UNVERIFIED. `.claude/agents` in VS Code: UNVERIFIED (not mentioned). Sources: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli, https://code.visualstudio.com/docs/copilot/customization/custom-agents
4. Rules.
   - CLI: `~/.copilot/copilot-instructions.md`, `~/.copilot/instructions/*.instructions.md`, `.github/copilot-instructions.md`, `.github/instructions/*.instructions.md` (with `applyTo`), `AGENTS.md`, `CLAUDE.md` (and `.claude/CLAUDE.md`), `GEMINI.md`, plus `COPILOT_CUSTOM_INSTRUCTIONS_DIRS`. Source: https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions
   - VS Code: `.github/copilot-instructions.md` or `AGENTS.md` (Copilot harness), `CLAUDE.md` (Claude harness). User-level path not documented on the page. Source: https://code.visualstudio.com/docs/copilot/customization/custom-instructions
5. Install/update: see item 2.

## 5. ChatGPT (web/desktop)

- Skills in ChatGPT exist for Business, Enterprise, Healthcare and Edu, subject to workspace settings. Create: Skills > Create > Upload from your computer. Uploads are scanned and can be marked "Needs Review" or "Blocked". Share from Plugins > Plugin Directory > Skills > Share; admins control enabling, uploading, sharing and publishing. Source: https://help.openai.com/articles/20001066
- Whether the upload must be a zip: the help page does not say. The API docs describe a zip with one top-level folder and exactly one SKILL.md, max 50 MB (API, not confirmed for the ChatGPT UI). Source (search result): https://developers.openai.com/api/docs/guides/tools-skills.md. A 25 MB figure from a community page is UNVERIFIED.
- No GitHub import for skills in the help page. Workaround: download the repo as a zip and upload (third-party claim, UNVERIFIED).
- Plugins: workspace admin can import a GitHub marketplace (see Codex section), including private repos.
- Plus/Pro personal accounts: skill availability UNVERIFIED (help page says Business, Enterprise, Healthcare, Edu only).
- Fallback for personas and rules: Custom GPT instructions or Project instructions. Not researched in detail; UNVERIFIED here.
- Community reports of uploaded skills visible but "not available in this session" exist (anecdotal): https://community.openai.com/t/all-installed-chatgpt-skills-are-visible-but-not-available-in-this-session-across-two-workspaces/1380757

## 6. Cross-host installer: `npx skills` (vercel-labs/skills, skills.sh)

- Repo: https://github.com/vercel-labs/skills. Requires Node 22.20+. Docs: https://skills.sh/docs/cli, https://raw.githubusercontent.com/vercel-labs/skills/HEAD/README.md
- Install: `npx skills add OWNER/REPO [-a claude-code codex cursor github-copilot | -a '*'] [-s skillname] [-g] [--copy] [-y]`. `--all` installs all skills to all agents. `-l` lists skills without installing.
- Other commands: `find`, `list`, `check`, `update [skills...]`, `remove`, `init`. `skills-lock.json` v2 records a computed hash and git commit per skill.
- Update: `npx skills update` (`-g` global, `-p` project). `skills check` exits 1 when updates exist (CI gate).
- Supports OpenCode, Claude Code, Codex, Cursor and about 75 others, with agent auto-detection.
- Paths used (docs/agents.md, https://raw.githubusercontent.com/vercel-labs/skills/HEAD/docs/agents.md):

| Agent | Project | Global |
|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Codex | `.agents/skills/` | `~/.agents/skills/` |
| Cursor | `.agents/skills/` | `~/.cursor/skills/` |
| GitHub Copilot | `.agents/skills/` | `~/.copilot/skills/` |

- Default mode symlinks each agent to one canonical copy; `--copy` for independent copies.
- Private repos: yes, same command. Uses existing auth: git credential helper, then `gh repo clone`, then SSH. SSH URLs work. `GITHUB_TOKEN`/`GH_TOKEN` are optional, used for GitHub API lookups such as update checks. Source: https://raw.githubusercontent.com/vercel-labs/skills/HEAD/docs/commands.md
- Limits: skills only. Docs do not say it installs agents, rules or plugins. ChatGPT is not an install target (upload only). Telemetry on by default; opt out with `DISABLE_TELEMETRY=1`.
- Other tools named in search results (openskills, antfu/skills-cli) were not evaluated: UNVERIFIED.

## Practical shape for one private repo

- Keep skills as `skills/<name>/SKILL.md` (Agent Skills standard). All five hosts accept this folder shape.
- Ship `.claude-plugin/marketplace.json` plus `.claude-plugin/plugin.json`. Documented as read by: Claude Code (native), Copilot CLI, and Codex workspace import. Add a thin `.cursor-plugin/marketplace.json` for Cursor.
- Agents need per-host files: Claude `.md`, Codex `.toml`, Copilot `.agent.md`, Cursor `.md` (Cursor also reads `.claude/agents`). Keep one source and generate the others.
- Rules: one `AGENTS.md` covers Codex, Cursor, Copilot and Claude Code (Claude only when no `CLAUDE.md` exists; otherwise add `@AGENTS.md` to `CLAUDE.md`). Plugins cannot carry always-on rules for Claude Code.
- Quick multi-host path today: `npx skills add OWNER/REPO -a '*' -g -y`, with git or `gh` already authenticated.
