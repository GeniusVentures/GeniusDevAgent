---
name: pending-reviews
description: List what is waiting on review requests, assignments and @mentions across the GeniusVentures GitHub org, flagging assigned issues that already have a merged or open PR,, for the current gh user or another login. Use when someone asks what is pending, what they need to review or answer, what is assigned to them, what they are waiting on, or who has not reviewed their PRs.
---

# Pending reviews

Run the script beside this file with the installed Python (`py -3` on Windows, `python3` elsewhere):

```bash
python3 /absolute/path/to/installed/pending-reviews/pending.py
```

- `--user <login>` shows another person's lists. It only sees what your own `gh` login can see.
- `--org <name>` searches another org (default `GeniusVentures`).

It needs `gh` logged in (`gh auth status`) and only reads.

The output is Markdown grouped by repo, with a link on every item and dates in local time. Return it unchanged in a single fenced text block, like the standup, so it can be pasted for others. Logins are deliberately written without `@` so pasting it notifies nobody. Do not re-query GitHub to rebuild it, and do not reply, comment or request reviews unless asked.

How it decides:

- Only open issues and PRs in non-archived repos.
- A review is pending while GitHub still lists the reviewer as requested.
- Every open item you are assigned to is listed, dated from the assignment.
- An issue shows the PRs that close or mention it. With a merged one and none open, it moves to "Merged fix but still open". A merge from before the last reopen is ignored.
- A merged mention does not prove the whole issue is done, and a fix that never names the issue number is not found. Verify before closing, and close nothing unless asked.
- A mention is unanswered until the mentioned person comments or reviews on the same item afterwards. Reactions and pushed commits do not count.
- Team mentions, quoted text and bot commands such as `@codex review` are ignored.
