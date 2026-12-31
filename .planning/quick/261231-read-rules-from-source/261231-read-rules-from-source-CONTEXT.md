# Context and decisions: 261231-read-rules-from-source

<project_facts>
- GeniusDevAgent is the source of the shared rules. `rules/core.md` holds the rules for every repository and `rules/cpp.md` the C++ rules. `gda.py rules add <project>` renders a managed block from them into a consuming project's `AGENTS.md`, pinned to a commit and a content hash.
- Claude Code reads `CLAUDE.md` and expands the `@file` imports it finds there. `gda.py` writes that same import, `@AGENTS.md`, into a consuming project's `CLAUDE.md`. Codex, Copilot and Cursor read `AGENTS.md`. Codex 0.177.3 does not expand an `@file` import in `AGENTS.md`: seen live on 2026-12-31, the model's context held the raw line and not the imported text.
- The managed block this repository carried in its own `AGENTS.md` was written at commit `4c8a9af` on 2026-11-26. `rules/core.md` changed nine times up to 2026-12-19, the last of them `e5974b3`, and gained 32 lines and lost none: the architecture-memory rule, the Workflow cost section, the File editing section and "When to ask the owner". None of that reached an agent through the block.
- `gda.py rules check .` passed throughout, because it compares the text of the block with the hash in its own marker, and that text never changed. Only `--latest` compares the commit in the marker with the checkout, and it says that the block is behind.
- No test, no CI job and no installer code depended on the block being in this repository's `AGENTS.md`. The fleet updater treats a repository without the marker as unmanaged and skips it.
- This repository has no `.planning/config.json` on `main`. The same was recorded on 2026-12-10 in the summary of quick task `261210-l00`.
</project_facts>

<decisions>

## Owner decisions (2026-12-31)

**Date:** 2026-12-31. **Source:** the owner's message that begins "Go, with the following conditions", second item. **Scope:** how GeniusDevAgent gives its own agents its rules.

- [DIRECTED] Fix it in a separate pull request. Do not simply refresh the managed block and add a CI gate that requires repeated refreshes.
- [DIRECTED] GeniusDevAgent is the canonical source of its rules. Its own agents consume them directly from the repository and not through a stale generated copy.
- [DIRECTED] `AGENTS.md` requires agents to read the applicable local rules before starting work.
- [DIRECTED] Verify rule loading in fresh Claude Code and Codex sessions and after context compaction.
- [DIRECTED] Preserve version-pinned managed blocks for consuming repositories and the trusted-base review requirements for policy changes. Investigate self-adoption of the existing GSD configuration and evidence checks. Prefer existing mechanisms over new scripts, tools, gates and duplicated documentation. Add the minimum regression tests.
- The same message asks for native editing tools, no unfinished implementation, routine decisions made without asking, and no wider scope for PR #37.

## Orchestrator decisions

Each was made without asking, as the message directs. The evidence is in the summary.

### D1. The instruction stands in `AGENTS.md` itself

One bullet, first in the list: read `rules/core.md` from the working tree before any task and follow it as written, read `rules/cpp.md` as well when a task adds, changes or reviews the C++ rules, and read them again when work resumes after a context reset. The alternative was an import of the rule file from `AGENTS.md`. Codex does not expand one, so the instruction would have reached nobody there.

### D2. `CLAUDE.md` imports `rules/core.md`

The instruction alone gave Claude Code the rules late. In nine fresh sessions given a task, each read the file before its first change and only at its third to seventh step, after it had grepped and read the files of the task. A session that was asked not to use a tool, and an agent that a session started, held the instruction and not the rules.

Claude Code expands an import. One line in the two-line `CLAUDE.md` gives every session, and every agent it starts, the rules from the working tree as they are, with no step of its own. It is the mechanism `gda.py` already writes into consuming repositories. A hook would need a tracked settings file and a command for every platform. A CI job cannot load anything into a session.

### D3. The bullet asks for the read in Claude Code too

