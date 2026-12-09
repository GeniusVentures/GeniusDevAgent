# GSD architecture and consistency review playbook

Purpose: preserve the lessons from repeated human and independent AI reviews of GSD planning documents, implementation plans and executed changes. Use this reference with the centrally approved architecture-review skill. It supplements GSD's own checkers; it neither replaces their output contracts nor overrides a project's approved architecture.

These are reusable engineering checks, not a product architecture. Do not copy a particular project's language, database, state machine, payment provider, deployment model, phase numbers or dependencies into another project. Apply the checks that match the actual requirements and risk. A small change does not need a large review ceremony.

## Contents

1. Authority, evidence and independence
2. Review gates throughout GSD
3. Cross-document consistency
4. Implementation-plan and dependency checks
5. Domain ownership and distributed correctness
6. Verification and regression preservation
7. Correction loops and owner decisions
8. Findings, readiness and durable evidence
9. Automation and adoption
10. Regression examples for future checkers

## 1. Authority, evidence and independence

- Resolve the repository, target ref, base/head commits, phase, workstream and current task. Inspect the exact revision being reviewed, including relevant submodule revisions and generated contract inputs. Do not mix evidence from different branches or superseded phases.
- Verify the effective governing instructions, owner-approved architecture, coding standards, requirements, explicit decisions and phase exclusions. Project-specific approved mandates govern technical placement. Generic review policy governs the quality of the review. Neither can silently override the other.
- Verify the provenance of the loaded central skill AND every supporting reference used in review against the approved GeniusDevAgent revision. An implementation branch must not supply or relax its own review policy. Treat changed or unverifiable policy, unresolved authority conflicts and missing required evidence as blocked/incomplete, not as a pass.
- Read the actual source, callers, tests, interfaces, generators, dependencies and storage contracts. A research claim, old review, plan-checker pass or green CI badge is a lead to verify, not proof.
- Separate verified source facts, proposed design, inherited debt, plausible failure scenarios and unverified claims. For a source claim, record a path and line or symbol at the reviewed revision. For planned work, say it is planned; do not invent a file, endpoint, test or available capability.
- A reviewer must independently evaluate the complete affected artifact set, not merely repeat the author's explanation or confirm that requested keywords were added. Prefer a separate reviewer context; use a different model or provider where practical. Verify its findings against source before accepting or rejecting them. Independence is a process property, not a model name.
- Do not infer an owner decision from an assistant recommendation, a highlighted default, a generated discussion record or an earlier approval. Locate the actual decision and its precise scope. A reviewer cannot approve its own architecture exception.

## 2. Review gates throughout GSD

Determine the installed GSD version and actual commands, agent names, workflow stages and output contracts before wiring anything. The stage names below describe responsibilities, not a universal slash-command syntax.

| Gate | Inputs | Required result |
|---|---|---|
| Discussion / scope | Roadmap, requirements, project architecture, user mandate, existing code | Clear phase boundary, concrete acceptance criteria, explicit decisions, exclusions and unresolved questions. |
| Research / specification | Context, research, patterns, existing contracts, UI specification when applicable, validation strategy | Source-verified facts, consistent decisions, known risks, real reuse targets, and a testable contract. Resolve material questions before their dependent work. |
| Pre-execution plan set | All relevant phase documents and every implementation plan, actual source/build graph | Complete coverage, sound dependency order, correct ownership, valid verification, no unresolved blockers; a review record tied to the exact inputs. |
| Execution | Approved plans, task changes, actual source and test results | Stay inside scope; check architectural conformance at each boundary; stop affected work when source invalidates the plan. Keep the required test substrate green. |
| Verification / UAT | Actual changes, summaries, full and targeted tests, functional/manual evidence | Verify observable behavior and invariants independently; prove required tests ran; distinguish passed, failed, blocked, deferred and not run. |
| PR / merge | Exact reviewed diff/head, governing policy and approved design, CI evidence | Confirm implementation and integration correctness, no unauthorized policy changes, no new blockers, and required independent human approval. |

