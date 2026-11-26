# GeniusDevAgent design

Date: 2026-11-26, rev 3. Rev 2 used rulesync (npm); Braian replaced it with our own Python tool (no Node on
developer machines) built to fix what rulesync got wrong. Evidence in `docs/research/`.

## Intent

One private repo holds how the team works with AI models: skills, agents and the shared always-on rules. Each
piece exists once. A single stdlib-only Python script, `gda.py`, writes them where Claude Code, Codex, Copilot and
Cursor read them. GSM owns telemetry code; this repo owns instructions and distribution.

## Goals

- One source file per skill, agent and rule section. Per-tool files are generated, never kept by hand.
- Python 3.9+, standard library only. No Node, no pip install. Works on Windows, macOS, Linux and WSL.
- One command to install, one to update.
- Never overwrite or delete anything `gda.py` did not write.

## Non-goals (v1)

- ChatGPT (no Business workspace). Claude plugin marketplace. Cursor as a write target.
- Rolling the shared rules into each repo (each repo adopts in its own PR), a cross-repo drift job, and a CI check
  inside project repos.
- `/gsm:calibration`, `/gsm:client-setup`, placeholder agents.

## Anti-goals

- Skills that reimplement GSM logic. Credentials, telemetry or exports in this repo.
- Writing rules into anyone's home folder (would clobber personal CLAUDE.md/AGENTS.md).
- Touching text outside the marked block in a project's AGENTS.md.

## Approaches considered

| | Picked? | Why not |
|---|---|---|
| Own Python tool | Yes (rev 3) | |
| rulesync | Rev 2, replaced | Needs Node; overwrites personal skills and hand-written AGENTS.md; strips agent settings from remote sources; two-step update |
| Own installer + Claude plugin | Rev 1 | Plugin duplicates skills in Claude |
| `npx skills`, submodules | No | Skills only; pin bumps in every repo |

## Repo layout

```text
gda.py                      # the whole tool
skills/<name>/SKILL.md      # engineering skills (+ supporting files)
gsm/skills/<name>/SKILL.md  # opt-in GSM skills
agents/<name>.md            # Claude subagent format; copied as is to Claude
rules/core.md, rules/cpp.md # shared rule sections
tests/test_*.py             # unittest
```

## User level: `gda.py install [--gsm]`, `update`, `uninstall`

| Tool | Skills | Agents |
|---|---|---|
| Claude Code | `~/.claude/skills/<name>/` | `~/.claude/agents/<name>.md` (verbatim) |
| Codex | `~/.agents/skills/<name>/` | `$CODEX_HOME` or `~/.codex` + `/agents/<name>.toml` |
| Copilot | `~/.agents/skills/<name>/` | `~/.copilot/agents/<name>.agent.md` |
| Cursor | reads `~/.claude/skills`, `~/.agents/skills` | reads `~/.claude/agents` |

- Files are copied, LF only. A state file `~/.gda/state.json` records the clone path, the GSM choice, the clone
  commit, and every file written with its sha256.
- Before writing a path: if it exists and is not in the state file, skip it and report it (exit 1 at the end). If
  it is ours but its content no longer matches the recorded hash (the user edited it), leave it and report it.
  `--force` overrides both.
- Files in the state file that the new set no longer contains (a retired skill or agent) are deleted if
  unchanged since we wrote them; edited ones are left and reported. Empty folders we created are removed.
- `update` = `git pull --ff-only` in the clone (users track `main`; it only moves through PRs with green CI),
  then `install` with the remembered GSM choice. Prints old and new commit.
- `uninstall` removes every unchanged file in the state file and the state file.
- Codex and Copilot agents get `name`, `description` and the body; Claude gets the file unchanged, so `model`
  and `tools` survive.

## Project level: `gda.py rules add|update|check <repo>`

- Shared rules live in one block in the repo's `AGENTS.md`:
  `<!-- gda:rules:start sections=core,cpp commit=<sha> sha256=<hex> -->` ... `<!-- gda:rules:end -->`.
  The marker replaces a lock file: it says which sections, which GeniusDevAgent commit, and the hash of the
  block's content. Text outside the block is never touched.
- `rules add <repo> --sections core[,cpp]` appends the block to `AGENTS.md` (creating the file if needed) and
  makes sure `CLAUDE.md` contains an `@AGENTS.md` line (prepended if missing; file created if missing), so Claude
  reads the same single copy. Codex, Copilot and Cursor read `AGENTS.md` directly.
- `rules update <repo>` re-renders the block from the clone's current commit, keeping its sections.
- `rules check <repo>` exits 1 when the block was hand-edited (hash mismatch) or the markers are broken; with
  `--latest`, also when the block's commit is behind the clone. It warns when `AGENTS.md` passes Codex's 32 KiB
  default limit. It needs no network.
- The file keeps its existing line endings (CRLF in, CRLF out).

## Content

- Skills: `architecture-review`, `gnus-standup` (byte copies from GeniusNetwork), `history-export` (GSM, opt-in).
- Rules: `core.md` (lazy senior developer section of GeniusWallet's AGENTS.md, without "Do not create commits"
  and the banxa/squidrouter lines; GSD handles commits), `cpp.md` (its C++ constraints, linking the GNUS C++
  Coding Standards). `docs/rules-differences.md` lists how the other six repos differ, for Braian to decide.

## Checks

- `gda.py check` validates the repo: every skill has `SKILL.md` with `name` equal to its folder and a
  `description`; every agent has `name` and `description`; rule sections exist.
- CI: unittest on Windows, macOS, Linux (Python 3.9; plus 3.13 on Linux), `gda.py check`, gitleaks.
- Every test uses a temp home and temp project; nothing touches the real home.

## Left to the builder

- Frontmatter parsing beyond top-level scalar keys is not needed: Claude gets agent files verbatim.
- Exact report wording; the README.
