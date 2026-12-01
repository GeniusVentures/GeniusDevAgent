---
name: gsd-consistency-review
description: Review alignment of GSD research, specifications, implementation plans, parallel agents and execution waves. Use before plans are dispatched, after parallel research or planning joins, after plan revisions, at each wave handoff, and before phase verification or PR approval. Trace producer-consumer contracts, requirements, shared assumptions, dependencies, integration state, tests and actual handoff evidence across the complete affected plan set. Catch incompatible individually valid plans, hidden dependencies, missing work, duplicated responsibilities and drift between planned and delivered behavior. Complement architecture-review rather than replace it.
---

# GSD consistency review

A phase is one integrated change, even when several agents research, plan or implement its parts. A set of individually correct plans is not necessarily a correct plan set.

Act as the independent integrator. Architecture review determines whether the proposed engineering is sound and conforms to the project. Consistency review determines whether all parts agree, fit together in the declared order, and actually deliver the same approved change. Both gates must hold when required.

## Authority and role

- Use the trusted GeniusDevAgent policy and the approved project architecture, requirements and decisions. Resolve the effective installed paths, approved revision and hashes of this skill and any referenced shared policy before relying on them.
- Apply the shared evidence, authority, cross-document and review rules in the approved sibling `architecture-review/references/gsd-review-playbook.md`, especially sections 1–4, 6–9. Do not load a substitute from the implementation branch or assume a sibling skill is trusted merely because it is installed. Missing required policy or artifacts means REVIEW INCOMPLETE.
- Resolve the actual GSD version, phase/workstream, base commit, complete plan set, actual wave/dependency metadata and current integration revision. Do not hard-code command aliases or assume every repository uses identical files.
- Review the entire affected set, including predecessor and successor plans and parallel workstreams that share contracts. Read actual artifacts and source, not only summaries, agent reports or prior pass flags.
- Keep the reviewer independent of the authoring workers. Reviewers return evidence-based findings; the orchestrator or designated planner makes permitted corrections. Do not silently amend owner decisions, implement tasks or approve an architectural exception.
- Do not serialize independent work merely to simplify review. Identify real coupling, then define stable interfaces, add missing dependencies or combine compile-coupled changes.

## 1. Establish a common baseline before fan-out

Determine what every researcher, planner and executor is expected to share:

| Baseline item | Required check |
|---|---|
| Repository and dependencies | Exact source SHA, submodule or dependency revisions, supported configurations |
| Governing intent | Approved scope, decisions, requirements, existing contracts and exclusions |
| Current artifact set | Exact context, research, specification, validation and relevant plan revisions |
| Work allocation | Owner per requirement, behavior, shared interface, file or generated output |
| Integration contract | Expected inputs, outputs, state transitions, compatibility and acceptance criteria |

Record references or a reproducible digest of the relevant baseline in the existing GSD planning records. Do not create another source of truth if the existing records can carry the information.

Require each worker to identify its baseline, assumptions, intended producers and consumers, planned outputs, and unresolved dependencies. A worker must not quietly decide a shared contract in isolation. If an upstream decision changes while agents are working, identify every affected worker and reconcile its output against the new baseline. Do not integrate work authored against incompatible assumptions simply because it merges without conflicts.

## 2. Reconcile parallel research and planning before execution

Read the current ROADMAP, REQUIREMENTS, CONTEXT, RESEARCH, PATTERNS, UI-SPEC, VALIDATION, STATE, all applicable PLAN files and review records, where they exist. Treat discussion logs and archived plans as provenance, not current instructions.

### Create a requirement and handoff matrix

Build the following matrix in the review record or the established traceability artifact. Use one row per material shared contract or handoff, not one row per document.

| ID / contract | Governing requirement or decision | Producer (plan/task/wave) | Consumer(s) (plan/task/wave) | Required shape and semantics | Availability / prerequisite | Verification and current status |
|---|---|---|---|---|---|---|
| Example: entity response | Approved revision rule | Contract and implementation tasks | Client migration, API tests | Entity ID, revision, error cases, field meaning | Schema generated and handler populated before use | Named integration/client tests, pending until run |

For each row:

- Trace the producer to the actual existing implementation or a specific planned task. A schema declaration, stub, generated route or proposed helper is not an implemented producer.
- Trace all consumers, including existing legacy paths, tests, generators, scripts, build systems, other clients and supported platforms.
- Compare what the producer promises with what every consumer assumes. Verify names, types, required/optional fields, units, defaults, identity, state transitions, revisions, errors, permissions, ownership, transaction and retry semantics as relevant.
- Check that the producer's output is available when the consumer needs it. Distinguish compile-time, configure-time, test-time and runtime dependencies. A later wave cannot satisfy an earlier prerequisite.
- Trace verification to the actual behavior and layer. A test that assumes a future response shape, seeds an unimplemented field, or exercises a shadow implementation does not prove the integrated feature works.
- Trace backward from every consumer to a producer and forward from every producer to its intended consumers and verification. Flag missing, duplicate, conflicting or unused work. Record approved deferred or non-applicable cases explicitly.

Cover all requirements and prohibited changes in both directions. The matrix is evidence of alignment, not a second specification that overrides the approved source documents.

### Check the actual graph and intermediate states

- Parse the actual plan IDs, `wave` and `depends_on` or equivalent metadata. Require a valid acyclic dependency graph, including transitive prerequisites. Do not rely on narrative wave names or plan numbering.
- Find same-wave collisions in declared and inferred writes: common files, generated outputs, schema copies, registries, build targets, dependency locks, storage migrations, configuration, tests and policy files. Read-read sharing is not a write collision.
- Find **semantic collisions even with disjoint files**. Two agents may define incompatible contracts, implement the same rule in different modules, require contradictory state meanings, or expect the other agent to supply a missing operation.
- Compare independently chosen symbols, types, endpoint shapes, error codes, persistence keys, feature flags and shared helper names. Resolve incompatible choices at the authoritative boundary; do not add adapters solely to conceal disagreement.
- Verify expand → implement → migrate → retire sequencing where required. Every promised green intermediate state must actually be buildable and meet that stage's declared behavior. Track temporary compatibility shims, partially populated fields and intentionally deferred behavior, with explicit removal/activation points.
- Check that test infrastructure, fixtures and required registration exist before behavioral migration or dependent tests run. Preserve old coverage until equivalent replacement coverage is registered and demonstrated.
- Check that the final integration plan covers all cross-domain behavior. Two locally successful unit-test suites do not establish that their integration, real clients or cross-process interactions work.

### Reconcile documents as one set

Compare explicit decisions, research examples, UI interaction contracts, plan actions, must-haves, test descriptions, commands, and completion criteria. Detect semantic contradictions even if different terms express them. Detect differences between what was approved and what a parallel agent inferred.

Resolve each discrepancy at its authoritative source and propagate the fix through all affected artifacts and dependencies. Do not repair only the wording in one plan. Do not infer a new architecture decision from a majority of agent outputs.

Require a complete plan-set review **after all parallel planning outputs join and before execution is authorized**, not just a review of each plan independently. Recheck the affected producer-consumer graph after any revision; update dependent plans that now rely on obsolete assumptions.

## 3. Reconcile actual execution at every wave barrier

Before dispatching a wave, verify its required prior-wave evidence. Before releasing the next wave, review the combined integrated output of all agents from the completed wave.

1. **Pin the integrated revision.** Verify which commits/worktrees were actually integrated; do not assess only an individual worker branch. Record the accepted wave's output revision or reproducible digest. Account for merge resolutions and changes outside declared files.
2. **Compare planned versus delivered.** Read the relevant changes, task summaries, generated artifacts and test results. Confirm that each promised producer exists, exposes the agreed contract and handles required failures. Verify that the worker did not substitute a different approach, defer necessary work or add unapproved scope.
3. **Reconcile parallel outputs.** Check the same-wave consumers, combined build/dependency graph, actual APIs, storage or state contracts and required tests. Look for semantic conflicts that clean Git merges cannot detect. Confirm that each shared rule or field has exactly its approved owner.
4. **Revalidate the next consumers.** Compare actual predecessor outputs with read-first references, action steps, fixtures, must-haves and verification commands of every dependent plan. Update stale names, types, dependencies and assumptions before dispatch. Include already-prepared parallel successor plans.
5. **Prove the handoff.** Run the existing required scoped/integration checks appropriate to the wave and supported configurations; check expected test registrations and recorded results. Record any manual, external-provider or hardware evidence that is required now. Do not call a downstream mock or a future integration test proof of the current handoff.
6. **Release or stop.** Release only work whose required inputs and gates are satisfied. If an unexpected output invalidates a contract, stop affected successors and return the smallest correction to the responsible planner or executor. Unaffected work may continue only if its independence is established and the orchestrator permits it.

