<p align="center">
  <img src="assets/social-preview.png" alt="claude-code-skills: vetted Claude Code skills, installed with one command" width="100%">
</p>

<p align="center">
  <a href="https://github.com/ds-mahbub/claude-code-skills/stargazers"><img src="https://img.shields.io/github/stars/ds-mahbub/claude-code-skills?style=flat&color=34d399" alt="GitHub stars"></a>
  <a href="https://github.com/ds-mahbub/claude-code-skills/actions/workflows/ci.yml"><img src="https://github.com/ds-mahbub/claude-code-skills/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <a href="https://github.com/ds-mahbub/claude-code-skills/releases"><img src="https://img.shields.io/github/v/release/ds-mahbub/claude-code-skills?color=34d399" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-34d399" alt="MIT licence"></a>
</p>

# claude-code-skills

**The most-starred Claude Code skills, security-reviewed and pinned, installed with one command.** Then one prompt, `/claude-code-skills`, sets up any new or existing project: coding guidelines, UI design skills, browser QA, workflow and templates.

<p align="center">
  <img src="assets/demo.svg" alt="install.sh on a fresh machine: every component installed" width="760">
</p>

## Why
- **One command, everything set up.** Coding guidelines, the ECC workflow, Graphify, three UI design skills, a design library and Playwright browser QA, at versions that are known to work together.
- **Vetted, not just collected.** Every third-party skill is pinned to a reviewed commit: SKILL.md and hooks read, Markdown scanned for injected instructions and hidden Unicode, and what its scripts download checked. Nothing is installed from "whatever is on GitHub right now".
- **Rules that don't fight each other.** The coding guidelines are adapted to sit alongside ECC with a clear precedence order: safety rules first, and the process scaled to the size of the task.
- **A playbook, not just files.** `/claude-code-skills` asks a few questions, shows a plan, scaffolds and verifies a new project, or audits an existing one and fixes only the gaps you pick.
- **Safe by default.** `--check` changes nothing, nothing is overwritten without a diff and a backup, and the agent browser never logs into real accounts.

## Install
**Git + installer** (everything at once)
```bash
git clone https://github.com/ds-mahbub/claude-code-skills.git ~/.claude/claude-code-skills
~/.claude/claude-code-skills/install.sh --check   # report only, changes nothing
~/.claude/claude-code-skills/install.sh           # install what's missing
```

**skills CLI** (just the `/claude-code-skills` command; on first use it fetches this repo and runs the installer's check, asking before it installs anything)
```bash
npx skills add ds-mahbub/claude-code-skills
```

Then open Claude Code in a project folder and run `/claude-code-skills`. For a new project, describe the idea first. Restart Claude Code after installing. Works on macOS and Linux; on Windows, use WSL.

## What's inside
| Component | What it does | Source |
|---|---|---|
| Coding guidelines | Think before coding, simplicity first, surgical changes, goal-driven checks; adapted to work alongside ECC | [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) ![stars](https://img.shields.io/github/stars/multica-ai/andrej-karpathy-skills?style=flat&label=%E2%98%85&color=334155) |
| ECC | Research, plan, TDD, review and commit workflow with agents and hooks | [affaan-m/ECC](https://github.com/affaan-m/ECC) ![stars](https://img.shields.io/github/stars/affaan-m/ECC?style=flat&label=%E2%98%85&color=334155) |
| Graphify | Knowledge graph of your code for faster navigation | [Graphify-Labs/graphify](https://github.com/Graphify-Labs/graphify) ![stars](https://img.shields.io/github/stars/Graphify-Labs/graphify?style=flat&label=%E2%98%85&color=334155) |
| Awesome DESIGN.md | 84 brand design systems as `DESIGN.md` starting points | [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) ![stars](https://img.shields.io/github/stars/VoltAgent/awesome-design-md?style=flat&label=%E2%98%85&color=334155) |
| Impeccable | Design, audit and polish app UI and dashboards | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) ![stars](https://img.shields.io/github/stars/pbakaus/impeccable?style=flat&label=%E2%98%85&color=334155) |
| Taste Skill | Marketing and landing pages that don't look AI-generated | [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) ![stars](https://img.shields.io/github/stars/Leonxlnx/taste-skill?style=flat&label=%E2%98%85&color=334155) |
| Web Design Guidelines | Accessibility and UX review | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) ![stars](https://img.shields.io/github/stars/vercel-labs/agent-skills?style=flat&label=%E2%98%85&color=334155) |
| Playwright MCP | Real-browser screenshots and clicks for visual QA | [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) ![stars](https://img.shields.io/github/stars/microsoft/playwright-mcp?style=flat&label=%E2%98%85&color=334155) |
| Frontend rule | DESIGN.md first, the right skill per surface, accessibility minimums, browser QA scaled to the change | this repo |
| Local-first rule | Claude doesn't suggest hosted services that would receive your code or data unless you ask | this repo |
| Playbook | [`PLAYBOOK.md`](PLAYBOOK.md), run by `/claude-code-skills`: setup for new projects, gap-fixing for existing ones | this repo |
| Templates | Python and Next.js + FastAPI starters with pre-commit, gitleaks and CI | this repo |

Optional: `install.sh --quant` adds rules for trading and research code (paper trading by default, hard risk limits, no look-ahead, costs in every backtest).

## How it stays safe
- Third-party tools install at commits pinned in [`install.sh`](install.sh); a pin moves only after its upstream diff is reviewed, and only to a release at least 7 days old.
- A local-first rule stops Claude from passing on sign-up offers for hosted services that would receive your code (graphify's own skill suggests its cloud service).
- `install.sh --check` reports `ok`, `MISSING` or `DIFFERS` and changes nothing; `--force` replaces a changed rule file only after keeping a `.bak` copy.
- It never edits your own `CLAUDE.md` (Graphify's own installer adds a 3-line section).
- Impeccable is installed without its hooks; you turn them on per project if you want them.
- CI runs gitleaks and shellcheck on every push.

## Contributing
Issues and pull requests are welcome, especially reviewed version bumps (include what changed upstream and what you checked) and new templates. To propose a tool, use the [Suggest a tool](https://github.com/ds-mahbub/claude-code-skills/issues/new?template=suggest-a-tool.yml) form. How tools are reviewed, pinned and updated is in [MAINTAINING.md](MAINTAINING.md); a weekly check opens an issue when any pinned tool has a newer upstream version. If this saves you setup time, a star helps other people find it.

## Credits and licence
`rules/karpathy.md` adapts [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (MIT). Every other tool above is installed from its own repository under its own licence. This project is not affiliated with or endorsed by Anthropic or by any of the projects listed.

Released under the [MIT licence](LICENSE).
