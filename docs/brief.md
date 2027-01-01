# GeniusVentures shared skills repository — implementation brief

## Objective
Create a private shared repository (suggested name `GeniusSkills`) containing reusable engineering skills, distributed through provider-specific integrations, initially a Claude Code plugin marketplace. Keep GSM telemetry implementation in GeniusSoftwareManager; the skill is an orchestration and onboarding layer, not a second implementation. This document is a bootstrap brief for the coding agent in the new repository, not an installed plugin.

## Repository structure

```text
GeniusSkills/
  .claude-plugin/marketplace.json
  plugins/
    genius-engineering/
      .claude-plugin/plugin.json
      skills/
        architecture-review/SKILL.md
        gnus-standup/SKILL.md
    gsm/
      .claude-plugin/plugin.json
      skills/
        history-export/SKILL.md
        calibration/SKILL.md
        client-setup/SKILL.md
  docs/
  tests/
  README.md
```

Use separate plugins so installing engineering skills does not enable telemetry. Each SKILL.md has YAML name and description followed by concise instructions; place longer references and deterministic scripts in supporting directories. Version releases, pin dependencies, and test on Windows, Linux and macOS. Preserve existing skill behavior when migrating; avoid competing copies in project-local skill directories.

### Marketplace manifest example

```json
{
  "name": "genius-skills",
  "owner": {"name": "GeniusVentures"},
  "plugins": [
    {"name": "genius-engineering", "source": "./plugins/genius-engineering", "description": "Shared engineering workflows"},
    {"name": "gsm", "source": "./plugins/gsm", "description": "GSM calibration and client onboarding"}
  ]
}
```

Each plugin has a `.claude-plugin/plugin.json` containing its name, version and description. Example installation after publishing (repository name is proposed):

```text
/plugin marketplace add GeniusVentures/GeniusSkills
/plugin install genius-engineering@genius-skills
/plugin install gsm@genius-skills
```

Verify current manifest syntax and private repository authentication against https://code.claude.com/docs/en/plugin-marketplaces and https://code.claude.com/docs/en/plugins before release. Use existing authorized GitHub access; never embed credentials. Test installation, update, invocation and removal from a clean environment.

## Existing sources to migrate

> Superseded on 2026-12-29 by issue #36. GeniusDevAgent is the canonical source of the shared skills, rules and standards, and the design at `docs/superpowers/specs/2026-11-26-geniusdevagent-design.md` describes the whole system. The links below are kept as history of where the skills came from. GeniusNetwork's default branch is `main`.

- Architecture review: https://github.com/GeniusVentures/GeniusNetwork/blob/develop/.claude/skills/architecture-review/SKILL.md
- Standup: https://github.com/GeniusVentures/GeniusNetwork/blob/develop/.claude/skills/gnus-standup/SKILL.md
- GSM PTDS: https://github.com/GeniusVentures/GeniusSoftwareManager/blob/develop/docs/product-technical-design-spec.md
- GSM formulas: https://github.com/GeniusVentures/GeniusSoftwareManager/blob/develop/docs/quality-velocity-dashboard.md

Retrieve and compare current sources before migration. Preserve attribution, tests and supporting files. Do not silently replace project-specific rules.

## Priority 1: historical export skill

Suggested invocation `/gsm:history-export`. Create this skill first. Input: contributor's agreed GitHub identity, stable device alias, retained histories from supported AI applications and lookback (default 30 days, optionally 90 if retained). Output: reviewed metadata-only JSON export, optionally uploaded to an authorized private destination. No hooks or persistent settings changes required.

### Suggested SKILL.md instructions

```yaml
---
name: history-export
description: Export historical AI application timing and usage metadata for GSM calibration on the current machine. Use when a developer requests historical GSD effort calibration or a one-time GSM history export.
---
```

