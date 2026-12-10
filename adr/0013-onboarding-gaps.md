# ADR-0013: Onboarding fits any default branch, Prettier and the registry handoff

- Status: Accepted
- Date: 2026-12-10
- Tier: n/a (template, CI caller and onboarding steps; rule files change only in formatting)
- Semver impact: minor (the `standards` workflow runs on more events; no rule is added or made stricter)

## Context

Onboarding an existing public repo showed three gaps:

1. The generated `standards` workflow ran on pushes to `main` only. A repo whose default branch has another name, and whose normal flow is direct pushes to it, never had those pushes checked. Only pull requests and the weekly run reached it.
2. The generated files were not Prettier-clean with Prettier's default settings: YAML comments with two spaces, unindented lists in `.copier-answers.yml`, a missing final newline in the manifest, and no blank line between a rule's id comment and its bullet. A repo that runs Prettier over everything had to add the generated files to `.prettierignore`, or Prettier would rewrite files that the check treats as local edits.
3. The registry entry for bboard was one step in the middle of the onboard skill's output. Onboarding happens once per repo, so the handoff was easy to miss, and the registry fell behind.

## Options

For the workflow trigger:

1. Write the default branch into the workflow from a Copier answer. Breaks silently when the branch is renamed.
2. Run on pushes to every branch, and skip the job unless the pushed branch is the default branch. A skipped job reports success under the same check name as the pull request run, so it can stand in for a failed one where the check is required.
3. Run on pushes to every branch. A push to a pull request's branch runs the check twice, once per event.

For Prettier:

1. Document an ignore list only.
2. Make the generated files Prettier-clean with default settings, and document the ignore list for projects whose Prettier settings differ.

For the registry handoff: leave it as a step, or make it the last thing onboarding prints, ready to paste, with a one-line ask.

## Criteria

Every direct push to the branch a project ships from is checked, whatever it is called; no result can hide a failure; generated files survive a project's formatter; the registry gets every onboarded repo.

## Decision

- **Trigger:** option 3, `push` on `branches: ["**"]` (branches only, so tag pushes do not run it), next to `pull_request` and the weekly schedule. The duplicate run costs seconds and needs no default-branch lookup. It also checks a branch pushed without a pull request, which is no harm.
- **Branches to skip:** a deploy or release branch that strips files the check needs (for example, a build that drops `CLAUDE.md`) would fail the check on every push to it. A Copier question, `skip_branches` (a YAML list, empty by default, asked only with GitHub CI), turns into `branches-ignore` in place of `branches: ["**"]` (GitHub allows only one of the two per event). It stays generated, so `copier update` keeps it, and it is explicit: the check never decides on its own to skip, which would hide a real misconfiguration such as a missing `CLAUDE.md` on a working branch. `/standards:onboard` asks about such branches. The list is also written to `.standards/manifest.yaml` (`skip_branches`), so `/standards:align`, the bboard rollup and any audit see which branches go unchecked, and the standards check fails when the list covers the default branch (read from the GitHub event in CI, else `origin/HEAD`).
- **Prettier:** option 2. The template writes YAML comments with one space, a final newline, a blank line after each rule id comment, and `.copier-answers.yml` as one JSON value per key, which is valid YAML that Prettier leaves alone (Copier reads it back as YAML). The selftest runs Prettier's `--check` with default settings on every rendered answer set; without Prettier on `PATH` it runs a pinned version through `npx`, which CI runners have. README "Onboarding a project" lists the generated files to add to `.prettierignore` where a project's Prettier settings are not the defaults.
- **Registry handoff:** `/standards:onboard` ends with the entry in a code block, every field filled (`onboarded` set to the day of onboarding and a confirmed `description`), and one line asking the user to give it to a bboard session. README "Onboarding a project" ends the same way for onboarding by hand.

This amends ADR-0011's list of runs that carry the release notice: pushes to any branch, not only `main`.

## Consequences

- Projects pick up all three with `copier update` to the next release. That update reformats the rule files and `.copier-answers.yml` once.
- **Risks of skipping**, stated where the option is asked (Copier help, README, `/standards:onboard`):
  - Nothing runs the check on direct pushes to a listed branch. A local edit to the rules, a dropped rules import, broken generated files or an expired waiver there goes unnoticed.
  - The other runs do not make up for it: a pull request is checked against its own branch, and the weekly scheduled run checks the default branch only.
  - The list is best effort, not enforced. Anyone who can push can add a branch to it with a `copier update`; the only guard is review of that pull request, and the check's refusal to accept the default branch.
  - It is safe only for branches whose content is built from a checked branch (deploy output, release builds), so every change there was checked before the build. A branch where people or agents commit by hand does not belong on the list.
- A pattern like `release/*` follows GitHub's branch filters; the check's default-branch test handles `*` and `**` and treats other characters literally.
- A pull request's checks list shows the `standards` check twice, once for `push` and once for `pull_request`.
- A rule file must stay Prettier-clean: the selftest fails if a template change breaks that. A new Prettier major can change its defaults; bump `PRETTIER_VERSION` in the selftest.
- The registry handoff is still the user's step: this repo never writes the registry (ADR-0003).
