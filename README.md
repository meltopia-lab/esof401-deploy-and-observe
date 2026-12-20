# ESOF401 — From Code to Production: Deploy & Observe

**Student / Team IDs:** 20232022964 & 20222022814
**Course:** ESOF401 Software Deployment and Maintenance (2026-27)

An end-to-end containerized Python FastAPI service packaged with Docker Compose, automatically tested and built with GitHub Actions CI, monitored with Prometheus & Grafana, and instrumented with structured JSON logging collected by Promtail & Grafana Loki.

## Tech Stack
- **Application:** Python 3.11, FastAPI, Uvicorn, pytest
- **Packaging:** Docker & Docker Compose
- **CI/CD:** GitHub Actions (.github/workflows/ci.yml)
- **Monitoring:** Prometheus (/metrics scraping) & Grafana (2-panel dashboard)
- **Logging (Bonus):** Promtail & Grafana Loki (structured JSON logs)

## API Endpoints
| Endpoint | Description |
| :--- | :--- |
| GET /health | Health check returning service status |
| GET /items | Sample API endpoint returning items |
| GET /error | Simulated HTTP 500 error for monitoring/logging verification |
| GET /metrics | Prometheus metrics endpoint |

## How to Run Locally
Run: docker compose up -d --build

Services will be available at:
- FastAPI App: http://localhost:8000 (/health, /items, /error, /metrics)
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001

## Generate Sample Traffic
for i in {1..10}; do
  curl -s http://localhost:8000/items > /dev/null
  curl -s http://localhost:8000/health > /dev/null
  curl -s http://localhost:8000/error > /dev/null
  sleep 1
done

## Run Automated Tests
pip install -r app/requirements.txt pytest httpx
pytest

## View Logs in Grafana Loki
1. Open Grafana (http://localhost:3001) -> Explore -> select Loki.
2. Filter by label container = esof401-app (LogQL: {container="esof401-app"}).

## CI Pipeline
Every push or pull request to main triggers .github/workflows/ci.yml:
1. Checks out the repository and sets up Python 3.11
2. Installs dependencies and runs pytest
3. Builds the Docker image (docker build -t esof401-app:ci .)
