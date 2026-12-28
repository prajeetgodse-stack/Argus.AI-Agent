
from sentence_transformers import SentenceTransformer
import numpy as np


# Load the embedding model
MODEL_NAME = "all-MiniLM-L6-v2"

embedding_model = SentenceTransformer(MODEL_NAME)


# Convert text into embeddings
def generate_embeddings(texts: list):

    embeddings = embedding_model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embeddings


# Calculate semantic similarity
def find_similar_chunks(
    question: str,
    chunks: list,
    top_k: int = 4
):

    if not chunks:
        return []

    # Generate question embedding
    question_embedding = generate_embeddings([question])

    # Generate document chunk embeddings
    chunk_embeddings = generate_embeddings(chunks)

    # Calculate cosine similarity
    similarities = np.dot(
        chunk_embeddings,
        question_embedding[0]
    )

    # Rank chunks by similarity
    ranked_indices = np.argsort(similarities)[::-1]

    selected_chunks = []

    for index in ranked_indices[:top_k]:

        selected_chunks.append({
            "content": chunks[index],
            "similarity": float(similarities[index])
        })

    return selected_chunks
