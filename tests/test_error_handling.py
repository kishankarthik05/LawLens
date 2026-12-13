
import pytest
from unittest.mock import patch

from backend.answer_service import answer_question


def test_empty_question():
    with pytest.raises(ValueError, match="Question cannot be empty."):
        answer_question("")


def test_whitespace_question():
    with pytest.raises(ValueError, match="Question cannot be empty."):
        answer_question("   ")


@patch("backend.answer_service.prepare_rag_input")
def test_rag_failure(mock_rag):

    mock_rag.side_effect = RuntimeError("Retrieval failed")

    with pytest.raises(RuntimeError, match="Retrieval failed"):
        answer_question("What is the rent?")


@patch("backend.answer_service.generate_answer")
@patch("backend.answer_service.prepare_rag_input")
def test_groq_failure(mock_rag, mock_groq):

    mock_rag.return_value = {
        "question": "What is the rent?",
        "context": "Monthly rent is 10000.",
        "sources": []
    }

    mock_groq.side_effect = RuntimeError("Groq API failed")

    with pytest.raises(RuntimeError, match="Groq API failed"):
        answer_question("What is the rent?")
