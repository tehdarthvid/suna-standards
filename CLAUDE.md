@AGENTS.md

## Claude Code

- Test plugin changes as the canary: `claude --plugin-dir <path to this checkout>` from another repo's folder. Do not register this working tree as a marketplace.
- Validate the plugin and marketplace with `claude plugin validate .` before proposing a merge.
- This repo dogfoods its own template: its `.standards/rules/` is not generated, because the source lives in `template/`.
