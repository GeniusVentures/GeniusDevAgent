# Sharing and consent — worked example

Synthetic walkthrough of the Host behavior flow defined in
`../presentation.md`. All names, projects and dialogue are fabricated.

## Local preview

The host gathers the day's evidence and composes the paired Markdown
report and JSON record exactly as `single-project.md` shows in its
Output section, then shows the contributor a local preview of that
paired output. Nothing has left the host; no consumer client is
involved yet.

## Consent question

The host asks the contributor one explicit question about sharing:

Share today's standup record with the consumer client?

## Declined

The contributor declines. The host keeps the report and the record
local, shares nothing, and says so: kept local, nothing was sent or
uploaded.

## No consumer client installed

Another day, the contributor consents — but no consumer client is
installed. The host states that no consumer client is installed and no
consumer is connected, and follows the recovery steps in
`../presentation.md`: the paired output stays local, saved with the
host's normal way of saving files; before rerunning, the host checks
whether a consumer client is now installed and its wire-schema
contract is published; the standup is rerun once the client exists.
Nothing is reported as sent or uploaded while the record stays local.
