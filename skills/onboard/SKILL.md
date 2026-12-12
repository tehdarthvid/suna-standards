---
name: onboard
description: Onboard the current project onto the shared standards (Copier template, manifest, CI check, registry entry). Use only when the user asks to onboard or set up the shared standards.
disable-model-invocation: true
argument-hint: "[release tag, e.g. v0.7.1]"
---

# Onboard this project onto the shared standards

The standards repo is `tehdarthvid/suna-standards`. This plugin's files are at `${CLAUDE_PLUGIN_ROOT}`.

## Agent configuration needs the user's approval

`.claude/settings.json` is agent configuration (ADR-0003). Never write or change it without the user's explicit approval for that change in this session, even in auto mode: show the exact JSON you will add and wait for a yes. This applies to the template's permission rules (step 4) and to the plugin settings (step 8). If the user declines, skip that change and tell them what was skipped.

## Steps

1. **Check the starting point.** Confirm the working directory is a git repo with a clean tree. If `.copier-answers.yml` already exists, stop: the project is onboarded; offer `/standards:align` instead.
2. **Decide the answers with the user**, briefly, using what the repo shows:
   - `project_name`: short name. For client work, use the alias from the bboard registry, never the client's name.
   - `visibility`: public, private or local-only (check `git remote -v` and, for GitHub, whether the repo is public).
   - `confidentiality`: personal or client.
   - `stacks`: `web`, `self-hosted-infra`, or none.
   - `optional_rules`: e.g. `conventional-commits`.
   - `ai_assisted`: true if the project is worked on with Claude Code or another agent.
   - `skip_branches` (GitHub CI only): ask whether the repo has deploy or release branches that strip files the check needs, such as `CLAUDE.md` (look at `git branch -r` and any deploy workflow). The `standards` workflow runs on pushes to every branch, so such a branch fails the check on each push. List those branches (patterns like `release/*` work); default `[]`. Before adding one, tell the user the risk: nothing checks direct pushes to it, so drift there goes unnoticed. Only branches whose content is built from a checked branch belong on the list. Never list the default branch (`gh repo view --json defaultBranchRef`): the check fails if the list covers it.
3. **Check Copier**: `copier --version` (needs 9.4+). If missing: `pipx install copier` or `uv tool install copier`.
4. **Copy the template** on a new branch `standards/onboard`:
   `copier copy --trust --vcs-ref <tag> gh:tehdarthvid/suna-standards .` with the answers as `--data` flags (a list as JSON, e.g. `--data 'skip_branches=["gh-pages"]'`). Use the tag given in $ARGUMENTS, otherwise the latest release tag (`git ls-remote --tags https://github.com/tehdarthvid/suna-standards`).
   `--trust` is needed because the template uses Jinja in file names and runs one task: it turns on the session-link pre-push hook in `.githooks/` (`git config core.hooksPath .githooks`). If the repo already sets `core.hooksPath` or has its own hooks in `.git/hooks/`, the task leaves them alone and prints how to chain the hook; pass that on to the user. Every other clone of the project, including cloud sessions, needs `git config core.hooksPath .githooks` once (ADR-0012).
   If the project already has its own `.github/workflows/no-session-links.yml` (an earlier hand-written guard for the same rule), let Copier replace it: the template's file has the same name, triggers and warn-only behaviour, and from then on it is generated (`core.no-local-edits`). Mention the replacement in the onboarding PR.
   For an AI-assisted project, the template writes `.claude/settings.json` with permission rules that guard agent configuration (`deny` for personal projects, `ask` for client projects). Before running Copier, show the user those rules and ask for approval. If `.claude/settings.json` already exists, Copier keeps it; then, with approval, merge the template's rules into it.
5. **Wire up loading.** Copier writes `CLAUDE.md` (and `CONTRIBUTING.md`) only if they do not exist yet. For an AI-assisted project that already has a `CLAUDE.md`, `.claude/CLAUDE.md` or `AGENTS.md`, add the line `@.standards/rules/README.md` on its own line near the top of the file Claude reads (not inside backticks). For an existing `CONTRIBUTING.md`, add a sentence pointing to `.standards/rules/README.md`.
6. **Reconcile existing instructions.** If the project's `CLAUDE.md` or `AGENTS.md` repeats a rule now in `.standards/rules/`, list the duplicates and offer to remove them from the project file. Never move project-specific rules into the shared folder.
7. **Run the check**: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/standards_check.py" .` (install PyYAML if needed). Fix what it reports, or record waivers with the user.
8. **Plugin settings.** Only for AI-assisted projects, and only when step 4 used a release tag (`vX.Y.Z`). If it used any other ref (a branch, a commit, `vX.Y.Z-N-g<sha>`), skip this step and do not write `.claude/settings.json`: that is a canary run with `--plugin-dir`, and `stable` may not exist yet. Otherwise, after the user approves, add to `.claude/settings.json` (merge, do not overwrite):
   ```json
   {
     "extraKnownMarketplaces": {
       "suna": {
         "source": {
           "source": "github",
           "repo": "tehdarthvid/suna-standards",
           "ref": "stable"
         },
         "autoUpdate": true
       }
     },
     "enabledPlugins": { "standards@suna": true }
   }
   ```
   Tell the user that on each machine they must trust the folder once and run these two commands, and that cloud sessions do not pick this up (see the standards README, "Where each piece reaches"). The first registers the `suna` marketplace in their user settings, so it is needed once per machine, not once per project; without it, the install fails.
   ```sh
   claude plugin marketplace add tehdarthvid/suna-standards@stable
   claude plugin install standards@suna --scope project
   ```
9. **Prettier.** If the project uses Prettier (a `.prettierrc*`, a `prettier` key in `package.json`, or a `prettier` dependency), run its check on the generated files. They are clean with Prettier's default settings; if the project's settings differ and the check complains, add the generated files to `.prettierignore` (the list is in `${CLAUDE_PLUGIN_ROOT}/ONBOARDING.md`, step 7) instead of formatting them: a formatted rule file counts as a local edit.
10. **Commit and open a PR** (or, for a local-only repo, leave the branch for review).
11. **Draft the registry description** now, before the handoff: one line from the repo's GitHub description (`gh repo view --json description`) or its README. Ask the user to confirm or edit it. For a client project, describe it under the alias only: never the client's name or anything that identifies the client.
12. **End with the registry handoff.** This is always the last thing you print, after the PR link and anything else, even when an earlier step was skipped or still waits on the user: onboarding happens once per repo, so a handoff buried mid-reply gets forgotten. Print:
    - The entry, in one `yaml` code block, ready to paste under `registry.yaml`'s list. The format is `${CLAUDE_PLUGIN_ROOT}/schemas/registry.schema.json`, explained with an example in `${CLAUDE_PLUGIN_ROOT}/docs/registry.md`: read them and fill every field from the manifest and this session, with `description` as confirmed and `onboarded` set to today (`YYYY-MM-DD`). Leave no placeholder; if a value is unknown, ask for it first.
    - Then this one line: "Please give this entry to a bboard session to add to `registry.yaml`."

    This project never writes the registry: the bboard repo does, from its own session. Do not open the bboard repo from this session.
