# {{name}}

{{description}}

## Stack
<!-- Actual choices for this project, one line each, with versions. -->

## Commands
```bash
uv sync                      # install
uv run pytest                # tests
uv run ruff check . && uv run ruff format .   # lint + format
uv run mypy src              # type check
uv run pre-commit run -a     # all hooks
```

## Layout
<!-- Only the dirs this project actually has. -->

## Data
Shared data under `$DATA_ROOT`, if the workspace has a shared store (see its README). Record the snapshot/version used by each result.

## Project-specific rules
<!-- Venues, risk limits, latency targets, gotchas. Keep ≤40 lines total. -->
