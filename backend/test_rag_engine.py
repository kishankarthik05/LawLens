
from unittest.mock import patch

from backend.rag.rag_engine import prepare_rag_input


sample_chunks = [
    {
        "chunk_id": "chunk_001",
        "text": "The employee must provide 30 days notice.",
        "metadata": {
            "page": 4,
            "filename": "offer_letter.pdf",
            "document_id": "doc_001"
        },
        "distance": 0.20
    },
    {
        "chunk_id": "chunk_002",
        "text": "Notice must be submitted in writing.",
        "metadata": {
            "page": 5,
            "filename": "offer_letter.pdf",
            "document_id": "doc_001"
        },
        "distance": 0.35
    }
]


with patch(
    "backend.rag.rag_engine.retrieve_relevant_chunks",
    return_value=sample_chunks
):
    result = prepare_rag_input(
        "What is the notice period?"
    )


print("\nQUESTION:")
print(result["question"])

print("\nCONTEXT:")
print(result["context"])

print("\nSOURCES:")
for source in result["sources"]:
    print(source)

assert len(result["sources"]) == 2
assert "30 days notice" in result["context"]
assert result["sources"][0]["page_number"] == 4

print("\nRAG ENGINE TEST PASSED!")
