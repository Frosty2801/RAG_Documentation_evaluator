from typing import List, Dict

import numpy as np


class SimpleReranker:
    @staticmethod
    def cosine_similarity(a: List[float], b: List[float]) -> float:
        # Compute cosine similarity between two vectors.
        a_np = np.array(a, dtype=np.float32)
        b_np = np.array(b, dtype=np.float32)
        if np.linalg.norm(a_np) == 0 or np.linalg.norm(b_np) == 0:
            return 0.0
        return float(np.dot(a_np, b_np) / (np.linalg.norm(a_np) * np.linalg.norm(b_np)))

    def rerank(self, retrieved: List[Dict], query_embedding: List[float]) -> List[Dict]:
        # Calculate a re-ranking score for each retrieved document.
        for doc in retrieved:
            doc_embedding = doc.get("embedding")
            if doc_embedding is not None:
                doc["rerank_score"] = self.cosine_similarity(query_embedding, doc_embedding)
            else:
                doc["rerank_score"] = doc.get("score", 0.0)

        # Sort documents by the rerank score descending.
        return sorted(retrieved, key=lambda item: item["rerank_score"], reverse=True)
