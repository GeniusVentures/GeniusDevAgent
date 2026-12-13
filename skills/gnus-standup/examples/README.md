# gnus-standup examples

Synthetic worked examples for the structured pairing defined in
`../presentation.md`. All names, projects, commits, hashes, hours and
dates are fabricated; nothing here came from a real session.

These files are presentation-only and provisional: they are reference
renderings of the paired Markdown + JSON output, not a transport
contract. No transport, endpoint, CLI command or wire schema is defined
here.

A host uses them like this: gather the evidence shown in an example's
Input section, follow `../presentation.md` to compose the paired output,
then compare against that example's Output section. A fresh agent
following only the skill files and the Input section must be able to
reproduce the Output.

- `single-project.md` — one project, one day
- `multi-project.md` — two projects, a shared refactor hour, partial day
  total
- `correction.md` — a later correction that leaves the original record
  untouched
- `sharing.md` — local preview, consent question, declined and
  missing-client answers

Integration handoff: GDA #19 (gnus-reconcile) consumes the record
contract as reconciliation input. GSM #46 (gsm-client R2 upload)
owns the wire schema and transport and will publish the binding
contract; until then these files are reference renderings, not a
transport contract.
