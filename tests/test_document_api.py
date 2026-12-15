
from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_upload_text():

    response = client.post(

        "/documents/parse",

        files={
            "file": (
                "sample.txt",
                b"KnowledgeAI test document",
                "text/plain"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "sample.txt"

    assert data["word_count"] == 3


def test_unsupported_upload():

    response = client.post(

        "/documents/parse",

        files={
            "file": (
                "sample.exe",
                b"invalid file",
                "application/octet-stream"
            )
        }
    )

    assert response.status_code == 415


def test_empty_upload():

    response = client.post(

        "/documents/parse",

        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain"
            )
        }
    )

    assert response.status_code == 422


def test_fake_pdf_upload():

    response = client.post(

        "/documents/parse",

        files={
            "file": (
                "invoice.pdf",
                b"This is plain text.",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 422


def test_missing_file():

    response = client.post(
        "/documents/parse"
    )

    assert response.status_code == 422
