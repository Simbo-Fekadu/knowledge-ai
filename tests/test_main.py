
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from main import app
from schemas import ChatResponse

from exceptions import LLMUnavailableError
client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200


def test_chat():

    mock_response = ChatResponse(
        response="AI enables machines to perform intelligent tasks.",
        model="test-model",
        input_tokens=10,
        output_tokens=12,
        latency_seconds=0.5
    )

    with patch(
        "main.llm_service.generate",
        new_callable=AsyncMock
    ) as mock_generate:

        mock_generate.return_value = mock_response

        response = client.post(
            "/chat",
            json={"prompt": "What is AI?"}
        )

        assert response.status_code == 200
        assert response.json()["model"] == "test-model"

        mock_generate.assert_awaited_once()


def test_empty_prompt():

    response = client.post(
        "/chat",
        json={"prompt": ""}
    )

    assert response.status_code == 422


def test_invalid_temperature():

    response = client.post(
        "/chat",
        json={
            "prompt": "Hello",
            "temperature": 5
        }
    )

    assert response.status_code == 422


def test_model_unavailable():

    with patch(
        "main.llm_service.generate",
        new_callable=AsyncMock
    ) as mock_generate:

        mock_generate.side_effect = LLMUnavailableError()

        response = client.post(
            "/chat",
            json={"prompt": "Hello"}
        )

        assert response.status_code == 503
































# from fastapi.testclient import TestClient
# from main import app


# client = TestClient(app)


# def test_health():
#     response = client.get("/health")

#     assert response.status_code == 200
#     assert response.json() == {"status": "healthy"}


# def test_chat():
#     response = client.post(
#         "/chat",
#         json={"prompt": "What is AI?"}
#     )

#     assert response.status_code == 200
#     assert response.json()["model"] == "mock-model"
#     assert response.json()["response"] == "You asked: What is AI?"


# def test_empty_prompt():
#     response = client.post(
#         "/chat",
#         json={"prompt": ""}
#     )

#     assert response.status_code == 422


# def test_missing_prompt():
#     response = client.post("/chat", json={})

#     assert response.status_code == 422
