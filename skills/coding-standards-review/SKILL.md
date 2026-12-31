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

The reviewer loads the language rules for each language in the diff and applies the manual review rules `REV-009` to `REV-025`. Each of those rules names the language sections it applies; the topic index in `coding-standards.md` maps the nine checks to theirs.

- The pass is one pass inside the existing review call at every depth, with no added review round and no added engine invocation.
- A standards finding is a violation of a rule or a checklist item, not a style preference, and is never `Info` (`REV-034`): it is a `Warning`, or `Critical` when it also causes or risks a bug, and the calling reviewer re-rates any the engine reports as `Info`.
- An unaccepted finding withholds `gate_verdict: APPROVED`. What counts as acceptance is `REV-035`: a fix, or a reason recorded with the approval the rule's `exceptions` entry names.
- The pass depends on the calling reviewer, and adoption demonstrates it.
- The outcome is one of `no_violations`, `findings`, `not_applicable` and `generated_only`, and each is stated explicitly with its reason; none is implied by silence.

## Recording the pass

This is the one place the evidence block's shape is written; `REV-029` points here. Inside the real `## Coding standards pass` section, one fenced `json` block. The example is a placeholder: no copy of it passes the gate as written, because its version is not the approved package's.

```json
{
  "standards_version": "<the approved package version>",
  "outcome": "no_violations",
  "languages": ["python"],
  "files": ["gda.py"],
  "automated_checks": [
    {"tool": "python -m unittest discover -s tests", "version": "Python 3.13.0",
     "command": "python -m unittest discover -s tests", "status": "passed", "exit_status": 0,
     "result": "Ran 216 tests, OK", "files": ["tests"]},
    {"tool": "clang-tidy", "version": null, "command": null, "status": "unavailable",
     "exit_status": null, "result": "clang-tidy is not installed on this machine", "files": []}
  ],
  "manual_rules": ["CORE-004", "PY-012", "CLEAN-001"],
  "cleanup": {"reviewed_in_full": ["gda.py"], "corrected": 0, "remaining": [], "excluded": []},
  "findings": [],
  "missing_verification": [
    {"check": "clang-tidy", "impact": "The rules clang-tidy checks were read by hand only.",
     "rule": null, "exception": null}
  ],
  "exceptions": [],
  "disposition": "pass"
}
```

- `standards_version` is the installed package's version, the one `manifest.json` records.
- `outcome` is `no_violations`, `findings`, `not_applicable` or `generated_only`. `not_applicable` needs a `reason` and may leave `languages` empty.
- `languages` and `files` list the covered languages in the diff, written `cpp`, `dart`, `python` or `typescript`, and the files reviewed. Every file reviewed in full and every file a finding cites is in `files` and has its language in `languages`.
- `automated_checks`: each entry has `tool`, `version`, `command`, `status` (`passed`, `failed`, `not_run` or `unavailable`), `exit_status`, `result` and `files`. A check that ran carries its version, its command and its exit status, and lists the files it covered. A check that did not run carries `null` for those three, and its `result` says why. The `result` of a passed check is what it printed, and a passed check exited 0; of a failed check, its diagnostics. A failed check has its violations as findings. A tool that could not finish, because it is not installed, is not configured for the project, or stopped before it could report, is `not_run` or `unavailable`, with what happened as its `result`.
- `manual_rules`: the rule IDs applied by reading, each a rule of the package.
- A record names its checks: unless the outcome is `not_applicable`, `automated_checks` or `missing_verification` is not empty. Silence is no evidence.
- `cleanup`: `reviewed_in_full`, `corrected`, `remaining` and `excluded`. `corrected` counts the violations the full-file cleanup corrected; it is never fewer than the findings recorded as `existing` and `fixed`. `remaining` holds the IDs of the findings recorded as `accepted`, and nothing else. Each entry of `excluded` has `path`, `reason`, `exception` and `rule`: its reason is `generated`, `vendored` or `third_party` (`CLEAN-036`), or it stands under an approved exception that covers its rule.
- `findings`: each has `id`, `rule` (a rule of the package), `severity` (`warning` or `critical`), `origin` (`introduced` for a violation new in the change, `existing` for one the full-file cleanup found in a modified file), `path`, `line`, `description`, `evidence`, `correction`, `disposition` (`fixed`, `accepted` or `open`), `exception` and `approval`. A finding cites a file in `files`, and a finding whose origin is `existing` cites one in `cleanup.reviewed_in_full`. A finding recorded as `accepted` names an approved exception or an approval (`REV-035`). An approval is an object with `kind`, one of the kinds the rule's `exceptions` entry names, and `reference`, the record of who approved and where. A project exception is an approved ID, so it stands in `exception`. A finding is never accepted on a rule whose `exceptions` entry is `none`: the package accepts that rule by a fix alone.
- `missing_verification`: each entry has `check`, `impact`, `rule` and `exception`. A check recorded as `not_run` or `unavailable` has an entry whose `check` is its `tool`, stating the impact of not having run it. An exception on an entry names the rule it covers.
- `exceptions`: the IDs of the project's approved exceptions the review applies.
- `disposition`: the overall result, `pass` or `fail`. Only `pass` passes the gate.

The gate, `gda.py gsd evidence`, rejects: a record without the field or a real section; a block that does not parse or that lacks a key of the right type; a value that is nothing but an angle-bracketed placeholder; a `standards_version` other than the approved package's; a `disposition` other than `pass`; an `outcome` that does not match `findings` (`findings` needs a non-empty list, and `no_violations`, `generated_only` and `not_applicable` need an empty one); a language of a reviewed or cited file that is not in `languages`; a finding whose `rule` is not a rule of the package or that is `open`; a finding recorded as `accepted` that names neither an approved exception nor an approval, or that is accepted on a rule the package accepts by a fix alone; two findings with one id; a `manual_rules` entry that is not a rule of the package; an automated check without a tool, a status among the four, a result and its list of files; a check that ran without its version, its command, its exit status or the files it covered, a check that passed and did not exit 0, or one that did not run without `null` for them; a failed check with no finding; a check that did not run with no `missing_verification` entry; a record, other than `not_applicable`, with neither a check nor a missing verification; a finding that cites a file outside `files`, or an `existing` finding outside `cleanup.reviewed_in_full`; an approval whose kind the rule does not name; an empty `manual_rules` unless the outcome is `not_applicable`; `not_applicable` or `generated_only` with a file reviewed in full; a `corrected` count that is negative or fewer than the findings recorded as existing and fixed; a `remaining` list that is not exactly the accepted findings; an excluded file with another reason than the three categories and no approved exception; an exception named in `exceptions`, on a finding, on an excluded file or on a `missing_verification` entry that the project's file did not hold at the base revision, or that covers a different rule; and a changed file in a covered language, or a CMake file, still present at the head, that is not in `files`, or that is in neither `cleanup.reviewed_in_full` nor `cleanup.excluded`.

## Exceptions

Cite only an ID in the project's `standards-exceptions.json` (`AUTO-019`, `AUTO-020`), and only one the gate will find at the base revision (`AUTO-023`). An implementation agent does not exempt its own change (`AUTO-022`).

## Limits

This skill does not override the instructions of the reviewer agent that loads it. The enforcement this repository controls is the gate, `gda.py gsd evidence`, which rejects a record whose evidence is absent or unsupported.

## Convergence

Follow the shared convergence rules in the Workflow cost section of the AGENTS.md rules block (`rules/core.md` in GeniusDevAgent); that section is the single full copy.

## PR evidence handoff

At the PR gate, including quick tasks, follow the committed PR review evidence contract in [codex-review](../codex-review/SKILL.md). Do not create another review database.
