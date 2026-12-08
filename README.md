# suna-standards

The single source of truth for practices shared across my personal projects (the `suna-` class): rules, CI checks, common repo files, and Claude Code skills. The rules and checks work for projects with or without an AI agent. Projects **pull** released versions from here; nothing is copied by hand.

> Status: version 0.2.1. See `CHANGELOG.md`.

## What onboarding gives a project

The main goal is one set of standards across all my projects, kept in step by releases instead of copying. What else a project gets depends on its setup. Each level below adds to the ones above it.

| Level | What it adds | Limits |
|---|---|---|
| **Every onboarded project** (people, any agent, any host) | The shared rules as plain files in `.standards/rules/`, at the same version everywhere, moved by a `copier update` pull request. Shared repo files (`SECURITY.md`, `CONTRIBUTING.md`, PR template). A way back upstream: a learning in one project becomes a proposal here, then a release for all. Waivers: a rule a project cannot follow is recorded with a reason and an expiry instead of being ignored. A manifest that describes the project (visibility, stacks, AI use). Campaigns (planned): one question, such as post-quantum readiness, answered for every project | Guidance only: nothing stops a change that breaks a rule |
| **+ GitHub CI** | **Enforcement.** The `standards-check` action runs on every pull request, wherever it came from (a local session, a cloud session, a person). Local edits to shared files, a missing rules import and expired waivers fail it | On a private repo on GitHub Free, a failing check does not block the merge (rulesets need GitHub Pro). Local-only repos have no CI: run `/standards:align` instead |
| **+ Claude Code, any session** (local or cloud) | The rules load into every session automatically, through the import line in `CLAUDE.md` | Cloud sessions do not apply the repo's permission rules (tested 2026-12-07), so there PR review and CI are the only guard. They act on GitHub through the Claude GitHub App, whose installation decides what they can reach |
| **+ local Claude Code** | The repo's deny rules on agent configuration are enforced for the Edit and Write tools. With the plugin installed, skills: `/standards:align` explains drift and offers the update, `/standards:propose-standard` drafts a change upstream, `/standards:onboard` sets up a new project | Deny rules do not cover Bash; they are guards, not walls (ADR-0003). Skills do not reach cloud sessions yet (open decision in [Where each piece reaches](#where-each-piece-reaches)) |

Onboarding does not set up credentials. Scoped agent tokens and signing keys are set up per machine, outside any repo, so the safety they give comes from that setup, not from the standard.

The rest of this README is the detail: how a change travels, what lives where, and how releases work.

## How a change travels

Data flows one way (think Flux):

1. **Draft in a project.** A learning usually surfaces while working on a specific project. That project's session drafts the change and its rationale with `/standards:propose-standard`.
   - Public project: the PR opens here directly.
   - Private or client project: the draft goes to the private `suna-bboard` repo first (`proposals/inbox/`), is scrubbed of project context there, and only the clean version comes here. No agent session holds credentials on both sides (ADR-0003), so I carry the clean text across myself: I give it to a session in this repo, which opens the PR. This repo is public.
