# ADR-0007: Check the rules on agent config in CI

- Status: Accepted
- Date: 2026-12-07
- Tier: core (AI-assisted projects)
- Semver impact: minor (new check, warn only); a later major release makes it fail

## Context

The template writes `.claude/settings.json` into every AI-assisted project, with `deny` rules (`ask` for client projects) on editing agent configuration: `.claude/settings*.json`, `.claude/hooks/` and `~/.claude/` settings, hooks and plugins. ADR-0003 relies on them for its hard limit 3.

A test on 2026-12-07 showed that these rules hold only in local sessions. Locally, they blocked the Edit and Write tools. In a cloud session, the Edit and Write tools and Bash all changed `.claude/settings.json` and `.claude/hooks/` despite the rules (recorded in ADR-0003). A cloud session could therefore remove the rules in a pull request, and the next local session would run without them.

Nothing checks the file today. The standards check covers the shared rules, the loader line, waivers and assessments, but not `.claude/settings.json`.

## Options

1. **Document the gap only.** No cost. Leaves PR review as the only thing between a cloud session and the file.
2. **CODEOWNERS on `.claude/` with required code-owner review.** With one human, agents act as the owner, and GitHub does not let an author approve their own pull request. Needs rulesets, which private repositories only get on GitHub Pro.
3. **A hook (PreToolUse) or the sandbox.** Local only, so it does not reach cloud sessions, which is where the gap is. The plugin ships no hooks by policy.
4. **Chosen: a check in `scripts/standards_check.py` that the template's rules are still in `.claude/settings.json`.** Runs in CI on every pull request, wherever it came from, and in `/standards:align`.

For severity: (a) fail at once, a major release; (b) warn first, fail in a later major release.

## Criteria

- Covers pull requests from cloud sessions.
- Works on GitHub Free, for private repositories too.
- Does not break projects on their next `copier update` without notice.

## Decision

Option 4, warn first (b).

- New check `agent-config`, for projects with `ai_assisted` not set to `false`. It reads the expected rules from the template's `settings.json.jinja` at the checker's version, so they cannot drift apart. The key is `ask` for client projects and `deny` otherwise.
- It warns when `.claude/settings.json` is missing, is not valid JSON, or lacks any of the expected rules. Rules a project adds are fine.
- A later major release turns the warnings into errors, after the onboarded projects pass.

## Consequences

- A pull request that drops a rule on agent config shows a warning in CI and in `/standards:align`, so the owner sees it before merging. Until the check fails, a warning does not block anything; review is still the guard.
- On a private repository on GitHub Free, even a failing check does not block a merge (no rulesets). The check makes the change visible; it does not stop it.
- Not covered: rules that a project adds to `allow`, hooks a project adds, and `.claude/settings.local.json`, which is not committed. Flagging every pull request that touches agent config needs the pull request's diff, which the check does not read today.
- When the template's rules change, the check follows automatically at the same version.
