---
name: align
description: Check the current project (or every project in the bboard registry) against the shared standards and explain drift, waivers and overdue reviews. Use when the user asks to align, check standards, or find drift.
argument-hint: "[project path]"
---

# Align with the shared standards

The checker is `${CLAUDE_PLUGIN_ROOT}/scripts/standards_check.py`. It needs Python 3.10+ and PyYAML.

## In a project

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/standards_check.py" <path> --format json --report-only`, where `<path>` is $ARGUMENTS if given, otherwise `.`.
2. Explain the findings in plain language, errors first:
   - **local-edits**: a shared rule file was edited. Show the diff against the template (`git diff` or compare with `${CLAUDE_PLUGIN_ROOT}/template/.standards/rules/`). Offer to revert it, and if the edit was a real improvement, offer `/standards:propose-standard`.
   - **version**: the project is behind. Offer `copier update --trust` on a branch, show the diff, and open a PR. Do not merge it.
   - **waivers**: expired or expiring. Ask whether to renew (new reason and date), fix, or drop.
   - **assessments**: review overdue. Offer to re-run the assessment.
   - **loader**: the project's `CLAUDE.md`/`AGENTS.md` does not import `.standards/rules/README.md`, so Claude never sees the shared rules. Offer to add the line.
   - **agent-config**: `.claude/settings.json` is missing or lacks the shared rules on agent config. Show which rules are missing and ask the owner whether to restore them with `copier update`. Do not edit `.claude/settings.json` yourself: agent config is the owner's to change.
   - **manifest**: fix with the user.
3. The checker's version is the plugin's version, which follows the `stable` channel. If the project is ahead of it, say so; the plugin may not have updated yet.

## In the bboard repo

1. Read `registry.yaml` (format: `${CLAUDE_PLUGIN_ROOT}/schemas/registry.schema.json`, explained in `${CLAUDE_PLUGIN_ROOT}/docs/registry.md`). For each entry this session can reach (a GitHub repo attached to the session, or a local path on this machine), run the checker in JSON mode.
2. Write `rollup/<YYYY-MM-DD>.md`: one row per project (version, errors, warnings, waivers expiring within 30 days), then the details. Entries that could not be reached are listed as "not checked", with the reason. Local-only repos are only reachable from a local session.
3. Client projects appear by alias only.
4. Commit the rollup on a branch and open a PR. Do not change any project from here.
