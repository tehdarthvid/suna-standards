#!/usr/bin/env python3
"""Tell a project when a newer standards release exists than the one it is pinned to.

Reads the project's template version (`_commit` in `.copier-answers.yml`) and the release tags
(`vX.Y.Z`) of the public standards repo, read with `git ls-remote` and no token. If a newer release
exists, it prints a GitHub `::warning` annotation and, when `GITHUB_STEP_SUMMARY` is set, adds a line
to the job summary.

Best effort (ADR-0011): no network, an unknown version or any other problem is a soft skip. It
always exits 0, so a new release never blocks a pull request.

Only uses the standard library, so it runs before the check's dependencies are installed.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REMOTE = "https://github.com/tehdarthvid/suna-standards"
RELEASE_TAG = re.compile(r"v(\d+)\.(\d+)\.(\d+)")
# `_commit` is `vX.Y.Z` for a release, `vX.Y.Z-N-gSHA` for a commit after one, or a bare commit id.
PINNED = re.compile(r"v(\d+)\.(\d+)\.(\d+)(?:-\d+-g[0-9a-f]+)?")
COMMIT_LINE = re.compile(r"""^_commit:\s*['"]?([^'"\s#]+)""", re.M)
TIMEOUT = 20


def pinned_version(answers_text: str) -> tuple[str, tuple[int, int, int]] | None:
    """('v0.3.0', (0, 3, 0)) from the copier answers, or None when the pin is not a release."""
    match = COMMIT_LINE.search(answers_text)
    if not match:
        return None
    pin = PINNED.fullmatch(match.group(1))
    if not pin:
        return None
    return match.group(1), tuple(int(x) for x in pin.groups())


def newest_release(ls_remote_output: str) -> tuple[str, tuple[int, int, int]] | None:
    """The highest `vX.Y.Z` tag in `git ls-remote --tags` output; pre-release and other tags are ignored."""
    best = None
    for line in ls_remote_output.splitlines():
        ref = line.split("\t")[-1].strip()
        if ref.endswith("^{}"):
            ref = ref[:-3]
        tag = ref.removeprefix("refs/tags/")
        match = RELEASE_TAG.fullmatch(tag)
        if match:
            version = tuple(int(x) for x in match.groups())
            if best is None or version > best[1]:
                best = (tag, version)
    return best


def list_tags(remote: str) -> str:
    """Run `git ls-remote` from an empty folder, so no repo config (such as a checkout's token) applies."""
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    with tempfile.TemporaryDirectory() as empty:
        return subprocess.run(["git", "ls-remote", "--tags", "--refs", remote], cwd=empty, env=env,
                              capture_output=True, text=True, timeout=TIMEOUT, check=True).stdout


def notice(repo: Path, remote: str) -> tuple[str, str]:
    """(level, message): level is 'warning' when a newer release exists, else 'skip' or 'ok'."""
    answers = repo / ".copier-answers.yml"
    try:
        pinned = pinned_version(answers.read_text(encoding="utf-8"))
    except OSError:
        return "skip", f"No {answers.name}; release check skipped."
    if pinned is None:
        return "skip", "Template pin is not a release (vX.Y.Z); release check skipped."
    try:
        newest = newest_release(list_tags(remote))
    except (OSError, subprocess.SubprocessError) as exc:
        return "skip", f"Could not read the standards release tags ({type(exc).__name__}); release check skipped."
    if newest is None:
        return "skip", "No standards release tags found; release check skipped."
    if newest[1] > pinned[1]:
        return "warning", (f"suna-standards {newest[0]} is available; this repo is on {pinned[0]}. "
                           "Update with `copier update --trust` when the repo is ready.")
    return "ok", f"suna-standards {pinned[0]} is the newest release."


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo", nargs="?", default=".", help="project root (default: current folder)")
    parser.add_argument("--remote", default=REMOTE, help="where to read release tags (default: the public repo)")
    args = parser.parse_args(argv)
    try:
        level, message = notice(Path(args.repo), args.remote)
        if level == "warning":
            print(f"::warning title=Standards update available::{message}")
            summary = os.environ.get("GITHUB_STEP_SUMMARY")
            if summary:
                with open(summary, "a", encoding="utf-8") as out:
                    out.write(f"- {message}\n")
        else:
            print(f"release-notice: {message}")
    except Exception as exc:  # never fail the job
        print(f"release-notice: skipped ({type(exc).__name__}: {exc})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