2. **Reconcile here.** A session in this repo checks the proposal against the rest of the standard (overlaps, conflicts, related rules that need the same change), tests it on the canary, then merges and tags a release.
3. **Roll out.** Every project, including the one that proposed it, picks up the release:
   - Rules and shared files: `copier update` (writes `.standards/rules/`, the rest of `.standards/`, the CI caller)
   - CI: the `standards-check` action, pinned to the same tag as the rules (the pin is written by `copier update`, so rules and checker always match)
   - Skills (`/onboard`, `/align`, `/propose-standard`): the Claude Code plugin from the **stable** channel (see [Channels](#channels))
4. **Never edit shared files locally.** Change them upstream, or record a waiver. CI fails on local edits to `.standards/rules/`.

The Obsidian vault is optional in this flow: it records the reasoning behind a change, not the change itself.

## What lives here

| Path | What | Tool-agnostic? |
|---|---|---|
| `adr/` | Decisions, one file each, numbered | Yes |
| `CHANGELOG.md`, `VERSION` | What changed in each release; the version is the tag | Yes |
| `template/.standards/rules/` | **The shared rules themselves**, one file per tier, plus a generated index (`README.md`). Copier writes them into every project | Yes |
| `copier.yml`, `template/` | Copier template: rules, `.standards/` skeleton, CI caller, `SECURITY.md`, `CONTRIBUTING.md`, PR template, `CLAUDE.md` skeleton (AI-assisted projects only) | Yes |
| `scripts/` | The check logic. Skills and CI are thin wrappers that call it | Yes |
| `schemas/`, `docs/` | Formats other repos depend on: the bboard registry entry ([docs/registry.md](docs/registry.md)) | Yes |
| `.github/actions/` | Composite actions that run `scripts/` at the pinned tag: `standards-check`, `no-session-links` | GitHub-specific |
| `.claude-plugin/`, `skills/` | Claude Code marketplace and plugin. The repo root is the plugin, so skills can call `scripts/` and read `template/` via `${CLAUDE_PLUGIN_ROOT}` | No (packaging only) |
| `AGENTS.md`, `CLAUDE.md` | How to work on **this** repo (not the shared rules) | Yes / No |

Claude Code plugins cannot ship always-loaded rules (they carry skills, agents, hooks and MCP servers), so the rules travel through Copier as plain files. This is also what makes them reach cloud sessions; see [ADR-0002](adr/0002-distribution-and-channels.md).

### How the rules load

The rules live in a tool-neutral folder, `.standards/rules/`, so people and any tool can read them:

- **People and non-AI projects:** `CONTRIBUTING.md` points to `.standards/rules/README.md`, which lists the rule files that apply.
- **Claude Code:** the project's `CLAUDE.md` (or `AGENTS.md`) has the line `@.standards/rules/README.md`. That index imports each rule file (`@core.md`, `@stack-web.md`, ...), so Claude loads exactly the tiers the project selected. The check fails if an AI-assisted project lacks the line.
- **Other agents:** most read `AGENTS.md` but do not expand `@` imports; the index and `CONTRIBUTING.md` tell them where to look.

Trade-off: Claude Code's path-scoped rules (`paths:` frontmatter) only work in `.claude/rules/`, so shared rules cannot be scoped to file types. If a stack ever needs that, ship that one file into `.claude/rules/` as well.

### Skills (plugin)

| Skill | Runs in | Does |
|---|---|---|
| `/standards:onboard` | a project | Runs `copier copy`, fills `.standards/manifest.yaml`, prints the registry entry to add to `suna-bboard` ([format](docs/registry.md)) |
| `/standards:propose-standard` | a project | Drafts the change and an ADR stub, states the tier; opens the PR here or files it in `suna-bboard`, by visibility |
| `/standards:align` | a project or `suna-bboard` | Runs the check, explains drift, expired waivers and stale assessments, offers `copier update` |

Planned, built when needed the second time: `/reconcile` (this repo), `/assess <topic>` (campaigns).

## Tiers

Every rule and every proposal states which tier it applies to.

- **Core:** every repo. Kept short, because it loads into every session.
- **Stack:** `web`, `self-hosted-infra`. Applies when a project's manifest lists that stack.
- **Optional:** opt-in per repo.

Each rule carries an id in an HTML comment (`<!-- id: core.no-secrets -->`). Claude Code strips block-level HTML comments before loading, so ids cost almost no context. Waivers name rules by id.

## Waivers

A project that cannot comply records it in `.standards/waivers.yaml`: rule id, reason, expiry date. The check reports a waived rule as waived rather than as drift, warns 30 days before expiry, and fails once expired.

## Campaigns

For questions like "where does every project stand on X?" (first example: post-quantum cryptography readiness). Each campaign has:

- a **mode**: *discovery* (learn the current state) or *migration* (track adoption of a decided standard)
- a **sensitivity**: *normal* or *sensitive*

| Where | Holds |
|---|---|
| This repo (public) | The method: policy and tier, the deterministic check in CI, the `/assess` skill, the record template |
| Each project | Results of **normal** campaigns, `.standards/assessments/<topic>.yaml`: applies? and why, status, plan, next review date |
| Bboard repo (private) | The rollup across all projects, and **every** record of **sensitive** campaigns |

**Sensitive campaigns** (security posture: PQC, agent credentials) never write records into a project, because some projects are public. Records describe secrets; they never contain them.

**Never commit results here.** A list of what still uses quantum-vulnerable crypto, and when it moves, is a map of weak points.

PQC reference points: NIST IR 8547 (final, 27 Oct 2026) deprecates quantum-vulnerable public-key algorithms at every approved strength after 2030 and disallows them after 2035. Inventories use the CycloneDX CBOM format (CycloneDX 1.6+).

## Initiatives

Bigger cross-project changes run as an initiative: one ADR moving through five stages.

1. **Proposed:** ADR states the problem, the options and how they will be judged.
2. **Discovery:** a discovery campaign learns the current state across projects.
3. **Decided:** ADR accepted or rejected on that evidence. Rejected is a valid outcome and stays on record.
4. **Rollout:** release the standard; a migration campaign tracks each project (not started, migrated, waived).
5. **Enforced:** campaign closed; the check enforces the rule like any other.

Steps outside any repo (a secrets manager, scoped tokens) live in the initiative's plan in `suna-bboard`.

## Channels

| Channel | Marketplace ref | Who | How |
|---|---|---|---|
| **stable** | `stable` branch, fast-forwarded to each release tag | every project | `extraKnownMarketplaces` with `"ref": "stable"`, `autoUpdate: true` |
| **canary** | working tree of `main` | the canary session only | `claude --plugin-dir <standards checkout>` |

Why not a second marketplace for canary: Claude Code registers one marketplace per name per user, and every project runs on the same machines. A session-only `--plugin-dir` load is the canary instead. Merging to `main` therefore ships nothing; only a release moves `stable`.

Rules and CI need no channel: projects move only when a `copier update` PR is merged.

## Where each piece reaches

| Surface | Rules (`.standards/rules/`) | CI check | Skills (plugin) | Deny rules on agent config |
|---|---|---|---|---|
| Local Claude Code (Windows + WSL) | Yes | n/a | Yes, after folder trust and `claude plugin install standards@suna --scope project` | Yes, for the Edit and Write tools; not for Bash |
| Cloud sessions (iPhone, web, cloud scheduled tasks) | Yes (committed files) | n/a | **No** from repo settings. Needs server-managed settings (Team/Enterprise, Owner role) or skills enabled on claude.ai | **No** (tested 2026-12-07). Server-managed settings would reach them |
| Project threads in claude.ai | Yes | n/a | Not from repo hooks/settings; see open decision below | n/a |
| GitHub Actions | n/a | Yes | n/a | n/a |
| Local-only repos | Yes | No remote CI: run `/standards:align` locally or a desktop scheduled task | Yes | Yes, as for local Claude Code |

**Open decision:** how skills reach cloud sessions. Options: (a) Team plan server-managed settings that register this marketplace and force-enable the plugin, (b) upload the skills to claude.ai, (c) accept local-only skills. Decide together with the Claude plan.

## Naming

Repos for a class of projects share a prefix: `suna-` for personal projects (`suna-standards`, `suna-bboard`). Another class with its own ownership or confidentiality boundary (e.g. client work) gets its own prefix and its own pair; a mere difference in tech stays a tier. See [ADR-0004](adr/0004-repo-naming.md).

## The repos

| Repo | Visibility | Role |
|---|---|---|
| `suna-standards` | Public | This repo: rules, method, checks, templates, plugin (marketplace `suna`, plugin `standards`) |
| `suna-bboard` | Private | `registry.yaml` ([format](docs/registry.md)), `proposals/` (scrub gate), `rollup/`, sensitive campaign records, initiative plans, private skills; the scheduled `/align` runs here |
| Obsidian vault | Private | Thinking and reasoning; also a consumer and the first canary |
| Projects | Mixed | Consumers. Each describes itself in `.standards/manifest.yaml` |
| `~/.claude/` (dotfiles) | Private | Personal defaults on each machine. Does **not** reach cloud sessions |

Local-only repos (no GitHub remote) are onboarded and checked from local sessions; cloud sessions cannot reach them. Back them up to a private remote that does **not** run on the infrastructure they manage.

## Security

- **AI autonomy ([ADR-0003](adr/0003-ai-autonomy-policy.md)):** AI does the work, including the merge; I give the go-ahead for each merge and release. Only I release this repo, and only I move private content into a public repo. Agent sessions use fine-grained tokens scoped to either public or private repos, never both; AI never changes agent configuration (`.claude/settings*`, hooks, `~/.claude/`) without approval for that change, and in `suna-` repos it is denied in local sessions. Cloud sessions do not apply the repo's permission rules (tested 2026-12-07), so there PR review and CI are the only guard. Each repo's own rules may add restrictions on top (see the table below).
- `main` and `stable` are protected; every change goes through a PR that I review, including my own proposals. Only the release workflow moves `stable`: it checks the tag's signature against my signing key, then pushes with a deploy key, the only bypass on the `stable` ruleset ([ADR-0005](adr/0005-release-gate.md)). An agent token acts as me and gets my admin bypass, so rulesets alone cannot keep it out.
- A release review covers the full diff since the last tag, with `.github/`, `scripts/` and plugin code read line by line.
- Gotcha: GitHub rulesets on **private** repos need GitHub Pro (or Team/Enterprise). On GitHub Free, `suna-bboard` cannot protect `main`; PR-only is then a habit, not an enforced rule.
- The standards check warns when an AI-assisted project's `.claude/settings.json` lacks the template's rules on agent config ([ADR-0007](adr/0007-agent-config-check.md)). It runs in CI, so it also sees pull requests from cloud sessions, where those rules do not apply.
- No AI session links or ids in commits, pull requests or comments (`core.no-claude-links`, [ADR-0008](adr/0008-no-ai-session-links.md)). Projects with GitHub CI get a guard workflow, `no-session-links`, that scans each pull request's title, description and commit messages, never files. It warns and is not a required check: the code host keeps a pull request's edit history, so failing the merge comes too late to undo exposure; the read-back step and review do the fixing.
- Plugins update automatically and their hooks run code on my machines, so whatever reaches `stable` is trusted code. The plugin ships no hooks.
- Third-party actions are pinned by commit SHA; Dependabot keeps them current here. 2FA and fine-grained tokens on the account.
- Nothing secret, private, client or project-specific is committed here.

### How changes land, per repo

ADR-0003 is the floor; this table lists what each kind of repo adds on top.

| Repo | Merge | Protection | Release | Agent config (local sessions) |
|---|---|---|---|---|
| `suna-standards` | AI after I accept the `ask` prompt, or I merge. Squash only | Ruleset: PR only, CI green, no force push | Only me, signed tag; `stable` moves only by the release workflow | Denied |
| `suna-bboard` | AI after my go-ahead in chat | Habit (private repo on GitHub Free) | n/a | Denied |
| Client repos | Client's rules first; by default I merge | Client's rules | Client's rules | Ask per change by default |
| Everything else | The repo's own rules (its AGENTS.md or CLAUDE.md) plus my go-ahead | Rulesets where GitHub allows | The repo's own rules plus my go-ahead | Denied in `suna-` repos, otherwise ask per change |

## Releasing

1. Update `VERSION`, `.claude-plugin/plugin.json` and `CHANGELOG.md` in one PR. CI checks the two versions match.
2. Merge, then tag the release commit from a message file and push it:
   `git tag -s vX.Y.Z -F <message file> <commit>`, then `git tag -v vX.Y.Z`, then `git push origin vX.Y.Z`.
   The tag is signed with an SSH key that is registered on GitHub as a signing key and asks the owner to approve each use; an agent can reach the key but must not be able to use it unnoticed.
   `git tag -v` exits 0 even when the signer is not in the allowed-signers file: read its output for `Good "git" signature for <principal>`. The release workflow verifies with `ssh-keygen -Y verify` for that reason.
3. The `release` workflow (environment `release`) checks the tag's signature, `VERSION` and that it is on `main`, then fast-forwards `stable` with the release deploy key.

**Tag message.** First line the tag name (`vX.Y.Z`), a blank line, then `Added` / `Changed` / `Fixed` sections (only those used) with short bullets wrapped at about 72 columns, condensed from the CHANGELOG entry, ADR numbers in parentheses. Writing it to a file and using `-F` works in any shell. Read a past tag's message with `git cat-file -p vX.Y.Z`.

If the signing key changes, update the `release` environment's `RELEASE_ALLOWED_SIGNERS` (`release <public key>`) before the next release; otherwise the workflow refuses the tag.

Semver for rules: **major** = a rule removed, or made stricter in a way that can fail CI; **minor** = a new rule or skill; **patch** = wording that changes no behaviour.

### Signing setup

SSH signing needs git 2.34 or later, and `ssh-keygen` from OpenSSH 8.8 or later (8.7's is broken for this, per git's 2.34 release notes). Global git config:

- `gpg.format ssh`
- `user.signingkey`: path to the public key. git 2.35+ also accepts the key itself with a `key::` prefix; git 2.34 accepts only a path or a bare `ssh-…` key.
- `tag.gpgSign true`
- `gpg.ssh.allowedSignersFile`: a file with `<principal> <public key>`, so local `git tag -v` can verify. This is separate from the workflow's allowed signer, whose principal is `release`.

If the key agent is only reachable from another operating system's `ssh-keygen`, point `gpg.ssh.program` at a small wrapper: send `ssh-keygen -Y sign` to that `ssh-keygen`, translating file paths, and run everything else (verify, find-principals) with the local one. Verifying through the other system's `ssh-keygen` can fail.

### Token renewal check

When agent tokens are renewed, confirm they still lack Administration, Workflows, Secrets, Variables and Environments (ADR-0005). Test write access with `git push --dry-run` to a branch that does not exist: a token that must not write gets HTTP 403 and nothing is sent. Do not use the REST API's repository `permissions` for this: they show the account's role (an owner's token reports `admin: true`), not what the token is allowed to do.

## Getting started (rollout order)

1. Commit this repo; protect `main` and `stable`; accept ADR-0001, ADR-0002 and ADR-0004.
2. ~~Decide ADR-0003 (AI autonomy) before anything updates automatically.~~ Done: accepted 2026-12-05.
3. Create the private `suna-bboard` repo from its skeleton.
4. Onboard the canary (the vault repo) from `main` (`--vcs-ref main`). In a Claude Code session there, run `/context all` and confirm `.standards/rules/README.md` and each rule file appear under Memory files (verified on the canary, 2026-12-05). Fix what breaks, then tag v0.1.0.
5. Onboard the remaining projects, one session each (local sessions for local-only repos).
6. Migrate the first standard: shared CLAUDE.md rules into `template/.standards/rules/core.md`.
7. Start the agent-credentials initiative, then schedule `/align` (scheduled jobs need those credentials).
8. Run the first campaign: PQC readiness.
