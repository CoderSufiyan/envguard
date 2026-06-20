# Contributing to envproof

Thanks for taking the time to contribute!

## Getting started

```bash
git clone https://github.com/CoderSufiyan/envguard.git
cd envguard
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Running tests

```bash
pytest
```

All tests must pass before submitting a PR.

## How to contribute

- **Bug fix** — open an issue first describing the bug, then submit a PR
- **New feature** — open an issue first so we can discuss before you build it
- **Docs improvement** — go ahead and submit a PR directly

## What we welcome

- New supported types (e.g. `dict`, `Path`, `Enum`)
- Better error messages
- Framework integrations (FastAPI, Flask, Django startup hooks)
- Performance improvements
- More test coverage

## Pull request checklist

- [ ] Tests added or updated
- [ ] All 28+ tests pass (`pytest`)
- [ ] Code follows existing style (no external formatter required)
- [ ] PR description explains what and why

## Code style

- No external dependencies in `envguard/` — keep it zero-dep
- One function does one thing
- Clear variable names over comments
