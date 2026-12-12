
import chromadb
from pathlib import Path

from backend.embeddings.embedding_generator import generate_embeddings


# Store the database inside the backend folder
BACKEND_DIR = Path(__file__).resolve().parent.parent
CHROMA_PATH = BACKEND_DIR / "chroma_db"

COLLECTION_NAME = "law_documents"


def get_chroma_collection():
    """Connect to ChromaDB and get or create the collection."""

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    return collection


def store_document_chunks(chunks, metadatas, ids):
    """Generate embeddings and store document chunks in ChromaDB."""

    if not chunks:
        raise ValueError("No document chunks provided.")

    if not (len(chunks) == len(metadatas) == len(ids)):
        raise ValueError("Chunks, metadata and IDs must have equal lengths.")

    if len(set(ids)) != len(ids):
        raise ValueError("Chunk IDs must be unique.")

    if any(not isinstance(chunk, str) or not chunk.strip() for chunk in chunks):
        raise ValueError("All chunks must contain non-empty text.")

    required_fields = {"page_number", "filename", "document_id"}

    for metadata in metadatas:
        if not required_fields.issubset(metadata):
            raise ValueError(
                "Metadata must contain page_number, filename and document_id."
            )

    embeddings = generate_embeddings(chunks)

    collection = get_chroma_collection()

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)
