# ADR-0005: Release gate: signed tag checked in CI, deploy key moves `stable`

- Status: Accepted
- Date: 2026-12-06
- Tier: n/a
- Semver impact: none (this repo's release process; nothing changes for projects)

## Context

ADR-0003, hard limit 2: only the owner releases `suna-standards`; tags are signed; `stable` moves only by the release workflow. Setting up v0.1.0 showed that the planned enforcement does not work:

- A ruleset bypass for the GitHub Actions app is refused on a repository owned by a personal account (API: "integration must be part of the ruleset source or owner organization"). The web form does not offer the app either. So a `stable` ruleset that restricts updates would also stop the release workflow.
- The bypass for the Repository admin role applies to every token that acts as the owner, including an agent's fine-grained token without the Administration permission (tested 2026-12-06: with tag creation restricted and the admin role in the bypass list, the agent token pushed and deleted a `v*` tag). ADR-0003 predicted this: GitHub cannot tell an AI action from the owner's.
- The release workflow checked the tag against `VERSION` and `main`, but not its signature. Any `v*.*.*` tag pushed with an agent token would have moved `stable`.

What does separate the owner from an agent: the signing key (held by a key agent that asks the owner to approve each use), and credentials the agent token cannot read or change (deploy keys, environment secrets and variables, workflow files).

## Options

1. **Admin bypass on `stable`; the owner moves `stable` by hand after the workflow passes.** Simple, no secret. Does not stop an agent token, which gets the same bypass.
2. **No update restriction on `stable`, only no force push and no deletion; the workflow pushes with `GITHUB_TOKEN`.** Keeps automation. Any token with Contents write can still move `stable`.
3. **Chosen: the workflow checks the tag signature, then pushes `stable` with a deploy key; the `stable` ruleset bypasses deploy keys only.**

## Criteria

An agent token (Contents and pull requests write, no Administration, Workflows, Secrets, Variables or Environments) must not be able to move `stable`, directly or through the workflow. The owner's work per release stays one signed tag.

## Decision

Option 3:

- `protect-stable` ruleset: restrict updates, restrict deletions, block force pushes; the only bypass is **deploy keys**. Not even the owner pushes `stable` directly.
- `release` environment, open to tags matching `v*.*.*` only. It holds the secret `STABLE_DEPLOY_KEY` (private half of a write deploy key) and the variable `RELEASE_ALLOWED_SIGNERS` (`release <owner's signing public key>`).
- `release.yml` checks that the tag is annotated, points at the pushed commit and carries an SSH signature that `ssh-keygen -Y verify` accepts for the allowed signer, then the existing checks (`VERSION`, on `main`), then pushes `stable` with the deploy key.
- The allowed signer is an environment variable, not a file in the repository, so a merged pull request cannot add a key.
- `protect-release-tags` (restrict creation, update and deletion of `v*`, admin bypass) stays as a guard against mistakes; it is not the wall.

## Consequences

- An agent-pushed tag fails the signature check and moves nothing. An agent push to `stable` is refused by the ruleset.
- An older tagged commit runs its own older `release.yml`, which pushes with `GITHUB_TOKEN` and is refused by the ruleset. Workflow files cannot be changed by the agent token (no Workflows permission).
- The owner keeps a deploy key and its secret: rotate them when the signing key or the release setup changes. A new signing key needs `RELEASE_ALLOWED_SIGNERS` updated before the next release.
- The scheme depends on the agent token never getting Administration, Workflows, Secrets, Variables or Environments permissions. Check this when tokens are renewed.
- The `release` environment does not allow administrators to bypass its protection rules. An agent token acts with the owner's admin role, and GitHub's docs list the tag-only deployment policy among the protection rules that bypass covers. Releases come from `v*.*.*` tags and never need the bypass.

## Revisit when

- The repository moves to an organization (a GitHub Actions bypass becomes possible).
- A machine account exists (ADR-0003, option C).
- GitHub adds signed-tag enforcement to tag rulesets.
