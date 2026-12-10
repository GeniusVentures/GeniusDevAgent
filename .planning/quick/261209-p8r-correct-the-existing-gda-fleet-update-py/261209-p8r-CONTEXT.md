# Quick Task 261209-p8r: Correct gda_fleet_update.py fleet update utility — Context

**Gathered:** 2026-12-10
**Status:** Ready for planning

## Task Boundary

Correct the existing `gda_fleet_update.py` fleet update utility so it automatically pushes updated `main` and `develop` branches to `origin` — never other working branches — while preserving recursive repository discovery, submodule exclusions, managed-rules validation, temporary worktrees and isolated AGENTS.md commits. Fetch remote branch state before updating; handle previously committed but unpushed shared rule updates even when local rules are already current; never accidentally publish unrelated local commits, force-push, overwrite remote changes or bypass branch protection; verify the source GeniusDevAgent revision is the approved origin/main revision; report local commits, successful pushes, already-current branches, divergent branches and failures separately. Update the existing README and add automated tests (successful pushes, unpushed prior updates, working branch isolation, divergent branches, push rejection). Keep the Python implementation and Windows/Linux/macOS wrappers; no new utility or dependency.

## Implementation Decisions

### GSD artifacts
- ~~None in this repository. GeniusDevAgent is the canonical policy source, not a consuming GSD project; previous fleet work (PR #13) committed without `.planning/`. Planning artifacts live in `/tmp/gsd-quick-261209-p8r/` for this run only.~~
- **Amended 2026-12-10 (owner revision, mid-task):** the owner directed that the scratch artifacts be committed durably under `.planning/quick/261209-p8r-correct-the-existing-gda-fleet-update-py/` rather than left in ephemeral `/tmp` — this repo's governance values durable review provenance. The original decision is recorded above (struck through) for provenance; no ROADMAP.md/STATE.md scaffold was created (explicitly out of scope).

### Branch strategy
- Feature branch `fix/fleet-auto-push` forked from `origin/main`, commits land there, draft PR at the end. Direct commits to `main` are blocked by branch protection.

### Push-safety predicate
- A branch is publishable only when it is a fast-forward of its `origin` counterpart AND every unpushed commit (`origin/<branch>..<branch>`) touches only `AGENTS.md`. Any other file in any unpushed commit blocks the push (reported, not failed silently).

### Claude's Discretion
- Exact report formatting, function decomposition inside `gda_fleet_update.py`, and test fixture construction, following existing repo conventions.

## Specific Ideas

- Current script ends with "No pushes performed." (gda_fleet_update.py:144); README line ~129 documents "never pushes" — both must be rewritten.
- Existing source-revision check (branch == main, gda.py/rules clean) must be strengthened: after fetching, require GeniusDevAgent `HEAD == origin/main`.
- Wrappers (`gda_fleet_update.sh`, `gda_fleet_update.bat`) stay unchanged.

## Canonical References

- README.md "Updating a fleet of local repositories" and "Review policy authority and repository protection" sections.
- Repo AGENTS.md (lazy-senior-developer rules, standard library only, no new dependencies).
