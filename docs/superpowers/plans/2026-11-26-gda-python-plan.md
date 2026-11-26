# gda.py (Python replacement for rulesync) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace rulesync and npm with one stdlib-only `gda.py` that installs skills/agents per user and manages a shared-rules block in project AGENTS.md files.

**Architecture:** Plain content folders (`skills/`, `gsm/skills/`, `agents/`, `rules/`) plus `gda.py` with argparse subcommands. User-level writes are tracked in `~/.gda/state.json` with per-file sha256, which drives the overwrite guard, retirement and uninstall. Project rules live in one marked block whose start marker carries sections, commit and content hash.

**Tech Stack:** Python 3.9+ standard library, `unittest`, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-11-26-geniusdevagent-design.md` (rev 3). Repo `C:\Users\User\Documents\Projects\GNUS\GeniusDevAgent`, branch `feat/python-gda` off `main` 77a247a.

## Global Constraints

- Python 3.9+, standard library only, in tool and tests. No Node, npm or pip dependencies.
- Every test passes an explicit temp `home` (and temp project); nothing touches the real home. Functions take `home: Path`; only `main()` resolves `Path.home()`.
- Never write or delete a path that is not recorded in the state file, unless `--force`. Never write rules under the home.
- Never change text outside the `gda:rules` block in a project's `AGENTS.md`. Keep that file's line endings.
- Files written under the home are LF.
- Commits: no `Co-Authored-By` trailer, no Claude mention. Plain prose, no emojis, minimal comments.

## Review Focus

1. A same-named skill the user made themselves: install skips it, reports the path, exits 1; `--force` overwrites.
2. A file we wrote that the user later edited: install, update and uninstall leave it and report it.
3. A skill removed from the repo: the next install deletes our unchanged copy and its empty folder, nothing else.
4. CRLF `AGENTS.md`: block added and updated, file stays CRLF, text outside the block byte-identical.
5. Broken markers (start without end, two blocks): every `rules` command exits 1 and writes nothing.

---

### Task 1: New layout, `check`, CI

**Files:**
- Move: `.rulesync/skills/*` to `skills/`, `.rulesync-gsm/skills/*` to `gsm/skills/`, `.rulesync/rules/*` to `rules/` (`git mv`)
- Delete: `package.json`, `package-lock.json`, `rulesync.jsonc`, `templates/`, `tests/*.mjs`
- Create: `gda.py`, `tests/test_check.py`
- Modify: `.github/workflows/ci.yml`, `.gitignore` (drop `node_modules/`), `AGENTS.md` (Python commands)

**Interfaces:**
- Produces: `parse_frontmatter(text: str) -> Tuple[Dict[str, str], str]` (top-level `key: value` scalars, quotes stripped; `ValueError` on missing or unclosed `---`); `skill_dirs(root: Path, gsm: bool) -> List[Path]`; `agent_files(root: Path) -> List[Path]`; `check(root: Path) -> List[str]`; `main(argv: Optional[List[str]] = None) -> int`; `ROOT = Path(__file__).resolve().parent`.

- [ ] **Step 1: Failing tests** (fixture trees in temp dirs): `test_valid_tree_has_no_errors`, `test_skill_name_must_equal_folder`, `test_skill_needs_description`, `test_agent_needs_name_and_description`, `test_unclosed_frontmatter_raises`, `test_missing_rule_section_reported`, `test_real_repo_checks_clean` (`check(ROOT) == []`).
- [ ] **Step 2:** `python -m unittest discover -s tests -v` -> FAIL.
- [ ] **Step 3:** Move content, delete the npm files, implement. Rule sections required: `core`, `cpp`. Frontmatter of rule files from rulesync (`root:`, globs) is removed; rules are plain Markdown.
- [ ] **Step 4:** Tests pass; `python gda.py check` exits 0. CI: matrix `ubuntu-latest`, `windows-latest`, `macos-latest` on Python `3.9`, plus `ubuntu-latest` on `3.13`; `actions/checkout@v4`, `actions/setup-python@v5`; Windows sets `core.autocrlf true` before checkout; steps unittest and `python gda.py check`; keep the gitleaks job and `permissions: contents: read`.
- [ ] **Step 5:** Commit "Replace rulesync with gda.py: layout and check".

### Task 2: `install`, `uninstall`, `update` for skills

**Files:** Modify `gda.py`; Test `tests/test_install.py`

**Interfaces:**
- Consumes: `skill_dirs`.
- Produces: `STATE = Path(".gda/state.json")` relative to home; `desired_files(root: Path, home: Path, gsm: bool, env: Mapping[str, str]) -> Dict[Path, bytes]` (absolute target path to LF content; skills only in this task, agents added in Task 3); `install(root: Path, home: Path, gsm: bool, env: Mapping[str, str], force: bool = False) -> int`; `uninstall(home: Path) -> int`; `update(root: Path, home: Path, env: Mapping[str, str]) -> int`. State JSON: `{"clone": str, "gsm": bool, "commit": str, "files": {"<path relative to home, / separated>": "<sha256>"}}`. CLI: `install [--gsm] [--force]`, `uninstall`, `update`.

- [ ] **Step 1: Failing tests:** `test_install_copies_skills_to_claude_and_agents_folders` (both, incl. supporting files, no `.copilot/skills` or `.cursor`); `test_gsm_skills_only_with_flag`; `test_output_is_lf_even_from_crlf_source`; `test_install_twice_changes_nothing`; `test_foreign_skill_skipped_and_reported` (exit 1, foreign bytes unchanged) and `test_force_overwrites_foreign`; `test_edited_file_left_alone`; `test_retired_skill_removed_with_empty_dirs`; `test_retired_but_edited_file_kept`; `test_uninstall_removes_only_unchanged_files_and_state`; `test_update_remembers_gsm` (patch the git call; assert pull ran with `--ff-only`, install ran with `gsm=True`).
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Implement. Commit hash via `git -C root rev-parse HEAD` (`"unknown"` if git fails). Report lines: `skipped (not ours): <path>`, `skipped (edited): <path>`, `removed: <path>`; a summary line with counts.
- [ ] **Step 4:** Tests pass. **Step 5:** Commit "Add install, uninstall and update with an ownership guard".

### Task 3: Agents

**Files:** Modify `gda.py`; Test `tests/test_agents.py`

**Interfaces:**
- Consumes: `parse_frontmatter`, `agent_files`, `desired_files`.
- Produces: `render_codex_agent(meta: Dict[str, str], body: str) -> str`; `render_copilot_agent(meta: Dict[str, str], body: str) -> str`. `desired_files` adds per agent: `~/.claude/agents/<name>.md` (source bytes, LF), `<CODEX_HOME or ~/.codex>/agents/<name>.toml`, `~/.copilot/agents/<name>.agent.md`.

- [ ] **Step 1: Failing tests** with a fixture agent (`name`, `description`, `model: opus`, `tools: Read, Grep`, body with `'''`, `"""` and `\d`): `test_claude_agent_is_verbatim`; `test_codex_toml_round_trips` (on 3.11+ `tomllib.loads` gives the three keys and `developer_instructions == body`; on 3.9/3.10 assert exact text); `test_codex_home_honored`; `test_copilot_agent_has_name_description_body_only`; `test_agents_tracked_and_uninstalled`.
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Implement; TOML basic strings with `\\`, `"`, control chars escaped (`\n` for newlines inside a basic string is fine).
- [ ] **Step 4:** Tests pass. **Step 5:** Commit "Generate Claude, Codex and Copilot agent files".

### Task 4: Project rules

**Files:** Modify `gda.py`; Test `tests/test_rules.py`

**Interfaces:**
- Produces: `render_block(root: Path, sections: List[str], commit: str, newline: str) -> str` (markers exactly `<!-- gda:rules:start sections=<a,b> commit=<sha> sha256=<hex> -->` and `<!-- gda:rules:end -->`; sha256 over the LF content between markers); `find_block(text: str) -> Optional[Tuple[int, int, Dict[str, str]]]` (raises `ValueError` on a start without end or two starts); `rules_add(root: Path, repo: Path, sections: List[str]) -> int`; `rules_update(root: Path, repo: Path) -> int`; `rules_check(root: Path, repo: Path, latest: bool) -> int`. CLI `rules add REPO --sections core[,cpp]`, `rules update REPO`, `rules check REPO [--latest]`.

- [ ] **Step 1: Failing tests:** `test_add_appends_block_and_keeps_text`; `test_add_creates_agents_md`; `test_add_puts_import_in_claude_md` (prepends `@AGENTS.md` once; creates CLAUDE.md if missing; second add does not duplicate); `test_add_refuses_when_block_exists`; `test_update_refreshes_content_and_commit_keeps_sections`; `test_crlf_file_stays_crlf_outside_text_identical`; `test_check_passes_clean_block`; `test_check_fails_hand_edit`; `test_check_latest_fails_when_behind`; `test_broken_markers_exit_1_and_write_nothing` (start without end, two starts; file bytes unchanged); `test_unknown_section_rejected`; `test_warns_over_32_kib`.
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Implement. Detect the file's newline from its first line ending (default LF for new files).
- [ ] **Step 4:** Tests pass. Dogfood: `python gda.py rules add . --sections core` on this repo's own AGENTS.md, `rules check .` exits 0.
- [ ] **Step 5:** Commit "Add project rules block: add, update, check".

### Task 5: Docs, real check, PR

**Files:** Modify `README.md`, `docs/tool-paths.md`; delete text about npm/rulesync everywhere outside `docs/research/` and old specs/plans.

- [ ] **Step 1:** README: what lives here; install (`git clone`, `py -3 gda.py install` on Windows, `python3 gda.py install` elsewhere, `--gsm`); update; uninstall; what lands where; the ownership guard and `--force`; adopting rules in a repo (`rules add`, moving project text from CLAUDE.md into AGENTS.md is recommended so every tool sees it, commit both files); updating rules (`gda.py update` then `rules update`); `rules check`; adding a skill or agent; not-yet-verified tool behaviors (from `docs/tool-paths.md`).
- [ ] **Step 2:** Real check from a fresh clone of the branch: install into a temp home and list the files; `rules add` into a temp copy of a real repo's AGENTS.md/CLAUDE.md (GeniusWallet), `rules check` passes. Record output for the PR body.
- [ ] **Step 3:** Push, open the PR, watch CI, merge with `gh pr merge --admin --rebase` when green.
