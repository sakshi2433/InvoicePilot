## Day 1 — Project Setup and Development Environment

- Set up the InvoicePilot Python project using `uv` and configured the development environment.
- Added FastAPI, Pydantic Settings, and development tools including Ruff, mypy, pytest, and pre-commit.
- Configured project structure, application settings, and environment variable handling.
- Added initial configuration tests and project documentation.
- Created the GitHub repository and pushed the project to the `main` branch.
- Configured GitHub Actions CI to run linting, formatting, type checking, and tests.

## Day 2 — Domain Models and Python Typing

- Built strictly validated Pydantic Invoice and InvoiceLine models with Decimal-based monetary calculations.
- Created an InvoiceExtractor Protocol and a reusable generic in-memory repository using Python 3.12+ syntax.
- Implemented context-manager-based cost and latency tracking, including a class-based version, and added tests.
