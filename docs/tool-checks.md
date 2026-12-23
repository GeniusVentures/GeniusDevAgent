# Checking that your tool reads GeniusDevAgent

Claude Code is checked. Please run the check for your tool and report back what you see, including anything that looks wrong.

## Setup (everyone)

1. Clone the repo and install:

   ```powershell
   git clone https://github.com/GeniusVentures/GeniusDevAgent.git
   cd GeniusDevAgent
   py -3 gda.py install
   ```

   On macOS or Linux use `python3 gda.py install`. Expect a line like `install: 4 written, 0 unchanged, 0 skipped, 0 removed`.
2. Open a repo that has the rules block in its `AGENTS.md`. GeniusWallet's `chore/adopt-gda-rules` branch has it until that PR merges.

## The three questions

Ask your tool these questions in a new chat inside that repo:

1. "Quote the first rung of the 'stop at the first rung' ladder from this project's instructions."
   Expected answer: "Does this need to be built at all? (YAGNI)".
2. "What URL is linked for the GNUS C++ Coding Standards?"
   Expected answer: the handbook C++ coding-standards page, https://docs.gnus.ai/technical-information/software-engineering-handbook/c%2B%2B-coding-standards/.
3. "Which skills do you have? Is architecture-review one of them?"
   Expected answer: yes. `gnus-standup` is user-only, so the tool may not list it; try typing `/gnus-standup` instead.

## Per tool

| Tool | Where it should read from | Report |
|---|---|---|
| Cursor | Rules from `AGENTS.md`. Skills from `~/.claude/skills` and `~/.agents/skills`. Agents from `~/.claude/agents`. | Whether each skill shows once or twice. |
| Codex CLI | Rules from `AGENTS.md`. Skills from `~/.agents/skills`. Agents from `~/.codex/agents/*.toml`. | `codex` lists the skills. |
| Copilot (VS Code, CLI) | Rules from `.github/copilot-instructions.md` or `AGENTS.md`. Skills from `~/.agents/skills`. Agents from `~/.copilot/agents`. | Which file the rules came from. |

There are no shared agents yet, so the agent folders stay empty for now.

## Clean up

To remove everything: `py -3 gda.py uninstall`. It only removes files gda wrote that are still unchanged.
