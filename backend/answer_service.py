
from backend.rag.rag_engine import prepare_rag_input
from backend.groq_service import generate_answer


def answer_question(query: str, top_k: int = 5) -> dict:
    """Retrieve document context and generate an AI answer."""

    if not query or not query.strip():
        raise ValueError("Question cannot be empty.")

    # Retrieve relevant document chunks
    rag_result = prepare_rag_input(query=query, top_k=top_k)

    question = rag_result["question"]
    context = rag_result["context"]
    sources = rag_result["sources"]

    # Generate answer using Groq
    answer = generate_answer(
        question=question,
        context=context
    )

    # Return answer and references
    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }
