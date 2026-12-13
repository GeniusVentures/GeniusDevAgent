# gnus-standup — structured pairing (presentation only)

PROVISIONAL and presentation-only. This file defines how a host pairs the
gnus-standup Markdown report with a structured record. It defines no
transport, endpoint, CLI command or wire schema, and none may be invented
here. The wire schema and transport are Justin's (GSM #46, gsm-client R2
upload); invocation and shared tooling are Ken's (GDA #19, gnus-reconcile).
Do not wire any output to a consumer client until that schema is published.

## Record contract

Every record is a JSON object with `record_type` (`standup` or
`correction`), a unique `record_id`, `date` (`YYYY-MM-DD`),
`contributor_alias`, `skill_revision` and `confirmation_status`
(`confirmed` or `unconfirmed`), plus a payload that depends on the type.

A standup record carries a `projects` array. Each project entry has:

- `project` — the project name, identical to its Markdown heading
- `completed`, `verification`, `blockers`, `next_actions` — arrays of
  objects, each with a short `summary` string
- `human_time`, `ai_runtime`, `unattended` — hour objects, each with
  `hours` (a number, or null when unknown) and `provenance`
- optional `unlogged_human_work` — an hour object whose `provenance` is
  always self-reported, per the skill's unlogged-work line
- `overlapping_tasks` — true when that project's tasks spanned other
  projects that day

Multi-project records add `day_total`: `hours` is the sum of the numeric
`human_time` values of projects whose human hours are known (null never
contributes), `partial` is true whenever any project's human hours are
unknown, and `note` names what is unknown.

A correction record carries `corrects` (the original `record_id`) and a
`corrections` array of `{project, field, was, now}` entries. The original
record is never edited or reissued; a correction is always a new record.

## Hour rules

- `provenance` is exactly one of: measured, estimated, self-reported,
  unknown. State the evidence for estimates.
- Unknown is never zero: `hours` is null and the report renders the word
  unknown.
- `unattended` is a subset of `ai_runtime`.
- Tasks spanning several projects are counted once, in one project only.
- Never count elapsed session time as active work, and never default to
  an eight-hour day.

## Markdown pairing

The report uses the exact SKILL.md template: one `## [Project / Module] —
YYYY-MM-DD` heading per project with the skill's nine bullet lines, at
most 150 words per project. Every structured `summary` string appears
verbatim in its project's Markdown section, so the pair stays
machine-checkable.

## Host behavior

Compose locally and show a local preview to the contributor first. Share
only on explicit consent. When no consumer client is installed, show the
preview and state that no consumer is connected — never invent an
endpoint. Exclude private session contents, filesystem paths and secrets
from both outputs. The skill collects nothing at installation and shares
nothing automatically.

## Maintenance

A fresh agent reading only the skill files plus an example's Input
section must be able to reproduce that example's paired output. When a
derivation differs, fix these instructions, not the example.
