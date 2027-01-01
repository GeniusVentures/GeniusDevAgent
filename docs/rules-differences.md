# Rule differences between repos and the shared rules

> Note of 2026-12-31. This file is kept as a record. GeniusNetwork's default branch is `main` today; whether it was `develop` on 2026-11-26 was not verified. Since issue #36 (2026-12-29) GeniusDevAgent is the canonical source of the shared rules and standards.

Source of the shared rules: `rules/core.md` (lazy-senior-developer ladder, from GeniusWallet `AGENTS.md`) and `rules/cpp.md` (its "C++ Engineering Constraints" section). Fetched 2026-11-26 from each repo's default branch (GeniusNetwork: `develop`). Nothing here is merged; each team decides what to adopt.

The C++ standards document itself is `Coding Standards.md` in GeniusNetwork (https://github.com/GeniusVentures/GeniusNetwork/blob/main/Coding%20Standards.md), linked from `cpp.md`.

## GeniusNetwork (`CLAUDE.md`)

- Has no ladder. Opens with `@.claude/architecture-quality-gate.md`, an import that `core.md` does not have. Adds a "Constraints" list: "domain (`services//`, double slash as in the source file) · persistence (`models.py`, `alembic/`) · presentation (`templates`, `static/`) · routing (`pocket/`, `app.py`)". Python/Flask-specific, extends core.
- "never imports Flask, `request` or templates." Stack-specific form of the cpp.md rule on domain logic in adapters.
- Invariants numbered 10 to 12, for example "10. **One owning module per domain**" and "12. **No business logic in rendering**". Same ideas as cpp.md hard invariants 1 and 3, with Python paths.
- "plus an output dump for pricing-sized domains". Extends "refactor first" with an extra check.
- Then the C++ Engineering Constraints section, identical in content to `cpp.md`.

## GeniusSDK (`AGENTS.md`, same size as `CLAUDE.md`)

- Title "# Ponytail, lazy senior dev mode". Ladder identical to `core.md` except one bullet: "Mark intentional simplifications with a `ponytail:` comment. If the shortcut has a known ceiling ... the comment names the ceiling and the upgrade path." `core.md` says "Mark deliberate simplifications that cut a real corner with a known ceiling". Wording differs, meaning close.
- C++ section identical to `cpp.md`.

## SuperGenius (`CLAUDE.md`)

- "see the global CLAUDE.md for coding standards". Relies on a personal global file that `core.md` does not replace.
- "Build-System Pre-PR Checklist": "Run `/gsd-code-review` with this checklist before any PR that touches builds". CMake artifact routing, `find_package(Python3 ...)`, no POSIX shell, absent submodules. Extends cpp.md, project-specific.
- "Architecture Constraints (always follow)" and three "hard invariants" mapped to `src/`, gRPC and CRDT layers ("No business logic in the transport layer"). Same ideas as cpp.md, project paths.
- "enforced by ctest, CI, or the `/gsd-code-review` gate". Names GSD gates where cpp.md says generic automated checks.
- C++ section identical to `cpp.md`.

## GeniusSoftwareManager (`CLAUDE.md`)

- No C++ and no shared-rule text. A GSD-generated file: project and stack for Bun, Hono, SQLite, Vitest.
- "Before using Edit, Write, or other file-changing tools, start work through a GSD command". Extends core.md with a GSD gate; conflicts with working outside GSD.
- "Never push to remote unless the user explicitly asks you to push." and "Never push to remote before running a full regression test suite." Shipping rules not in core.md.
- "Conventions not yet established." Empty, so core.md would fill the gap.

## genius-ai-boss (`CLAUDE.md`)

- GSD-generated project and stack sections, then "Build Rules (non-negotiable)": "Configure only from `build/<Platform>/<BuildType>/`", "A broken build directory is deleted, not reconfigured". Extends cpp.md, project-specific.
- "Architecture Constraints" and invariants with `backend/src/<domain>/`, `api-specs/` paths. Same ideas, project paths.
- C++ section is a reworded and shortened copy of `cpp.md` (headings one level deeper, bullet lists folded into sentences, "protocol constant" dropped from the DRY item, "split it" instead of "split them"). Meaning close, text differs.
- "Build-System Pre-PR Checklist" (same as SuperGenius).
- "CI Policy: No Blind Reruns (MANDATORY)": "NEVER use `gh run rerun --failed`". Extends core.md with a CI rule.
- Ends with "Architecture Quality Gate". Extends core.md.
- Also GSD workflow enforcement, same as GeniusSoftwareManager.

## GeniusCognitiveSystem (`CLAUDE.md`)

- "# Explicit Instructions" with the same Python constraints and invariants 10 to 12 as GeniusNetwork (copy, plain text without bold). Names `services/pricing/` and `docs/PRICING_RULES.md`.
- C++ section identical to `cpp.md`, although the project is Python/Flask by its own constraints. Probably a copy that does not apply.
