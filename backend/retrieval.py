
import chromadb
from sentence_transformers import SentenceTransformer

# Load embedding model
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Connect to ChromaDB
client = chromadb.PersistentClient(path="./chroma_db")

# Access LawLens collection
collection = client.get_or_create_collection(
    name="law_documents"
)


def retrieve_relevant_chunks(query, top_k=5):
    """Retrieve relevant document chunks from ChromaDB."""

    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    if top_k < 1:
        raise ValueError("top_k must be at least 1")

    query_embedding = embedding_model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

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
