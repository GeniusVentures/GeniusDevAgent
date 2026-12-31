# Architecture review: 261223-fyc, coding-standards review pass (policy)

**Stage:** pull request, before merge. A policy change to the review process, submitted apart from any implementation it governs.
**Reviewed base:** `720f1bb9dad855f24e0cfca83018473bd5e7aafc` (`origin/main`)
**Reviewed head:** `6776132995674803e8daf23fb617aa3a14dacfbf` (code unchanged since `93fe3371dd4dda87ef63152f1869d9869c187692`; `6776132` touches three `.planning/` files only)
**Diff:** `git diff 720f1bb..6776132 -- . ':!.planning'`, 37 files, 10,107 insertions, 466 deletions.
**Reviewed on:** 2026-12-30.
**Verdict:** `APPROVED`. No blocker. Two warnings should be corrected before merge; one is three lines of test.

## Reviewing authority

The installed `architecture-review` and `architecture-memory` skills under the home folder, and the installed `codex-review/SKILL.md` and `review_budget.py`, are byte-identical to the base revision (explicit `diff` against `git show 720f1bb:<path>`, read-only). The installed launcher has no `--extension` option and `coding-standards-review` is not installed. This review was therefore conducted under the trusted base policy, not under any text the branch introduces. Consequence for the PR's own external review: the authorized extension attempt must run the branch's launcher by path, since the installed one refuses a third attempt.

## Reviewed paths

- Rules: `rules/core.md`, `rules/cpp.md`
- Skills: `skills/architecture-review/SKILL.md`, `skills/architecture-review/references/gsd-review-playbook.md`, `skills/codex-review/SKILL.md`, `skills/codex-review/review_budget.py`, `skills/coding-standards-review/SKILL.md` (new)
- Package: `standards/coding-standards.md`, `cpp.md`, `dart.md`, `python.md`, `typescript.md`, `review-checklist.md`, `cleanup.md`, `autonomy.md`, `manifest.json`, `standards/sources/*.txt` (five snapshots), `standards-exceptions.json`
- Tool and installer: `standards_tool.py` (new), `gda.py`
- Tests: `tests/test_gsd_evidence.py`, `test_adoption.py`, `test_standards.py`, `test_review_budget.py`, `test_skill_text.py`, `test_check.py`, `test_gsd.py`, `test_install.py`, `test_rules.py`
- Docs: `README.md`, `docs/rules-differences.md`, `docs/tool-checks.md`, `docs/tool-paths.md`

## Boundaries traced and how

1. **One definition per rule.** `standards_tool.py index` is the only reader of the rule format; `gda.py list_package_rule_ids` runs it as a subprocess (`gda.py:1304-1326`); the tests' `known` set is parsed from `### ` headings. `manifest.json` holds no rule text (`retired` is empty; `superseded` is a note). The ARCH rules in `coding-standards.md:243-299` carry an ID, one sentence and "Full text: the managed rules block", and `find_arch_problems` cross-checks each ARCH ID against `rules/cpp.md`. `rules/core.md` names the `CLEAN`, `REV` and `AUTO` rules by namespace without restating them. The 22 bullets removed from `rules/cpp.md` were mapped one by one to CPP rules: C++17→CPP-023, clang-format→063, clang-tidy→064, naming→016–022, braces→006/007, initialization→024, nullptr→026, casts→027, const→028, enum class→032, goto→033, floating point→038, macros→039, extensions→050, header docs→004/055, file header→003, algorithms→031, 100 lines→053, includes→052, include paths→062, member order→056. Every bullet that was unconditional at base is `Required` in the package; the two `Recommended` ones (100-line guideline, "when they make the code clearer") match the base's own hedging. Nothing was dropped or weakened.
2. **Package, tool, installer.** `_list_standards_files` (`gda.py:317-345`) installs the tool, `standards/*.md` and `manifest.json` into both skill targets; `sources/` never installs. `find_standards_errors` and `run_standards_tool` pass `--full`; `gda.py` holds no rule parser. Plain `standards_tool.py check` still validates the coverage table's shape and names what it skipped; `--full` on a missing snapshot fails closed (every row reports "not a section of the source page" plus the hash error).
3. **Evidence gate.** Base `gsd_evidence` compared line by line with head `check_gsd_evidence` and `_validate_review_record`: all 24 base checks preserved (revision regex, reviewers from base config only, policy SHA regex, empty diff, dirs/reviews, PLAN/SUMMARY presence and non-emptiness, engine parse, reviewer allowed, reviewer≠implementer, gate_verdict/status, base and policy binding, effort, four evidence fields, non-empty body, ancestor, post-approval diff, same exception set). The head is a strict superset. Exceptions are read with `git show <base>:standards-exceptions.json` (`_read_approved_exceptions`, called with `base` at `gda.py:1774`); absent or malformed means empty, so every cited exception is rejected. `_unique_pairs` and `_reject_duplicate_keys` have identical bodies.
4. **Launcher.** With `extension == ""` the early check is skipped, `limit` is 2 and the refusal reduces to the base's `gate >= 2 or total >= 12`. The engine invocation, timeout, prompt and result caps, and effort choices are unchanged. The extension is admitted only when `gate >= 2`, at most once (`extended >= 1`), with the task cap still applied; a routine call after an extension still refuses at `gate >= 2`. An old-schema database is migrated inside the same `BEGIN IMMEDIATE`.
5. **Trust and policy.** Every wording change in the two skills and the playbook narrows an exemption ("omit trivial style nits" → "omit subjective preferences"; "cosmetic churn" and "existing code" each gain a mandatory-standard carve-out) or names a mechanism the base already permitted (Workflow cost rule 5 at base: "Only explicit owner authorization may extend the budget"). No instruction lets a change be approved with less review than the base requires. The loader skill states plainly that it does not override its host agent and that the gate is the enforcement (`SKILL.md:80`); no skill claims an override it cannot make.
6. **Cleanup commits.** The lifted evidence helpers (boundary 3). Four truthiness→comparison rewrites in `gda.py` where `None`/`""` could differ from truthiness (`_commit`, `_resolve_codex_home_rel`, `_prune`, the `evidence` argparse guard): each operand is `str` or `Optional[str]`, so the pairs are equivalent. The launcher tests run the real `reserve()` on a real SQLite file and `main()` with only the engine and context lookup mocked.
7. **Tests.** `test_gsd_evidence` drives the real `gda.check_gsd_evidence` on real git fixtures; only the package version is mocked and rule IDs come through the real tool. `test_adoption` runs the real `gda.install` into a temp home, executes the installed tool by subprocess from the skill folder, and runs the gate on a repository with a real submodule. `test_standards` runs the real `tool.main()` on a tiny synthetic package to name each fault. No assertion is made against a shadow. Two gaps are recorded below.

