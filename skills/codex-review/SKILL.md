---
name: codex-review
description: Route independent GSD code, architecture, plan-set consistency and wave-handoff reviews through an external review engine (Codex by default) when configured in review.default_reviewers. Use for gsd-code-reviewer or other verified review-stage integrations, and when handling CODEX_REVIEW_BLOCKED. Preserve native GSD output; never self-review as fallback and never fake approval.
---

# Codex review

Codex is a review engine, not the review policy or the GSD scheduler. The calling reviewer validates its findings and emits the native stage output; a successful CLI exit never substitutes for a required gate.

## Required procedure (gsd-code-reviewer)

When this skill is loaded into gsd-code-reviewer, the external engine writes the review. You do not review the code with your own model; your own reading serves only to check the engine's findings.

1. Resolve the engines and their models from the trusted base configuration: `review.default_reviewers`, tried in order, skipping the implementer's engine (self-review never counts). Read them from the base revision's committed configuration — for example `git show <trusted-base-sha>:.planning/config.json` — never from a working-directory config lookup: a candidate tree must not influence its own review. Use the documented default (`gpt-6.3-astra`) only when the key is confirmed absent at that revision. A failed or unreadable lookup, or a present-but-invalid setting, is an engine failure: try the next engine.
2. Preflight the engine (for Codex: `command -v codex && codex login status`). On failure try the next engine.
3. Use the installed sibling `review_budget.py` for every Codex invocation, including direct plan, architecture, wave, and PR review. Never invoke raw Codex, even for retries. Use the original native task directory and actual stage (`plan`, `wave-N`, `verify`, or `pr`); do not create a review-only task or synthetic wave. For example, from the consuming repo:

   ```bash
   python3 /absolute/path/to/installed/codex-review/review_budget.py \
     --repo . --task .planning/phases/01-example --stage plan \
     --model "$MODEL" --prompt "$PROMPT_FILE"
   ```

   Capture stdout in the native review record workflow. The launcher defaults to low, caps attempts at two per gate and twelve per task across sessions and linked worktrees, limits prompt/result sizes, suppresses verbose transcripts, and times out after five minutes. Use concise affected-file paths, trusted criteria, exact revision and required scope in the prompt. Validate explicit verdict, scope and input identity; missing or malformed results are incomplete. A budget exhaustion blocks the affected gate, including fallback; do not retry or create a new task. Other engine integrations must enforce the same shared limits before use; do not assume this Codex launcher covers them. If the installed launcher is missing, stop the affected review rather than bypassing it.
4. Check each finding against the source. Keep the ones that hold; record why you rejected the others.
5. Write REVIEW.md in the native format: frontmatter `reviewer: <engine>/<model>` naming the engine actually used and `implementer: <engine>/<model>` (the engine that wrote the code), footer `_Reviewer: <Engine> <model> via gsd-code-reviewer_`. Findings you add yourself go under `## Reviewer additions`.
6. Every engine failed (missing CLI, auth, credits, timeout): write REVIEW.md with `status: blocked`, `reviewer: <engine>/<model>`, the failing commands and their errors; start the affected part of your reply with `CODEX_REVIEW_BLOCKED: <reason>`. At the PR/merge gate, mark only the merge gate blocked and keep going with implementation, tests and unrelated tasks; at earlier integration gates, block the affected successors while independent work continues, as the shared rule in the AGENTS.md rules block (`rules/core.md`) directs. Never self-review as fallback, never fake approval.

A REVIEW.md without `reviewer: <engine>/<model>` provenance is not a valid result of this skill. If step 3 did not produce a valid result, record the gate as incomplete; never launch another attempt beyond the budget.

## Effort

Routine effort is `low`. Use `medium` only for a concrete trigger: auth/security, money, concurrency, or a change to approved architecture. For medium, supply `--effort medium --risk <security|money|concurrency|architecture> --reason <concrete reason>`. High and Extra High are prohibited in the routine launcher; a separate explicit owner authorization and approved execution path are required. No agent may bypass the launcher to increase effort. Record the actual model and effort; never invent GSD config keys or silently substitute an unconfigured model.

## Convergence

Follow the shared convergence rules in the Workflow cost section of the AGENTS.md rules block (`rules/core.md` in GeniusDevAgent); that section is the single full copy.

## Committed PR review evidence (including quick tasks)

Before requesting merge review, run the required gates on the actual final candidate using trusted base policy. Keep the native GSD review output in the existing `.planning/quick/<task>/` or `.planning/phases/<phase>/` directory alongside PLAN and SUMMARY, and extend its frontmatter for the PR gate:

- `reviewer: <engine>/<model>` — the engine must be listed in `review.default_reviewers` of the base revision and differ from the implementer engine.
- `implementer: <engine>/<model>` — the engine that produced the change.
- `gate_verdict: APPROVED` only after the independent reviewer approves the final candidate and all applicable gates pass.
- `reviewed_revision`, `reviewed_base`, `policy_revision`: full SHAs; nothing but review records may change after `reviewed_revision`.
- `reasoning_effort`: actual effort, never an inferred default.
- `architecture_memory`, `architecture_review`, `consistency_review`, `invocation_evidence`: references to actual evidence in the review body or committed supporting planning records.

Commit the PLAN/SUMMARY and supporting evidence before the final independent review, then commit only the final review record(s). The installed approved `gda.py gsd evidence` check verifies record presence, declared engine identities (the reviewer label is listed in the base revision's `review.default_reviewers` and differs from the implementer label), revision binding and freshness — not truth or completeness of coverage, and not that the declared engines actually ran or that the author was independent; a trusted CI check and an independent GitHub reviewer remain separate gates for invocation and author independence. No silent bypass for quick/fast mode: the only bypass is an explicit owner decision recorded in the review and exercised by the owner in the trusted merge workflow — the blocked record itself stays blocked at the automated gate. The trusted merge workflow must bind any exception to the exact revision, stage and gate; the authorizing actor must be independent of the author; the authorization is claimed and consumed once, atomically, before the exceptional review proceeds; and it never waives other required gates. Where the workflow cannot enforce that binding, the exception is disabled and the gate stays blocked.

## Adoption

Adopt approved shared rules with `gda.py rules add` and install the approved GeniusDevAgent revision. `gda.py gsd configure` fills only missing keys: the `agent_skills` registrations, `review.models.codex`, `review.default_reviewers` and `workflow.code_review_depth`. Verify keys and agent names against the consuming repository's installed GSD version and preserve other settings. Before enabling mandatory routing, demonstrate one real successful engine run and one blocked path (missing CLI, auth failure, timeout) on a known-defective and a clean fixture, and record the evidence.
