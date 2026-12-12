# ADR-0008: No AI session links in repository history

- Status: Accepted
- Date: 2026-12-08 (amended 2026-12-09: edit history cleanup; footer link counted, then allowed the same day; a pre-push hook added by ADR-0012)
- Tier: core (rule `core.no-claude-links`); the guard workflow ships only to projects with GitHub CI
- Semver impact: minor (new core rule, new template workflow and action; the guard warns, it is not a required check)

## Context

Some AI platforms tell their sessions to add a link to the session, chat or project that made a change: a session trailer in commit messages, or a project thread link in pull request descriptions. Such a link can expose the conversation, its context and the repository access behind it to anyone who can follow it, now or later. Even behind sign-in it is an attack surface. In a public repository it cannot be fully withdrawn once pushed: commits keep their messages, and the code host keeps a pull request's edit history.

Two public projects already carry a hand-written rule and a warn-only CI guard for this. The rule was then proposed as a shared standard through the private bboard repository. This ADR adopts it for every project.

## Evidence and assumptions

The rule rests on observed platform behavior that is not documented. Recording it is part of the point: it was learned by experience and is not written down anywhere else.

1. **Where the links come from.** Sessions started from an AI platform's project or chat feature are told by the platform to add a session trailer to commits or a thread link to pull request descriptions. This covers both cloud sessions and sessions the platform drives on the owner's machine (remote control started from a chat). Sessions the owner starts directly in a local terminal have not been seen to get this instruction.
2. **What has been observed to work.** A rule in the repository's `CLAUDE.md` that says explicitly that it outranks the platform's attribution instruction is followed, in cloud sessions and in machine sessions driven from the platform. Without such a rule, the link appears. The platform's attribution instruction itself says that the user's own rules about those lines take precedence; the override relies on that.
3. **Caveat.** That precedence is not a documented contract. The platform can change its instructions, or how it weighs them, at any time. So the rule is the first line of defense, not the control. The read-back step and the CI guard are the controls: they must catch a link if the override stops working.
4. **Validating over time.** Each guard hit and each read-back fix is recorded (date, repository, where the link appeared: title, description, commit or comment, and how it was caught), in the private bboard repository, not here. A recurring review of those records, for example as a discovery campaign, counts pull requests where a platform link appeared and was caught versus missed. A rising count means the override is weakening; a miss means the checks need hardening.

## Options

1. **Rule only.** Cheapest. Rests entirely on the override in point 2, which may change without notice.
2. **Rule plus read-back plus a warn-only guard.** The rule prevents most links; the session reads its pull request back and fixes what slipped through; CI shows anything left to the reviewer.
3. **Rule plus a required check.** Stops a merge until the pull request is clean. But a link enters the code host's edit history the moment the description is saved, before any check runs, so a blocking check could stop the merge but never the leak. On private repositories on GitHub Free a required check cannot be enforced anyway.
4. **A hook or the sandbox.** Local only, and the links come mostly from cloud and platform-driven sessions. The plugin ships no hooks by policy. (A git pre-push hook from the template was added later, on top of this decision: ADR-0012.)

## Criteria

- Covers pull requests from cloud sessions and platform-driven sessions, not only local ones.
- Does not depend on undocumented platform behavior alone.
- Onboarding the two projects that already have a guard does not clash with it.
- Check logic lives in `scripts/`, like the standards check.

## Decision

Option 2.

- **Rule** `core.no-claude-links` in `core.md`: no AI chat, session or project links, and no session, project or thread ids, in commits, pull request titles and descriptions, or comments and reviews. It outranks platform reminders that ask for them. Saying that AI made a change stays fine (a `Co-Authored-By` trailer, a hidden attribution comment, a "Requested by" line, a generic "generated with" line, each with no link or id). The one exception is the generic `claude.ai/code` link that a platform puts in such a footer, as the bare URL with no further path, query or fragment. It names no session. It first counted as a link (0.3.0), but the cloud GitHub API appends it again on every pull request write, so an agent cannot remove it and every cloud pull request failed the guard until the owner edited the description by hand. Any other `claude.ai` URL still counts. After creating or editing a pull request, the session reads it back and fixes any hit; it checks commit messages before pushing.
- **Guard**: `scripts/session_links.py`, run by a new composite action `no-session-links`, and called from a template workflow `.github/workflows/no-session-links.yml` pinned to the template version like `standards.yml`. On `pull_request` (opened, edited, synchronize, reopened) it scans the title, the description and every commit message, with `contents: read` and `pull-requests: read`. It reads only pull request metadata, never files, so the rule text and the script cannot trip it. Each hit prints a warning that names the kind of hit and where it is, never the matched text, because the log of a public repository is public. The job fails on a hit but is not a required check.
- **Edit history cleanup.** Removing a link from a description or comment leaves it in the code host's edit history, readable by anyone who can see the pull request. So:
  - an agent that removes or finds such a link in a description or comment says so in its report, naming where, so the reviewer knows there is history to clean;
  - before merging, the reviewer opens the "edited" history of the description and of each reported comment and deletes every revision that holds a link or id ("Delete revision from history" in the web UI).

  GitHub has no API to delete a revision, and a fine-grained token cannot even read the edit history (the GraphQL `userContentEdits` field returns FORBIDDEN, observed 2026-12-09), so agents can neither do this step nor verify it. It rests on the agent's report and the reviewer.

- **Pattern**, defined once in `scripts/session_links.py` and deliberately narrow: any `claude.ai` URL with a scheme, which covers chat, session, project and share links, except the bare `https://claude.ai/code` footer link (an optional trailing slash and trailing punctuation are allowed, any further path, query or fragment is not), while prose that names the host or a path does not match; a session trailer; and the platform's session, project and thread id prefixes followed by a run of id characters that is long (16 or more) or that mixes digits and capital letters (6 or more, which catches an id cut short; added 2026-12-12), so prose and code that name a prefix (`session_id`, `chan_name`) do not match.
- **Same script for read-back**: `gh pr view --json title,body,commits | python3 scripts/session_links.py -` (from a checkout of this repository or the plugin root).
- **Migration for projects that already have a guard**: the template's workflow uses the same file name, the same triggers and the same warn-only behavior as the hand-written guard in those projects. Onboarding lets Copier replace the project's file; from then on it is a generated file under `core.no-local-edits`, and the project's own copy of the rule in `CLAUDE.md` is removed as a duplicate (onboarding step 6).
- **This repository** states the rule in `AGENTS.md` (it does not load the template's rules). Running the guard on its own pull requests needs a workflow file that agent tokens cannot push (ADR-0005), so the owner adds it.

## Consequences

- One more template workflow. Adding it on `copier update` needs a token that can write workflows, as for the CI caller.
- The rule overrides tool attribution instructions. Past commits keep their trailers: rewriting history is not worth it.
- Comments and reviews are covered by the rule but not by the guard, which reads only the title, description and commits.
- Each pull request where a link was saved, even once, costs the reviewer a manual cleanup in the web UI before merging. The generic footer link needs no cleanup.
- The guard trusts the footer URL by its exact text. If the platform ever puts a session or project id into its footer link, the link has a path and is flagged again.
- A hit fails the job but blocks nothing. Whether to make it a required check is decided from the records in point 4.
- Revisit when: the platforms stop adding links; the records show the override weakening; or a hit reaches a public repository despite the guard (then make the guard required).
