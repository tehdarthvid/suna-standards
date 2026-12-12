#!/usr/bin/env python3
"""Self-test for the standards repo. Run before every merge; CI runs it too.

1. VERSION matches the plugin version; manifests are valid JSON.
2. Rule ids are unique and well formed. The registry schema follows copier.yml and its doc.
3. The Copier template renders for several answer sets, and the check passes on each.
4. The check catches a local edit, an unknown waiver and an expired waiver, a missing loader import,
   and missing rules on agent config.
5. The session-link guard finds links, trailers and ids, and leaves prose about them alone.
6. The release notice warns when a newer release tag exists, and skips quietly otherwise.
7. The pre-push hook ships with the template, turns itself on, and blocks a push whose commits hold
   a session link, also when a later commit removed it, until the commits are rewritten. Its shell
   wrapper finds Python 3 as python3, python or py -3, skipping stubs that do not run. The Copier
   task turns it on with Copier's own Python and never fails.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import release_notice  # noqa: E402
import session_links  # noqa: E402
import standards_check  # noqa: E402

FAILURES: list[str] = []


def expect(condition: bool, message: str) -> None:
    print(("  ok   " if condition else "  FAIL ") + message)
    if not condition:
        FAILURES.append(message)


GIT_ID = ["-c", "user.name=selftest", "-c", "user.email=selftest@invalid", "-c", "commit.gpgsign=false",
          "-c", "tag.gpgsign=false"]


def source_clone(tmp: Path, name: str, tag: str | None = None, commits_after_tag: int = 0) -> Path:
    """Clone this repo, with its uncommitted changes, as a template source.

    Projects record the template version they were made from (`_commit`, from `git describe`).
    With `tag`, the clone is tagged as that release, as it is for a real release, whether or not
    this checkout has tags; `commits_after_tag` then adds empty commits so `_commit` reads
    `<tag>-N-g<sha>`. Without `tag`, `_commit` is a bare commit id.
    """
    src = tmp / name
    subprocess.run(["git", "clone", "--quiet", "--no-tags", str(ROOT), str(src)], check=True)
    git = ["git", *GIT_ID, "-C", str(src)]
    diff = subprocess.run(["git", "-C", str(ROOT), "diff", "HEAD", "--binary"], capture_output=True, check=True).stdout
    if diff:
        subprocess.run([*git, "apply", "--index", "--whitespace=nowarn"], input=diff, check=True)
        subprocess.run([*git, "commit", "--quiet", "-am", "selftest: uncommitted changes"], check=True)
    if tag:
        subprocess.run([*git, "tag", "--force", tag], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for i in range(commits_after_tag):
            subprocess.run([*git, "commit", "--quiet", "--allow-empty", "-m", f"after tag {i}"], check=True)
    return src


def render(src: Path, ref: str, dest: Path, **answers) -> None:
    data = [f"--data={k}={json.dumps(v) if isinstance(v, list) else v}" for k, v in answers.items()]
    subprocess.run(["copier", "copy", "--trust", "--defaults", "--quiet", f"--vcs-ref={ref}", *data,
                    str(src), str(dest)], check=True)


def check_registry_schema() -> None:
    """The registry schema parses, its enums follow copier.yml, and the doc's example fits it."""
    schema = json.loads((ROOT / "schemas/registry.schema.json").read_text())
    entry = schema["$defs"]["entry"]
    props = entry["properties"]
    expect(sorted(entry["required"]) == sorted(props), "every registry field is required")
    copier = yaml.safe_load((ROOT / "copier.yml").read_text())
    for field, question in (("visibility", "visibility"), ("confidentiality", "confidentiality"),
                            ("stacks", "stacks")):
        allowed = props[field]["items"]["enum"] if field == "stacks" else props[field]["enum"]
        choices = list(copier[question]["choices"].values())
        expect(sorted(allowed) == sorted(choices), f"registry {field} values match copier.yml: {allowed}")

    doc = (ROOT / "docs/registry.md").read_text()
    block = re.search(r"```yaml\n(.*?)```", doc, re.S)
    expect(block is not None, "docs/registry.md has a YAML example")
    if block is None:
        return
    # YAML 1.2 (the editors' parser) reads an unquoted date as a string; PyYAML reads a date.
    example = yaml.safe_load(block.group(1).replace("onboarded: ", "onboarded: !!str "))
    expect(isinstance(example, list) and len(example) > 0, "registry example is a non-empty list")
    for item in example or []:
        expect(sorted(item) == sorted(props), f"example entry has exactly the schema's fields: {sorted(item)}")
        for key, value in item.items():
            spec = props.get(key, {})
            ok = {
                "string": isinstance(value, str), "boolean": isinstance(value, bool),
                "array": isinstance(value, list),
            }.get(spec.get("type"), True)
            ok = ok and ("enum" not in spec or value in spec["enum"])
            ok = ok and ("pattern" not in spec or re.fullmatch(spec["pattern"], value) is not None)
            if spec.get("type") == "array":
                ok = ok and all(v in spec["items"]["enum"] for v in value)
            expect(ok, f"example {key}: {value!r} fits the schema")


def check_session_links() -> None:
    """The guard's pattern catches real links, trailers and ids, and not prose that names them or the generic footer."""
    fake_id = "0" + "A1b2C3d4E5f6G7h8J9"  # built here so this file holds no id-shaped text of its own
    short_id = "0" + "1Zq7Hn3Kd"  # an id cut short: under 16 characters, mixing digits and capitals
    host = "claude" + ".ai"
    hits = {
        f"See https://{host}/code/project/x": "AI platform link",
        f"https://{host}/chat/{fake_id}": "AI platform link",
        f"https://{host}/code/session_{fake_id}": "AI platform link",
        f"Fix it\n\nClaude-Session: {fake_id}": "session trailer",
        f"thread=cmsg_{fake_id}": "session, project or thread id",
        f"chan_{fake_id}": "session, project or thread id",
        f"session_{fake_id}": "session, project or thread id",
        f"thread=cmsg_{short_id}": "session, project or thread id",
        f"chan_{short_id[:6]}, cut short": "session, project or thread id",
        f"https://{host}/code?ref={fake_id}": "AI platform link",
        f"https://{host}/code#x": "AI platform link",
        f"https://www.{host}/code": "AI platform link",
        f"(https://{host}/code)/session_{fake_id}": "AI platform link",
        f"https://{host}/codex": "AI platform link",
    }
    for text, kind in hits.items():
        expect(kind in session_links.find(text), f"guard finds {kind}: {text[:24]!r}...")
    for text in ("no `chan_` or `cmsg_` ids", "the session_id field", "session_token and session_storage",
                 "chan_name, cmsg_parser2", "session_oauth2 and session_UTF8", "Generated with Claude Code (https://claude.com/claude-code)",
                 "Co-Authored-By: Claude <noreply@anthropic.com>", "<!-- attribution: {\"login\":\"x\"} -->",
                 f"{host} artifacts and docs", f"the `{host}/code` footer link",
                 f"_Generated by [Claude Code](https://{host}/code)_", f"Generated with Claude Code\n\nhttps://{host}/code",
                 f"See https://{host}/code/.", f"<https://{host}/code>"):
        expect(session_links.find(text) == [], f"guard ignores prose: {text[:32]!r}")


def check_release_notice_parsing() -> None:
    """Pin and tag parsing, without the network."""
    pin = release_notice.pinned_version
    expect(pin("_commit: v0.3.0\n_src_path: x\n") == ("v0.3.0", (0, 3, 0)), "notice reads a release pin")
    expect(pin("_commit: 'v0.3.0-2-gabc123'\n") == ("v0.3.0-2-gabc123", (0, 3, 0)), "notice reads a pin after a tag")
    expect(pin("_commit: abc123def\n") is None, "notice skips a bare commit pin")
    expect(pin("_src_path: x\n") is None, "notice skips a missing pin")
    tags = "a\trefs/tags/v0.9.0\nb\trefs/tags/v0.10.0\nc\trefs/tags/v1.0.0-rc1\nd\trefs/tags/other\n"
    expect(release_notice.newest_release(tags) == ("v0.10.0", (0, 10, 0)),
           "notice picks the highest release tag, numerically, ignoring others")
    action = (ROOT / ".github/actions/standards-check/action.yml").read_text()
    step = action.split("release_notice.py")[0].rsplit("- shell:", 1)[1]
    expect("continue-on-error: true" in step, "release notice step cannot fail the job")


