# rulesync spike, 2026-11-26

Windows 11, Node 24.11.1, `npx rulesync@43.16.0` (EBADENGINE warnings only: some deps want Node 24.15+; everything ran). Spike folder: `C:\Users\User\AppData\Local\Temp\claude\efaaa93f71bed358\38e549ea-9393-4ad7-9405-f7262e29a08a\scratchpad\rulesync-spike`. Every run used `HOME`, `USERPROFILE`, `CODEX_HOME` pointing at `<spike>/home` (use forward-slash Windows paths; backslashes got eaten once by a heredoc and rulesync wrote a junk folder inside the cwd, harmless, deleted). Real `~/.cursor`, `~/.codex`, `~/.copilot`, `~/.agents` untouched (last-modified unchanged / absent). Real `~/.claude` has only the live session's own backup and cleanup files; no skills/agents/CLAUDE.md written by the spike.

`rulesync docs <id>` prints the bundled docs offline (e.g. `rulesync docs guide/global-mode`). Use it instead of the website.

Fixture: local git repo `src/` with `rules/{core,cpp}.md`, `skills/{alpha-skill,beta-skill(+refs/notes.md)}/SKILL.md`, `subagents/reviewer.md` (top-level `name, description, tools, model`, body with `'''`, `"""` and `\d`).

## 1. Global generate: PASS, with two caveats

Global dir `gdir/` with `rulesync.jsonc` `{"global":true,"targets":["claudecode","cursor","codexcli","copilot"],"features":["rules","skills","subagents"]}` and the fixture under `gdir/.rulesync/`. Command: `rulesync generate`.

Files landed (relative to home):

| Tool | Rules | Skills | Subagent |
|---|---|---|---|
| Claude | `.claude/CLAUDE.md` (core), `.claude/rules/cpp.md` (`paths:` frontmatter) | `.claude/skills/` | `.claude/agents/reviewer.md` |
| Cursor | none. Warning: "supports rules only in project scope. Skipping." | `.cursor/skills/` | `.cursor/agents/reviewer.md` |
| Codex | `.codex/AGENTS.md` (core + cpp folded in, no frontmatter) | `.agents/skills/` | `.codex/agents/reviewer.toml` |
| Copilot | `.copilot/copilot-instructions.md` (core), `.copilot/instructions/cpp.instructions.md` (`applyTo`) | `.copilot/skills/` | `.copilot/agents/reviewer.agent.md` |

Codex TOML is valid: `python -I -c "import tomllib; ..."` loads it. Keys: `name`, `description`, `developer_instructions` as a basic string with `\"\"\"` and `\\d` escaped correctly, so the `'''` sequence is safe. No `model` or `tools` in the TOML.

Caveat A, skill duplication: every skill is written 4 times (`.claude/skills`, `.cursor/skills`, `.agents/skills`, `.copilot/skills`), 8 skill files per 2 skills. The extra copies are only a problem if those tools read each other's folders; per my recollection of the tools (not verified in this spike) Cursor also reads `~/.agents/skills`, and Copilot reads `~/.claude/skills` and `~/.agents/skills`, so the same skill would show up twice in those tools. rulesync has no option to drop the per-tool copy for one target while keeping another. Workaround: choose targets so each skills folder is written once, for example drop `cursor` and `copilot` from the skills feature if they read `~/.agents/skills` and `~/.claude/skills` (needs a check against each tool, not done here).

Caveat B, Claude-style subagent frontmatter is not honored. Top-level `tools:` and `model:` in the subagent are dropped in every output, including `.claude/agents/reviewer.md`, with no warning in the local-source case. rulesync's native form is a `claudecode:` section (`claudecode: {model: opus, tools: ["Read","Grep"]}`); with that, the Claude output has `model: opus` and `tools:` list, other tools get name+description+body only. So the source repo's subagents must be rewritten into rulesync format.

## 2. Remote install: PASS (global works)

`gdir2/rulesync.jsonc`: global true, same targets/features, plus
`"sources":[{"source":"file:///C:/.../src","transport":"git","ref":"main","skills":["*"],"rules":["*"],"subagents":["*"]}]`.

```
rulesync install
Fetched 2 skill(s) ...: alpha-skill, beta-skill
Fetched 2 rule(s) ...: core, cpp
Fetched 1 subagent(s) ...: reviewer
Installed 2 skill(s), 2 rule(s) and 1 subagent(s) from 1 source(s).
```
Files go to `.rulesync/{skills,rules,subagents}/.curated/`, lockfile `rulesync.lock` records `resolvedRef` commit SHA and per-artifact sha256. Then `rulesync generate` produced the identical 17 files as test 1. So `install` plus `generate` works with `"global": true` and `file://` on Windows.

Public GitHub: `{"source":"anthropics/skills","skills":["skill-creator"]}` (default github transport, no token) -> `Fetched 1 skill(s) from anthropics/skills: skill-creator` with its scripts/references subfolders. Public repo only used for skills; it has no rules/subagents.

