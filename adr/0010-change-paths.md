# ADR-0010: Two paths for a change into the standard

- Status: Accepted
- Date: 2026-12-09
- Tier: n/a (how this repo is changed); the skill change ships to every project with the plugin
- Semver impact: minor (`/standards:propose-standard` gains a confirm step before it opens a public pull request)

## Context

The README describes one way a change reaches this repo: a learning surfaces in a project, that project's session drafts it with `/standards:propose-standard`, and it opens a pull request here (public project) or goes through the private bboard inbox first (private or client project).

Some changes do not start in a project. The owner also decides changes about the standard as a whole while coordinating it: its method, its tooling, the contract with bboard. A session in this repo then opens the pull request directly. This already happens, but nothing describes it, so it can look like a shortcut around the proposal route. Writing both paths down makes the flow an accepted one, and gives anyone who later finds a flaw in it something concrete to point at.

Writing it down also showed that the direct route for public projects had no recorded reason. The template has set `propose_via: standards` for public personal projects since the first commit; ADR-0001 and ADR-0003 describe the bboard scrub gate for private content only.

## Options

1. **Leave it undocumented.** Nothing to write, but every direct pull request looks like an exception, and a flaw in the reasoning has nowhere to surface.
2. **Send every change through bboard.** One path. But an owner decision about the standard itself has no project context to scrub, and routing public projects through bboard means the owner carries every public proposal across by hand, in a system where the owner's time is the bottleneck.
3. **Name two paths, with a rule for which one applies,** keep the direct route for public projects, and add an owner review before a public project's draft becomes public.

## Criteria

- Project context never reaches this public repo unscrubbed.
- No session holds credentials on both sides (ADR-0003).
- Every change, whatever its path, is reconciled and reviewed here the same way.
- Simple enough to apply without asking.
- Honest about which controls are enforced and which rely on an agent following instructions.

## Decision

Option 3.

### Path A: owner-decided

The owner decides a change to the standard as a whole, outside the work on any one project. A session in this repo opens the pull request from the owner's instructions. The owner reviews it. Example: the registry description field (ADR-0009). The need showed up in bboard and bboard drafted the spec, but the owner decided it at the standard level, so it came here directly.

### Path B: a learning from a project

The learning surfaces while working on an onboarded project. That project's session drafts it with `/standards:propose-standard`, scrubs it, and routes it by `propose_via` in the project's manifest:

- **Private or client project (`bboard`):** the draft goes to the bboard inbox, where it is recorded and the scrub is checked again. The owner carries the clean text to a session here, which opens the pull request.
- **Public personal project (`standards`):** the session shows the owner the scrubbed draft in the session and opens the pull request here only after the owner confirms it.

Why public projects may come here directly: their context is already public, so a proposal built from it exposes nothing new. It is not assumed that such a pull request is clean. The gaps:

1. The session can still bring in material from outside the project: the owner's other work, machine details, session links. "The project is public" covers none of that.
2. Before this ADR, the skill's own scrub was the only check before the draft went public; nobody reviewed it. The confirm step closes this gap: the owner sees the draft before it is public.
3. The `no-session-links` guard (ADR-0008) runs only after the text is posted, when a link is already in the edit history.
4. The route follows the manifest's visibility and confidentiality, set at onboarding. A wrong label sends proposals the wrong way. A missing or unknown `propose_via` is treated as `bboard`.

### Which path

- If the change was drafted from, or still carries, a specific project's context, it is path B, so the scrub happens before anything is public.
- If in doubt, use path B; within path B, if in doubt, route through bboard.
- Path A never carries private content: the session here does not read private checkouts (ADR-0003), and the owner gives it only text that is safe to publish, as in the last step of the bboard route.

Both paths end the same way: a pull request here, reconciled against the whole standard (AGENTS.md, "Reconciling a proposal"), reviewed by the owner, merged by squash, released by the owner.

### What is enforced and what is best effort

| Control                                                                                                | Kind                                            | What it rests on                                                                                                                                                                                                                                                                                                                              |
| ------------------------------------------------------------------------------------------------------ | ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A private-side token cannot push to this repo                                                          | Enforced                                        | GitHub enforces a fine-grained token's repository scope. It holds as long as every agent token is issued for one side only, which is the owner's practice (ADR-0003), not something GitHub checks.                                                                                                                                            |
| Nothing reaches projects without a signed release                                                      | Enforced                                        | Signed tag and release workflow (ADR-0005). It stops a bad change from rolling out; it does not stop text from being public once a pull request exists.                                                                                                                                                                                       |
| Scrub step, owner confirm step, route by `propose_via`, "if in doubt, path B", path A's owner judgment | Best effort                                     | Skill and AGENTS.md instructions. A session that holds a public-repo token can skip any of them, or open a pull request without the skill at all.                                                                                                                                                                                             |
| `no-session-links` guard                                                                               | Best effort, after the fact                     | Warn-only CI on the title, description and commits, after they are posted (ADR-0008). It lets through only the bare generic `claude.ai/code` footer link, which names no session.                                                                                                                                                             |
| `pre-push` git hook                                                                                    | Best effort, before the fact                    | Stops a push whose commits hold a session link or id, before they are public. Only in clones where it is turned on, and `--no-verify` skips it (ADR-0012, which also lays out every check on session links).                                                                                                                                  |
| Owner review before merge                                                                              | Best effort for the merge, nothing for exposure | The ruleset requires a pull request, but an agent token acts as the owner and has the admin bypass (README, Security), so the merge waits on the owner's go-ahead: a permission prompt in local sessions, instructions elsewhere (ADR-0003). The pull request is public from the moment it is opened. Corrected 2026-12-11; it said enforced. |

So on the direct public route, nothing enforced stands between a session's draft and a public pull request. The confirm step makes that a reviewed step, but it is an instruction, not a wall.

## Consequences

- A direct pull request from the owner's instructions is a normal path, not an exception.
- `/standards:propose-standard` waits for the owner's confirmation before opening a public pull request. The owner reads each public proposal once more, in the session.
- Path A rests on the owner's judgment that a change has no project context; "if in doubt, path B" is the safeguard.
- Revisit, and route public projects through bboard as well, if the confirm step proves not enough: for example a guard hit or a leak found in a pull request that went through it.
- Revisit when a third source of changes appears, for example a scheduled `/standards:align` run from bboard that proposes changes.