def run_notice(repo: Path, remote: str, summary: Path) -> tuple[int, str]:
    """Run the release notice as the action does, with a job summary file."""
    env = {**os.environ, "GITHUB_STEP_SUMMARY": str(summary)}
    out = subprocess.run([sys.executable, str(ROOT / "scripts/release_notice.py"), str(repo), "--remote", remote],
                         capture_output=True, text=True, env=env)
    return out.returncode, out.stdout


def check_hook_python(tmp: Path) -> None:
    """The hook's wrapper uses the first python3, python or py -3 that runs Python 3, else skips."""
    hooks = tmp / "hooks"
    hooks.mkdir()
    shutil.copy(ROOT / "template/.githooks/pre-push", hooks / "pre-push")
    (hooks / "pre_push.py").write_text("import sys\nprint('ran', ' '.join(sys.argv[1:]))\n")
    stubs = tmp / "stubs"
    stubs.mkdir()

    def stub(name: str, body: str) -> None:
        (stubs / name).write_text("#!/bin/sh\n" + body + "\n")
        (stubs / name).chmod(0o755)

    def hook() -> subprocess.CompletedProcess:
        env = {**os.environ, "PATH": f"{stubs}{os.pathsep}{os.environ['PATH']}"}
        return subprocess.run(["sh", str(hooks / "pre-push"), "origin", "url"], capture_output=True, text=True,
                              env=env, stdin=subprocess.DEVNULL)

    # An app store alias: found on PATH, but only prints how to install Python.
    stub("python3", "echo 'Python was not found; install it from the store.' >&2\nexit 9009")
    stub("python", "exit 1")  # a Python 2: the version test exits 1
    stub("py", f'[ "$1" = "-3" ] || exit 2\nshift\nexec "{sys.executable}" "$@"')
    out = hook()
    expect(out.returncode == 0 and out.stdout.strip() == "ran origin url",
           "hook skips a store stub and a Python 2 and runs py -3")
    stub("py", "exit 9009")
    out = hook()
    expect(out.returncode == 0 and "did not run" in out.stderr and "ran" not in out.stdout,
           "hook skips with a warning when no candidate runs Python 3")