1. Explain the scope and obtain explicit agreement before reading local session history. Confirm contributor ID, device alias, date range and whether repository names may be shared. Never silently run on installation.
2. Locate `~/.claude/projects` or `$CLAUDE_CONFIG_DIR/projects`; on Windows use `%USERPROFILE%\.claude\projects`. Run separately in each WSL, remote host or other environment where Claude actually runs. Do not assume a laptop contains remote sessions.
3. Invoke a pinned, reviewed GSM historical exporter. Prefer the canonical GSM client command once implemented. Until then, import the existing `gsm_history_export.py` prototype into GSM, test it and publish a versioned release. Do not recreate its logic in prompt instructions or execute unreviewed remote scripts.
4. Scan all retained sessions, including non-GSD and non-Git work. No repository filter. Keep repository attribution optional and separate from sharing authorization. Never upload raw transcripts, prompts, answers, code, tool arguments, credentials, paths or Git remote URLs.
5. Present coverage, date range, session count, matched and unresolved question windows, overlaps, and limitations. Let the developer inspect the output before approving transfer. Do not print raw transcript contents into Claude context.
6. Upload only the approved export using an object-specific, short-lived presigned PUT URL or authenticated GSM API. If no destination is configured, stop with the local export path. Never request bucket-wide credentials from developers. Report upload success only after verifying the response.

### Prototype invocation

macOS/Linux/WSL:

```sh
python3 gsm_history_export.py --contributor itsafuu --device laptop --days 30 --output itsafuu-laptop-history.json
```

Windows PowerShell:

```powershell
py -3 gsm_history_export.py --contributor carlosgonzg --device windows-pc --days 30 --output carlosgonzg-windows-pc-history.json
```

Python 3.9+; standard library only. `--include-repositories` optionally resolves GitHub owner/repo names locally with approval. `--projects` overrides the transcript directory. Do not overwrite exports. The prototype was previously tested on synthetic Linux fixtures; obtain the actual script from the prior exporter release or implement and test it in GSM. It is not bundled with this brief.

## Private storage and transfer

Use Cloudflare R2 (not R3), suggested bucket `gsm-private-telemetry`. Disable public development URL and custom public domains. Suggested keys:

```text
calibration/YYYY-MM/<contributor>/<device>/<export-id>.json
telemetry/<workspace>/<device>/<batch-id>.json
calibration-results/<run-id>.json
reports/<run-id>.json
```

Create via Cloudflare dashboard or `npx wrangler r2 bucket create gsm-private-telemetry` with authorized admin access. For the pilot, an administrator issues short-lived presigned PUT URLs scoped to unique object keys; developers have no list/read permissions. Treat URLs as secrets, avoid logging them, and validate size/schema/checksum on receipt. A PUT URL may be reusable until expiry; do not describe it as inherently single-use. Restrict reader access, audit access, encrypt in transit and at rest, and consider client-side encryption if required. Proposed initial retention: 90 days for exports, subject to approval. Keep confirmed aggregate results separately. No exports in Git, public issues, PRs or shared chat channels. Global local collection does not authorize sharing personal-project metadata.

Reference: https://developers.cloudflare.com/r2/api/s3/presigned-urls/

## Priority 2: calibration skill

Suggested invocation `/gsm:calibration`. Run centrally with authorized access to approved exports and GitHub evidence. Start with GeniusNetwork and recursively discover relevant submodules (GeniusCognitiveSystem, GeniusSDK, GeniusWallet, SuperGenius, TokenContracts and other relevant repos); include genius-ai-boss separately. Scan relevant branches and PR commits, not just develop or PR open-to-close time. Read .planning artifacts, GSD plans, summaries, discussion logs, verification, review and corrective commits. Map aliases and distinguish author, committer, reviewer and architect.

Initial cohort: Super-Genius, Justin (`itsafuu`), Carlos (`carlosgonzg`, verify commit aliases), Henrique (confirm identity). BOSS phases 20–22 and 23–25 are candidate evidence, not assumed completed or solely owned. Include architectural interventions and reusable architecture-review skill contributions separately.

### Measurement rules

