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

Structured pairing (provisional): the fenced text block rule above
governs the report format only — it does not exempt the host from
`presentation.md`. The paired structured record, the local preview and
the consent rules all require `presentation.md`; worked examples live
in `examples/`.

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
