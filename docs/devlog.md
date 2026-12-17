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

## Day 3 — Resilient Async HTTP Layer

### What I built
- Implemented an asynchronous HTTP client using `httpx.AsyncClient`.
- Added semaphore-based concurrency control.
- Implemented a rate limiter using `asyncio.Lock`.
- Added per-attempt timeouts.
- Added retries for transient HTTP status codes and transport errors.
- Implemented exponential backoff with jitter.
- Preserved cancellation behavior using asyncio cancellation semantics.
- Reused a shared async HTTP client across requests.

### Testing
- Created a flaky FastAPI test server that simulates random delays and failures.
- Added HTTP tests using `respx` and `pytest-asyncio`.
- Verified retries, timeout behavior, concurrency limits, rate limiting, result ordering, and cancellation.
- All 29 project tests passed.

### Benchmarks

| URLs | Concurrency | Rate limit | Wall time | Successful | Retried |
|---:|---:|---:|---:|---:|---:|
| 50 | 1 | 100/sec | 46.70s | 48/50 | 10 |
| 50 | 10 | 20/sec | 14.27s | 50/50 | 14 |
| 50 | 25 | 100/sec | 7.38s | 50/50 | 11 |

### Blocking vs async experiment
- `time.sleep()` in 5 gathered coroutines: 5.02s
- `asyncio.sleep()` in 5 gathered coroutines: 1.00s
- `asyncio.to_thread()` in 5 gathered coroutines: 1.01s

### Verification
- Ruff lint: passed
- Ruff format: passed
- mypy: passed
- pytest: 29 passed


### Day 3 — Completion
- All 29 tests passed.
- Ruff lint and formatting passed.
- mypy passed.
- Changes committed and pushed on `feat/async-http`.
- Pull request merged into `main`.
- Local `main` synchronized with remote.
- Working tree clean.

**Status: Complete**

---

# Day 4 — FastAPI Core

## Objective
Build the FastAPI application layer for InvoicePilot and expose invoice management endpoints.

## Work Completed

### 1. FastAPI Application
- Created `app/main.py`.
- Implemented an application factory using `create_app()`.
- Configured API title, description, and version.
- Registered the invoice router.
- Initialized the in-memory invoice repository through application state.

### 2. API Structure
Created the following modules:
- `app/api/__init__.py`
- `app/api/dependencies.py`
- `app/api/routes/__init__.py`
- `app/api/routes/invoices.py`

### 3. Invoice Endpoints

| Method | Endpoint | Function |
|---|---|---|
| POST | `/api/v1/invoices` | Create an invoice |
| GET | `/api/v1/invoices` | List invoices |
| GET | `/api/v1/invoices/{invoice_id}` | Retrieve an invoice |
| DELETE | `/api/v1/invoices/{invoice_id}` | Delete an invoice |

### 4. Dependency Injection
- Added repository dependency injection.
- Reused the application-level invoice repository.
- Used explicit typing with `cast()` for mypy compatibility.

### 5. Error Handling
- Added duplicate invoice handling with HTTP 409.
- Added missing invoice handling with HTTP 404.
- Added structured request validation errors with HTTP 422.

### 6. Testing
- Added `tests/test_api.py`.
- Covered invoice creation, duplicate detection, listing, retrieval, deletion, missing invoices, and invalid request data.

### 7. Code Quality
- Addressed Ruff B008 warnings for FastAPI dependency declarations.
- Resolved strict mypy typing for application state.
- Maintained the project's Ruff, mypy, and pytest configuration.

## Git
- Branch: `feat/fastapi-core`
- Commit: `f5db0a2`
- Pull Request: #3
- Status: Merged into `main`

## Outcome
Completed the FastAPI core layer, connecting the existing invoice domain and repository to HTTP endpoints.


---

# Day 5 — Invoice Extraction Pipeline

## Objective

Introduce a structured invoice extraction interface and a concrete JSON-based extractor.

## Work Completed

### 1. Extraction Interface

- Retained the `InvoiceExtractor` Protocol.
- Defined a consistent interface for extracting an `Invoice` from raw document bytes.

### 2. JSON Extraction

- Implemented `JsonInvoiceExtractor`.
- Added JSON byte decoding and parsing.
- Validated extracted data using the existing Pydantic `Invoice` model.
- Added `InvoiceExtractionError` for invalid JSON and invalid invoice data.

### 3. Testing

- Added `tests/test_extractor.py`.
- Tested successful invoice extraction.
- Tested malformed JSON.
- Tested invalid UTF-8 input.
- Tested invalid invoice data.

### 4. Code Quality

- Applied Ruff formatting.
- Verified the implementation with the project's linting, formatting, and strict typing tools.

## Outcome

Completed the first structured invoice extraction implementation. The Protocol allows future PDF, OCR, and AI-based extractors to be added independently.

**Status: Complete**

---

# Day 6 — Docker, PostgreSQL, and Deployment Readiness

## Objective

Containerize InvoicePilot, integrate PostgreSQL, automate database migrations, and introduce Docker-based CI smoke testing.

## Work Completed

### 1. PostgreSQL Integration

- Integrated PostgreSQL using SQLAlchemy's asynchronous engine and sessions.
- Implemented an asynchronous SQL invoice repository.
- Added database models for invoice persistence.
- Configured database connections through environment-based settings.
- Retained SQLite support for local testing.

### 2. Database Migrations

