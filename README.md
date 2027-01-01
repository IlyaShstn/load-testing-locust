# Load Testing Framework (Locust + FastAPI Mock API)

A portfolio load-testing project built with **Locust** and a custom **FastAPI** mock service. It demonstrates end-to-end performance testing practices: configurable load profiles, parameterized user scenarios, response contract validation, automated SLA quality gates, containerized execution via Docker Compose, and CI/CD integration with GitHub Actions.

## Key Features

- **Custom Load Profiles (`StepLoadShape`)**: Switch between `smoke`, `step`, and `stress` profiles via `LOAD_PROFILE` without modifying test code.
- **Controlled Service Degradation**: The FastAPI mock service simulates real-world bottlenecks—concurrency limits (`asyncio.Semaphore`), queue-wait latency penalties (`p95` degradation), and configurable `503` error bursts.
- **Automated SLA Quality Gates**: A `quitting` event listener validates `p95` response time and error rate against thresholds, failing the run (`exit code 1`) when SLAs are violated.
- **Parameterized Scenarios & Contract Checks**: Randomized search queries/limits with grouped metric names (`name="GET /search"`) and JSON payload validation via `catch_response=True`.
- **Task Tagging**: Isolate endpoints using Locust tags (`--tags catalog` or `--tags search`).
- **CI/CD Ready**: GitHub Actions workflow runs containerized load tests on every push/PR and archives HTML/CSV reports as build artifacts.

## Project Structure

```text
.
├── .github/workflows/
│   └── load-test.yml       # GitHub Actions CI workflow
├── mock_service/
│   ├── Dockerfile          # Mock API container image
│   ├── requirements.txt    # FastAPI & Uvicorn dependencies
│   └── app.py              # Mock API with semaphore bottleneck & error injection
├── src/
│   ├── config.py           # Pydantic settings (SLA thresholds, host, profile)
│   ├── shapes.py           # LoadTestShape profiles (smoke, step, stress)
│   └── tasks/
│       ├── catalogs.py     # Catalog endpoints (@tag("catalog"))
│       └── search.py       # Parameterized search endpoint (@tag("search"))
├── locustfile.py           # ApiUser definition & SLA check listener
├── docker-compose.yaml     # Orchestrates mock-api (with healthcheck) & locust
├── Dockerfile              # Locust container image
├── requirements.txt        # Locust & pydantic-settings dependencies
└── .env.example            # Example environment variables
```

## Quick Start

### Option 1: Docker Compose (Recommended)

Run the mock API and Locust headless test together:

```bash
mkdir -p reports
docker compose up --build --abort-on-container-exit --exit-code-from locust