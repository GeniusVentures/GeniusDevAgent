# Multi-project day — worked example

Synthetic reference rendering for the gnus-standup structured pairing
defined in `../presentation.md`. All names, commits, hashes, hours and
dates are fabricated. It follows `single-project.md`, one day later, for
the same contributor.

## Input

Evidence a host gathered for contributor `dev-a` on 2026-03-03, projects
Orion API and Vega Web.

Git logs (synthetic):

```console
$ git log --oneline -3 orion/main
f0e1d2c Extract shared client types (with Vega Web)
b3c4d5e Review migration results
98a7b6c Migrate events table to new schema

$ git log --oneline -2 vega/main
c2d3e4f Fix dashboard polling loop
a5b6c7d Adopt shared client types
```

Session records (host span log, synthetic):

```console
orion-assist  09:15-10:15  active pair work: events table schema migration
orion-assist  13:00-14:00  active pair work: migration results review
shared        15:00-16:00  refactor spanning Orion API and Vega Web; the
                          hour is attributed once, to the first project
orion-assist  span-log model activity 1.2 h; separately, a scheduled
              documentation rebuild job ran 19 min (0.3 h) unattended
vega-01       19:00-21:00  wall clock only; 14 tool batches with a mean
              of 8 min model time each; idle share not recorded; active
              human time not observed
```

Unlogged work: the contributor confirmed none for Orion API; the
contributor was unavailable to confirm anything for Vega Web, so its
human hours stay unknown rather than zero.

Standup notes (host check-in, synthetic): staging schema change waits
on DBA review; next: schedule the production migration window; next:
confirm Vega Web hours and unlogged work when the contributor returns.

Verification evidence: staging checkpoint row counts match (08:40); the
Vega fix passed its smoke check on the preview channel (21:50).

## Output

```text
## Orion API — 2026-03-03
- Completed:
  - Migrated the events table to the new schema
  - Reviewed migration results and signed off
  - Extracted shared client types with Vega Web
- Human contributions:
  - Paired on the migration and the results review
- AI contributions:
  - Assisted migration checks; ran the documentation rebuild unattended
- Active human hours: 3.0 measured (includes the shared refactor hour, counted once)
- AI execution hours (including unattended): 1.5 measured (span-log 1.2 h + separate 0.3 h doc rebuild)
- Concurrent projects: Vega Web (shared refactor hour)
- Delivery and verification:
  - Migration applied to staging
  - Checkpoint verified, row counts match
- Next / blockers:
  - Next: Schedule the production migration window
  - Blocker: Staging schema change waits on DBA review

## Vega Web — 2026-03-03
- Completed:
  - Adopted shared client types from the refactor
  - Fixed the dashboard polling loop
- Human contributions:
  - Evening dashboard work; active time not observed
- AI contributions:
  - Produced batched dashboard fix suggestions
- Active human hours: unknown (contributor unavailable; not zero)
- AI execution hours (including unattended): 1.9 estimated (14 batches × 8 min; unattended unknown)
- Concurrent projects: Orion API (shared refactor hour counted there)
- Delivery and verification:
  - Fix deployed to the preview channel
  - Smoke check passed after deploy
- Unlogged human work (self-reported): unknown (contributor unavailable)
- Next / blockers:
  - Next: Confirm hours and unlogged work when the contributor returns
  - Blockers: none

Day total: 3.0 h human time, partial (Vega Web hours unknown).

Data quality: Vega Web human hours, unattended AI share and unlogged
work unobserved; shared refactor hour counted once, under Orion API.
```

```json
{
  "record_type": "standup",
  "record_id": "STU-2026-03-03-A",
  "date": "2026-03-03",
  "contributor_alias": "dev-a",
  "skill_revision": "gnus-standup@a1f9c32",
  "confirmation_status": "unconfirmed",
  "projects": [
    {
      "project": "Orion API",
      "completed": [
        {"summary": "Migrated the events table to the new schema"},
        {"summary": "Reviewed migration results and signed off"},
        {"summary": "Extracted shared client types with Vega Web"}
      ],
      "verification": [
        {"summary": "Migration applied to staging"},
        {"summary": "Checkpoint verified, row counts match"}
      ],
      "blockers": [
        {"summary": "Staging schema change waits on DBA review"}
      ],
      "next_actions": [
        {"summary": "Schedule the production migration window"}
      ],
      "human_time": {"hours": 3.0, "provenance": "measured"},
      "ai_runtime": {"hours": 1.5, "provenance": "measured"},
      "unattended": {"hours": 0.3, "provenance": "measured"},
      "overlapping_tasks": true
    },
    {
      "project": "Vega Web",
      "completed": [
        {"summary": "Adopted shared client types from the refactor"},
        {"summary": "Fixed the dashboard polling loop"}
      ],
      "verification": [
        {"summary": "Fix deployed to the preview channel"},
        {"summary": "Smoke check passed after deploy"}
      ],
      "blockers": [],
      "next_actions": [
        {"summary": "Confirm hours and unlogged work when the contributor returns"}
      ],
      "human_time": {"hours": null, "provenance": "unknown"},
      "ai_runtime": {"hours": 1.9, "provenance": "estimated"},
      "unattended": {"hours": null, "provenance": "unknown"},
      "unlogged_human_work": {"hours": null, "provenance": "self-reported"},
      "overlapping_tasks": true
    }
  ],
  "day_total": {
    "hours": 3.0,
    "partial": true,
    "note": "Vega Web human hours unknown (contributor unavailable to confirm); total covers Orion API only"
  }
}
```
