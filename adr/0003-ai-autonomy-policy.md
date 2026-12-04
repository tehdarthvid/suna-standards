# ADR-0003: What AI agents may merge without me

- Status: Proposed
- Date: 2026-12-04
- Tier: core
- Semver impact: minor (adds rule `core.ai-merge-policy`)

## Context

All projects are managed with Claude Code, locally and from the mobile app. Updates are pulled automatically (plugin channel, Dependabot, `copier update`), and scheduled jobs will run `/align`. Without a written policy, what an agent may merge is decided ad hoc, session by session. Plugin code and anything reaching `stable` runs on the owner's machines.

## Options

1. **Nothing without me.** Every merge is reviewed by the owner. Safest; the owner is the bottleneck.
2. **Low-risk classes auto-merge.** Agents may merge, once CI passes: patch-level `copier update` PRs, Dependabot patch bumps of SHA-pinned actions, typo fixes in docs. Everything else needs the owner.
3. **Per-repo trust levels.** Option 2 plus a per-project override in `.standards/manifest.yaml` (e.g. the vault allows more, client repos allow nothing).

## Criteria

- Nothing that executes on the owner's machines (`stable`, hooks, scripts, actions) merges without the owner.
- Client repositories follow the client's rules first.
- Reversible: a wrong auto-merge is a revert, not an incident.
- Auditable: an auto-merge says so in the PR.

## Decision

Open. Recommendation: Option 3 with Option 1 as the default level, and these hard limits at every level:

- Never auto-merge into `suna-standards` (`main` or `stable`), `suna-bboard`, or any client repository.
- Never auto-merge changes to `.github/workflows/`, `.github/actions/`, `scripts/`, hooks or settings files.
- Never merge a PR the agent itself opened in the same session.

## Consequences

To be written when decided. Enforcement is GitHub rulesets (required reviews, code owners) rather than an instruction to the agent; the rule text only explains it.