- Capture UTC timestamps, pseudonymous session/device/agent IDs, tool correlation IDs, stage and phase hints, optional repository attribution, provenance and confidence.
- Match AskUserQuestion and ExitPlanMode requests/results. Detect plain-text question-to-next-human-prompt windows heuristically; explicit `[GSM:AWAITING_HUMAN]` marker improves confidence. Keep errors, cancellations and unmatched intervals separate. Do not infer an end for missing events.
- Compute cumulative duration, interval union, overlap, concurrency and cross-device deduplication per contributor. Intersect AI activity and human response windows across sessions. A developer may be answering another session while one waits. Neither wait latency nor agent lifetime equals active effort.
- Historical transcripts cannot establish exact model processing or offline human effort. Keep measured, inferred and contributor-confirmed quantities separate. Ask contributors to confirm active reading, discussion, planning, review, testing and offline work.
- GSD standard phase reference hypothesis: approximately 3–5 plans, 2–3 tasks per plan; verify the GSD version and granularity actually used. Normalize scope using complexity, risk, verified outcomes and rework, not plan count alone. Proposed GSPE unit is not an upstream GSD standard.
- Test the hypotheses of 1 active human hour per standard phase for the experienced architect and 2–2.5 hours for the general baseline. Do not assign those values to individual contributors as measured facts. Report sample size, median, mean, dispersion, missing coverage and uncertainty. Separate independent throughput from external review and corrective architecture effort. Do not use uncertain estimates alone for compensation.

## Priority 3: GSM client onboarding

Suggested invocation `/gsm:client-setup`. After the canonical GSM client exists, guide the developer through explicit installation, provider adapter selection, local storage and approved sync destination. Proposed commands (not yet guaranteed implemented):

```sh
gsm-client init
gsm-client history export --days 30
gsm-client history upload
gsm-client install claude
gsm-client providers list
gsm-client history export --provider codex --days 30
gsm-client status
gsm-client sync
```

Keep hooks opt-in, global across repositories, reversible and compatible with existing settings. Collect model request spans via OpenTelemetry when available. Use local buffering, idempotent batched authenticated synchronization, and configurable destinations. GSM owns OpenAPI schemas, C++ ingestion, RocksDB/storage interfaces, interval calculations and the Cloudflare-hosted SPA using existing frontend scaffold/Jinja2 generation. Skills must not duplicate those components.

## Implementation and acceptance checklist

- [ ] Initialize private repo and marketplace; verify installation with authorized developer accounts.
- [ ] Migrate architecture-review and gnus-standup from authoritative sources.
- [ ] Publish canonical historical exporter in GSM with pinned release and checksum; test malformed/missing records, overlap, cancellation, deduplication and privacy.
- [ ] Validate real Claude transcript variations and native Windows/Linux/macOS execution, including WSL/remote hosts.
- [ ] Create private R2 bucket, access policy, retention and upload procedure; test unauthorized read/list rejection.
- [ ] Run one-time exports on each participating developer environment; review before sharing.
- [ ] Centrally correlate approved exports with GitHub and GSD evidence; produce preliminary calibration with uncertainty and contributor confirmation.
- [ ] Integrate ongoing telemetry client only after explicit opt-in; document upgrade and uninstall.
- [ ] Add CI manifest validation, skill tests, secret scanning, versioning and release notes.

## Scope and status
This is a proposed implementation brief. No repository, bucket, credentials, plugin manifests or live client were created by this document. Confirm repository name, R2 account, access owners and retention before deployment. Keep all telemetry data outside the skills repository.


## Multi-provider architecture (normative extension)

The preceding Claude examples are the initial adapter, not a restriction on the system. All new code must support multiple applications, providers, models, accounts and execution environments. No repository filter. Do not assume that all usage is engineering work or that all engineering work uses GSD.

### Repository ownership and portability

