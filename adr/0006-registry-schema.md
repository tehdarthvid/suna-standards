# ADR-0006: The registry entry format is a published schema

- Status: Proposed
- Date: 2026-12-06
- Tier: n/a
- Semver impact: minor (adds a published format; no rule changes, nothing new fails in projects)

## Context

The bboard repo's `registry.yaml` lists every onboarded project, and `/standards:align` reads it. Its entry format was written down only in the `onboard` skill, as the block the skill prints. The manifest template said only that "the bboard registry mirrors it", and the README only named the file. A project onboarded without the plugin (by running Copier directly) could not tell what entry to write, and a second copy of the format anywhere else could drift from the skill's.

## Options

1. **Point the manifest comment and the README to the skill.** Smallest change. The format stays inside skill text, which no tool can validate and which is not where a person looks.
2. **State the format in the README.** Readable, but a second copy beside the skill's, and nothing validates entries.
3. **Chosen: a JSON Schema in `schemas/`, explained by `docs/registry.md`; the skills, the README and the manifest comment point to it.** One source; editors and CI can validate the registry against it.

## Criteria

One definition that every path to onboarding reaches; the bboard repo can enforce it instead of relying on instructions; nothing private in this public repo.

## Decision

Option 3. `schemas/registry.schema.json` describes the whole file (a list of entries). Its field names follow the manifest where the two overlap, so an entry can be copied from `.standards/manifest.yaml`. `scripts/selftest.py` checks that the schema's allowed values match `copier.yml` and that the doc's example fits the schema. It is not a rule: nothing in a project is checked against it, so it has no tier or rule id.

## Consequences

- The schema is a compatibility promise to the bboard repo: adding a field or allowed value is minor; removing or renaming one is major.
- A new stack or visibility in `copier.yml` must also change the schema, or the selftest fails.
- The bboard repo, from its own session: add the `yaml-language-server` header pinned to a release tag, and validate `registry.yaml` in CI.
- Projects see only a comment change in `.standards/manifest.yaml` on their next `copier update`.
