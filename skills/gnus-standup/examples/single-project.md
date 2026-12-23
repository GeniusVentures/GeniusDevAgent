# Single-project day — worked example

Synthetic reference rendering for the gnus-standup structured pairing
defined in `../presentation.md`. All names, commits, hashes, hours and
dates are fabricated.

## Input

Evidence a host gathered for contributor `dev-a` on 2026-03-02,
project Orion API.

Git log (synthetic):

```console
$ git log --oneline -3 feature/payment-retry
a1f9c3d Test: cover gateway timeout path
e4b2a91 Add circuit breaker around payment gateway calls
9c8d4f7 Fix retry backoff on 429 responses
```

Assisted session records (host span log, synthetic):

```console
assist-01  09:40-10:40  active pair work: triaged 429 failures, drafted backoff fix
assist-01  10:50-11:50  active pair work: reviewed circuit breaker patch, fixed edge case
assist-02  14:05-15:05  active pair work: walked through timeout tests before merge
assist-*   model-activity spans total 2.5 h across the sessions above
```

Unattended overnight run (host job log, synthetic):

```console
night-02   started 23:05 (2026-03-01), finished 02:35 (2026-03-02)
           44 regression tasks, mean 4.1 min per task, i.e. 3.0 h estimated
           active execution; the 3.5 h wall clock includes queue and setup
```

Self-reported next morning: 0.5 h store release submission for the
previous beta; invisible to git and session logs.

Standup notes (host check-in with the contributor, synthetic): gateway
sandbox rate limits blocked load testing; next: re-run load testing
once sandbox limits lift; next: draft rollout notes for the beta
channel. The contributor reviewed the draft report and confirmed it.

Merge evidence (git log on main, synthetic): `feature/payment-retry`
reviewed and merged into main at 15:20 on 2026-03-02.

Verification evidence: full suite run on merged main at 15:30 on
2026-03-02 — 84 tests, 0 failures.

## Output

```text
## Orion API — 2026-03-02
- Completed:
  - Fixed retry backoff on 429 responses
  - Added circuit breaker around payment gateway calls
  - Covered the gateway timeout path with tests
- Human contributions:
  - Paired on triage, patch review and test walkthrough
- AI contributions:
  - Drafted the backoff and edge-case fixes; ran the overnight regression sweep unattended
- Active human hours: 3.0 measured
- AI execution hours (including unattended): 5.5 estimated (2.5 h assisted spans + 3.0 h unattended)
- Concurrent projects: none
- Delivery and verification:
  - Merged to main after review
  - Full suite green on merged main: 84 tests, 0 failures
- Unlogged human work (self-reported): 0.5 h store release submission for the previous beta
- Next / blockers:
  - Next: Re-run load testing once sandbox limits lift
  - Next: Draft rollout notes for the beta channel
  - Blocker: Gateway sandbox rate limits blocked load testing
```

```json
{
  "record_type": "standup",
  "record_id": "STU-2026-03-02-A",
  "date": "2026-03-02",
  "contributor_alias": "dev-a",
  "skill_revision": "gnus-standup@a1f9c32",
  "confirmation_status": "confirmed",
  "projects": [
    {
      "project": "Orion API",
      "completed": [
        {"summary": "Fixed retry backoff on 429 responses"},
        {"summary": "Added circuit breaker around payment gateway calls"},
        {"summary": "Covered the gateway timeout path with tests"}
      ],
      "verification": [
        {"summary": "Merged to main after review"},
        {"summary": "Full suite green on merged main: 84 tests, 0 failures"}
      ],
      "blockers": [
        {"summary": "Gateway sandbox rate limits blocked load testing"}
      ],
      "next_actions": [
        {"summary": "Re-run load testing once sandbox limits lift"},
        {"summary": "Draft rollout notes for the beta channel"}
      ],
      "human_time": {"hours": 3.0, "provenance": "measured"},
      "ai_runtime": {"hours": 5.5, "provenance": "estimated"},
      "unattended": {"hours": 3.0, "provenance": "estimated"},
      "unlogged_human_work": {"hours": 0.5, "provenance": "self-reported"}
    }
  ]
}
```
