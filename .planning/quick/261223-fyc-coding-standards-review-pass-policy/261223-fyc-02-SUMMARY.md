---
phase: 261223-fyc
plan: 02
subsystem: tooling
tags: [standards, evidence-gate, review-budget, installer, python]

requires:
  - phase: 261223-fyc (first round, merged policy)
    provides: the coding-standards pass section check in gsd_evidence and the coding-standards-review skill
provides:
  - "standards_tool.py: resolve, check, index, upstream, snapshot, freeze over the standards package"
  - "gda.py: the tool and the standards documents install beside their skill; check runs the package check; gda.py standards <command>"
  - "review_budget.py --extension REFERENCE: one owner-authorized attempt per task and gate"
  - "gsd evidence: a structured, validated evidence block inside the pass section, cleanup cross-check, base-revision exceptions"
  - "coding-standards-review registered for planner, plan checker, executor and verifier"
affects: [261223-fyc plan 01 (standards documents), 261223-fyc plan 03 (skills and rules), PR #34 (gda.py module split)]

tech-stack:
  added: []
  patterns:
    - "one implementation of rule parsing and package validation, in standards_tool.py, run by gda.py as a subprocess"
    - "markdown_blocks exposes fenced blocks; the Markdown parser gains no features"

key-files:
  created: [standards_tool.py, tests/test_standards.py]
  modified: [gda.py, skills/codex-review/review_budget.py, tests/test_check.py, tests/test_install.py,
             tests/test_review_budget.py, tests/test_gsd.py, tests/test_gsd_evidence.py]

key-decisions:
  - "Every level-3 heading in a standards document is a rule; anything else is reported as a malformed rule heading"
  - "Snapshot section keys are the maximal leading number of a numbered heading, or the whole heading text of an unnumbered one"
  - "languages entries in the evidence block are exactly cpp, dart, python, typescript, as the plan states, not the capitalised form in the design example"
  - "The gate validates a finding's origin and the top-level exceptions list, per the coordinator's addendum"
  - "Hashes are computed over LF-normalised bytes so a checkout cannot change them"

patterns-established:
  - "Package problems are reported as one 'path: message' line each; the tool prints them to stdout and exits 1"
  - "Network commands take their fetch function as a parameter, so tests pass a double and never touch the network"

requirements-completed:
  - "Owner section 4: programmatic rule identifiers, no second source of truth"
  - "Owner section 5: offline, selective, deterministic standards resolution with explicit failure"
  - "Owner section 6: distribution, manifest, maintenance command, version per review"
  - "Owner section 13: structured findings and evidence; unsupported evidence rejected; Markdown parser not expanded"
  - "Owner section 16: project exceptions that an implementation cannot grant itself"
  - "Owner section 17: regression tests for local standards, review evidence, budget history, distribution"
  - "Owner section 1: one owner-authorized review attempt through an extension mechanism"

duration: 34min
completed: 2026-12-24
---

# Quick Task 261223-fyc Plan 02: Standards tooling and the evidence gate Summary

`standards_tool.py` parses the rule Markdown and validates the package; `gda.py` installs the tool and the documents beside their skill, runs the package check and delegates a `standards` subcommand; the review launcher admits one recorded owner extension per gate; `gda.py gsd evidence` now rejects a final record whose pass section lacks a valid, version-bound evidence block, names an open finding or an unapproved exception, or leaves a changed source file unreviewed.

## Commits

| Task | Commit | Subject |
| --- | --- | --- |
| 2.1 | `069b862` | standards: add the local standards tool |
| 2.2 | `22383c9` | gda: install the standards beside their skill and check the package |
| 2.3 | `112b1f7` | review budget: admit one owner-authorized extension per gate |
| 2.4 | `d4877f8` | gsd evidence: require structured coding standards evidence |

Base: `147f646`. Nothing was pushed. No `STATE.md`, `ROADMAP.md` or `REQUIREMENTS.md` was created or touched; this summary is not committed.

## Verification (real results, run from the worktree root)

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` (3.14.7), after Task 2.4 | `Ran 191 tests in 98.926s`, `OK`, exit 0 |
| `/usr/bin/python3 -m unittest discover -s tests` (3.9.6), after Task 2.4 | `Ran 191 tests in 93.097s`, `OK`, exit 0 |
| `python3 gda.py check` in this worktree | prints exactly `standards: package missing`, exit 1 |
| `python3 gda.py standards check` in this worktree | prints `standards/manifest.json: package missing`, exit 1 |
| Task 2.1 alone, 3.14 / 3.9 | `Ran 18 tests`, `OK` on both |
| Task 2.2 alone, 3.14 / 3.9 | `Ran 53 tests`, `OK` on both |
| Task 2.3 alone, 3.14 / 3.9 | `Ran 12 tests`, `OK` on both |
| Extraction vs the agreed reference on the five real pages, 3.14 and 3.9 | byte-identical for cpp, dart, python, typescript, handbook |
| Refactor of `strip_code_and_comments` | identical to the base revision's scanner on 13 adversarial inputs; all 35 existing Markdown fixtures unchanged |
| Lines over 120 columns in new or modified Python | none (the one long line in `gda.py` is pre-existing and untouched) |

The logs are `/tmp/261223-fyc-p2-full.log`, `/tmp/261223-fyc-p2-full-39.log`, `/tmp/261223-fyc-p2-t4-check.log` and the per-task `t1` to `t3` logs.

## Two corrections received during execution

1. **Extraction algorithm (Task 2.1).** The first reference glued words at inline boundaries. The tool implements the second reference instead (`extract2.py`): a run of text is separated from an inline element beside it unless the next character is punctuation; `pre` content is kept byte for byte; permanent-link anchors are dropped, so headings no longer end with a pilcrow. Consequence for documents: a numbered heading always has a space or a dot after its number, and the coverage keys of an unnumbered page (the landing page) are the whole heading text.
2. **Evidence block addendum (Task 2.4).** Two fields were added: a top-level `exceptions` list of text, each id approved at the base revision, and `origin` on every finding (`introduced` or `existing`). `cleanup.remaining` is a list of text. Both are implemented and tested.

## Contract for the other plans

### `standards_tool.py`

Standard library only, Python 3.9+. The default standards folder is `standards` beside the tool; every command accepts `--standards DIR`. Error lines are `path: message`; paths inside the package are printed as `standards/<name>`, the exceptions file and `rules/cpp.md` relative to `--repo`.

| Command | Options | Output | Exit codes |
| --- | --- | --- | --- |
| `resolve` | `--languages a,b` (names `cpp`, `c++`, `dart`, `python`, `typescript`, any case), `--review`, `--repo PROJECT` | JSON on stdout | 0; 1 when a file is missing, unlisted, or differs from its manifest hash |
| `check` | `--repo PROJECT` | one `path: message` line per problem on stdout, or `standards: ok` | 0; 1 |
| `index` | `--namespace X`, `--languages a,b` | JSON on stdout | 0; 1 when the manifest cannot be read |
| `upstream` | | `id: unchanged`, or `id: changed; ...` followed by a unified diff, or `id: fetch failed: ...` | 0 unchanged; 1 any differs; 2 any fetch failed |
| `snapshot` | | `id: snapshot written, <hash>` | 0; 2 when any fetch failed, writing nothing |
| `freeze` | | `freeze: wrote N document hashes to standards/manifest.json` | 0; 1 when a document is missing, writing nothing |

`resolve` JSON:
```json
{"version": "1.0.0",
 "files": [{"path": "<absolute path>", "sha256": "<64 hex>"}, ...],
 "exceptions": {"path": "<repo>/standards-exceptions.json", "sha256": "<64 hex>"} }
```
`files` is, in order: `coding-standards.md`, then one file per language in the order given (every language in the canonical order cpp, dart, python, typescript when `--languages` is absent), then `review-checklist.md` when `--review` is given. `exceptions` is `null` when the repository has no exceptions file. Every listed file must be in the manifest with a matching hash.

`index` JSON: `{"version": ..., "rules": [{"id", "title", "document", "line", "origin", "classification", "applies": [..], "severity", "check", "manual", "source": [..], "exceptions": [..]}, ...]}` in document order. `--namespace X` keeps rules whose ID prefix is `X`. `--languages` keeps rules whose `applies` contains one of the languages (any case) or `all`.

Hashes (`manifest.documents[].sha256`, `sources[].sha256` and the hashes above) are SHA-256 over the file's bytes with CRLF folded to LF, which is also what the installer writes.

### What `check` enforces, which a document author must match

**Manifest** (`standards/manifest.json`): all six keys present: `version` (non-empty text), `sources` (each `id`, `title`, `url`, `revision`, `retrieved`, `sha256` 64 hex, `snapshot` a relative path without `..`), `documents` (each `path`, `sha256`, `namespaces` list of text, `sources` list of known source ids), `namespaces` (prefix to description), `superseded` (each `id`, `replaced_by`, `note`), `retired` (list of rule IDs). Every `*.md` directly in `standards/` must be listed in `documents`; every listed document and every snapshot file must exist with its hash. After editing a document run `python3 gda.py standards freeze`; after editing a source run `snapshot` (network).

**Rules.** Every level-3 heading in a document is a rule and must read `### ID · Title` with the middle dot and single spaces, where `ID` matches `[A-Z][A-Z0-9]*-[0-9]{3}`. On the next non-blank line, one line of space-separated backticked `key=value` tokens holding all eight keys: `origin` (`handbook` | `policy`), `classification` (`Required` | `Recommended` | `Required+Recommended`), `applies` (comma list, no empty item), `severity` (`Warning` | `Critical`), `check` (`tool:rule` or `none`), `manual` (text or `none`), `source` (comma list of `document:section` or `policy:reference`, each with a colon and both sides), `exceptions` (comma list from `team-lead`, `compelling-reason`, `owner-approval`, `project-exception`, `none`). Then non-empty requirement text up to the next `###` or `##`. IDs are unique across the package, their prefix must be a key of `namespaces`, and a `retired` ID must not be defined. A level-3 heading without the ` · ` separator is reported as `malformed rule heading`; use level 4 or bold for non-rule sub-headings. Rules run from the top of the document to `## Source coverage`.

**Source coverage.** A document whose manifest entry has a non-empty `sources` must end with `## Source coverage` and a table whose header row is exactly `| Source section | Requirement lines | Rules |`. One row per section of each source snapshot:
- Numbered headings of a page (levels 2 to 4) are keyed by their number, such as `1` or `4.5`; a page with numbered headings uses only those. The landing page, which has none, is keyed by the whole heading text of its unnumbered headings, with no pilcrow. A level-1 heading is the page title and closes a section.
- The middle cell is `none` or `N required, M recommended`, each part present only when non-zero (`1 required` is valid; `0 required` and `1 required, 0 recommended` are not).
- The last cell is `no requirement` or a comma list of rule IDs defined anywhere in the package.
- Reported: a section with no row; a row whose key is not a section; counts that differ from the snapshot's own `Required:` and `Recommended:` lines; `none` where the page has labelled lines; `no requirement` where the page has labelled lines; a required line citing no rule whose classification includes `Required` (and the same for `Recommended`); an unknown rule; a duplicate or malformed row. A document with no `sources` but a coverage table is reported too.

**ARCH.** With `--repo`, every `ARCH-NNN` named anywhere in the standards must appear in the repository's `rules/cpp.md`.

**Exceptions file** (`standards-exceptions.json` at the repository root, checked with `--repo`): `repository` (text) and `exceptions`, each entry with non-empty text `id`, `rule` (a defined rule ID), `reason`, `alternative`, `approval`, `review`, and a non-empty list of text `scope`; ids unique. Absent file: nothing checked.

Beyond the plan's list, `check` also reports a snapshot whose hash differs from the manifest, a `*.md` not listed in the manifest, and the `Recommended` counterpart of the classification rule. All three follow the design's "every coverage table matches its snapshot" and "every document exists with a matching hash".

### `gda.py`

- `desired_files` installs `coding-standards-review/standards_tool.py` (always, when the clone has it) and `coding-standards-review/standards/<name>` for every `standards/*.md` and `manifest.json`, in both skill folders; nothing else from `standards/` (snapshots stay out). Without `standards/` it prints one warning, `standards: package missing; no standards documents are installed`, and exits 0.
- `check` reports `standards: package missing` when `standards/` is absent, otherwise the tool's lines.
- `gda.py standards <check|index|resolve|upstream|snapshot|freeze> [options]` runs the tool with `--standards <clone>/standards` and, for `check` and `resolve`, `--repo <clone>`, then the given options (a user's own `--standards` or `--repo` comes last and wins). It returns the tool's exit code.
- `GSD_SKILLS` registers `coding-standards-review` for `gsd-planner`, `gsd-plan-checker`, `gsd-executor`, `gsd-verifier` and `gsd-code-reviewer`.

### `skills/codex-review/review_budget.py`

`--extension REFERENCE`: with a non-empty reference the gate limit for that invocation is `MAX_GATE_ATTEMPTS + 1` (3); `MAX_TASK_ATTEMPTS` and the effort rules are unchanged. At most one extension per task and gate; a second, with or without a reference, is `REVIEW_BUDGET_EXHAUSTED`. `--extension ""` or whitespace is refused as `CODEX_REVIEW_BLOCKED: --extension needs the reference to the owner's recorded decision` before anything is reserved. Every attempt is a row in the same `attempts` table; an `extension` column is added to a table from the previous version and holds the reference. Nothing is ever deleted or reset.

### Evidence block (`gda.py gsd evidence`)

Inside the real `## Coding standards pass` section, one fenced block whose info string begins with `json`. Duplicate keys make it invalid JSON. Required keys and types:

| Key | Type |
| --- | --- |
| `standards_version` | text, equal to `version` in the clone's `standards/manifest.json` |
| `outcome` | one of `no_violations`, `findings`, `not_applicable`, `generated_only` |
| `languages` | list of text; each entry exactly `cpp`, `dart`, `python` or `typescript`; non-empty unless `not_applicable` |
| `files` | list of text |
| `automated_checks` | list of objects with `tool` (text), `status` (`passed`, `failed`, `not_run`, `unavailable`), `result` (text; non-blank when `passed`) |
| `manual_rules` | list of text; non-empty unless `not_applicable` |
| `cleanup` | object: `reviewed_in_full` (list of text), `corrected` (number), `remaining` (list of text), `excluded` (list of objects with `path`, `reason`, optional `exception`) |
| `findings` | list; non-empty exactly when `outcome` is `findings` |
| `missing_verification` | list of objects with `check`, `impact` (text) and `exception` (text or null) |
| `exceptions` | list of text, each an id approved at the base revision; may be empty |
| `disposition` | text |
| `reason` | text, required when `outcome` is `not_applicable` |

Each finding: `id`, `rule` (matching `[A-Z][A-Z0-9]*-[0-9]{3}`), `severity` (`warning` | `critical`), `path`, `line` (number or null), `description`, `evidence`, `correction`, `disposition` (`fixed` | `accepted` | `open`), `exception` (text or null), `origin` (`introduced` | `existing`).

Rejection messages, each printed as `gsd evidence: <record path>: <message>` and exiting 1:
`missing coding standards pass section`; `missing coding standards evidence block`; `coding standards evidence is not valid JSON`; `coding standards evidence is not a JSON object`; `coding standards evidence: <key> is missing or has the wrong type`; `coding standards evidence: <languages|files|manual_rules|exceptions> must be a list of text`; `coding standards evidence: standards version differs from the approved package`; `coding standards evidence: outcome is missing or has the wrong type`; `coding standards evidence: not_applicable needs a reason`; `coding standards evidence: <outcome> needs a non-empty <languages|manual_rules>`; `coding standards evidence: unknown language <x>`; `coding standards evidence: automated_checks[<i>] must name a tool, a status and a result`; `a check that passed must carry its result`; `outcome does not match the findings`; `coding standards evidence: findings[<i>].<key> is missing or has the wrong type`; `coding standards evidence: findings[<i>].rule is not a rule identifier`; `coding standards evidence: findings[<i>].origin is missing or has the wrong type`; `coding standards evidence: findings[<i>].severity must be warning or critical`; `coding standards evidence: findings[<i>].disposition must be fixed, accepted or open`; `unaccepted coding standards finding <id>`; `coding standards evidence: missing_verification[<i>] must have check, impact and exception`; `coding standards evidence: cleanup<...>`; `<path> was changed but is not reviewed in full or excluded`; `exception <name> is not approved at the base revision`.

The cleanup cross-check covers each path in `git diff --diff-filter=d base...head` whose suffix is `.py .dart .ts .tsx .js .jsx .mjs .cjs .cpp .cc .cxx .hpp .hh .h .c` and that is not under `.planning/`: it must be in `files` and in `cleanup.reviewed_in_full` or in `cleanup.excluded`. Exceptions are read from `standards-exceptions.json` at the base revision with `git show`; absent or malformed there, nothing is approved. Without a package in the clone, `gsd evidence` fails with `standards: package missing`.

## Deviations from Plan

1. **[Rule 2 - missing validation] Blank extension at the function boundary.** `reserve()` itself refuses a non-empty, whitespace-only `extension`, not only `main()`, so a caller that bypasses the launcher cannot record a blank reference. Found while writing the Task 2.3 tests; one guard, committed in `112b1f7`.
2. **[Rule 3 - blocking] `main()` read `args.repo` for every tool command** although only `check` and `resolve` define it; found by the first Task 2.1 test run and fixed with `getattr` in `069b862`.
3. **[Rule 1 - bug] `_cleanup_problem` tested the `files` set with a list predicate**, rejecting every block; found by the pre-existing evidence tests in Task 2.4 and fixed in `d4877f8`.
4. **Scope choices the plan left open**, each the smallest that satisfies it: every level-3 heading is a rule (fail-closed); cited coverage rules may live in any document; `check` also verifies snapshot hashes, unlisted `*.md`, and the `Recommended` classification counterpart; `check` and `resolve` get `--repo <clone>` by default from `gda.py standards`; a malformed base `standards-exceptions.json` approves nothing rather than raising; hashes are over LF-normalised bytes.
5. **Fixture follows the plan over the design example.** The design's example block writes `"languages": ["Python"]`; the plan says each entry is one of `cpp`, `dart`, `python`, `typescript`. The gate and the tests follow the plan. The skill documents should say the same.
6. **`tests/test_review_budget.py` changed after Task 2.3's commit** (closing SQLite connections in the new helpers; only removes `ResourceWarning`s, no behaviour change) and is therefore part of `d4877f8` instead of `112b1f7`.
7. **Existing tests adjusted, not weakened:** `make_tree` in `tests/test_check.py` now writes a tool placeholder and a valid package, so the exact-count assertions hold; `test_real_repo_checks_clean` expects exactly `["standards: package missing"]` while the clone has no package and `[]` once it has one; `test_retired_skill_removed_with_empty_dirs` excludes the non-skill `coding-standards-review` entries from its "no skills left" assertion and asserts they remain.

## Known limits, recorded not hidden

- The gate checks shape and bindings. It does not read the evidence's meaning, and `cleanup.remaining` entries are not inspected beyond being text.
- `check` does not require every handbook-origin rule to be cited by a coverage row (not in the plan).
- `index` includes rules whose heading parses even when `check` would report a metadata problem; `check` is the gate.
- A `check` without `--repo` skips the ARCH and exceptions checks; `gda.py check` and `gda.py standards check` always pass `--repo`.

## Self-Check: PASSED

- `standards_tool.py`, `tests/test_standards.py` exist; `gda.py`, `skills/codex-review/review_budget.py` and the six test files carry the changes above.
- Commits `069b862`, `22383c9`, `112b1f7`, `d4877f8` are on `worktree-agent-a472cb5b82c43f753` above `147f646`; `git status` is clean; nothing was pushed.
