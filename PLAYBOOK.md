# claude-code-skills: project setup playbook

For Claude. The user points here when starting a new project (after sharing the idea) or when bringing an existing project up to this setup. Read the whole file, then run the flow in §0.

- **Repo:** https://github.com/ds-mahbub/claude-code-skills (this playbook, the installer, rule files and templates)
- **Local clone:** `~/.claude/claude-code-skills`. Clone it there if missing; `git pull` to update.
- **Also available as the `/claude-code-skills` skill:** `npx skills add ds-mahbub/claude-code-skills`, or installed by `install.sh`.
- Works on macOS and Linux; on Windows, use WSL.

## 0. Flow
**Mode:** if the folder has no project manifest (`pyproject.toml`, `Cargo.toml`, `package.json`, `CMakeLists.txt`) and no git history, it's a new project: steps 1–7. Otherwise it's an existing project: steps 1–2, then §9 instead of steps 3–7.

1. **Machine setup (§2):** make sure the clone is present and current, run `install.sh --check`, report gaps, and ask before installing anything.
2. **Workspace facts:** where projects live (e.g. `~/Work/projects/<name>`), whether there is a shared data store (`$DATA_ROOT`), and whether a parent CLAUDE.md keeps a project index. Take them from the user's CLAUDE.md files when stated; otherwise ask. Never assume paths.
3. **Intake (§3):** take every answer the idea already gives; ask the rest with AskUserQuestion.
4. **Plan (§5):** present it and wait for approval.
5. **Scaffold (§6).**
6. **Security and quality baseline (§7).**
7. **Verify and record (§8).**

## 1. Tool catalogue
| Tool | Source | Installed to | Why | Used in |
|---|---|---|---|---|
| ECC | https://github.com/affaan-m/ECC | plugin `ecc@ecc`; rule packs in `~/.claude/rules/ecc/` | The workflow (research → plan → TDD → review → commit), agents (planner, reviewers, build fixers), skills and hooks | Every project |
| Karpathy guidelines | https://github.com/multica-ai/andrej-karpathy-skills, adapted in this repo | `~/.claude/rules/karpathy.md` | Think before coding, simplicity, surgical changes, goal-driven checks; rule precedence and process scaling | Every project |
| Quant/trading rules (optional) | this repo | `~/.claude/rules/quant-trading.md` | Live-trading safety, backtest hygiene, testing tiers; override ECC defaults | Trading, research and ML projects |
| Frontend rule | this repo | `~/.claude/rules/frontend.md` (loads on UI files) | DESIGN.md first, which skill when, accessibility minimums, scaled browser QA | Web |
| Local-first rule | this repo | `~/.claude/rules/local-first.md` | Claude doesn't suggest hosted services that would receive your code or data unless you ask | Every project |
| Graphify | https://github.com/Graphify-Labs/graphify | `graphifyy` uv tool, skill `~/.claude/skills/graphify`, a graph per project | Knowledge graph for code navigation, plus a cross-project global graph | Every project |
| Templates | this repo | `~/.claude/claude-code-skills/templates/` (copied per project) | Starter configs with verified versions: pyproject, pre-commit (gitleaks, ruff, mypy), CI | Every project |
| Awesome DESIGN.md | https://github.com/VoltAgent/awesome-design-md | `~/.claude/design-md` | 84 brand design systems as `DESIGN.md` bases, so the UI has one consistent look | Web |
| Impeccable | https://github.com/pbakaus/impeccable | skill `~/.claude/skills/impeccable` | Design, audit and polish for app UI and dashboards; anti-slop detector | Web |
| Taste Skill | https://github.com/Leonxlnx/taste-skill | skill `~/.claude/skills/design-taste-frontend` | Marketing, landing and company pages that don't look AI-generated | Web with marketing pages |
| Web Design Guidelines | https://github.com/vercel-labs/agent-skills (rules from https://github.com/vercel-labs/web-interface-guidelines) | skill `~/.claude/skills/web-design-guidelines` | Accessibility and UX review | Web |
| Playwright MCP | https://github.com/microsoft/playwright-mcp | user-scope MCP server `playwright` | Real-browser screenshots and clicks for visual QA | Web |
| chrome-devtools MCP | ships with ECC | plugin MCP server | Performance traces and Lighthouse | Web performance work |
| Colima | https://github.com/abiosoft/colima | not installed by this repo | Docker runtime for database servers (Docker Desktop or Podman also work); never run live low-latency execution in a container | Only when a DB server or container is needed |

