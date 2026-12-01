---
name: codex-review
description: Use when a GSD code review must run through the Codex CLI (for example gpt-6.2-astra) instead of the session model, when agent_skills injects codex-review into gsd-code-reviewer, or when a review reports CODEX_REVIEW_BLOCKED.
---

# Codex review

Codex writes the review. You run it, check each finding against the code and write the GSD output. If Codex cannot run, the review stops and a person decides: retry, bypass once with the default model, or stop. A bypass only happens when that person chose it.

## Settings

- Model: `node "$HOME/.claude/gsd-core/bin/gsd-tools.cjs" query config-get review.models.codex --raw`. If that fails or prints nothing, use `gpt-6.2-astra`.
- Effort: `low`.

## As the GSD reviewer (gsd-code-reviewer)

1. **Bypass check.** `BYPASS=$(git rev-parse --git-path codex-review-bypass)`. If that file exists, read the reason in it, delete the file (a bypass covers one run), review the files yourself the way your agent normally does, and add `reviewer: default (codex bypassed: <reason>)` to the REVIEW.md frontmatter. Skip the steps below.
2. **Preflight.** `command -v codex && codex login status`. A failure means blocked.
3. **Run Codex** from the repo root, with the prompt on stdin. Give the command up to 10 minutes.

   ```bash
   OUT=$(mktemp)
   codex exec --ephemeral -m "$MODEL" -c model_reasoning_effort="low" \
     -s read-only --skip-git-repo-check -o "$OUT" - < "$PROMPT_FILE"
   ```

   The prompt has these parts, in order:
   1. The files to review, one path per line, and `diff_base` when the config gives one.
   2. "The engineering practices in AGENTS.md and the project rules in CLAUDE.md are the review criteria. Read both before the code."
   3. The review depth from the config.
   4. "Output one finding per item: severity (critical, warning or info), file:line, the rule it breaks (the AGENTS.md or CLAUDE.md heading, or 'correctness'), the problem, the fix. Output nothing else."

   A non-zero exit, a timeout or an empty `$OUT` means blocked.
4. **Write REVIEW.md.** Check every Codex finding against the code. Keep the ones that hold, in your normal REVIEW.md format, and drop the rest. Add `reviewer: codex/<model>` to the frontmatter. Findings you add yourself go under a `## Reviewer additions` heading.

**Blocked:** write REVIEW.md with frontmatter `status: blocked`, `reviewer: codex/<model>` and zero finding counts. The body gives the failing command, its error, and the two ways forward: fix Codex and rerun, or bypass once. Make `CODEX_REVIEW_BLOCKED: <reason>` the first line of your reply. Do not review the code yourself.

## As the main session (when a review reports CODEX_REVIEW_BLOCKED or status: blocked)

Ask the user with AskUserQuestion, stating the reason:

| Option | What you do |
|---|---|
| Fix Codex and retry | Tell them what to fix (install, `codex login`, model name), then rerun the same review command. |
| Bypass once with the default model | Write the reason and the time to the file at `git rev-parse --git-path codex-review-bypass`, then rerun the same review command. |
| Stop | Leave the blocked REVIEW.md in place and stop. |

Without a way to ask (a headless run or no AskUserQuestion tool), stop and report the reason. Do not write the bypass file.

## Wiring a repo

First give the repo the shared practices: `gda.py rules add <repo> --sections core,cpp` (or `core` for a repo that is not C++). That writes them into `AGENTS.md`, which Codex reads on every run and Claude Code reads through `@AGENTS.md`, so planning, execution and this review use the same rules.

Then, in the repo's `.planning/config.json`:

```json
"agent_skills": { "gsd-code-reviewer": ["global:codex-review"] },
"review": { "models": { "codex": "gpt-6.2-astra" }, "default_reviewers": ["codex"] }
```

Add one line to the repo's CLAUDE.md so the main session loads this skill when a review reports blocked. Every machine that runs GSD for the repo needs `gda.py install`, the Codex CLI and a `codex login`. If the skill is not installed, GSD skips it with only a stderr warning and reviews with the default model.
