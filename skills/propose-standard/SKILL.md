---
name: propose-standard
description: Draft a change to the shared standards from a learning in the current project, and route it to the public standards repo or the private suna-bboard inbox. Use only when the user asks to propose or promote a standard.
disable-model-invocation: true
argument-hint: "<what to change>"
---

# Propose a change to the shared standards

You are in the project where the learning came up. Use its context to make the change concrete, then strip that context before it leaves.

## 1. Draft

Write, with the user:

- **Change**: the rule text (or script/check change), in the style of `${CLAUDE_PLUGIN_ROOT}/template/.standards/rules/`. One rule per bullet, each with a new id comment `<!-- id: <tier>.<short-name> -->`. Check existing ids there so the id is new and the rule does not duplicate one.
- **Tier**: core (every repo; must earn its place, it loads in every session), stack (`web`, `self-hosted-infra`, or a new one), or optional.
- **Why**: the problem it prevents, in general terms.
- **Enforcement**: guidance only, or also a check in `scripts/`.
- **ADR stub** if it is more than wording: copy `${CLAUDE_PLUGIN_ROOT}/adr/0000-template.md`, status Proposed.
- **Semver impact**: major, minor or patch (see the standards README, "Releasing").

## 2. Scrub

Remove everything specific to this project: names, paths, hostnames, client or customer details, code excerpts, incident details. Replace them with a generic example. Show the user the scrubbed text and the list of what was removed.

## 3. Route

Read `propose_via` in `.standards/manifest.yaml`:

- **`standards`** (public, personal projects): first show the user the full scrubbed text of the PR (title, body, rule change, CHANGELOG line, ADR stub) here in the session, and wait for their explicit confirmation. The PR is public the moment it opens, so this is the last chance to catch anything that does not belong there. Only after they confirm, open a PR on `tehdarthvid/suna-standards` on a branch `proposal/<id>`, with the rule change, the CHANGELOG line under "Unreleased", and the ADR stub. The PR body states tier, why and semver impact. If they ask for changes, revise and show it again. If anything in the draft came from outside this project, route it as `bboard` instead.
- **`bboard`** (private and client projects): do **not** open anything on the public repo. Write the scrubbed draft as `proposals/inbox/<YYYY-MM-DD>-<id>.md` in the private `suna-bboard` repo if this session can reach it; otherwise print it for the user to paste there. A bboard session reviews it and checks the scrub again, but cannot open anything here: its token is scoped to private repos (ADR-0003). The owner carries the clean text across, by giving it to a session in `suna-standards`, which opens the PR. Do not shortcut this with a credential for the public repo, from this session or the bboard session.

If `propose_via` is missing or has any other value, treat it as `bboard`.

## 4. Do not

- Edit `.standards/rules/` in this project. The change arrives here through the next `copier update`, like everywhere else.
- Merge anything.