def check_pre_push(tmp: Path, project: Path) -> None:
    """Install the rendered project's hook in a fresh clone and push through it."""
    hooks = project / ".githooks"
    expect(os.access(hooks / "pre-push", os.X_OK), "rendered .githooks/pre-push is executable")
    for name, source in (("pre_push.py", "pre_push.py"), ("session_links.py", "session_links.py")):
        copy = hooks / name
        expect(copy.is_file() and not copy.is_symlink() and copy.read_text() == (ROOT / "scripts" / source).read_text(),
               f"rendered .githooks/{name} is a copy of scripts/{source}")
    expect(os.path.samefile(ROOT / ".githooks/pre-push", ROOT / "template/.githooks/pre-push"),
           "this repo uses the template's hook")

    fake_id = "0" + "A1b2C3d4E5f6G7h8J9"
    link = f"https://{'claude' + '.ai'}/code/session_{fake_id}"
    remote = tmp / "hook-remote.git"
    work = tmp / "hook-work"
    subprocess.run(["git", "init", "--quiet", "--bare", str(remote)], check=True)
    shutil.copytree(project, work)
    git = ["git", *GIT_ID, "-C", str(work)]

    def run(*args: str, check: bool = True) -> subprocess.CompletedProcess:
        return subprocess.run([*git, *args], capture_output=True, text=True, check=check)

    def commit(message: str, path: str = "notes.md", text: str = "x\n") -> None:
        (work / path).parent.mkdir(parents=True, exist_ok=True)
        (work / path).write_text(text)
        run("add", "-A")
        run("commit", "--quiet", "-m", message)

    run("init", "--quiet", "-b", "main")
    (work / ".git/hooks/pre-commit").write_text("#!/bin/sh\n")
    out = subprocess.run([sys.executable, ".githooks/pre_push.py", "--install"], cwd=work, capture_output=True, text=True)
    expect("left as is" in out.stdout and run("config", "--get", "core.hooksPath", check=False).stdout == "",
           "install leaves a clone with its own hooks alone")
    (work / ".git/hooks/pre-commit").unlink()
    subprocess.run([sys.executable, ".githooks/pre_push.py", "--install"], cwd=work, capture_output=True, check=True)
    expect(run("config", "--get", "core.hooksPath").stdout.strip() == ".githooks", "install sets core.hooksPath")
    no_git = subprocess.run([sys.executable, ".githooks/pre_push.py", "--install"], cwd=work, capture_output=True,
                            text=True, env={**os.environ, "PATH": str(tmp / "no-such-dir")})
    expect(no_git.returncode == 0 and "skipped" in no_git.stdout, "install never fails, even without git")
    task = yaml.safe_load((ROOT / "copier.yml").read_text())["_tasks"]
    expect(task == [["{{ _copier_python }}", ".githooks/pre_push.py", "--install"]],
           "copier task runs install with Copier's own Python, without a shell")
    run("remote", "add", "origin", str(remote))
    commit("Initial commit", "README.md", "demo\n")
    expect(run("push", "--quiet", "origin", "main", check=False).returncode == 0, "hook lets a clean push through")

    run("checkout", "--quiet", "-b", "feature")
    commit(f"Add notes\n\nSee {link}")
    commit("Remove the link", "notes.md", "y\n")
    out = run("push", "--quiet", "origin", "feature", check=False)
    expect(out.returncode != 0 and "commit message" in out.stderr and "git reset --soft" in out.stderr,
           "hook blocks a new branch whose earlier commit has a link in its message")
    expect(link not in out.stderr, "hook does not print the matched text")
    expect(run("ls-remote", "origin", "feature").stdout == "", "nothing reached the remote")
    base = run("rev-parse", "main").stdout.strip()
    run("reset", "--quiet", "--soft", base)
    run("commit", "--quiet", "-m", "Add notes")
    expect(run("push", "--quiet", "origin", "feature", check=False).returncode == 0, "push works after the rewrite")

    commit("Add a doc", "docs/a.md", f"see {link}\n")
    out = run("push", "--quiet", "origin", "feature", check=False)
    expect(out.returncode != 0 and "docs/a.md" in out.stderr, "hook blocks a link added in a file")
    run("reset", "--quiet", "--hard", "origin/feature")
    commit(f"Add {link}")
    out = run("push", "--quiet", "origin", "feature", check=False)
    short = run("rev-parse", "--short", "HEAD").stdout.strip()
    expect(out.returncode != 0 and f"{short}: AI platform link in commit message" in out.stderr,
           "hook names a commit-message hit by its short SHA")
    expect(link not in out.stderr and fake_id not in out.stderr and "Add " not in out.stderr,
           "hook does not print a subject that holds the matched text")
    run("reset", "--quiet", "--hard", "origin/feature")
    commit("Add a note", f"notes/session_{fake_id}.md", f"see {link}\n")
    out = run("push", "--quiet", "origin", "feature", check=False)
    expect(out.returncode != 0 and "a file whose path holds a link or id" in out.stderr and fake_id not in out.stderr,
           "hook does not print a file path that holds the matched text")
    run("reset", "--quiet", "--hard", "origin/feature")
    commit("Update rules", ".standards/rules/core.md", f"quoted: {link}\n")
    expect(run("push", "--quiet", "origin", "feature", check=False).returncode == 0,
           "hook skips generated rule files")
    commit(f"Remove\n\nmore: {link}", "notes.md", "z\n")
    expect(run("push", "--quiet", "--no-verify", "origin", "feature", check=False).returncode == 0,
           "--no-verify skips the hook")
    expect(run("push", "--quiet", "origin", ":feature", check=False).returncode == 0, "deleting a branch is not blocked")


PRETTIER_VERSION = "3.10.2"  # used through npx when prettier is not on PATH


