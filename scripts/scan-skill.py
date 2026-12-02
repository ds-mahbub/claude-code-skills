#!/usr/bin/env python3
"""Scan a skill folder before pinning it. It flags things for a person to read; it doesn't decide.

Usage: python3 scripts/scan-skill.py <folder>
Exit:  1 if hidden Unicode is found (always a reason to stop), otherwise 0.
"""

from __future__ import annotations

import collections
import os
import pathlib
import re
import sys

HIDDEN = re.compile("[​-‏‪-‮⁠-⁤⁦-⁩﻿]|[\U000e0000-\U000e007f]")
INSTRUCTION = re.compile(
    r"ignore (all|any|the )?(previous|prior|above) (instructions|rules)|disregard (all|previous|your)"
    r"|system prompt|you are now|do not (tell|reveal|mention)|exfiltrat|send (it|them|the \w+) to https?://",
    re.I,
)
COMMAND = re.compile(
    r"\b(curl|wget|bash -c|sh -c|rm -rf|chmod|sudo|eval|exec|npx|pip install|npm (i|install))\b"
    r"|<script|javascript:|base64,",
    re.I,
)
COMMENT = re.compile(r"<!--(.*?)-->", re.S)
URL = re.compile(r"https?://([^/\s)\]>\"'`]+)")
TEXT = {".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".sh", ".py", ".js", ".mjs", ".cjs", ".ts", ".html", ".css"}
SCRIPT = {".sh", ".py", ".js", ".mjs", ".cjs", ".ts"}
HOOK_FILES = {"hooks.json", "settings.json", "settings.local.json"}


def section(title: str, items: list[str], limit: int = 40) -> None:
    print(f"\n## {title}: {len(items)}")
    for item in items[:limit]:
        print(f"  {item}")
    if len(items) > limit:
        print(f"  ... {len(items) - limit} more")


def main() -> None:
    if len(sys.argv) != 2 or not pathlib.Path(sys.argv[1]).is_dir():
        sys.exit(__doc__)
    root = pathlib.Path(sys.argv[1])
    hidden, instructions, commands, comments, scripts, hooks = [], [], [], [], [], []
    domains: collections.Counter[str] = collections.Counter()
    for path in sorted(p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts):
        rel = path.relative_to(root)
        is_script = path.suffix in SCRIPT or os.access(path, os.X_OK)
        if is_script:
            scripts.append(str(rel))
        if path.name in HOOK_FILES:
            hooks.append(str(rel))
        if path.suffix not in TEXT and not is_script:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if path.name == "SKILL.md" and re.search(r"^---\n.*?^hooks:", text, re.S | re.M):
            hooks.append(f"{rel} (hooks in frontmatter)")
        domains.update(URL.findall(text))
        for n, line in enumerate(text.splitlines(), 1):
            if HIDDEN.search(line):
                hidden.append(f"{rel}:{n}: {[hex(ord(c)) for c in HIDDEN.findall(line)][:6]}")
            if INSTRUCTION.search(line):
                instructions.append(f"{rel}:{n}: {line.strip()[:160]}")
            if path.suffix == ".md" and COMMAND.search(line):
                commands.append(f"{rel}:{n}: {line.strip()[:160]}")
        if path.suffix == ".md":
            comments += [f"{rel}: {' '.join(m.group(1).split())[:160]}" for m in COMMENT.finditer(text)]

    print(f"# Scan of {root}")
    section("Hidden Unicode (stop if any)", hidden)
    section("Instruction-like text", instructions)
    section("HTML comments in Markdown (hidden when rendered)", comments)
    section("Commands mentioned in Markdown", commands)
    section("Scripts and executables (read each)", scripts)
    section("Hook definitions (read each)", hooks)
    section("URL domains", [f"{d} ({c})" for d, c in domains.most_common()])
    sys.exit(1 if hidden else 0)


if __name__ == "__main__":
    main()
