.PHONY: lint unit test cov

lint:
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy app tests

unit:
	uv run --env-file .env.test pytest -m "not integration" --no-cov

test:
	uv run --env-file .env.test pytest

cov:
	uv run --env-file .env.test pytest --cov=app --cov-branch --cov-report=term-missing