## Verification performed

Read-only, from the repository root at `6776132`:

| Command | Result |
| --- | --- |
| `python3 gda.py check` | exit 0, no output |
| `python3 gda.py standards check` | `standards: ok`, exit 0 |
| `python3 standards_tool.py check --full --repo .` | `standards: ok`, exit 0 |
| `python3 standards_tool.py check` | `standards: ok` and the "not checked here" line, exit 0 |
| `python3 standards_tool.py index` | 311 rules, 0 duplicate IDs: ARCH 9, AUTO 23, CLEAN 45, CORE 26, CPP 65, DART 18, PY 32, REV 33, TS 60 |
| `python3 standards_tool.py resolve --languages python --review --repo .` | `coding-standards.md`, `python.md`, `review-checklist.md` and `standards-exceptions.json`, each with SHA-256, exit 0 |
| `python3 -m unittest discover -s tests -k test_gsd_evidence -k test_review_budget -k test_skill_text -k test_adoption -k test_standards` | `Ran 85 tests`, `OK`, exit 0 |

Explicit comparison of installed skills against the base, as recorded under "Reviewing authority".

## Verification not performed

- The full 212-test suite was not re-run; the Summary's results on 3.9.6, 3.11.6 and 3.14.7 are the implementer's, not mine.
- No formatter or linter exists for this repository; none was run.
- Fidelity of the 311 rules to the five handbook snapshots was not re-read. The coverage tables are validated against the snapshots by the tool; the Summary's 490-statement fidelity check was a same-model check, not this review.
- `261223-fyc-REVIEW.md` is untracked in the working tree and was not treated as evidence for any claim about review rounds 1 and 2.
- No external engine was run. This is the independent architecture review, not the Codex gate.

## Findings

### Warning 1 — The base-only read of `standards-exceptions.json` is not pinned by any test

- **Location:** `tests/test_gsd_evidence.py:586-606` (`test_exceptions_must_be_approved_at_the_base_revision`); the code it should protect is `gda.py:1629-1654` and `gda.py:1774`.
- **Evidence:** `make_repo` commits `base_files` at the base and never removes them, so every fixture that has an exceptions file has it at both base and head. The test's six assertions are: no file anywhere → rejected (cited from a finding and from `exceptions`); file at base, therefore also at head → accepted (four ways). Change line 1774 to read the head and every assertion still passes. `AUTO-023` (`standards/autonomy.md:149-153`) states the rule in the words the test name borrows: "An exception added in the same change it would excuse does not satisfy the gate."
- **Why it matters:** this is the mechanism behind the owner's section 16, "Do not allow an implementation agent to silently exempt its own changes", and the README advertises it in the same words (line 166). The code is right; nothing fails if it regresses.
- **Smallest correction:** one more assertion in that test: base without the file, `candidate_files={"standards-exceptions.json": approved}`, evidence citing `EX-1`, expect "is not approved at the base revision". Three lines.

### Warning 2 — Two policy rules exist only as un-numbered prose in the skill that says it carries no rule text