Important limit (by design): subagents from a remote source keep only `name`, `description`, `targets`. Each generate prints, once per target:
`Dropped frontmatter from source-installed subagent ".rulesync\subagents\.curated\reviewer.md": tools, model. ... copy it into .rulesync/ locally to keep tool-specific settings.`
So a Claude subagent's `tools`/`model` never survive `sources`. Rules and skills are not filtered. Workaround that works: `rulesync generate --global --input-roots <dir>` where `<dir>` is a local checkout of the source repo (directory containing `rules/ skills/ subagents/`); tested, output had `model: opus` and `tools:`. `--input-roots` must be a relative path inside the cwd ("Path traversal detected" for `../src2`). That is a clone-and-generate flow, not `install`.

## 3. Project mode: hand-written text is OVERWRITTEN (FAIL for in-place use)

Project `proj/` with hand-written `AGENTS.md` ("PROJECT-AGENTS-HAND-TEXT") and `CLAUDE.md` (`@AGENTS.md` plus "PROJECT-CLAUDE-HAND-TEXT"), `rulesync.jsonc` with the same `sources` entry. `rulesync install && rulesync generate`:
- Both files were replaced silently, no backup, no prompt. Hand text gone. `--dry-run` lists the files it would write but did not say they will be clobbered.
- Result: `CLAUDE.md` = core rule only; `AGENTS.md` = core + cpp (Codex/agentsmd fold non-root rules in). `CLAUDE.md` does not import `AGENTS.md`; the two are independent copies. The `@AGENTS.md` import was lost.
- Also written: `.claude/rules/cpp.md`, `.cursor/rules/{core,cpp}.mdc`, `.github/copilot-instructions.md`, `.github/instructions/cpp.instructions.md`, `.github/agents/`, `.github/skills/`, `.codex/agents/`, `.agents/skills/`, `.claude/skills`, `.cursor/skills`.

Workaround, tested: move the hand-written text into a local rule `.rulesync/rules/00-project.md` with `root: true`. Multiple root rules are concatenated in filename order, so `AGENTS.md` and `CLAUDE.md` both became "Project text + Core rules" (+ cpp in AGENTS.md). Project-only text kept, but both files are now generated (should be committed, not hand-edited). Claude-only text would need `targets: ["claudecode"]` (documented, not tested). Run `rulesync import` first to convert existing files.

## 4. Update: PASS, 2 commands

Changed `alpha-skill` in source, committed.
```
rulesync install --outdated    -> "outdated ... 9af5e67 -> 3e1fb9d", exit 1
rulesync install               -> "All source artifacts up to date"  (does NOT pull; lockfile pins SHA)
rulesync install --update      -> refetches, lockfile resolvedRef = 3e1fb9d
rulesync generate              -> all 4 skill copies now contain the change
rulesync install --frozen      -> exit 0 (CI check)
```
So two commands (`install --update` then `generate`). Lockfile `rulesync.lock` is plain JSON, commit it.

## 5. Windows: works, with one real hazard

- Paths: output paths printed with mixed separators (`.claude\skills\...` vs `.claude/CLAUDE.md`) but all correct. `file:///C:/...` source accepted; lockfile key lowercases the path.
- Symlinks: none created (files are copied). Nothing needed Developer Mode.
- npx: works; ran under `npx --yes rulesync@43.16.0`, slow first start.
- CRLF: this PC's system git config has `core.autocrlf=true`. rulesync's git transport checks the source out through git, so fetched files arrive with CRLF and flow into outputs (`CLAUDE.md`, SKILL.md and the Codex TOML all had CRLF; the TOML `developer_instructions` string then contains `\r\n`). Local-source runs stayed LF. Fix in the source repo: add `.gitattributes` with `* text=auto eol=lf` (or `* text eol=lf`), which overrides autocrlf on checkout. Not re-tested after adding it.
- `rulesync doctor` is a read-only health check; it ran clean.

## Verdict

Adopt with workarounds.

1. Convert subagents to rulesync format (`claudecode:` section for model/tools). Remote `sources` drops tool-specific fields anyway, so if subagents need `tools`/`model`, generate from a local checkout via `--input-roots` instead of `sources`, or keep subagents in the local global dir.
2. Add `.gitattributes` with `eol=lf` to the source repo (Windows CRLF leak).
3. Pick targets so skills are not written into folders a tool reads twice (needs per-tool check), or accept 4 copies.
4. Cursor global rules are not supported; Codex gets one `AGENTS.md`, Cursor gets skills and agents only at user level.
5. Project mode: never run `generate` over hand-written `AGENTS.md`/`CLAUDE.md`; first move that text into a local `root: true` rule. Keep `delete: false` (default), since `delete: true` sweeps skills other tools put in `~/.claude/skills` and `~/.agents/skills`.
6. Wrap update as one script: `rulesync install --update && rulesync generate`.
7. Private repo (GeniusDevAgent) not tested here: github transport needs `GITHUB_TOKEN=$(gh auth token)`, or use `transport: "git"` with existing credentials.
