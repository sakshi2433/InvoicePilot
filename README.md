
# InvoicePilot

A Python-based invoice management API built with FastAPI, Pydantic v2, and modern Python tooling.

## Tech Stack

- Python 3.13
- FastAPI
- Pydantic Settings
- Ruff
- mypy
- pytest
- pre-commit

## Getting Started

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd invoicepilot
```

Install dependencies:

```bash
uv sync --dev
```

Run tests:

```bash
uv run pytest
```

Run code quality checks:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy app
```

## Project Structure

- `app/` - Application source code
- `tests/` - Automated tests
- `docs/` - Project documentation

## License

MIT