- **Location:** `skills/coding-standards-review/SKILL.md:35-36` ("is never `Info`"; "Acceptance is a fix, or a reason recorded with the approval the rule's `exceptions` entry names"); the same never-Info rule again at `skills/architecture-review/SKILL.md:104`.
- **Evidence:** the skill opens, "This skill carries no rule text … every section below names rule IDs and points there" (line 8). No REV rule states either. `REV-006` covers tool-reported violations only (`standards/review-checklist.md:39-43`); nothing covers the reviewer-found case or the acceptance of a finding. `test_every_rule_id_outside_the_package_names_a_rule` cannot see them because they carry no ID.
- **Why it matters:** the owner's sections 3 and 4 require one authoritative definition and a stable ID for every requirement. These two cannot be cited in a finding, indexed, or excepted, and one is duplicated across two skills. The CONTEXT records both as orchestrator proposals, so the PR body must carry them either way.
- **Smallest correction:** add two REV rules (a reviewer-found violation of a mandatory rule is never Info; acceptance is a fix or a reason with the approval the rule's `exceptions` entry names), point the two skill sentences at them, run `gda.py standards freeze`.

### Info 3 — The `--extension` reference is policy-bound, not code-verified

- **Location:** `skills/codex-review/review_budget.py`, `reserve` and `main`.
- **Evidence:** any non-empty string is accepted and stored beside the attempt. The base had the same trust model for `--reason` on medium effort, and the launcher's docstring (kept) says it is "not a security boundary or an approval mechanism". Workflow cost rule 5 and the codex-review skill carry the "must name the owner decision" requirement; the evidence gate does not read the attempts table.
- **Why it matters:** an implementation agent that runs the launcher can pass any reference. The enforcement is the policy and the PR review, as at base. Recorded so the owner sees it when approving the mechanism.

### Info 4 — The native review record the extension reference must name is uncommitted

- **Evidence:** `git status` lists `261223-fyc-REVIEW.md` as untracked. Workflow cost rule 5 requires the reference to name "the owner decision recorded in the native review record".
- **Correction:** commit the record before the authorized attempt, so the stored reference points into the history.

### Info 5 — A hand copy of the gate's key list in a test

- **Location:** `tests/test_skill_text.py:20-23` (`EVIDENCE_BLOCK_KEYS`).
- **Evidence:** the tuple is written out by hand and equals `gda.EVIDENCE_TEXT_KEYS + gda.EVIDENCE_LIST_KEYS + ("cleanup",)`. A key added to the gate would not fail this test.
- **Correction:** derive it from `gda`.

## Open items recorded by the implementer, judged

| Item | Judgement |
| --- | --- |
| `PY-010` enums (`gda.py`, `standards_tool.py` closed vocabularies) | Acceptable as recorded. `PY-010` allows `team-lead`; the owner's section 8 provides the record-and-proceed path; the Summary carries it for the owner's decision (item 2). Not excepted in `standards-exceptions.json`, so the owner decides at the PR: exception or conversion. |
| No formatter or linter adopted | Acceptable as recorded. `REV-008` requires a missing check to be recorded as missing, and it is. |
| `tests/test_fleet_update.py` depends on the machine's signing configuration | Acceptable. Not touched by this change; the three touched modules were fixed in `bc4414c`. |
| `ARCH` rules carry `severity=Warning` while an architecture review calls the breach a Blocker | Acceptable. `coding-standards.md:245` states the two scales; the architecture-review skill's Blocker classification is unchanged from base. |
| `build_` / `make_` rather than `create_` | Acceptable. Verb-noun (`PY-008`, Required) is met; `create_` is a preference read as applying to object factories. |
| The gate checks shape and bindings, not meaning | Acceptable. Explicit, and the same limit the base gate stated. |

## Owner-approved exceptions and decisions relied on, with the evidence that exists

- **The two exceptions in `standards-exceptions.json`** (`GDA-PY-TESTS`, `GDA-PY-MYPY`). Evidence: `261223-fyc-OWNER-EXTENSION.md` section 1, "Document the applicable pytest and mypy exceptions for GeniusDevAgent specifically", in a verbatim copy of an owner message dated 2026-12-23. What does not exist: any artifact independent of the implementer-side record (no signed commit, no PR comment, no issue). Final approval is the owner's approval of this PR.
- **The `--extension` mechanism.** The owner's text says "Use the approved extension mechanism", presupposing one. At the base there was a policy sentence (Workflow cost rule 5) and a skill sentence ("separately authorized extensions require an approved execution path") but no executable path: `review_budget.py` has no such option and `rules/core.md` does not mention one. The specifics (one attempt per gate, only after exhaustion, non-empty reference, stored in the attempts table) are the orchestrator's design (CONTEXT, design part 8). The owner authorized the attempt; the mechanism is approved, or not, by this PR.
- **The rule line in `rules/core.md` and the C++ Revision 2.0 link.** Named in `261223-fyc-OWNER-EXTENSION.md` section 1 ("Keep the shared coding standards requirement in rules/core.md", "Keep the C++ Revision 2.0 handbook reference"). Same evidence class as the first item.
- **Unsigned commits on this branch.** CONTEXT `<owner_decisions>` quotes "You don't need to sign the commits" dated 2026-12-29. A quoted sentence in an implementer-side record; no independent artifact. Not an architecture matter; recorded for completeness.

No exception was relied on to clear a finding. Both warnings stand on the diff as it is.

## Verdict

`APPROVED`. The change does what the owner's sections 1 to 19 ask: the rules have one home and stable IDs, the installer and the gate read them through one tool, the gate fails closed and honors only base-revision exceptions, the launcher's routine limits are untouched and the extension is exactly one attempt after exhaustion, and no review wording was loosened. The base gate's every check survives the cleanup.

Recommended before merge: Warning 1 (three lines of test) and Warning 2 (two REV rules and a freeze). Info 4 before the authorized extension attempt is launched.

## Re-review

**Reviewed head:** `0fd1160026f1b8e6b3efb27b3e41312b73fc4648`. Code commits after the head reviewed above: `9fa2438` and `72775dd`; `0fd1160` adds this record and the round 1 and 2 review record. Base unchanged: `720f1bb`. Reviewed on 2026-12-30, read-only; the working tree is clean apart from `.idea/`.

Confirmed at the new head:

- **Warning 1 — fixed.** `tests/test_gsd_evidence.py:607-611` places `standards-exceptions.json` only in `candidate_files` and requires "is not approved at the base revision". The mutation was reproduced independently: with `gda._read_approved_exceptions` patched in memory to read `HEAD` (no file touched), the test fails at line 610 with `0 != 1`; restored, it passes. The base-only read is now pinned.
- **Warning 2 — fixed.** `REV-034` and `REV-035` in `standards/review-checklist.md`, both `Required`, `exceptions=none`, sourced to the owner's sections 12 and 13; the `manifest.json` hash is refreshed; `gda.py check`, `gda.py standards check` and `standards_tool.py check --full --repo .` exit 0; the index holds 313 rules, 0 duplicates, REV 35. The skill's two bullets now point at the IDs. Residual, Info: `skills/architecture-review/SKILL.md:104` still states the never-Info rule for its own scale without citing `REV-034`; one token would tie the copy to its home.
- **Info 4 — fixed.** `261223-fyc-REVIEW.md` is tracked at `0fd1160`.
- **Info 5 — fixed.** `tests/test_skill_text.py:19-21` reads `EVIDENCE_BLOCK_KEYS` from `gda.EVIDENCE_TEXT_KEYS + gda.EVIDENCE_LIST_KEYS + ("cleanup",)`, with the comment saying why `cleanup` is named.
- **Info 3 — unchanged, as agreed;** recorded for the owner.

Tests run: `python3 -m unittest discover -s tests -k test_exceptions_must_be_approved_at_the_base_revision -k test_skill_text` → `Ran 13 tests`, `OK`, exit 0. The full suite was not re-run.

Records residual, Info: `261223-fyc-SUMMARY.md:493` still states 311 rules and REV 33; the index holds 313 and REV 35. One line.

**Verdict for `0fd1160`: `APPROVED`.** No blocker and no warning open. Two infos remain: the architecture-review sentence's missing `REV-034` citation, and the Summary's count.

## Re-review of the completion pass

**Stage:** pull request, before merge. The owner's directive of 2026-12-30 asked for the change to be completed against the original requirements; the pass that did it changed the design in four places (ruff, the evidence contract, the git isolation of the tests, enums), so the architecture gate ran again.
**Reviewed base:** `720f1bb9dad855f24e0cfca83018473bd5e7aafc` (`origin/main`)
**Reviewed head:** `9f69142` at the first review; `4e241df` at the confirmation. The diff reviewed is `git diff 720f1bb..9f69142 -- . ':!.planning'`, read for regression in full and in detail for the thirteen commits after `0fd1160`.
**Reviewed on:** 2026-12-30.
**Verdict:** `APPROVED` at `9f69142`. No blocker. Four warnings, each reproduced against the real package, and one defect in the new tests; all closed in `117fc8a` and `4e241df`. Confirmed at `4e241df`: `APPROVED`, no blocker and no warning open.

### Reviewing authority

A fresh read-only agent applied the installed `architecture-review` skill. It confirmed first that the installed skill is byte-identical to the trusted base copy (`cmp` against `git show 720f1bb:skills/architecture-review/SKILL.md`, exit 0). No instruction introduced by the change under review was treated as authority. It edited nothing and ran no external engine. This is the same-model architecture gate the repository's instructions require before a phase; it is not the independent engine review, which remains blocked.

### Reviewed paths

The commits after `0fd1160`: `64dcc35`, `a213645`, `d75c3b2`, `87a62c4`, `275d31e`, `07d5923`, `95dcf7b`, `2660ea1`, `bd16c8f`, `1900cc8`, `fffcab0`, `b9df655`, `bb6849f`, `9f69142`. The owner's instructions and the planning records: the owner extension, the design record, the summary and this file's first review.

### Boundaries traced and how

1. **Behavior-preserving commits.** `07d5923`: the syntax tree of each of the thirteen formatted files is identical, docstrings included. `95dcf7b`: every string constant that is not a docstring is unchanged except the removed `'calls.jsonl'`, and every call target is unchanged. The enum commits: all twenty constants keep their value and their type, and every command-line text is byte-identical. `275d31e`: all 113 assertions map one to one by their renames. One violation: the first enum commit's condition in `update` changed behavior for a state file holding `null`; repaired in `9f69142`.
2. **The evidence gate.** Each new binding probed with a block it should refuse and a record it should accept. Four refusals were missing and are added: a check that passed and did not exit 0, an approval of a kind the rule does not name, a record with neither a check nor a missing verification, and a finding that cites a file outside the record.
3. **Test isolation.** The five modules that run git call `isolate_git` in `setUp`. The three that do not never start a git that needs an identity or a signature. The helper changes what no test proved. The leak the review found was in two of the helper's own tests.
4. **The debt baseline.** The exclusion names five files, none of which this change touched, and nothing covered before is uncovered, because no formatter existed. `tests/test_tooling.py` is a gate and not a promise: changing one excluded file's bytes fails it with the message that names `CLEAN-040`.
5. **No weakened test.** Between `0fd1160` and `9f69142` no assertion was loosened or removed. Two were strengthened; the rest were re-expressed for the new required fields.
6. **No second copy, no hidden dependency.** One reader of the rule index, one map of source suffixes to languages, one placeholder pattern. `gda.py` imports nothing new; ruff is outside the import graph of both tools.

### Verification performed

By the reviewer, read-only: `ruff check` and `ruff format --check`, exit 0 each; `gda.py check` and `gda.py standards check`, exit 0; on Python 3.9.6, 160 tests of seven modules under a signing `HOME` and signing passed through the environment, `OK`, and the adoption, standards, skill-text and tooling modules, `OK`. Probes of `describe_evidence_problem` against the real package for each finding. By the orchestrator: the full suite on three interpreters, under a signing home, with environment pairs and with Windows text writes, recorded in the summary.

### Verification not performed

The reviewer did not run the full suite, Python 3.11 or 3.14, or Windows; it reasoned about the line-ending fix and did not run it. It did not check the 314 rules against their handbook snapshots. No external engine ran.

### Findings

| # | Severity | Finding | Disposition | Commit |
| --- | --- | --- | --- | --- |
| 1 | Warning | The gate did not bind `passed` to an exit status of 0. | Fixed: a check that passed exits 0. A failed check may exit 0, because some tools report violations and exit 0; it is bound to its findings. | `117fc8a` |
| 2 | Warning | An approval was bound to nothing but its being non-empty, although `REV-035` names the approval a rule allows. | Fixed: an approval is an object with a kind and a reference, the kind one the rule names; a project exception stands in `exception`. | `117fc8a` |
| 3 | Warning | A record could pass with no automated check and no missing verification. | Fixed: one of the two is required unless the outcome is `not_applicable`. | `117fc8a` |
| 4 | Warning | Two tests of the git isolation put a changed environment back into the process for the tests that followed. A verified defect, masked because no later test read it. | Fixed: the environment is held through a cleanup released last; a cleanup of the class proves it was restored. Checked by mutation. | `4e241df` |
| 5 | Info | The first enum commit changed behavior for one input while saying it did not; repaired two commits later. | Recorded in the summary and the design record. | none |
| 6 | Info | A finding could cite a file outside the reviewed files. | Fixed: a finding cites a file in `files`, an `existing` finding one reviewed in full. | `117fc8a` |
| 7 | Info | The contract did not say how a tool that ran and could not finish is recorded. | Fixed: the skill says `not_run` or `unavailable`, with what happened as the result. | `117fc8a` |
| 8 | Info | The tooling test imported the adoption module for a three-line helper. | Fixed: the helper moved to the shared-helper module. | `4e241df` |

### The two judgments asked

- **The ruff adoption is authorized.** The owner's section 14 lists formatting configuration, mandatory standards enforcement, CI check placement, tool version pinning and the incremental enforcement of debt as routine decisions. The tool is pinned and written into CI, `README.md` and `AGENTS.md`, so the adoption is not silent; it replaces no approved tool, because none existed; and both tools stay standard-library-only. It reverses the implementer's own earlier records, which had left the toolchain to the owner, so the pull request presents it as a routine decision the owner can reverse. It is not a governing-policy change: against the base, every check is tighter or equal, and nothing is approved with less review.
- **The five untouched files stay excluded.** Reformatting them here is the repository-wide reformat that `CLEAN-035` and the owner's section 9 reserve for the owner's approval. None of the five was touched by this change.

### Confirmation at `4e241df`

The same reviewer read the two commits that close the findings, `117fc8a` and `4e241df`. Its verdict for that head is `APPROVED`: no blocker, no warning open, no new finding above Info.

- Warning 1 closed: a check that passed with an exit status of 1 is refused; a failed check with exit 0 and a fixed finding passes, deliberately.
- Warning 2 closed: an approval whose kind the rule does not name is refused, a sentence is refused, a project exception with no ID is refused; the kind the rule names passes; an approved exception alone passes; a rule with the entry `none` is still accepted by a fix alone.
- Warning 3 closed: a record with neither a check nor a missing verification is refused for `no_violations` and `generated_only`, and passes for `not_applicable`.
- Warning 4 closed: the tests of the git isolation leave the environment as they found it; with a hold that is never released, the class reports the eight variables.

It also answered the two questions put to it. The fixture's default list of files, now one file, weakens no assertion: the one case that uses the default still names the specific message for a changed file outside the list, and every other consumer passes the list explicitly. The new bindings reject no legitimate record: a failed check that exits 0 with fixed findings, an existing violation corrected in a file reviewed in full, an approved project exception, a generated-only change with a check and an excluded generated file, and a change with no covered-language source all pass.

It ran, on Python 3.9.6 and all with exit 0: `ruff check`, `ruff format --check`, `gda.py check`, `gda.py standards check`, and the evidence, GSD, check, tooling, adoption, skill-text, review-budget and fleet-updater test modules. It did not run the full suite, Python 3.11 or 3.14, Windows, or any external engine.

One commit follows the confirmed head. `7a61b53` changes one test fixture of the git isolation: the path it writes into a git configuration is quoted and uses forward slashes, because git refuses a backslash it cannot read as an escape, and the fixture now checks the exit codes of its two commands. The first CI run on the pass failed that test on Windows for that reason. The reviewer has not read this commit. Its three suite runs are in the summary.

## Re-review of the two code commits after `4e241df`

**Stage:** pull request, before merge. **Reviewed base:** `4e241df`, the confirmed head above; the complete diff's base is still `720f1bb`. **Reviewed head:** `cb2ae845db9783b8b9ff101c8c2691d7d86abd9a`. **Delta:** `git diff 4e241df cb2ae84`, five commits. `7a61b53` (`tests/test_check.py`, +5/−3) and `cb2ae84` (`standards_tool.py` +18/−3, `tests/test_standards.py` +35) change code; `fd0c4a0`, `bc303f3` and `8df4035` touch four `.planning/` files only. The working tree's uncommitted edits to CONTEXT and SUMMARY were ignored. **Reviewed on:** 2026-12-31, read-only. **Reviewing authority:** the installed `architecture-review` and `architecture-memory` skills; their byte-identity to `720f1bb` is the orchestrator's comparison, consumed as reported and not recomputed. No instruction from the branch was treated as authority.

**What `cb2ae84` fixes, and why the tool is the right owner.** `index --languages cpp` listed 99 rules with no CPP and no ARCH rule. The C++ rules name their language as the handbook page does, `applies=C++` (69 rules alone, 18 more with other languages or the kinds `build`/`generated`/`tests`, 87 lines across four documents), the filter lower-cased that to `c++` and compared it with `cpp`, and `LANGUAGE_ALIASES` was applied to the command line alone. The fix adds `canonical_language` (`standards_tool.py:440-450`: strip, lower-case, map), calls it from `find_language_name` (behaviour-identical to the line it replaces) and from the filter (`:1217`). Reproduced from the unfiltered index: the old comparison selects 99 rules, 0 CPP, 0 ARCH; the new one 186, with the 61 CPP rules that list `C++` and all 9 ARCH. The alternative, rewriting each C++ rule to say `cpp`, is the weaker choice on every count the package imposes: it edits 87 metadata lines, and `freeze` (`:1319-1345`) must then rewrite four `documents[].sha256` values that `check` (`:900-905`) and `resolve` (`:1177-1178`) compare byte for byte; it changes the index output of those rules from `["C++"]` to `["cpp"]`, which `tests/test_standards.py:612` pins and any consumer of `applies` reads; it makes the C++ page the only page whose `applies` does not use the language's proper name while the manifest's own vocabulary says `C++` throughout (`namespaces.CPP`, `sources[0].title`, `superseded[0].id`); and it leaves the filter's asymmetry for the next page that names its language differently. The filter was the defect, the tool is the only reader of the rule format, and the fix is there. No page byte changed, so no freeze and no manifest change.

**Other comparisons.** `gda.py` never goes through `canonical_language` and does not need to: `_read_rule_index` (`:1574-1601`) runs `index` without `--languages` and reads only `id` and `exceptions`, so the gate was never affected; `check_gsd_evidence` (`:1835-1837`) validates the evidence block's `languages` by membership in `EVIDENCE_LANGUAGES` (`:1432-1441`) and refuses `C++` by name, fail-closed; `_describe_language_problem` (`:1978-1984`) compares canonical with canonical. The two review skills (`codex-review/SKILL.md:16`, `coding-standards-review/SKILL.md:17`) pass `<languages>` through and are the consumers the bug harmed. The `applies` vocabulary also holds `JavaScript` beside `TypeScript` and the kinds `build`, `generated`, `tests`; the command line refuses each by name, unchanged.

**Outputs.** `canonical_language` returns `name.strip().lower()` for every input except `c++`, so the only `applies` value it changes is `C++`. The index's `applies` field is still written from the raw page token (`:1226-1231`), `resolve` prints paths and hashes, `check` prints no language, and the one message that prints a language prints it as given (`:465`). Run at head: `resolve --languages C++ --review --repo .` exits 0 as before the delta; `index --languages cpp`, `C++` and `' C++ '` each print the same 186 rules; dart, python and typescript print 133, 146 and 175 under both filters.

**The tests.** Both run the real `tool.main` (`run`, `tests/test_standards.py:182-187`); no shadow. The fixture test pins exact ordered lists for `cpp` and `C++` beside the pre-existing exact list for `python`, so it pins exclusion as well as inclusion. The real-package test is an inclusion test: `expected` is the language's document, or for `cpp` the entries with `C++` in `applies` from `cpp.md` or an `ARCH-` ID (70: the 61 CPP rules, leaving out CPP-058 to CPP-061, which apply to build or generated files only, plus the 9 ARCH); `assertTrue(expected)` closes the empty-set pass, and `assertLessEqual` is the right shape because `listed` legitimately also holds the `all` rules. Mutation, in memory with `canonical_language` and `find_language_name` restored to their `4e241df` bodies: the fixture test fails for both `cpp` and `C++` (`['CORE-001', 'REV-001']`), the real-package `cpp` subtest fails with 70 of 70 missing from 99, and the other three languages pass under both; restored, all pass. Nothing is weaker than it reads.

**`7a61b53`.** The fixture's `.gitconfig` named the signing program by `str(path)`, which on Windows holds backslashes that a configuration value reads as escapes; `git init` and `git add` ran under it before isolation, nothing checked their exit codes, and the commit failed with no repository. The commit writes the path quoted with forward slashes (`.as_posix()`), which git accepts on every platform, and adds `check_returncode()` to both commands so a fixture that cannot be built fails at its cause. That is the root cause, not a skip or a platform guard. No assertion is loosened: the two assertions of `test_home_folder_never_reaches_a_fixture_repository` (`:340`, `:345`) are unchanged, `make_repo` has no caller besides the two isolation tests, and no other test writes a path into a configuration file.

**Scope.** Inside the approved design: one ten-line function in the one reader of the rule format, one call replaced, one line changed, one docstring; no command, flag, page, manifest, gate or policy added; a fixture repaired and strengthened. The owner's directives of 2026-12-30 and 2026-12-31 asked for defects fixed at their root, no test weakened, no scope expansion, and a live consumer pilot before rollout; the pilot found this, and the fix is the routine repair those directives allow.

**Verification performed**, read-only at `cb2ae84`: `ruff check` and `ruff format --check` at the CI-pinned 0.17.8 on the three changed files, exit 0 each; `gda.py check` and `gda.py standards check`, exit 0; `standards_tool.py check` and `check --full --repo .`, `standards: ok`; `index` 314 rules, 314 distinct; the filtered runs and the mutation above. **Not verified:** the suite was not run by the reviewer (the orchestrator ran it on both interpreters at this state and reports both passed); Windows was neither run nor simulated, and the committed records name no Windows CI run after `7a61b53`; the 314 rules were not re-read against their snapshots; no external engine ran.

**Findings.** No blocker, no warning. Three infos, none for this delta to carry: (1) `gda.EVIDENCE_LANGUAGES` and `tool.LANGUAGES` are two statements of the same four names with no test tying them; a fifth language would be accepted by the tool and refused by the gate until the enum is updated. (2) `index --languages ""` prints no rule and exits 0 while `resolve` with the same empty list loads every language; the same lines at `4e241df`. (3) The committed summary still named `4e241df` as the product code head and did not record `cb2ae84` or the pilot's finding. Infos 1 and 2 are closed in `afa1651`, `24cc65e` and `2cc1d12` and info 3 in the summary.

**Verdict for the complete diff at `cb2ae84`: `APPROVED`.** No blocker and no warning open. The two infos left standing at `0fd1160` (the architecture-review sentence's missing `REV-034` citation and the summary's rule count) are outside this delta and unchanged.

## Re-review of the two corrections after `cb2ae84`

**Stage:** pull request, before merge; component-only re-review under the Workflow cost rules (`rules/core.md`, items 2 and 3). **Reviewed base:** `cb2ae845db9783b8b9ff101c8c2691d7d86abd9a`, the head the previous re-review approved. **Reviewed head:** `24cc65ece09c3e37ec4a4f78347cfba9a18a31be`. **Delta:** `afa1651` (`standards_tool.py:481-482`, `tests/test_standards.py:632-635`) and `24cc65e` (`tests/test_gsd_evidence.py:18`, `755-761`); 15 lines added, 1 changed, no skill, rule, CI or review setting touched. **Reviewed on:** 2026-12-31, read-only, nothing written. The working tree's uncommitted record edits were ignored except part 22 of the design record, read for the reasoning.

**Reviewing authority.** The installed `architecture-review` skill, taken as identical to `origin/main 720f1bb` on the orchestrator's byte comparison of the four installed skills; consumed, not recomputed. No instruction the delta introduces was treated as authority.

**Traced.** `split_languages` has two callers, `main` at `standards_tool.py:1401` (`resolve`) and `:1405` (`index`), the only commands with `--languages` (`:1361-1363`, `:1379`). For `None` and for any value with a non-blank part it returns what it returned; only a value whose every part is blank changes, from `[]` to `None`, which is what its docstring always said. `resolve` read `[]` and `None` alike (`:1159-1163`): its output is unchanged for every input. `index` read `[]` as a filter by the empty set and printed `{"rules": []}` with exit 0 (`:1204-1207`, `:1219`); it now prints the whole index, exit 0. The unknown-name refusal (`:453-467`) raises inside the comprehension, so its message and exit 1 are unchanged. `gda.py` never passes the filter: `_read_rule_index` (`gda.py:1586-1596`) and `run_standards_tool` (`:213-233`) read the index whole; the skills name the option in prose only. The gate holds the names as `EvidenceLanguage` (`gda.py:1432-1441`, one consumer, the membership test at `:1836`) and as the values of `SOURCE_LANGUAGES` (`:1529-1545`), a suffix map the tool does not have; it reads the package through the tool's command and imports nothing of it (`:1575-1577`, design record part 2). One home would need an import across that boundary or the package's languages added to the index output and threaded into the gate, and either still leaves the suffix map a second copy: a design change for the owner, not a correction, as part 22 records. The tie test is therefore the right form. The index half of the new assertion runs the real command line through `tool.main` and compares every rule with the unfiltered index; the resolve half compares whole outputs and passes under both parsers, so it pins and does not discriminate. By direct Python call `index(standards, None, [])` still prints no rule; no caller does so and the command line can no longer produce it.

**Verification performed.** By the reviewer, read-only, Python 3.14.7, the tool run by path: `index` 314 rules; `--languages ""`, `" "` and `","` 314 rules each, exit 0; `",cpp,"` and `"cpp"` 186; `"bogus"` and `"cpp,bogus"` refused by name, exit 1; `resolve --languages ""` byte-identical to `resolve`; `resolve --languages python` lists the entry point and `python.md` only. The pre-fix tool, read from `git show cb2ae84:standards_tool.py` through stdin and written nowhere: `index --languages ""` printed 0 rules with exit 0; `resolve --languages ""` identical to today's. By the orchestrator at `24cc65e`, consumed: the suite on 3.9.6 and 3.14.7 (230 tests, OK), `ruff format --check`, `ruff check`, `gda.py check`, `gda.py standards check` exit 0; by in-memory mutation the index assertion fails under the old parser and the tie test fails with a fifth gate language.

**Verification not performed.** The reviewer did not run the suite, Python 3.9, ruff, Windows, any mutation or any external engine; it did not check the 314 rules against their snapshots or review the uncommitted record edits. The approval at `cb2ae84` and part 22 exist only in the working tree at this review.

**Findings.** No blocker, no warning. One Info, inherited and outside the delta: the names are also the values of `SOURCE_LANGUAGES` (`gda.py:1529-1545`), a hand tuple at `tests/test_skill_text.py:108` and prose at `skills/coding-standards-review/SKILL.md:17,71` and `README.md:162`, and no test binds those to the enum or the package; a fifth language would be forced into both enums by the new test and nowhere else, and a name without a suffix would silently cover no file. The info is closed in `2cc1d12` for the suffix map and the hand tuple; the prose copies are documentation and change with the language that prompts them.

**Verdict for the complete diff at `24cc65e`: `APPROVED`.** The fix sits in the one owner of the command-line value and changes one output, the one that contradicted the documented contract; no exit code, option or contract text changed and no consumer relied on the old output; the tie test makes two legitimate holders of one vocabulary fail loudly when they diverge.

## Re-review of the suffix-map and skill-example ties after `24cc65e`

**Stage:** pull request, before merge; component-only re-review under the Workflow cost rules (`rules/core.md:49-50`, items 2 and 3). **Reviewed base:** `24cc65ece09c3e37ec4a4f78347cfba9a18a31be`, the head the previous re-review approved. **Reviewed head:** `2cc1d12cb9256a8a76533005a81654e97f5c0ef7`. **Delta:** one commit, two test files, +5/−3. `tests/test_gsd_evidence.py:755-763` gains one assertion, `set(gda.SOURCE_LANGUAGES.values()) == set(gda.EVIDENCE_LANGUAGES)`, with its docstring extended by one sentence; `tests/test_skill_text.py:108` reads the skill example's languages against `gda.EVIDENCE_LANGUAGES` instead of a hand-written tuple of the four names. `git diff --stat 24cc65e 2cc1d12 -- gda.py standards_tool.py skills/` is empty: no product code, skill, rule, CI or review setting touched, no new test, fixture, helper or dependency. **Reviewed on:** 2026-12-31, read-only, nothing written; the working tree's uncommitted record edits were ignored except part 22 of the design record, read for the reasoning.

**Reviewing authority.** The installed `architecture-review` skill with its sibling `architecture-memory`, taken as identical to `origin/main 720f1bb` on the orchestrator's byte comparison; consumed, not recomputed. No instruction the delta introduces was treated as authority.

**Traced.** The gate requires a language in a record by one route only. A changed file's suffix passes through `_language_of` (`gda.py:1970-1975`: `SOURCE_LANGUAGES.get(suffix.lower())`, with a literal `cpp` for CMake files) and `_is_source_path` (`:2161-2163`) into `code_paths` (`:2333`); `_describe_cleanup_problem` (`:1778-1784`) demands the file in `files` and in `reviewed_in_full` or `excluded`; `_describe_language_problem` (`:1950-1953`, and `:1899` for a finding's path) demands its language in `languages`; `:1835-1837` demands every named language be in `EVIDENCE_LANGUAGES`, the values of `EvidenceLanguage` (`:1432-1441`), itself "a language the standards package covers". The suffix map is `:1529-1545`.

