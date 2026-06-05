from fastapi.testclient import TestClient


def test_root_endpoint_returns_service_message(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "backend servisi çalışıyor" in response.json()["message"]


def test_health_endpoint_returns_application_status(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["version"] == "0.1.0"