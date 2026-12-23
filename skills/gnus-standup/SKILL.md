---
name: gnus-standup
description: Generate daily engineering standup with human and AI contributions.
disable-model-invocation: true
---

Generate today's standup from Git, GSD and LLM session history.
Return Markdown in a single fenced text block.

## Platform adapters

LLM session history behaves differently per host. Before gathering
data, read the adapter for your host — a sibling file in this skill's
directory:

- VS Code GitHub Copilot → `copilot.md`
- Claude Code → `claude.md` (if present)

Adapter rules override generic data-gathering methods, but must follow
the shared evidence and reporting rules below.
If no adapter exists for your host, follow the generic rules and flag
data-quality gaps in the report instead of guessing.

Structured pairing (provisional): the fenced text block governs the
report format only. Follow `presentation.md` for the paired record,
the local preview and the consent rules; worked examples live in
`examples/`.

## [Project / Module] — YYYY-MM-DD
- Completed:
- Human contributions:
- AI contributions:
- Active human hours:
- AI execution hours (including unattended):
- Concurrent projects:
- Delivery and verification:
- Unlogged human work (self-reported):
- Next / blockers:

Limit each project to 150 words. Consolidate related tasks.
Omit routine operations, technical minutiae, file inventories
and promotional language. Distinguish planning from implementation
and local work from delivered functionality.

Label hours as measured, self-reported or estimated, and state the
evidence for estimates. If evidence is insufficient, ask the user to
confirm; otherwise report unknown, not zero. Do not default to an
eight-hour workday or count elapsed session time as active work.
Distinguish active human time, AI execution and its unattended subset.
Do not infer human participation or decision ownership from command
names or session duration. Attribute contributions and architectural
decisions only when supported by records or user confirmation;
otherwise leave attribution unknown. Never invent contribution
percentages or double-count time.

Include a brief daily total when multiple projects are involved.
Label totals as partial when any contributing hours are unknown.

Include an "Unlogged human work (self-reported):" line for manual
work invisible to Git, GSD and session logs — CI machine maintenance
(e.g. Xcode updates), store releases (TestFlight), manual CI
re-dispatch, hand-run pushes. Ask the user to confirm or fill it;
never estimate hours for it. Omit the line only when the user
confirms there was none.

End multi-project reports with a short data-quality note stating
what the available sources could not observe.

## Commit attribution

A repo's git log records every actor on every host, not only the
person this report covers. Before deriving hours from commit
timestamps:

- Split each repo's daily commits into user-attributed and
  unattributed clusters. Attribution evidence: commits landing inside
  or bracketing interaction the user participated in; a git author
  matching the user (weak — agents also commit under the user's
  identity); the user's confirmation.
- Derive human hours only from the user-attributed cluster's span,
  labeled as estimated.
- Report unattributed commits as one visibility line per repo:
  "N commits HH:MM–HH:MM, no user interaction behind them, split
  unknown, hours not counted." Never fold their span into hours —
  if a slice is unobservable, its hours are unknown, not a
  discounted span.
- A day that only lands work designed and counted on an earlier day
  (sync, install, rebase) counts mechanical minutes; the design
  hours stay with their origin day.
