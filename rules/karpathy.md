# Coding guidelines (Karpathy)

From https://github.com/multica-ai/andrej-karpathy-skills (Andrej Karpathy's notes on LLM coding pitfalls), adapted in https://github.com/ds-mahbub/claude-code-skills to fit ECC and the optional quant/trading rules.
They bias toward caution over speed; for trivial tasks, use judgment.
When rules conflict: safety rules in `~/.claude/rules/quant-trading.md` (if installed) win, then the project's CLAUDE.md, then these guidelines, then the generic ECC rules in `~/.claude/rules/ecc/`.

## 1. Think Before Coding
**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- Unknown facts (requirements, versions, API behaviour, numbers): look them up or ask; never assume them.
- Verify before you claim: before stating anything about code, data, results, versions or project status, check it (read the file, run the command) and cite the `file:line` or the output. If you could not check it, say "unverified". Missing information means stop and ask; never fill the gap with a guess.
- If multiple interpretations exist, present them - don't pick silently. Ask when they lead to materially different work or risk; for a minor choice with a conventional default, pick it and say so in one line.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.
- If you can't ask (subagent, unattended run), take the safest reading and flag it in your result.

## 2. Simplicity First
**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked. Safety and hygiene requirements are never extras: risk limits, kill switch, paper by default, read-only guards, input validation, costs and out-of-sample checks in backtests.
- No abstractions for single-use code. Splitting a long function into named steps is fine; new interfaces, base classes, factories or layers need a second real use.
- No "flexibility" or "configurability" that wasn't requested. Named constants are fine; add config keys, env vars or flags only when asked, or for secrets, risk limits and paper/live settings.
- No error handling for impossible scenarios. "Impossible" means guaranteed by your own code or types. External data (exchange and API responses, files, user input) is never impossible: validate it at the boundary. Execution, risk and exchange-access code fail closed. Never swallow errors silently.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes
**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently. In existing files the file's conventions beat generic ECC style preferences (e.g. immutability); formatting follows the project's formatter and linter config.
- If you notice unrelated dead code, mention it - don't delete it. The same goes for other unrelated issues and for review findings on code you didn't change: list them at the end, one line each.
- Docs your change makes wrong (README commands, CLAUDE.md, ADRs) are part of the change.
- Don't run scope-widening agents (refactor-cleaner, doc-updater, performance-optimizer) unless I ask, even where ECC says "proactively".

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request, or to a rule it triggers (a safety limit, a doc it made wrong).

## 4. Goal-Driven Execution
**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

How you verify follows the project's testing tiers (`quant-trading.md` when installed): strict TDD for execution, risk and P&L code; unit tests for library code; in research and notebooks a run, an assertion or a reproduced number is the check.

Scale the process to the task:
- Trivial edit (typo, one-liner, config value): make it and verify; no plan, no agents.
- Multi-step task: state a brief plan, then review before commit:
  ```
  1. [Step] → verify: [check]
  2. [Step] → verify: [check]
  3. [Step] → verify: [check]
  ```
- Large, multi-file or new feature: the full ECC flow (research & reuse → planner → TDD per tier → review → commit).
- Execution, risk and P&L code: the full flow, whatever the size.

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
