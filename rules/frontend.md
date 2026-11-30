---
paths:
  - "**/*.{tsx,jsx,vue,svelte,astro,html,css,scss}"
  - "**/DESIGN.md"
---
# Frontend Rules

For web UI work. Precedence and process scaling come from `~/.claude/rules/karpathy.md`.
Installed at user level by claude-code-skills (`install.sh`): skills `impeccable`, `design-taste-frontend` and `web-design-guidelines` (`~/.claude/skills/`), the design library `~/.claude/design-md/`, and the `playwright` MCP server.

## 1. Design system (DESIGN.md)
- Read the project's root `DESIGN.md` before creating or changing UI. None yet: offer a base from `~/.claude/design-md/design-md/<brand>/DESIGN.md` (catalogue with one-line descriptions: `~/.claude/design-md/README.md`) before building.
- Use its tokens exactly: colours, type scale, spacing, radius, shadows. No ad-hoc hex values or one-off sizes; if a needed token is missing, add it to `DESIGN.md` and say so.
- A base is a starting style, not a brand clone: anything public gets its own name, logo and accent colour.
- Don't run the files' `npx @google/design.md lint` step unless I ask; a project that adopts it pins `@google/design.md` as a devDependency.

## 2. Which skill when
| Work | Use |
|---|---|
| App UI, dashboards, internal tools (e.g. a trading dashboard) | `impeccable` (its Operate / Read modes: precision and restraint) |
| Marketing, landing and company pages | `design-taste-frontend` |
| Accessibility and UX review | `web-design-guidelines` |
| Visual QA in a real browser | `playwright` MCP; ECC's `chrome-devtools` only for performance traces and Lighthouse |

Impeccable's detector hooks are off by default; turn them on per project with `/impeccable hooks on` only when I ask.

## 3. Anti-slop
- No purple-to-blue gradient text headlines.
- No emoji icon tiles above feature headings; use SVG icons from the project's icon set.
- The skills carry their own anti-slop rules; follow them rather than restating them here.

## 4. UX and accessibility minimums (Vercel Web Interface Guidelines)
- Hit targets at least 24×24 px; 44×44 px on touch layouts.
- Never disable zoom (`user-scalable=no`, `maximum-scale=1`).
- Every async action or form submit shows an explicit pending state (disabled control plus spinner or progress) until it settles, and a visible error state if it fails.

## 5. Closed-loop browser QA (scaled to the change)
- New or reworked page or component: open it on localhost with the Playwright MCP, click its interactive elements, and take screenshots at 1440 px and 390 px wide. Fix overflow and overlap (close buttons, CTAs, text running out of cards) before calling it done. Then run impeccable `audit` on it, and `polish` where the audit finds issues.
- Small visual change (copy, one style value): screenshot the affected view; no audit.
- Non-visual change: no browser check.
- The agent browser visits the project's own localhost pages. Never log into exchange, broker or other real accounts with it.
- This QA is my visual check; it does not replace the E2E or component tests required by the testing tiers.
