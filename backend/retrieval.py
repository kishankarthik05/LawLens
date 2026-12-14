import chromadb
from pathlib import Path
from sentence_transformers import SentenceTransformer

# Locate the backend directory
BACKEND_DIR = Path(__file__).resolve().parent
CHROMA_PATH = BACKEND_DIR / "chroma_db"

# Load embedding model
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Connect to ChromaDB
client = chromadb.PersistentClient(path=str(CHROMA_PATH))

# Access LawLens collection
collection = client.get_or_create_collection(
    name="law_documents",
    metadata={"hnsw:space": "cosine"}
)


def retrieve_relevant_chunks(
    query: str,
    top_k: int = 5,
    document_id: str = None
) -> list:
    """Retrieve relevant chunks, optionally restricted to one document."""

    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    if top_k < 1:
        raise ValueError("top_k must be at least 1")

    query_embedding = embedding_model.encode(query).tolist()

    query_options = {
        "query_embeddings": [query_embedding],
        "n_results": top_k,
        "include": ["documents", "metadatas", "distances"]
    }

    # Restrict retrieval to the selected document when supplied.
    if document_id:
        query_options["where"] = {"document_id": document_id}

    results = collection.query(**query_options)

    chunks = []

    documents = results["documents"][0] or []
    metadatas = results["metadatas"][0] or []
    distances = results["distances"][0] or []
    ids = results["ids"][0] or []

    for chunk_id, text, metadata, distance in zip(
        ids, documents, metadatas, distances
    ):
        chunks.append({
            "chunk_id": chunk_id,
            "text": text,
            "metadata": metadata or {},
            "distance": distance
        })

    return chunks
