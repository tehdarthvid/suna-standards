# ADR-0012: Pre-push hook for session links

- Status: Accepted
- Date: 2026-12-09 (amended 2026-12-11: notes on cloud clones and on testing the hook)
- Tier: core (rule `core.no-claude-links` gains a local check; `core.no-local-edits` lists `.githooks/` as generated)
- Semver impact: minor (new template files and a Copier task; nothing new can fail CI)

## Context

ADR-0008 set up three checks for AI session links and ids: the agent reads its pull request back, the warn-only `no-session-links` guard scans the title, description and commit messages in CI, and the owner cleans the description's edit history before merging. All three act after the text is public.

For commits that is too late. A push sends every commit the remote does not have, not only the newest one. If one commit adds a link and a later one removes it, both go up. A squash merge keeps the link out of `main`, but the pull request keeps the original commits, and GitHub keeps pull request refs for good, so they stay reachable by their id after the branch is deleted. Only a request to GitHub Support removes them. Before the push, the same mistake costs one `git reset --soft`.

ADR-0008 set a hook aside (option 4) because the links come mostly from cloud and platform-driven sessions, which a local hook does not reach. That is still true, and it is why CI stays. But many pushes do come from the owner's machines, and there a hook is the only check that acts before anything leaves.

## Options

1. **No hook.** Rely on the agent checking commit messages before pushing (the rule) and on CI. Both act on what is already public, or depend on the agent remembering.
2. **A git pre-push hook shipped with the template.** Scans every commit being pushed, messages and added lines, with the guard's own patterns, and stops the push on a hit. Runs only where it is turned on; `--no-verify` skips it.
3. **A Claude Code hook in the plugin.** Would only see agent pushes in local Claude Code sessions, not a person's push or another agent's, and the plugin ships no hooks by policy (README, Security).

## Criteria

- Stops the leak before it is public, not after.
- One definition of what counts as a link: the guard's patterns, not a second copy that drifts.
- Covers every commit in the push, including a new branch's whole range.
- Never breaks a project's existing hooks, and never fails a `copier copy` or `copier update`.

## Decision

Option 2.

- **Logic** in `scripts/pre_push.py`. It imports `session_links.find` from `scripts/session_links.py`, so there is one set of patterns for CI, the read-back step and the hook. For each ref git is about to push, it scans the commits reachable from the local tip and not from any remote-tracking ref or the remote's current tip. That covers a new branch from where it left the pushed history. In each commit it scans the message and the lines the diff adds (the first parent's diff for a merge). It skips generated rule files under `.standards/rules/`, which quote the rule they come with.
- **On a hit** it stops the push and prints, per commit, the kind of hit and where (the message or a file path), never the matched text. It explains that a fixing commit does not help and gives the rewrite: `git reset --soft <parent of the first unpushed commit>`, remove the link, commit again, push. `--no-verify` is named only for a false positive.
- **Shipped by the template** as generated files in `.githooks/`: `pre-push`, a POSIX shell wrapper that uses the first of `python3`, `python` and `py -3` that runs and is Python 3 (so app store stubs are skipped) and skips with a warning if none is, and copies of `pre_push.py` and `session_links.py`. In this repo those two are symlinks to `scripts/`, which Copier writes out as plain copies, so the patterns still have one source.
- **Turned on by a Copier task** that runs `pre_push.py --install` on every `copier copy` and `copier update`, with the Python that runs Copier and without a shell, so it needs no `python3` on `PATH`. It sets `core.hooksPath` to `.githooks` in that clone, unless the clone already sets `core.hooksPath` or has its own hooks in `.git/hooks/`; then it leaves them alone and prints how to chain the hook. It never fails the copy. Turning it on through `.claude/settings.json` was not an option: Copier never updates that file after the first copy (`_skip_if_exists`), and it is agent configuration the owner changes.
- **Other clones** need `git config core.hooksPath .githooks` once. Git does not take hook settings from a clone, so a fresh cloud clone runs no hook unless the environment's setup script does this. The template's `CONTRIBUTING.md`, the `onboard` skill and this repo's `AGENTS.md` say so.
- **This repo** uses the template's hook: `.githooks` is a symlink to `template/.githooks`.

### Layers

Each check covers a different moment, so they overlap less than it seems.

| Check                                 | Covers                                                | When                                 | Effect                                                  |
| ------------------------------------- | ----------------------------------------------------- | ------------------------------------ | ------------------------------------------------------- |
| Rule `core.no-claude-links`           | Everything an agent writes                            | While writing                        | Prevents, if followed                                   |
| Pre-push hook (this ADR)              | Commit messages and added lines                       | Before the commits leave the machine | Prevents, where turned on; `--no-verify` skips it       |
| Agent read-back                       | Pull request title and description                    | Right after posting                  | Fixes the text; the edit history keeps the old revision |
| `no-session-links` guard (CI)         | Pull request title, description and commit messages   | After they are public                | Detects only (warn-only)                                |
| Owner review and edit history cleanup | Description and reported comments, with their history | Before merge                         | Cleans up by hand                                       |

The hook is the only layer that acts before anything is public, and only for commits: a pull request description is posted through the API, so no git hook sees it. CI also scans commits; that overlap is deliberate, because CI still catches pushes from clones without the hook, such as cloud sessions.

## Consequences

- Projects get the hook with `copier update` to this release; where the update runs, the task turns it on.
- `copier copy --trust` now runs a task. It runs code from the release being applied, like the CI action does.
- The hook is soft. `--no-verify` skips it, and a clone without the setting runs nothing. It also scans file content, which the rule does not cover, so a file that must hold a `claude.ai` link needs `--no-verify` for that push.
- If a clone's remote-tracking refs are stale, the hook scans more commits than the push sends. That costs time, not correctness. A repository's first push scans its whole history, including old session trailers that ADR-0008 left in place.
- Revisit when cloud environments can run repository hooks by default, or if `--no-verify` shows up in the hit records (ADR-0008, point 4).

## Notes

- **Cloud setup verified (2026-12-10).** A cloud environment whose setup script runs `git config core.hooksPath .githooks` in clones that have `.githooks/` gets the hook, and a test hit stopped as designed: exit status 1 and a clear message.
- **Test the hook by running it directly, never by pushing.** Run `.githooks/pre-push origin <url>` with the ref lines git would send on standard input (`<local ref> <local sha> <remote ref> <remote sha>`), on a throwaway branch, and delete the test commit afterwards. A test push that the hook misses, for example in a clone where it is not turned on, publishes the marker for good (see Context).
- **A test marker for an id needs, after the prefix** (`session_`, `chan_` or `cmsg_`), **at least 16 id characters, or at least 6 that mix a digit and a capital letter** (amended 2026-12-12; until then only the first form matched, so ids cut short were missed). An all-lowercase marker under 16 characters, such as a prefix and a word, does not match by design, so the hook lets it through and the test wrongly looks like a bug.
