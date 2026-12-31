---
phase: quick-261231-read-rules-from-source
plan: 01
type: execute
wave: 1
depends_on: []
files_modified:
  - AGENTS.md
  - CLAUDE.md
  - README.md
  - tests/test_rule_consumption.py
requirements: [agents-receive-the-rules-from-the-source]
status: complete
---

# Quick Task 261231-read-rules-from-source: Plan

**Given** this repository is the source of the shared rules and carried a generated copy of them in its own `AGENTS.md`, which went stale,
**when** an agent starts any task in it,
**then** the agent has the rules from `rules/` as they are in the working tree, before any work.

## Task boundary

One change to how this repository gives its own agents its rules. No rule changes. No change to the managed block that consuming repositories receive. No change to any review requirement.

## Tasks

### Task 1: `AGENTS.md`

- [x] Remove the managed block.
- [x] Add one bullet: read `rules/core.md` from the working tree before any task and follow it as written, even where its text is already in the context; read `rules/cpp.md` as well when a task adds, changes or reviews the C++ rules; read them again when work resumes after a context reset; and hold a review to the trusted base policy where it conflicts with the working tree.

Acceptance:

- AC1: A fresh Codex session given a task reads `rules/core.md` before it touches any other file.
- AC2: A fresh Claude Code session receives the bullet word for word.

### Task 2: `CLAUDE.md`

- [x] Import `rules/core.md` beside `AGENTS.md`.

Acceptance:

- AC3: A fresh Claude Code session, and an agent it starts, hold the text of `rules/core.md` without a tool call.
- AC4: After a context compaction the same holds.

### Task 3: `README.md`

- [x] One sentence that says this repository carries no block and how its agents get the source.

### Task 4: `tests/test_rule_consumption.py`

- [x] For `AGENTS.md`: no block, the operative instruction word for word, and every rule file named.
- [x] `CLAUDE.md` is pinned whole, with both imports.

Acceptance:

- AC5: Each assertion fails under the change it guards against.

## Verification contract

- `python -m unittest discover -s tests -v` and `python3 gda.py check` at the head.
- Each new assertion against its change, in memory: the bullet deleted, the sentence about a context reset deleted, the import removed or pointed elsewhere.
- Live sessions in scratch copies of this tree, in both CLIs, with a small planted bug: whether the rules are read, and whether they are applied.
- The same-model architecture gate through the installed skill, on the complete diff and on each delta after an approval.
- One session of each CLI at the real checkout location, on the head.

## Out of scope

- Whether this repository adopts its own GSD configuration and evidence gate. Investigated and recorded in the context and the summary. It is a policy change and the owner's decision.