**Parallel-agent integration gate:** Apply the centrally approved sibling `gsd-consistency-review` skill after parallel research/planning outputs join, after affected plan revisions, and at every execution-wave handoff. Review the integrated artifact set and actual producer-consumer contracts, not just each worker independently. The consistency gate is distinct from the architecture gate; neither substitutes for the other. Use the sibling skill for the handoff matrix, baseline reconciliation, hidden dependency and semantic collision checks, and release of successor waves.

A document-only quick task is not the implementation phase. Approval of research or specifications permits planning, not execution. A plan-set approval permits execution at that revision, not release or merge. Runtime verification is a separate gate.

Apply the gate to the smallest affected set after a revision. Preserve previous valid decisions and evidence, but recheck dependent artifacts and newly introduced defects. Do not restart all discovery or require unrelated work when a local correction suffices.

## 3. Cross-document consistency

Build a traceability matrix from the actual documents. Include ROADMAP, REQUIREMENTS, phase CONTEXT, RESEARCH, PATTERNS, UI-SPEC, VALIDATION, PLAN files, STATE and review records when present. Inspect the discussion log only as historical provenance; do not treat rejected alternatives as instructions.

For each requirement, locked decision, prohibition and acceptance criterion, trace:

- Governing decision or requirement ID and source.
- Owning module, authoritative data and intended behavior.
- Supporting research/source evidence and relevant existing contract.
- Applicable specification and plan/task IDs.
- Verification layer, named test or manual scenario, exact command and prerequisite.
- Current status and any approved exception or explicit future phase.

Check in both directions: every required behavior must have a plan and meaningful verification; every planned feature or architecture change must have an authorized requirement or decision. Mark true non-applicability and deferred work explicitly.

Look for semantic conflicts, not merely missing words:

- A later architectural decision supersedes an earlier implementation assumption, without unnecessarily replacing approved visuals, workflows or wire contracts. Explicitly distinguish what remains locked from what is superseded.
- A research recommendation, example, pseudocode sequence, test description or diagram can contradict the governing context even if prose elsewhere is correct.
- One document requires behavior that another prohibits; one says an API exists and another assumes it must be created; one calls a question settled and another still leaves it discretionary.
- A claim about an existing file, test, command, generated endpoint, consumer, build target or source line must be checked against the actual tree. Verify that an existing endpoint implements the behavior, rather than returning a successful no-op.
- New fields must have a producer, owner, consumers, update rules and failure behavior. A schema alone does not establish the behavior. Track staged expand, migrate and retire steps across documents.
- Check that names, IDs, dependencies, state names, accepted exceptions, approval flags and completion counts agree. Distinguish actual execution wave metadata from informal wave names.
- Maintain one authoritative verification-command source (normally VALIDATION); other documents reference it or agree with it. Use consistent test names and commands. Planned rows must not become green because the document was approved.
- Do not introduce project-specific frameworks, dependencies or terminology from another repository or rejected historical alternative.
- Make deliberate omissions explicit; do not turn a documented future feature into current scope merely because it appears in a conceptual action matrix.

Produce a concise contradiction list with both locations and a minimal coordinated fix. Update all affected living documents; preserve historical discussion entries and append decisions rather than rewriting history.

## 4. Implementation-plan and dependency checks

Read every plan's metadata, objective, tasks, read-first sources, actions, artifacts, must-haves, acceptance criteria, verification commands and declared dependencies. Compare them with the repository and traceability matrix.

