# ADR-0001: One public standards repo, pulled by every project

- Status: Accepted on merge
- Date: 2026-12-04
- Tier: n/a
- Semver impact: none

## Context

Learnings (agent rules, CI practices, security reviews such as PQC readiness) surface in one project at a time and were copied into the others by hand. Copies drift, and it is never clear which project has which version.

## Options

1. Keep copying by hand, with a checklist.
2. A shared repo that projects **pull** from, by released version.
3. A shared repo that **pushes** changes into projects (bot PRs from the centre).

## Criteria

- One source of truth, versioned.
- A project can lag or opt out of a rule, visibly (waiver), not silently.
- Works for public, private and local-only repos.
- Mostly tool-agnostic, so a change of coding agent does not mean starting over.

## Decision

Option 2. A public `suna-standards` repo holds rules, method, checks and templates; projects pull released versions (Copier for files, a pinned action for CI, a plugin channel for skills). Changes flow one way: drafted in a project, reconciled here, released, pulled everywhere. Local edits to shared files are not allowed; waivers are.

A separate private `suna-bboard` repo holds everything that must not be public: the registry, rollups, sensitive campaign records, initiative plans and the scrub gate for proposals from private projects.

Public, because nothing in it is secret by design, and because private marketplaces and actions need credentials in every consumer, including CI and cloud sessions.

## Consequences

- Every rule change is a release; small changes still cost a PR and a tag.
- The public repo must never receive project context. The scrub gate in `suna-bboard` and the rule in `AGENTS.md` exist for that.
- Pull means projects can lag. `/align` and the CI check make the lag visible.
