---
phase: 261223-fyc
plan: 04
subsystem: review-policy
tags: [coding-standards, standards-package, skills, managed-rules, evidence-gate, exceptions, unittest]

# Dependency graph
requires:
  - phase: 261223-fyc-03
    provides: the eight standards documents under standards/ (311 rules), committed in 61647d8
provides:
  - coding-standards-review skill as a loader and procedure with the evidence block's one written shape
  - engine prompt, evidence contract and suppression wording that keep mandatory standards findings reportable
  - rules/core.md Engineering standards section and rules/cpp.md reference to the CPP rules with ARCH-001 to ARCH-009 labels
  - standards-exceptions.json for GeniusDevAgent (PY-030, PY-014, PY-032)
  - README and docs/tool-paths.md documentation of the package, its rollout and the exceptions file
  - five tests in tests/test_skill_text.py that pin the contract
affects: [261223-fyc-02 gda.py and standards_tool.py integration, gsd evidence gate, every adopting repository's rules block]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - skills name rule IDs and point to standards/; no rule text outside standards/
    - the evidence block's JSON shape is written once, in the coding-standards-review skill; REV-029 points there

key-files:
  created:
    - standards-exceptions.json
  modified:
    - skills/coding-standards-review/SKILL.md
    - skills/codex-review/SKILL.md
    - skills/architecture-review/SKILL.md
    - skills/architecture-review/references/gsd-review-playbook.md
    - rules/core.md
    - rules/cpp.md
    - README.md
    - docs/tool-paths.md
    - tests/test_skill_text.py

key-decisions:
  - "Rule-ID test counts a token as a rule ID only in a namespace the package defines, so SHA-256 and the standup examples' STU-202 and COR-202 are not false failures"
  - "The 'plus the dead-code check' pin on rules/core.md stays: the bullet moved unchanged and the pin still holds"
  - "codex-review step 3 keeps the explicit not-applicable clause for a diff with no covered-language source"
  - "GDA-PY-TOOLING review condition names a type checker, a formatter or a linter"
  - "Workflow cost rule 5 clause inserted after the existing semicolon so no existing word changed"

patterns-established:
  - "Suppression audit: no file under skills/ may drop a mandatory standards violation or incomplete cleanup as a nit; subjective preferences alone are omitted"

requirements-completed:
  - "Owner section 5: local-first, selective loading from inside the skills"
  - "Owner section 6: managed project rules reference installed standards without restating them"
  - "Owner section 12: integration points updated, suppression wording audited, no claim of overriding upstream"
  - "Owner section 14: the autonomy policy and the cleanup policy reach planning, implementation, review and verification"
  - "Owner section 16: GeniusDevAgent's pytest and mypy exceptions recorded with the mechanism"
  - "Owner section 18: rollout commands documented"

# Metrics
duration: 9min
completed: 2026-12-24
---

# Quick Task 261223-fyc Plan 04: Skills, rules and documentation Summary

**The coding-standards-review skill now loads the installed standards through `standards_tool.py resolve` and records the evidence block; the managed rules, the engine prompt, the architecture review, the README and this repository's exceptions file point to the standards by rule ID instead of restating them.**

## Performance

- **Duration:** 9 min (563 s)
- **Started:** 2026-12-23T23:54:56Z
- **Completed:** 2026-12-24T00:04:19Z
- **Tasks:** 5 of 5
- **Files modified:** 10 (9 modified, 1 created); 261 insertions, 90 deletions

## Accomplishments

- `skills/coding-standards-review/SKILL.md` is 88 lines and carries no rule text: the nine-check table and the standards table are gone; it names `standards_tool.py resolve`, the nine installed files, the two installed locations, the roles, the four outcomes, the evidence block (the one place its shape is written), the `AUTO` exceptions rules and its limits.
- The engine prompt carries the standards references, rule IDs, changed-file inventory, `CLEAN` requirement, implementer tool evidence, `REV` requirements and approved exceptions; the evidence contract names the block and `standards_version`; the launcher paragraph names `--extension REFERENCE`.
- "omit trivial style nits" and "Omit cosmetic nits" no longer exist anywhere under `skills/`; the architecture review and the playbook now say a mandatory-rule violation and incomplete full-file cleanup are never Info or churn.
- `rules/core.md` has `## Engineering standards` between File editing and Workflow cost; `rules/cpp.md` replaces its 22-bullet implementation list with a two-sentence reference and labels the nine invariants `ARCH-001` to `ARCH-009`.
- `standards-exceptions.json` records `GDA-PY-TESTS` (PY-030), `GDA-PY-MYPY` (PY-014) and `GDA-PY-TOOLING` (PY-032) with the owner approval and review conditions.
- README has `## Engineering standards` and `## Rolling the standards out to an existing project`; `docs/tool-paths.md` says what install writes and that snapshots are not installed.
- Full suite: 152 tests OK on Python 3.14.7 (exit 0) and 152 OK on Python 3.9.6 (exit 0); baseline was 148.

## Task Commits

Each task was committed atomically, with exactly its files by path:

1. **Task 4.1: the skill becomes a loader and a procedure** — `d330469` `coding-standards-review: load the installed standards and record the evidence block`
2. **Task 4.2: the engine prompt, the evidence contract and the suppression audit** — `e9b96c4` `review skills: carry the standards into the engine prompt and keep mandatory findings reportable`
3. **Task 4.3: the managed rules reference the standards** — `b4121a7` `rules: reference the installed standards instead of restating them`
4. **Task 4.4: this repository's exceptions and the documentation** — `06cb168` `docs: document the standards, their rollout and this repository's exceptions`
5. **Task 4.5: tests for the new contract** — `cd726c7` `tests: pin the standards contract in skills, rules and docs`

Base: `c22c3aa`. Branch: `worktree-agent-a87097b720c741ba8`. Nothing pushed; the summary is not committed.

## Files Created/Modified

- `skills/coding-standards-review/SKILL.md` — rewritten: loader and procedure, no rule text, the evidence block
- `skills/codex-review/SKILL.md` — step 3 prompt contents, the evidence paragraph, the launcher `--extension` sentence
- `skills/architecture-review/SKILL.md` — four edits: the package as authority, mandatory violation is not inherited debt, cleanup is not churn, never Info
- `skills/architecture-review/references/gsd-review-playbook.md` — findings sentence; one adoption bullet on the standards package
- `rules/core.md` — `## Engineering standards` section (moved bullet plus four); rule 5 extension clause
- `rules/cpp.md` — implementation list replaced; nine `ARCH` labels in the invariant headings
- `standards-exceptions.json` — created: this repository's three approved exceptions
- `README.md` — inventory line, install sentence, two new sections, GSD configure sentence, review-roles sentence, PR evidence description
- `docs/tool-paths.md` — what install writes for the standards and the tool; snapshots not installed
- `tests/test_skill_text.py` — one test rewritten, four added; imports `json` and `re`

### Exact text written into `rules/core.md`

The new section (the first bullet is the existing File-editing bullet, moved unchanged):

```
## Engineering standards

- Every code review applies the shared `coding-standards-review` skill (installed from GeniusDevAgent): the nine judgment checks, eight drawn from the [GNUS.AI Software Engineering Handbook](https://docs.gnus.ai/technical-information/software-engineering-handbook/) coding standard for each language in the diff (C++, Dart, Python, TypeScript; the language page governs over the landing page) plus the dead-code check, in the same reviewer call. A review without that pass does not approve the change.
- The approved engineering standards are installed with the `coding-standards-review` skill, under `standards/` beside its `SKILL.md` (`~/.claude/skills/coding-standards-review/` for Claude Code; `~/.agents/skills/coding-standards-review/` for Codex and Copilot). Load them locally with `python3 standards_tool.py resolve --languages <languages> [--review]` from that folder and load only what a task needs; when the tool reports a file missing or changed, stop and report instead of working from memory or from the online handbook.
- When an existing source file is modified, review and bring the whole file into compliance with the applicable standards (the `CLEAN` rules), not only the changed lines; record what was corrected and what remains.
- Apply the project's approved formatter and static analysis before requesting review, without installing or replacing tools, and record the evidence (the `REV` rules); a check that did not run is never shown as passed.
- Resolve routine engineering decisions without asking, escalate only as the `AUTO` rules direct, and treat a project exception as approved only when it is in the project's `standards-exceptions.json`.
```

Workflow cost rule 5, end of the sentence: `Only explicit owner authorization may extend the budget; it does so through the launcher's `--extension` option, by exactly one further attempt per gate, with a reference to the owner decision recorded in the native review record; a new session or finding never does.`

### Headings of `rules/cpp.md`

```
### 1. One owning module per domain rule (ARCH-001)
### 2. Never duplicate domain knowledge (ARCH-002)
### 3. No domain logic in adapters or presentation layers (ARCH-003)
### 4. Ownership and lifetime must be explicit (ARCH-004)
### 5. Prefer the smallest C++ abstraction that fits (ARCH-005)
### 6. Keep public contracts small and stable (ARCH-006)
### 7. Errors are part of the contract (ARCH-007)
### 8. Preserve portability (ARCH-008)
### 9. Transport-independent application results (ARCH-009)
```

The implementation list under `## C++ implementation rules` is now: `For every new or modified C++ file, meet the C++ rules of the installed engineering standards, the `CPP` rules in `standards/cpp.md` distributed with the `coding-standards-review` skill; this block does not restate them. Run the repository's `clang-format` and `clang-tidy` on the whole file.` followed by the kept `Do not invent a competing local C++ style.`

## Decisions Made

Choices the plan left open, each the smallest that satisfies it:

- **Rule-ID test namespace filter.** See Deviations. The test collects every `### XXX-nnn` heading under `standards/` (311 today) and treats a token as a rule ID only when its namespace is one of those headings' namespaces.
- **Kept the `plus the dead-code check` pin** on `rules/core.md` in the rewritten pass test: the bullet moved unchanged, so the pin still holds and the plan says to keep the pins that still hold.
- **Added a negative pin** that the skill names no `https://docs.gnus.ai` URL, the inverse of the removed URL pins and the direct check of "the standards text lives in standards/ and nowhere else".
- **Kept the explicit not-applicable clause** in codex-review step 3 ("or the explicit not-applicable statement when the diff has no covered-language source"), since the Adoption section still requires that outcome for a no-source diff.
- **`GDA-PY-TOOLING` review condition** (the plan gave none): "When the repository considers a type checker, a formatter or a linter". Its `alternative` points at the Python 3.9 test run and at `GDA-PY-MYPY` for the type-check step.
- **Playbook adoption bullet** placed after the four-item numbered list in section 9, before "Prefer deterministic checks".
- **README inventory**: one line added to "What lives here" for `standards/`, so the inventory does not omit what the new section describes.
- **Rule 5 clause** inserted after the existing semicolon, so no existing word of the rule changed.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Rule-ID test counts a token as a rule ID only in a namespace the package defines**
- **Found during:** Task 4.5 (tests for the new contract)
- **Issue:** The plan's regex `[A-Z][A-Z0-9]*-[0-9]{3}` also matches `STU-202` and `COR-202` in `skills/gnus-standup/examples/*.md` (standup fixture ticket IDs, files outside this plan's scope) and `SHA-256` in the new skill. Asserting every hit is a rule heading fails on those, so the test as written could not pass without editing out-of-scope files.
- **Fix:** The test derives the namespace set from the collected headings and skips a token whose namespace is not in it. A typo in a known namespace (`CLEAN-999`, `REV-034`) still fails; a typo in the namespace itself would not.
- **Files modified:** `tests/test_skill_text.py`
- **Verification:** An in-memory probe that injects `CLEAN-999` into README makes the test fail; the real tree passes.
- **Committed in:** `cd726c7` (Task 4.5 commit)

