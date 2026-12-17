# Adopt without onboarding

There are two ways to use these standards.

| Mode        | For                                                                          | What it means                                                                                       |
| ----------- | ---------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| **Adopt**   | Anyone else's project, or one of my own that is too early for the full setup | The project takes what is useful. Nothing tracks it, and it owes nothing back                       |
| **Onboard** | My projects, once they are established                                       | The project is managed: CI checks, the plugin, a registry entry ([ONBOARDING.md](../ONBOARDING.md)) |

This page is the adopt mode. It is written so an agent session can follow it, and people can follow it by hand.

## Starting a session

Give the session this, with `<tag>` replaced by a release tag (`vX.Y.Z`) and the last two lines filled in:

> Read `https://raw.githubusercontent.com/tehdarthvid/suna-standards/<tag>/docs/adopting.md` and adopt these standards in this repo. Do not onboard it.
>
> About this repo: <what it is, who works on it, public or private>.
>
> I want: <the rules only, or the files too; anything to leave out>.

## For the agent: ground rules

- **Do not onboard.** Skip ONBOARDING.md except for the steps this page names. No registry entry, no plugin, no CI workflows, and no pull request to the standards repo.
- **Propose before you write.** Assess the repo, say which depth below fits and which rules do not, and wait for the owner's yes.
- **The project's own rules win.** Do not replace or reword them. Point out conflicts.
- **Agent configuration needs its own approval.** Show the exact content of `.claude/settings.json` before anything creates or changes it.

## Two depths

Start with the first. The second can be added at any time.

### Rules only

Nothing is installed. Read the rule files at `<tag>`: [`core.md`](../template/.standards/rules/core.md), and [the stack and optional ones](../template/.standards/rules/) that fit. Write the rules the owner wants into the project's own `CLAUDE.md` or `AGENTS.md`, in the project's words, and leave out those that name things the project does not have. An `@` import with a URL does not work: Claude Code imports local files only.

Nothing updates later. To see what changed, read [CHANGELOG.md](../CHANGELOG.md).

### Rules and files

The project gets the rule files at a pinned version, `copier update` to move to a newer one, and the pre-push hook that stops AI session links from reaching the remote. The hook is the part worth having from the first commits, because a link in an old commit is hard to remove later ([ADR-0012](../adr/0012-pre-push-session-links.md)).

In a git repo with a clean tree, on a new branch, with Copier 9.4 or later:

```sh
copier copy --trust --defaults --vcs-ref <tag> gh:tehdarthvid/suna-standards . \
  --data project_name=<name> --data visibility=private --data github_ci=false --data ai_assisted=true
```

- `visibility` is `public`, `private` or `local-only`.
- `github_ci=false` leaves out the workflows.
- `ai_assisted=true` adds a `CLAUDE.md` that loads the rules and a `.claude/settings.json` that stops a local Claude Code session from editing its own configuration. If the owner declines the second, add `--exclude .claude/settings.json`. `ai_assisted=false` adds neither.
- `--trust` lets Copier run the template's one task, which turns the hook on in this clone.

Three things from [ONBOARDING.md](../ONBOARDING.md) apply here too: files the project already has (step 5), a project with only an `AGENTS.md` (step 6), and the hook in other clones and cloud sessions (step 5).

Nothing checks the rules and nothing announces a new release. Run `copier update --trust` when you want to move.

## If these are not your standards

They are one person's, released for that person's projects, under the [MIT license](../LICENSE): use, change and share them freely, and keep the copyright and license notice with any substantial copy. There is no support, and a release may change a rule in a way that does not suit you.

- **Prefer a fork for the files.** The Copier task and the hook run code from this repo, at the release you picked. In a fork, replace `tehdarthvid/suna-standards` throughout.
- **Some rules name things you do not have.** `suna-bboard` is my private companion repo ([what it holds](../README.md#the-private-half-bboard)): read it as a private place of your own. Rules about proposing changes upstream do not bind you.

## From adopt to onboard

For my own projects, when one gets a deploy, outside contributors or a public audience. With the files already in place:

1. On a branch with a clean tree, turn CI on: `copier update --trust --defaults --vcs-ref <tag> --data github_ci=true`. Pass the new `visibility` too if it changed.
2. Follow ONBOARDING.md for the rest: `skip_branches` (step 2), the plugin settings (steps 4 and 9), the check (step 8), the pull request (step 10) and the registry entry (step 11). Step 1 there says to stop when `.copier-answers.yml` exists; this is the exception. The permission rules already in `.claude/settings.json` block a local session from adding the plugin settings, so the owner pastes them in by hand.

With rules only, follow ONBOARDING.md from the start.
