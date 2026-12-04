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
