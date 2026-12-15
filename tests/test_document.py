
import pytest

from services.document_service import (
    DocumentService,
    DocumentParsingError,
    UnsupportedDocumentError,
    DocumentTooLargeError
)


def test_parse_text(tmp_path):

    path = tmp_path / "sample.txt"

    path.write_text(

        "KnowledgeAI document ingestion test.",

        encoding="utf-8"
    )

    result = DocumentService().parse(
        path,
        "sample.txt"
    )

    assert result.word_count == 4

    assert result.file_type == ".txt"

    assert result.parser == "python-text"

    assert len(result.document_id) == 64

    assert result.page_count is None


def test_duplicate_content(tmp_path):

    first = tmp_path / "first.txt"

    second = tmp_path / "second.txt"

    first.write_text("Same content")

    second.write_text("Same content")

    service = DocumentService()

    a = service.parse(
        first,
        first.name
    )

    b = service.parse(
        second,
        second.name
    )

    assert a.document_id == b.document_id


def test_different_content(tmp_path):

    first = tmp_path / "first.txt"

    second = tmp_path / "second.txt"

    first.write_text("Document A")

    second.write_text("Document B")

    service = DocumentService()

    a = service.parse(first, first.name)

    b = service.parse(second, second.name)

    assert a.document_id != b.document_id


def test_empty_document(tmp_path):

    path = tmp_path / "empty.txt"

    path.write_text("   ")

    with pytest.raises(DocumentParsingError):

        DocumentService().parse(
            path,
            path.name
        )


def test_unsupported_format(tmp_path):

    path = tmp_path / "sample.exe"

    path.write_bytes(b"example")

    with pytest.raises(
        UnsupportedDocumentError
    ):

        DocumentService().parse(
            path,
            path.name
        )


def test_fake_pdf(tmp_path):

    path = tmp_path / "fake.pdf"

    path.write_text(
        "This is not a PDF."
    )

    with pytest.raises(DocumentParsingError):

        DocumentService().parse(
            path,
            path.name
        )


def test_multilingual_text(tmp_path):

    path = tmp_path / "amharic.txt"

    content = "ሰላም KnowledgeAI"

    path.write_text(
        content,
        encoding="utf-8"
    )

    result = DocumentService().parse(
        path,
        path.name
    )

    assert result.content == content


def test_oversized_document(tmp_path):

    path = tmp_path / "large.txt"

    with path.open("wb") as file:

        file.truncate(
            10 * 1024 * 1024 + 1
        )

    with pytest.raises(
        DocumentTooLargeError
    ):

        DocumentService().parse(
            path,
            path.name
        )
