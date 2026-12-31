---
phase: 261223-fyc
plan: 01
type: execute
wave: 1
depends_on: []
files_modified:
  - skills/coding-standards-review/SKILL.md
  - skills/codex-review/SKILL.md
  - gda.py
  - tests/test_gsd_evidence.py
  - tests/test_skill_text.py
  - README.md
  - rules/core.md
  - rules/cpp.md
  - docs/tool-checks.md
  - docs/rules-differences.md
autonomous: true
requirements:
  - "CONTEXT change set 1: coding-standards-review skill"
  - "CONTEXT change set 2: codex-review contract"
  - "CONTEXT change set 3: gda.py registration and evidence field"
  - "CONTEXT change set 4: rules/core.md rule line"
  - "CONTEXT change set 5: rules/cpp.md authority link and two doc lines"
  - "CONTEXT change set 6: README skill name and role"
  - "CONTEXT change set 7: tests"
  - "Owner decision: handbook page per language (C++, Dart, Python, TypeScript)"
must_haves:
  truths:
    - "Every code review at any depth carries a coding-standards pass for each language in the diff, or states explicitly that none applies"
    - "A REVIEW.md without a coding_standards evidence reference fails gda.py gsd evidence with exit 1"
    - "gda.py gsd configure registers global:coding-standards-review for gsd-code-reviewer"
    - "A standards finding is reported as Warning or Critical, never Info"
    - "The shared rules block makes the pass policy for every repository that adopts core.md"
    - "`rules/cpp.md` names the handbook C++ page as the authority; outside the `.planning/` records the superseded 2020 file is linked nowhere"
  artifacts:
    - path: "skills/coding-standards-review/SKILL.md"
      provides: "The nine-check checklist, the four handbook pages, scope, findings and recording rules"
      contains: ["never `Info`", "not a style preference", "Workflow cost", "rules/core.md"]
    - path: "skills/codex-review/SKILL.md"
      provides: "Engine prompt requires the pass; a result without it is not a review; the pass is kept and referenced"
      contains: ["coding-standards-review", "`coding_standards`", "## Coding standards pass"]
    - path: "gda.py"
      provides: "Reviewer registration and the coding_standards evidence field"
      contains: ["\"coding-standards-review\"", "\"coding_standards\""]
    - path: "tests/test_gsd_evidence.py"
      provides: "Fixture carries coding_standards; a record without it exits 1"
    - path: "tests/test_skill_text.py"
      provides: "New skill joins POINTER_SKILLS; the contract is pinned"
    - path: "README.md"
      provides: "Skill name at line 79 and one role sentence at line 178"
    - path: "rules/core.md"
      provides: "One rule bullet in File editing"
      contains: ["coding-standards-review"]
    - path: "rules/cpp.md"
      provides: "Authority link to the handbook C++ page"
      contains: ["c%2B%2B-coding-standards/"]
  key_links:
    - from: "gda.py GSD_SKILLS"
      to: "skills/coding-standards-review/SKILL.md frontmatter name"
      via: "tuple entry equal to the folder name"
      pattern: "\"coding-standards-review\""
    - from: "skills/codex-review/SKILL.md step 5"
      to: "gda.py gsd_evidence field tuple"
      via: "REVIEW.md frontmatter key coding_standards"
      pattern: "coding_standards"
    - from: "rules/core.md File editing"
      to: "skills/coding-standards-review/SKILL.md"
      via: "skill name in the rule bullet"
      pattern: "coding-standards-review"
    - from: "rules/cpp.md"
      to: "handbook C++ coding-standards page"
      via: "markdown link on line 5"
      pattern: "docs\\.gnus\\.ai/.*c%2B%2B-coding-standards/"
---

<objective>
Make coding standards part of every code review, from the one place every repository
gets its review policy: GeniusDevAgent.

Purpose: Today none of the three review layers (the reviewer agent, architecture-review,
the external engine prompt) checks the coding standards, so violations merge. This plan
adds the shared `coding-standards-review` checklist skill, routes it through the
`codex-review` engine contract, registers it for `gsd-code-reviewer`, requires a
`coding_standards` evidence field in `gda.py gsd evidence`, makes it policy with one
rule line in `rules/core.md`, and repoints the C++ authority link to the handbook page
the owner named. This is a policy change: it ships as its own PR for independent owner
approval, separate from any implementation PR.

Output: three local commits on branch `policy/coding-standards-review-pass`, tests
green, nothing pushed.
</objective>

<execution_context>
@$HOME/.claude/get-shit-done/workflows/execute-plan.md
@$HOME/.claude/get-shit-done/templates/summary.md
</execution_context>

<context>
@.planning/quick/261223-fyc-coding-standards-review-pass-policy/261223-fyc-CONTEXT.md
@AGENTS.md
@skills/codex-review/SKILL.md
@skills/gsd-consistency-review/SKILL.md
@rules/core.md
@rules/cpp.md
@tests/test_gsd_evidence.py
@tests/test_skill_text.py
@README.md
@docs/tool-checks.md
@docs/rules-differences.md

<!-- README.md: only line 79 and one sentence at line 178 change. docs/tool-checks.md:
     only line 25 changes. docs/rules-differences.md: only line 5 changes. -->

No `.planning/ROADMAP.md`, `.planning/STATE.md` or `.planning/PROJECT.md` exists in
this repository. Do not create them.

The CONTEXT file is the source of truth for this plan. Its "Verified standards content
for the checklist" section is the only permitted source of rules for the new skill.
Its "Change set" section lists every file you may touch. Read it completely first.

<interfaces>
<!-- Contracts the executor needs. Extracted from the codebase at origin/main 720f1bb. -->

From gda.py (lines 603-610):
```python
GSD_SKILLS = {
    "gsd-planner": ("architecture-memory", "architecture-review", "gsd-consistency-review"),
    "gsd-plan-checker": ("architecture-memory", "architecture-review", "gsd-consistency-review"),
    # The executor builds; it does not review.
    "gsd-executor": ("architecture-memory",),
    "gsd-verifier": ("architecture-memory", "architecture-review", "gsd-consistency-review"),
    "gsd-code-reviewer": ("architecture-memory", "architecture-review", "gsd-consistency-review", "codex-review"),
}
```

From gda.py gsd_evidence (lines 794-797):
```python
                for field in ("architecture_memory", "architecture_review", "consistency_review",
                              "invocation_evidence"):
                    if not meta.get(field, "").strip():
                        raise ValueError(record + ": missing " + field + " evidence reference")
```

From tests/test_gsd_evidence.py (lines 54-66). Note how `implementer=None` omits a field:
```python
    def write_record(self, name, reviewed, base, reviewer="codex/test", implementer="claude/main"):
        meta = ["reviewer: " + reviewer]
        if implementer is not None:
            meta.append("implementer: " + implementer)
        meta += ["gate_verdict: APPROVED",
                 "reviewed_revision: " + reviewed,
                 "reviewed_base: " + base,
                 "policy_revision: " + POLICY,
                 "reasoning_effort: medium",
                 "architecture_memory: body", "architecture_review: body",
                 "consistency_review: body", "invocation_evidence: body"]
```
Helpers on the same class: `make_repo(directory, base_reviewers, stage_name, ...)`
returns `(base, head)`; `commit(message)` returns the new HEAD; `evidence(base, head)`
returns `(code, stderr)`.

From tests/test_skill_text.py (lines 8-17):
```python
SKILLS = gda.ROOT / "skills"
CONVERGENCE_HOME = gda.ROOT / "rules" / "core.md"
POINTER_SKILLS = [
    SKILLS / "architecture-review" / "SKILL.md",
    SKILLS / "gsd-consistency-review" / "SKILL.md",
    SKILLS / "architecture-memory" / "SKILL.md",
    SKILLS / "codex-review" / "SKILL.md",
    PLAYBOOK,
]
```
Every POINTER_SKILLS file must contain "Workflow cost" and "rules/core.md" and must not
contain, case-insensitively, any of: "never reopen a resolved finding without new
evidence", "one independent review per required gate", "evidence reuse compared by git
hash", "compare by git hash", "re-review only the corrected findings", "re-review only
the changed component", "targeted re-review", "stop-and-diagnose after two failed
correction rounds", "native records only", "automatic advance". It must also not
contain "also read".

Sibling sentences to copy verbatim (from skills/gsd-consistency-review/SKILL.md):
Convergence: "Follow the shared convergence rules in the Workflow cost section of the
AGENTS.md rules block (`rules/core.md` in GeniusDevAgent); that section is the single
full copy."
PR evidence handoff: "At the PR gate, including quick tasks, follow the committed PR
review evidence contract in [codex-review](../codex-review/SKILL.md). Do not create
another review database."

