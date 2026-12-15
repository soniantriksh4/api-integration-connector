# API Integration Connector

A portfolio project for integration engineering: a resilient REST API connector that demonstrates authentication, pagination, retries, rate-limit handling, request logging, webhook verification, and Docker packaging.

## Features

- Bearer-token authentication
- Automatic pagination for JSON APIs
- Exponential backoff for `429` and `5xx` responses
- Configurable retry count and timeout
- HMAC-SHA256 webhook signature verification
- Structured JSON logging
- CLI for fetching users and validating webhooks
- Unit tests and GitHub Actions CI

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

export API_BASE_URL="https://jsonplaceholder.typicode.com"
export API_TOKEN="demo-token"
python -m integration_connector.cli users --limit 10
```

The CLI uses JSONPlaceholder as a dependency-free demo API. Set `API_TOKEN` only when the target API requires it.

## Run tests

```bash
pytest
```

## Docker

```bash
docker build -t api-integration-connector .
docker run --rm \
  -e API_BASE_URL="https://jsonplaceholder.typicode.com" \
  api-integration-connector users --limit 10
```

## Project structure

```text
src/integration_connector/
  client.py       # HTTP and pagination behavior
  cli.py          # Command-line entry point
  webhook.py      # HMAC webhook verification
tests/            # pytest unit tests
.github/workflows # CI pipeline
```

## Integration workflow

1. Configure the API base URL and credentials.
2. Add a pagination strategy for the target API.
3. Normalize response data into an integration payload.
4. Retry transient failures with bounded backoff.
5. Verify webhook signatures before processing events.
6. Monitor structured logs and test failure paths.

## Resume highlight

Built a production-minded Python integration connector with retry/backoff policies, paginated API ingestion, webhook security, Docker packaging, automated tests, and CI.
Portfolio project for an integration engineering intern: a resilient REST API connector with retries, pagination, webhooks, Docker, tests, and CI.
