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
