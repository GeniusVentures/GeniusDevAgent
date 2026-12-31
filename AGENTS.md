# GeniusDevAgent

Source repo for shared GNUS skills, agents and rules. `gda.py` (Python 3.9+, standard library only) installs them into the user-level folders that Claude Code, Codex and Copilot read.

- Read the rules before any work. This repository is the source of the shared rules, and it keeps no copy of them here. Before starting any task in it, read `rules/core.md` from the working tree and follow it as written, even where its text is already in your context; read `rules/cpp.md` as well when a task adds, changes or reviews the C++ rules. Read them again when work resumes after a context reset. When you review a change, the trusted base policy governs any conflict with the working tree.

- Layout: `skills/`, `gsm/skills/` (opt-in), `agents/`, `rules/`, `tests/`.
- Test: `python -m unittest discover -s tests -v`. Tests use a temp home and project, never your real ones.
- Validate the repo: `python gda.py check`.
- Never hand-edit installed files under your home folder; change the source and run `python gda.py update`.
- Agents use `name`, `description`, and optionally `model` and `tools` in Claude format.
- Treat this repository as the canonical source of shared review policy. Submit policy changes separately from the implementation they govern. Use the trusted base policy to review changes, require independent owner approval, and never weaken review enforcement within an implementation PR. See README.md for branch protection and consumer adoption requirements.
