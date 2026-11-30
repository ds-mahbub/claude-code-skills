---
name: claude-code-skills
description: Set up a new or existing software project for Claude Code with vetted, pinned skills - CLAUDE.md coding guidelines, UI design skills (DESIGN.md, Impeccable, Taste), Playwright MCP browser QA, the ECC workflow, Graphify and starter templates. Use when the user starts a new project, says "new project", asks to set up, bootstrap or scaffold a project, or asks to bring an existing project up to this setup.
---

# claude-code-skills

Entry point to https://github.com/ds-mahbub/claude-code-skills. The playbook needs the full repo (its installer, rule files and templates), so first make sure it is on this machine and current:

```bash
CCS=~/.claude/claude-code-skills
[ -d "$CCS/.git" ] || git clone https://github.com/ds-mahbub/claude-code-skills.git "$CCS"
git -C "$CCS" pull --ff-only
```

Then read `~/.claude/claude-code-skills/PLAYBOOK.md` in full and follow it. It checks the machine, asks its questions with AskUserQuestion, and asks before installing or changing anything.