Maintain canonical portable skill instructions in `skills/<name>/SKILL.md` and supporting references. Generate or package host-specific discovery manifests and wrappers from that source. Claude plugin marketplace is one distribution target; Codex skills, ChatGPT skills where supported, and standalone CLI usage are separate targets. Verify each host's current supported discovery paths and packaging format before implementation; do not assume a Claude marketplace can install into another host. Use a manifest-driven release process with checksums and CI tests. Avoid duplicating measurement code in skill wrappers. GSM owns adapters, CLI, schemas, storage and analytics. The shared skills repository owns workflow instructions and distribution glue.

```mermaid
flowchart TD
  S[Canonical shared skills] --> C[Claude plugin wrapper]
  S --> X[Codex skill wrapper]
  S --> H[ChatGPT skill or guided import]
  S --> L[Standalone CLI]
  C --> G[GSM client and adapter registry]
  X --> G
  H --> G
  L --> G
  G --> B[Local durable spool]
  B --> I[Authenticated ingestion API]
  I --> R[Private configurable storage]
  I --> A[Calibration and usage analytics]
  A --> D[Cloudflare-hosted dashboard]
```

### Application integration matrix

| Application / surface | Historical source | Live source | Initial priority |
|---|---|---|---|
| Claude Code | Retained local JSONL and subagent records | Supported hooks and OpenTelemetry | P0 |
| Codex CLI / IDE | Retained local session records, where available | Supported event stream, hooks or telemetry for installed version | P0 |
| ChatGPT web/mobile/desktop | User-authorized account export or supported organizational integration | Supported administrative or application integration only, where available | P1 |
| Claude web/desktop | User-authorized export where available | Supported integration only | P1 |
| OpenAI / Anthropic API applications | Application-owned request logs, authorized usage reports | Instrumented SDK calls or gateway spans | P1 |
| Gemini CLI, Cursor, Copilot, other agents | Documented export or local history when available | Supported adapter or instrumentation | P2 |
| Local models / OpenAI-compatible endpoints | Application logs | Instrumented client or gateway | P2 |

This matrix specifies intended integration paths, not verified availability. ChatGPT consumer conversation exports and organizational usage reports may have different fields and access rights; neither guarantees token counts, exact request durations or full agent traces. Do not scrape authenticated web UIs, read browser cookies, intercept private traffic or bypass access controls. Import account exports once per account rather than once per device; local CLI histories are imported per execution environment. Deduplicate overlaps between sources. Treat unsupported fields as null, not zero. Do not require every developer to use the same model or application.

### Canonical identity and event contract

Separate `application` (claude-code, codex-cli, chatgpt, custom), `provider` (anthropic, openai, local, unknown), `model_id` (reported identifier), `model_version` (if known), and `execution_mode` (interactive, agent, background, API). Preserve requested versus actual model when available; never infer model from application alone. Allow model changes within sessions and different models for parallel subagents.

Required event envelope: schema_version, event_id, contributor_id, source_id, application, event_type, timestamp_utc, provenance, confidence. Optional fields: pseudonymous account_id, device_id, session_id, parent_session_id, agent_id, parent_agent_id, request_id, tool_call_id, provider, model_id, requested_model_id, model_version, execution_mode, project_id, repository, workstream_id, phase_id, plan_id, GSD version and granularity. Include source record identity and adapter version for replay and deduplication. Preserve observed timestamps separately from import timestamps. Scope identifiers by source/account as appropriate; do not use device ID as the only deduplication key for cloud histories.

Normalized events: session.start/end, human.prompt, human.question.presented/answered/cancelled, model.request.start/end/error, tool.start/end/error, agent.start/end, gsd.stage.start/end, usage.reported, review.submitted, verification.completed. Distinguish observed events from reconstructed events. Support open intervals and clock uncertainty. Do not synthesize exact starts or ends when only a completion timestamp exists.

### Usage and cost accounting