- Build the actual dependency graph. Require existing unique plan IDs, valid prerequisite edges, no cycles, no self-dependencies and a runnable topological order. Confirm prerequisites precede consumers, including transitive dependencies.
- Check concurrent plans for overlapping writes, shared generated outputs, schema copies, submodules, build registrations, tests and implicit contract dependencies. Serialise conflicting work or define a real merge-safe boundary. A shared filename list alone does not reveal all conflicts.
- Require the earliest safe schedule, not maximal serial ordering. Apply the sibling `gsd-consistency-review` skill's independence and scheduling checks: verify real inputs, direct/transitive prerequisites, indirect effects, shared resource constraints and necessary integration gates; identify missing and unnecessary edges; report ready sets and the critical dependency path. Preserve genuine parallelism without assuming support for cross-wave asynchronous dispatch.
- For migration, repair the test/build substrate and register meaningful replacement tests before moving behavior; expand contracts before consumers; keep intermediate steps buildable; migrate every production and test caller before deleting the old implementation.
- Trace compile-coupled signatures, generated types, fixtures, subclasses, imports, platform adapters, script references and out-of-build-graph consumers. A task that deletes an interface must account for every surviving user. Do not arbitrarily split an inseparable compile change just to meet a task size target.
- Preserve existing public behavior, supported platforms and compatibility where required. Distinguish genuinely optional configuration from a broken required dependency. Never hide missing generation, test sources or targets behind a conditional that silently drops them.
- Reuse actual owners and interfaces; prefer extending the existing boundary over creating another scanner, persistence service, rule engine, plugin interface or transport path. Trace the code before proposing a new abstraction.
- Check that each task has a concrete action, deliverable, observable acceptance criteria, negative cases and runnable verification. Do not accept a vague instruction to make it safe or consistent when the required invariant is known.
- Inspect security boundaries, permissions, tenant or account scoping, validation, secrets handling and rollback. Establish how old paths participate in new guarantees.
- Check that all required stage gates are represented in the dependency graph and closure criteria. A plan to prove a prerequisite later is not a prerequisite.

Report defects in the specific plan/task responsible, not merely in a general architecture summary.

## 5. Domain ownership and distributed correctness

Select applicable checks; do not impose a client/server model on a project that does not use one.

### Ownership and contracts

- Establish one authoritative owner for each rule, entity field, calculation, state transition, shared schema, identifier and error meaning. Consumers may project, format and transport authoritative results. Replicas or read models must not become independent writers or competing rule implementations.
- A server-authoritative UI may echo pending user input but must not invent confirmed financial or other business values. Distinguish committed state, pending commands and transient presentation. Classify gray cases with evidence and owner ratification; a provisional input preview must not become an authoritative value in a command.
- Check every create, update, delete, transition and legacy entry point, not only the new route. A generated success response, client button guard or an incremented revision is not enforcement of a business invariant.
- Trace the full lifecycle of each new entity and field, including initialization, modification, removal, discovery, restart, authorization and migration. A list API alone does not prove that a user can recover an entity through an authorized workflow.
- Keep command identity distinct from grouping identity. Two commands opening the same intended entity must not duplicate it; two intentionally distinct entities under one parent must not be merged by a broad deduplication key. Define stable identity even before a server-assigned identifier exists.
- Check that all applicable clients use the same authoritative implementation or contract. A native and web request reaching the same handler is not proof that actual generated clients are correct.

### Concurrency and consistency

- Trace read and write ordering, lock scope and lock ordering across all affected domains. Do not hold a broad lock across slow external I/O. Avoid deadlocks in read projections as well as writes.
- Define the atomic transaction boundary. A mutex prevents interleaving but does not make two durable writes atomic. Use an existing transaction/batch mechanism where supported; otherwise specify a recoverable consistency protocol and what readers may observe. Account for partial success, failed compensation and relevant restart boundaries. Inject actual failures at both write boundaries.
- Assign authority to each revision stream. Require all relevant mutation paths to advance it and conflict-check stale operations; advancing a revision alone does not prevent lost updates. Separate compatible independent commands from incompatible changes to the same data. If multiple aggregates contribute to a view, define how their versions form a coherent projection and which changes invalidate decisions.
- Check stale and out-of-order reads/mutation responses, equal-version semantics, navigation, cancellation, app resume, subscriptions, identity changes, and pending state. A late response for one entity must not update another. Refresh deduplication must not drop a necessary refresh triggered while a request is in flight.
- Where polling or push is required, prefer a generic shared mechanism with configurable intervals, overlap prevention, cancellation, backoff, refresh on entry/resume and mutation-triggered refresh. Do not add per-feature timers or a second business state store if the shared mechanism meets the need. Preserve an approved future transport boundary; do not implement future features early.

### External side effects and financial or inventory invariants