In the sessions measured, with the rules only given to a session, two of them were followed less often. Of 14 Claude Code sessions that changed a file, 7 left a runnable check behind, where 7 of 8 did after reading the file. 8 of 14 reviewed the diff before reporting, where 6 of 8 did. Every session put the fix in the shared function and used a native editing tool, whichever way it had the rules. The sessions differ in more than their wording, and the counts do not show that the read is the cause.

The bullet therefore asks for the read even where the text is already in the context. Claude Code is given the file and asked to read it. In 12 sessions with that clause, 3 read the file, 9 left a check and 10 reviewed the diff. The samples are small and the counts are not proof. The clause costs one read of a small file when a session obeys it. It is true for both CLIs, and it keeps the bullet the same instruction for every agent.

### D4. No hook, no CI job and no guard in the installer

The two tests run in the suite that CI already runs. A guard that refused to write a block into this repository would be code in a policy file, with a test of its own, for a case the tests already fail.

### D5. The first wording of the bullet is kept

A stronger wording was tried: "before any other step" and "before you read or change anything else". In four Claude Code sessions all four said they would read the rules first and none read them as its first action. In two Codex sessions the read was the first action, as with the first wording. The gain was within the noise of four runs, so the first wording stays.

### D6. `rules/cpp.md` is not imported

The bullet makes that read conditional on the task. The file is about fourteen thousand characters, and this is a Python repository.

### D7. Nothing changes for consuming repositories

`gda.py rules add`, `rules update` and `rules check` are untouched. The bullet of `AGENTS.md` that requires the trusted base policy to review changes, and independent owner approval, is untouched.

### D8. A review is held to the trusted base policy

The bullet says to follow the working tree's rules as written, and the import gives a Claude Code session that text without its asking. On a branch that changes `rules/core.md`, a session reviewing that branch then holds rules that are not approved yet. The bullet that follows already requires the trusted base policy to review changes. The first independent review found that the two bullets leave their precedence to be inferred, and the finding holds. One sentence was added to the new bullet: when you review a change, the trusted base policy governs any conflict with the working tree. The instruction is pinned word for word, so the sentence cannot be dropped quietly.

</decisions>

## Self-adoption of the GSD configuration and the evidence checks

Investigated on 2026-12-31 as the owner directed. Nothing was changed.

- `gda.py gsd check .` exits 1 on this repository: it expects a project-local `.planning/config.json`, and no revision of `main` has one. `gsd configure` has the same precondition.
- `gda.py gsd evidence` reads `review.default_reviewers` from the base revision. Without it the gate refuses every record: on PR #37 it exits 1 with "reviewer engine not in base review.default_reviewers". The same record passes that check when the base holds a configuration that names the reviewer.
- The pull request that adds the configuration cannot pass the gate itself. Without a review record the gate says that none is committed; with one, the base has no reviewers.
- Nothing runs the gate on this repository today. `ci.yml` runs the suite, `gda.py check` and the secret scan. PR #37 adds ruff. The ruleset requires no status check. A step in the candidate's own workflow would run the candidate's `gda.py`, which certifies itself. The README requires the check to run from the approved revision.
- From the day the check is required, every pull request needs a GSD task folder and an independent review record. Any commit after the reviewed revision that changes anything but a final review record voids the approval. PRs #34, #32, #26 and #25 carry no GSD records.

What adoption would take, in order, after PR #37 and PRs #32 and #34 merge:

1. A pull request that adds `.planning/config.json` and nothing else. It is a policy change, it needs the owner's approval, and it is exempt from the gate, because no pull request can pass the gate until it merges.
2. A workflow that runs the gate from the approved revision of `main`, and not from the candidate's files, advisory on one pilot pull request first.
3. The owner makes that check required in the ruleset. Only an administrator can.

This is the owner's decision. It is a policy change with a cost on every later pull request.

## Open items

- The owner approves this pull request. It changes `AGENTS.md`, which is policy.
- Whether this repository adopts its own GSD configuration and evidence checks. Above.
- In the sessions measured, two rules were followed less often by a Claude Code session that had only been given the rules than by one that had read them. The counts are small and grouped, so they do not show that the read is the cause. The clause in the bullet asks for the read. The sessions ran on the models configured on one machine, and Cursor and Copilot were not tried.
