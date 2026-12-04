# Changelog

All notable changes are listed here. Versions follow semver as defined in `README.md` ("Releasing").

## Unreleased

## 0.1.0 (not yet tagged)

### Added
- ADR-0001 (standards repo), ADR-0002 (distribution and channels; tool-neutral rules), ADR-0003 (AI autonomy, Proposed), ADR-0004 (repo naming: `suna-` prefix).
- Copier template: core rules, stack rules (`web`, `self-hosted-infra`), optional `conventional-commits`, generated rules index, `.standards/` skeleton, CI caller, `SECURITY.md`, `CONTRIBUTING.md`, PR template, `CLAUDE.md` skeleton (AI-assisted projects).
- `scripts/standards_check.py`: manifest, local edits to shared rules, rules loader import, version drift, waivers, assessment review dates.
- `standards-check` composite action.
- Claude Code marketplace `suna` with plugin `standards`, skills `onboard`, `align`, `propose-standard`.

### Fixed
- CI caller: a project rendered from an untagged commit (or `vX.Y.Z-N-g<sha>`) pinned the check to an invalid ref such as `@ved47353`. A release tag `vX.Y.Z` now pins to itself; anything else pins to `@main`. No default version.
- `/standards:onboard`: does not write `.claude/settings.json` when onboarding from a ref that is not a release tag (canary runs use `--plugin-dir`).
- `selftest.py`: tests uncommitted changes to tracked files, and checks the CI pin for a release tag, an untagged commit and a commit after a tag.
