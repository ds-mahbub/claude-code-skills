# Maintaining claude-code-skills

Every third-party tool in this repo is pinned to a reviewed version. This file is the procedure for adding a tool, updating a pin, testing and releasing. It is written for maintainers and for Claude: when Claude is asked to change a tool, it follows these steps.

## Where pins live
- The pin block at the top of `install.sh` is the source of truth.
- `PLAYBOOK.md` §10 is the readable copy, and §1 is the catalogue.
- The README "What's inside" table links each tool with a star badge.

## Rules for every pin
- Pin only releases or commits at least 7 days old, unless the release fixes a security issue. `check-updates.py` shows each release's age and raises an update only once one qualifies.
- If a tool's instructions promote a hosted or paid service, keep it only while `rules/local-first.md` cancels that out, and say so in the changelog.

## Weekly update check
- `.github/workflows/check-updates.yml` runs every Monday at 06:00 UTC, and on demand from Actions → check-updates → Run workflow.
- It runs `scripts/check-updates.py` and keeps one open issue, "Upstream updates available" (label `upstream-updates`), up to date; it closes the issue once everything is current.
- To run it locally: `python3 scripts/check-updates.py`.
- It never changes a pin. "Installed files unchanged" means the upstream repo moved but nothing this repo installs changed, so bumping that pin is optional.

## Updating a pin
1. Open the diff link from the report and read every change to files that get installed: SKILL.md, its references, scripts and hooks.
2. Fetch the new commit into a scratch folder and run `python3 scripts/scan-skill.py <folder>`. Read every flagged line, every HTML comment, every hook, and anything that downloads or runs code. Hidden Unicode is a reason to stop.
3. Change the commit or version in `install.sh` and in `PLAYBOOK.md` §10. For ECC, change `ECC_SHA` (the commit of the release tag) and `ECC_VERSION` together.
4. Test (below), add a line to `CHANGELOG.md` under "Unreleased", and release a patch version.

## Adding a tool
1. **Fit:** popular or clearly useful, actively maintained, a licence that allows use, and a real gap rather than a duplicate of an existing tool. Suggestions arrive through the "Suggest a tool" issue form.
2. **Review:** read SKILL.md and everything it tells the agent to read or run. List its hooks (`hooks.json`, `.claude/settings.json`, a `hooks:` block in SKILL.md frontmatter), its scripts and what they download, then run `scripts/scan-skill.py`. Install without hooks unless they are essential, and document how to turn them on.
3. **Pin and install:** add `NAME_REPO` and `NAME_SHA`, or a pinned package version, to the pin block, plus an install step (`install_skill` for a skill folder). Always fetch at the pinned commit; never use `npx skills add` or `@latest` for a third-party tool.
4. **Docs, in the same change:** `PLAYBOOK.md` §1 (catalogue), §4 (which project types use it) and §10 (pins); the README "What's inside" row with a star badge; `rules/frontend.md` if it is a UI tool; and `CHANGELOG.md`.
5. **Update check:** add the tool to `scripts/check-updates.py`.
6. Test, then release a minor version.

## Testing a change
```bash
bash -n install.sh
uvx pre-commit@4.7.0 run --all-files
C=$(command -v claude || ls -d ~/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude | tail -1)
F=$(mktemp -d)
PATH="$(dirname "$C"):$PATH" HOME="$F" ./install.sh --quant   # a fresh machine: every line ok or done
HOME="$F" ./install.sh --check                                # every line ok
python3 scripts/check-updates.py                              # the new pin reads as current
```
Then run `./install.sh --force` on your own machine.

## Releasing
- Patch (`v0.1.x`): reviewed pin bumps and fixes. Minor (`v0.x.0`): a new tool or a playbook change.
- Move the "Unreleased" notes in `CHANGELOG.md` under the new version, commit as `chore: release vX.Y.Z`, push, then create the release with `gh release create vX.Y.Z --notes-file <notes>`.
- Release at least every couple of weeks while there is something to ship; awesome-lists look for ongoing development.

## Naming
One name everywhere: `claude-code-skills` for the repo, the local folder and the skill and command. Claude Code plugin names may not start with `claude-`, which is why there is no plugin package.
