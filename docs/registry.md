# Registry entry format

The private bboard repo keeps `registry.yaml`: a YAML list with one entry per onboarded project. `/standards:align` reads it to check every project; `/standards:onboard` prints the entry to add.

The format is defined by [`schemas/registry.schema.json`](../schemas/registry.schema.json) (JSON Schema 2020-12). This page explains it; the schema wins if they ever differ.

## Fields

All fields are required. No other fields are allowed.

| Field             | Value                                                                                                                 | Where it comes from                                                          |
| ----------------- | --------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| `name`            | Short project name. For client work, the alias, never the client's name                                               | `name` in `.standards/manifest.yaml`                                         |
| `description`     | One line on what the project is. For client work, describe it under the alias, never naming or identifying the client | drafted from the repo's GitHub description or README, confirmed by the owner |
| `repo`            | `owner/repo` for a GitHub repo, `local:<machine>:<path>` for a local-only repo                                        | the repo's remote, or where it lives                                         |
| `visibility`      | `public`, `private` or `local-only`                                                                                   | `visibility` in the manifest                                                 |
| `confidentiality` | `personal` or `client`                                                                                                | `confidentiality` in the manifest                                            |
| `stacks`          | List of `web`, `self-hosted-infra`; `[]` for none                                                                     | `tiers.stacks` in the manifest                                               |
| `ai_assisted`     | `true` or `false`                                                                                                     | `ai_assisted` in the manifest                                                |
| `onboarded`       | Date the project was onboarded, `YYYY-MM-DD`                                                                          | the onboarding PR                                                            |

Five fields copy the manifest as they are. `description` is the one field the manifest does not hold: draft it from the repo's GitHub description or README, and have the owner confirm it.

The bboard repo writes `registry.yaml`, never the onboarded project: `/standards:onboard` ends by printing the entry, ready to paste, with an ask to give it to a bboard session ([ONBOARDING.md](../ONBOARDING.md), step 11, for onboarding without the plugin).

## Example

```yaml
# yaml-language-server: $schema=https://raw.githubusercontent.com/tehdarthvid/suna-standards/v0.3.0/schemas/registry.schema.json
- name: example-project
  description: Static site that publishes the example project's documentation
  repo: example-owner/example-project
  visibility: public
  confidentiality: personal
  stacks: [web]
  ai_assisted: true
  onboarded: 2026-01-31
```

The first line lets editors with the YAML language server validate the file. Pin it to a release tag, not `main` or `stable`, and move the tag when the bboard repo adopts a new release.

## Changes to the format

The values of `visibility`, `confidentiality` and `stacks` follow the template's choices in `copier.yml`; `scripts/selftest.py` fails if they drift apart. Adding a field or an allowed value is a minor release; removing or renaming one is a major release, because existing registries stop validating.
