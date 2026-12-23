# Correction — worked example

Synthetic follow-up to `single-project.md` for the gnus-standup
structured pairing defined in `../presentation.md`. All names, hashes,
hours and dates are fabricated.

## Input

Morning-after timesheet for `dev-a`, filed 2026-03-03, covering work on
2026-03-02 (synthetic):

```console
timesheet 2026-03-02  Orion API  active work  3.5 h  contributor confirmed
```

The timesheet contradicts record `STU-2026-03-02-A`, which reported
`human_time` 3.0 measured for Orion API. The contributor confirmed the
timesheet figure. Per `../presentation.md`, the original record is never
edited or reissued; the correction is a new record referencing it.

## Output

```text
Correction to record STU-2026-03-02-A (Orion API — 2026-03-02)

The morning-after timesheet shows 3.5 active hours, not 3.0.

- Was: Active human hours: 3.0 measured
- Now: Active human hours: 3.5 self-reported (timesheet 2026-03-02, contributor confirmed)
- Was: Active human hours provenance: measured
- Now: Active human hours provenance: self-reported (timesheet 2026-03-02, contributor confirmed)

The original record stands as issued. This correction is a new record
(COR-2026-03-03-A) that references it by record_id. No other fields
change.
```

```json
{
  "record_type": "correction",
  "record_id": "COR-2026-03-03-A",
  "date": "2026-03-03",
  "contributor_alias": "dev-a",
  "skill_revision": "gnus-standup@a1f9c32",
  "confirmation_status": "confirmed",
  "corrects": "STU-2026-03-02-A",
  "corrections": [
    {
      "project": "Orion API",
      "field": "human_time.hours",
      "was": 3.0,
      "now": 3.5
    },
    {
      "project": "Orion API",
      "field": "human_time.provenance",
      "was": "measured",
      "now": "self-reported"
    }
  ]
}
```
