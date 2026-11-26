---
name: history-export
description: Export historical AI application timing and usage metadata for GSM calibration on the current machine. Use when a developer requests historical GSD effort calibration or a one-time GSM history export.
disable-model-invocation: true
---

Export metadata-only timing history for GSM calibration. Follow the steps in order. Never run on installation.

1. Explain the scope and get explicit agreement before reading any local session history. Confirm the contributor's GitHub ID, a stable device alias, the lookback (30 days by default, 90 if retained) and whether repository names may be shared.
2. Locate the Claude projects folder: `$CLAUDE_CONFIG_DIR/projects`, else `~/.claude/projects`, on Windows `%USERPROFILE%\.claude\projects`. Run separately in each WSL, remote host or other environment where Claude runs. Do not assume this machine holds remote sessions.
3. Run `gsm-client --version`. If it exits 0, run `gsm-client history export` with the agreed contributor, device, lookback and repository option. If it does not exit 0, stop and tell the developer the GSM exporter is not released yet. Do not recreate its logic and do not run any other script.
4. Cover all retained sessions, including non-GSD and non-Git work, with no repository filter. Repository attribution stays optional and separate from sharing consent. Never upload raw transcripts, prompts, answers, code, tool arguments, credentials, paths or Git remote URLs.
5. Show the developer the coverage, date range, session count, matched and unresolved question windows, overlaps and limitations. Let them inspect the export file before approving any transfer. Do not print raw transcript contents into the conversation.
6. Upload only the approved export, using an object-specific short-lived presigned PUT URL or the authenticated GSM API. If no destination is configured, stop and give the local export path. Never ask for bucket-wide credentials. Report success only after verifying the response.
