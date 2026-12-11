
import sys
from pathlib import Path

backend_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_path))

from vector_database.chroma_store import (
    get_chroma_collection,
    store_document_chunks
)

# Sample legal-document chunks for testing
chunks = [
    "A valid contract requires an offer and acceptance.",
    "A contract may become void when its essential conditions are not fulfilled.",
    "The parties must have the legal capacity to enter into a contract."
]

metadatas = [
    {
        "page_number": 1,
        "filename": "sample_contract.pdf",
        "document_id": "test_document_001"
    },
    {
        "page_number": 2,
        "filename": "sample_contract.pdf",
        "document_id": "test_document_001"
    },
    {
        "page_number": 3,
        "filename": "sample_contract.pdf",
        "document_id": "test_document_001"
    }
]

ids = [
    "member2_test_chunk_001",
    "member2_test_chunk_002",
    "member2_test_chunk_003"
]

# Store the sample chunks
collection = get_chroma_collection()

try:
    stored_count = store_document_chunks(chunks, metadatas, ids)

    print("Chunks stored successfully:", stored_count)

    # Verify that the chunks and metadata exist
    result = collection.get(
        ids=ids,
        include=["documents", "metadatas"]
    )

    print("Retrieved test chunks:", len(result["ids"]))
    print("First chunk:", result["documents"][0])
    print("First chunk metadata:", result["metadatas"][0])

    assert len(result["ids"]) == 3
    assert result["metadatas"][0]["filename"] == "sample_contract.pdf"

    print("ChromaDB storage test PASSED!")

finally:
    # Remove only our temporary test records
    collection.delete(ids=ids)
    print("Temporary test chunks cleaned up.")
