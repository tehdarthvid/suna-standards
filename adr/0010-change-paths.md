# ADR-0010: Two paths for a change into the standard

- Status: Accepted
- Date: 2026-12-09
- Tier: n/a (how this repo is changed)
- Semver impact: none

## Context

The README describes one way a change reaches this repo: a learning surfaces in a project, that project's session drafts it with `/standards:propose-standard`, and it opens a pull request here (public project) or goes through the private bboard inbox first (private or client project).

Some changes do not start in a project. The owner also decides changes about the standard as a whole while coordinating it: its method, its tooling, the contract with bboard. A session in this repo then opens the pull request directly. This already happens, but nothing describes it, so it can look like a shortcut around the proposal route. Writing both paths down makes the flow an accepted one, and gives anyone who later finds a flaw in it something concrete to point at.

## Options

1. **Leave it undocumented.** Nothing to write, but every direct pull request looks like an exception, and a flaw in the reasoning has nowhere to surface.
2. **Send every change through the proposal route.** One path. But an owner decision about the standard itself has no project context to scrub, so the extra hop through bboard adds a record and a hand-off without adding safety.
3. **Name two paths, with a rule for which one applies.** Owner-decided changes come here directly; learnings from a project go through the proposal route.

## Criteria

- Project context never reaches this public repo unscrubbed.
- No session holds credentials on both sides (ADR-0003).
- Every change, whatever its path, is reconciled and reviewed here the same way.
- Simple enough to apply without asking.

## Decision

Option 3.

**Path A: owner-decided.** The owner decides a change to the standard as a whole, outside the work on any one project. A session in this repo opens the pull request from the owner's instructions. The owner reviews it. Example: the registry description field (ADR-0009). The need showed up in bboard and bboard drafted the spec, but the owner decided it at the standard level, so it came here directly.

**Path B: a learning from a project.** The learning surfaces while working on an onboarded project. That project's session drafts it with `/standards:propose-standard` and routes it by `propose_via` in its manifest, as the README describes: a public project opens the pull request here; a private or client project files it in the bboard inbox, where it is recorded and scrubbed, and the owner carries the clean text to a session here, which opens the pull request.

Which path:

- If the change was drafted from, or still carries, a specific project's context, it is path B, so the scrub happens before anything is public.
- If in doubt, use path B.
- Path A never carries private content: the session here does not read private checkouts (ADR-0003), and the owner gives it only text that is safe to publish, as in the last step of path B.

Both paths end the same way: a pull request here, reconciled against the whole standard (AGENTS.md, "Reconciling a proposal"), reviewed by the owner, merged by squash, released by the owner.

## Consequences

- A direct pull request from the owner's instructions is a normal path, not an exception.
- Path A rests on the owner's judgment that a change has no project context. The rule "if in doubt, path B" is the safeguard; a leak found in a path A pull request is the signal to revisit this.
- Revisit when a third source of changes appears, for example a scheduled `/standards:align` run from bboard that proposes changes.
