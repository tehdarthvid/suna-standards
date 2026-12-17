# Onboarding a project

Instructions for an AI agent session to onboard the repository it is working in onto the shared standards. They need no plugin, so they work in a local session, a cloud session or a remote session alike. People can follow them by hand too.

The owner starts it with one line, for example: "Read `https://raw.githubusercontent.com/tehdarthvid/suna-standards/vX.Y.Z/ONBOARDING.md` and onboard this repo." The tag in that URL is the release to onboard to; call it `<tag>` below. If the URL names a branch instead of a tag, ask the owner which release tag to use (the latest is the highest `v*` tag from `git ls-remote --tags https://github.com/tehdarthvid/suna-standards`).

With the plugin installed, `/standards:onboard [<tag>]` runs the same steps.

## Ground rules

- **Agent configuration needs the owner's approval.** `.claude/settings.json` is agent configuration ([ADR-0003](adr/0003-ai-autonomy-policy.md)). Never write or change it without the owner's explicit approval for that change in this session, even in auto mode: show the exact JSON and wait for a yes. If the owner declines, skip that change and say what was skipped.
- **Ask only what the repo cannot tell you.** Assess the repo first, as you would for any task, and propose each answer from what you find. Ask the owner only the project-specific choices you cannot settle from the repo, in one message.
- **Nothing private goes into the standards repo.** This session does not open or write the private bboard repo; step 10 hands its part to the owner.

## Steps

1. **Check the starting point.** The working directory is a git repo with a clean tree. If `.copier-answers.yml` exists, the project is already onboarded: stop and offer an update instead (`copier update`, or `/standards:align` with the plugin).
2. **Assess the repo and settle the answers.** These are the Copier questions:
   - `project_name`: short name. For client work, the alias from the bboard registry, never the client's name (ask the owner for it).
   - `visibility`: `public`, `private` or `local-only` (`git remote -v`; for GitHub, `gh repo view --json visibility`).
   - `confidentiality`: `personal` or `client`.
   - `stacks`: `web`, `self-hosted-infra`, or none.
   - `optional_rules`: for example `conventional-commits`.
   - `ai_assisted`: true if the project is worked on with Claude Code or another agent.
   - `github_ci`: true unless the repo is local-only.
   - `skip_branches` (GitHub CI only): deploy or release branches that strip files the check needs, such as `CLAUDE.md` (look at `git branch -r` and any deploy workflow). The `standards` workflow runs on pushes to every branch, so such a branch fails the check on each push. Default `[]`; patterns like `release/*` work. Before adding one, tell the owner the risk: nothing checks direct pushes to a listed branch, so a local edit to the rules, a dropped rules import or broken generated files there go unnoticed. List only branches whose content is built from a checked branch, never the default branch (`gh repo view --json defaultBranchRef`): the check fails if the list covers it ([ADR-0013](adr/0013-onboarding-gaps.md)).
3. **Check Copier.** `copier --version` needs 9.4 or later. If it is missing: `pipx install copier` or `uv tool install copier`.
4. **Agent config (AI-assisted projects).** Create the branch first: `standards/onboard`, or the same idea in the repo's own branch naming where it has one (for example `chore/standards-onboard` in a repo that uses `chore/`). Then settle `.claude/settings.json` in full, before Copier runs. Once the rules below are in place they block further edits to that file in the same session, so nothing can be added to it later. It holds two parts:

   - The template's permission rules that guard agent configuration: `deny` for personal projects, `ask` for client projects (from `template/{% if ai_assisted %}.claude{% endif %}/settings.json.jinja` at `<tag>`).
   - The plugin settings, only if `<tag>` is a release tag (`vX.Y.Z`):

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

   Show the owner the complete file, merged into the existing one if there is one, and ask for approval once. With approval, write it; Copier keeps a `.claude/settings.json` that already exists. If a rule already in force blocks the write, do not work around it (for example through the shell): give the owner the JSON to save. Without approval for the permission rules, add `--exclude .claude/settings.json` in step 5, because Copier otherwise writes the file with them, and tell the owner the check will warn about the missing rules ([ADR-0007](adr/0007-agent-config-check.md)).

5. **Copy the template** onto that branch:

   ```sh
   copier copy --trust --vcs-ref <tag> gh:tehdarthvid/suna-standards . --data project_name=... --data visibility=...
   ```

   Pass every answer as a `--data` flag; a list as JSON, for example `--data 'skip_branches=["gh-pages"]'`. `--trust` is needed because the template uses Jinja in file names and runs one task: it turns on the pre-push hook in `.githooks/` that stops commits holding an AI session link or id (`git config core.hooksPath .githooks`, [ADR-0012](adr/0012-pre-push-session-links.md)). If the repo already sets `core.hooksPath` or has its own hooks in `.git/hooks/`, the task leaves them alone and prints how to chain the hook: pass that on to the owner. Every other clone needs `git config core.hooksPath .githooks` once. Cloud sessions need an environment whose setup script runs that command: the Default environment has no setup script, so a session started in it pushes without the hook and nothing says so. Tell the owner to pick such an environment for this project (README, "Where each piece reaches", note 8).

   If the project already has a file the template also writes, such as `.github/pull_request_template.md` or `SECURITY.md`, Copier asks about each one, and in a session without a terminal it stops halfway with "Interactive session required". Check for such files first. If there are any, confirm the tree is committed and add `--overwrite`; it does not touch `CLAUDE.md`, `CONTRIBUTING.md`, `.claude/settings.json` or `.standards/waivers.yaml`, which Copier always keeps. Then go through `git diff` and merge the project's own content back into each overwritten file by hand, keeping the template's lines next to it.

   If the project already has its own `.github/workflows/no-session-links.yml`, let Copier replace it: the template's file has the same name, triggers and warn-only behaviour, and from then on it is generated. Mention the replacement in the pull request.

