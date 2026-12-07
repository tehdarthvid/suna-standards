# ADR-0003: AI autonomy policy

- Status: Accepted
- Date: 2026-12-05
- Tier: core
- Semver impact: minor (adds rule `core.ai-autonomy`; replaces the unreleased id `core.ai-merge-policy`)

## Context

All projects are managed with Claude Code: locally (interactive and auto mode), from cloud sessions, and later from scheduled jobs. There is one human, the owner, so "review" means the owner and there is no second reviewer.

Constraints:

- AI acts under the owner's GitHub identity. GitHub cannot tell an AI action from the owner's, so a ruleset that stops the AI also stops the owner.
- GitHub Free enforces rulesets on public repositories only. On private repositories, protection is habit.
- A `suna-standards` release moves `stable`. The plugin channel auto-updates on every machine, and consumers pin release tags, so a release reaches everything. Tags are signed with a key that needs the owner's approval for each use.
- `main` of `suna-standards` is public and feeds the canary (`standards-check@main`, `--plugin-dir`). Content pushed to any public branch or PR is public immediately and cannot be fully withdrawn, even after deletion.
- Claude Code deny rules apply in every mode. Auto mode is a research preview, and an onboarding run in auto mode wrote `.claude/settings.json` without asking.
- Untrusted inputs reach agents: vault content, web pages, the proposals inbox.

Frame: OWASP LLM Top 10, "Excessive Agency" (functionality, permissions, autonomy). Prefer enforced controls (token scope, rulesets, signing, deny rules) over instructions.

## Options

1. **Nothing merges without the owner pressing merge.** Safest; the owner is the bottleneck everywhere.
2. **Classes of low-risk changes merge without the owner.** Nothing on GitHub can tell "low-risk" apart while AI acts as the owner. Dependabot auto-merge is automation, not AI, and needs no policy here.
3. **Trust levels per repo in `.standards/manifest.yaml`.** Rejected: the agent edits that file, so it could raise its own trust.
4. **Chosen: AI does the work, the owner gives the go-ahead**, with enforcement matched to risk: hard controls where the blast radius is everyone (release, `stable`) or a leak cannot be undone (public pushes); guards and habit elsewhere.

For merges to `suna-standards`: (A) the owner merges, (B) AI merges after the owner accepts a Claude Code permission prompt, (C) a machine account merges after the owner's GitHub approval. Chosen: A and B; C deferred.

## Decision

**AI does the work, including the merge. The owner gives the go-ahead. Only the owner releases `suna-standards`, and only the owner moves private content into a public repository.**

Hard limits, everywhere:

1. **No credential spans private and public.** A session that can read private content holds no credential that can push to a public repository. Agent sessions use fine-grained tokens scoped to one side. Private content reaches public repositories only through the `suna-bboard` scrub gate, by the owner.
2. **Only the owner releases `suna-standards`.** Tags are signed. `stable` moves only by the release workflow.
3. **AI never changes agent configuration without per-change approval.** This covers permission rules, hooks, plugin enablement and `~/.claude/`. In `suna-` repositories it is denied outright. Settings that are a project's product are ordinary code.
4. **AI never merges or releases on its own judgment.** Every merge and release follows a go-ahead for that action.
5. **No AI pushes directly to `main`**, unless the repository's rules make direct commits its normal flow.

Layering:

1. **This ADR is the floor.** No repository goes below it.
2. **Repository rules sit on top.** Each repository defines how changes land (PRs, merge method, CI, release steps) in its AGENTS.md, enforced by rulesets where GitHub allows. Repository rules may only add restrictions, and apply to the owner and agents alike. Client repositories follow the client's rules first; by default the owner merges there.
3. **How the go-ahead is given:** in `suna-standards`, the owner accepts a Claude Code permission prompt (`ask` on merge and push commands) or merges personally. Elsewhere, the owner says so in the session.

## Consequences

- Day to day, the owner reviews and says go; agents do the rest. The only steps reserved for the owner are signing a release and crossing from private to public.
- Merges outside `suna-standards` rely on habit and deny rules. GitHub cannot prove who merged.
- A release review covers the full diff since the last tag, with `.github/`, `scripts/` and plugin code read line by line, because the release workflow and plugin run what is tagged.
- Agent sessions need scoped tokens (`GH_TOKEN`), not the owner's full login. `GH_TOKEN` takes precedence over the stored `gh` login (tested 2026-12-05), but the stored login still applies wherever `GH_TOKEN` is unset, so each session must get its token before it starts. HTTPS with the token replaces SSH for agent pushes.
- Permission rules are guards, not walls: a Bash pattern can be dodged by a differently spelled command, and a Read deny does not stop `cat`. Token scope is the wall. Deny rules on machine-specific paths (private checkouts) live in each machine's uncommitted `.claude/settings.local.json`.
- Cloud sessions do not apply the repository's permission rules: in a cloud session, the Edit and Write tools and Bash all changed `.claude/settings.json` and `.claude/hooks/` despite the deny rules, which blocked the same Edit and Write attempts in a local session (tested 2026-12-07). In cloud sessions, PR review and CI are the only guard on agent configuration. Server-managed settings (ADR-0002) would reach them. Re-test after major Claude Code updates.
- `ask` rules prompt in auto mode (tested 2026-12-05, Claude Code 2.1.337), so auto mode may be used in `suna-standards`, with merges and pushes still gated by the prompt. Auto mode is a research preview: re-test after major Claude Code updates.
- Scheduled `/align` stays off until it has its own credential and is limited to reading, writing rollups and opening PRs.

## Revisit when

- A machine account exists for any reason (then adopt option C for `suna-standards`).
- Unattended sessions need to merge or open PRs (scheduled `/align`).
- `ask` rules turn out not to hold in auto mode.
- An unintended AI merge, push, or private-to-public leak happens.
- Client work starts, or the plan moves to GitHub Team (private-repo rulesets).
