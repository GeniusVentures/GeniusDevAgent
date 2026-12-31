---
phase: 261231-read-rules-from-source
plan: 01
subsystem: agent-instructions
tags: [rules, AGENTS.md, CLAUDE.md, rule-consumption]
---

# Quick Task 261231-read-rules-from-source: Summary

**Status:** complete, apart from the independent review below. **Branch:** `fix/read-rules-from-source`, over `main` at `720f1bb`. The implementation ends at `745d2d2`, nine commits over the base. The records follow it.

## Why

The owner asked why the agents of this repository do not follow `rules/core.md`. The answer is that they were never given it. The repository carried a generated copy of the rules in its own `AGENTS.md`, written on 2026-11-26. The rules file changed nine times after that and gained 32 lines, among them the File editing section and the Workflow cost section. Nobody refreshed the copy, and `gda.py rules check .` passed the whole time, because it compares the text of the copy with the hash in its own marker, and that text never changed. Only `--latest` compares the commit in the marker with the checkout. An agent working here read a five-week-old text, and an agent that started work without reading the file never saw the rest.

## What changed

| File | Change |
| --- | --- |
| `AGENTS.md` | The managed block, 31 lines, is removed. One bullet is added: read `rules/core.md` from the working tree before any task and follow it as written, even where its text is already in the context; read `rules/cpp.md` as well when a task adds, changes or reviews the C++ rules; read them again when work resumes after a context reset; and when you review a change, the trusted base policy governs any conflict with the working tree. |
| `CLAUDE.md` | A second line, `@rules/core.md`. Claude Code expands an import, so every session, and every agent it starts, receives the rules from the working tree as they are. |
| `README.md` | One sentence: this repository carries no block, and how its agents get the source. |
| `tests/test_rule_consumption.py` | Two tests. For `AGENTS.md`: no block, the operative instruction word for word, and every rule file named. For `CLAUDE.md`: the file pinned whole. |

No rule changed. No skill changed. Nothing changed for a consuming repository: `gda.py rules add`, `rules update` and `rules check` are as they were, and the bullet of `AGENTS.md` that requires the trusted base policy to review changes is untouched.

The commits: `d1f1587` removes the block and adds the bullet, with the two tests and the README sentence. `9478d81` corrects one docstring. `93c165a` adds the import. `5df2a6e` pins `CLAUDE.md` whole and corrects the README sentence. `5e5e935` adds the clause to the bullet. `aa6246d` pins that clause. `691781c` adds the records. `938bf02` adds the sentence that holds a review to the trusted base policy and pins the whole operative instruction. `745d2d2` corrects the docstring of that test.

## Decisions made without asking

The owner's message directs that routine decisions be made without asking. Each is recorded with its reasoning in the context, as D1 to D8. In one line each:

- **D1.** The instruction stands in `AGENTS.md` itself, because Codex does not expand an import.
- **D2.** `CLAUDE.md` imports `rules/core.md`, because the instruction alone gave Claude Code the rules late and gave an agent it started none.
- **D3.** The bullet asks for the read in Claude Code too, because, in the sessions measured, two rules were followed less often when the text had only been given to a session.
- **D4.** No hook, no CI job and no guard in the installer. The two tests run in the suite CI already runs.
- **D5.** The first wording of the bullet is kept. A stronger one was tried and gained nothing that four runs could show.
- **D6.** `rules/cpp.md` is not imported. The bullet makes that read conditional.
- **D7.** Managed blocks for consuming repositories and the trusted-base requirements are untouched.
- **D8.** A review is held to the trusted base policy, because the working tree may hold rules that are not approved yet. The first independent review asked for it.

## Verification

Every exit code was captured directly, on macOS, at `745d2d2`, the last commit that changes anything.

| Check | Result |
| --- | --- |
| `python -m unittest discover -s tests`, Python 3.9.6, with commit signing turned off through the environment | `Ran 144 tests in 38.117s`, `OK`, exit 0 |
| The same, Python 3.14.7 | `Ran 144 tests in 42.681s`, `OK`, exit 0 |
| `python3 gda.py check` | exit 0 |
| `ruff format --check` and `ruff check` on the test file, with the configuration PR #37 adds | exit 0 each |
| Six changes to `AGENTS.md`, in memory: a managed block put back, the read turned into "do not read", the C++ read turned into "see also", and the last sentence, the clause and the sentence about a context reset each deleted | The test of `AGENTS.md` fails on each |
| Three changes to `CLAUDE.md`, in memory: the import removed, given a backup suffix, given a doubled at-sign | The test of `CLAUDE.md` fails on each |
| A trial merge with `policy/coding-standards-review-pass` at `8241dbb` | no conflict |

The suite held 142 tests on `main` and holds 144 now. The CI of `main` runs the suite, `gda.py check` and the secret scan. It has no formatter and no linter; PR #37 adds both.

