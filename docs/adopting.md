# Adopt without onboarding

[ONBOARDING.md](../ONBOARDING.md) sets up everything: rules, CI, agent configuration, the plugin and a registry entry. Not every repo needs that. This page covers the lighter routes, for an early-stage project that is not ready for all of it, and for anyone else who finds these standards useful.

| Route                                   | You get                                                                          | You do not get                          |
| --------------------------------------- | -------------------------------------------------------------------------------- | --------------------------------------- |
| **[Read only](#read-only)**             | The rules as reading material                                                    | Files, updates, checks                  |
| **[Semi-onboarded](#semi-onboarded)**   | Rules at a pinned version, the pre-push hook, `copier update`                    | CI checks, the plugin, a registry entry |
| **[Fully onboarded](../ONBOARDING.md)** | All of it ([what each level adds](../README.md#what-onboarding-gives-a-project)) | Nothing is left out                     |

Each route is a step towards the next, and none has to be undone to move up.

In the commands, `<tag>` is a release tag (`vX.Y.Z`). The latest is the highest `v*` tag from `git ls-remote --tags https://github.com/tehdarthvid/suna-standards`.

## Read only

Nothing is installed and the repo does not change. Read the rules at a release tag, or tell an agent session to:

> Read `https://raw.githubusercontent.com/tehdarthvid/suna-standards/<tag>/template/.standards/rules/core.md` and follow the rules that fit this repo. Tell me which ones you leave out and why.

The other rule files are in [`template/.standards/rules/`](../template/.standards/rules/). This lasts for one session. To keep a rule, write it into the project's own `CLAUDE.md` or `AGENTS.md` in your own words. Claude Code's `@` imports read local files, so an `@` line with a URL loads nothing.

Good for: a throwaway or experiment, judging whether the rules fit, or borrowing one idea.

## Semi-onboarded

The project gets the shared files at a pinned version, and nothing that runs on GitHub or needs an account. In a git repo with a clean tree and Copier 9.4 or later:

```sh
copier copy --trust --defaults --vcs-ref <tag> gh:tehdarthvid/suna-standards . \
  --data project_name=<name> --data visibility=private --data github_ci=false --data ai_assisted=true
```

- `visibility` is `public`, `private` or `local-only`.
- `github_ci=false` leaves out the two workflows.
- `ai_assisted=true` adds a `CLAUDE.md` that loads the rules, and a `.claude/settings.json` that stops a local Claude Code session from editing its own configuration. An agent running this needs the owner's approval for that file first. With `ai_assisted=false` you get neither.
- `--trust` lets Copier run the template's one task, which turns on the pre-push hook in this clone.

Three things from [ONBOARDING.md](../ONBOARDING.md) still apply: files the project already has (step 5), a project that has only an `AGENTS.md` (step 6), and the hook in other clones and in cloud sessions (step 5).

What is different without CI: nothing checks the rules, and nothing tells you about a new release. Run `copier update --trust` when you want to move, and the check by hand when you want to know where you stand (ONBOARDING.md, step 8).

Good for: an early-stage project. The hook is the part worth having from the first commits, because a session link that reaches GitHub in an old commit is hard to remove later ([ADR-0012](../adr/0012-pre-push-session-links.md)).

## Moving up

Go from semi-onboarded to fully onboarded when the repo gets a deploy, outside contributors or a public audience, or when you stop remembering to update it.

1. On a branch with a clean tree, turn CI on at the version you are on or a newer one: `copier update --trust --defaults --vcs-ref <tag> --data github_ci=true`. If the repo has moved to GitHub or gone public since, pass the new `visibility` too.
2. Then follow ONBOARDING.md for what is still missing: `skip_branches` (step 2), the plugin settings (steps 4 and 9), the check (step 8), the pull request, whose workflow files the owner may have to push (step 10), and the registry entry (step 11). The permission rules are already in `.claude/settings.json`, so a local session cannot add the plugin settings: the owner pastes them in by hand. Step 1 there says to stop when `.copier-answers.yml` exists; this is the exception.

## If this is not your standard

These are one person's standards, released for that person's projects. They are public under the [MIT license](../LICENSE): use, change and share them freely, and keep the copyright and license notice with any substantial copy. There is no support, and a release may change a rule in a way that does not suit you.

- **Reading and borrowing** need nothing more.
- **For anything installed, prefer a fork.** The Copier task, the CI action and the plugin all run code from this repo. Copier and CI stay at the release you picked, but the plugin follows the `stable` branch and updates itself, so leave the plugin out or point it at your fork. In the fork, replace `tehdarthvid/suna-standards` throughout.
- **Some rules name things you do not have.** `suna-bboard` is a private companion repo ([what it holds](../README.md#the-private-half-bboard)): read it as "a private place of your own", or change the rule in your fork. Skip the registry entry if you keep no registry.
