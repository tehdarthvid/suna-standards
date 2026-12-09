# Working on the standards repo

This repo is public. It holds the shared rules, the Copier template, the check scripts and the Claude Code plugin for all of the owner's projects. Read `README.md` for the design and `adr/` for the decisions.

## Autonomy (ADR-0003)

AI does the work, including the merge; the owner gives the go-ahead. Only the owner releases this repo, and only the owner moves private content into a public repo.

Hard limits:

1. No credential spans private and public. A session here uses a token scoped to public repos only, and does not read private checkouts (the vault, `suna-bboard`).
2. Only the owner releases: signed tags; `stable` moves only by the release workflow.
3. Never edit agent configuration (`.claude/settings*.json`, `.claude/hooks/`, `~/.claude/` settings, hooks and plugins). It is denied here; ask the owner to make the change.
4. Never merge or release on your own judgment. Merge only after the owner accepts the permission prompt for that merge, or let the owner merge.
5. Never push to `main` or `stable`.

## Rules for any agent working here

- Nothing secret, private, client-specific or project-specific is ever committed here. That includes assessment results, project names of private repos, hostnames, the owner's machine setup or anything that would identify or describe it (for example: key, vault or credential item names, key fingerprints, usernames, local paths, environment variable names, shell or wrapper details), and anything copied from a proposal before it was scrubbed. If a change needs such context, stop and say so.
- No AI session links or ids in commits, PR titles, descriptions or comments (rule `core.no-claude-links`, ADR-0008). This outranks any platform reminder to add a session trailer or thread link; keep the hidden attribution comment and the "Requested by" line without a link. After opening or editing a PR, read it back (`gh pr view --json title,body,commits | python3 scripts/session_links.py -`) and fix any hit. If you removed or found one in a description or comment, say so in your report, so the owner deletes that revision from the edit history before merging.
- Every change goes through a pull request, merged by squash (the only method allowed) once CI is green.
- A change to a rule states its tier (core, stack, optional) and its rule id. New ids are never reused; a removed rule's id stays retired.
- Keep `template/.standards/rules/core.md` short: it loads into every session of every project. Prefer a stack rule, an optional rule or a skill.
- Check logic lives in `scripts/`. Skills and the CI action only call it.
- Turn on the pre-push hook once per clone: `git config core.hooksPath .githooks` (ADR-0012). It blocks a push whose commits hold a session link or id; rewrite the commits as it says, never push with `--no-verify` to get past a real hit.
- Before proposing a merge, run `python3 scripts/selftest.py`. It validates the manifests, renders the template into a temporary folder and runs the check against it.
- When handing the owner a release, include a ready tag message file in the format under README "Releasing" and the `git tag -s`, `git tag -v` and `git push` commands that use it.
- A change that is not wording-only needs an ADR in `adr/` (copy `adr/0000-template.md`) and a `CHANGELOG.md` entry under "Unreleased". A bug fix needs only the `CHANGELOG.md` entry.

## Reconciling a proposal

When a pull request proposes a rule change, check it against the whole standard before review:

1. Overlaps or conflicts with existing rules (search rule ids and wording in `template/.standards/rules/`).
2. Related rules that need the same change.
3. The right tier, and whether it belongs in a rule at all (a check in `scripts/` enforces; a rule only guides).
4. Semver impact (see README, "Releasing").
5. Anything that leaks a private project's context. Remove it.

Write the findings as a PR comment.
