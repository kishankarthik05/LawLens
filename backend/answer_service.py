from backend.rag.rag_engine import prepare_rag_input
from backend.groq_service import generate_answer


def answer_question(
    query: str,
    top_k: int = 5,
    document_id: str = None
) -> dict:
    """Retrieve document context and generate an AI answer."""

    if not query or not query.strip():
        raise ValueError("Question cannot be empty.")

    rag_result = prepare_rag_input(
        query=query,
        top_k=top_k,
        document_id=document_id
    )

    question = rag_result["question"]
    context = rag_result["context"]
    sources = rag_result["sources"]

    if not context.strip():
        return {
            "question": question,
            "answer": "I couldn't find relevant information in the selected document.",
            "sources": []
        }

    answer = generate_answer(
        question=question,
        context=context
    )

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }
