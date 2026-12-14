from unittest.mock import patch
from backend.answer_service import answer_question

def test_answer_question():
    mock_rag_result = {
        "question": "What is a security deposit?",
        "context": "The tenant must pay Rs. 20,000 as a refundable security deposit.",
        "sources": [
            {"filename": "rental_agreement.pdf", "page_number": 2}
        ]
    }

    with patch(
        "backend.answer_service.prepare_rag_input",
        return_value=mock_rag_result
    ):
        with patch(
            "backend.answer_service.generate_answer",
            return_value="A security deposit is refundable money paid by the tenant."
        ):
            result = answer_question("What is a security deposit?")

    print("\nINTEGRATION TEST SUCCESSFUL!")
    print("Question:", result["question"])
    print("Answer:", result["answer"])
    print("Sources:", result["sources"])

if __name__ == "__main__":
    test_answer_question()