**The three questions asked.** (1) Set equality is the right invariant, and neither broken state is legitimate. A suffix whose language the gate refuses: in memory, `.rs → rust` makes `_is_source_path("foo.rs")` true and `_describe_language_problem` demand `rust`, which `:1836` refuses as unknown; every pull request touching such a file is rejected with no record that can pass. A gate language with no suffix: with the TypeScript suffixes removed, `_language_of("web/app.tsx")` is `None`, `_is_source_path` false and nothing demands the file or its language; the gate accepts `typescript` and no file can ever require it, the silent coverage hole the previous Info named. The CMake literal is a second route to `cpp`, which also has seven suffixes; were they removed the test would fail, correctly, since `.cpp` and `.h` files would be uncovered. The form is not vacuous, an empty map or vocabulary failing against the other, and its expression turns false under the mutation the orchestrator described. (2) The skill-text test loses nothing. The assertion sits under the comment "the example names languages in the gate's own vocabulary" (`test_skill_text.py:104`); the hand tuple was a fourth copy that happened to match (equal as sets today) and the oracle is now the thing the comment claims. Around it the test still checks each automated check's keys against `gda` (`:129-131`, the form Info 5 gave `EVIDENCE_BLOCK_KEYS` at `:29`) and still passes the filled example through the real gate for `{"gda.py"}` (`:135-141`), which refuses any language outside `EVIDENCE_LANGUAGES` at `:1836`; the example was and remains validated end to end. The one behavioural difference is that a consistent rename across package, enum and example no longer fails on a stale tuple, while `test_gsd_evidence.py:762` still ties the enum to the package, the one anchor. (3) No assertion is weakened: `:762` is byte-unchanged, `:763` is added, and the skill-text swap keeps the same `assertIn` per example language. No scope is added: the delta is the correction of the one Info the previous re-review left and touches only what it names; the commit message's two claims, a suffix for every gate language and one hand copy gone, are each accurate.

