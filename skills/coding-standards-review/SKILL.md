---
name: coding-standards-review
description: Load the installed engineering standards offline and selectively and apply their cleanup, review and autonomy rules when planning, implementing, reviewing or verifying C++, Dart, Python, TypeScript or JavaScript. Use for the coding-standards pass inside every code review, at every depth, and for recording the evidence block the PR gate validates.
---

# Coding standards review

This skill carries no rule text. The rules live in the standards package installed beside this file, under `standards/`; every section below names rule IDs and points there. The pass is one pass inside the existing review call: no added review round and no added engine invocation.

## Standards are local

The standards are installed beside this file: `standards/coding-standards.md`, `cpp.md`, `dart.md`, `python.md`, `typescript.md`, `review-checklist.md`, `cleanup.md`, `autonomy.md` and `manifest.json`, with `standards_tool.py`. `coding-standards.md` is the entry point: it holds the precedence rules, the language index and the topic index.

Load them from this skill's folder, offline and selectively:

```bash
python3 standards_tool.py resolve --languages <cpp,dart,python,typescript> [--review] [--repo <project>]
```

It prints the ordered local files as JSON with their SHA-256 and exits 1 when one is missing or changed. When it fails, stop and report: do not work from memory and do not open the online handbook for a task. Load only what it lists for the languages in the task; never paste the whole package into a prompt. `resolve` does not list `cleanup.md` or `autonomy.md`: read them from this folder by path when a task needs the `CLEAN` or `AUTO` rules. Pass `--review` when the task reviews a change, and `--repo` so the project's `standards-exceptions.json` is listed when it has one.

Installed locations: `~/.claude/skills/coding-standards-review/` for Claude Code and `~/.agents/skills/coding-standards-review/` for Codex and Copilot.

## Roles

- Planner and plan checker: plan each task to meet the `CLEAN` rules and its language rules, and name the formatter, static analysis and evidence the task must produce.
- Executor: apply the project's approved formatter to every modified file, perform the full-file cleanup, run the project's tools without installing or changing them, and record the evidence `REV-005` lists.
- Verifier and reviewer: apply the review rules, `REV-009` to `REV-025`, and read the executor's evidence against `REV-005`.

## The pass

The reviewer loads the language rules for each language in the diff and applies the manual review rules `REV-009` to `REV-025`, using the topic index in `coding-standards.md` to find the rules for each check.

- The pass is one pass inside the existing review call at every depth, with no added review round and no added engine invocation.
- A standards finding is a violation of a rule or a checklist item, not a style preference, and is never `Info`: it is a `Warning`, or `Critical` when it also causes or risks a bug, and the calling reviewer re-rates any the engine reports as `Info`.
- An unaccepted finding withholds `gate_verdict: APPROVED`. Acceptance is a fix, or a reason recorded with the approval the rule's `exceptions` entry names: the team lead or the owner for a Required rule, a compelling reason for a Recommended one, an approved ID in the project's `standards-exceptions.json` for a project exception. A rule whose entry is `none` is accepted by a fix alone.
- The pass depends on the calling reviewer, and adoption demonstrates it.
- The outcome is one of `no_violations`, `findings`, `not_applicable` and `generated_only`, and each is stated explicitly with its reason; none is implied by silence.

## Recording the pass

This is the one place the evidence block's shape is written; `REV-029` points here. Inside the real `## Coding standards pass` section, one fenced `json` block:

```json
{
  "standards_version": "<the approved package version>",
  "outcome": "no_violations",
  "languages": ["python"],
  "files": ["gda.py"],
  "automated_checks": [{"tool": "python -m unittest discover -s tests", "status": "passed",
                        "result": "Ran 150 tests, OK, exit 0", "files": ["tests"]}],
  "manual_rules": ["CORE-004", "PY-012", "CLEAN-001"],
  "cleanup": {"reviewed_in_full": ["gda.py"], "corrected": 0, "remaining": [], "excluded": []},
  "findings": [],
  "missing_verification": [],
  "exceptions": [],
  "disposition": "pass"
}
```

- `standards_version` is the installed package's version, the one `manifest.json` records.
- `outcome` is `no_violations`, `findings`, `not_applicable` or `generated_only`. `not_applicable` needs a `reason` and may leave `languages` empty.
- `languages` and `files` list the covered languages in the diff, written `cpp`, `dart`, `python` or `typescript`, and the files reviewed.
- `automated_checks`: each entry has `tool`, `status` (`passed`, `failed`, `not_run` or `unavailable`), `result` and `files`, the files the tool covered, which may be empty only for a check that did not run.
- `manual_rules`: the rule IDs applied by reading, each a rule of the package.
- `cleanup`: `reviewed_in_full`, `corrected`, `remaining` and `excluded`, each excluded file with its reason.
- `findings`: each has `id`, `rule` (a rule of the package), `severity` (`warning` or `critical`), `origin` (`introduced` for a violation new in the change, `existing` for one the full-file cleanup found in a modified file), `path`, `line`, `description`, `evidence`, `correction`, `disposition` (`fixed`, `accepted` or `open`) and `exception`.
- `missing_verification`: each entry has `check`, `impact` and `exception`.
- `exceptions`: the IDs of the project's approved exceptions the review applies.
- `disposition`: the overall result.

The gate, `gda.py gsd evidence`, rejects: a record without the field or a real section; a block that does not parse or that lacks a key of the right type; a `standards_version` other than the approved package's; an `outcome` that does not match `findings` (`findings` needs a non-empty list, and `no_violations`, `generated_only` and `not_applicable` need an empty one); a finding whose `rule` is not a rule of the package or that is `open`; a `manual_rules` entry that is not a rule of the package; a check status outside the four, `passed` without a result, or an automated check without its list of files; an empty `manual_rules` unless the outcome is `not_applicable`; an exception named in `exceptions`, in a finding, in a `missing_verification` entry or on an excluded file, that the project's file did not hold at the base revision; and a changed file in a covered language, still present at the head, that is not in `files`, or that is in neither `cleanup.reviewed_in_full` nor `cleanup.excluded`. The example above is a placeholder: its version is not the approved package's, so a copy of it as written never passes.

## Exceptions

Cite only an ID in the project's `standards-exceptions.json` (`AUTO-019`, `AUTO-020`), and only one the gate will find at the base revision (`AUTO-023`). An implementation agent does not exempt its own change (`AUTO-022`).

## Limits

This skill does not override the instructions of the reviewer agent that loads it. The enforcement this repository controls is the gate, `gda.py gsd evidence`, which rejects a record whose evidence is absent or unsupported.

## Convergence

Follow the shared convergence rules in the Workflow cost section of the AGENTS.md rules block (`rules/core.md` in GeniusDevAgent); that section is the single full copy.

## PR evidence handoff

At the PR gate, including quick tasks, follow the committed PR review evidence contract in [codex-review](../codex-review/SKILL.md). Do not create another review database.
