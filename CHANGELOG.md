# Changelog

## v0.1.0 (2026-12-01)
First public release.

- `PLAYBOOK.md`: setup playbook for new and existing projects (machine check, AskUserQuestion intake, tools per project type, scaffold, security baseline, adopt mode for existing projects)
- `install.sh`: checks or installs everything at pinned, reviewed versions (rules, ECC, Graphify, the design library, Impeccable, Taste Skill, Web Design Guidelines, Playwright MCP); `--check`, `--force`, `--quant`
- The `/claude-code-skills` skill, installed by `install.sh` or with `npx skills add ds-mahbub/claude-code-skills`
- Rules: coding guidelines adapted from andrej-karpathy-skills to work with ECC, a frontend rule, and optional quant/trading rules
- Templates: Python, and a Next.js + FastAPI monorepo
