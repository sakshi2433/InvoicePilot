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
