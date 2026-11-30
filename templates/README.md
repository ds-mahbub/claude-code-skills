# Templates

Starter files for the scaffold step in `../project-101.md` (§6). Copy, then replace placeholders; don't regenerate.

| Placeholder | Meaning | Example |
|---|---|---|
| `{{name}}` | project / distribution name (kebab-case) | `btc-mean-reversion` |
| `{{pkg}}` | import package (snake_case) | `btc_mean_reversion` |
| `{{description}}` | one-sentence goal | `Mean-reversion research on BTC perps` |

## python/
`pyproject.toml`, `.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `.gitignore`, `.env.example`, `CLAUDE.md`.

Versions verified on 2026-11-01 (PyPI / GitHub releases):

| Tool | Version | Note |
|---|---|---|
| Python | 3.14 | highest version listed by both PySpark 4.3.0 and Polars 2.1.0 |
| uv / uv_build | 0.13.7 | re-checked 2026-11-04 |
| ruff (+ ruff-pre-commit) | 0.17.4 | re-checked 2026-11-10 |
| mypy (+ mirrors-mypy) | 2.4.1 | |
| pytest / pytest-cov / hypothesis | 9.2.0 / 7.1.0 / 6.170.15 | hypothesis re-checked 2026-11-10 |
| pre-commit / pre-commit-hooks | 4.7.0 / v6.0.0 | |
| gitleaks | v8.30.1 | |
| pip-audit | 2.10.1 | |
| pydantic-settings | 2.16.2 | |
| actions/checkout / astral-sh/setup-uv | v7.0.1 / v10.3.3 | |
| graphifyy (global `uv tool`, extras `leiden,pdf,sql`) | 0.9.100 | installed by `../install.sh`, not a project dependency |

At scaffold, re-check versions against the registries; if they moved, use the newer ones and update this table.

## web/
A monorepo: `apps/web` (Next.js) and `apps/api` (FastAPI, from `python/`). Generate the web app first, then copy these over:

```bash
npx create-next-app@16.4.3 apps/web --ts --tailwind --eslint --app --src-dir \
  --import-alias "@/*" --use-npm --disable-git --no-agent-feedback --yes
npm install -D "@types/node@^26" && npm install -D --save-exact vitest@5.0.5
npm pkg set scripts.dev="next dev -H 127.0.0.1" scripts.start="next start -H 127.0.0.1" \
  scripts.typecheck="tsc --noEmit" scripts.test="vitest run"
```

Files:
- `eslint.config.mjs` (as generated), `vitest.config.mts`, `.nvmrc` → `apps/web/`
- `monorepo/.pre-commit-config.yaml` and `monorepo/.github/workflows/ci.yml` → the repo root (gitleaks, ruff, mypy for `apps/api`, eslint and tsc for `apps/web`; CI jobs `secrets`, `api` and `web`)

Versions verified on 2026-11-01 (npm / GitHub releases):

| Tool | Version | Note |
|---|---|---|
| Node | 26 | `.nvmrc`; `@types/node@^26` (the generated `^20` conflicts with Vitest 5) |
| next / eslint-config-next | 16.4.3 | |
| react / react-dom | 19.3.0 | as generated (19.3.1 on npm) |
| typescript | ^5 | as generated; 7.0.2 on npm, Next 16 support unverified |
| eslint | ^9 | as generated; 10.14.0 on npm |
| tailwindcss | ^4 | 4.3.3 |
| vitest | 5.0.5 | |
| actions/setup-node | v7.1.0 | |

Known: `npm audit` shows dev-only moderate findings from one advisory (minimatch [GHSA-g3hv-75wg-m249](https://github.com/advisories/GHSA-g3hv-75wg-m249), via ESLint plugins); npm's only fix is a downgrade to ESLint 4. The CI template therefore fails on any production finding (`npm audit --omit=dev`) and on high or critical dev findings (`--audit-level=high`). Record this exception in an ADR in the project, and drop it once `eslint-config-next` moves to `minimatch >= 11.0.1`.

Rust templates: not yet.
