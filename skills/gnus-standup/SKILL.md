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

Adapter rules override the generic rules below for data gathering.
If no adapter exists for your host, follow the generic rules and flag
data-quality gaps in the report instead of guessing.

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

Report measured, self-reported or estimated hours explicitly.
Never invent contribution percentages or double-count time.

Include a brief daily total when multiple projects are involved.

Report human hours as measured, self-reported or estimated.
Include the evidence supporting the estimate. Do not default
to an eight-hour workday. Quantify AI execution and unattended
time separately. Attribute architectural decisions to the
person who made them.

Include an "Unlogged human work (self-reported):" line for manual
work invisible to Git, GSD and session logs — CI machine maintenance
(e.g. Xcode updates), store releases (TestFlight), manual CI
re-dispatch, hand-run pushes. Ask the user to confirm or fill it;
never estimate hours for it. Omit the line only when the user
confirms there was none.

End multi-project reports with a short data-quality note stating
what the available sources could not observe.