- Treat transport failure, confirmed rejection and unknown operation outcome as distinct states. A lost response does not prove that a write or external side effect failed. UI copy and permitted retries must reflect the actual outcome.
- Define stable command/attempt identity and scoped idempotency. Reuse existing machinery. Identical retries return/resolve the original operation; the same key with a different payload must be rejected. Different keys must still obey shared-resource invariants.
- Establish the authoritative reservation or equivalent concurrency protection before any irreversible external call. Account for outstanding reservations when calculating available capacity. Prevent other mutations, legacy endpoints, deletion, closure or reallocation from invalidating a reservation. Compatible unrelated work should continue.
- Bind advisory previews to the relevant entity, authoritative state and input. At commit, independently revalidate the previously approved material intent. A changed result must require reconfirmation before a side effect; a revision or a fresh evaluation alone is insufficient unless the contract proves the original intent is still valid. Do not add preview storage when an equivalent stateless contract suffices.
- Define the actual generated/API read or status mechanism for recovering an unknown command or external attempt. The original identity must survive lost HTTP responses, navigation and other clients opening the entity, within the approved recovery boundary. A read-only status query is not a new charge or blind command replay.
- Confirmed terminal failure releases a reservation where safe; an unknown outcome retains protection until resolution. Test response loss after acceptance separately from external-provider response loss and from failure to record the result.
- If durable recovery, live providers, offline execution or high availability are deferred, record the exact present guarantee and residual risk. Do not introduce the deferred system or misrepresent mock-only behavior as production-ready. A known unsafe production path must remain blocked.
- Aggregate status and derived quantities require edge-case tests: partially completed child entities, mixed states, absent data, incompatible units, invalid amounts and existing higher-priority states. Do not downgrade a parent's established state just because a new child is opened.

## 6. Verification and regression preservation

The test substrate is a prerequisite, not an afterthought. Verify the verifier.

- Establish baseline results against the actual source revision before migrating behavior. Record the named test inventory, applicable build configurations, expected coverage and results. Do not substitute a raw test-count floor for behavioral coverage.
- Register replacement tests before retiring originals. Map retired assertions and intent to equivalent or stronger checks. Until retirement is justified, require the old tests in configurations where they should run. An early retirement mapping must not quietly allow coverage to vanish.
- Preserve approved regression corpora byte-for-byte when required. Add an independent hash or equivalent gate if the contract requires it. Test the production implementation against the corpus; do not edit expectations to force a pass.
- Require exact commands that work in the supported shell/runner, from the documented directory. Check quoting, regex escaping, glob expansion, paths, tool availability, pipeline exit behavior, positive and negative assertions. Run safe mechanical probes when possible. Check the verifier can fail for the intended reason, not just for an unrelated missing file.
- Require the expected test names and cases to run. For CTest execution use --no-tests=error where supported; also verify filters match the expected registrations and that the executable's own filter does not execute zero cases. For registration inspection, assert the intended inventory from ctest -N or the equivalent rather than assuming an exit code proves tests exist.
- Avoid vacuous greens: a source grep, file existence check, successful configure, mock call or single handler test is not proof of end-to-end behavior. A negative test for a partial write must inject that write failure, not merely supply an already-invalid input.
- Match tests to the right layer: unit tests for rule owners; integration tests for real API, persistence and authorization boundaries; client tests for interaction and asynchronous state; functional tests for cross-process, native/web, multi-client, hardware or network behavior. Require distinct coverage for happy path, rejection, concurrency and recovery where relevant.
- Test the actual implementation of a public behavior, not a duplicated shadow implementation. Avoid real external charges, destructive production writes or unnecessary dependencies in verification.
- Static scanners and greps can prevent known regressions, not prove semantic absence of every duplicate. Require self-tests for the scanner, nonempty scan sets, ownership evidence, compiler/link boundaries, code review and the real behavior tests. Do not weaken a gate to make the result green.
- Use explicit manual scenarios when automation cannot prove hardware, deployment, accessibility, outage or visual behavior. Record the actual platform, setup, expected result, observed result and evidence. Required manual rows must be completed or the phase remains blocked/incomplete; do not silently convert them to optional follow-ups.
- Record commands, revision, relevant configuration, exit status, test counts/names, failures and what was not run. Distinguish structural checks from executed tests. No blind CI reruns: find the cause and verify the fix is in the exact ref before rerunning. Do not use costly remote CI as an exploratory probe.

## 7. Correction loops and owner decisions