- Initialized Alembic with asynchronous database support.
- Added the initial migration to create the invoices table.
- Configured migrations to use the application database URL.
- Verified that migrations run successfully during Docker Compose startup.

### 3. Docker Application Image

- Created a production-oriented Dockerfile using Python 3.13 slim.
- Installed production dependencies using uv.
- Used a non-root application user.
- Added a `.dockerignore` file to exclude development artifacts and unnecessary files from the build context.

### 4. Docker Compose

- Added PostgreSQL 16 using Docker Compose.
- Added a dedicated migration service.
- Configured the API to start after database health and successful migration completion.
- Added PostgreSQL and API healthchecks.
- Added a persistent PostgreSQL data volume.

### 5. Health and Readiness Endpoints

- Implemented `/health` as a liveness endpoint.
- Implemented `/ready` as a database readiness endpoint.
- Added a database connectivity check using `SELECT 1`.
- Returns HTTP 503 when the database is unavailable.

### 6. Docker Verification

- Successfully built the InvoicePilot Docker image.
- Started PostgreSQL, ran Alembic migrations, and started the API.
- Verified `/health` and `/ready` return HTTP 200.
- Created and retrieved an invoice through the API.
- Restarted the API container and verified that the invoice remained persisted in PostgreSQL.

### 7. CI Docker Smoke Test

- Added a separate `docker-smoke` GitHub Actions job.
- Configured CI to build and start Docker Compose services.
- Added readiness polling and an invoice API smoke test.
- Added cleanup using `docker compose down -v`.

### 8. Documentation

- Updated README with Docker Compose quickstart instructions.
- Documented database migrations, API endpoints, and local development commands.
- Documented Docker service startup and shutdown.

### 9. Verification

- Ruff lint: passed
- Ruff format: passed after formatting
- mypy: passed
- pytest: 44 passed
- Docker Compose configuration: validated
- Docker API health and readiness: HTTP 200
- PostgreSQL persistence across API restart: verified

## Outcome

Completed Docker-based application deployment setup with PostgreSQL persistence, automated migrations, health monitoring, and a Docker smoke-test workflow in CI.

**Status: Implementation and local verification complete.**

## Day 8 — Odoo 17 JSON-RPC Integration

- Set up a local Odoo 17 instance with PostgreSQL using Docker Compose.
- Initialized Odoo with the Purchase and Accounting modules.
- Added Odoo connection settings using environment variables.
- Implemented an asynchronous, typed Odoo JSON-RPC client using HTTPX.
- Added authentication, model method execution, and RPC error handling.
- Added mocked tests covering authentication, authentication failures, model execution, and RPC errors.
- Verified the complete test suite: 49 tests passed.
- Achieved 89.87% overall test coverage, exceeding the 80% requirement.
- Verified Ruff, formatting, and mypy checks.


---

# Day 9 — Provider-Agnostic LLM Integration

## Objective

Build a provider-agnostic asynchronous LLM layer supporting OpenAI and Anthropic, with instrumentation, usage tracking, and error handling.

## Work Completed

### 1. Provider Abstraction
- Defined typed LLM request, response, message, token usage, and streaming delta models.
- Created an LLMProvider Protocol.
- Implemented OpenAI and Anthropic provider adapters.
- Kept provider SDK integrations inside `app/llm/`.

### 2. Instrumentation and Usage Tracking
- Added asynchronous concurrency limiting with `asyncio.Semaphore`.
- Recorded operation latency and streaming time-to-first-token.
- Tracked input tokens, output tokens, and estimated cost for completed requests.
- Added a usage ledger for recording LLM calls.
- Added configurable model pricing.

### 3. Error Handling
- Added provider-independent LLM exception types.
- Mapped provider authentication, rate-limit, and API errors.
- Preserved cancellation behavior.

### 4. Configuration
- Added environment-based provider selection.
- Added OpenAI and Anthropic API key and model settings.
- Added `.env.example` without real credentials.

### 5. Testing and Verification
- Added mocked LLM provider tests.
- Verified provider abstraction, instrumentation, and error handling.
- Verified LLM module coverage above 90%.
- Verified Ruff, formatting, mypy, and full project checks.

### 6. Live Probe
- Added `scripts/llm_probe.py` for testing a configured provider.
- Live API verification remains pending until provider credentials are available.

## Outcome

Completed the initial provider-agnostic LLM integration with asynchronous completion and streaming interfaces, instrumentation, usage accounting, and automated tests.

**Status: Implementation and automated verification complete. Live API verification pending.**

# Day 10 — LLM-Based Structured Invoice Extraction

## Work Completed

### 1. LLM Invoice Extractor

- Added an asynchronous `LLMInvoiceExtractor`.
- Reused the provider-independent `LLMProvider` interface.
- Added extraction instructions for structured invoice data.
- Configured deterministic LLM requests with zero temperature.

### 2. Validation and Error Handling

- Parsed the LLM response as JSON.
- Validated extracted data using the existing Pydantic `Invoice` model.
- Handled invalid JSON, invalid invoice data, empty input, and provider failures.
- Preserved the existing deterministic JSON invoice extractor.

### 3. Testing and Verification

- Added mocked LLM extraction tests.
- Tested valid extraction, malformed JSON, invalid invoice data, empty input, and provider failures.
- Isolated configuration tests from the local `.env` file.
- Verified Ruff, formatting, mypy, and the full test suite.

## Outcome

Completed the provider-independent LLM invoice extraction layer with structured output validation and error handling.

**Status: Implementation and automated verification complete.**
