# project-101

A playbook that sets up Claude Code for new and existing projects: coding guidelines, ECC, Graphify, UI design tools, browser QA and starter templates, installed at pinned, reviewed versions.

## Use it with Claude
1. Clone once:
   ```bash
   git clone https://github.com/ds-mahbub/project-101.git ~/.claude/project-101
   ```
2. Open Claude Code in your project folder (new or existing). For a new project, describe the idea first, then say:
   > Apply ~/.claude/project-101/project-101.md to this project.

Claude checks your machine, asks a few questions, shows a plan and sets the project up. It asks before installing or changing anything.

## Or run the installer yourself
```bash
~/.claude/project-101/install.sh --check   # report only, changes nothing
~/.claude/project-101/install.sh           # install what's missing; add --quant for the trading rules
```
Restart Claude Code afterwards. Works on macOS and Linux; on Windows, use WSL.

## Contents
| Path | What |
|---|---|
| `project-101.md` | The playbook Claude follows |
| `install.sh` | Checks and installs the tools at pinned versions |
| `rules/` | `karpathy.md`, `frontend.md` and the optional `quant-trading.md`, copied into `~/.claude/rules/` |
| `templates/` | Python and web starter configs |

## Credits
`rules/karpathy.md` adapts [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (MIT). The installer fetches ECC, Graphify, awesome-design-md, Impeccable, Taste Skill, Vercel's agent-skills and Playwright MCP from their own repositories, under their own licences; see `project-101.md` §1.

## License
MIT
