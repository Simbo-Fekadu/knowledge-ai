
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_chat():
    response = client.post(
        "/chat",
        json={"prompt": "What is AI?"}
    )

    assert response.status_code == 200
    assert response.json()["model"] == "mock-model"
    assert response.json()["response"] == "You asked: What is AI?"


def test_empty_prompt():
    response = client.post(
        "/chat",
        json={"prompt": ""}
    )

    assert response.status_code == 422


def test_missing_prompt():
    response = client.post("/chat", json={})

    assert response.status_code == 422