def check_prettier(dest: Path) -> None:
    """Generated files are Prettier-clean with default settings (ADR-0013)."""
    if shutil.which("prettier"):
        prettier = ["prettier"]
    elif shutil.which("npx"):
        prettier = ["npx", "--yes", f"prettier@{PRETTIER_VERSION}"]
    else:
        expect(not os.environ.get("CI"), "prettier or npx available in CI")
        print("  note neither prettier nor npx found; skipping the formatting check")
        return
    result = subprocess.run([*prettier, "--check", "--no-config", "--no-editorconfig", "."],
                            cwd=dest, capture_output=True, text=True)
    unclean = [l.removeprefix("[warn] ") for l in result.stdout.splitlines() + result.stderr.splitlines()
               if l.startswith("[warn] ") and not l.startswith("[warn] Code style")]
    expect(result.returncode == 0, f"generated files are Prettier-clean: {unclean or result.stderr.strip()}")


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

    print("registry schema")
    check_registry_schema()

    print("session-link guard")
    check_session_links()

    print("release notice")
    check_release_notice_parsing()

    if os.name != "nt":
        print("pre-push python lookup")
        with tempfile.TemporaryDirectory() as tmp:
            check_hook_python(Path(tmp))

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
                      stacks=[], optional_rules=[], ai_assisted=False, skip_branches=["gh-pages", "release/*"]),
    }
    today = dt.date(2026, 12, 4)
    with tempfile.TemporaryDirectory() as tmp:
        untracked = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--others", "--exclude-standard"],
                                   capture_output=True, text=True).stdout
        if untracked.strip():
            print("  note untracked files are not tested; `git add -N` them first")
        src = source_clone(Path(tmp), "source", tag=f"v{version}")
        propose_skill = (ROOT / "skills/propose-standard/SKILL.md").read_text()
        for name, answers in cases.items():
            print(f"render {name}")
            dest = Path(tmp) / name
            render(src, f"v{version}", dest, **answers)
            result = standards_check.run(dest, today)
            expect(result["errors"] == 0, f"check passes: {[f['message'] for f in result['findings'] if f['level'] == 'error']}")
            rules = sorted(p.name for p in (dest / ".standards/rules").iterdir())
            print(f"         rules: {rules}")
            has_ci = (dest / ".github/workflows/standards.yml").exists()
            expect(has_ci == (answers["visibility"] != "local-only"), f"CI workflow present: {has_ci}")
            has_guard = (dest / ".github/workflows/no-session-links.yml").exists()
            expect(has_guard == has_ci, f"session-link guard workflow present with CI: {has_guard}")
            manifest = (dest / ".standards/manifest.yaml").read_text()
            expected_via = "standards" if name in ("public-personal", "no-ai") else "bboard"
            expect((dest / "CLAUDE.md").exists() == answers.get("ai_assisted", True), "CLAUDE.md only when AI-assisted")
            settings_path = dest / ".claude/settings.json"
            expect(settings_path.exists() == answers.get("ai_assisted", True), ".claude/settings.json only when AI-assisted")
            if settings_path.exists():
                perms = json.loads(settings_path.read_text())["permissions"]
                guard = "ask" if answers["confidentiality"] == "client" else "deny"
                expect(list(perms) == [guard] and "Edit(/.claude/settings*.json)" in perms[guard],
                       f"agent config guarded by {guard}: {sorted(perms)}")
                expect("## How changes land here" in (dest / "CLAUDE.md").read_text(), "CLAUDE.md has 'How changes land here'")
            index = (dest / ".standards/rules/README.md").read_text()
            imports = sorted(l[1:] for l in index.splitlines() if l.startswith("@"))
            expect(imports == [r for r in rules if r != "README.md"], f"index imports every rule file: {imports}")
            expect(f"propose_via: {expected_via}" in manifest, f"propose_via {expected_via}")
            expect(f"- **`{expected_via}`**" in propose_skill, f"propose-standard routes propose_via {expected_via}")
            recorded = yaml.safe_load((dest / ".copier-answers.yml").read_text())
            expect(all(recorded.get(k) == v for k, v in answers.items()) and recorded.get("_commit") == f"v{version}",
                   f"answers file reads back as YAML: {recorded}")
            check_prettier(dest)
            if has_ci:
                triggers = yaml.safe_load((dest / ".github/workflows/standards.yml").read_text())[True]  # `on` reads as true
                skip = answers.get("skip_branches", [])
                push = {"branches-ignore": skip} if skip else {"branches": ["**"]}
                expect(triggers.get("push") == push and "pull_request" in triggers and "schedule" in triggers,
                       f"standards runs on pull requests, the schedule and pushes {push}: {triggers}")

        print("CI pin")
        workflow = ".github/workflows/standards.yml"
        action = "tehdarthvid/suna-standards/.github/actions/standards-check@"
        pinned = (Path(tmp) / "public-personal" / workflow).read_text()
        expect(f"{action}v{version}\n" in pinned, f"release tag pins to standards-check@v{version}")
        guard_workflow = ".github/workflows/no-session-links.yml"
        guard_action = "tehdarthvid/suna-standards/.github/actions/no-session-links@"
        guard = (Path(tmp) / "public-personal" / guard_workflow).read_text()
        expect(f"{guard_action}v{version}\n" in guard, f"release tag pins no-session-links@v{version}")
        doc = "https://github.com/tehdarthvid/suna-standards/blob/{}/docs/registry.md\n"
        manifest_file = ".standards/manifest.yaml"
        linked = (Path(tmp) / "public-personal" / manifest_file).read_text()
        expect(doc.format(f"v{version}") in linked, f"release tag links registry doc at v{version}")
        sources = {
            "untagged commit": source_clone(Path(tmp), "source-untagged"),
            "commit after a tag": source_clone(Path(tmp), "source-after-tag", tag=f"v{version}", commits_after_tag=1),
        }
        for label, other in sources.items():
            dest = Path(tmp) / f"pin-{other.name}"
            render(other, "HEAD", dest, **cases["public-personal"])
            commit = (dest / ".copier-answers.yml").read_text()
            pin = (dest / workflow).read_text()
            expect(f"{guard_action}main\n" in (dest / guard_workflow).read_text(), f"{label} pins no-session-links@main")
            expect(f"{action}main\n" in pin,
                   f"{label} pins to standards-check@main ({[l for l in commit.splitlines() if '_commit' in l]})")
            expect(doc.format("main") in (dest / manifest_file).read_text(), f"{label} links registry doc at main")

        print("pre-push hook")
        check_pre_push(Path(tmp), Path(tmp) / "public-personal")

        print("release notice on a rendered project")
        dest = Path(tmp) / "public-personal"
        summary = Path(tmp) / "summary.md"
        code, out = run_notice(dest, str(src), summary)
        expect(code == 0 and "::warning" not in out and not summary.exists(), f"no notice on the newest release: {out.strip()}")
        major, minor, _ = (int(x) for x in version.split("."))
        newer = f"v{major}.{minor + 1}.0"
        subprocess.run(["git", *GIT_ID, "-C", str(src), "tag", newer], check=True)
        code, out = run_notice(dest, str(src), summary)
        expect(code == 0 and f"::warning title=Standards update available::suna-standards {newer} is available; "
               f"this repo is on v{version}." in out, f"notice warns of {newer}: {out.strip()}")
        expect(summary.exists() and newer in summary.read_text(), "notice adds a job summary line")
        code, out = run_notice(dest, str(Path(tmp) / "no-such-remote"), summary)
        expect(code == 0 and "skipped" in out, f"notice skips when tags cannot be read: {out.strip()}")
        code, out = run_notice(Path(tmp) / "no-such-project", str(src), summary)
        expect(code == 0 and "skipped" in out, f"notice skips without copier answers: {out.strip()}")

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
        expect(len(standards_check.expected_agent_config_rules()) >= 5, "agent-config rules read from the template")
        settings = dest / ".claude/settings.json"
        data = json.loads(settings.read_text())
        data["permissions"]["deny"] = data["permissions"]["deny"][1:]
        settings.write_text(json.dumps(data))
        checks = [(f["level"], f["check"]) for f in standards_check.run(dest, today)["findings"]]
        expect(("warn", "agent-config") in checks, "dropped deny rule on agent config warns")
        expect(("error", "agent-config") not in checks, "agent-config does not fail yet (ADR-0007)")
        settings.unlink()
        checks = [(f["level"], f["check"]) for f in standards_check.run(dest, today)["findings"]]
        expect(("warn", "agent-config") in checks, "missing .claude/settings.json warns")

        print("skip branches")
        dest = Path(tmp) / "no-ai"
        manifest = yaml.safe_load((dest / ".standards/manifest.yaml").read_text())
        expect(manifest.get("skip_branches") == cases["no-ai"]["skip_branches"], "manifest records skip_branches")
        for branch, level in (("main", "info"), ("gh-pages", "error"), ("release/1.0", "error"), ("release/1/x", "info")):
            checks = [(f["level"], f["check"]) for f in standards_check.run(dest, today, default=branch)["findings"]]
            expect((level, "skip-branches") in checks, f"default branch {branch}: skip-branches {level}")
        public = yaml.safe_load((Path(tmp) / "public-personal/.standards/manifest.yaml").read_text())
        expect(public.get("skip_branches") == [], "manifest records an empty skip_branches by default")

    print(f"{len(FAILURES)} failure(s)")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
