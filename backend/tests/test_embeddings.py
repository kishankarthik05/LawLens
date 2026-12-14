
import sys
from pathlib import Path

# Add backend folder to Python import path
backend_path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_path))

from embeddings.embedding_generator import generate_embeddings

# Sample legal document chunks
sample_chunks = [
    "The tenant must pay rent before the fifth day of every month.",
    "The landlord must maintain the property in good condition.",
    "Either party may terminate the agreement by giving written notice."
]

# Generate embeddings
vectors = generate_embeddings(sample_chunks)

# Display results
print("\nEmbedding test successful!")
print("Number of chunks:", len(vectors))
print("Dimensions:", len(vectors[0]))
print("First five values:", vectors[0][:5])
