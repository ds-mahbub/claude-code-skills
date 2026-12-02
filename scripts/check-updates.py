#!/usr/bin/env python3
"""Report how far each pinned tool in install.sh is behind upstream.

Usage:  python3 scripts/check-updates.py [--markdown FILE]
Exit:   0 every pin is current; 10 updates worth reviewing; 1 a lookup failed.
It never changes a pin: review the diff first (see MAINTAINING.md), then bump it.
New releases qualify only once they are MIN_AGE_DAYS old, so brand-new (possibly
compromised) releases never raise an update on their own.
GitHub lookups use GITHUB_TOKEN, else GH_TOKEN, else the `gh` CLI's login, to avoid the
unauthenticated rate limit.
"""

from __future__ import annotations

import datetime as dt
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
UPDATES, FAILED = 10, 1
MIN_AGE_DAYS = 7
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


def get(url: str) -> Any:
    headers = {"User-Agent": "claude-code-skills-check-updates", "Accept": "application/vnd.github+json"}
    if TOKEN and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as resp:
        return json.load(resp)


def age_days(timestamp: str) -> int:
    published = dt.datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    return (dt.datetime.now(dt.timezone.utc) - published).days  # noqa: UP017 (dt.UTC needs Python 3.11)


def version_key(version: str) -> tuple[int, ...] | None:
    """Numeric releases only; pre-releases (rc, a, b, dev) are never pinned."""
    return tuple(int(n) for n in version.split(".")) if re.fullmatch(r"\d+(\.\d+)*", version) else None


def pick_version(pinned: str, published: dict[str, str], latest: str) -> Result:
    """Given version -> publish time, report the newest release old enough to pin."""
    pin_key = version_key(pinned) or ()
    newer = sorted(
        (v for v in published if (version_key(v) or ()) > pin_key and version_key(v)),
        key=lambda v: version_key(v) or (),
        reverse=True,
    )
    latest_label = f"{latest} ({age_days(published[latest])}d)" if latest in published else latest
    if not newer:
        return pinned, latest_label, "current", "", False
    eligible = [v for v in newer if age_days(published[v]) >= MIN_AGE_DAYS]
    if eligible:
        return pinned, latest_label, f"{eligible[0]} is old enough to review", "", True
    return pinned, latest_label, f"newer releases are under {MIN_AGE_DAYS} days old; wait", "", False


def slug(repo_url: str) -> str:
    return re.sub(r"^https://github\.com/|\.git$", "", repo_url)


def check_repo(repo_url: str, sha: str, folder: str) -> Result:
    """Compare a pinned commit with the newest commit old enough to pin, counting only installed files."""
    repo = slug(repo_url)
    head_data = get(f"https://api.github.com/repos/{repo}/commits/HEAD")
    head_label = f"{head_data['sha'][:7]} ({age_days(head_data['commit']['committer']['date'])}d)"
    now = dt.datetime.now(dt.timezone.utc)  # noqa: UP017 (dt.UTC needs Python 3.11)
    cutoff = (now - dt.timedelta(days=MIN_AGE_DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    target = get(f"https://api.github.com/repos/{repo}/commits?until={cutoff}&per_page=1")[0]["sha"]
    current = "current" if head_data["sha"] == sha else f"current; newer commits are under {MIN_AGE_DAYS} days old"
    if target == sha:
        return sha[:7], head_label, current, "", False
    data = get(f"https://api.github.com/repos/{repo}/compare/{sha}...{target}")
    if data["status"] in ("behind", "identical"):  # the pin is already newer than the eligible commit
        return sha[:7], head_label, current, "", False
    files = [f["filename"] for f in data.get("files", [])]
    link = f"https://github.com/{repo}/compare/{sha[:12]}...{target[:12]}"
    behind = f"{data['ahead_by']} commits behind {target[:7]} (newest commit {MIN_AGE_DAYS}+ days old)"
    if folder and len(files) >= COMPARE_FILE_LIMIT:
        return sha[:7], head_label, f"{behind}, check installed files", link, True
    if any(name.startswith(folder) for name in files):
        return sha[:7], head_label, f"{behind}, installed files changed", link, True
    return sha[:7], head_label, f"{behind}, installed files unchanged", link, False


def check_ecc(pins: dict[str, str]) -> Result:
    """ECC ships as tagged releases; consider tags newer than the pin, newest first."""
    repo = slug(pins["ECC_REPO"])
    pinned = pins["ECC_VERSION"]
    tags = [t["name"] for t in get(f"https://api.github.com/repos/{repo}/tags?per_page=100")]
    newer = sorted(
        (t[1:] for t in tags if t.startswith("v") and (version_key(t[1:]) or ()) > (version_key(pinned) or ())),
        key=lambda v: version_key(v) or (),
        reverse=True,
    )
    published = {
        v: get(f"https://api.github.com/repos/{repo}/commits/v{v}")["commit"]["committer"]["date"] for v in newer[:5]
    }
    result = pick_version(pinned, published, newer[0] if newer else pinned)
    link = f"https://github.com/{repo}/compare/v{pinned}...v{newer[0]}" if newer else ""
    return result[0], result[1], result[2], link, result[4]


def check_npm(spec: str) -> Result:
    name, _, pinned = spec.rpartition("@")
    doc = get(f"https://registry.npmjs.org/{name}")
    published = {v: t for v, t in doc["time"].items() if v in doc.get("versions", {})}
    result = pick_version(pinned, published, doc["dist-tags"]["latest"])
    link = f"https://www.npmjs.com/package/{name}?activeTab=versions" if result[2] != "current" else ""
    return result[0], result[1], result[2], link, result[4]


def check_pypi(spec: str) -> Result:
    match = re.fullmatch(r"([A-Za-z0-9_.-]+)(\[[^\]]*\])?==(.+)", spec)
    if not match:
        raise ValueError(f"unexpected package spec {spec!r}")
    name, pinned = match.group(1), match.group(3)
    doc = get(f"https://pypi.org/pypi/{name}/json")
    published = {
        v: files[0]["upload_time_iso_8601"]
        for v, files in doc["releases"].items()
        if files and not all(f.get("yanked") for f in files)
    }
    result = pick_version(pinned, published, doc["info"]["version"])
    link = f"https://pypi.org/project/{name}/#history" if result[2] != "current" else ""
    return result[0], result[1], result[2], link, result[4]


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
        "| Tool | Pinned | Latest (age) | Status |",
        "|---|---|---|---|",
        *rows,
        "",
        f"Only releases at least {MIN_AGE_DAYS} days old qualify. Pins never move automatically: before bumping one, "
        "review its diff as described in "
        "[MAINTAINING.md](https://github.com/ds-mahbub/claude-code-skills/blob/main/MAINTAINING.md#updating-a-pin).",
    ])
    print(report)
    if out:
        out.write_text(report + "\n")
    sys.exit(FAILED if failed else UPDATES if needs_review else 0)


if __name__ == "__main__":
    main()
