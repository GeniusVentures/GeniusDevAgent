# GeniusDevAgent design

Date: 2026-11-26 (rev 2: built on rulesync). Moves to `docs/superpowers/specs/` in the new repo when it is created.
Inputs: `GeniusSkills-multi-provider-technical-spec.md` (the brief), `agent-hosts-packaging-2026-11-26.md` (host
research), `cross-agent-tools-2026-11-26.md` (tool comparison), `rulesync-spike-2026-11-26.md` (spike on this PC).

## Intent

One private GeniusVentures repo, `GeniusDevAgent`, that holds how the team works with AI models: skills, agents
(personas), and the shared always-on rules. Every team member uses it from Claude Code, Cursor, Codex and Copilot.
Each piece of knowledge exists once in the repo. An existing tool, rulesync, turns that one source into each tool's
files, so we write no installer of our own. It ships alongside GeniusSoftwareManager (GSM): GSM owns telemetry
code, this repo owns workflow instructions and distribution.

## Goals

- One source file per skill, per agent, per rule. Per-tool files are generated, never kept by hand.
- Install and update with one command each, the same on every OS.
- Shared rules (lazy senior developer, C++ constraints) stop drifting across the 7 repos that carry copies today.
- Works on Windows, macOS, Linux and WSL.

## Non-goals (v1)

- ChatGPT. Skills there need a Business/Enterprise/Edu workspace, which the team doesn't have (Braian, 2026-11-26).
- Rolling the shared rules into each project repo. v1 ships the template and docs; each repo adopts in its own PR.
- A job that finds out-of-date rules across repos. It only matters once repos adopt; it is a follow-up.
- `/gsm:calibration` and `/gsm:client-setup`, which depend on GSM pieces that don't exist yet.
- Placeholder agents or personas. The format is set; the first agent lands when someone needs one.

## Anti-goals

- Skills that reimplement GSM logic (parsers, schemas, uploads). The brief forbids it.
- Installing anything silently. No hooks, telemetry or settings changes beyond the generated skill, agent and rule
  files.
- Credentials, telemetry data or exports in this repo.
- Generated output overwriting hand-written project rules without that text first living in a rulesync rule.

## Approaches considered

| | Picked? | Why not |
|---|---|---|
| Own Python installer + Claude plugin marketplace | No | About 400 lines to maintain; Braian chose an existing tool |
| rulesync | Yes | Only tool covering skills, agents and rules for all four tools (comparison + spike) |
| `npx skills` | No | Skills only |
| Submodule in every project repo | No | A pin bump in ~7 repos per change |

## How it works