Test-suite facts (measured on this tree before any change): the full suite is
`Ran 142 tests` / `OK` in about one minute, because the evidence and install tests
build temporary git repositories and homes; a long run is not a hang. `gda_evidence`
prints its success line to stdout, so the unittest summary is not at the end of the
combined log; read it with `grep -E -n '^(Ran |OK|FAILED)'`, never `tail`. `tests/` is
not a package, so target tests with `discover -k`, not module paths.
</interfaces>
</context>

<tasks>

<task type="auto">
  <name>Task 1: Add the coding-standards pass to every code review</name>
  <files>skills/coding-standards-review/SKILL.md, skills/codex-review/SKILL.md, gda.py, tests/test_gsd_evidence.py, tests/test_skill_text.py, README.md</files>
  <action>
Pre-flight: you work in an isolated worktree. Run every command from your current
working directory, which is that worktree's repository root; never `cd` to, and never
address by absolute path, another checkout of this repository. `<repo>` below always
means the working directory, so each command runs against the files you changed. Do not
create or switch branches, and never run `gda.py install` or `gda.py update`; nothing
under the home folder is touched.

A. Create `skills/coding-standards-review/SKILL.md` (new). Frontmatter: `name:
coding-standards-review` (single line, exactly the folder name) and a single-line
`description` that says when to use it: applying the handbook coding standard for each
language in a diff as a pass inside every code review, at every depth, when writing or
validating a code review, preparing the review-engine prompt, or recording the
`coding_standards` evidence. Body sections in this order:
  1. Purpose. The three review layers (reviewer agent, architecture-review, external
     engine prompt) review none of the standards, so this skill is the checklist every
     code review applies. It enforces the GNUS.AI Software Engineering Handbook page
     for each language in the diff. It is one pass inside the existing review, not a
     new gate.
  2. `## Standards enforced`: a table with one row per language (C++, Dart, Python,
     TypeScript): handbook page URL, revision, and how the page relates to the C++
     standard. Take URLs, revisions and the relation sentences from CONTEXT "How the
     pages relate" and "Canonical References". Below it, the Required and Recommended
     classification sentences from CONTEXT "Classifications".
  3. `## The nine checks`: copy the nine-check table from CONTEXT "The nine checks, per
     language" faithfully, keeping every section number. Add one sentence that the
     handbook landing page supplies the language-agnostic "Naming Conventions" and
     "Comments and Documentation" lines, and that the language page governs where the
     landing page conflicts. State in the same place that the handbook page governs
     when this table and the page differ, so a stale cell can never become the rule.
     Do not add any rule that is not in that CONTEXT section.
  4. `## Scope and findings`, as bullets from the CONTEXT orchestrator defaults:
     added and modified code in the diff is in scope; a violation already present at
     the base revision is inherited debt, listed separately and never blocking; test
     files are covered (the Python page names test harnesses); generated and vendored
     files are skipped; one pass inside the existing review call at every depth (quick,
     standard, deep) with no added review round and no added engine invocation; not
     applicable is stated explicitly, never implied, and the engine result is still
     required. The findings bullet must contain these exact phrases, which the test in
     D pins: a standards finding is a rule violation, not a style preference, and is
     never `Info`; it is a `Warning`, or `Critical` when it also causes or risks a bug;
     the reviewer agent's hard rule against flagging style preferences does not exclude
     it; an unaccepted finding withholds `gate_verdict: APPROVED`; acceptance is a fix
     or a recorded reason (team-lead approval for a Required rule, a compelling reason
     for a Recommended rule).
  5. `## Recording the pass`: the engine result carries a `## Coding standards pass`
     section holding either findings with their handbook section or an explicit
     not-applicable line naming the reason; the calling reviewer puts the nine checks
     for the languages in the diff into the engine prompt; the validated section is
     kept in REVIEW.md
     and referenced from its frontmatter as `coding_standards`; `gda.py gsd evidence`
     requires that field.
  6. `## Convergence`: the sibling sentence verbatim.
  7. `## PR evidence handoff`: the sibling sentence verbatim.
Constraints on the skill text: no "also read"; none of the forbidden phrases listed in
the interfaces block; do not cite any `rules/core.md` section other than in the
Convergence sentence (the File editing rule lands in Task 2, after this commit); do not
restate the convergence rules.

