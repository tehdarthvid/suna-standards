# Changelog

All notable changes are listed here. Versions follow semver as defined in `README.md` ("Releasing").

## Unreleased

## 0.7.2 (2026-12-17)

Docs and bug fixes. Nothing new can fail a project's CI. The one change in generated files is the session links fix below: projects get it in the pre-push hook with `copier update` to this release.

### Added

- `docs/adopting.md`, "Adopt without onboarding": an adopt mode next to onboarding, for other people's projects and for early-stage ones. It comes in two depths, the rules only or the rules and files (a pinned version and the pre-push hook), with no CI, plugin or registry entry. Written for an agent session, with the prompt to start one, ground rules, what to know when these are not your standards (MIT license, prefer a fork), and how to move on to onboarding.
- README, docs only: Security names the risk of instruction files above the repos. Claude Code loads every `CLAUDE.md`, `CLAUDE.local.md` and `AGENTS.md` in the start folder and the folders above it, whatever the folder trust prompt says, so a stray file there steers every project beneath it unreviewed, and can make Claude skip a project's `AGENTS.md`. The practice (none above the repos but `~/.claude/CLAUDE.md`, unless a project cascades its rules on purpose; checked with `/memory`) is best effort and not enforced. "Not built" lists the check options and why any of them must not break a project whose rules cascade.

### Fixed

- `ONBOARDING.md` step 6 and `/standards:onboard`: when a project had only an `AGENTS.md`, the `CLAUDE.md` that Copier adds made Claude Code skip it, so the project's own rules silently stopped loading. The step now adds `@AGENTS.md` to the new file, and tells the owner when it also hides an `AGENTS.md` above the repo or in a nested project, since a project may cascade its rules on purpose. Projects already onboarded this way: check that `CLAUDE.md` has the line.
- `ONBOARDING.md` and `/standards:onboard`, gaps found while onboarding a project:
  - A file the project already has, such as a pull request template, makes Copier stop with "Interactive session required" in a session without a terminal. The step now says to use `--overwrite` on a committed tree and merge the project's content back.
  - `.claude/settings.json` is settled in full, permission rules and plugin settings together, before Copier runs. Once the deny rules are in place they block adding the plugin settings in the same session. If the owner declines the rules, `--exclude` keeps Copier from writing them anyway.
  - The branch name follows the repo's own convention where it has one; `standards/onboard` is the default.
  - The owner pushes the onboarding branch when the session's token lacks the Workflows permission, because the branch adds workflow files.
- `ONBOARDING.md` step 5, `/standards:onboard` and README "Where each piece reaches", note 8: cloud sessions run the pre-push hook only in an environment whose setup script turns it on. The Default environment has no setup script, so the hook silently does not run there. The note says how to check.
- `ONBOARDING.md` step 9, `/standards:onboard` and README "Where each piece reaches": the plugin install steps now start with `claude plugin marketplace add tehdarthvid/suna-standards@stable`, which registers the `suna` marketplace in user settings once per machine. Without it, `claude plugin install standards@suna --scope project` fails on a machine that never added the marketplace.

- The session links guard (rule `core.no-claude-links`, used by the `no-session-links` CI action and the pre-push hook) missed ids under 16 characters after the prefix, such as an id cut short in a pull request description. It now also matches a run of 6 to 15 id characters that mixes a digit and a capital letter, as real ids do. Words after a prefix (`session_id`, `session_token`, `chan_name`) stay unmatched because they are lowercase. ADR-0008's pattern note and ADR-0012's test marker note say so. Projects get the fix in the hook with `copier update` to the next release; the CI action uses it from that release on.

## 0.7.1 (2026-12-12)

Docs only. Nothing in the template, the rules, the checks or the CI action changed, so projects need no `copier update` for this release. Their `standards` workflow will show the newer-release notice until they move to it; moving is optional.

### Added

- `ONBOARDING.md`: the onboarding steps, written as instructions an agent session follows on its own, without the plugin, so a local, cloud or remote session can onboard a repo from one line: "Read `<raw URL of ONBOARDING.md at a release tag>` and onboard this repo." It takes the steps of `/standards:onboard` as they are: assess the repo and ask only project-specific choices, Copier with the answers, approval for the agent config rules, the pre-push hook, the standards check, a pull request under `core.no-claude-links`, and the registry entry handed to bboard last. README "Onboarding a project" now points to it as the one home for the steps.

### Changed