---

**Total deviations:** 1 auto-fixed (1 blocking)
**Impact on plan:** The test keeps its intent, every rule ID named outside `standards/` exists, and tolerates three non-rule tokens. No scope creep.

## Issues Encountered

- The skill-text tests failed on `'eight drawn from'` from Task 4.1 until Task 4.5, as the plan's done criteria for Task 4.1 state. Every other test stayed green throughout.
- One of my own audit commands used a lookahead regex that the shell's wrapped `grep` rejects; the check was rerun with plain patterns and is clean. No repository effect.

## Verification Results

| Check | Result |
|---|---|
| `python3 -m unittest discover -s tests` (3.14.7) | `Ran 152 tests`, `OK`, exit 0 |
| `/usr/bin/python3 -m unittest discover -s tests` (3.9.6) | `Ran 152 tests`, `OK`, exit 0 |
| `python3 gda.py check` | exit 0 |
| `python3 -m json.tool standards-exceptions.json` | exit 0 |
| `grep -c 'ARCH-00[1-9]' rules/cpp.md` | 9 |
| "omit trivial style nits" / "Omit cosmetic nits" under `skills/` | none |
| Rule-ID-shaped tokens in `skills/`, `rules/`, `README.md`, `docs/` in a known namespace | all resolve to a rule |
| Files under `standards/`, `gda.py`, `review_budget.py`, other tests | untouched |

