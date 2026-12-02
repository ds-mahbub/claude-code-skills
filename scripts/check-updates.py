#!/usr/bin/env python3
"""Report how far each pinned tool in install.sh is behind upstream.

Usage:  python3 scripts/check-updates.py [--markdown FILE]
Exit:   0 every pin is current; 10 updates worth reviewing; 1 a lookup failed.
It never changes a pin: review the diff first (see MAINTAINING.md), then bump it.
GitHub lookups use GITHUB_TOKEN, else GH_TOKEN, else the `gh` CLI's login, to avoid the
unauthenticated rate limit.
"""

from __future__ import annotations

import functools
import json
import os
import pathlib
import re
import subprocess
import sys
import urllib.request
from collections.abc import Callable
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent


def github_token() -> str | None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        return token
    try:
        found = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10, check=True)
    except (OSError, subprocess.SubprocessError):
        return None
    return found.stdout.strip() or None


TOKEN = github_token()
UPDATES, FAILED = 10, 1
COMPARE_FILE_LIMIT = 300  # GitHub lists at most 300 changed files per comparison

# Display name, pin prefix in install.sh, folder that gets installed ("" = whole repo).
SKILL_REPOS = [
    ("awesome-design-md", "DESIGN_MD", ""),
    ("impeccable", "IMPECCABLE", "plugin/skills/impeccable/"),
    ("taste-skill", "TASTE", "skills/taste-skill/"),
    ("web-design-guidelines", "VERCEL", "skills/web-design-guidelines/"),
]

# pinned, latest, status, diff link, needs review
Result = tuple[str, str, str, str, bool]


def get(url: str) -> Any:
    headers = {"User-Agent": "claude-code-skills-check-updates", "Accept": "application/vnd.github+json"}
    if TOKEN and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as resp:
        return json.load(resp)


def slug(repo_url: str) -> str:
    return re.sub(r"^https://github\.com/|\.git$", "", repo_url)


def check_repo(repo_url: str, sha: str, folder: str) -> Result:
    """Compare a pinned commit with the default branch, counting only installed files."""
    repo = slug(repo_url)
    head = get(f"https://api.github.com/repos/{repo}/commits/HEAD")["sha"]
    if head == sha:
        return sha[:7], head[:7], "current", "", False
    data = get(f"https://api.github.com/repos/{repo}/compare/{sha}...{head}")
    files = [f["filename"] for f in data.get("files", [])]
    link = f"https://github.com/{repo}/compare/{sha[:12]}...{head[:12]}"
    behind = f"{data['ahead_by']} commits behind"
    if folder and len(files) >= COMPARE_FILE_LIMIT:
        return sha[:7], head[:7], f"{behind}, check installed files", link, True
    if any(name.startswith(folder) for name in files):
        return sha[:7], head[:7], f"{behind}, installed files changed", link, True
    return sha[:7], head[:7], f"{behind}, installed files unchanged", link, False


def check_ecc(pins: dict[str, str]) -> Result:
    """ECC ships as tagged releases; compare the pinned version with the newest tag."""
    repo = slug(pins["ECC_REPO"])
    tags = [t["name"] for t in get(f"https://api.github.com/repos/{repo}/tags?per_page=100")]
    releases = [t for t in tags if re.fullmatch(r"v\d+\.\d+\.\d+", t)]
    newest = max(releases, key=lambda t: tuple(int(n) for n in t[1:].split(".")))
    pinned = "v" + pins["ECC_VERSION"]
    if newest == pinned:
        return pinned, newest, "current", "", False
    return pinned, newest, "new release", f"https://github.com/{repo}/compare/{pinned}...{newest}", True


def check_npm(spec: str) -> Result:
    name, _, pinned = spec.rpartition("@")
    latest = get(f"https://registry.npmjs.org/{name}/latest")["version"]
    if latest == pinned:
        return pinned, latest, "current", "", False
    return pinned, latest, "newer version", f"https://www.npmjs.com/package/{name}?activeTab=versions", True


def check_pypi(spec: str) -> Result:
    match = re.fullmatch(r"([A-Za-z0-9_.-]+)(\[[^\]]*\])?==(.+)", spec)
    if not match:
        raise ValueError(f"unexpected package spec {spec!r}")
    name, pinned = match.group(1), match.group(3)
    latest = get(f"https://pypi.org/pypi/{name}/json")["info"]["version"]
    if latest == pinned:
        return pinned, latest, "current", "", False
    return pinned, latest, "newer version", f"https://pypi.org/project/{name}/#history", True


def build_checks(pins: dict[str, str]) -> list[tuple[str, Callable[[], Result]]]:
    checks: list[tuple[str, Callable[[], Result]]] = [("ECC (plugin + rule packs)", functools.partial(check_ecc, pins))]
    for name, prefix, folder in SKILL_REPOS:
        checks.append((name, functools.partial(check_repo, pins[prefix + "_REPO"], pins[prefix + "_SHA"], folder)))
    checks.append(("Playwright MCP", functools.partial(check_npm, pins["PLAYWRIGHT_MCP"])))
    checks.append(("graphify", functools.partial(check_pypi, pins["GRAPHIFY_SPEC"])))
    return checks


def main() -> None:
    if len(sys.argv) == 3 and sys.argv[1] == "--markdown":
        out: pathlib.Path | None = pathlib.Path(sys.argv[2])
    elif len(sys.argv) == 1:
        out = None
    else:
        sys.exit(__doc__)

    pins = dict(re.findall(r'^([A-Z0-9_]+)="([^"]*)"', (ROOT / "install.sh").read_text(), re.M))
    rows, needs_review, failed = [], False, False
    for name, check in build_checks(pins):
        try:
            pinned, latest, status, link, review = check()
        except Exception as exc:  # report every tool, then fail at the end
            pinned, latest, status, link, review, failed = "", "", f"lookup failed: {exc}", "", False, True
        needs_review |= review
        diff = f" ([diff]({link}))" if link else ""
        rows.append(f"| {name} | `{pinned}` | `{latest}` | {status}{diff} |")

    report = "\n".join([
        "| Tool | Pinned | Latest | Status |",
        "|---|---|---|---|",
        *rows,
        "",
        "Pins never move automatically. Before bumping one, review its diff as described in "
        "[MAINTAINING.md](https://github.com/ds-mahbub/claude-code-skills/blob/main/MAINTAINING.md#updating-a-pin).",
    ])
    print(report)
    if out:
        out.write_text(report + "\n")
    sys.exit(FAILED if failed else UPDATES if needs_review else 0)


if __name__ == "__main__":
    main()
