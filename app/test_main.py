from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_items():
    response = client.get("/items")
    assert response.status_code == 200
    assert len(response.json()["items"]) == 3

def test_error():
    response = client.get("/error")
    assert response.status_code == 500

def test_metrics():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text
