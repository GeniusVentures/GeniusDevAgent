# gnus-standup — VS Code GitHub Copilot adapter

Rules here override the generic skill for data gathered in VS Code
GitHub Copilot.

Last verified 2026-11-26. The session-store schema drifts across VS
Code versions — re-probe before trusting anything below.

## Session store (SQLite, via the session-history query tool)

- Probe before querying: `SELECT * FROM sessions LIMIT 1` and
  `SELECT * FROM turns LIMIT 1`. Do not assume column names. As last
  verified: sessions(id, cwd, repository, host_type, branch, summary,
  created_at, updated_at); turns(id, session_id, turn_index,
  user_message, assistant_response, timestamp). There is no `role`
  and no `workspace_folder` column.
- GSD slash-command sessions (/gsd-discuss-phase, /gsd-plan-phase,
  /gsd-complete-milestone, /gsd-milestone-summary) frequently index
  ONLY the opening command: created_at == updated_at, one turn. This
  is an indexing artifact. A single-turn session is NOT evidence of a
  short session — never report it as one, and never describe a
  session as "single-turn" in the report.
- Duration for such sessions = wall-clock from the opening command to
  the user's next recorded activity in ANY workspace. Classify
  /gsd-discuss* spans as interactive human+AI time with frequent user
  input; attribute gray-area design decisions to the human.
- Terminal-notification echo turns ("[Terminal ... notification:
  command completed]") are machine noise, not user prompts.
- Timestamps are UTC — convert to the user's local timezone before
  day-windowing.

## Scope

- Query across ALL session cwds; a day spans multiple workspaces.
  Never filter to the current workspace.
- Corroborate delivery with git log per repo, tags, and `gh run list`
  before claiming anything was delivered.
- Close the reporting window at the end of the last unattended
  execution that spills past midnight, and state in the report that
  you did.

## What the store cannot see

- Manual ops are invisible: CI machine maintenance (e.g. Xcode
  updates), TestFlight releases, manual CI re-dispatch, hand-run
  pushes. Absence of sessions is NOT absence of work — include the
  "Unlogged human work (self-reported):" line and ask the user to
  fill or confirm it.
- Session spans include CI-watch waits and thinking gaps, so
  span-derived hours are an upper bound: label them "estimated
  (session span)" and invite correction.