## 2. Machine setup
```bash
CCS=~/.claude/claude-code-skills
[ -d "$CCS/.git" ] || git clone https://github.com/ds-mahbub/claude-code-skills.git "$CCS"
git -C "$CCS" pull --ff-only
"$CCS/install.sh" --check
```
- `--check` reports each item as `ok`, `MISSING` or `DIFFERS` and changes nothing. Show the user the result.
- Ask before installing, in one AskUserQuestion call: install the missing items? Include the optional quant/trading rules (recommended for trading, research or ML work)? Then run `install.sh`, with `--quant` if yes.
- `DIFFERS` means an installed copy isn't the pinned version. For a rule file, show `diff -u` and ask; `--force` replaces it and keeps the old copy as `<file>.bak`. Never overwrite the user's own changes without asking.
- The installer doesn't edit the user's CLAUDE.md files itself; only Graphify's own skill installer appends a 3-line `# graphify` section to `~/.claude/CLAUDE.md`. Rule files, skills and MCP servers load in the next Claude Code session, so tell the user to restart when anything was installed.
- It needs `git`, `node`/`npx` and `uv` (for Graphify), and finds `claude` on PATH or in the VS Code / Cursor extension folders. If a base tool is missing, ask the user to install it from its official site; don't guess a package manager.
- Third-party skills install at the commits pinned in `install.sh`, which were reviewed before pinning. To move a pin: read the upstream diff (SKILL.md, hooks, scripts and anything they download; scan Markdown for injected instructions and hidden Unicode), then update the SHA in `install.sh` and §10. Don't use `npx skills add`: it fetches whatever is on GitHub at that moment.
- Impeccable is installed without its hooks and agents; a project can turn the hooks on with `/impeccable hooks on`.

## 3. Intake with AskUserQuestion
The seven intake questions:
1. Name, and the goal in one sentence.
2. Type: research/ML · trading system (paper or live) · read-only analytics · low-latency engine · data pipeline · web app · AI automation · other. Can be several.
3. Markets and venues (IBKR, Binance, MT5, …), asset classes and data sources; outside trading, which systems it reads from.
4. Performance targets with numbers: p99 latency, throughput, data volume (rows or GB per day).
5. Storage: SQL, time series, graph, cache, files.
6. Deployment: local only, server, cloud, containers.
7. Constraints: deadline, team, compliance, budget.

How to ask:
- Map the idea onto the questions first. Ask only what is missing or ambiguous, and don't move on until questions 2–4 are fully answered.
- AskUserQuestion takes 1–4 questions per call, 2–4 options per question, a header of at most 12 characters, and always offers "Other" for free text. Use `multiSelect` when answers can combine.
- At most two calls for the intake; ask a follow-up only when an answer changes the plan.
- Put the option you recommend first, labelled "(Recommended)".
- Each question must stand alone: the dialog can hide earlier text, so name the thing being asked about.
- For numbers, offer realistic presets and let "Other" take exact values.
- Add these when they apply:
  - Web: which `DESIGN.md` base (3–4 candidates from `~/.claude/design-md/README.md` that fit the product, plus "none"), and whether there are marketing pages.
  - Trading: venue and account type, with paper / testnet / demo first.
  - Data: which existing `$DATA_ROOT` datasets to reuse.
  - Hosting: local only, or a later server (its own ADR).

## 4. Tools per project type
Every project gets the ECC workflow, the Karpathy guidelines, a template from `templates/`, pre-commit with gitleaks, CI, git and a Graphify graph. Trading, research and ML projects also follow the quant/trading rules.