- README, wording only: CI checks are described as detecting, not enforcing. A new Security subsection, "What is a hard control", names the only two hard controls (the token boundary and the signed release) and sorts the rest into detects, guards and instructions. ADR-0010's table now lists owner review before merge as best effort, since an agent token has the owner's admin bypass.
- README: each fact has one home, and other sections point to it (when the check runs, the cloud permission-rules gap, rulesets on private GitHub Free repos, the session links layers). Planned and undecided items (skills in cloud sessions, the scheduled `/standards:align`, the agent-credentials initiative, campaigns, `/reconcile`) are gathered in one "Not built" section.

## 0.7.0 (2026-12-11)

### Changed

- The generated `standards` workflow runs on pushes to every branch, not only `main`, next to pull requests and the weekly run (ADR-0013). A repo whose default branch has another name, or that pushes straight to it, gets those pushes checked. Tag pushes do not run it. A push to a pull request's branch runs the check once per event; no skipped job stands in for a failed one. The release notice fires on these runs too (ADR-0011, amended). A new Copier question, `skip_branches` (empty by default), lists deploy or release branches that strip files the check needs; the workflow then uses `branches-ignore` for them. The list is also kept in the manifest, where audits see it, and a new standards check `skip-branches` fails when it covers the default branch. Nothing checks direct pushes to a listed branch, so list only branches built from a checked branch; ADR-0013 sets out the risks. `/standards:onboard` asks about such branches and explains the risk.
- Generated files are Prettier-clean with Prettier's default settings (ADR-0013): one space before YAML comments, a final newline in the manifest, a blank line after each rule id comment, and `.copier-answers.yml` written as one JSON value per key, which is valid YAML. The selftest runs `prettier --check` on every rendered answer set, through `npx` at a pinned version when Prettier is not installed. README "Onboarding a project" lists what to add to `.prettierignore` where a project's Prettier settings differ.
- Onboarding ends with the registry handoff (ADR-0013): `/standards:onboard` prints the bboard registry entry last, every field filled with `onboarded` set to that day, ready to paste, and one line asking to give it to a bboard session. A new README section, "Onboarding a project", gives the steps by hand and ends the same way.

Projects pick these up with `copier update` to the next release; that update reformats the rule files and `.copier-answers.yml` once.

### Fixed