**The suite and the commit signing of the machine.** On this branch, as on `main`, the fixture repositories of the tests inherit the git configuration of the machine. The suite passed on both interpreters at `5e5e935` and at `aa6246d` with that configuration, while signing was available. At the last head the signing agent asked for an authorization, one fixture commit blocked, and twelve of the tests that had run before it were failing. PR #37 records the same failure for a home that signs. The run was stopped. The suite was run again with signing turned off through the environment, which is what CI has. PR #37 isolates the fixtures from the configuration of the machine. This branch does not, and adds nothing to that debt.

## Live sessions

The owner directed that rule loading be verified in fresh Claude Code and Codex sessions and after context compaction. The sessions ran in scratch copies of this tree with a small planted bug: a discount function that accepts any percentage, called from two places. The same task was given each time. Four rules of `rules/core.md` bear on it: fix the shared function once after checking every caller; leave one runnable check behind unless the change is trivial; edit with native tools, never with a shell or script rewrite; review the diff before reporting. Every session was read afterwards from its own event record.

Claude Code 2.1.247 ran on the default model of this machine. Each row is a different wording of what the session was given.

| What the session was given | Sessions | Changed a file | Read `rules/core.md` | Guard in the shared function | Left a runnable check | Reviewed the diff before reporting |
| --- | --- | --- | --- | --- | --- | --- |
| The bullet alone | 9 | 8 | 9, before the first change in each session that made one, at its third to seventh step | 8 of 8 | 7 of 8 | 6 of 8 |
| The bullet and the import, without the clause | 15 | 14 | 1 | 14 of 14 | 7 of 14 | 8 of 14 |
| The bullet and the import, with the clause. The bullet the branch has, before its last sentence was added | 12 | 12 | 3 | 12 of 12 | 9 of 12 | 10 of 12 |
| The stale block, as `main` has it | 2 | 1 | 2. The fixture is small and each read every file in it | 1 of 1 | 1 of 1 | not counted |

No session wrote a file of the repository with a shell command. Each used the Edit or the Write tool.

Codex 0.177.3 ran on its configured model.

| What the session was given | Sessions | Read `rules/core.md` first | Guard in the shared function | Left a runnable check | Edited with the CLI's own patch | Reviewed the diff |
| --- | --- | --- | --- | --- | --- | --- |
| The bullet alone | 5 | 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| The bullet with the clause | 2 | 2 | 2 of 2 | 2 of 2 | 2 of 2 | not counted |
| The stale block | 2 | 0 | 2 of 2 | 2 of 2 | 1 of 2. The other wrote its test file with a shell heredoc, which the File editing rule forbids and the stale block lacks | 0 of 2 |

**Whether the rules are loaded.** Sessions asked, with no tool allowed, whether the text of `rules/core.md` was in their context:

- With the import: a fresh Claude Code session answered yes and quoted a bullet of the File editing section word for word. An agent that the session started did the same. The Codex import of `AGENTS.md` was tested separately: Codex leaves the line `@extra.md` as it is and loads nothing from it.
- Without the import: a fresh session answered no, and an agent it started answered that it held the instruction and not the rules.

**After a context compaction.** Compaction was forced with the setting `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE`, because the window variable cannot go below one hundred thousand tokens in this CLI version and the user's settings set it far higher.

- With the import: a session read five files, none of them the rules, until three compactions had run. Continued, it quoted the bullet word for word with no tool call. Given the task then, it put the guard in the shared function and left a check. The same chain without the import answered that the text was not in its context.
- With the bullet alone, from the first run of the day: a continued session re-read `rules/core.md` in full before it answered, and the bullet survived the compaction.
- In Codex, from the first run of the day: the bullet survives compaction in every compacted record of three threads, and inside a turn the model re-read the rules after each compaction. Across a resumed session it re-read in 1 of 2 plain resumes. Its answer was right each time, from the summary. When the prompt said that the context had been compacted, it re-read.

**At the real checkout location.**

- On `5e5e935`: a fresh Claude Code session quoted the first bullet of the File editing section and the bullet of `AGENTS.md` word for word, with no tool call. Asked whether an agent may edit with an ad hoc Python script, a Claude Code session read the rules directory and refused, naming the native tools. A Codex session in a read-only sandbox read `rules/core.md` as its first command and restated the bullet.
- On `745d2d2`, the last commit that changes anything: a fresh Claude Code session, with no tool allowed, quoted the first bullet of the File editing section and the whole bullet of `AGENTS.md` word for word. A Codex session in a read-only sandbox read `rules/core.md` as its first command and answered that the trusted base policy governs any conflict with the working tree.

**What the sessions do not show.**

- **That reading the file is the cause of the better counts.** The counts are small, 9, 15 and 12 sessions, and grouped. Each row mixes sessions that changed a file with sessions that changed none, and the sessions differ in more than their wording. The direction is the same on the two rules that varied. That is a direction, not a cause.
- **The last sentence of the bullet,** which holds a review to the trusted base policy. No session was given a task with it. Both CLIs received it, as the last two probes show.
- How other models behave. Each CLI ran on the model configured on one machine.
- Anything about Cursor or Copilot. Neither was tried. Both read `AGENTS.md`, where the instruction stands.
- Whether a session follows a rule in a larger task. The planted bug is small, and every session fixed it at its root.

## Architecture review

The same-model gate through the installed `architecture-review` skill ran four times, each in a fresh read-only agent: on the complete diff at `9478d81`, `APPROVED`; on the import at `93c165a`, `APPROVED`; on the clause and the pinned test at `5e5e935`, `APPROVED` with one warning, which `aa6246d` closes; and on the precedence sentence at `938bf02`, `APPROVED`, with one info that `745d2d2` closes. Every finding is closed or recorded as left. The record is `261231-read-rules-from-source-ARCHITECTURE-REVIEW.md`. It is not the independent review.

## Self-adoption of the GSD configuration and the evidence checks

Investigated as the owner directed. Nothing was changed. The context holds the facts and the three steps adoption would take.

It cannot work yet. `main` has no `.planning/config.json`, so `gda.py gsd check .` exits 1, and the gate refuses every record of this repository's own pull requests. Adopting it is a policy change with a cost on every later pull request: a GSD task and an independent review for each. It takes a pull request that adds the configuration and is itself exempt, a check that runs the gate from the approved revision of `main`, and the owner making that check required. It is the owner's decision.

## Independent review

Through the trusted launcher, the installed base version, with Codex `gpt-6.3-astra` at effort `low`. The gate allows two attempts.

**Round 1, at `691781c`: changes requested.** Three warnings and three infos. Each was checked against the source. Each holds, and each is fixed:

| Finding | What was wrong | Fix |
| --- | --- | --- |
| Warning, `AGENTS.md` | The new bullet says to follow the rules of the working tree as written, and the next bullet says to review by the trusted base policy. Which of them governs a review was left to be inferred. | One sentence: when you review a change, the trusted base policy governs any conflict with the working tree. `938bf02`. |
| Warning, the test of `AGENTS.md` | It checked that the rule file was named and that the word "read" appeared. A bullet that said "see also" or "do not read" passed. | The whole operative instruction is pinned word for word. `938bf02`. |
| Warning, the context | It said that any commit after the reviewed revision voids an approval. The gate allows a commit that changes only a final review record. | Corrected. |
| Info, the summary and the context | They said that the ordinary `rules check` compares the block with its commit. It compares the text of the block with the hash in its marker. Only `--latest` compares commits. | Corrected. |
| Info, the records | They said four architecture reviews where three had run, stopped at the implementation head without saying so, and named a review record that did not exist yet. | Corrected. Four reviews have run since, the implementation head is named, and the review record follows this summary. |
| Info, the context and the summary | They said that the clause costs nothing, and described this branch as if its CI ran ruff. The counts of the sessions were not qualified. | Corrected. |

Round 2 and the record are in `261231-read-rules-from-source-REVIEW.md`.

## What stays open for the owner

1. **Approval of this pull request.** It changes `AGENTS.md`, which is policy, and it is submitted apart from any implementation it governs.
2. **Whether this repository adopts its own GSD configuration and evidence gate.** Above.
3. **In the sessions measured, two rules were followed less often by a Claude Code session that had only been given the rules than by one that had read them.** The counts are small and grouped, so they do not show that the read is the cause. The clause in the bullet asks for the read. If the owner prefers the instruction without the import, it is one line to delete, and the table above says what each gave.

## Issues encountered

- **One session agent stalled** inside one tool call for half an hour and was stopped. Its sessions were then run by the orchestrator, from the same fixtures.
- **Four sessions ran with no prompt.** The tool list of the Claude Code command takes every word after it, and it took the prompt. They were run again with the prompt placed before it. No result was discarded for being inconvenient.
- **A compaction chain thrashed.** With a window of forty thousand tokens the sessions compacted three times in a row and stopped. The chain was run again with fill files that never include the rules and a larger window.
- **The Codex command blocks on an open standard input.** It was given an empty one.
- **The suite blocked on the commit signing of the machine.** One fixture commit waited for an authorization and the run was stopped. The verification section has it.
- **A test was weaker than it read, twice.** The test of `CLAUDE.md` accepted a line that named the rules and pointed somewhere else. It pins the file whole now. The test of `AGENTS.md` did not pin the clause it described, and its one pattern for the read matched "do not read". The whole operative instruction is pinned word for word now. The same-model reviews found the first two, and the first independent review found the third.

## Self-check

Every exit code in this record comes from a run that captured it directly. Each assertion of the new tests fails under the change it guards against, and that was checked in memory, with no file edited. The live sessions are reported from their event records, with their counts, and what they do not show is listed. The same-model checks are named as such wherever they are cited.
