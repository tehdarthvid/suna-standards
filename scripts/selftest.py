#!/usr/bin/env python3
"""Self-test for the standards repo. Run before every merge; CI runs it too.

1. VERSION matches the plugin version; manifests are valid JSON.
2. Rule ids are unique and well formed.
3. The Copier template renders for several answer sets, and the check passes on each.
4. The check catches a local edit, an unknown waiver and an expired waiver.
"""
from __future__ import annotations

import datetime as dt
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import standards_check  # noqa: E402

FAILURES: list[str] = []


def expect(condition: bool, message: str) -> None:
    print(("  ok   " if condition else "  FAIL ") + message)
    if not condition:
        FAILURES.append(message)


def tagged_source(tmp: Path, version: str) -> Path:
    """Clone the committed state of this repo and tag it as the release under test.

    Projects record the template version they were made from (`_commit`). Rendering from a
    tagged clone makes that `v<VERSION>`, as it is for a real release, whether or not this
    checkout has tags. Uncommitted changes are not tested: commit first.
    """
    src = tmp / "source"
    subprocess.run(["git", "clone", "--quiet", str(ROOT), str(src)], check=True)
    subprocess.run(["git", "-C", str(src), "tag", "--force", f"v{version}"], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return src


def render(src: Path, version: str, dest: Path, **answers) -> None:
    data = [f"--data={k}={json.dumps(v) if isinstance(v, list) else v}" for k, v in answers.items()]
    subprocess.run(["copier", "copy", "--trust", "--defaults", "--quiet", f"--vcs-ref=v{version}", *data,
                    str(src), str(dest)], check=True)


def main() -> int:
    version = (ROOT / "VERSION").read_text().strip()
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    print("manifests")
    expect(plugin["version"] == version, f"plugin.json version {plugin['version']} == VERSION {version}")
    expect(market["name"] == "suna", "marketplace name is 'suna'")

    print("rule ids")
    seen: dict[str, str] = {}
    for path in standards_check.rule_templates():
        for rule_id in standards_check.RULE_ID.findall(path.read_text()):
            expect(rule_id not in seen, f"{rule_id} unique ({path.name})")
            seen[rule_id] = path.name
    expect(len(seen) > 0, f"{len(seen)} rule ids found")

    if shutil.which("copier") is None:
        print("copier not installed; skipping render tests")
        return 1 if FAILURES else 0

    cases = {
        "public-personal": dict(project_name="demo", visibility="public", confidentiality="personal",
                                stacks=["web"], optional_rules=["conventional-commits"]),
        "client-private": dict(project_name="client-a", visibility="private", confidentiality="client",
                               stacks=[], optional_rules=[]),
        "local-infra": dict(project_name="homelab", visibility="local-only", confidentiality="personal",
                            stacks=["self-hosted-infra"], optional_rules=[]),
        "no-ai": dict(project_name="plain", visibility="public", confidentiality="personal",
                      stacks=[], optional_rules=[], ai_assisted=False),
    }
    today = dt.date(2026, 12, 4)
    with tempfile.TemporaryDirectory() as tmp:
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"], capture_output=True, text=True).stdout
        if dirty.strip():
            print("  note uncommitted changes are not tested; commit first")
        src = tagged_source(Path(tmp), version)
        for name, answers in cases.items():
            print(f"render {name}")
            dest = Path(tmp) / name
            render(src, version, dest, **answers)
            result = standards_check.run(dest, today)
            expect(result["errors"] == 0, f"check passes: {[f['message'] for f in result['findings'] if f['level'] == 'error']}")
            rules = sorted(p.name for p in (dest / ".standards/rules").iterdir())
            print(f"         rules: {rules}")
            has_ci = (dest / ".github/workflows/standards.yml").exists()
            expect(has_ci == (answers["visibility"] != "local-only"), f"CI workflow present: {has_ci}")
            manifest = (dest / ".standards/manifest.yaml").read_text()
            expected_via = "standards" if name in ("public-personal", "no-ai") else "bboard"
            expect((dest / "CLAUDE.md").exists() == answers.get("ai_assisted", True), "CLAUDE.md only when AI-assisted")
            index = (dest / ".standards/rules/README.md").read_text()
            imports = sorted(l[1:] for l in index.splitlines() if l.startswith("@"))
            expect(imports == [r for r in rules if r != "README.md"], f"index imports every rule file: {imports}")
            expect(f"propose_via: {expected_via}" in manifest, f"propose_via {expected_via}")

        print("negative cases")
        dest = Path(tmp) / "public-personal"
        core = dest / ".standards/rules/core.md"
        core.write_text(core.read_text() + "\n- a local edit\n")
        (dest / ".standards/waivers.yaml").write_text(
            "waivers:\n"
            "  - {rule: core.nope, reason: x, expires: 2027-01-01}\n"
            "  - {rule: core.pr-only, reason: y, expires: 2026-11-01}\n"
            "  - {rule: core.no-secrets, reason: z, expires: 2026-12-20}\n")
        checks = [(f["level"], f["check"]) for f in standards_check.run(dest, today)["findings"]]
        expect(("error", "local-edits") in checks, "local edit detected")
        expect(checks.count(("error", "waivers")) == 2, "unknown and expired waivers fail")
        expect(("warn", "waivers") in checks, "waiver expiring within 30 days warns")
        claude_md = dest / "CLAUDE.md"
        claude_md.write_text(claude_md.read_text().replace("@.standards/rules/README.md", "`@.standards/rules/README.md`"))
        checks = [(f["level"], f["check"]) for f in standards_check.run(dest, today)["findings"]]
        expect(("error", "loader") in checks, "missing loader import detected")

    print(f"{len(FAILURES)} failure(s)")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