| Type | Add |
|---|---|
| Research / ML | Polars or DuckDB on the shared data store, `notebooks/` for exploration only, fixed seeds, walk-forward or purged CV; research testing tier |
| Trading system (paper or live) | Paper / testnet / demo by default; hard limits and kill switch in code; `Decimal` money; `execution/` and `risk/` modules; strict TDD with Hypothesis and replay tests; live execution never inside a container |
| Read-only analytics on real accounts | Read-only API keys verified in code at startup and at every sync (refuse to run if the key can trade, transfer or withdraw); an allowlist of read-only endpoints; account data stays on the machine |
| Low-latency engine | Rust `crates/` with criterion benches, PyO3 bindings to Python; measure and report p50 / p99 |
| Data pipeline | Parquet in the shared data store with a `MANIFEST.md` per data version; DuckDB, or PySpark if it doesn't fit one machine; ClickHouse or TimescaleDB in a container only when needed |
| Web app | `templates/web` (`apps/web` Next.js + `apps/api` FastAPI); `DESIGN.md` from the design library; impeccable for app UI, taste-skill for marketing pages; web-design-guidelines; Playwright QA; `~/.claude/rules/frontend.md`; servers bind to loopback until a hosting ADR |
| AI automation | Claude API / Claude Agent SDK: load the `claude-api` skill before choosing model IDs or parameters; keys only in `.env` |

Tools not listed for a type stay installed but get no per-project setup.

## 5. Plan: present, then wait for approval
- Stack mapped from the answers, with a one-line reason per choice and which default it overrides.
- Directory tree.
- Exact tool versions, verified against the registries (PyPI, crates.io, npm) now, not from memory. Where they differ from `templates/README.md`, use the newer verified ones and say so.

## 6. Scaffold (after approval)
- Copy config files from `~/.claude/claude-code-skills/templates/<lang>/` and fill the placeholders (see `templates/README.md`); don't regenerate them.
- Read data from the shared data store (`$DATA_ROOT`) if the workspace has one, not a per-project copy. Reuse shared libraries before writing new adapters.

Base layout (keep only what the project type needs):
```
<project>/
├── CLAUDE.md          # project facts: purpose, stack, commands, architecture, gotchas
├── README.md          # setup + run in ≤10 steps
├── pyproject.toml     # or Cargo.toml / package.json; lockfile committed
├── src/<pkg>/         # importable code (src layout)
│   ├── data/          # loaders, schemas, validation
│   ├── features/  models/  strategies/   # research/ML
│   ├── execution/  risk/                 # trading: order routing, limits, kill switch
│   └── config.py      # typed settings from env (pydantic-settings)
├── tests/{unit,integration}/
├── notebooks/         # exploration only; no imports from here
├── scripts/           # CLI entry points
├── configs/           # non-secret YAML/TOML per env (paper, live)
├── data/              # gitignored; raw/ interim/ processed/
├── docs/adr/          # architecture decisions
├── .env.example  .gitignore  .pre-commit-config.yaml
└── .github/workflows/ci.yml
```
Rust engines: a `crates/` workspace + `benches/` (criterion). Web: `apps/web` (Next.js) + `apps/api` (FastAPI).

Tool setup for the project type:
- **Graphify:** `graphify update .` (code only, local, no LLM) → `graphify claude install` (adds a `## graphify` section to the project CLAUDE.md, plus hooks) → `graphify hook install` (rebuilds on commit and checkout) → `graphify global add graphify-out/graph.json --as <name>`.
- **Web:** `cp ~/.claude/design-md/design-md/<brand>/DESIGN.md ./DESIGN.md`, then adapt it: anything public gets its own name, logo and accent colour.
- **MCP servers:** Playwright and chrome-devtools are already available everywhere; servers only this project needs go in its `.mcp.json`.

