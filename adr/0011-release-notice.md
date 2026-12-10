# ADR-0011: Release notice in the standards check

- Status: Accepted
- Date: 2026-12-09 (amended 2026-12-10: the workflow runs on pushes to any branch, ADR-0013)
- Tier: n/a (CI action; no rule changes)
- Semver impact: minor (a new warn-only step in the `standards-check` action)

## Context

A project's `standards` workflow runs the `standards-check` action pinned to the release the project was rendered from, for example v0.3.0. The checker compares the project against that release only, so nothing tells the project that v0.4.0 exists.

The planned signal is a scheduled `/standards:align` across all projects, run from bboard. It is not running yet, and `/standards:align` is a plugin skill, which cloud sessions do not have. Until then a project hears of a release only when the owner remembers to ask for the update.

## Options

1. **Wait for the scheduled aligner.** No new code, but no signal until the agent credentials and the schedule exist.
2. **Compare against the plugin or `main` in the checker.** The pinned checker cannot know what is newer than itself without asking the network.
3. **A warn-only step in the action that reads the public repo's release tags** and compares them with the project's pin.
4. **A failing check when behind.** Forces the update, but a release would block every open pull request in every project until each one updates, including repos not ready to.

## Criteria

- Never blocks a pull request: a project may have reasons not to update at once.
- Needs no token or extra workflow permissions; works the same for public and private projects.
- Fails soft: no network or an odd pin is not an error.
- Check logic lives in `scripts/`.

## Decision

Option 3. `scripts/release_notice.py` runs as a step of the `standards-check` action, before the check:

- It reads `_commit` from the project's `.copier-answers.yml`. A release (`vX.Y.Z`) or a commit after one (`vX.Y.Z-N-gSHA`) counts as that release; a bare commit id is skipped.
- It lists the tags of the public repo with `git ls-remote --tags`, run from an empty folder so the checkout's token does not apply. Only `vX.Y.Z` tags count, compared numerically. `git ls-remote` was chosen over the REST API, whose unauthenticated rate limit is shared by every job on a runner's address.
- If a newer release exists, it prints a `::warning` annotation and adds a line to the job summary: "suna-standards vX is available; this repo is on vY".
- Anything else (no network, timeout, no tags, no answers file) prints a one-line skip. The script always exits 0 and the step has `continue-on-error`, so it never fails the job.

The notice is an interim signal. A scheduled `/standards:align` remains the plan for drift across all projects.

## Consequences

- Best effort: it fires only when the project's `standards` workflow runs: pull requests, pushes to any branch (ADR-0013; at first only `main`), and the weekly scheduled run. GitHub turns off scheduled workflows in a public repo after 60 days without activity, so a long-idle repo does not hear of a release.
- A project gets the notice only after one `copier update` to a release that includes it, since the workflow runs the action at the project's pin.
- Local-only repos have no CI and get no notice; `/standards:align` still covers them.
- The step adds one network call per run to github.com. A failure there costs a skipped notice, nothing else.
