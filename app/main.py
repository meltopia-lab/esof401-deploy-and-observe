import json
import logging
import time
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

class JsonFormatter(logging.Formatter):
    def format(self, record):
        log_record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "service": "esof401-app",
            "team_ids": "20232022964 & 20222022814",
        }
        return json.dumps(log_record)

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("esof401")
logger.setLevel(logging.INFO)
logger.handlers = [handler]

app = FastAPI(title="ESOF401 Deploy & Observe API", version="1.0.0")

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"]
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"]
)

@app.middleware("http")
async def metrics_and_logging_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time

    endpoint = request.url.path
    REQUEST_COUNT.labels(request.method, endpoint, str(response.status_code)).inc()
    REQUEST_LATENCY.labels(request.method, endpoint).observe(duration)

    if response.status_code >= 500:
        logger.error(f"{request.method} {endpoint} -> {response.status_code} ({duration:.4f}s)")
    elif response.status_code >= 400:
        logger.warning(f"{request.method} {endpoint} -> {response.status_code} ({duration:.4f}s)")
    else:
        logger.info(f"{request.method} {endpoint} -> {response.status_code} ({duration:.4f}s)")

    return response

@app.on_event("startup")
def startup_event():
    logger.info("ESOF401 API started successfully (v1.0.0)")

@app.get("/health")
def health():
    return {"status": "healthy", "version": "1.0.0"}

@app.get("/items")
def get_items():
    return {
        "items": [
            {"id": 1, "name": "Docker", "role": "Packaging"},
            {"id": 2, "name": "GitHub Actions", "role": "CI/CD"},
            {"id": 3, "name": "Prometheus & Grafana", "role": "Monitoring"},
        ]
    }

@app.get("/error")
def trigger_error():
    logger.error("Simulated 500 error triggered via /error endpoint")
    raise HTTPException(status_code=500, detail="Simulated internal server error")

@app.get("/metrics")
def metrics():
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)