## What the integration step must know

1. **This plan documents behaviour the other plan's `gda.py` delivers.** The README (Install, Configure a GSD project, Rolling out), `rules/core.md` and `docs/tool-paths.md` say that install writes `standards_tool.py` and `standards/` beside the skill, that `gsd configure` registers `coding-standards-review` for planner, plan checker, executor, verifier and code reviewer, that `gda.py standards <command>` exists, and that `review_budget.py` takes `--extension`. In this worktree `gda.py` still registers the executor with architecture-memory only. Merge both plans together, or the README and `gda.py` disagree until the second lands.
2. **`standards-exceptions.json` is new input the gate will read.** Its three `rule` values (`PY-030`, `PY-014`, `PY-032`) exist in `standards/python.md`; its shape follows `AUTO-019` and `AUTO-020`. The other plan's `check` validates it.
3. **The evidence block's shape is written once**, in the skill's `## Recording the pass`, and `REV-029` points there; codex-review does not copy it. If the other plan's gate diverges from design part 6 (key names, the four statuses, the finding fields, `origin`), the skill must change to match; the test parses the skill's JSON example and pins every key.
4. **`test_every_rule_id_outside_the_package_names_a_rule` scans every `.md`** under `skills/`, `rules/`, `docs/` and `README.md`. Any rule ID the other plan's documents name must exist under `standards/`.
5. **Referenced by name, built elsewhere:** `standards/manifest.json` and `standards/sources/` (README, `docs/tool-paths.md`, the skill's installed-file list). The tests pin only the names in the skill text; none reads the manifest or runs the tool.
6. **Not done, by instruction:** no `STATE.md` or `ROADMAP.md`; the summary is not committed; nothing pushed; `standards/`, `gda.py`, `review_budget.py` and the other test files untouched.

## Known Stubs

None. No placeholder text, no empty data paths; every rule ID named resolves.

## Threat Flags

| Flag | File | Description |
|------|------|-------------|
| threat_flag: trust-boundary input | `standards-exceptions.json` | A new file the evidence gate will read to accept exceptions; the design already binds it to the base revision and an approval reference (`AUTO-022`, `AUTO-023`), which the other plan's gate must enforce. |

## Self-Check: PASSED

All ten files and all five commits (`d330469`, `e9b96c4`, `b4121a7`, `06cb168`, `cd726c7`) exist.

---
*Quick task: 261223-fyc*
*Plan: 04*
*Completed: 2026-12-24 (UTC)*
