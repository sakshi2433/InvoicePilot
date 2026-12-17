# InvoicePilot

A Python-based invoice management API built with FastAPI, Pydantic v2, PostgreSQL, and modern Python tooling.

## Tech Stack

- Python 3.13
- FastAPI
- Pydantic v2 and Pydantic Settings
- PostgreSQL
- SQLAlchemy (async)
- Alembic
- Docker and Docker Compose
- Ruff
- mypy
- pytest
- pre-commit

## Getting Started

### Run with Docker Compose (Recommended)

Prerequisites: Docker Desktop or Docker Engine and Docker Compose.

Clone the repository:

```bash
git clone https://github.com/sakshi2433/InvoicePilot.git
cd InvoicePilot
```

Build and start the services:

```bash
docker compose up --build -d
```

Docker Compose starts PostgreSQL, runs database migrations, and starts the API.

Check service status:

```bash
docker compose ps
```

The API is available at:

- API: http://localhost:8000
- Interactive API documentation: http://localhost:8000/docs
- Liveness: http://localhost:8000/health
- Readiness: http://localhost:8000/ready

Stop the services:

```bash
docker compose down
```

To also remove the PostgreSQL data volume:

```bash
docker compose down -v
```

**Warning:** `docker compose down -v` permanently removes the local PostgreSQL data volume.

### Run Locally

Prerequisites: Python 3.13, uv, and a database configured through `DATABASE_URL`.

Install dependencies:

```bash
uv sync --dev
```

Run database migrations:

```bash
uv run alembic upgrade head
```

Start the API:

```bash
uv run uvicorn app.main:app --reload
```

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health` | Liveness check |
| GET | `/ready` | Database readiness check |
| POST | `/api/v1/invoices` | Create an invoice |
| GET | `/api/v1/invoices` | List invoices |
| GET | `/api/v1/invoices/{invoice_number}` | Retrieve an invoice |
| DELETE | `/api/v1/invoices/{invoice_number}` | Delete an invoice |

## Development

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
- `migrations/` - Alembic database migrations
- `tests/` - Automated tests
- `docs/` - Project documentation
- `Dockerfile` - Application container image
- `compose.yaml` - PostgreSQL, migration, and API services

## License

MIT


## LLM Integration

InvoicePilot includes a provider-agnostic asynchronous LLM layer supporting:

- OpenAI
- Anthropic

The integration provides:

- A shared provider Protocol for completion and streaming.
- Asynchronous provider adapters.
- Configurable concurrency limits.
- Provider-independent error handling.
- Token usage and latency instrumentation.
- Time-to-first-token tracking for streaming.
- A usage ledger and estimated completion costs.

### Configuration

Copy the example environment file:

```bash
cp .env.example .env
LLM_PROVIDER=openai
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-6.2-sol
LLM_MAX_CONCURRENCY=5
