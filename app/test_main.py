from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "UP"


def test_grid_status():
    response = client.get("/api/grid/status")
    assert response.status_code == 200
    assert response.json()["status"] == "NOMINAL"