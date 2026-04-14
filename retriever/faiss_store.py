import pickle
from pathlib import Path
from typing import Any, Dict, List, Optional

import faiss
import numpy as np


class FAISSStore:
    def __init__(self, embedding_dim: int, index_path: Optional[str] = None):
        # Initialize a FAISS index for inner-product similarity search.
        self.embedding_dim = embedding_dim
        self.index = faiss.IndexFlatIP(embedding_dim)
        self.documents: List[Dict[str, Any]] = []
        self.index_path = index_path

    def build_store(self, embeddings: List[List[float]], metadatas: List[Dict[str, Any]]):
        # Normalize embeddings and add them to the FAISS index.
        matrix = np.array(embeddings, dtype=np.float32)
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        matrix = matrix / norms
        self.index.add(matrix)
        self.documents = metadatas

    def similarity_search(self, query_embedding: List[float], k: int = 5) -> List[Dict[str, Any]]:
        # Normalize the query vector for cosine similarity search with FAISS.
        query_vec = np.array(query_embedding, dtype=np.float32)[None, :]
        query_norm = np.linalg.norm(query_vec, axis=1, keepdims=True)
        query_norm[query_norm == 0] = 1.0
        query_vec = query_vec / query_norm
        distances, indices = self.index.search(query_vec, k)
        results = []
        for score, idx in zip(distances[0], indices[0]):
            if idx < 0 or idx >= len(self.documents):
                continue
            doc = self.documents[idx].copy()
            doc["score"] = float(score)
            results.append(doc)
        return results

    def multi_query_search(
        self,
        query_embeddings: List[List[float]],
        k: int = 5,
        aggregate: str = "max",
        per_query_k: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        # Retrieve with multiple query embeddings and merge the results.
        if per_query_k is None:
            per_query_k = max(k * 2, k)

        candidate_scores: Dict[str, Dict[str, Any]] = {}
        for query_embedding in query_embeddings:
            results = self.similarity_search(query_embedding, k=per_query_k)
            for doc in results:
                key = doc.get("chunk_id") or doc.get("source")
                if key is None:
                    continue
                existing = candidate_scores.get(key)
                if existing is None:
                    candidate_scores[key] = {**doc, "aggregate_score": doc["score"]}
                else:
                    if aggregate == "max":
                        existing["aggregate_score"] = max(existing["aggregate_score"], doc["score"])
                    else:
                        existing["aggregate_score"] += doc["score"]

        merged = list(candidate_scores.values())
        for doc in merged:
            doc["score"] = doc["aggregate_score"]
        sorted_docs = sorted(merged, key=lambda item: item["score"], reverse=True)
        return sorted_docs[:k]

    def save(self, path: str):
        # Serialize the FAISS index embeddings and metadata to disk.
        bundle = {
            "documents": self.documents,
            "embeddings": self.index.reconstruct_n(0, self.index.ntotal) if self.index.ntotal else np.empty((0, self.embedding_dim), dtype=np.float32),
        }
        with open(path, "wb") as f:
            pickle.dump(bundle, f)

    def load(self, path: str):
        # Load persisted embeddings and metadata from disk.
        path_obj = Path(path)
        with open(path_obj, "rb") as f:
            bundle = pickle.load(f)
        embeddings = np.array(bundle["embeddings"], dtype=np.float32)
        self.index = faiss.IndexFlatIP(self.embedding_dim)
        if embeddings.shape[0] > 0:
            self.index.add(embeddings)
        self.documents = bundle["documents"]
