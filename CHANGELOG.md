# Changelog

## v0.1.2 (2026-12-02)
- `rules/karpathy.md`: verify before you claim. Facts about code, data, results, versions or status are checked and cited (`file:line` or command output), or marked "unverified"; missing information means stop and ask

## v0.1.1 (2026-12-02)
- graphify 0.9.100 → 0.9.119: fixes a code-injection risk in its skill (the scan path is no longer pasted into code). Its skill now also suggests Graphify Cloud, which the new local-first rule tells Claude not to pass on. `install.sh --check` compares the installed version, and `--force` installs the pin.
- `rules/local-first.md`: Claude doesn't suggest hosted services that would receive the user's code or data unless asked
- New pins must be at least 7 days old; `check-updates.py` shows release ages and waits until a release qualifies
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
