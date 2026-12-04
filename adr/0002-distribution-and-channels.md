# ADR-0002: Rules travel as tool-neutral files; skills travel as a plugin on a stable channel

- Status: Accepted on merge
- Date: 2026-12-04
- Tier: n/a
- Semver impact: none

## Context

The first draft put the shared rules inside the Claude Code plugin and relied on `autoUpdate` from a marketplace that follows `main`. Checking the Claude Code documentation (December 2026) showed three problems:

1. Plugins carry skills, agents, hooks, MCP servers and similar components, not always-loaded rules.
2. Cloud sessions (mobile app, web, cloud scheduled tasks) running in Anthropic-hosted environments do not add marketplaces declared in a repository's `.claude/settings.json`, and plugins enabled only in user settings do not carry over. Committed repo files (`CLAUDE.md`, `.claude/rules/`, `.claude/skills/`) do. Server-managed settings (Team/Enterprise) also reach them.
3. `autoUpdate` refreshes a marketplace in the background. If it follows `main`, every merge reaches every machine at once, and the canary step is skipped. Each user can register only one marketplace per name, so a second "canary" marketplace with the same name is not possible on the same machine.

## Options

1. Rules in the plugin, marketplace on `main` (first draft).
2. Rules as files written by Copier; skills in the plugin; marketplace pinned to a `stable` branch moved only by releases; canary via `--plugin-dir`.
   - 2a. Rules in `.claude/rules/standards/` (Claude loads the folder automatically).
   - 2b. Rules in a tool-neutral `.standards/rules/`, loaded by Claude through an `@` import chain.
3. Everything as files, skills too (copied into `.claude/skills/`).

## Criteria

- Reaches local and cloud sessions.
- A merge to `main` does not ship.
- Rules stay plain Markdown, visible to people and other agents, so non-AI projects can use the same standards.

## Decision

Option 2.

- Option 2b. Source of truth for rules: `template/.standards/rules/*.md`. Copier writes them into each project's `.standards/rules/`, with a generated index `README.md` that has one `@<file>` import per selected tier. `copier update` moves them. The CI check fails if they were edited locally.
- Loading in Claude Code: the project's `CLAUDE.md` (or `AGENTS.md`) contains `@.standards/rules/README.md`. Claude Code documents `@` imports in `CLAUDE.md` and `AGENTS.md` (relative to the importing file, up to four hops), not in `.claude/rules/` files; symlinks into `.claude/rules/` are unreliable on Windows clones. The check fails when an AI-assisted project lacks the line.
- Loading elsewhere: `CONTRIBUTING.md` points people to the index; the manifest's `ai_assisted: false` skips the CLAUDE.md skeleton and the loader check.
- Skills: plugin `standards` in this repo's marketplace. Projects register the marketplace with `"ref": "stable"`. The release workflow fast-forwards `stable` to each tag.
- Canary: a session started with `claude --plugin-dir <standards checkout>` (the repo root is the plugin).
- CI: a composite action (`.github/actions/standards-check`) pinned by tag, so the scripts run at exactly the pinned version.

Option 3 stays available if skills must reach cloud sessions without a Team plan.

## Consequences

- Rules reach every surface that clones the repo, including cloud sessions, other agents and people.
- Shared rules cannot use Claude Code's path-scoped rules (`paths:` frontmatter works only in `.claude/rules/`). If a stack needs that, that one file can also be shipped into `.claude/rules/`.
- The import chain was not tested live when this ADR was written; the canary confirms it with `/context all`.
- Skills still do not reach cloud sessions; that needs server-managed settings or claude.ai skills (open decision in README).
- `copier update` produces normal diffs and PRs, so rule changes are reviewed per project.
- Each machine needs folder trust and `claude plugin install standards@suna --scope project` once per project; `/standards:onboard` prints the steps.
