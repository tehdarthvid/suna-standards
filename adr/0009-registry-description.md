# ADR-0009: Registry entries carry a one-line description

- Status: Accepted
- Date: 2026-12-09
- Tier: n/a
- Semver impact: minor (adds a required field to the published registry format; no rule changes, nothing new fails in projects)

## Context

A registry entry (ADR-0006) says how a project is set up but not what it is. Someone reading `registry.yaml`, or an agent running `/standards:align` across it, sees only names and repo paths, and a client project's alias says nothing at all. The bboard repo wants a short description per entry, and the onboarding flow is where one can be written down once.

## Options

1. **Optional `description` field.** Existing registries keep validating, but entries without it stay unexplained, and nothing prompts for one.
2. **Chosen: required `description` field, drafted during onboarding and confirmed by the owner.** Every entry explains itself. The bboard repo backfills existing entries when it moves its schema pin to the release that adds the field.
3. **Keep descriptions outside the registry,** in bboard notes. No format change, but a second list to keep in step with the registry.

## Criteria

Every entry readable on its own; no private or client-identifying text from a project's session; the bboard repo stays the only writer of its registry.

## Decision

Option 2. `schemas/registry.schema.json` adds a required `description` string (at least one character). `/standards:onboard` drafts the line from the repo's GitHub description or README, the owner confirms or edits it, and the skill prints it with the rest of the entry. For client work the line describes the project under its alias, never naming or identifying the client. The onboarded project never writes the registry: the owner adds the printed entry from a bboard session, and the bboard repo backfills entries that predate the field.

## Consequences

- The bboard repo must add `description` to every existing entry before it moves its `yaml-language-server` pin to the release that adds the field, or its registry stops validating.
- ADR-0006 called adding a field minor. A required field breaks validation until the backfill, but only for the bboard repo, which controls when it moves its pin, so it stays minor.
- Projects see no change; only the `onboard` skill's printed entry grows by one line.