- The pre-push hook's shell wrapper finds Python on Windows too. It tries `python3`, `python` and `py -3` in that order and uses the first that runs and is Python 3, so the app store's `python3` alias, which is on `PATH` but only says how to install Python, and a Python 2 are skipped. If none works, it still skips the check with a warning and lets the push through.
- The Copier task that turns the hook on now runs `pre_push.py --install` with the Python that runs Copier, and without a shell, in place of a shell line that needed `python3`. So it works on Windows too, and `--install` never fails a copy or update, also when git cannot run.
- The pre-push hook no longer shows the matched text, as ADR-0012 requires. It printed each blocked commit's subject line, so a link or id in the subject showed on screen. It now names a hit by the commit's short SHA and where it is (`commit message` or the file's path), and a file whose own path holds a link or id is not named. The selftest checks both.

Projects pick these up with `copier update` to the next release.

## 0.6.0 (2026-12-09)

### Added

- Pre-push git hook for `core.no-claude-links` (ADR-0012): `scripts/pre_push.py` scans every commit a push would send, the message and the lines it adds, with the `no-session-links` guard's own patterns, and stops the push on a hit. A new branch is scanned from where it left the pushed history, and a later commit that removes a link does not let the earlier one through. It names the commit, the kind of hit and where, never the matched text, and gives the rewrite (`git reset --soft`, commit again). It skips generated rule files. The template ships it in `.githooks/`, and a Copier task turns it on (`core.hooksPath`) where `copier copy` or `copier update` runs, leaving an existing `core.hooksPath` or existing hooks alone. Soft: other clones, including cloud sessions, need `git config core.hooksPath .githooks` once, and `--no-verify` skips it. This repo uses it too.
- ADR-0012 lays out every check on session links (rule, hook, read-back, CI guard, owner cleanup): what each covers, when it acts and what it does. ADR-0010's controls table gains the hook.

### Changed

- `core.no-local-edits` lists `.githooks/` as generated.
- `/standards:onboard`: `copier copy --trust` now runs the task that turns the hook on; the skill passes on its note when it leaves existing hooks alone.

## 0.5.0 (2026-12-09)

### Added

- Release notice in the `standards-check` action: `scripts/release_notice.py` reads the project's pinned version (`_commit` in `.copier-answers.yml`) and the public repo's release tags with `git ls-remote`, no token. If a newer release exists, it posts a warning annotation and a job summary line ("suna-standards vX is available; this repo is on vY"). It never fails the job: no network, a pin that is not a release, or any other problem is a soft skip (ADR-0011). It is the interim drift signal until a scheduled `/standards:align` runs. Best effort: it fires only when a project's `standards` workflow runs (pull requests, pushes to `main`, the weekly scheduled run), and a project gets it only after one `copier update` to this release or later.

## 0.4.0 (2026-12-09)

### Changed

- `core.no-claude-links` and its `no-session-links` guard allow the bare generic `https://claude.ai/code` footer link, with no further path, query or fragment. The cloud GitHub API appends it on every pull request write, so agents cannot remove it and every cloud pull request failed the guard. It names no session. Any other `claude.ai` URL, and session, project and thread ids, still count (ADR-0008, amended). Projects pick this up with `copier update` to this release, which moves the guard's pin.

## 0.3.0 (2026-12-09)

### Added

- Registry entry format: a required `description` field, one line on what the project is (ADR-0009). `/standards:onboard` drafts it from the repo's GitHub description or README and asks the owner to confirm it; for client work it describes the project under the alias only. The bboard repo writes the registry and backfills existing entries before moving its schema pin to this release.
- ADR-0010 and README "How a change travels": two paths into this repo. An owner-decided change to the standard as a whole comes here directly as a pull request; a learning from a project goes through `/standards:propose-standard`, via the bboard inbox for private and client projects. Anything carrying a project's context, or in doubt, takes the second path. The ADR records why public projects may propose directly (their context is already public; their pull requests are not assumed clean), the gaps in that route, and which controls are enforced and which are best effort; the README Security section sums it up.
- Core rule `core.no-claude-links`: no AI chat, session or project links and no session, project or thread ids in commits, pull requests or comments, outranking platform reminders that ask for them, with a read-back step after every pull request (ADR-0008). A footer's generic `claude.ai/code` link counts. An agent that removes or finds such a link in a description or comment says so in its report, and the reviewer deletes the revision that holds it from the edit history before merging, by hand, as no API can.
- Warn-only guard for that rule: `scripts/session_links.py`, the `no-session-links` action, and a template workflow `.github/workflows/no-session-links.yml` for projects with GitHub CI, pinned like the CI caller. It scans the pull request's title, description and commit messages, never files, and flags any `claude.ai` link. It is not a required check: the link is in the edit history once the description is saved, so blocking the merge cannot stop the leak. Projects that already have a guard of that name get it replaced on onboarding.
- Standards check `agent-config`: warns when an AI-assisted project's `.claude/settings.json` is missing or lacks the template's rules on agent config, so a pull request that drops them, including one from a cloud session, where the rules do not apply, shows up in CI and `/standards:align` (ADR-0007). Warn only; a later major release makes it fail.

### Changed

- `/standards:propose-standard`: for a public project, the skill shows the owner the scrubbed pull request text and opens the pull request only after the owner confirms it (ADR-0010). It is an instruction, not an enforced control.
- `core.no-local-edits` lists the new guard workflow as generated.
- README: a new "What onboarding gives a project" section sums up what every onboarded project gets and what CI, Claude Code and local sessions add, with each level's limits. It corrects the claim that agent-config deny rules hold everywhere: cloud sessions do not apply them (tested 2026-12-07, recorded in ADR-0003). The template's `CONTRIBUTING.md` points to the new section.
- README: tables split into short verdict cells with numbered notes; a new section, "The private half: bboard", describes the private counterpart repo; two Mermaid diagrams show the repo split and how a change travels. Wording fixes: the scheduled `/align` is planned, not running, and the README no longer describes any machine setup.
- README Releasing: tag from a message file and read `git tag -v` output; signing setup; token renewal check. ADR-0005 records that the release environment has no admin bypass.

## 0.2.1 (2026-12-06)

### Fixed

- The template's `.standards/manifest.yaml` linked the registry entry format on `main`, so a project's manifest could point at a format its pinned version does not describe. The link now follows the release tag the project was rendered from, like the CI caller, and falls back to `main` for an untagged commit. `selftest.py` checks both cases.

## 0.2.0 (2026-12-06)

### Added

- `schemas/registry.schema.json` and `docs/registry.md`: the bboard registry entry format as a JSON Schema, with field descriptions and an example (ADR-0006, accepted 2026-12-06). `selftest.py` checks its allowed values against `copier.yml` and the example against the schema.

### Changed

- This repo's release workflow checks that the tag is signed by the owner (allowed signer in the `release` environment) before moving `stable`, and pushes `stable` with a deploy key, the only bypass on the `stable` ruleset (ADR-0005, accepted 2026-12-06). A ruleset bypass for GitHub Actions is not possible on a personal-account repository, and the admin bypass also lets an agent token through.

### Fixed

- `/standards:propose-standard` routed on `propose_via: suna-bboard`, but the template and the check write `bboard`, so proposals from private and client projects did not go to the bboard inbox. The skill now routes on `bboard` and treats a missing or unknown value as `bboard`. `selftest.py` checks that the skill has a route for each value the template writes.
- `/standards:propose-standard` and the README said the bboard session sends a scrubbed proposal upstream, which its private-only token cannot do (ADR-0003). They now say the owner carries the clean text to a session in this repo, which opens the PR.
- The registry entry format was defined only in the `onboard` skill, so a project onboarded without the plugin could not tell what entry to write. The `onboard` and `align` skills, the README and the template's `.standards/manifest.yaml` comment now point to the schema and its doc.
- `selftest.py` failed on a machine with `tag.gpgsign` set: tagging the temporary template clone tried to sign. It now turns tag signing off for that clone, as it already did for commits.

## 0.1.0 (2026-12-06)

First release. Changed and Removed list what differs from `main` as the canary saw it before the release.

### Added

- ADR-0001 (standards repo), ADR-0002 (distribution and channels; tool-neutral rules), ADR-0003 (AI autonomy policy, accepted 2026-12-05), ADR-0004 (repo naming: `suna-` prefix).
- Copier template: core rules, stack rules (`web`, `self-hosted-infra`), optional `conventional-commits`, generated rules index, `.standards/` skeleton, CI caller, `SECURITY.md`, `CONTRIBUTING.md`, PR template, `CLAUDE.md` skeleton (AI-assisted projects).
- `scripts/standards_check.py`: manifest, local edits to shared rules, rules loader import, version drift, waivers, assessment review dates.
- `standards-check` composite action.
- Claude Code marketplace `suna` with plugin `standards`, skills `onboard`, `align`, `propose-standard`.
- Rule `core.ai-autonomy` (core): AI merges or releases only after the owner's go-ahead, never changes agent configuration without approval for that change, never moves private content into a public repo. It takes the place of `core.ai-merge-policy`, an id that was proposed in ADR-0003 but never released, so no released id is retired.
- Template: `.claude/settings.json` for AI-assisted projects, guarding agent configuration (`deny` for personal projects, `ask` for client projects). Kept by Copier once it exists.
- Template `CLAUDE.md`: a "How changes land here" section with a default (PR, squash, CI green; client repos: the owner merges; local-only: branch merged locally) that each project adjusts.
- This repo: `.claude/settings.json` denies edits to agent configuration and asks before `gh pr merge`, `gh api` and `git push`.

### Changed

- ADR-0003 (AI autonomy policy) accepted: AI does the work including the merge, the owner gives the go-ahead; only the owner releases `suna-standards` and moves private content into a public repo.
- `core.pr-only`: direct commits to the default branch are allowed where the project's own rules make them its normal flow (per ADR-0003).
- `/standards:onboard` asks before writing or changing `.claude/settings.json`, including in auto mode.

### Removed

- `ai_merge` from the manifest template (per-repo trust levels were rejected in ADR-0003).

### Fixed

- CI caller: a project rendered from an untagged commit (or `vX.Y.Z-N-g<sha>`) pinned the check to an invalid ref such as `@ved47353`. A release tag `vX.Y.Z` now pins to itself; anything else pins to `@main`. No default version.
- `/standards:onboard`: does not write `.claude/settings.json` when onboarding from a ref that is not a release tag (canary runs use `--plugin-dir`).
- `selftest.py`: tests uncommitted changes to tracked files, and checks the CI pin for a release tag, an untagged commit and a commit after a tag.
- `selftest.py`: new files in the working tree (added with `git add -N`) were dropped from the template clone, so they were never rendered. The clone now applies the diff with `--index`.
- Template: `.claude/settings.json` no longer lists `Write(...)` rules. Claude Code warns at startup that they never match (`Edit(...)` rules already cover the Write tool), once per rule, in every generated project, for both the `deny` and `ask` variants. Projects generated from `main` before this release keep their copy (Copier keeps the file once it exists); they can delete the five `Write(...)` lines by hand.
- This repo: `.claude/settings.json` no longer lists `Write(...)` deny rules, for the same reason (Claude Code warns they never match; the `Edit(...)` rules already cover the Write tool).