- A GSD iteration cap is a workflow limit, not an authorization to proceed with a known blocker. After the cap, report the remaining findings and take the supported targeted correction path or stop affected work. Never force execution by changing severity, removing an assertion or suppressing required evidence.
- Correct the smallest affected document and plan set. Preserve approved decisions and unaffected scope. Use stable finding IDs in the existing review record, retain verified dispositions and re-open only on new evidence. Reuse evidence when its relevant inputs and trusted policy still match; check corrections deterministically where possible and independently re-review changed behavior and affected contracts. Do not repeat a full review because an unrelated artifact changed. Expand scope if new risk or dependencies warrant it; keep the final committed PR evidence freshness check unchanged.
- Separate mechanical fixes from architectural decisions. Automatically fix clear mechanical defects when the workflow grants edit authority; reviewers otherwise return findings for the planner to fix. Require explicit owner approval for substantial changes to established architecture or phase scope.
- Batch genuine unresolved owner choices. Explain concrete consequences, existing alternatives and a recommended option in plain language. Do not ask the owner to choose between two artificial options when the architecture requires a third. Do not reopen settled questions without new evidence.
- Record the owner decision with date, source and scope in the current context/decision table. Append historical discussion. Propagate the ruling through research, specification, plans and validation. A checked box or AI recommendation does not establish authority on its own.
- Avoid endless review churn. Use the native iteration bound; never require a fixed number of rounds or restart a completed gate without new evidence. Once required gates pass, advance the authorized native GSD stage (use its supported auto-advance mechanism when authorized); do not return solely to ask permission again. Defer unrelated debt and optional improvements. Use the existing record, not a new directive, ruling or disposition ledger.
- If a configured independent reviewer cannot run, record the affected gate as blocked and follow the approved recovery procedure. Preserve completed work and proceed with independently authorized tasks whose prerequisites and required gates hold, when native GSD supports it. Do not dispatch dependent work or merge with an unmet gate. A one-run authorized model-routing bypass, if policy permits one, is not a waiver of architectural correctness, required evidence or independent human approval. Unattended runs must not silently fall back.

## 8. Findings, readiness and durable evidence

Preserve the native GSD checker/verifier output format, including its structured issue fields and existing checks. For direct architecture reviews, use the verdicts defined in the architecture-review skill.

For each finding include:
- ID, severity, review dimension, plan/task or changed-file location.
- Governing decision/requirement and actual source or document evidence.
- Concrete failure scenario and impact.
- Smallest viable correction and a verification condition that would fail before the fix.
- Disposition: open, resolved with evidence, accepted owner exception, or unrelated/deferred.

Blockers include material architecture violations, missing required evidence, unsafe financial/security or consistency behavior, unbuildable dependency ordering, absent required tests and unapproved scope changes. Warnings are consequential but do not independently prevent safe work; justify any deferral. Omit cosmetic nits.

Assess readiness by gate, not by averaging scores. A single unresolved blocker prevents approval even if every other category is excellent. Optional numerical ratings are advisory and must identify their basis; they never override a gate.

Maintain a durable review record at the established phase path or PR review surface. Include:
- Review stage, phase/workstream, exact base/head SHA or reproducible input digest, reviewed artifact paths and hashes as needed.
- Approved project architecture, trusted central skill and referenced content revisions, effective loaded paths and content hashes; reviewer identity/model and actual invocation evidence where available.
- Traceability/coverage result, dependency graph result, prioritized findings, corrections and explicit owner decisions.
- Verification performed and not performed; required manual evidence, deferred scope, residual risks, and the verdict for this specific gate.

Re-review relevant changes to source, plans, requirements, dependencies, build/test gates or review policy. An earlier approval is not a blanket authorization for a later revision. Never claim a phase, PR or release is complete merely because its planning artifacts are approved.

## 9. Automation and adoption

This file is the shared review knowledge, not an installed GSD integration by itself. Use it to harden the existing architecture-review skill rather than create duplicate policy. Add automation incrementally:

1. **Deterministic artifact checker:** inspect plan metadata, requirement/decision references, dependency cycles and wave ordering, declared parallel write collisions, source/planned path status, test names/command filters, required test inventories and review status contradictions. Produce machine-readable findings with stable IDs and source locations. Distinguish syntax or structural proof from heuristic findings. Reuse existing GSD or repository checks before creating new tooling.
2. **Independent semantic document/plan and cross-wave reviewer:** load trusted policy and the entire relevant phase artifact set at a pinned source revision. Trace real callers, ownership, concurrency, external side effects and failure paths. Return structured findings with evidence to the existing planner/checker loop. After each wave joins, compare the actual integrated output with the next consumers' requirements before dispatch; a clean merge or isolated worker pass is insufficient.
3. **Independent implementation reviewer:** inspect the actual diff and production paths against the approved plans and governing architecture; verify existing tests and negative coverage. The current codex-review skill can route code review to a separate model, but it does not by itself invoke the document and plan gates.
4. **Gate orchestration:** ensure the relevant GSD planner, checker, executor, verifier and PR reviewer resolve and load the approved shared skill/reference at the intended stages. Confirm actual invocation using version-appropriate agent configuration and recorded runtime evidence, not just a config entry. Block on missing required skills/reviewers, unresolved blockers and stale approvals. Preserve native GSD output contracts and human ownership.

Prefer deterministic checks for things machines can prove, semantic independent review for architectural reasoning, and human decisions for genuine changes in scope or risk acceptance. Never use a model's self-reported score as the sole gate. Introduce new tooling only if existing tooling cannot provide the required check.

Before rollout, exercise the installed workflow on representative passing and failing phase fixtures, including missing skill, missing reviewer, iteration cap, stale approval, changed plan, bad dependency graph, invented test path, zero-test success and policy-tampering cases. Verify that blockers stop the intended stage. Record actual results. Follow GeniusDevAgent's protected central policy/adoption rules; do not use an unapproved PR revision to approve itself.

## 10. Regression examples for future checkers

These anonymized examples capture recurring failures found in real reviews. They are test scenarios for the review process, not mandatory features for all products.

| Example | Checker should detect |
|---|---|
| Research says a new test is planned; the test already exists with the claimed behavior | Incorrect source inventory and likely duplicated work; inspect existing coverage first. |
| An earlier UI spec wins every conflict, including its obsolete client calculation | Superseded implementation contradicts current authority; preserve appearance and workflow, not outdated ownership. |
| An order and its related metadata are written separately under two locks | Locking alone does not guarantee atomic storage; exercise actual second-write failures in both relevant orders. |
| Two first-item requests on the same table must always create one check | Confuses parent identity with intended entity identity; test same intended check and distinct checks under one table. |
| New mutation increments a revision but never rejects stale conflicting edits | Missing concurrency enforcement; test competing incompatible edits and compatible independent ones. |
| A processor call times out after authorization, and the UI offers another charge | Unknown outcome treated as decline; resolve the original attempt without duplicate side effects. |
| Reservation blocks other payments but an order edit reduces the reserved total | Shared invariant bypass through another mutation path; reject incompatible edits across all paths. |
| A fresh tender evaluation silently changes the approved tip after another device pays | Stale financial intent; revalidate and require reconfirmation before processing. |
| An existing sent check is replaced in the table projection by a newly opened unsent check | Parent status precedence lost; test mixed child states and partial payment. |
| A refresh trigger is suppressed during an older in-flight fetch | Required update can disappear; merge or queue a follow-up with revision-aware acceptance. |
| Native and web parity is marked passed after two direct backend handler calls | Wrong test layer; exercise actual generated clients or record parity as not verified. |
| A scoped CTest regex matches no tests or a negative grep has invalid escaping | Mechanical verification failure; prove expected test registration and actual positive/negative command behavior. |
| An old test is mapped to a new one before its assertions exist | Coverage can silently disappear; register and prove replacement behavior before retirement. |
| All plans say approved, yet manual verification is pending | Wrong gate status; plan approval is not execution or completion evidence. |
| The checker reaches its iteration limit with a valid blocker | Targeted revision or stop; never treat a retry limit as permission to bypass. |
| An implementation changes the review skill that is used to approve itself | Unauthorized policy change; use trusted base policy and require separate independent approval. |

Keep this reference generic. Add a regression example when a verified failure reveals a reusable review weakness. Update the shared policy only through the approved central review process. Do not copy private product specifications, credentials, customer data or full conversation transcripts into this reference.
