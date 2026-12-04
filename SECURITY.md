# Security

This repository distributes code that runs on the maintainer's machines and in CI (scripts, a GitHub Action, Claude Code skills). Treat a change here as a supply-chain change.

## Reporting a vulnerability

Use GitHub's private vulnerability reporting on this repository ("Security" tab, "Report a vulnerability"). Please do not open a public issue.

## What is in scope

- `scripts/`, `.github/actions/`, `.github/workflows/`
- `plugins/` (Claude Code plugin)
- `template/` (files written into other repositories)

## Commitments

- Third-party actions are pinned by full commit SHA.
- `main` and `stable` are protected; changes go through reviewed pull requests.
- No secrets or assessment results are stored here.
