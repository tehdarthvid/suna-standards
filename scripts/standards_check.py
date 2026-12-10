#!/usr/bin/env python3
"""Check one project against the shared standards.

Checks:
  manifest     .standards/manifest.yaml exists and is valid
  version      the project's template version (copier answers `_commit`) vs this checker's VERSION
  local-edits  generated rule files differ from the template at the same version
  loader       AI-assisted projects: CLAUDE.md or AGENTS.md imports .standards/rules/README.md
  waivers      reason and expiry present, rule id known, not expired (warn 30 days before)
  assessments  next_review dates that have passed
  skip-branches the manifest's `skip_branches` (pushes the CI check skips) is a list of branch names and does
               not cover the default branch (read from the GitHub event in CI, else origin/HEAD; ADR-0013)
  agent-config AI-assisted projects: .claude/settings.json still has the template's rules on agent config
               (warn only for now; ADR-0007)

Exit code: 1 if any error, else 0. `--report-only` always exits 0.
Output: text (default) or JSON (`--format json`) for /standards:align and the suna-bboard rollup.

Only depends on PyYAML.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("standards_check: PyYAML is required (pip install pyyaml)")

STANDARDS_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_RULES = STANDARDS_ROOT / "template" / ".standards" / "rules"
RULES_DIR = Path(".standards") / "rules"
SETTINGS_TEMPLATE = STANDARDS_ROOT / "template" / "{% if ai_assisted %}.claude{% endif %}" / "settings.json.jinja"
SETTINGS_FILE = Path(".claude") / "settings.json"
PERMISSION_RULE = re.compile(r'"((?:Edit|Write|Read|Bash)\([^"]*\))"')
INDEX = "README.md"  # generated index; rendered from README.md.jinja
LOADER_LINE = "@.standards/rules/README.md"
LOADER_FILES = ("CLAUDE.md", ".claude/CLAUDE.md", "AGENTS.md")
RULE_ID = re.compile(r"<!--\s*id:\s*([a-z0-9][a-z0-9.-]*)\s*-->")
WARN_DAYS = 30
VISIBILITY = {"public", "private", "local-only"}
CONFIDENTIALITY = {"personal", "client"}


class Report:
    def __init__(self) -> None:
        self.findings: list[dict] = []

    def add(self, level: str, check: str, message: str, **extra) -> None:
        self.findings.append({"level": level, "check": check, "message": message, **extra})

    @property
    def errors(self) -> int:
        return sum(f["level"] == "error" for f in self.findings)


def load_yaml(path: Path, report: Report, check: str):
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except FileNotFoundError:
        return None
    except yaml.YAMLError as exc:
        report.add("error", check, f"{path.name} is not valid YAML: {exc}")
        return {}


def parse_date(value) -> dt.date | None:
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value))
    except ValueError:
        return None


def known_rule_ids() -> dict[str, str]:
    """Rule id -> template file name, from every rule file the template can generate."""
    ids: dict[str, str] = {}
    for path in rule_templates():
        if path.is_file():
            for rule_id in RULE_ID.findall(path.read_text(encoding="utf-8")):
                ids[rule_id] = path.name
    return ids


def rule_templates() -> list[Path]:
    """Rule files in the template, without the generated index."""
    return [p for p in TEMPLATE_RULES.iterdir() if p.is_file() and not p.name.endswith(".jinja")]


def rendered_name(template_name: str) -> str:
    """'{% if 'web' in stacks %}stack-web.md{% endif %}' -> 'stack-web.md'."""
    match = re.search(r"%\}(.+?)\{%", template_name)
    return match.group(1) if match else template_name


def check_manifest(repo: Path, report: Report) -> dict:
    manifest = load_yaml(repo / ".standards" / "manifest.yaml", report, "manifest")
    if manifest is None:
        report.add("error", "manifest", "Missing .standards/manifest.yaml. Run /standards:onboard.")
        return {}
    for key in ("name", "visibility", "confidentiality", "tiers"):
        if key not in manifest:
            report.add("error", "manifest", f"manifest.yaml has no `{key}`.")
    if manifest.get("visibility") not in VISIBILITY:
        report.add("error", "manifest", f"visibility must be one of {sorted(VISIBILITY)}.")
    if manifest.get("confidentiality") not in CONFIDENTIALITY:
        report.add("error", "manifest", f"confidentiality must be one of {sorted(CONFIDENTIALITY)}.")
    if manifest.get("confidentiality") == "client" and manifest.get("propose_via") != "bboard":
        report.add("error", "manifest", "Client projects must propose via suna-bboard (propose_via: bboard).")
    if manifest.get("visibility") != "public" and manifest.get("propose_via") == "standards":
        report.add("warn", "manifest", "Non-public project proposes straight to the public repo; prefer suna-bboard.")
    return manifest


def check_version(repo: Path, report: Report) -> str | None:
    answers = load_yaml(repo / ".copier-answers.yml", report, "version")
    ours = (STANDARDS_ROOT / "VERSION").read_text(encoding="utf-8").strip()
    if not answers:
        report.add("error", "version", "Missing .copier-answers.yml. Run /standards:onboard.")
        return None
    theirs = str(answers.get("_commit", "")).lstrip("v")
    if not theirs:
        report.add("warn", "version", "Template version unknown (no `_commit`); was it copied from a dirty checkout?")
    elif theirs != ours:
        report.add("warn", "version", f"Project is on template {theirs}; checker is {ours}. Run `copier update`.",
                   project_version=theirs, standards_version=ours)
    return theirs or None


def check_local_edits(repo: Path, report: Report, project_version: str | None) -> None:
    ours = (STANDARDS_ROOT / "VERSION").read_text(encoding="utf-8").strip()
    if project_version != ours:
        report.add("info", "local-edits", "Skipped: project and checker are on different versions.")
        return
    generated = repo / RULES_DIR
    for template_file in rule_templates():
        target = generated / rendered_name(template_file.name)
        if not target.exists():
            continue  # conditional rule not selected for this project
        if target.read_text(encoding="utf-8") != template_file.read_text(encoding="utf-8"):
            report.add("error", "local-edits",
                       f"{target.relative_to(repo)} differs from the shared rule. "
                       "Revert it, propose the change upstream, or add a waiver.",
                       file=str(target.relative_to(repo)))
    if generated.exists():
        expected = {rendered_name(p.name) for p in rule_templates()} | {INDEX}
        for extra in generated.iterdir():
            if extra.name not in expected:
                report.add("error", "local-edits",
                           f"{extra.relative_to(repo)} is not a shared rule. Project rules belong in the project's own CLAUDE.md, AGENTS.md or docs.")


def check_loader(repo: Path, report: Report, manifest: dict) -> None:
    if not (repo / RULES_DIR / INDEX).exists():
        report.add("error", "loader", f"Missing {RULES_DIR / INDEX}. Run `copier update`.")
    if manifest.get("ai_assisted") is False:
        return
    for name in LOADER_FILES:
        path = repo / name
        if path.exists() and any(line.strip() == LOADER_LINE for line in path.read_text(encoding="utf-8").splitlines()):
            return
    report.add("error", "loader",
               f"No CLAUDE.md, .claude/CLAUDE.md or AGENTS.md has the line `{LOADER_LINE}`, so agents never see the "
               "shared rules. Add it on its own line (not inside backticks), or set ai_assisted: false in the manifest.")


def default_branch(repo: Path) -> str | None:
    """The repo's default branch: from the GitHub Actions event, else origin/HEAD. None if unknown."""
    event = os.environ.get("GITHUB_EVENT_PATH")
    if event:
        try:
            branch = json.loads(Path(event).read_text(encoding="utf-8")).get("repository", {}).get("default_branch")
            if isinstance(branch, str) and branch:
                return branch
        except (OSError, ValueError, AttributeError):
            pass
    try:
        ref = subprocess.run(["git", "-C", str(repo), "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD"],
                             capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return ref.removeprefix("refs/remotes/origin/") or None


def branch_pattern(pattern: str) -> re.Pattern:
    """GitHub's branch filter glob, simplified: `**` any text, `*` any text but `/`, the rest literal."""
    parts = re.split(r"(\*\*|\*)", pattern)
    return re.compile("".join(".*" if p == "**" else "[^/]*" if p == "*" else re.escape(p) for p in parts))


def check_skip_branches(report: Report, manifest: dict, default: str | None) -> None:
    skip = manifest.get("skip_branches", [])
    if not isinstance(skip, list) or not all(isinstance(b, str) and b for b in skip):
        report.add("error", "skip-branches", "manifest.yaml `skip_branches` must be a list of branch names.")
        return
    if not skip:
        return
    hits = [b for b in skip if default and branch_pattern(b).fullmatch(default)]
    if hits:
        report.add("error", "skip-branches",
                   f"skip_branches {hits} covers the default branch `{default}`, so direct pushes to it are never "
                   "checked. Skip only deploy or release branches; run `copier update` with a new answer.")
    else:
        report.add("info", "skip-branches",
                   f"Pushes to {skip} are not checked (skip_branches). Keep the list to deploy or release branches.")


def check_waivers(repo: Path, report: Report, today: dt.date) -> None:
    data = load_yaml(repo / ".standards" / "waivers.yaml", report, "waivers")
    if not data:
        return
    ids = known_rule_ids()
    for i, waiver in enumerate(data.get("waivers") or []):
        rule = waiver.get("rule")
        where = f"waiver #{i + 1} ({rule or 'no rule'})"
        if rule not in ids:
            report.add("error", "waivers", f"{where}: unknown rule id.")
        if not waiver.get("reason"):
            report.add("error", "waivers", f"{where}: no reason.")
        expires = parse_date(waiver.get("expires"))
        if not expires:
            report.add("error", "waivers", f"{where}: no valid `expires` date (YYYY-MM-DD).")
            continue
        days = (expires - today).days
        if days < 0:
            report.add("error", "waivers", f"{where}: expired {expires}.", rule=rule, expires=str(expires))
        elif days <= WARN_DAYS:
            report.add("warn", "waivers", f"{where}: expires in {days} days ({expires}).", rule=rule, expires=str(expires))
        else:
            report.add("info", "waivers", f"{where}: waived until {expires}.", rule=rule, expires=str(expires))


def check_assessments(repo: Path, report: Report, today: dt.date) -> None:
    folder = repo / ".standards" / "assessments"
    if not folder.is_dir():
        return
    for path in sorted(folder.glob("*.yaml")):
        data = load_yaml(path, report, "assessments") or {}
        due = parse_date(data.get("next_review"))
        if not due:
            report.add("warn", "assessments", f"{path.name}: no valid next_review date.")
        elif due < today:
            report.add("warn", "assessments", f"{path.name}: review was due {due}.", topic=data.get("topic"))


def expected_agent_config_rules() -> list[str]:
    """The permission rules on agent config that the template writes into .claude/settings.json."""
    return PERMISSION_RULE.findall(SETTINGS_TEMPLATE.read_text(encoding="utf-8"))


def check_agent_config(repo: Path, report: Report, manifest: dict) -> None:
    """The template's deny (client: ask) rules on agent config are still in .claude/settings.json.

    These rules hold only in local Claude Code sessions; cloud sessions do not apply them. CI is
    what sees a PR that drops them, wherever it came from. Warn only for now (ADR-0007).
    """
    if manifest.get("ai_assisted") is False:
        return
    key = "ask" if manifest.get("confidentiality") == "client" else "deny"
    path = repo / SETTINGS_FILE
    if not path.exists():
        report.add("warn", "agent-config",
                   f"Missing {SETTINGS_FILE}, so nothing stops a local agent session from editing its own "
                   "configuration. Run `copier update`.")
        return
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
        rules = settings.get("permissions", {}).get(key, [])
    except (json.JSONDecodeError, AttributeError) as exc:
        report.add("warn", "agent-config", f"{SETTINGS_FILE} is not valid settings JSON: {exc}")
        return
    missing = [rule for rule in expected_agent_config_rules() if rule not in rules]
    if missing:
        report.add("warn", "agent-config",
                   f"{SETTINGS_FILE} lacks the shared `{key}` rules on agent config: {', '.join(missing)}. "
                   "Restore them (`copier update` writes them), or ask the owner why they were removed.",
                   missing=missing)


def run(repo: Path, today: dt.date, default: str | None = None) -> dict:
    report = Report()
    manifest = check_manifest(repo, report)
    version = check_version(repo, report)
    check_local_edits(repo, report, version)
    check_loader(repo, report, manifest)
    check_waivers(repo, report, today)
    check_assessments(repo, report, today)
    check_skip_branches(report, manifest, default or default_branch(repo))
    check_agent_config(repo, report, manifest)
    return {
        "project": manifest.get("name"),
        "checked_on": str(today),
        "standards_version": (STANDARDS_ROOT / "VERSION").read_text(encoding="utf-8").strip(),
        "project_version": version,
        "errors": report.errors,
        "findings": report.findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo", nargs="?", default=".", help="project root (default: current folder)")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today(),
                        help="override today's date (YYYY-MM-DD), for tests")
    parser.add_argument("--report-only", action="store_true", help="always exit 0")
    args = parser.parse_args(argv)

    result = run(Path(args.repo).resolve(), args.today)
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(f"standards {result['standards_version']} | project {result['project']} "
              f"on {result['project_version'] or 'unknown'} | {result['checked_on']}")
        for f in result["findings"]:
            print(f"  {f['level'].upper():5} {f['check']:12} {f['message']}")
        print(f"{result['errors']} error(s)")
    return 0 if args.report_only or result["errors"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
