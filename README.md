# GeniusDevAgent

Private repo of shared engineering skills, agents and rules for the GNUS team. One script, `gda.py`, installs them. It needs Python 3.9 or newer and git, and uses only the standard library.

- Developers clone it and run one command. Skills and agents land in their home folder, in the folders Claude Code, Codex, Copilot and Cursor read. Rules are never written to the home folder.
- Project repos adopt the shared rules with `gda.py rules add`, which writes a marked block into the project's `AGENTS.md`.

What lives here:

- `skills/`: the shared skills. `gsm/skills/`: opt-in GSM skills (`history-export`).
- `agents/`: the shared agents, one `.md` file each.
- `rules/`: `core.md` for every repo, `cpp.md` for C++ repos.
- `standards/`: the engineering standards package, as rules with stable IDs. See [Engineering standards](#engineering-standards).
- `docs/tool-paths.md`: which folder each tool reads. `docs/rules-differences.md`: how existing repo rules differ from `core.md`.
- `tests/`: unit tests. They use a temp home and a temp project, never yours.

## Install

```
git clone https://github.com/GeniusVentures/GeniusDevAgent.git
cd GeniusDevAgent
py -3 gda.py install
```

Every command here uses `py -3` on Windows and `python3` on macOS and Linux. Add `--gsm` to also install the opt-in GSM skills. A plain `install` after `install --gsm` removes the GSM skills again.

If you used the old npm version, run `install --force` once.

## Update

```
python3 gda.py update
```

This runs `git pull --ff-only`, then install again with the same `--gsm` choice as before. Use only an owner-approved revision of protected `main`; see the review policy authority section below. The installer does not verify GitHub approval or branch protection. A skill we removed from the repo is deleted from your home, but only if you did not edit it.

## Uninstall

```
python3 gda.py uninstall
```

This removes every file install wrote and the empty folders it leaves, except the tool folders themselves (`~/.claude/skills`, `~/.agents/skills` and the agents folders), which are kept on purpose. Files you edited are kept and reported, and the command exits 1.

## What lands where

Full detail and the reasons are in [docs/tool-paths.md](docs/tool-paths.md). In short:

| Output | Folder |
|---|---|
| Skills for Claude Code | `~/.claude/skills` |
| Skills for Codex, Copilot (and Cursor) | `~/.agents/skills` |
| Agents for Claude Code (and Cursor) | `~/.claude/agents/<name>.md` |
| Agents for Codex | `~/.codex/agents/<name>.toml` |
| Agents for Copilot | `~/.copilot/agents/<name>.agent.md` |

A skill folder installs whole: every file in it lands beside `SKILL.md`, including per-host platform adapters such as gnus-standup's `copilot.md` and `claude.md`, which that skill tells the host to read as a sibling. Install also writes the standards package and its tool beside the `coding-standards-review` skill, in both skill folders: `standards_tool.py` and, under `standards/`, the eight documents and `manifest.json`. The `standards/sources/` snapshots are not installed.

Everything written under your home folder uses LF line endings. Install also keeps a record of what it wrote in `~/.gda/state.json`.

Cursor is not a target and nothing is written for it. It reads skills from `~/.claude/skills` and `~/.agents/skills`, and agents from `~/.claude/agents`. Cursor CLI and Cloud Agents do not read home-folder agents; they need agents committed to a project's `.cursor/agents/`.

Details that can surprise you:

- If `CODEX_HOME` is set to a folder outside your home folder, Codex agents are skipped with a warning. Skills and the other agents are still installed.
- An agent whose `name` is empty or is not a plain file name is skipped with a warning.
- Rules are never written to the home folder. `rules` commands refuse to run on it.
- No `CLAUDE.md`, `AGENTS.md` or `copilot-instructions.md` is written under your home folder.

### The ownership guard

Install never overwrites or deletes a file it did not write, unless you pass `--force`. A file that already matches ours byte for byte is adopted.

- If you already have a skill with the same name as one of ours, install skips that skill, prints its path and exits 1. Rename yours, or run `python3 gda.py install --force` to overwrite it.
- If you edited a file we wrote, install, update and uninstall leave it alone and report it. `install --force` overrides edits, for current and for retired files. Without it, an edited file that we later retire is reported once, then left on disk as yours and no longer tracked.
- Other files in your folders, and items with other names, are never touched.

Names we use today:

- Skills: `architecture-memory`, `architecture-review`, `gsd-consistency-review`, `codex-review`, `coding-standards-review`, `gnus-standup`, `pending-reviews`, `history-export` (opt-in).
- Agents: none yet. The list will grow, so check `agents/`.

### Not yet verified in the real tools

Unit tests cover the files we write. These behaviours of the tools themselves are unverified:

- Claude Code lists the installed skills.
- Cursor reads `~/.claude/agents` and shows each skill once, although it finds it in two skill folders.
- Copilot reads `~/.agents/skills` and `~/.copilot/agents`.
- Codex CLI lists the installed skills and agents.
- The Codex TOML exact-text path on Python 3.9 and 3.10. Only CI exercises it.

## Adopting the shared rules in a project repo

Run these from your clone of this repo, passing the project folder.

1. Run `python3 gda.py rules add <project> --sections core,cpp`. Use `--sections core` for a repo that is not C++.
2. It appends a block to the project's `AGENTS.md`, creating the file if needed. The block is fenced by `<!-- gda:rules:start ... -->` and `<!-- gda:rules:end -->` markers. Text outside the block is never changed, and the file keeps its line endings.
3. It also makes sure `CLAUDE.md` contains the line `@AGENTS.md`, so Claude Code reads the same rules. It skips `CLAUDE.md` when that file is a link to `AGENTS.md`.
4. Move any project text that lives only in `CLAUDE.md` into `AGENTS.md`, so every tool sees it. This is recommended, not automatic.
5. Commit both files.

Never edit inside the block. To change a rule, change it here and update.

## Updating the rules in a project

```
python3 gda.py update
python3 gda.py rules update <project>
```

`update` pulls this clone. `rules update` rewrites only the block, using the sections the block already lists. Commit the result.

## Updating a fleet of local repositories

From the approved GeniusDevAgent `main` checkout, update the installed skills and then roll out shared rules:

```sh
python3 gda.py update
bash gda_fleet_update.sh
```

On Windows:

```bat
py -3 gda.py update
gda_fleet_update.bat
```

Both launchers call `gda_fleet_update.py`. Pass a scan folder as the first argument; the default is `../` relative to the current working directory. The updater first verifies that the GeniusDevAgent checkout is exactly at `origin/main`, after fetching, and refuses to run otherwise. It then fetches each fleet repository's remote `main` and `develop` state, recursively finds existing managed project checkouts, commits only the updated `AGENTS.md` on the current branch, and propagates that change to existing local `develop` and `main` branches using temporary Git worktrees. If a cherry-pick cannot produce exactly the canonical update for the target branch, it regenerates that branch's managed block instead. It skips unmanaged projects and submodules, refuses dirty or hand-edited rules, does not configure GSD, and reports branches checked out in other worktrees.

It automatically pushes `main` and `develop` — only those branches — and only when the branch is fast-forward ahead of `origin` and every unpushed commit touches only `AGENTS.md`, checked both per commit and in aggregate over the unpushed range. Working and feature branches are never published, pushes use a plain `refs/heads` refspec guarded by `--force-with-lease` pinned to the analyzed remote tip — so a remote that moved since the fetch is refused and no force push is possible — and a branch is never pushed when `origin` lacks it (that would publish the entire history), when it is behind or diverged, or when unpushed commits touch other files. Such branches are reported as divergent and their local commits remain for the project's approved PR workflow. A branch whose update failed, for example because it is checked out in another worktree, is never pushed. The end-of-run report counts local commits created, successful pushes, already-current branches, divergent branches and failures (fetch errors and push rejections), and the command exits non-zero when failures occur.

## Checking the rules block

```
python3 gda.py rules check <project>
```

It exits 0 when the block is intact. It exits 1 when the block was edited by hand, or when the markers are broken (a start without an end, or two blocks). Add `--latest` to also fail when the block is older than your clone. It warns when `AGENTS.md` is over 32 KiB, because Codex stops reading project docs at that size. `rules add` and `rules update` give the same warning.

When the markers are broken, every `rules` command exits 1 and writes nothing.

## Engineering standards

`standards/` at the root of this repository is the standards package: the approved engineering standards restated as rules with stable identifiers, so every adopting repository plans, implements, tests and reviews from the same local text. It holds eight documents and a manifest:

| Document | Namespace | Content |
|---|---|---|
| `coding-standards.md` | `CORE`, `ARCH` | Entry point: the handbook landing-page requirements, the precedence and loading rules, the language index, the topic index, the nine C++ architecture invariants |
| `cpp.md` | `CPP` | Handbook C++ Revision 2.0 |
| `dart.md` | `DART` | Handbook Dart Revision 1.0 |
| `python.md` | `PY` | Handbook Python page |
| `typescript.md` | `TS` | Handbook TypeScript Revision 1.0, for TypeScript and JavaScript |
| `review-checklist.md` | `REV` | Formatter and static-analysis evidence, the manual review requirements, findings and the review record |
| `cleanup.md` | `CLEAN` | The full-file cleanup policy, its safety limits, the debt model |
| `autonomy.md` | `AUTO` | Autonomous decisions, ownership checks, the exceptions mechanism |
| `manifest.json` | | Version, sources, document hashes, namespaces |

A rule is a level-3 heading such as `### CPP-020 · Compile-time constants and magic numbers`, followed by a metadata line and the requirement text. Rule IDs are `<NAMESPACE>-<number>` and a number is never reused. No index is stored: `standards_tool.py index` prints the rule index parsed from the Markdown. The managed rules block (`rules/core.md`, `rules/cpp.md`) names the standards by rule ID and does not restate them.

Agents load the package offline and selectively. Install writes it beside the `coding-standards-review` skill, and the skill loads it with `python3 standards_tool.py resolve --languages <cpp,dart,python,typescript> [--review] [--repo <project>]` from its own folder: the entry point, one file per language in the task, `review-checklist.md` when the task reviews, and the project's exceptions file when it has one. Nothing opens the online handbook during a task.

Changing a document changes the package: bump the version in `manifest.json` by hand and run `python3 gda.py standards freeze`, which rewrites the document hashes, so `resolve` exits 1 on a package edited without freezing. An installed copy that was not updated still passes `resolve`, because its documents agree with its own manifest; it is caught by `gda.py gsd evidence`, which rejects evidence whose `standards_version` is not the approved package's. The maintenance commands are `gda.py standards upstream` (fetches each source and prints a diff against the snapshots; writes nothing), `snapshot` (rewrites the snapshots and the source hashes; network) and `freeze`. A snapshot change is a change like any other: it is reviewed and approved through a pull request, and nothing is distributed from an unapproved branch. `python3 gda.py check` and `python3 gda.py standards check` validate the package in full, against its snapshots and this repository's `rules/cpp.md`. The retrieval dates in `manifest.json` are UTC dates.

An adopting repository records its approved exceptions in `standards-exceptions.json` at its root: a JSON object with `repository`, the adopting repository's name, and `exceptions`, one entry each with `id`, `rule`, `scope` (a non-empty list of the path patterns it covers), `reason`, `alternative`, `approval` and `review` (`AUTO-019`, `AUTO-020`). An exception the file did not hold at the base revision excuses nothing. An entry excepts its whole rule, so it is written only for a rule the owner has excepted. This repository's own file records its pytest and mypy exceptions: it is standard-library only and runs on Python 3.9. The mypy entry covers the clean mypy pass alone, `PY-033`; type hints stay required under `PY-014`. It has no formatter or linter, and no exception covers them, so a review of this repository records both as missing verification.

## Rolling the standards out to an existing project

Run these in order from the approved `main` of this repository, once the revision carrying the standards package is approved:

```sh
python3 gda.py update
python3 gda.py gsd configure <project>
python3 gda.py rules update <project>
```

`update` installs the tool and the standards beside the skill in both skill folders. `gsd configure` adds the missing `coding-standards-review` registration for the planner, plan checker, executor, verifier and code reviewer. `rules update` rewrites the project's managed block, which now references the standards by rule ID: the block changes whenever the standards change, and every open pull request then needs fresh review evidence. Then verify:

```sh
python3 gda.py gsd check <project>
python3 gda.py rules check <project>
python3 ~/.claude/skills/coding-standards-review/standards_tool.py check --repo <project>
```

The last command validates the installed package (its manifest, every document with its hash, every rule, and a coverage table in every document that names source pages) and the project's `standards-exceptions.json`; it then prints a second line naming what it does not check, the source coverage and `ARCH` ownership that `gda.py check` validates in this repository. A project without the file has no exceptions, so every mandatory rule applies in full.

Two examples of what each project loads. GAIB, a C++ and Dart project with `cmaketemplate`, takes `--sections core,cpp`, so it receives the `ARCH` invariants, and a task there loads `coding-standards.md`, `cpp.md` and `dart.md`, plus `review-checklist.md` when it reviews. GCS, a Python project, takes `--sections core` and loads `coding-standards.md` and `python.md`, plus `review-checklist.md` when it reviews; it does not receive the `ARCH` invariants.

## Review policy authority and repository protection

GeniusDevAgent is the canonical source of shared skills, agents and rules. Project-specific architecture belongs in the project's owner-approved architecture and instructions. Do not keep an independently editable copy of a shared review skill in a project. Where a tool needs a project-local reference, use a reference to the approved installed skill and verify the effective path and content against the approved GeniusDevAgent revision. Check the installed GSD/tool version before changing agent registrations; verify that planner, checker, executor and verifier actually load the trusted skill. Do not assume installation or an entry in a config file proves invocation.

An implementation PR must not change the policy used to review itself. Submit review-policy changes separately for independent owner approval. Review implementation changes using the trusted base policy until the new policy has been approved and adopted. Record the policy and architecture revisions in each formal architecture review.

### GitHub settings (repository administrator)

`.github/CODEOWNERS` assigns the project owner to all files in this central policy repository, including the installer, CI, tests, instructions and the ownership file itself. CODEOWNERS requests review; it does not enforce approval unless branch protection or a ruleset requires code-owner reviews.

In GitHub Settings > Rules > Rulesets (or Settings > Branches), protect `main`:

- Require pull requests, independent code-owner approval, dismissal of stale approvals and approval of the most recent reviewable push by someone other than its pusher.
- Require the existing CI matrix test checks and secrets check to pass; select their actual check names from a successful run.
- Block direct pushes, force pushes and deletion; apply the rules to administrators too and avoid broad bypass privileges.
- Ensure the designated code owner has write access. GitHub does not allow an author to approve their own PR. For owner-authored policy changes, arrange a separately authorized independent reviewer through an owner-approved governance decision; do not silently bypass the gate.
- Verify enforcement on a test PR, including a change to CODEOWNERS, and check that an unauthorized account cannot merge it.

These settings must be applied in GitHub. A repository file or the installer cannot activate them. For each consuming project, separately protect project architecture, shared-skill references, agent configuration, review workflows and CI checks. Use a required check from a trusted policy context to compare the resolved skill and governing rules against an approved revision and reject unauthorized overrides. A check controlled solely by the implementation PR cannot protect itself. Record the approved revision and loaded path; do not treat mutable branch names, local state hashes or the installer's ownership guard as proof of authorization.

## Configure a GSD project

After installing the approved skills, run from the consuming project:

```sh
python3 /path/to/GeniusDevAgent/gda.py gsd configure .
python3 /path/to/GeniusDevAgent/gda.py gsd check .
```

This merges the native .planning/config.json agent_skills registrations for planner, plan checker, executor, verifier and code reviewer using global: skill references. `coding-standards-review` is registered for all five, so the standards reach planning, implementation, review and verification; the executor registers it beside architecture-memory, because it builds to the standards and does not review. Configure fills only missing review defaults — review.models.codex, review.default_reviewers and workflow.code_review_depth ("standard") — and leaves every other setting, including workflow toggles and workflow.code_review_command, untouched; an invalid depth (anything but quick|standard|deep) becomes "standard", and explicit project settings always win. Pass `--migrate` for repositories the old forced configure wrote: it turns an existing "deep" depth into "standard" and removes the executor's architecture-review and gsd-consistency-review registrations. Without the flag an existing "deep" stays. To choose the depth explicitly, pass `--review-depth quick|standard|deep` to configure; it overrides both the existing value and `--migrate`. Other project settings and unrelated skill registrations are preserved. Review the resulting diff before committing. Existing project-local aliases for these shared skills are normalized to global: references, not deleted from disk; check for shadowing copies. The command requires an existing GSD project and does not install GSD or modify its workflows. Check verifies configuration only, not actual invocation.

## GSD review roles

Use [architecture-memory](skills/architecture-memory/SKILL.md) to discover and maintain project-owned architectural decisions, rationale and approval evidence across fresh CLI sessions and GSD phases. Reviewers propose memory candidates; authorized maintainers record ratified decisions. Reuse existing project records and link them from the project entry point. Test retrieval in a fresh session without chat history. Adopt the updated shared rules through the existing approved rules workflow.

Use `architecture-review` for engineering correctness and compliance with the approved project architecture. Use `gsd-consistency-review` for whole-phase alignment: reconcile parallel research and plans against one baseline, trace producer-consumer contracts across waves, derive the earliest safe parallel schedule from real dependencies and resource constraints, and verify integrated output before releasing dependent work. Use `codex-review` for independent review-engine routing (code review today; other stages require verified integration): routine effort low, fallback to the next engine in `review.default_reviewers` when one fails. When no engine works, the PR/merge gate blocks only the merge — implementation, tests and unrelated tasks continue — while at earlier integration gates affected successors are blocked and independent work continues, per the shared prerequisite rule in [rules/core.md](rules/core.md). The only bypass is an explicit owner decision recorded in the review. Use `coding-standards-review` to load the installed standards package offline and selectively when planning, implementing, reviewing or verifying, and for the coding-standards pass: the manual review rules (`REV-009` to `REV-025`), including confirmation of the full-file cleanup the `CLEAN` rules require, applied inside the same code review at every depth and recorded as the evidence block the PR gate validates; a review without that pass does not approve the change. These roles complement one another; a code-review pass or an isolated plan approval is not a whole-plan or wave-handoff pass. The shared Workflow cost rules limit external review attempts, require low routine effort and explicit owner authorization for high effort, and forbid restarting a review loop by changing sessions or findings. The installed `codex-review/review_budget.py` launcher mechanically limits routine Codex invocations routed through it; its SQLite counter persists in shared Git metadata. It is not a security boundary or a token quota. Raw CLI calls, separate clones, old installed skills and other engines are not intercepted; reconcile earlier attempts in the existing native review record and verify the actual integration before adoption. All review stages follow the convergence rules in the Workflow cost section of the shared rules block ([rules/core.md](rules/core.md)); the [shared review playbook](skills/architecture-review/references/gsd-review-playbook.md) is an on-demand reference loaded only for the stage or topic that needs it.

Load the approved central skills at the relevant stages using the consuming project's installed GSD version and actual agent/workflow configuration. The consistency skill requires a complete plan-set review after parallel planning joins and a handoff review after each execution wave. Verify effective invocation and record gate evidence. Installation alone does not enable or enforce these gates; do not silently skip a required review when its skill is missing. See the [GSD consistency review](skills/gsd-consistency-review/SKILL.md) and [shared review playbook](skills/architecture-review/references/gsd-review-playbook.md).

## Adding a skill or agent

Add a skill as `skills/<name>/SKILL.md`. The frontmatter needs `name` (the same as the folder) and `description`. Say in the description when to use it. An opt-in GSM skill goes in `gsm/skills/` instead.

Add an agent as `agents/<name>.md` in Claude format. The frontmatter needs `name` and `description`, and may have `model` and `tools`. The Claude copy is the file as written. The Codex and Copilot copies get the name, description and body only.

Skills must not reimplement GSM logic, and nothing in the repo may hold credentials, telemetry or exports.

Then run:

```
python3 gda.py check
python3 -m unittest discover -s tests -v
ruff format --check
ruff check
```

`check` validates the frontmatter of every skill and agent and that each rule section exists. Never hand-edit installed files under your home folder; change the source and run `python3 gda.py update`.

`ruff` is the repository's formatter and linter, a development tool that `gda.py` does not depend on. Use the version `.github/workflows/ci.yml` installs; `pyproject.toml` holds its configuration. The Python files it lists under `extend-exclude` had not been touched when the coding standards were adopted and are excluded until a change touches one: that change brings the whole file into compliance and removes its exclusion. `tests/test_tooling.py` fails when an excluded file no longer matches the baseline it records.

## Required GSD PR evidence check

After adopting the approved policy and generating native GSD planning and review records, run:

```sh
python3 /trusted/GeniusDevAgent/gda.py gsd check /path/to/project
python3 /trusted/GeniusDevAgent/gda.py gsd evidence /path/to/project --base BASE_SHA --head HEAD_SHA --policy APPROVED_GDA_SHA
```

Use full commit SHAs and a checkout with the required Git history. The evidence check expects changed native REVIEW records under the existing quick/phase directory, committed PLAN/SUMMARY files, and a `## Coding standards pass` section in each final record holding one JSON evidence block. The block carries `standards_version`, `outcome`, `languages`, `files`, `automated_checks`, `manual_rules`, `cleanup`, `findings`, `missing_verification`, `exceptions` and `disposition`; its shape, and every rule the gate applies to it, are written once, in the [coding-standards-review skill](skills/coding-standards-review/SKILL.md). The gate rejects a record whose block does not parse or lacks a key of the right type, or that carries a placeholder value; whose `standards_version` is not the approved package's version, or whose `disposition` is not `pass`; that carries an `open` finding, a finding recorded as accepted without an approved exception or an approval of a kind the rule names, or a finding or a manual rule whose ID is not a rule of the package; an `outcome` that does not match the `findings` list, or a language of a reviewed file that is not in `languages`; an automated check without its version, its command, its exit status and its result, a check that passed and did not exit 0, a failed check with no finding, one that did not run with no `missing_verification` entry, or a record with neither a check nor a missing verification; an empty `manual_rules` unless the outcome is `not_applicable`; a cleanup whose counts do not match the findings, or that excludes a file for another reason than generated, vendored or third-party output without an approved exception; an exception the project's `standards-exceptions.json` did not hold at the base revision, or that covers a different rule than the entry it is attached to; and a changed file in a covered language or a CMake file, still present at the head, that is not in `files`, or that is in neither `cleanup.reviewed_in_full` nor in `cleanup.excluded`. It verifies declared engine identities (reviewer is `<engine>/<model>` with the engine listed in `review.default_reviewers` at the base revision, and different from the `implementer` engine) and revision freshness (only the final review records may change after the reviewed revision). See the [Codex review skill](skills/codex-review/SKILL.md) for frontmatter and evidence requirements. Declared identities are labels: the check does not verify that a claimed invocation really happened, that the authorship is actually independent, that every change is covered, or that the findings are truthful; actual invocation and author independence must be verified by the trusted review workflow before merge, and coverage and truthfulness remain separate gates.

For each opted-in GSD project, add a lightweight required PR check using the trusted, owner-approved GeniusDevAgent revision, not a script supplied by the candidate. Obtain target/head SHA from GitHub event metadata, fetch both histories without running candidate code, run the check with the approved policy SHA, and require its status in branch protection. Use a least-privilege read-only credential if the private central repository must be fetched. Do not expose credentials to candidate code or execute candidate scripts from a privileged workflow. Run the check before expensive builds where the project workflow permits. Policy/config-only, planning-only or documentation-only exceptions require an explicit trusted owner-approved workflow; never infer an exception from candidate labels or filenames. Do not enable a mandatory check until the consuming project's native GSD artifact conventions and real invocation have been tested. The installer distributes skills; it cannot activate GitHub rulesets.

A GitHub Codex reviewer may independently inspect the committed planning artifacts, actual diff and trusted architecture baseline, challenge the findings and flag missing/stale/false evidence. Its review is supplemental, not a substitute for the deterministic required check or a verified independent approval. Verify the app is enabled for the repository and its actual trigger/identity before relying on it.
