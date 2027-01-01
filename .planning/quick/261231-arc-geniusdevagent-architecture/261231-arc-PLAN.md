---
phase: quick-261231-arc-geniusdevagent-architecture
plan: 01
type: execute
wave: 1
depends_on: []
files_modified:
  - docs/superpowers/specs/2026-11-26-geniusdevagent-design.md
  - README.md
  - docs/brief.md
  - docs/rules-differences.md
  - docs/tool-checks.md
  - docs/tool-paths.md
  - docs/superpowers/plans/2026-11-26-geniusdevagent-plan.md
requirements: [one-architecture-design]
status: complete
---

# Quick Task 261231-arc: Plan

**Given** the shared rules, skills, standards, installer and review workflows of GeniusVentures are changed by four open pull requests at once, and no document describes the whole system,
**when** the owner approves this design,
**then** one document states what the system is, what each pull request lands and in which order, and every finding of the audit has one disposition.

## Task boundary

One design document, with the README and `docs/` sentences that point to it or that state a fact of today. No change to a rule, a skill, the installer, the launcher or the gate. PR #37 takes nothing from here. This repository's own evidence gate is not adopted. No merge and no self-approval.

## Tasks

### Task 1: The audit (done before this plan was written)

- [x] Eleven aspects of the existing implementation, one report each, with a second reading of every report.
- [x] Every confirmed finding triaged once: closed by the design, closed by an open pull request, accepted as it is, or for the owner.

Acceptance:

- AC1: Every finding ID a section of the audit confirms appears in exactly one row of section 10, or in the list of findings closed without a change. A refuted finding is not carried.

### Task 2: The design document

- [x] Sections 1 to 9: for each aspect the owner named, its decisions, its contracts and its rejected alternatives.
- [x] Section 10: one table of every change and where it lands, PR #37's closed list, the order, what each open pull request breaks.
- [x] Section 11: the decisions only the owner can take. Section 12: what was not verified. Appendix A: the inventory of GeniusNetwork that issue 36 asks for.

Acceptance:

- AC2: Each of the ten aspects the owner named has a section.
- AC3: Each decision is one sentence that can be checked, then its reason.
- AC4: No section but section 10 says where a change lands. Section 10 uses one name per pull request.
- AC5: Nothing lands in PR #37 outside its closed list.
- AC6: The design adds no gate, command, script, configuration key or document. The one new installed file it names replaces a section of a skill.
- AC7: Nothing in the design adopts this repository's own evidence gate. Section 8 defines the three steps and adds nothing for them now.

### Task 3: The README and `docs/`

- [x] `README.md`: a bullet that points to the design; one sentence under Install; what `install --force` removes; a "Rolling back" paragraph; one bullet on the layering of instruction files; one bullet in the settings list on the merge commit.
- [x] `docs/brief.md`: a supersession note above the sources it names.
- [x] `docs/superpowers/plans/2026-11-26-geniusdevagent-plan.md`: a supersession note at the top, so its three lines that name `develop` are not rewritten.
- [x] `docs/rules-differences.md`: a note under the title that GeniusNetwork's default branch is `main` today; the record is not rewritten.
- [x] `docs/tool-checks.md`: where a block comes from, corrected.
- [x] `docs/tool-paths.md`: a table of what GDA depends on in the GSD runtime.

Acceptance:

- AC8: The pull request merges cleanly after PR #37 and PR #38: a trial merge of the three leaves no conflict.

### Task 4: The independent validation

- [x] Two attempts at the `plan` gate, through the installed launcher, on Codex `gpt-6.3-astra`. The first returned fifteen findings on sections 1 to 5, 10 and 11. The second returned no verdict for the rest.
- [x] Each confirmed finding fixed at its root in the design.
- [ ] The `pr` gate, the architecture gate of record for a quick task: two attempts on the final revision, one for each scope.

Acceptance:

- AC9: Each attempt is recorded in the architecture record or the final record before its launch, with its gate and running count.
- AC10: A verdict names the revision it read and the scope it covered.

## Verification contract

- `python -m unittest discover -s tests -v` and `python3 gda.py check` at the head. No code changes; both must stay as on `main`.
- A scripted trace: every finding ID of the audit reports appears in section 10 or section 12 of the design; every decision the design cites exists.
- A trial merge of `main`, PR #37, PR #38 and PR #32 with this branch: no conflict.
- Six same-model readings before the engine: three of the working sections, and three of the composed document (the charter, the consistency across sections, and the trace).
- The independent engine at the `plan` gate and at the `pr` gate.

## Out of scope

- The budget amendment's implementation. It lands in PR #37 after this design's review confirms it.
- Every change of the rules and standards pull request and of the review procedure pull request.
- The tool corrections.
- PR #32 and PR #34.
- The GeniusNetwork migration.
- The gate's adoption, in its three steps.