6. **Wire up loading.** Copier writes `CLAUDE.md` and `CONTRIBUTING.md` only if they do not exist yet. If the project already has a `CLAUDE.md`, `.claude/CLAUDE.md` or `AGENTS.md`, add the line `@.standards/rules/README.md` on its own line near the top of the file Claude reads (not inside backticks). If the project had an `AGENTS.md` and no `CLAUDE.md` or `.claude/CLAUDE.md`, Copier has now written a `CLAUDE.md`, and by default Claude Code reads `AGENTS.md` only where no `CLAUDE.md` is in the start folder or above it. So add the line `@AGENTS.md` to the new `CLAUDE.md`, which already imports the shared rules, and leave `AGENTS.md` as it is; otherwise the project's own rules silently stop loading. The new file has the same effect on an `AGENTS.md` in a folder above this repo, and on one in a project nested in it when a session starts there. If there are any, tell the owner, who may rely on them on purpose, and leave those files alone. If it already has a `CONTRIBUTING.md`, add a sentence pointing to `.standards/rules/README.md`. If the project's own instructions repeat a rule now in `.standards/rules/`, list the duplicates and offer to remove them from the project file. Never move project-specific rules into the shared folder.
7. **Prettier.** If the project uses Prettier (a `.prettierrc*`, a `prettier` key in `package.json`, or a `prettier` dependency), run its check on the generated files. They are clean with Prettier's default settings. If the project's settings differ and the check complains, add the generated files to `.prettierignore` instead of formatting them, because the check treats a formatted rule file as a local edit:

   ```
   .standards/rules/
   .copier-answers.yml
   .github/workflows/standards.yml
   .github/workflows/no-session-links.yml
   ```

8. **Run the check.** Get the standards repo at `<tag>` and run its check on this project (it needs PyYAML):

   ```sh
   git clone --depth 1 --branch <tag> https://github.com/tehdarthvid/suna-standards <temp dir>
   python3 <temp dir>/scripts/standards_check.py .
   ```

   Fix what it reports, or record a waiver with the owner in `.standards/waivers.yaml` (rule id, reason, expiry date).

9. **Plugin install (AI-assisted projects, release tags only).** Skip this if step 4 did not add the plugin settings. Tell the owner that on each machine they trust the folder once and run these two commands, and that cloud sessions do not pick this up (README, "Where each piece reaches"). The first registers the `suna` marketplace in their user settings, so it is needed once per machine, not once per project; without it, the install fails. The second installs the plugin for this project.

   ```sh
   claude plugin marketplace add tehdarthvid/suna-standards@stable
   claude plugin install standards@suna --scope project
   ```

10. **Commit and open a pull request** the way the project usually lands changes (its `AGENTS.md`, `CLAUDE.md` or `CONTRIBUTING.md`); in a local-only repo, leave the branch for review. With `github_ci` on, the branch adds files under `.github/workflows/`, and GitHub rejects a push that does so from a token without the Workflows permission, which agent tokens should lack. Then commit, ask the owner to run `git push -u origin <branch>` from their own terminal, and open the pull request after that. The rule `core.no-claude-links` applies from this first pull request: no AI session links or ids (`claude.ai` URLs other than the bare `https://claude.ai/code`, or session, project and thread ids) in commit messages, the title, the description or comments. After opening it, read it back (`gh pr view --json title,body,commits | python3 <temp dir>/scripts/session_links.py -`) and fix any hit. If you removed a hit from a description or comment, tell the owner, so they delete that revision from the edit history before merging.
11. **Hand over the registry entry.** This is always the last thing you print, after the pull request link and anything else, even when an earlier step was skipped or still waits on the owner. Onboarding happens once per repo, so a handoff buried mid-reply gets forgotten.
    - First draft the `description`: one line from the repo's GitHub description (`gh repo view --json description`) or its README, and ask the owner to confirm or edit it. For a client project, describe it under the alias only, never naming or identifying the client.
    - Print the entry in one `yaml` code block, ready to paste under `registry.yaml`'s list. The format is [`schemas/registry.schema.json`](schemas/registry.schema.json), explained with an example in [`docs/registry.md`](docs/registry.md). Fill every field from the manifest and this session, with `onboarded` set to today (`YYYY-MM-DD`). Leave no placeholder: if a value is unknown, ask for it first.
    - Then this one line: "Please give this entry to a bboard session to add to `registry.yaml`."

    Only the bboard repo writes the registry, from its own session.
