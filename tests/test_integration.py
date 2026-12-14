from unittest.mock import patch

from backend.answer_service import answer_question


@patch("backend.answer_service.generate_answer")
@patch("backend.answer_service.prepare_rag_input")
def test_answer_question_success(mock_rag, mock_groq):

    mock_rag.return_value = {
        "question": "What is the notice period?",
        "context": "The agreement requires 30 days notice.",
        "sources": [
            {"page": 2, "clause": "4.1"}
        ]
    }

    mock_groq.return_value = "The notice period is 30 days."

    result = answer_question(
        query="What is the notice period?",
        document_id="test-document-id"
    )

    assert result["question"] == "What is the notice period?"
    assert result["answer"] == "The notice period is 30 days."
    assert result["sources"] == [
        {"page": 2, "clause": "4.1"}
    ]

    mock_rag.assert_called_once_with(
        query="What is the notice period?",
        top_k=5,
        document_id="test-document-id"
    )

    mock_groq.assert_called_once_with(
        question="What is the notice period?",
        context="The agreement requires 30 days notice."
    )


@patch("backend.answer_service.prepare_rag_input")
def test_answer_question_empty_input(mock_rag):

    try:
        answer_question("")
        assert False, "Expected ValueError"

    except ValueError as error:
        assert str(error) == "Question cannot be empty."

    mock_rag.assert_not_called()


@patch("backend.answer_service.generate_answer")
@patch("backend.answer_service.prepare_rag_input")
def test_answer_question_custom_top_k(mock_rag, mock_groq):

    mock_rag.return_value = {
        "question": "What is the rent?",
        "context": "Monthly rent is 10000.",
        "sources": []
    }

    mock_groq.return_value = "The rent is 10000."

    result = answer_question(
        query="What is the rent?",
        top_k=3,
        document_id="rent-document-id"
    )

    assert result["answer"] == "The rent is 10000."

    mock_rag.assert_called_once_with(
        query="What is the rent?",
        top_k=3,
        document_id="rent-document-id"
    )
