from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_text_that_is_not_a_url_is_rejected():
    response = client.post("/audit", json={"url": "not a url"})

    assert response.status_code == 422


def test_missing_url_field_is_rejected():
    response = client.post("/audit", json={})

    assert response.status_code == 422


def test_localhost_is_rejected_with_clear_message():
    response = client.post("/audit", json={"url": "http://localhost:8000"})

    assert response.status_code == 422
    assert "Local addresses" in response.json()["detail"]


def test_private_ip_is_rejected():
    response = client.post("/audit", json={"url": "http://192.168.1.10"})

    assert response.status_code == 422
