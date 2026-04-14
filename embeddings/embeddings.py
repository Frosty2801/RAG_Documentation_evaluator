from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingsFactory:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        # Initialize a sentence transformer model for text embeddings.
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        # Create embeddings for a list of document texts.
        return self.model.encode(texts, show_progress_bar=False, convert_to_numpy=True).tolist()

    def embed_query(self, query: str) -> List[float]:
        # Create a single embedding for a user query.
        return self.model.encode([query], show_progress_bar=False, convert_to_numpy=True)[0].tolist()


def normalize(vecs: List[List[float]]) -> np.ndarray:
    # Normalize a batch of vectors to unit length for cosine similarity.
    array = np.array(vecs, dtype=np.float32)
    norms = np.linalg.norm(array, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return array / norms