**Verification performed.** By the reviewer, read-only, Python 3.14.7 with `-B`: the two changed tests alone, `Ran 2 tests, OK`; by in-memory patching of `gda.SOURCE_LANGUAGES`, restored after each: the two sets equal today; removing `.py` turns the new assertion's expression false; `.rs → rust` is a demanded source path whose language `:1836` refuses; without the TypeScript suffixes `web/app.tsx` is no source path and no suffix yields `typescript`; `CMakeLists.txt` and `x.cmake` resolve to `cpp` beside seven C++ suffixes; the old hand tuple equals `EVIDENCE_LANGUAGES` as sets and the example's `python` is in it. By the orchestrator at `2cc1d12`, consumed: the suite on 3.9.6 and 3.14.7 (230 tests, OK), `ruff format --check` and `ruff check`, `gda.py check`, `gda.py standards check`, exit 0 each; by in-memory mutation the new assertion fails when one language has no suffix.

**Verification not performed.** The reviewer did not run the suite, Python 3.9, ruff, Windows or any external engine; it did not check the rules against their snapshots or review the uncommitted record edits. The approvals at `cb2ae84` and `24cc65e` and parts 21 and 22 of the design record were, at this review, in the working tree only.

**Findings.** No blocker, no warning. One Info, inherited and outside the delta: `tests/test_gsd_evidence.py:960` holds a third hand copy of the four names, `every_language`, that neither the previous Info nor part 22 named. It is a fixture input, the `languages` of records built around the four files in `code` (`:951-956`), not an oracle: the test asserts cleanup messages, a rename in the gate would fail it loudly at `:1836` or `:1951`, and a fifth language would not reach it. Smallest correction, as a follow-up and not for this delta: `list(gda.EVIDENCE_LANGUAGES)`, which the gate accepts because `:1835-1837` checks membership only. The prose copies the previous record listed are documentation and unchanged.

**Verdict for the complete diff at `2cc1d12`: `APPROVED`.** The gate can require a language only through a file's suffix, so the equality of the suffix map's values with the vocabulary is the exact statement that every accepted language is requirable and every mapped suffix is nameable; the skill example now reads against the vocabulary it claims to use, as the key list did before it; nothing was loosened and nothing was added beyond the one Info's correction.