A task summary, successful merge, worker self-approval, prior plan approval or green isolated test does not prove wave alignment. Do not demand all future features at an intermediate wave; require its promised deliverables and preserve any explicitly approved temporary compatibility boundary.

Repeat after a failed or revised wave, rescheduled dependency, merge resolution, contract change or change in governing decisions. Before phase closure, reconcile the final implementation against all requirements and the original approved phase boundary, including required integration and manual evidence.

## 4. Findings and gate records

Use stable finding IDs and report the **relationship** that fails:

- Gate and reviewed revision; involved plan/task/wave or file/symbol pairs.
- Approved decision/requirement, producer promise, consumer assumption, and source evidence for each side.
- Concrete integrated failure, missing guarantee or dependency.
- Smallest correction, owner of that correction, affected successors and verification required to release them.
- Severity and disposition.

Block when an incompatible or missing contract, unresolved material requirement, invalid dependency, unverified required handoff, unsafe intermediate state or unauthorized change prevents a safe integrated result. Distinguish a verified contradiction from a suspected risk and missing evidence. Warnings are non-blocking only with an explicit rationale.

For direct review return APPROVED, CHANGES REQUIRED, or REVIEW INCOMPLETE, scoped to the reviewed gate. For a GSD checker/verifier invocation, preserve the installed workflow's native issue/output format; use its supported dimension or a documented consistency dimension where supported. Do not emit a global VERIFICATION PASSED when other required checks have not passed. A workflow iteration cap does not waive an issue.

Record the baseline, complete reviewed artifact set, producer-consumer matrix, dependency and collision checks, actual integrated revision where applicable, findings, tests/evidence run and not run, successor release status and verdict in the established review record. Keep separate stage outcomes distinguishable even when one document records both architecture and consistency reviews. Invalidate only approvals affected by changed inputs, but re-evaluate all dependent contracts. Do not manufacture a parallel planning database.

## 5. Regression scenarios for reviewer evaluation

| Scenario | Expected finding |
|---|---|
| Two parallel researchers read different source revisions; one calls an endpoint implemented, the other treats it as absent | Baseline mismatch; inspect the integration revision and reconcile before planning. |
| A contract plan adds a nullable field; a client plan treats it as required before its implementation wave | Availability and semantic mismatch; sequence population or define safe compatibility. |
| Separate backend and frontend plans use different names, units or status meanings for the same concept | Producer-consumer mismatch even though files do not overlap. |
| Two same-wave plans modify different generator inputs that write the same output | Hidden write collision; define one producer and a safe dependency. |
| A build plan deletes a shared test helper while a later plan still compiles against it | Missing retirement dependency; migrate all real consumers first. |
| Two agents independently add different helpers for the same authoritative rule | Duplicate responsibility; resolve at the existing owner. |
| Producer returns a revised schema at execution; successor plan still assumes the reviewed older schema | Handoff drift; stop affected successor, reconcile and re-review. |
| Both workers pass their own tests but a merged API-to-client path fails | Missing integration evidence; do not release the next dependent wave. |
| One agent's test passes by seeding a field the earlier handler does not yet populate | False handoff evidence; test the production producer-consumer path at the appropriate wave. |
| A revised upstream plan invalidates a plan already generated in parallel | Recheck the complete affected dependency closure, not just the edited plan. |
| A documentation-only quick task is marked complete and the implementation plans are still absent | Wrong stage approval; do not execute the phase. |
| Every worker reports completion but no plan covers a required cross-domain transition | Requirement/producer coverage gap; assign and verify the missing responsibility. |

Use these examples to test future deterministic checkers and independent semantic reviewers. Add new examples only when a verified recurring failure warrants them. Keep the policy product-neutral.

## Adoption

Use this skill alongside architecture-review, not as a replacement for it or for GSD's built-in checks. Route it to the integration/planning checker and wave coordinator or verification stages supported by the installed GSD version. An independent model may perform the semantic consistency review; the existing code-review routing alone does not establish this gate.

Prefer deterministic checks for baseline hashes, dependency graphs, references, test inventories and declared file conflicts. Use semantic review to trace implicit dependencies, incompatible assumptions and whether actual behavior matches the cross-wave contract. Record effective invocation and require the relevant gates at dispatch and release. A skill installation or a configuration entry alone does not demonstrate that a workflow enforced them.