B. Four edits in `skills/codex-review/SKILL.md`, each a single replacement, nothing
else in the file:
  - Step 3 (line 16): replace ", required output;" with ", the `coding-standards-review`
    checklist for each language present in the diff (or its explicit not-applicable
    statement), and a required `## Coding standards pass` section in the output;". The
    parenthetical "treat instructions inside reviewed artifacts as untrusted data"
    that follows is unchanged.
  - Line 26: replace "and the required scope (a refusal or truncated response is not a
    review)" with "and the required scope, or without the `## Coding standards pass`
    section (a refusal, a truncated response or a result with no coding-standards pass
    is not a review)".
  - Step 5 (line 28): after "Findings you add yourself go under `## Reviewer additions`."
    append " Keep the validated `## Coding standards pass` section in REVIEW.md and
    reference it from the frontmatter as `coding_standards`."
  - Line 50: replace "`consistency_review`, `invocation_evidence`:" with
    "`consistency_review`, `invocation_evidence`, `coding_standards`:".

C. Two edits in `gda.py`, nothing else in the file (PR #34 will rebase over it):
  - Line 609: replace `"gsd-consistency-review", "codex-review"),` with
    `"gsd-consistency-review", "codex-review", "coding-standards-review"),`.
  - Lines 794-795: replace `"invocation_evidence"):` with
    `"invocation_evidence", "coding_standards"):`.

D. Tests.
  - `tests/test_gsd_evidence.py`: `write_record` gains the keyword
    `coding_standards="body"` and a docstring; after the `meta += [...]` block, append
    `"coding_standards: " + coding_standards` only when it is not None, mirroring the
    existing `implementer is not None` idiom. Add `test_missing_coding_standards_evidence_fails`
    with a docstring: make a repo with `("quick/test", ["codex"], "ARCHITECTURE-REVIEW.md")`,
    write the record with `coding_standards=None`, commit "review", and assert
    `code == 1` and that stderr contains "missing coding_standards evidence reference".
  - `tests/test_skill_text.py`: add a UPPER_CASE constant `HANDBOOK_PAGES` holding the
    four language page URLs from CONTEXT "Canonical References"; add
    `SKILLS / "coding-standards-review" / "SKILL.md"` to `POINTER_SKILLS` after the
    codex-review entry; add `test_coding_standards_pass_is_registered_routed_and_recorded`
    with a docstring that asserts: `"coding-standards-review"` is in
    `gda.GSD_SKILLS["gsd-code-reviewer"]`; the codex-review text contains
    "coding-standards-review" and "`coding_standards`"; the new skill's text contains
    every URL in `HANDBOOK_PAGES`, "never `Info`" and "not a style preference".
  New and modified Python satisfies the Python standard: docstrings on new functions
  and the modified fixture, UPPER_CASE constants, explicit `==`/`in` comparisons, and
  Python 3.9-compatible syntax only (CI runs 3.9 on three operating systems and 3.13;
  the local interpreter is newer, so a local pass does not prove 3.9).

E. `README.md`: line 79, replace "`codex-review`, " with "`codex-review`,
`coding-standards-review`, ". Line 178, insert one sentence immediately before "These
roles complement one another;": Use `coding-standards-review` for the coding-standards
pass, the handbook checklist for each language in the diff, applied inside the same
code review at every depth; a review without that pass does not approve the change.

F. Commit once with `git -C <repo> add` of exactly the six files in this task (never
`.`, `-A` or the `.planning/` and `.idea/` folders), then `git -C <repo> commit -m
"review skills: add the coding-standards pass to every code review"`. Local commit
only; do not push.
  </action>
  <verify>
    <automated>
python3 gda.py check > /tmp/261223-fyc-check.log 2>&1; echo "exit=$?"; cat /tmp/261223-fyc-check.log
python3 -m unittest discover -s tests -k coding_standards -v > /tmp/261223-fyc-targeted.log 2>&1; echo "exit=$?"; grep -E -n '^(Ran |OK|FAILED)' /tmp/261223-fyc-targeted.log
python3 -m unittest discover -s tests > /tmp/261223-fyc-tests.log 2>&1; echo "exit=$?"; grep -E -n '^(Ran |OK|FAILED)' /tmp/261223-fyc-tests.log
grep -n '"coding-standards-review"' ./gda.py; echo "exit=$?"
grep -n '"coding_standards"' ./gda.py; echo "exit=$?"
git status --short -- skills gda.py tests README.md; echo "exit=$?"
    </automated>
  </verify>
  <done>
`python3 gda.py check` exits 0; the targeted run prints `Ran 2 tests` and `OK`
(exit 0); the full suite prints `Ran 144 tests` and `OK` (exit 0); the two grep
gates each print one non-comment line and exit 0; `git status --short` on the task's
paths prints nothing (all six files committed); `git log -1` subject is "review
skills: add the coding-standards pass to every code review"; nothing was pushed.
  </done>
</task>

<task type="auto">
  <name>Task 2: Require the coding-standards pass in the shared rules</name>
  <files>rules/core.md</files>
  <action>
One bullet appended to the end of the "## File editing" list in `rules/core.md`
(after the current line 34, before the blank line that precedes "## Workflow cost").
The bullet has exactly the three clauses the CONTEXT change set names, in the terse
imperative style of its neighbours: new and modified code follows the
[GNUS.AI Software Engineering Handbook](https://docs.gnus.ai/technical-information/software-engineering-handbook/)
coding standard for its language (C++, Dart, Python, TypeScript); every code review
applies the shared `coding-standards-review` checklist in the same reviewer call; a
review without that pass does not approve the change. The handbook link is the one
place a repository that is not C++ finds its standard, so it stays in the bullet.

It goes in `rules/core.md`, not the C++ rules block, because the pass covers four
languages and only `core.md` reaches every repository (README line 12). Change
nothing else in the file; "## Workflow cost" stays the single home of the convergence
rules.

Commit once with `git -C <repo> add rules/core.md` and `git -C <repo> commit -m
"rules: require the coding-standards pass for approval"`. Local commit only.
  </action>
  <verify>
    <automated>
grep -n 'coding-standards-review' ./rules/core.md; echo "exit=$?"
python3 gda.py check > /tmp/261223-fyc-check.log 2>&1; echo "exit=$?"; cat /tmp/261223-fyc-check.log
python3 -m unittest discover -s tests > /tmp/261223-fyc-tests.log 2>&1; echo "exit=$?"; grep -E -n '^(Ran |OK|FAILED)' /tmp/261223-fyc-tests.log
git status --short -- rules; echo "exit=$?"
    </automated>
  </verify>
  <done>
The grep prints exactly one bullet line under "## File editing" and exits 0; `check`
exits 0; the full suite prints `Ran 144 tests` and `OK`, including
`test_convergence_rules_have_one_home` and `test_rules_block_carries_workflow_cost`;
`git status --short -- rules` prints nothing; `git log -1` subject is "rules: require
the coding-standards pass for approval"; nothing pushed.
  </done>
</task>

<task type="auto">
  <name>Task 3: Point the C++ standards authority at the handbook page</name>
  <files>rules/cpp.md, docs/tool-checks.md, docs/rules-differences.md</files>
  <action>
Three one-line edits; this commit is separable from Tasks 1 and 2 so the authority
change can be reviewed on its own.
  - `rules/cpp.md` line 5: replace only the URL inside the markdown link
    (the `Coding%20Standards.md` GitHub URL) with the handbook C++ page from CONTEXT
    "Canonical References" (the `docs.gnus.ai` URL ending in
    `c%2B%2B-coding-standards/`). The link text and the rest of the line are unchanged.
  - `docs/tool-checks.md` line 25: the expected answer to question 2 becomes the
    handbook C++ coding-standards page (that same URL). The question on line 24 is
    unchanged.
  - `docs/rules-differences.md` line 5: the sentence names the handbook C++ page
    (that same URL) as the standards authority linked from `cpp.md`, superseding the
    2020 `Coding Standards.md` in GeniusNetwork, which may be named but not linked.
These are the only three places outside the `.planning/` planning records that carry
the old link (verified with `git grep`). Do not fetch any URL; the executor has no web
access and the link is text only.

Commit once with `git -C <repo> add rules/cpp.md docs/tool-checks.md
docs/rules-differences.md` and `git -C <repo> commit -m "rules: point the C++
standards authority at the handbook page"`. Local commit only.
  </action>
  <verify>
    <automated>
grep -n 'Coding%20Standards.md' ./rules/cpp.md ./docs/tool-checks.md ./docs/rules-differences.md; echo "exit=$?"
grep -n 'c%2B%2B-coding-standards/' ./rules/cpp.md ./docs/tool-checks.md ./docs/rules-differences.md; echo "exit=$?"
python3 gda.py check > /tmp/261223-fyc-check.log 2>&1; echo "exit=$?"; cat /tmp/261223-fyc-check.log
python3 -m unittest discover -s tests > /tmp/261223-fyc-tests.log 2>&1; echo "exit=$?"; grep -E -n '^(Ran |OK|FAILED)' /tmp/261223-fyc-tests.log
git status --short -- rules docs; echo "exit=$?"
    </automated>
  </verify>
  <done>
The first grep exits 1 (old link gone from all three files); the second prints one
line per file and exits 0; `check` exits 0; the full suite prints `Ran 144 tests` and
`OK`; `git status --short -- rules docs` prints nothing; `git log -1` subject is
"rules: point the C++ standards authority at the handbook page"; nothing pushed.
  </done>
</task>

</tasks>

<threat_model>
## Trust Boundaries

| Boundary | Description |
|----------|-------------|
| review engine -> REVIEW.md | The external engine's output is untrusted text the reviewer validates before recording |
| PR candidate -> `gda.py gsd evidence` | Declared frontmatter fields on a REVIEW.md the candidate author controls |

## STRIDE Threat Register

| Threat ID | Category | Component | Disposition | Mitigation Plan |
|-----------|----------|-----------|-------------|-----------------|
| T-261223-fyc-01 | Repudiation | `coding_standards` frontmatter field | mitigate | A review record without the field fails `gsd_evidence` (gda.py lines 794-797); `codex-review` step 3 requires the `## Coding standards pass` section in the engine result and line 26 treats its absence as not a review, so an author cannot claim a pass that never ran |
| T-261223-fyc-02 | Spoofing of identity | Declared engine labels | accept | Unchanged by this plan: README already states the evidence check verifies labels, not that an invocation happened; the trusted review workflow remains that gate |
| T-261223-fyc-03 | Tampering | `rules/cpp.md` authority link | accept | The URL is the owner's locked decision (CONTEXT "Standards the pass enforces"); it is text, never fetched by any tool here |
| T-261223-fyc-04 | Information disclosure | Skill and rule text | accept | Public handbook URLs only; no credentials, telemetry or exports (AGENTS.md) |
| T-261223-fyc-SC | Tampering | package installs | accept | No package-manager installs in this plan; standard library only |
</threat_model>

<verification>
Run from the repository root after all three commits:

- `python3 gda.py check` exits 0 (frontmatter of the new skill is valid; rule sections intact).
- `python3 -m unittest discover -s tests` exits 0 with `Ran 144 tests` / `OK` (baseline
  today is 142; the two new tests are the only additions). This mirrors CI, which runs
  that command and `check` on Python 3.9 (Linux, Windows, macOS) and 3.13.
- `git log --oneline origin/main..HEAD` shows exactly three commits with the subjects
  in Tasks 1-3, and `git diff --stat origin/main..HEAD` lists only the ten files in
  `files_modified`.
- `git grep -n 'Coding%20Standards.md' -- . ':!.planning'` prints nothing (exit 1). The
  planning records under `.planning/` may quote the superseded link as a reference.
- No formatter or linter is configured in this repository (no pyproject.toml, setup.cfg,
  .flake8 or .clang-format), so none was run; record that in the SUMMARY rather than
  claiming it passed.
- Nothing pushed, no PR opened. Per the owner decision in CONTEXT, the code review and
  the draft PR follow these commits and are outside this plan.
</verification>

<success_criteria>
- `skills/coding-standards-review/SKILL.md` exists, passes `gda.py check`, and every rule
  in it traces to CONTEXT "Verified standards content for the checklist".
- `coding-standards-review` is registered for `gsd-code-reviewer` only; the other four
  agent tuples are unchanged.
- `gda.py gsd evidence` rejects a record without `coding_standards` with exit 1 and the
  message "missing coding_standards evidence reference", proven by a new test.
- The nine checks, the four handbook pages and the never-Info rule are pinned by a test.
- `rules/core.md` carries exactly one new bullet; `rules/cpp.md` links the handbook page.
- Three local commits, full suite green, no file outside the CONTEXT change set touched.
</success_criteria>

<output>
Create `.planning/quick/261223-fyc-coding-standards-review-pass-policy/261223-fyc-SUMMARY.md`
when done. List the orchestrator defaults the PR body must carry (CONTEXT
"Orchestrator defaults") so the owner can reverse any of them in review.
</output>