## 7. Security and quality baseline (required)
- Secrets only via env or a secret manager; `.env` gitignored; `.env.example` with placeholder names only.
- Pre-commit: gitleaks, ruff, ruff format, a type check (mypy or pyright), plus the language equivalents (clippy, rustfmt, eslint).
- Dependency audit in CI: pip-audit / cargo audit / npm audit; pinned versions and a committed lockfile.
- Validate all external input at boundaries (broker and exchange payloads, files, user input) with schemas.
- Trading projects: paper / testnet by default, hard risk limits and a kill switch in code.
- CI runs lint, type check, tests and audit on every push.

## 8. Verify and record (before saying "done")
- Run install, lint, type check and tests; report each command with its pass/fail output.
- Write the project `CLAUDE.md` (40 lines or fewer: purpose, stack, commands, layout, project rules, and which tools apply, e.g. "UI: DESIGN.md (Linear base), impeccable, Playwright QA").
- `git init`, the Graphify steps from §6, then the first commit `chore: scaffold project`. Nothing is pushed.
- If the workspace keeps a project index, add one line for the project.

Checklist:
- [ ] Machine check passed, or missing items installed with the user's approval
- [ ] Intake complete (questions 2–4 fully answered)
- [ ] Plan approved
- [ ] Scaffolded from templates, with versions re-verified against the registries
- [ ] Security and quality baseline (§7)
- [ ] Tool setup for the project type (§6)
- [ ] Install, lint, type check and tests pass, each reported with its output
- [ ] Project `CLAUDE.md` written (40 lines or fewer, plus the Graphify section)
- [ ] Graphify graph, hooks and global entry done
- [ ] First commit `chore: scaffold project`; nothing pushed

## 9. Existing project: adopt, don't scaffold
Never re-run the intake, the scaffold or a scaffold commit on a project that already has code.
1. **Read the project first:** its `CLAUDE.md`, README, `docs/adr/`, `git log -20` and `git status`. Its own rules win over this file: a project that never trades stays that way, and a governed project keeps its decision log.
2. **Uncommitted changes:** if the working tree isn't clean, ask before touching anything.
3. **Gap report:** detect the project type from its code, compare it with §4 and §7, and list each item as present, missing or different:
   - project `CLAUDE.md` (purpose, stack, commands, layout, rules)
   - pre-commit with gitleaks, lint and type check; CI running lint, type check, tests and dependency audit
   - `.env` gitignored, `.env.example` with placeholders only, no secrets in tracked files
   - Graphify graph, hooks and global-graph entry
   - tests matching the testing tiers
   - web: a `DESIGN.md`, and whether the dev server can be opened for Playwright QA
   - trading: paper by default, hard limits, kill switch. Report gaps only; changes to execution or risk code need their own plan and tests, never a drive-by fix
4. **Ask:** one AskUserQuestion call (`multiSelect`) listing the gaps worth fixing, recommended ones first.
5. **Apply only the chosen items, surgically:** merge into existing configs rather than replacing them with template files; keep the project's stack, versions and style; no dependency upgrades unless asked.
6. **Verify:** run the project's own install, lint, type check and tests before and after, and report both.
7. **Record and commit:** note what was adopted in the project `CLAUDE.md`. Commit only when the user asks, on a branch (e.g. `chore/claude-code-skills`), as `chore: adopt claude-code-skills baseline`.

## 10. Pinned versions
Reviewed on 2026-11-30 and pinned in `install.sh`, which is the source of truth (keep this line in sync): ECC v2.2.3 (plugin and rule packs at `c05b2d6`) · graphify 0.9.133 (reviewed 2026-12-31) · awesome-design-md `fcc7028` · impeccable 4.13.20 (`d2467a4`, reviewed 2026-12-31) · taste-skill 2.5.1 (`952435f`) · vercel-labs/agent-skills `18e8440` (web-design-guidelines 1.1.0) · `@playwright/mcp` 0.0.88 (reviewed 2026-12-31).

To add a tool or change a pin, follow [MAINTAINING.md](MAINTAINING.md): it updates §1, the pin block at the top of `install.sh` and this section together.
