# GeniusDevAgent v1 Implementation Plan

> Historical record of 2026-11-26, kept as written. Superseded on 2026-12-29 by issue #36: GeniusDevAgent is the canonical source of the shared skills, rules and standards, and the design at `docs/superpowers/specs/2026-11-26-geniusdevagent-design.md` describes the whole system. Where this plan names GeniusNetwork's `develop` branch as the origin of the skills, that repository's default branch is `main`.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A private `GeniusVentures/GeniusDevAgent` repo that is a rulesync source: each developer clones it and runs one command to get the team's skills and agents in Claude Code, Cursor, Codex and Copilot, and project repos can pull its shared rules.

**Architecture:** Canonical content lives in `.rulesync/{skills,subagents,rules}/`. `rulesync.jsonc` (global mode, skills and subagents) drives user-level output from the local clone. A pinned `rulesync` in `package.json` plus npm scripts are the whole install and update surface. A Node test generates into a temp home and checks the output on all three OSes.

**Tech Stack:** rulesync 43.16.0 (exact pin), Node 24 (`node --test`, no other packages), GitHub Actions, `gh`.

**Spec:** `docs/superpowers/specs/2026-11-26-geniusdevagent-design.md` (today `GNUS/reports/2026-11-26-geniusdevagent-design.md`; Task 1 moves it). Evidence: `rulesync-spike-2026-11-26.md`, `cross-agent-tools-2026-11-26.md`, `agent-hosts-packaging-2026-11-26.md` in the same folder. Use `npx rulesync docs <id>` for rulesync syntax, never guess.

## Global Constraints

- `rulesync` pinned to exactly `43.16.0` with `package-lock.json` committed. No other npm dependencies. CI actions pinned by major tag as listed.
- `.gitattributes`: `* text=auto eol=lf`. All generated output must be LF.
- User level generates skills and subagents only, never rules. No `CLAUDE.md`, `AGENTS.md` or `copilot-instructions.md` under the home folder. `delete` stays `false`.
- Every test and manual check that generates sets `HOME` and `USERPROFILE` (and `CODEX_HOME`) to a temp dir. Never the real home.
- Agents use `name`, `description` and a `claudecode:` section for `model`/`tools`. Never top-level `tools`/`model`.
- Skills never reimplement GSM logic. No credentials, telemetry or exports in the repo.
- Commits: confirm `git config user.email` is braianxde's GitHub email first. No `Co-Authored-By` trailer, no Claude mention in commits, PRs or release notes. Plain prose, no emojis.
- Repo `GeniusVentures/GeniusDevAgent`, private, default branch `main`, cloned at `C:\Users\User\Documents\Projects\GNUS\GeniusDevAgent`. Work on `feat/v1`, one PR.

## Review Focus

1. A tool's skills folder already holding the user's own skill with the same name as ours: generate must not silently replace it. Pin what rulesync does in a test and document it.
2. Fresh clone on Windows with `core.autocrlf=true`: every generated file is LF.
3. A developer who has never opted into GSM skills: no `history-export` anywhere in the home after generate or update.
4. Second `generate` with no source change: no file contents change (idempotent).
5. Project adoption over a hand-written `AGENTS.md`: the project's own text survives as `00-project.md` and in the generated output.

---

### Task 1: Repo, pinned rulesync, engineering skills, CI

**Files:**
- Create: `package.json`, `package-lock.json`, `rulesync.jsonc`, `.gitattributes`, `.gitignore`, `AGENTS.md` (short: Node 24, the test command, never hand-edit generated files), `README.md` (one paragraph for now), `.rulesync/skills/architecture-review/SKILL.md`, `.rulesync/skills/gnus-standup/SKILL.md`, `tests/helpers.mjs`, `tests/generate.test.mjs`, `.github/workflows/ci.yml`
- Move in: design to `docs/superpowers/specs/`, this plan to `docs/superpowers/plans/`, the three evidence reports to `docs/research/`, the brief to `docs/brief.md`