The repo is a rulesync source in rulesync's own layout (`rules/`, `skills/`, `subagents/` under `.rulesync/`,
as the spike used), plus a `rulesync.jsonc` with `global: true`, a `package.json` pinning `rulesync` to `43.16.0`,
and `.gitattributes` with `* text=auto eol=lf` (the spike found this PC's git otherwise leaks CRLF into outputs).

**User level (every developer): skills and agents only.** Clone the repo, then `npm ci && npm run generate`.
rulesync writes into the user's home:

| Tool | Skills | Agents |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `~/.claude/agents/` |
| Codex | `~/.agents/skills/` | `~/.codex/agents/*.toml` |
| Copilot | reads `~/.agents/skills/` (nothing written to `~/.copilot/skills/`) | `~/.copilot/agents/*.agent.md` |
| Cursor | no files written; reads `~/.claude/skills/` and `~/.agents/skills/` | reads `~/.claude/agents/` |

This table changed after the per-target check; see `docs/tool-paths.md` for the folders each tool reads and why.

Rules are not generated at user level (my call). rulesync's user-level rules would overwrite each person's own
`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` and `~/.copilot/copilot-instructions.md`, and the same rules would
then load twice in any repo that also carries them. Rules reach agents through project repos only, which is also
the only place cloud agents (Copilot coding agent, Codex cloud) can see them.

Update is `npm run update` (`git pull --ff-only && npm ci && rulesync generate`). Users track `main`; `main` only moves
through PRs with green CI, so it is always safe to pull.

Generating from the local clone, not from rulesync's remote `sources`, is deliberate: remote sources strip `tools`
and `model` from agents (spike test 2), a local clone keeps them.

`delete` stays `false`, so rulesync never sweeps skills or agents it didn't write. CI asserts that user-level
generate writes no `CLAUDE.md`, `AGENTS.md` or `copilot-instructions.md`.

**GSM skills are opt-in.** Engineering skills generate by default; `history-export` only when the user opts in, so
installing the repo never puts telemetry skills in front of anyone. The builder picks the rulesync mechanism
(a second input root, a second config, or per-skill `targets`) and verifies it.

**Duplicate skills.** rulesync writes each skill once per tool folder. Some tools also read other tools' folders
(Cursor reads `~/.claude/skills` and `~/.agents/skills`; Copilot reads `~/.agents/skills`), so the same skill can
show up twice. Where rulesync allows per-target features, skills go only to the folders needed for every tool to
see each skill once; otherwise we accept the copies. The builder verifies what each tool actually lists.

**Agents** are written in rulesync's format: `name`, `description`, and Claude settings under a `claudecode:`
section (`model`, `tools`). Top-level `tools`/`model` are dropped by rulesync, so the repo never uses them.

**Project repos (adoption, after v1).** A repo adds `rulesync.jsonc` with GeniusDevAgent as a remote source for
`rules` only (`core`, plus `cpp` for C++ repos), runs `rulesync import` to turn its existing `AGENTS.md`/`CLAUDE.md`
into a local `root: true` rule (`.rulesync/rules/00-project.md`), then `rulesync install && rulesync generate` and
commits the generated `AGENTS.md`, `CLAUDE.md` and `rulesync.lock`. After that, those files are generated; edits go
in `00-project.md`. Skills and agents stay user level, so projects don't get copies. The repo ships this as
`templates/project/` plus a README section. Private-repo fetch uses `GITHUB_TOKEN=$(gh auth token)` or the `git`
transport.

## Shared rules

`.rulesync/rules/core.md` is GeniusWallet's lazy senior developer section without the wallet-only lines. `.rulesync/rules/cpp.md` is
its C++ engineering constraints. Text that differs in the other repos' CLAUDE.md/AGENTS.md is listed in
`docs/rules-differences.md` for Braian to decide, not merged silently.

## Skills in v1

- `architecture-review`, `gnus-standup`: copied byte for byte from GeniusNetwork `develop`, source recorded in the
  commit. GeniusNetwork's copies are removed in a later GeniusNetwork PR, so there is one copy.
- `history-export`: the brief's instructions. It runs `gsm-client history export` when GSM's client exists and
  otherwise stops and says the exporter isn't released. No exporter logic in the skill.

## Checks

- CI on Windows, macOS and Linux: `npm ci`, generate into a temp home, then a small Node test (`node --test`, no
  extra packages) asserting the expected files exist, the Codex agent TOML parses, outputs use LF, and GSM skills
  are absent unless opted in.
- Secret scan. Pinned versions for rulesync and every CI action.

## Calls settled after review (mine unless marked)

- The brief is `C:\Users\User\Downloads\GeniusSkills-multi-provider-technical-spec.md`; it is copied into the repo
  as `docs/brief.md`. `history-export` treats GSM's client as present when `gsm-client --version` exits 0.
- Copilot means Copilot CLI and Copilot in VS Code; both read `~/.copilot/skills` and `~/.agents/skills`; we write only the second. Copilot in Xcode is not a v1
  target. The builder verifies that VS Code lists the user-level skills and agents.
- Removing or renaming a skill or agent: release notes name it and the README gives the one delete command. No
  cleanup automation in v1.
- The rule copies are in GeniusWallet, GeniusNetwork, GeniusSDK, SuperGenius, GeniusSoftwareManager,
  genius-ai-boss and GeniusCognitiveSystem, all readable with `gh api`.
- "Do not create commits" stays out of the shared rules; GSD handles commits (Braian, 2026-11-26). Not listed in the differences doc.
- `cpp.md` names the GNUS C++ Coding Standards as authoritative. The builder finds where that document lives and
  links it; if it isn't reachable from other repos, that goes in the differences doc.

## Left to the builder

- rulesync's exact source layout and config keys for 43.16.0 (`rulesync docs <id>` prints its docs offline).
- The GSM opt-in mechanism and the per-target skills setup, both verified by test.
- Whether private-repo fetch for project adoption works with `gh auth token`; record the result.
- Minimum Node version (the spike ran on Node 24.11.1 with engine warnings asking for 24.15+).
