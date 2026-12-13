
from fastapi.testclient import TestClient
from unittest.mock import patch
from backend.main import app

client = TestClient(app)


# 1. Test API home page
def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "LawLens API is running"
    }


# 2. Test successful question answering
@patch("backend.main.answer_question")
def test_ask_success(mock_answer):
    mock_answer.return_value = {
        "answer": "The agreement requires 30 days' notice.",
        "sources": []
    }

    response = client.post(
        "/ask",
        json={"question": "What is the notice period?"}
    )

    assert response.status_code == 200
    assert "answer" in response.json()
    mock_answer.assert_called_once_with(
        "What is the notice period?"
    )


# 3. Test invalid question handling
@patch("backend.main.answer_question")
def test_ask_value_error(mock_answer):
    mock_answer.side_effect = ValueError("Invalid question")

    response = client.post(
        "/ask",
        json={"question": ""}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid question"


# 4. Test unexpected question-answering error
@patch("backend.main.answer_question")
def test_ask_server_error(mock_answer):
    mock_answer.side_effect = Exception("Unexpected error")

    response = client.post(
        "/ask",
        json={"question": "What is the rent?"}
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Failed to generate answer."


# 5. Test successful PDF upload
@patch("backend.main.process_document")
def test_upload_success(mock_process):
    mock_process.return_value = [
        "Chunk 1",
        "Chunk 2"
    ]

    response = client.post(
        "/upload",
        files={
            "file": (
                "agreement.pdf",
                b"%PDF-1.4 test PDF content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["filename"] == "agreement.pdf"
    assert response.json()["chunks_processed"] == 2


# 6. Test rejection of non-PDF file
def test_upload_invalid_extension():
    response = client.post(
        "/upload",
        files={
            "file": (
                "document.txt",
                b"Some text",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF files are allowed."


# 7. Test rejection of invalid PDF content
def test_upload_invalid_pdf_content():
    response = client.post(
        "/upload",
        files={
            "file": (
                "document.pdf",
                b"This is not a PDF",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "The uploaded file is not a valid PDF."


# 8. Test PDF size limit
def test_upload_file_too_large():
    large_content = b"%PDF-" + b"A" * (20 * 1024 * 1024)

    response = client.post(
        "/upload",
        files={
            "file": (
                "large.pdf",
                large_content,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 413
    assert response.json()["detail"] == "File size must not exceed 20 MB."


# 9. Test PDF processing failure
@patch("backend.main.process_document")
def test_upload_processing_error(mock_process):
    mock_process.side_effect = Exception("Processing failed")

    response = client.post(
        "/upload",
        files={
            "file": (
                "agreement.pdf",
                b"%PDF-1.4 test PDF content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Failed to process the uploaded PDF."