**Interfaces:**
- Produces: npm scripts `generate` (`rulesync generate`) and `update` (`git pull --ff-only && npm ci && rulesync generate`); `tests/helpers.mjs` exporting `async function runGenerate({ script = "generate", extraFiles = {} } = {}) -> { home: string, files: string[] }` (copies the repo's `.rulesync/`, `rulesync.jsonc`, `package.json` into a temp work dir, writes `extraFiles` (path relative to `.rulesync/` mapped to content), runs `npm run <script>` there with a temp home, returns every file written under the home, relative, `/`-separated).

- [ ] **Step 1:** `gh repo create GeniusVentures/GeniusDevAgent --private --clone` in `GNUS/`, check `git config user.email`, commit the moved docs and `.gitattributes` as the first commit, push `main`, branch `feat/v1`.
- [ ] **Step 2:** Copy both skills byte for byte from GeniusNetwork `develop` (`gh api repos/GeniusVentures/GeniusNetwork/contents/.claude/skills/<name>/SKILL.md?ref=develop`, blob shas `e582910a`, `8066a169`). Note GeniusNetwork-only lines in the commit body without editing them.
- [ ] **Step 3: Failing tests** in `tests/generate.test.mjs`:
  - `skills land in every tool folder` -> both skills under `.claude/skills/` and `.agents/skills/` (Task 3 narrowed it to these two folders: Claude reads `.claude/skills`, Codex and Copilot read `.agents/skills`, Cursor reads both; see `docs/tool-paths.md`).
  - `no rules at user level` -> no file named `CLAUDE.md`, `AGENTS.md` or `copilot-instructions.md`, nothing under `.claude/rules/` or `.copilot/instructions/`.
  - `output is LF` -> no generated file contains `\r\n`.
  - `generate is idempotent` -> a second run in the same temp home changes no file hash.
- [ ] **Step 4:** Run `npm test`. Expected: FAIL (no `rulesync.jsonc` yet).
- [ ] **Step 5:** Write `rulesync.jsonc`: `global: true`, targets `claudecode`, `codexcli`, `copilot` (Cursor is not a target; see `docs/tool-paths.md`), features `skills`, `subagents`. `package.json`: `private: true`, `engines.node` the lowest 24.x that runs clean (check the engine warnings), devDependency `rulesync: 43.16.0`, the two scripts.
- [ ] **Step 6:** Tests pass. Add `ci.yml`: matrix `ubuntu-latest`, `windows-latest`, `macos-latest`; `actions/checkout@v4`, `actions/setup-node@v4` (Node 24), `npm ci`, `npm test`. On Windows run `git config --global core.autocrlf true` before checkout. One ubuntu job: `docker run --rm -v $PWD:/repo ghcr.io/gitleaks/gitleaks:v8.18.4 detect --source /repo --no-git -v`.
- [ ] **Step 7:** Commit "Add rulesync source with architecture-review and gnus-standup".

### Task 2: `history-export`, opt-in only

**Files:**
- Create: `history-export/SKILL.md` wherever the chosen opt-in mechanism needs it
- Modify: `rulesync.jsonc` or add a second config, `package.json` (script `generate:gsm`), `tests/generate.test.mjs`

**Interfaces:**
- Consumes: `runGenerate`.
- Produces: npm script `generate:gsm` that generates everything `generate` does plus GSM skills. `update` keeps whatever the user last chose: record the choice in a gitignored local file read by `update`, or document `npm run update && npm run generate:gsm`. Pick the simpler one that works, and test it.

- [ ] **Step 1: Failing tests:** `GSM skills absent by default` (no `history-export` path in the home after `generate`); `generate:gsm adds history-export to every tool folder`.
- [ ] **Step 2:** Run, expect FAIL.
- [ ] **Step 3:** Choose the mechanism from `rulesync docs` (second input root, second config file, or per-skill `targets`). Write the skill from `docs/brief.md` "Priority 1" with its frontmatter and six steps, cut to instructions. Step 3 of the skill: if `gsm-client --version` exits 0, run `gsm-client history export` with the agreed options; otherwise stop and say the GSM exporter is not released yet. No fallback script.
- [ ] **Step 4:** Tests pass. Commit "Add opt-in history-export skill".

### Task 3: Agents and duplicate skills

**Files:**
- Modify: `rulesync.jsonc`, `tests/generate.test.mjs`, `docs/tool-paths.md` (create)

**Interfaces:**
- Consumes: `runGenerate({ extraFiles })`.

- [ ] **Step 1: Failing tests** with a fixture agent passed via `extraFiles` (`subagents/reviewer.md`: `name`, `description`, `claudecode: { model: opus, tools: ["Read", "Grep"] }`, body containing `'''` and `"""`):
  - `claude agent keeps model and tools` -> `.claude/agents/reviewer.md` frontmatter has `model: opus` and both tools.
  - `codex agent is valid TOML` -> `.codex/agents/reviewer.toml` has `name`, `description`, `developer_instructions` equal to the body (parse the three keys with a regex for basic and literal strings; assert the body round-trips).
  - `copilot and cursor agents exist` -> `.copilot/agents/reviewer.agent.md` (no `.cursor/agents`; Cursor reads `.claude/agents`).
- [ ] **Step 2:** Run, expect FAIL only where rulesync output differs from these names; fix the test names to real rulesync output only if the spike report confirms them.
- [ ] **Step 3:** Duplicate skills. Check in `rulesync docs` whether `features` can be set per target. If yes, write skills only to the folders that let each tool list each skill once, using the folder each tool reads from `docs/research/agent-hosts-packaging-2026-11-26.md`, and update the Task 1 test to the narrowed set. If not, keep every candidate folder. Record the result, and which folders each tool reads, in `docs/tool-paths.md`.
- [ ] **Step 4:** Test for Review Focus 1: pre-create `.claude/skills/architecture-review/SKILL.md` with foreign text in the temp home, generate, assert what rulesync does, and state it in `docs/tool-paths.md`.
- [ ] **Step 5:** Tests pass. Commit "Pin agent output and skill folders per tool".

### Task 4: Shared rules and project adoption

**Files:**
- Create: `.rulesync/rules/core.md`, `.rulesync/rules/cpp.md`, `docs/rules-differences.md`, `templates/project/rulesync.jsonc`, `tests/project.test.mjs`

**Interfaces:**
- Produces: `templates/project/rulesync.jsonc` with GeniusDevAgent as a remote source for `rules` (`core`, `cpp`), features `rules` only, `delete: false`.

- [ ] **Step 1:** `core.md` = GeniusWallet `AGENTS.md` from "You are a lazy senior developer" through "Trivial one-liners need no test.", minus "Do not create commits" and the `banxa/`/`squidrouter/` lines. `cpp.md` = its "## C++ Engineering Constraints" to the end. Frontmatter: `core` has `root: true`; `cpp` uses rulesync's glob field for `**/*.{cpp,hpp,h,cc}`. Find where the GNUS C++ Coding Standards live and link them from `cpp.md`.
- [ ] **Step 2:** Fetch the CLAUDE.md/AGENTS.md of GeniusNetwork, GeniusSDK, SuperGenius, GeniusSoftwareManager, genius-ai-boss and GeniusCognitiveSystem with `gh api`. Write `docs/rules-differences.md`: per repo, each passage that conflicts with or extends `core.md`/`cpp.md`, quoted, with a one-line note. No merging.
- [ ] **Step 3: Failing test** in `tests/project.test.mjs`, using a temp project with a hand-written `AGENTS.md` ("PROJECT-ONLY TEXT") and the template pointed at the local repo via `file://` and the `git` transport: run `rulesync import`, then `install` and `generate`. Assert `.rulesync/rules/00-project.md` (or the name `import` writes) holds the project text, generated `AGENTS.md` and `CLAUDE.md` contain both the project text and `core.md` text, `rulesync.lock` exists, and nothing was written outside the temp project and temp home.
- [ ] **Step 4:** Make it pass, adjusting the template only. Commit "Add shared rules and project template".

### Task 5: README, real-tool check, PR

**Files:**
- Modify: `README.md`

- [ ] **Step 1:** README: what lives here; install (`git clone`, `npm ci`, `npm run generate`, or `generate:gsm`); update (`npm run update`); what lands where (link `docs/tool-paths.md`); removing a retired skill (one delete command per tool folder); adopting the shared rules in a repo (copy the template, `rulesync import`, move hand text into `00-project.md`, `GITHUB_TOKEN=$(gh auth token) npx rulesync install && npx rulesync generate`, commit generated files and `rulesync.lock`, never hand-edit them); adding a skill or agent (format rules from the Global Constraints).
- [ ] **Step 2:** Real-tool check on this PC against a temp home: Claude Code (`CLAUDE_CONFIG_DIR` set to temp `.claude`) lists both skills; `codex` with `CODEX_HOME` set lists them if installed; VS Code Copilot and Cursor are checked once against the real home with Braian's OK only, since they have no home override. Record real output in the PR body.
- [ ] **Step 3:** After the repo exists, prove private fetch: in a temp project, the template with `GITHUB_TOKEN=$(gh auth token)` and the `github` transport fetches `core`. Record the result; if it fails, document the `git` transport instead.
- [ ] **Step 4:** Push, open the PR, watch CI and review comments, merge with `gh pr merge --admin --rebase` once green.

## Follow-ups (not this plan)

- GeniusNetwork PR removing its two skill copies.
- Per-repo adoption PRs after Braian settles `docs/rules-differences.md`.
- A scheduled job opening rule-sync PRs in adopted repos (`rulesync install --outdated`).
