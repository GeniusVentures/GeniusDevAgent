---
name: gsd-consistency-review
description: Review alignment of GSD research, specifications, implementation plans, parallel agents and execution waves. Use before plans are dispatched, after parallel research or planning joins, after plan revisions, at each wave handoff, and before phase verification or PR approval. Trace producer-consumer contracts, requirements, shared assumptions, dependencies, integration state, tests and actual handoff evidence across the complete affected plan set. Catch incompatible individually valid plans, hidden or unnecessary dependencies, false parallelism, avoidable serialization, missing work, duplicated responsibilities and drift between planned and delivered behavior. Derive the earliest safe execution waves from verified dependencies and resource constraints. Complement architecture-review rather than replace it.
---

# GSD consistency review

A phase is one integrated change, even when several agents research, plan or implement its parts. A set of individually correct plans is not necessarily a correct plan set. Act as the independent integrator: architecture review determines whether the proposed engineering is sound and conforms to the project; consistency review determines whether all parts agree, fit together in the declared order, and deliver the same approved change. Reviewers stay independent of authoring workers: return evidence-based findings; the orchestrator or designated planner makes permitted corrections.

## Authority

- Use the trusted GeniusDevAgent policy and the approved project architecture, requirements and decisions. Review-policy provenance is `gda.py`'s job, not the reviewer's: `gda.py rules check` verifies the project's AGENTS.md rules block was not hand-edited (body hash against the block marker) and, with `--latest`, that its pinned commit matches the installed GeniusDevAgent revision. Do not compute revisions or hashes of loaded skills, and do not accept review policy introduced by the change under review. Missing required artifacts means REVIEW INCOMPLETE.
- Resolve the actual GSD version, phase/workstream, base commit, complete plan set, wave/dependency metadata and current integration revision. Review the entire affected set — predecessors, successors and parallel workstreams that share contracts — reading actual artifacts and source, not summaries, agent reports or prior pass flags.
- Do not serialize independent work merely to simplify review. Identify real coupling, then define stable interfaces, add missing dependencies or combine compile-coupled changes.

## Convergence

Follow the shared convergence rules in the Workflow cost section of the AGENTS.md rules block (`rules/core.md` in GeniusDevAgent): one independent review per required gate, evidence reuse compared by git hash, targeted re-review, stop-and-diagnose after two failed correction rounds, native records only, automatic advance once the required gates pass.

## 1. Establish a common baseline before fan-out

Apply the sibling [architecture-memory](../architecture-memory/SKILL.md) workflow; include active decision IDs and approval evidence in the baseline, and reconcile decision candidates from parallel workers through the authorized maintainer before releasing affected successors. Every researcher, planner and executor must share: the exact source SHA and dependency revisions; the approved scope, decisions, requirements, contracts and exclusions; the current artifact revisions; the owner per requirement, behavior, shared interface, file or generated output; and the integration contract (expected inputs, outputs, state transitions, compatibility, acceptance criteria). Record the baseline in the existing GSD planning records — no second source of truth. A worker must not quietly decide a shared contract in isolation; if an upstream decision changes, identify every affected worker and reconcile its output. Do not integrate work authored against incompatible assumptions simply because it merges without conflicts.

## 2. Reconcile parallel research and planning before execution

Read ROADMAP, REQUIREMENTS, CONTEXT, RESEARCH, PATTERNS, UI-SPEC, VALIDATION, STATE, all applicable PLAN files and review records where they exist. Treat discussion logs and archived plans as provenance, not current instructions.

Build a handoff matrix in the review record — one row per material shared contract or handoff, not per document: contract, governing requirement or decision, producer (plan/task/wave), consumers, required shape and semantics, availability/prerequisite, verification and status. For each row: trace the producer to an actual implementation or a specific planned task (a schema declaration, stub or generated route is not an implemented producer); trace all consumers including legacy paths, tests, generators, build systems and platforms; compare what the producer promises with what every consumer assumes — names, types, required/optional fields, units, defaults, identity, state transitions, revisions, errors, permissions, transaction and retry semantics; check the producer's output is available when the consumer needs it (compile-time, configure-time, test-time, runtime — a later wave cannot satisfy an earlier prerequisite); trace verification to the actual behavior and layer. Trace backward from every consumer to a producer and forward from every producer to its intended consumers; flag missing, duplicate, conflicting or unused work.

Check the actual graph:

- Parse actual plan IDs and `wave`/`depends_on` metadata; require a valid acyclic dependency graph including transitive prerequisites. Do not rely on narrative wave names or plan numbering.
- Find same-wave write collisions (common files, generated outputs, schema copies, registries, build targets, dependency locks, migrations, configuration, tests) and semantic collisions even with disjoint files: incompatible contracts, the same rule implemented in different modules, contradictory state meanings, each agent expecting the other to supply a missing operation. Resolve at the authoritative boundary; do not add adapters solely to conceal disagreement.
- Verify expand → implement → migrate → retire sequencing where required: every promised green intermediate state must actually be buildable; test infrastructure and replacement coverage exist before behavioral migration; old coverage is preserved until replaced; the final integration plan covers cross-domain behavior (two green unit suites do not establish integration).
- Derive the earliest safe schedule from verified dependencies — find both missing dependencies (unsafe parallelism) and unnecessary ones (avoidable serialization), during planning and again at the plan-set gate. For every plan establish its inputs/reads, outputs/writes, indirect effects (generators, shared schema copies, registries, fixtures, external state), completion guarantee and exclusive resources (worktrees, build dirs, devices, runner capacity). Classify each material constraint: hard prerequisite, ordering conflict, resource constraint (isolate or schedule explicitly; not a logical dependency), integration gate, or no dependency. Reject arbitrary edges added because of plan numbering, same-domain tasks or shared read-only files; require evidence for mandatory global gates.
- Two plans may run concurrently only if neither is a prerequisite of the other, each required input is available, their write/effect sets do not interfere (a shared write only with a demonstrated safe ownership/merge protocol and integrated checks), shared contracts are stable and available, and concurrent execution cannot corrupt a shared resource or compromise a required verification.
- Record proposed waves or ready sets, the critical dependency path and the exact gate evidence that releases each successor; flag plans held in later waves without reason. Recheck the graph after any change. Do not weaken a gate, and do not assume dispatch semantics the installed executor does not support.

Resolve each document discrepancy at its authoritative source and propagate the fix through all affected artifacts and dependencies; do not repair only one plan's wording or infer a new decision from a majority of agent outputs. Require a complete plan-set review after all parallel planning outputs join and before execution is authorized; recheck the affected producer-consumer graph after any revision.

## 3. Reconcile actual execution at every wave barrier

Before dispatching a wave, verify its required prior-wave evidence. Before releasing the next wave, review the combined integrated output of all agents:

1. Pin the integrated revision — the accepted wave's output revision or reproducible digest, accounting for merge resolutions and changes outside declared files.
2. Compare planned versus delivered: each promised producer exists, exposes the agreed contract and handles required failures; no substituted approach, deferred necessary work or unapproved scope.
3. Reconcile parallel outputs: same-wave consumers, combined build/dependency graph, actual contracts and required tests — including semantic conflicts clean Git merges cannot detect; each shared rule or field has exactly its approved owner.
4. Revalidate the next consumers: compare actual predecessor outputs with every dependent plan's read-first references, actions, fixtures, must-haves and verification commands; update stale names, types and assumptions before dispatch, including already-prepared parallel successors.
5. Prove the handoff: run the existing required scoped/integration checks for the wave and supported configurations; a downstream mock or future integration test is not proof of the current handoff.
6. Release only work whose required inputs and gates are satisfied. An unexpected output that invalidates a contract stops the affected successors with the smallest correction to the responsible planner or executor; unaffected work continues. When the required gates pass, advance automatically.

A task summary, successful merge, worker self-approval, prior plan approval or green isolated test does not prove wave alignment. Do not demand all future features at an intermediate wave; require its promised deliverables and preserve any explicitly approved temporary compatibility boundary. Before phase closure, reconcile the final implementation against all requirements and the original approved phase boundary, including required integration and manual evidence.

## 4. Findings and gate records

Use stable finding IDs and report the relationship that fails: gate and reviewed revision; involved plan/task/wave or file/symbol pairs; the approved decision/requirement, producer promise and consumer assumption with source evidence for each side; the concrete integrated failure or missing guarantee; the smallest correction, its owner, affected successors and the verification required to release them; severity and disposition.

Block when an incompatible or missing contract, unresolved material requirement, invalid dependency, unverified required handoff, unsafe intermediate state or unauthorized change prevents a safe integrated result. Distinguish a verified contradiction from a suspected risk and from missing evidence. For a GSD checker/verifier invocation, preserve the installed workflow's native issue/output format; do not emit a global VERIFICATION PASSED when other required checks have not passed; a workflow iteration cap does not waive an issue.

Record the baseline, reviewed artifact set, handoff matrix, dependency/collision/parallelism checks (ready sets and critical path), integrated revision where applicable, findings, evidence run and not run, and verdict in the established review record — keeping stage outcomes distinguishable even when one reviewer call records both architecture and consistency reviews. Do not manufacture a parallel planning database.

## PR evidence handoff

At the PR gate, including quick tasks, follow the committed PR review evidence contract in [codex-review](../codex-review/SKILL.md). Do not create another review database.
