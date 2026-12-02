# Changelog

## Unreleased
- `MAINTAINING.md`: how to add a tool, update a pin, test and release
- `scripts/check-updates.py` and a weekly `check-updates` workflow that keeps one "Upstream updates available" issue current
- `scripts/scan-skill.py`: the security scan run on a skill before it is pinned
- "Suggest a tool" issue form
- `install.sh` pins the ECC plugin to the same release commit as its rule packs, and `--check` reports its version

## v0.1.0 (2026-12-01)
First public release.

- `PLAYBOOK.md`: setup playbook for new and existing projects (machine check, AskUserQuestion intake, tools per project type, scaffold, security baseline, adopt mode for existing projects)
- `install.sh`: checks or installs everything at pinned, reviewed versions (rules, ECC, Graphify, the design library, Impeccable, Taste Skill, Web Design Guidelines, Playwright MCP); `--check`, `--force`, `--quant`
- The `/claude-code-skills` skill, installed by `install.sh` or with `npx skills add ds-mahbub/claude-code-skills`
- Rules: coding guidelines adapted from andrej-karpathy-skills to work with ECC, a frontend rule, and optional quant/trading rules
- Templates: Python, and a Next.js + FastAPI monorepo
