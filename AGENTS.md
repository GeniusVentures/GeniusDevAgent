# GeniusDevAgent

Source repo for shared GNUS skills and agents. rulesync generates them into the user-level folders that Claude Code, Codex, Copilot and Cursor read (Cursor has no folder of its own; see `docs/tool-paths.md`).

- Node 24 (see `engines` in `package.json`). rulesync is pinned to an exact version; do not float it.
- Test: `npm test`. Tests run generation against a temp home, never your real one.
- Skills and agents live in `.rulesync/`. Never hand-edit generated files under your home folder; change the source and run `npm run generate`.
- Agents use `name`, `description` and a `claudecode:` section for model and tools, never top-level `tools` or `model`.
