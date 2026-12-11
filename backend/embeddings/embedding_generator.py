
from sentence_transformers import SentenceTransformer

# Required model for LawLens
MODEL_NAME = "all-MiniLM-L6-v2"

# Keep the model loaded so it is not downloaded repeatedly
_model = None


def get_embedding_model():
    """Load and return the embedding model."""

    global _model

    if _model is None:
        print("Loading embedding model...")
        _model = SentenceTransformer(MODEL_NAME)
        print("Embedding model loaded successfully!")

    return _model


def generate_embeddings(texts):
    """
    Convert document text chunks into numerical embeddings.

    Args:
        texts: A list of document text chunks.

    Returns:
        A list of 384-dimensional embedding vectors.
    """

    if not isinstance(texts, list) or not texts:
        raise ValueError("Please provide a non-empty list of text chunks.")

    if not all(isinstance(text, str) and text.strip() for text in texts):
        raise ValueError("All text chunks must be non-empty strings.")

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    return embeddings.tolist()
