# gnus-standup — structured pairing (presentation only)

PROVISIONAL and presentation-only. This file defines how a host pairs the
gnus-standup Markdown report with a structured record. It defines no
transport, endpoint, CLI command or wire schema, and none may be invented
here. The wire schema and transport belong to GSM #46 (gsm-client R2
upload); invocation and shared tooling belong to GDA #19
(gnus-reconcile). Do not wire any output to a consumer client until
that schema is published.

## Record contract

Every record is a JSON object with `record_type` (`standup` or
`correction`), a unique `record_id`, `date` (`YYYY-MM-DD`),
`contributor_alias`, `skill_revision` and `confirmation_status`
(`confirmed` or `unconfirmed`). Type-specific keys sit at the top level
of the record — never nested under a payload key.

- `record_id` is `STU-YYYY-MM-DD-X` for standups and `COR-YYYY-MM-DD-X`
  for corrections, where X continues that day's sequence (A, B, ...).
- `skill_revision` names the skill content the host ran, as
  `gnus-standup@<revision>`, where the revision is the last change to
  this skill folder. A host that cannot determine the revision records
  `gnus-standup@unknown`. The examples use synthetic revisions.

A standup record carries a `projects` array. Each project entry has:

- `project` — the project name, identical to its Markdown heading
- `completed` — work that landed that day (commits, merges, releases)
- `verification` — evidence that completed work was checked: review
  outcomes, test or CI results, deploy or smoke status
- `blockers` — anything currently blocking progress
- `next_actions` — planned next steps
- all four are arrays of objects with a short `summary` string, taken
  from the gathered evidence (git, sessions, standup notes); never
  invent entries or fill a list to avoid an empty one
- `human_time`, `ai_runtime`, `unattended` — hour objects, each with
  `hours` (a number, or null when unknown) and `provenance`
- optional `unlogged_human_work` — an hour object whose `provenance` is
  self-reported once the contributor has confirmed a value, and
  `unknown` with null hours while the value is unconfirmed, per the
  skill's unlogged-work line
- `overlapping_tasks` — true for every project a spanning task touched
  that day, on the counting project and the others alike; omit the key
  when no task spanned projects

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
- `unattended` is a subset of `ai_runtime`. If the record cannot show
  whether AI time was unattended, `unattended` is unknown — do not
  report a measured zero.
- Tasks spanning several projects are counted once, in one project only.
- Never count elapsed session time as active work, and never default to
  an eight-hour day.
- Round every hour value to one decimal place, in the record and the
  report (3.0, not 3 or 3.00). When one value mixes measured and
  estimated parts, its provenance is estimated and the report states
  the breakdown.

## Markdown pairing

The report uses the exact SKILL.md template: one `## [Project / Module] —
YYYY-MM-DD` heading per project with the skill's bullet lines, at most
150 words per project. Every structured `summary` string appears
verbatim in its project's Markdown section, so the pair stays
machine-checkable. The unlogged-work line follows SKILL.md: carry the
confirmed value as self-reported, render unknown with null hours while
the contributor has not confirmed, and omit the line only when the user
confirms there was none. Multi-project reports also include the brief
daily total SKILL.md requires, labeled partial when any contributing
hours are unknown, and
end with the data-quality note; single-project reports include neither
unless the host adapter flags gaps.

## Host behavior

Compose locally and show a local preview to the contributor first. Share
only on explicit consent. When no consumer client is installed, show the
preview and state that no consumer is connected — never invent an
endpoint. The report stays local: keep the paired Markdown report and
JSON record by saving them with the host's normal way of saving files —
this file defines no command, path or endpoint for saving, and none may
be invented. Before rerunning later, check whether a consumer client is
now installed and its wire-schema contract is published; rerun the
standup once the client exists. While the record stays local, never
report anything as sent or uploaded. Exclude private session contents,
filesystem paths and secrets
from both outputs. The skill collects nothing at installation and shares
nothing automatically.

## Maintenance

A fresh agent reading only the skill files plus an example's Input
section must be able to reproduce that example's paired output. When a
derivation differs, fix these instructions, not the example.
