#!/usr/bin/env python3
"""Find AI session links and ids in pull request text (rule core.no-claude-links, ADR-0008).

Reads only pull request metadata (title, body, commit messages), never repository files, so the
rule text, this script and the workflow cannot trip it.

In CI (the `no-session-links` action): reads the pull request from GITHUB_EVENT_PATH and its commit
messages from the API (GITHUB_REPOSITORY, GITHUB_TOKEN, GITHUB_API_URL), prints a `::warning::` for
each kind of hit and where it is, and exits 1. The workflow is not a required check, so this warns
without blocking the merge. Matched text is never printed: the log of a public repo is public too.

Locally, for the read-back step: `session_links.py FILE...` or `... | session_links.py -` scans text,
for example the output of `gh pr view --json title,body,commits`.

Exit code: 1 if anything matches, else 0. Standard library only.
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request

# Deliberately narrow, so prose that names a prefix (a backticked `chan_`, `session_id`) does not
# match. Real ids are a prefix plus a long run of id characters. Extend here, and only here.
PATTERNS = {
    # Any claude.ai URL, including the generic footer's link to the code product: the platform appends it,
    # and once saved it stays in the description's edit history like a session link. Only a URL with a
    # scheme matches, so prose that names the host or a path in backticks does not.
    "AI platform link": re.compile(r"https?://(?:www\.)?claude\.ai/[\w-]", re.I),
    "session trailer": re.compile(r"^[ \t]*claude-session[ \t]*:", re.I | re.M),
    "session, project or thread id": re.compile(r"\b(?:session|chan|cmsg)_[0-9A-Za-z]{16,}"),
}


def find(text: str) -> list[str]:
    """The kinds of link or id found in `text`, in PATTERNS order."""
    return [kind for kind, pattern in PATTERNS.items() if pattern.search(text or "")]


def pull_request_texts() -> list[tuple[str, str]]:
    """(where, text) for the pull request in the current GitHub Actions event."""
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f:
        pr = json.load(f)["pull_request"]
    texts = [("title", pr.get("title") or ""), ("description", pr.get("body") or "")]
    api = os.environ.get("GITHUB_API_URL", "https://api.github.com")
    url = f"{api}/repos/{os.environ['GITHUB_REPOSITORY']}/pulls/{pr['number']}/commits?per_page=100"
    headers = {"Accept": "application/vnd.github+json", "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
    page = 1
    while True:
        with urllib.request.urlopen(urllib.request.Request(f"{url}&page={page}", headers=headers)) as r:
            commits = json.load(r)
        texts += [(f"commit {c['sha'][:7]}", c["commit"]["message"]) for c in commits]
        if len(commits) < 100:
            return texts
        page += 1


def main(argv: list[str]) -> int:
    if argv:
        texts = [(name, sys.stdin.read() if name == "-" else open(name, encoding="utf-8").read()) for name in argv]
        ci = False
    else:
        texts = pull_request_texts()
        ci = True
    hits = [(where, kind) for where, text in texts for kind in find(text)]
    for where, kind in hits:
        message = f"{kind} in the pull request {where}. Remove it (rule core.no-claude-links)."
        print(f"::warning title=AI session link::{message}" if ci else message)
    if not hits:
        print("No AI session links or ids found.")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
