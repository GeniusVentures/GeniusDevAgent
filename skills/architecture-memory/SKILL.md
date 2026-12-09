---
name: architecture-memory
description: Capture, retrieve and maintain durable repository-based architectural decisions and engineering rationale across CLI sessions, GSD phases and parallel agents. Use at session start, discussion, planning, review, wave handoff, phase closure and whenever an important decision, exception or rejected alternative is discovered. Preserve owner authority and distinguish approved decisions from proposals, observations and historical context.
---

# Architecture memory

Treat version-controlled project records as the portable engineering memory. Do not assume access to previous chats, web projects, other agents' sessions or model memory. Keep organization-wide policy in GeniusDevAgent, project-specific architecture in the consuming repository, and phase-specific execution details in existing GSD records.

## Discover and load before work

1. Resolve the repository, reviewed revision, effective AGENTS.md and applicable project instructions, approved central policy, architecture documents, decision index and relevant GSD context. Follow existing references; do not create competing architecture files or assume a fixed path. Reuse a verified decision baseline within and across stages when its relevant policy, architecture, approval evidence and dependency inputs still match; check identity before reuse and reload only affected records. Independent reviewers must verify the baseline, not trust an author's assertion.
2. Read applicable active decisions, invariants, rejected alternatives and scoped exceptions, including their rationale and approval evidence. Trace supersession links. Verify relevant source and contracts; code is evidence of current behavior, not automatic authorization to change architecture.
3. Record the decision IDs, paths and revision or digest used in the existing planning/review record. Give each parallel worker and independent reviewer the same relevant approved baseline and references. Require explicit acknowledgement of material constraints and unresolved questions, not just a claim that files were loaded.
4. If a material governing decision is missing, contradictory, unverified or inaccessible, report the gap and stop affected work until resolved. Do not infer approval from a generated summary, prior model recommendation, implementation or passing test.

## Capture decisions while working

Capture durable knowledge when a decision is made, not only at phase closure. At discussion, research joins, plan review, implementation discoveries, wave handoffs and phase closure, inspect new decisions and review findings for information that future agents need.

- Capture ownership boundaries, architectural constraints, interface and compatibility commitments, security and financial invariants, concurrency and failure guarantees, dependency restrictions, intentional tradeoffs, rejected alternatives and their reasons.
- Capture important phase decisions in the current GSD context first. Promote decisions with cross-phase consequences to the established project architecture/decision records. Link back to the original evidence rather than duplicating the entire discussion.
- Record temporary workarounds, deferred guarantees and exceptions with exact scope, limitations, expiry or removal condition. Do not promote a temporary implementation detail to a permanent rule.
- Separate observed facts, proposed decisions, approved decisions, rejected proposals and superseded decisions. A review finding can suggest a decision but cannot ratify it.
- Preserve rationale and concrete consequences. Avoid full transcripts, repetitive summaries, credentials, personal data and unrelated project information. Generic lessons may be proposed for central GeniusDevAgent adoption through its separate approval process; do not export private project details.

## Maintain one authoritative record

Reuse existing architecture documents, ADR conventions, decision indexes and GSD records. If none exists, propose a small project-owned architecture index and decision directory (for example docs/architecture/decisions/), linked from AGENTS.md or the established entry point. Do not impose a second planning database, new dependency or universal directory layout.

Use the [decision record template](references/decision-record.md) when the project has no equivalent. Give decisions stable IDs. Link related requirements, source, tests and affected phases. Keep the index concise and load detailed records only when relevant.

Before proposing a change, search for existing decisions on the same subject, identify conflicts and affected consumers, and preserve historical rationale. Supersede explicitly with a new approved decision; do not silently rewrite history. Correct factual or editorial errors with traceable changes that do not alter authority.

## Approval and writing boundaries

- A read-only reviewer, including Codex invoked by codex-review, returns memory candidates and missing/conflicting decision evidence to the orchestrator. It does not edit repository files, grant exceptions or approve its own policy changes.
- The designated planner or memory maintainer reconciles candidates from all parallel workers. Use a single authorized writer for shared decision records or an explicit merge-safe allocation. Deduplicate candidates and resolve contradictions before publishing a new baseline.
- Record a previously explicit owner decision with its actual source, date, scope and approval evidence. If the source is a private conversation, retain an authorized concise decision extract or obtain a durable owner confirmation; do not invent a link or claim other agents can access the conversation.
- Apply verified existing decisions and make routine engineering choices within delegated scope without asking the owner again. New material architectural decisions, amendments and exceptions require explicit responsible-owner ratification. Until then label them proposed and do not treat them as governing policy. A pending material decision blocks dependent work, not unrelated independent work.
- Publish approved records through the project's established review process. Changes to governing policy require separate independent owner approval before implementation relies on them. A candidate branch cannot relax the baseline used to review itself.
- Reconcile affected architecture, requirements, context, plans, validation and handoff records. Invalidate affected approvals and notify or rebaseline dependent workers before releasing them. Preserve unrelated approved work.

## Session handoff and phase closure

Before ending an authorized work session or releasing dependent work, record newly approved decisions, unresolved candidates, superseded records and references to actual implementation/verification evidence in the existing handoff or phase record. Keep proposals distinct from accepted architecture. At phase closure check that enduring decisions are discoverable outside historical phase logs, and that deferred guarantees remain explicit.

Do not declare memory complete when required decisions are missing or approval evidence is unavailable. Record what was loaded, what was captured, what remains proposed, and what was not verified.

## Cold-start acceptance

Evaluate with a fresh agent session that has repository access and approved installed skills but no prior chat history. Ask it to plan or review a representative change. Verify that it independently discovers the relevant decisions, explains rationale, rejects a previously disallowed alternative, respects scoped exceptions and distinguishes superseded or proposed decisions from active ones. Test missing evidence, conflicting parallel proposals, stale baselines and attempted self-approval. Verify that a read-only reviewer emits candidates without modifying policy and that an authorized maintainer can reconcile them.

Record actual invocation and results. Installation, a populated ADR directory or a self-reported memory score is not proof of retrieval or enforcement. Integrate at supported GSD stages and preserve native output contracts; do not invent hooks or assume installation enables them.

## PR evidence handoff

At the PR gate, including quick tasks, preserve actual stage evidence in the existing project planning/review records. Follow the committed PR review evidence contract in [codex-review](../codex-review/SKILL.md). Record applicable decision IDs, trusted policy and source revisions, actual invocation, findings, dispositions and limitations; do not mark a required gate passed when evidence is missing. Reconcile affected decisions and inputs before the final independent review, and invalidate stale approvals. Do not create another review database.
