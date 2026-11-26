# GeniusDevAgent

Source repo for shared GNUS skills, agents and rules. `gda.py` (Python 3.9+, standard library only) installs them into the user-level folders that Claude Code, Codex and Copilot read.

- Layout: `skills/`, `gsm/skills/` (opt-in), `agents/`, `rules/`, `tests/`.
- Test: `python -m unittest discover -s tests -v`. Tests use a temp home and project, never your real ones.
- Validate the repo: `python gda.py check`.
- Never hand-edit installed files under your home folder; change the source and run `python gda.py update`.
- Agents use `name`, `description`, and optionally `model` and `tools` in Claude format.