Capture input, output, cached-read, cache-write and reasoning token counts where reported, with provider-specific definitions and raw numeric counter provenance. Include request counts, model latency, time to first token where observed, tool durations, agent concurrency, reported credits, monetary cost, currency, billing period and pricing source/version. Keep missing values nullable. Record whether a usage record is per-request, cumulative, or aggregated; never sum cumulative counters as independent requests. Avoid double counting reasoning/cache tokens already included in totals. Separate provider-reported cost from estimated list-price cost and subscription fees; do not pretend subscription cost can be assigned exactly to a phase. Do not add token totals across models as a proxy for equivalent work. Support model mix and cost per verified standard phase equivalent, with coverage and uncertainty.

### Adapter contract and proposed CLI

Each adapter exposes `discover()`, `capabilities()`, `import_history(range, source)`, `normalize(record)`, `checkpoint()` and optional `install_live()`, `uninstall_live()`, `health()`. Capability flags declare history, live events, model identity, token accounting, request spans, tool correlation and question timing. Version adapters independently; retain fixture tests for source format changes. Run parsers locally with bounded memory, no raw transcript logging and no implicit network access. Use explicit approval before installing hooks or uploading. Import must be replay-safe and resumable. Commands below are proposed interfaces, not implemented commands.

```sh
gsm-client providers list
gsm-client providers discover
gsm-client history export --provider claude-code --days 30
gsm-client history export --provider codex --days 30
gsm-client history import --provider chatgpt --file /path/to/authorized-export.zip
gsm-client history export --provider all --days 30
gsm-client usage report --group-by application,provider,model
gsm-client sync --destination approved-workspace
```

The `--provider` selector in these examples selects an application adapter, not a model vendor; consider renaming to `--adapter` for clarity. Account exports must be parsed locally and reduced to approved metadata before transfer. Never upload the source archive. Use explicit scope and contributor authorization for cloud account access. Do not put credentials in skill files, CLI arguments or logs.

### Cross-provider effort calibration

Build a single UTC interval timeline per contributor across applications, devices and agents. Compute union of human-response windows, union of observed AI request spans, intersections, cumulative AI agent time and concurrency separately. Preserve idle/unknown intervals; a human answering Codex while Claude waits must not be counted twice. Distinguish observed response latency from active human effort. Associate ChatGPT architectural discussions with a GSD phase only through explicit mapping or corroborated evidence; unassigned activity remains unassigned. Include non-GSD work separately. Use GitHub artifacts to validate outcomes and attribution, not to invent active time. Track model mix, quality, external review, rework and phase scope alongside throughput. Report sample size, missing data, confidence and contributor-confirmed corrections; avoid ranking people on incomplete or incomparable coverage.

### Security and acceptance

Global local discovery does not imply global organizational disclosure. Use local-only by default, reviewable exports, workspace-scoped access, private R2 or alternate approved destinations, unique object IDs, retention/deletion policies and auditable access. No raw prompts, responses, code, paths, credentials or account export archives in shared storage. Protect pseudonymous identifiers and repository names as sensitive metadata. Do not silently enable telemetry through skill installation.

Acceptance tests: Claude and Codex fixture imports into the same schema; ChatGPT export fixture with missing usage fields; one contributor using two applications simultaneously; model switching within a session; multiple agents with different models; duplicate cloud/local records; cumulative versus per-request token counters; malformed records and interrupted sessions; missing timestamps; timezone/clock skew; Windows/macOS/Linux/WSL; no repository filter; no raw content leakage; denied upload; private storage access; provider-independent reports. Validate real source formats and current host integration mechanisms before release.

### Delivery order

1. Shared portable skills and Claude/Codex distribution wrappers; canonical GSM adapter interface and event schema.
2. Historical Claude and Codex importers, local redaction and private export; begin team calibration immediately.
3. ChatGPT authorized export importer and manual phase attribution; expand to other providers as evidence allows.
4. Live hooks/request instrumentation, offline spool and authenticated ingestion.
5. Unified usage/cost/effort analytics and dashboard, then additional adapters.

This is a technical specification only. No new plugin, provider integration, bucket or repository has been deployed. Exact provider capabilities and manifest formats must be validated during implementation. The existing GSM PTDS and formulas remain authoritative for scoring; changes to those contracts require explicit versioning.
