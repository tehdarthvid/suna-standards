# ADR-0004: A shared prefix per class of projects

- Status: Accepted on merge
- Date: 2026-12-04
- Tier: n/a
- Semver impact: none

## Context

The two platform repos were first named `standards` and `portfolio`. Their names appear in every consuming project (Copier source, CI action pin, plugin marketplace), so renaming later means touching every project. `portfolio` is also the conventional name for a developer's showcase site, and both names are generic enough to clash with future repos.

## Options

1. Generic names (`standards`, `portfolio`).
2. A separate GitHub organization holding short generic names.
3. A shared prefix per class of projects, e.g. `<prefix>-standards` (public) and `<prefix>-bboard` (private).

## Criteria

- Unambiguous in search and in CI pins; unlikely to clash with tools, products or other meanings.
- Room for a second class with different standards or tracking.
- Short to type.

## Decision

Option 3 with the prefix `suna` for personal projects: `suna-standards` and `suna-bboard`. "bboard" reads as both bulletin board (proposals, rollups and status are posted there) and blackboard (the AI blackboard pattern: independent agents read and write one shared board), and both describe the repo. It is short to type and has no clash in current tooling.

- A new prefix is created only for a real ownership or confidentiality boundary (e.g. client work, which may follow a client's standards and must never feed the public repo). A difference in tech stays a tier.
- A class may layer on another: Copier can apply several templates to one project, each with its own answers file (then `copier update` needs `-a <file>` for the extra one).
- The plugin and marketplace names are independent of the repo names: marketplace `suna`, plugin `standards`, so commands stay `/standards:<skill>`.

Rejected private-repo names: `portfolio` (reads as a showcase site), `fleet` (reads as Kubernetes/GitOps), `table` (database table), `bench` (benchmark).

Rejected prefixes (recorded so they are not reconsidered): `eng` (read as "English"), `nest` (NestJS), `forge` (software forges), `koba` (existing connotations), `sunna` (common spelling of the Islamic term Sunnah; noisy in search), sandbox words (imply disposable, while these repos hold the most trusted code).

## Consequences

- Names must be chosen before the first project is onboarded.
- Each class needs its own pair of repos and registry.
