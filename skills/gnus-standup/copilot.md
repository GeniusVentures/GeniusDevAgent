# gnus-standup — VS Code GitHub Copilot adapter

Rules here override the generic skill for data gathered in VS Code
GitHub Copilot.

Last verified 2026-12-01. The session-store schema drifts across VS
Code versions — re-probe before trusting anything below.

## Session store (SQLite, via the session-history query tool)

- Probe before querying: `SELECT * FROM sessions LIMIT 1` and
  `SELECT * FROM turns LIMIT 1`. Do not assume column names. As last
  verified: sessions(id, cwd, repository, host_type, branch, summary,
  agent_name, agent_description, created_at, updated_at); turns(id,
  session_id, turn_index, user_message, assistant_response,
  timestamp). There is no `role` and no `workspace_folder` column.
- GSD slash-command sessions (/gsd-discuss-phase, /gsd-plan-phase,
  /gsd-complete-milestone, /gsd-milestone-summary) frequently index
  ONLY the opening command: created_at == updated_at, one turn. This
  can be an indexing artifact. An opening-only record establishes
  the start, not the end, duration or level of participation. State
  this limitation in the data-quality note when it affects reporting.
- Treat the next recorded activity in any workspace only as a possible
  boundary, never as proof that the session ended or work continued
  until then. Sessions may overlap. Corroborate time estimates with
  timestamped session, GSD or execution records that support the
  actual activity, or ask the user to confirm. Do not bridge unobserved
  gaps or count idle time, CI waits or overnight gaps as active work.
  If duration, human participation or decision ownership cannot be
  established, report it as unknown. A `/gsd-discuss-phase` command
  alone proves neither ongoing human input nor who made a decision.
  Example: an opening command at 18:00 and the next activity at
  09:00 the next day do not establish 15 hours of human or AI work.
- For single-turn sessions that are plain conversations (no slash
  command), treat wall-clock-to-next-activity as a boundary only;
  prefer the smaller adjacent same-repo commit bracket when present —
  the gap after a short exchange is often unrelated activity.
- Terminal-notification echo turns ("[Terminal ... notification:
  command completed]") are machine noise, not user prompts.
- Timestamps are UTC — convert to the user's local timezone before
  day-windowing.

## Remote-WSL session store (second db — merge it in)

Verified 2026-12-17. Copilot sessions from Remote-WSL windows (VS
Code on Windows plus the WSL extension; cwd `/home/<user>/...`) are
indexed into a SEPARATE SQLite db inside WSL:

    ~/.vscode-server/data/User/globalStorage/github.copilot-chat/session-store.db

The session-history query tool reads only the Windows-side store and
never sees these rows. `host_type` stays `vscode` in both stores —
the cwd (`/home/...`) is the only discriminator.

- Read it via `wsl -e bash`: copy `session-store.db*` (db plus
  -wal/-shm) to a /tmp dir, then run a python3 sqlite3 probe script
  from /mnt/c/... — same schema as the Windows store. Never pipe
  quoted SQL inline through `wsl -e bash -c '...'`; PS 5.1 mangles
  the quoting — write the script to a file.
- Skip silently when `~/.vscode-server` or the store file is absent.
- Merge sessions from both stores before day-windowing. A repo
  checked out at both `W:\gnus\X` and `~/gnus/X` is ONE project:
  dedupe commits by hash across the two checkouts, never
  double-count hours. The WSL clone is a separate working tree —
  sweep its git log via WSL too, or unpushed WSL-local commits stay
  invisible from the Windows side.
- User-reported Copilot work with no row in the Windows store means
  "probe the WSL store first", not "no session on this host". Before
  this rule, all Remote-WSL work was a silent blind spot.

## Scope

- Query across ALL session cwds; a day spans multiple workspaces.
  Never filter to the current workspace.
- Corroborate delivery with git log per repo, tags, and `gh run list`
  before claiming anything was delivered.
- Extend the reporting window past midnight only for unattended
  execution with a verified or user-confirmed end time. State the
  extended window and avoid counting that execution again the next day.

## Commit attribution

- The store sees only VS Code Copilot. Commits authored in other
  hosts (Claude Code, Codex, unattended agents) leave no session
  rows, so their timestamps are landing windows, not engagement.
- Before deriving hours from a repo's commit span, split the day's
  commits per repo. Attribute commits only when session content links
  them to the user's work or the user confirms them. Genuine user
  turns and temporal overlap alone do not attribute nearby commits.
  Span only the attributed cluster.
- Report the remainder as one visibility line: "N commits
  HH:MM–HH:MM with no session on this host; split unknown, hours
  not counted."
- A slice this store cannot observe reports hours as unknown —
  never a discounted span.
- A sync day (landing work designed and counted on an earlier day)
  counts mechanical minutes only.

## What the store cannot see

- Manual ops are invisible: CI machine maintenance (e.g. Xcode
  updates), TestFlight releases, manual CI re-dispatch, hand-run
  pushes. Absence of sessions is NOT absence of work — include the
  "Unlogged human work (self-reported):" line and ask the user to
  fill or confirm it.
- Session spans can include CI-watch waits and thinking gaps. Even a
  known start and end only bound elapsed time; they do not measure
  active work. Report a supported estimate only after accounting for
  idle and waiting periods, label its evidence, and invite correction.
  Do not include an uncorroborated span in active-hour totals.
