# suna-standards

The single source of truth for practices shared across my personal projects (the `suna-` class): rules, CI checks, common repo files, and Claude Code skills. The rules and checks work for projects with or without an AI agent. Projects **pull** released versions from here; nothing is copied by hand.

**Rules** here are written practices for everyone who changes a project, people and AI agents alike. Claude Code loads them into every session automatically; people and other agents find them through `CONTRIBUTING.md` ([How the rules load](#how-the-rules-load)). **Checks** are scripts that detect breaks of some of the rules in CI, on every pull request, whoever wrote it. A check detects; it does not stop a change ([What is a hard control](#what-is-a-hard-control)).

> Status: version 0.7.2. See `CHANGELOG.md`.

## What onboarding gives a project

The main goal is one set of standards across all my projects, kept in step by releases instead of copying. What else a project gets depends on its setup. Each level below adds to the ones above it.

| Level                          | Adds                                                        | Main limit                                               |
| ------------------------------ | ----------------------------------------------------------- | -------------------------------------------------------- |
| **Every project**              | Shared rules and files, a pre-push hook, and a way upstream | Only the hook checks anything, where it is turned on     |
| **+ GitHub CI**                | Checks that detect drift and session links on GitHub        | Detects; blocks a merge only where a ruleset requires it |
| **+ Claude Code, any session** | Rules load into every session                               | Cloud sessions skip repo permission rules                |
| **+ local Claude Code**        | Deny rules on agent config, and skills                      | Deny rules do not cover Bash                             |

### Every project

For people, any agent and any host.

- **Shared rules** as plain files in `.standards/rules/`, at the same version everywhere, moved by a `copier update` pull request.
- **Shared repo files:** `SECURITY.md`, `CONTRIBUTING.md`, the PR template.
- **A pre-push hook** in `.githooks/`, the only check that runs on the machine doing the push, before anything is public. On each `git push`, by a person or an agent, it scans every commit being pushed, messages and added lines, and stops the push if one holds an AI session link or id. It catches what a look at the last commit misses: a link added in one commit and removed in the next still goes up, and GitHub keeps both. Copier turns it on in the clone where it runs; any other clone needs `git config core.hooksPath .githooks` once, a cloud session gets it only from its environment's setup script, and `--no-verify` skips it ([ADR-0012](adr/0012-pre-push-session-links.md)).
- **A way upstream:** a learning in one project becomes a proposal here, then a release for all.
- **Waivers:** a rule a project cannot follow is recorded with a reason and an expiry instead of being ignored.
- **A manifest** that describes the project (visibility, stacks, AI use).
- **Limit:** apart from the hook, nothing checks the rules at this level. People and agents follow them by choice, and nothing stops a change that breaks one.

### + GitHub CI

Two workflows run on GitHub's runners, never on your machine, so they also cover pushes from clones without the hook.

- **Drift check:** the `standards` workflow runs the `standards-check` action on every pull request, wherever it came from (a local session, a cloud session, a person), on every push to any branch except those the project lists in `skip_branches` (see [ONBOARDING.md](ONBOARDING.md), step 2), and weekly. So a repo that pushes straight to its default branch is checked too, whatever that branch is called ([ADR-0013](adr/0013-onboarding-gaps.md)). GitHub turns the weekly run off in a public repo after 60 days without activity.
- Local edits to shared files, a missing rules import and expired waivers fail it.
- **Session links guard:** the `no-session-links` workflow runs on each pull request when it is opened, edited or gets new commits, and scans its title, description and commit messages for AI session links and ids. It does not run on direct pushes, which only the hook covers. A hit fails the run, but it is not a required check ([Security](#security)).
- It warns, without failing, when a newer standards release exists than the one the project is pinned to, each time the check runs ([ADR-0011](adr/0011-release-notice.md)).
- **Limit:** the check detects; it does not stop anything. A failed check blocks a merge only where a ruleset makes it required, and an admin, including an agent token acting as the owner, can bypass that. A direct push is checked after it has landed.
- **Limit:** private repos on GitHub Free cannot use rulesets, so there a failing check never blocks the merge, and "pull requests only" is a habit.
- **Limit:** local-only repos have no CI. Run `/standards:align` instead.

### + Claude Code, any session

Local or cloud.

- The rules load into every session automatically, through the import line in `CLAUDE.md`.
- **Limit:** cloud sessions do not apply the repo's permission rules ([Where each piece reaches](#where-each-piece-reaches), note 5).
- Cloud sessions act on GitHub through the Claude GitHub App, whose installation decides what they can reach.

### + local Claude Code

- The repo's deny rules on agent configuration are enforced for the Edit and Write tools.
- With the plugin installed, skills: `/standards:align` explains drift and offers the update, `/standards:propose-standard` drafts a change upstream, `/standards:onboard` sets up a new project.
- **Limit:** deny rules do not cover Bash. They are guards, not walls (ADR-0003).
- **Limit:** skills do not reach cloud sessions yet ([Not built](#not-built)).
- **Limit:** instruction files in folders above the repo load into every session started beneath them, unreviewed ([Security](#security), ancestor instruction files).

Onboarding does not set up credentials. Scoped agent tokens and signing keys are set up per machine, outside any repo, so the safety they give comes from that setup, not from the standard.

## Onboarding a project

The steps live in one place, [ONBOARDING.md](ONBOARDING.md), written so an agent session can follow them on its own, with or without the plugin. To onboard a repo, tell a session there: "Read `https://raw.githubusercontent.com/tehdarthvid/suna-standards/vX.Y.Z/ONBOARDING.md` and onboard this repo." With the plugin, `/standards:onboard [vX.Y.Z]` runs the same steps.

Not every repo should be onboarded. [docs/adopting.md](docs/adopting.md) is the adopt mode: take the rules, or the rules and files, without CI, the plugin or a registry entry. It is for other people's projects and for early-stage ones.

The rest of this README is the detail: how a change travels, what lives where, and how releases work.

## The private half: bboard

This repo is one half of a pair. The other half is the private repo `suna-bboard` ("bboard"). It is not linked from here and is not publicly readable, so this section is its public description.

The split: anything safe to publish (the method) lives here. Anything that names or describes a specific project, client, machine or weakness lives in bboard.

| bboard holds                                      | Why not here                                |
| ------------------------------------------------- | ------------------------------------------- |
| **Project registry** ([format](docs/registry.md)) | It lists private and client projects        |
| **Proposals inbox**                               | Drafts carry private context until scrubbed |
| **Campaign rollups and sensitive records**        | A list of what is weak maps weak points     |
| **Initiative plans and ops notes**                | Steps outside any repo, and machine setup   |
| **Current status and decision log**               | Working state [1]                           |

1. The ADRs here decide the standard; bboard's log decides how it is run.

How the two relate:

- bboard consumes releases like any other project.
- Nothing moves from bboard to here except proposal text that the owner scrubbed and carried across.
- No credential reaches both ([ADR-0003](adr/0003-ai-autonomy-policy.md)).
- The only formal contract between them is the registry schema in `schemas/` ([docs/registry.md](docs/registry.md)).
- A scheduled `/standards:align` across all projects would run from bboard ([Not built](#not-built)).

```mermaid
flowchart LR
  subgraph pub["suna-standards (public)"]
    method["Rules, checks, template, plugin"]
    schema["Registry schema"]
  end
  subgraph priv["bboard (private)"]
    registry["Project registry"]
    inbox["Proposals inbox"]
    held["Rollups, sensitive records, plans, log"]
  end
  method -->|"releases, as for any project"| priv
  schema -.->|"defines the format of"| registry
  inbox -->|"scrubbed text, carried by the owner"| method
```

Any private repo with this layout can play the same role.

## How a change travels

Data flows one way (think Flux). A change enters on one of two paths ([ADR-0010](adr/0010-change-paths.md)):

- **Owner-decided:** I decide a change to the standard as a whole, outside the work on any one project. A session in this repo opens the PR from my instructions, and I review it.
- **A learning from a project:** the steps below. Anything drafted from, or still carrying, a specific project's context takes this path, and so does anything in doubt.

```mermaid
flowchart LR
  onboard["Onboard a project"] --> work["Work in the project"]
  work --> propose["Propose a change"]
  propose -->|"public project"| pr["Pull request here"]
  propose -->|"private project"| scrub["bboard inbox, scrubbed by the owner"]
  scrub --> pr
  owner["Owner decides a change to the standard"] --> pr
  pr --> land["Reconcile and merge"]
  land --> release["Owner releases a signed tag"]
  release --> cascade["copier update PRs and the stable plugin"]
  cascade --> work
```

1. **Draft in a project.** A learning usually surfaces while working on a specific project. That project's session drafts the change and its rationale with `/standards:propose-standard`.
   - Public project: the session shows me the scrubbed draft and opens the PR here directly after I confirm it. Its context is already public, so the PR exposes nothing new; the confirm step is there because a session can still bring in material from outside the project ([ADR-0010](adr/0010-change-paths.md)).
   - Private or client project: the draft goes to the private [bboard](#the-private-half-bboard) repo first (`proposals/inbox/`), is scrubbed of project context there, and only the clean version comes here. No agent session holds credentials on both sides (ADR-0003), so I carry the clean text across myself: I give it to a session in this repo, which opens the PR. This repo is public.
2. **Reconcile here.** A session in this repo checks the proposal against the rest of the standard (overlaps, conflicts, related rules that need the same change), tests it on the canary, then merges and tags a release.
3. **Roll out.** Every project, including the one that proposed it, picks up the release:
   - Rules and shared files: `copier update` (writes `.standards/rules/`, the rest of `.standards/`, the CI caller)
   - CI: the `standards-check` action, pinned to the same tag as the rules (the pin is written by `copier update`, so rules and checker always match)
   - Skills (`/onboard`, `/align`, `/propose-standard`): the Claude Code plugin from the **stable** channel (see [Channels](#channels))
4. **Never edit shared files locally.** Change them upstream, or record a waiver. The check fails on local edits to `.standards/rules/`.

The Obsidian vault is optional in this flow: it records the reasoning behind a change, not the change itself.

## What lives here

| Path                         | What                                                                                                                                                                      | Tool-agnostic?      |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------- |
| `adr/`                       | Decisions, one file each, numbered                                                                                                                                        | Yes                 |
| `CHANGELOG.md`, `VERSION`    | What changed in each release; the version is the tag                                                                                                                      | Yes                 |
| `template/.standards/rules/` | **The shared rules themselves**, one file per tier, plus a generated index (`README.md`). Copier writes them into every project                                           | Yes                 |
| `copier.yml`, `template/`    | Copier template: rules, `.standards/` skeleton, CI caller, pre-push hook, `SECURITY.md`, `CONTRIBUTING.md`, PR template, `CLAUDE.md` skeleton (AI-assisted projects only) | Yes                 |
| `scripts/`                   | The check logic. Skills, CI and the pre-push hook are thin wrappers that call it                                                                                          | Yes                 |
| `schemas/`, `docs/`          | Formats other repos depend on: the [bboard](#the-private-half-bboard) registry entry ([docs/registry.md](docs/registry.md))                                               | Yes                 |
| `.github/actions/`           | Composite actions that run `scripts/` at the pinned tag: `standards-check`, `no-session-links`                                                                            | GitHub-specific     |
| `.claude-plugin/`, `skills/` | Claude Code marketplace and plugin. The repo root is the plugin, so skills can call `scripts/` and read `template/` via `${CLAUDE_PLUGIN_ROOT}`                           | No (packaging only) |
| `ONBOARDING.md`              | The onboarding steps, written for an agent session to follow, with or without the plugin                                                                                  | Yes                 |
| `docs/adopting.md`           | The adopt mode: take the rules or files without onboarding                                                                                                                | Yes                 |
| `AGENTS.md`, `CLAUDE.md`     | How to work on **this** repo (not the shared rules)                                                                                                                       | Yes / No            |

Claude Code plugins cannot ship always-loaded rules (they carry skills, agents, hooks and MCP servers), so the rules travel through Copier as plain files. This is also what makes them reach cloud sessions; see [ADR-0002](adr/0002-distribution-and-channels.md).

### How the rules load

The rules live in a tool-neutral folder, `.standards/rules/`, so people and any tool can read them:

- **People and non-AI projects:** `CONTRIBUTING.md` points to `.standards/rules/README.md`, which lists the rule files that apply.
- **Claude Code:** the project's `CLAUDE.md` (or `AGENTS.md`) has the line `@.standards/rules/README.md`. That index imports each rule file (`@core.md`, `@stack-web.md`, ...), so Claude loads exactly the tiers the project selected. The check fails if an AI-assisted project lacks the line.
- **Other agents:** most read `AGENTS.md` but do not expand `@` imports; the index and `CONTRIBUTING.md` tell them where to look.

Trade-off: Claude Code's path-scoped rules (`paths:` frontmatter) only work in `.claude/rules/`, so shared rules cannot be scoped to file types. If a stack ever needs that, ship that one file into `.claude/rules/` as well.

### Skills (plugin)

| Skill                         | Runs in                                         | Does                                                                                                                                                      |
| ----------------------------- | ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `/standards:onboard`          | a project                                       | Runs `copier copy`, fills `.standards/manifest.yaml`, prints the registry entry to add to [bboard](#the-private-half-bboard) ([format](docs/registry.md)) |
| `/standards:propose-standard` | a project                                       | Drafts the change and an ADR stub, states the tier; opens the PR here or files it in [bboard](#the-private-half-bboard), by visibility                    |
| `/standards:align`            | a project or [bboard](#the-private-half-bboard) | Runs the check, explains drift, expired waivers and stale assessments, offers `copier update`                                                             |

More skills are planned; see [Not built](#not-built).

## Tiers

Every rule and every proposal states which tier it applies to.

- **Core:** every repo. Kept short, because it loads into every session.
- **Stack:** `web`, `self-hosted-infra`. Applies when a project's manifest lists that stack.
- **Optional:** opt-in per repo.

Each rule carries an id in an HTML comment (`<!-- id: core.no-secrets -->`). Claude Code strips block-level HTML comments before loading, so ids cost almost no context. Waivers name rules by id.

## Waivers

A project that cannot comply records it in `.standards/waivers.yaml`: rule id, reason, expiry date. The check reports a waived rule as waived rather than as drift, warns 30 days before expiry, and fails once expired.

## Campaigns

For questions like "where does every project stand on X?" (first example: post-quantum cryptography readiness). Most of this is not built yet ([Not built](#not-built)). Each campaign has:

- a **mode**: _discovery_ (learn the current state) or _migration_ (track adoption of a decided standard)
- a **sensitivity**: _normal_ or _sensitive_

| Where                 | Holds                                                                                                                    |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| This repo (public)    | The method: policy and tier, the deterministic check in CI, the `/assess` skill, the record template                     |
| Each project          | Results of **normal** campaigns, `.standards/assessments/<topic>.yaml`: applies? and why, status, plan, next review date |
| Bboard repo (private) | The rollup across all projects, and **every** record of **sensitive** campaigns                                          |

**Sensitive campaigns** (security posture: PQC, agent credentials) never write records into a project, because some projects are public. Records describe secrets; they never contain them.

**Never commit results here.** A list of what still uses quantum-vulnerable crypto, and when it moves, is a map of weak points.

PQC reference points: NIST IR 8547 (final, 27 Oct 2026) deprecates quantum-vulnerable public-key algorithms at every approved strength after 2030 and disallows them after 2035. Inventories use the CycloneDX CBOM format (CycloneDX 1.6+).

## Initiatives

Bigger cross-project changes run as an initiative: one ADR moving through five stages.

1. **Proposed:** ADR states the problem, the options and how they will be judged.
2. **Discovery:** a discovery campaign learns the current state across projects.
3. **Decided:** ADR accepted or rejected on that evidence. Rejected is a valid outcome and stays on record.
4. **Rollout:** release the standard; a migration campaign tracks each project (not started, migrated, waived).
5. **Checked:** campaign closed; the check covers the rule like any other.

Steps outside any repo (a secrets manager, scoped tokens) live in the initiative's plan in [bboard](#the-private-half-bboard).

## Channels

| Channel    | Marketplace ref                                     | Who                     | How                                                                 |
| ---------- | --------------------------------------------------- | ----------------------- | ------------------------------------------------------------------- |
| **stable** | `stable` branch, fast-forwarded to each release tag | every project           | `extraKnownMarketplaces` with `"ref": "stable"`, `autoUpdate: true` |
| **canary** | working tree of `main`                              | the canary session only | `claude --plugin-dir <standards checkout>`                          |

Why not a second marketplace for canary: Claude Code registers one marketplace per name per user, and every project runs on the same machines. A session-only `--plugin-dir` load is the canary instead. Merging to `main` therefore ships nothing; only a release moves `stable`.

Rules and CI need no channel: projects move only when a `copier update` PR is merged.

## Where each piece reaches

| Surface                                     | Rules   | Pre-push hook    | CI checks | Skills  | Agent-config deny rules |
| ------------------------------------------- | ------- | ---------------- | --------- | ------- | ----------------------- |
| **Local Claude Code**                       | Yes     | Yes [7]          | n/a       | Yes [1] | Partly [2]              |
| **Cloud sessions** (web, mobile, scheduled) | Yes [3] | Setup script [8] | n/a       | No [4]  | No [5]                  |
| **claude.ai project threads**               | Yes [3] | Setup script [8] | n/a       | No [4]  | n/a                     |
| **GitHub Actions**                          | n/a     | n/a              | Yes       | n/a     | n/a                     |
| **Local-only repos**                        | Yes     | Yes [7]          | No [6]    | Yes [1] | Partly [2]              |

1. After folder trust, `claude plugin marketplace add tehdarthvid/suna-standards@stable` (once per machine; it writes to user settings) and `claude plugin install standards@suna --scope project`.
2. Enforced for the Edit and Write tools, not for Bash.
3. Read from the committed files in `.standards/rules/`.
4. Repo settings and hooks do not reach them. Server-managed settings (Team/Enterprise, Owner role) or skills enabled on claude.ai would; see [Not built](#not-built).
5. Tested 2026-12-07. Server-managed settings would reach them. Until then, PR review is the only guard there, and the CI check detects after the fact.
6. No remote CI. Run `/standards:align` locally, or from a desktop scheduled task.
7. Where turned on: Copier turns it on in the clone it runs in, any other clone needs `git config core.hooksPath .githooks` once. It runs on every push from that clone, by a person or an agent.
8. Git takes no hook settings from a clone, so a fresh cloud clone runs the hook only if the environment's setup script runs `git config core.hooksPath .githooks` in the clone. The Default environment has no setup script, so pick an environment that has one when starting the session, or in the project's settings for project threads; nothing warns you otherwise. To check, run `git config core.hooksPath` in the session: it prints `.githooks` when the hook is on ([ADR-0012](adr/0012-pre-push-session-links.md), Notes).

## Naming

Repos for a class of projects share a prefix: `suna-` for personal projects (`suna-standards` and its private counterpart `suna-bboard`, see [bboard](#the-private-half-bboard)). Another class with its own ownership or confidentiality boundary (e.g. client work) gets its own prefix and its own pair; a mere difference in tech stays a tier. See [ADR-0004](adr/0004-repo-naming.md).

## The repos

| Repo                    | Visibility | Role                                                                                         |
| ----------------------- | ---------- | -------------------------------------------------------------------------------------------- |
| `suna-standards`        | Public     | This repo: rules, method, checks, templates, plugin (marketplace `suna`, plugin `standards`) |
| `suna-bboard`           | Private    | The private half; see [bboard](#the-private-half-bboard)                                     |
| Obsidian vault          | Private    | Thinking and reasoning; also a consumer and the first canary                                 |
| Projects                | Mixed      | Consumers. Each describes itself in `.standards/manifest.yaml`                               |
| `~/.claude/` (dotfiles) | Private    | Personal defaults on each machine. Does **not** reach cloud sessions                         |

Local-only repos (no GitHub remote) are onboarded and checked from local sessions; cloud sessions cannot reach them. Back them up to a private remote that does **not** run on the infrastructure they manage.

## Security

- **AI autonomy ([ADR-0003](adr/0003-ai-autonomy-policy.md)):** AI does the work, including the merge; I give the go-ahead for each merge and release. Only I release this repo, and only I move private content into a public repo. Agent sessions use fine-grained tokens scoped to either public or private repos, never both. AI never changes agent configuration (`.claude/settings*`, hooks, `~/.claude/`) without approval for that change; in `suna-` repos it is denied in local sessions, and cloud sessions do not apply that denial ([Where each piece reaches](#where-each-piece-reaches), note 5). Each repo's own rules may add restrictions on top ([How changes land, per repo](#how-changes-land-per-repo)).
- `main` and `stable` are protected; every change goes through a PR that I review, including my own proposals. Only the release workflow moves `stable`: it checks the tag's signature against my signing key, then pushes with a deploy key, the only bypass on the `stable` ruleset ([ADR-0005](adr/0005-release-gate.md)). An agent token acts as me and gets my admin bypass, so rulesets alone cannot keep it out.
- A release review covers the full diff since the last tag, with `.github/`, `scripts/` and plugin code read line by line.
- The standards check warns when an AI-assisted project's `.claude/settings.json` lacks the template's rules on agent config ([ADR-0007](adr/0007-agent-config-check.md)). It runs in CI, so it also sees pull requests from cloud sessions, where those rules do not apply.
- No AI session links or ids in commits, pull requests or comments (`core.no-claude-links`, [ADR-0008](adr/0008-no-ai-session-links.md)). [ADR-0012](adr/0012-pre-push-session-links.md) lays out every check on it, what each covers and when. Only the pre-push hook ([Every project](#every-project)) acts before anything is public. The `no-session-links` guard workflow ([+ GitHub CI](#-github-ci)) only detects, and is not a required check, because a link enters the code host's edit history the moment the description is saved. My step before merging: open the "edited" history of the description and of any comment an agent reports a link in, and delete each revision that holds one ("Delete revision from history"). GitHub has no API for this and fine-grained tokens cannot read the edit history, so no agent can do or verify it.
- Plugins update automatically and their hooks run code on my machines, so whatever reaches `stable` is trusted code. The plugin ships no hooks. The template's git hook and its Copier task run code from the release a project is pinned to, moved only by a reviewed `copier update`.
- **Ancestor instruction files (best effort, not enforced).** Claude Code loads every `CLAUDE.md` and `CLAUDE.local.md` in the folder a session starts in and in each folder above it (all but the filesystem root), plus `~/.claude/CLAUDE.md`; where neither is on that path, it reads every `AGENTS.md` on the same path instead ([Claude Code docs, "How CLAUDE.md files load"](https://code.claude.com/docs/en/memory#how-claude-md-files-load)). The folder trust prompt does not gate them: the docs' list of what waits for trust ([What runs before you trust a folder](https://code.claude.com/docs/en/permissions#what-runs-before-you-trust-a-folder)) does not include instruction files. So one stray file above the repos (in the home folder, or the folder that holds the clones) steers every project beneath it, outside any repo and any review. It can also hide a project's rules: by default Claude Code skips `AGENTS.md` when a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` exists in the start folder or above it, so a project that imports the rules from `AGENTS.md` alone loses them silently. Loading from above is also a feature: a project may lay out its rules to cascade from a parent folder, such as a monorepo root or a folder of related repos. The standard changes nothing about how these files load. My practice, for my own machines: no instruction file above the folder that holds the repos other than the deliberate `~/.claude/CLAUDE.md`, unless a project is laid out to cascade on purpose; to check, run `/memory` in a session started in a repo and look for files outside it. Nothing checks this; [Not built](#not-built) lists the options.
- Third-party actions are pinned by commit SHA; Dependabot keeps them current here. 2FA and fine-grained tokens on the account.
- Nothing secret, private, client or project-specific is committed here.

### What is a hard control

Only two controls are hard: no agent session can get past them by skipping an instruction or a check.

1. **The token boundary.** A session holds a token scoped to public or private repos, never both, so a private-side token cannot push here. GitHub enforces a token's scope; issuing each token for one side only is my practice ([ADR-0003](adr/0003-ai-autonomy-policy.md)).
2. **The signed release.** Nothing reaches projects without a tag signed with my key; the release workflow checks it and alone moves `stable` ([ADR-0005](adr/0005-release-gate.md)).

Everything else detects or guides, and a session can get past it:

- **Detects:** the CI checks, including the session links guard. They report after a change is pushed or posted, and block a merge only where a ruleset requires them, which my admin bypass, and so an agent token, can skip.
- **Guards:** deny rules on agent config (not for Bash, not in cloud sessions) and the pre-push hook (only where turned on; `--no-verify` skips it).
- **Instructions:** the scrub, my confirm step before a public proposal, the routing by `propose_via`, and waiting for my go-ahead before a merge.

[ADR-0010](adr/0010-change-paths.md) has the full table for changes into this repo.

### How changes land, per repo

ADR-0003 is the floor; this table lists what each kind of repo adds on top.

| Repo             | Merge                          | Protection                                | Release                        | Agent config (local sessions)          |
| ---------------- | ------------------------------ | ----------------------------------------- | ------------------------------ | -------------------------------------- |
| `suna-standards` | AI, after my approval [1]      | Ruleset: PR only, CI green, no force push | Only me [2]                    | Denied                                 |
| bboard           | AI, after my go-ahead          | Habit [3]                                 | n/a                            | Denied                                 |
| Client repos     | Me, by default [4]             | Client's rules                            | Client's rules                 | Ask per change by default              |
| Everything else  | Per repo, plus my go-ahead [5] | Rulesets where GitHub allows              | Per repo, plus my go-ahead [5] | Denied in `suna-` repos, otherwise ask |

1. After I accept the `ask` permission prompt for that merge, or I merge. Squash only.
2. Signed tag; `stable` moves only by the release workflow.
3. Private repos on GitHub Free cannot use rulesets ([+ GitHub CI](#-github-ci)).
4. The client's rules come first.
5. The repo's own rules, in its `AGENTS.md` or `CLAUDE.md`.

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

## Not built

Planned or undecided, and in no release yet. A skill is built the second time it is needed, not before.

- **Skills in cloud sessions.** Open decision: (a) Team plan server-managed settings that register this marketplace and force-enable the plugin, (b) upload the skills to claude.ai, (c) accept local-only skills. Decide together with the Claude plan.
- **A scheduled `/standards:align` across all projects,** run from [bboard](#the-private-half-bboard). Scheduled jobs need the agent credentials from the initiative below. Until then, the release notice in CI is the interim drift signal ([ADR-0011](adr/0011-release-notice.md)).
- **The agent-credentials initiative.** No [initiative](#initiatives) has run yet.
- **[Campaigns](#campaigns).** None has run; the first is to be PQC readiness. Built so far: the template's `.standards/assessments/` folder and the check's warning on overdue reviews. Not built: the `/assess <topic>` skill and the per-campaign deterministic check.
- **A check for ancestor instruction files** ([Security](#security)). Undecided; options, none built: (a) a step in `/standards:align` or the standards check that lists `CLAUDE.md`, `CLAUDE.local.md`, `.claude/CLAUDE.md` and `AGENTS.md` files above the repo root and warns (useful only in local runs, since a CI clone has nothing above it); (b) a user-level `InstructionsLoaded` hook, which Claude Code fires for each instruction file it loads, that flags any file from outside the repo and `~/.claude/`; (c) `claudeMdExcludes` in user settings for known paths, which blocks only files already known. (b) and (c) are agent configuration the owner sets by hand, and (b) would be the first hook this standard asks for, so it needs an ADR. Any option that cuts off or changes loading from above breaks a project whose rules cascade on purpose, so it would have to warn rather than block, or let a project name the parent files it expects, and onboarding would have to tell the owner before it applies.
- **`/reconcile`,** a skill for this repo. Until then AGENTS.md, "Reconciling a proposal", holds the steps.

## Getting started (rollout order)

1. Commit this repo; protect `main` and `stable`; accept ADR-0001, ADR-0002 and ADR-0004.
2. ~~Decide ADR-0003 (AI autonomy) before anything updates automatically.~~ Done: accepted 2026-12-05.
3. Create a private repo with the layout described in [The private half: bboard](#the-private-half-bboard).
4. Onboard the canary (the vault repo) from `main` (`--vcs-ref main`). In a Claude Code session there, run `/context all` and confirm `.standards/rules/README.md` and each rule file appear under Memory files (verified on the canary, 2026-12-05). Fix what breaks, then tag v0.1.0.
5. Onboard the remaining projects, one session each (local sessions for local-only repos).
6. Migrate the first standard: shared CLAUDE.md rules into `template/.standards/rules/core.md`.
7. Start the agent-credentials initiative, then schedule `/align` (scheduled jobs need those credentials).
8. Run the first campaign: PQC readiness.
